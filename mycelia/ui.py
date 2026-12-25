"""Terminal primitives: colour, a non-blocking line editor, and a sticky prompt.

The requirement is that the loop keeps printing while you type, and your
half-typed input survives. `input()` cannot do that, so we read the keyboard a
character at a time and own the redraw: events scroll upward, the bottom line
is always the prompt plus whatever you have typed.

Windows uses msvcrt; POSIX uses termios in cbreak mode. No dependencies.
"""

from __future__ import annotations

import codecs
import os
import re
import shutil
import sys
import time
import unicodedata
from collections import deque

WINDOWS = os.name == "nt"

if WINDOWS:
    import msvcrt
else:
    import select
    import termios
    import tty


# --------------------------------------------------------------------------
# colour
# --------------------------------------------------------------------------

class Theme:
    def __init__(self, enabled: bool = True) -> None:
        self.on = enabled and _supports_colour()

    def _w(self, code: str, s: str) -> str:
        if code != "1":
            s = clean(s)
        return f"\033[{code}m{s}\033[0m" if self.on else s

    def dim(self, s):       return self._w("38;5;245", s)
    def grey(self, s):      return self._w("38;5;250", s)
    def white(self, s):     return self._w("38;5;255", s)
    def bold(self, s):      return self._w("1", s)
    def gold(self, s):      return self._w("38;5;221", s)
    def rule(self, s):      return self._w("38;5;239", s)
    def selected(self, s):  return self._w("1;38;5;221;48;5;235", s)
    def echo(self, s):      return self._w("38;5;255;48;5;235", s)
    def warning(self, s):   return self._w("1;38;5;221", s)

    def verdict(self, state):
        return {"admit": self.white, "defer": self.gold, "reject": self.grey}.get(state, self.dim)


def _enable_windows_vt(kernel32, ctypes_mod) -> bool:
    """Turn on ANSI escape processing for the Windows console.

    ctypes assumes C int for every argument and return value unless prototypes
    are set, which truncates a 64-bit HANDLE. Declare the Win32 signatures first.
    """
    handle_t = ctypes_mod.c_void_p   # Win32 HANDLE
    dword_t = ctypes_mod.c_uint32    # Win32 DWORD
    bool_t = ctypes_mod.c_int        # Win32 BOOL
    kernel32.GetStdHandle.argtypes = [dword_t]
    kernel32.GetStdHandle.restype = handle_t
    kernel32.GetConsoleMode.argtypes = [handle_t, ctypes_mod.POINTER(dword_t)]
    kernel32.GetConsoleMode.restype = bool_t
    kernel32.SetConsoleMode.argtypes = [handle_t, dword_t]
    kernel32.SetConsoleMode.restype = bool_t
    handle = kernel32.GetStdHandle(-11)  # STD_OUTPUT_HANDLE
    # ENABLE_PROCESSED_OUTPUT | ENABLE_WRAP_AT_EOL_OUTPUT | ENABLE_VIRTUAL_TERMINAL_PROCESSING
    return bool(kernel32.SetConsoleMode(handle, 7))


def _supports_colour() -> bool:
    if "NO_COLOR" in os.environ or os.environ.get("TERM") == "dumb":
        return False
    if not sys.stdout.isatty():
        return False
    if WINDOWS:
        try:
            import ctypes

            # ENABLE_VIRTUAL_TERMINAL_PROCESSING on stdout
            return _enable_windows_vt(ctypes.windll.kernel32, ctypes)
        except Exception:
            return False
    return True


def width(default: int = 100) -> int:
    try:
        return max(24, min(shutil.get_terminal_size().columns, 200))
    except Exception:
        return default


SPINNER = "⠋⠙⠹⠸⠼⠴⠦⠧⠇⠏"
ASCII_SPINNER = "|/-\\"
SGR = re.compile(r"\x1b\[[0-9;]*m")
CONTROLS = re.compile(r"[\x00-\x1f\x7f-\x9f\u202a-\u202e\u2066-\u2069]")


def clean(text: str) -> str:
    """Keep external text on one line and prevent terminal control sequences."""
    return CONTROLS.sub(" ", str(text))


def cells(text: str) -> int:
    text = SGR.sub("", text)
    if text.isascii():
        return len(text)
    return sum(0 if unicodedata.combining(ch) else
               2 if unicodedata.east_asian_width(ch) in "WF" else 1 for ch in text)


def clip(text: str, limit: int, suffix: str = "…") -> str:
    """Clip styled text by terminal cells, preserving whole SGR sequences."""
    if limit <= 0:
        return ""
    if cells(text) <= limit:
        return text
    room = limit - cells(suffix)
    i = 0
    while i < len(text):
        match = SGR.match(text, i)
        if match:
            i = match.end()
            continue
        room -= cells(text[i])
        if room < 0:
            break
        i += 1
    return text[:i] + suffix + ("\033[0m" if "\033" in text else "")


def edit_window(text: str, cursor: int, room: int) -> tuple[str, int]:
    """Show the insertion point even when the command is wider than the window."""
    room = max(1, room)
    left = clip(text[:cursor][::-1], room - 1, "")[::-1]
    return left + clip(text[cursor:], room - cells(left), ""), cells(left)


def _styled_chars(text: str) -> list[tuple[str, tuple[str, ...]]]:
    """Characters with the SGR codes active at each one."""
    chars: list[tuple[str, tuple[str, ...]]] = []
    active: list[str] = []
    pos = 0
    for match in SGR.finditer(text):
        for ch in text[pos:match.start()]:
            chars.append((ch, tuple(active)))
        code = match.group()
        if code == "\033[0m":
            active = []
        else:
            active.append(code)
        pos = match.end()
    for ch in text[pos:]:
        chars.append((ch, tuple(active)))
    return chars


def _render_styled(chars: list[tuple[str, tuple[str, ...]]]) -> str:
    out: list[str] = []
    current: tuple[str, ...] = ()
    for ch, codes in chars:
        if codes != current:
            if current:
                out.append("\033[0m")
            out.extend(codes)
            current = codes
        out.append(ch)
    if current:
        out.append("\033[0m")
    return "".join(out)


def wrap_styled(text: str, limit: int, prefix: str = "") -> list[str]:
    """Wrap styled text to terminal cells, preserving SGR colour and style.

    Word boundaries are preferred; a single overlong token is hard-wrapped.
    Continuation lines start with ``prefix`` (which counts toward ``limit``).
    """
    text = str(text)
    limit = max(1, int(limit))
    prefix = str(prefix)
    if "\n" not in text and cells(text) <= limit:
        return [text]

    prefix_w = min(cells(prefix), max(0, limit - 1))
    lines: list[str] = []

    def emit(chars: list[tuple[str, tuple[str, ...]]]) -> None:
        lead = "" if not lines else prefix
        lines.append(lead + _render_styled(chars))

    for part in text.split("\n"):
        items = _styled_chars(part)
        if not items:
            emit([])
            continue
        cur: list[tuple[str, tuple[str, ...]]] = []
        cur_w = 0
        last_space = -1

        def room() -> int:
            return limit if not lines else max(1, limit - prefix_w)

        for ch, codes in items:
            w = cells(ch)
            if ch == " ":
                if cur and cur_w + w > room():
                    emit(cur)
                    cur, cur_w, last_space = [], 0, -1
                    continue
                cur.append((ch, codes))
                cur_w += w
                last_space = len(cur) - 1
                continue
            if cur and cur_w + w > room():
                if last_space > 0:
                    head, tail = cur[:last_space], cur[last_space + 1:]
                    while head and head[-1][0] == " ":
                        head.pop()
                    while tail and tail[0][0] == " ":
                        tail.pop(0)
                    emit(head)
                    cur = tail
                    cur_w = sum(cells(c) for c, _ in cur)
                    last_space = next((i for i in range(len(cur) - 1, -1, -1)
                                       if cur[i][0] == " "), -1)
                    if cur and cur_w + w > room():
                        emit(cur)
                        cur, cur_w, last_space = [], 0, -1
                else:
                    emit(cur)
                    cur, cur_w, last_space = [], 0, -1
            cur.append((ch, codes))
            cur_w += w
        if cur or not lines:
            emit(cur)
    return lines


# --------------------------------------------------------------------------
# console with a sticky bottom prompt
# --------------------------------------------------------------------------


class Console:
    """Owns the bottom line. Everything else scrolls above it."""

    CLEAR_LINE = "\033[2K\r"

    def __init__(self, theme: Theme, prompt: str = "› ") -> None:
        self.t = theme
        self.prompt = prompt
        self.buffer = ""
        self.cursor = 0
        self._bottom_drawn = False
        self._status = ""
        self._spin = 0
        self._unicode_ok = _unicode_ok()
        # Piping to a file or another process means \r is not a cursor move, so
        # a sticky prompt would smear redraws through the log. Fall back to
        # plain sequential output.
        self.interactive = sys.stdout.isatty() and sys.stdin.isatty()
        if not self._unicode_ok:
            self.prompt = "> "

    # -- output ---------------------------------------------------------

    def _erase_bottom(self) -> None:
        if not self.interactive:
            return
        if self._bottom_drawn:
            sys.stdout.write(self.CLEAR_LINE if self.t.on else "\r" + " " * (width() - 1) + "\r")
            self._bottom_drawn = False

    def print(self, *parts: str) -> None:
        """Emit a line above the prompt."""
        self._erase_bottom()
        sys.stdout.write(" ".join(str(p) for p in parts) + "\n")
        sys.stdout.flush()
        self.draw_bottom()

    def blank(self) -> None:
        self.print("")

    def navigate(self, action: str) -> None:
        """In transcript mode the terminal owns scrollback."""

    def set_status(self, text: str) -> None:
        self._status = text

    def spinner(self) -> str:
        chars = SPINNER if self._unicode_ok else ASCII_SPINNER
        self._spin = (self._spin + 1) % len(chars)
        return chars[self._spin]

    def draw_bottom(self, tick: bool = False) -> None:
        if not self.interactive:
            return
        cols = width()
        if tick:
            self._spin_char = self.spinner()
        spin = getattr(self, "_spin_char", "")
        status = self._status
        visible, caret = edit_window(self.buffer, self.cursor, cols - len(self.prompt) - 2)
        line = self.t.gold(self.prompt) + visible
        plain_len = len(self.prompt) + cells(visible)

        if status:
            room = cols - plain_len - 4
            if room > 20:
                tail = f"{spin} {status}"[:room]
                pad = " " * max(1, room - len(tail) + 1)
                line += pad + self.t.dim(tail)

        if self.t.on:
            sys.stdout.write(self.CLEAR_LINE + line + f"\033[{len(self.prompt) + caret + 1}G")
        else:
            sys.stdout.write("\r" + " " * (cols - 1) + "\r" + line + "\r"
                             + self.prompt + clip(visible, caret, ""))
        sys.stdout.flush()
        self._bottom_drawn = True

    def finish(self) -> None:
        self._erase_bottom()
        sys.stdout.write("\n")
        sys.stdout.flush()


def _unicode_ok() -> bool:
    try:
        enc = (sys.stdout.encoding or "").lower()
        return "utf" in enc
    except Exception:
        return False


# --------------------------------------------------------------------------
# keyboard
# --------------------------------------------------------------------------


class Keyboard:
    """Incremental terminal input. One poll consumes at most one command."""

    _MENU = {"prev": "prev", "next": "next", "escape": "escape",
             "\t": "tab", "\r": "enter", "\n": "enter"}
    _VT = {
        "[A": "prev", "[B": "next", "[C": "right", "[D": "left",
        "[H": "home", "[F": "end", "[1~": "home", "[4~": "end",
        "[7~": "home", "[8~": "end", "[3~": "del", "[5~": "up", "[6~": "down",
        "[P": "activity", "[Q": "workers", "[R": "findings", "[S": "questions",
        "[11~": "activity", "[12~": "workers", "[13~": "findings", "[14~": "questions",
        "[200~": "paste", "[201~": "end-paste",
    }
    _WIN = {
        "H": "prev", "P": "next", "K": "left", "M": "right", "G": "home",
        "O": "end", "S": "del", "I": "up", "Q": "down", ";": "activity",
        "<": "workers", "=": "findings", ">": "questions",
    }

    def __init__(self, console: Console) -> None:
        self.c = console
        self.history: list[str] = []
        self._hidx = 0
        self._draft = ("", 0)
        self.interrupted = False
        self._fd = None
        self._old = None
        self._bracketed = self._pasting = self._extended = False
        self._sequence = ""
        self._deadline = 0.0
        self._keys: deque[str] = deque()
        self._decode = codecs.getincrementaldecoder(sys.stdin.encoding or "utf-8")("replace")

    def __enter__(self) -> "Keyboard":
        if not self.c.interactive:
            return self
        if not WINDOWS and sys.stdin.isatty():
            self._fd = fd = sys.stdin.fileno()
            self._old = termios.tcgetattr(fd)
            try:
                tty.setcbreak(fd, termios.TCSANOW)
                attrs = termios.tcgetattr(fd)
                # Let the app handle Ctrl+C confirmation, preserving job control.
                attrs[6][termios.VINTR] = max(0, os.fpathconf(fd, "PC_VDISABLE"))
                termios.tcsetattr(fd, termios.TCSANOW, attrs)
                self._bracketed = sys.stdout.isatty() and os.environ.get("TERM") != "dumb"
                if self._bracketed:
                    sys.stdout.write("\x1b[?2004h")
                    sys.stdout.flush()
            except BaseException:
                termios.tcsetattr(fd, termios.TCSANOW, self._old)
                raise
        return self

    def __exit__(self, *exc) -> None:
        if self._old is not None:
            termios.tcsetattr(self._fd, termios.TCSANOW, self._old)
            if self._bracketed:
                sys.stdout.write("\x1b[?2004l")
                sys.stdout.flush()

    def _feed(self, text: str) -> None:
        """Decode CSI and SS3 sequences even if split between reads."""
        for ch in text:
            if self._sequence == "\x1b" and ch not in "[O":
                if not self._pasting:
                    self._keys.append("escape")
                self._sequence = ""
            if ch == "\x1b":
                self._sequence = ch
                self._deadline = time.monotonic() + .12
                continue
            if self._sequence:
                self._sequence += ch
                if len(self._sequence) < 3 or not ("@" <= ch <= "~"):
                    if len(self._sequence) > 32:
                        self._sequence = ""
                    continue
                key = self._VT.get("[" + self._sequence[2:])
                self._sequence = ""
                if key in ("paste", "end-paste"):
                    self._pasting = key == "paste"
                elif key and not self._pasting:
                    self._keys.append(key)
            elif self._pasting:
                # A single read may contain the entire paste, including its end.
                if ch == "?":
                    self._keys.append("literal-?")
                elif ch.isprintable() or ch.isspace():
                    self._keys.append(" " if ch.isspace() else ch)
            else:
                self._keys.append(ch)

    def _read(self) -> None:
        if not self.c.interactive:
            return
        if WINDOWS:
            while msvcrt.kbhit() and len(self._keys) < 4096:
                ch = msvcrt.getwch()
                if self._extended:
                    self._keys.append(self._WIN.get(ch, ""))
                    self._extended = False
                elif ch in ("\x00", "\xe0"):
                    self._extended = True
                else:
                    self._keys.append("escape" if ch == "\x1b" else ch)
        elif self._fd is not None:
            # TextIOWrapper may read ahead, hiding additional keys from select.
            if select.select([self._fd], [], [], 0)[0]:
                data = os.read(self._fd, 4096)
                self._feed(self._decode.decode(data) if data else "\x04")
            elif self._sequence and time.monotonic() >= self._deadline:
                if self._sequence == "\x1b" and not self._pasting:
                    self._keys.append("escape")
                self._sequence = ""

    def _edit(self, key: str) -> None:
        c = self.c
        i = c.cursor
        left, right = c.buffer[:i], c.buffer[i:]
        if key in ("prev", "next"):
            if self._hidx == len(self.history):
                self._draft = c.buffer, i
            delta = -1 if key == "prev" else 1
            self._hidx = min(len(self.history), max(0, self._hidx + delta))
            if self._hidx == len(self.history):
                c.buffer, c.cursor = self._draft
            else:
                c.buffer = self.history[self._hidx]
                c.cursor = len(c.buffer)
            return
        if key in ("home", "\x01"):
            c.cursor = 0
        elif key in ("end", "\x05"):
            c.cursor = len(c.buffer)
        elif key in ("left", "\x02"):
            c.cursor = max(0, i - 1)
        elif key in ("right", "\x06"):
            c.cursor = min(len(c.buffer), i + 1)
        elif key in ("up", "down", "activity", "workers", "findings", "questions", "escape"):
            c.navigate(key)
        else:
            if key in ("\x08", "\x7f"):
                left = left[:-1]
            elif key == "del":
                right = right[1:]
            elif key == "\x15":  # Ctrl+U
                left = ""
            elif key == "\x0b":  # Ctrl+K
                right = ""
            elif key == "\x17":  # Ctrl+W
                left = left[:left.rstrip().rfind(" ") + 1]
            elif key == "\t" and not right and left.startswith("/"):
                matches = [cmd for cmd in COMMANDS if cmd.startswith(left.lower())]
                if matches:
                    left = matches[0] + " " if len(matches) == 1 else os.path.commonprefix(matches)
            elif len(key) == 1 and key.isprintable():
                # A paste can contain thousands of characters per read.
                run = [key]
                while self._keys and len(self._keys[0]) == 1 and self._keys[0].isprintable():
                    run.append(self._keys.popleft())
                left += "".join(run)
            c.buffer = left + right
            c.cursor = len(left)

    def poll(self) -> str | None:
        if not self._keys:
            self._read()
        if not self._keys:
            return None
        result = None
        menu = self.c.menu_key if callable(getattr(type(self.c), "menu_key", None)) else None
        while self._keys:
            ch = self._keys.popleft()
            recalling = (ch in ("prev", "next") and self._hidx < len(self.history)
                         and self.c.buffer == self.history[self._hidx])
            if menu and not recalling and ch in self._MENU and menu(self._MENU[ch]):
                continue
            if menu and ch == "?" and not self.c.buffer:
                self.c.buffer = "/help"
                ch = "\n"
            if ch in ("\r", "\n"):
                result = self.c.buffer
                if result.strip():
                    self.history.append(result)
                    del self.history[:-200]
                self._hidx = len(self.history)
                self.c.buffer, self.c.cursor = "", 0
                break
            if ch in ("\x03", "\x04"):
                self.interrupted = ch == "\x03"
                result = ch if self.interrupted else "/quit"
                break
            self._edit("?" if ch == "literal-?" else ch)
        self.c.draw_bottom()
        return result


# --------------------------------------------------------------------------
# chrome
# --------------------------------------------------------------------------


# Paint whole terminal cells, including their line spacing. Block characters
# leave seams in fonts with extra leading. Each row is two SVG units tall.
MARK = (
    "    YYYYYY    ",
    "  YYWWYYYYYY  ",
    " YYYYYYYYWWYY ",
    "YYYYYYYYYYYYYY",
    "   WWKWWKWW   ",
    "    WWWWWW    ",
)
SMALL_MARK = (
    "   YYYY   ",
    " YYWWYYYY ",
    "YYYYYYYYYY",
    "  WKWWKW  ",
    "  WWWWWW  ",
)


def _tiles(row: str) -> str:
    colors = {"Y": 221, "W": 255, "K": 232}

    def fill(match):
        tile = match.group()
        return f"\033[48;5;{colors[tile[0]]}m{' ' * len(tile)}\033[0m"

    return re.sub(r"Y+|W+|K+", fill, row)


def identity(t: Theme, cfg, cols: int, *, large: bool = False, welcome: bool = False) -> list[str]:
    from . import __version__

    provider = ("Offline demo" if cfg.demo else "Mock · live tools" if cfg.provider == "mock"
                else cfg.provider + " · " + cfg.model_work)
    from .config import PLANS
    if cfg.provider in PLANS:
        provider = cfg.model_work + (f" · {cfg.effort}" if cfg.effort else "")
    title = t.bold(t.white("Mycelia")) + t.dim("  v" + __version__)
    if welcome:
        provider = "Custom goals · " + provider
    if cols < 44 or not t.on:
        return [title, t.gold(clip(clean(provider), cols))]
    mark = MARK if large else SMALL_MARK
    metadata = t.gold(provider) + t.dim(f"  ·  {cfg.max_workers} workers")
    directory = os.path.normpath(str(cfg.run_dir))
    if not os.path.isabs(directory):
        directory = os.path.join(".", directory)
    details = [title, metadata, t.dim("Synthetic records" if cfg.sample else directory)]
    if welcome:
        details = [title, t.dim(clip(clean(provider), cols)), t.gold("Study 17 · GPT-6-Luna High")]
    details.insert(0, "")
    width = cols - len(mark[0]) - 3
    logo = [_tiles(row) for row in mark]
    return [row + "   " + clip(details[i], width) if i < len(details) else row
            for i, row in enumerate(logo)]


def banner(t: Theme, goal: str, cfg, n_tools: int, n_avail: int, run_dir: str) -> list[str]:
    """Scrolling version for plain terminals, log files and pipelines."""
    cols = width() - 1
    header = identity(t, cfg, cols) if _unicode_ok() else [f"Mycelia   {cfg.provider}"]
    limit = f"up to {cfg.max_cycles} cycles" if cfg.max_cycles else "continuous"
    from .config import PLANS
    allowance = PLANS.get(cfg.provider) or f"${cfg.budget_usd:.2f} budget"
    return ["", *header, "", t.white("  > " + goal),
            t.grey(f"    {n_avail}/{n_tools} tools available · {allowance} · {limit}"),
            t.dim("    " + run_dir), ""]


# The command picker, /help, and tab completion share one vocabulary.
# A trailing angle-bracket argument is required. Square brackets are optional.
COMMAND_HELP = {
    "/findings": "Browse results and sources",
    "/status": "View progress and spend",
    "/pause": "Pause after this cycle",
    "/resume": "Continue automatically",
    "/quit": "Stop and save the report",
    "/next": "Run one cycle while paused",
    "/focus <subject>": "Pin a topic for the next planning turn",
    "/review [verdict]": "Read recent decisions and their reasons",
    "/inspect <id>": "Open a finding with its source and tool excerpt",
    "/activity": "Return to the live transcript",
    "/workers": "See running, queued and recent jobs",
    "/questions": "Browse open questions",
    "/ask <question>": "Ask about the evidence already collected",
    "/nofocus": "Release the pinned topic",
    "/constrain <rule>": "Add a standing rule for the planner",
    "/rules": "List standing rules",
    "/drop <n>": "Remove a standing rule",
    "/board": "Read admitted findings",
    "/cands": "List candidate molecules",
    "/skills": "List admitted skills",
    "/model [name]": "Show or change the model, like Claude Code",
    "/effort [level]": "Show or change ChatGPT reasoning effort",
    "/tools": "List available tools by role",
    "/report": "Save report.md now",
    "/dossier": "Show decision posture; save dossier and evidence ledger",
    "/adjudicate <id> <ruling> <note>": "Record an expert ruling on admitted counter-evidence",
    "/help": "Show commands and shortcuts",
}
COMMANDS = tuple(name.split()[0] for name in COMMAND_HELP)


def main_commands(paused: bool):
    return ("/findings", "/status", "/resume" if paused else "/pause", "/quit")


def help_lines(*, paused: bool, dashboard: bool, expanded: bool):
    if expanded:
        yield "  All commands"
        for name, desc in COMMAND_HELP.items():
            yield f"    {name:<23}{desc}"
        return
    yield "  Type a direction to guide the next cycle, or let Mycelia run."
    if paused:
        yield "  Work is paused. Use /resume to continue automatically."
    yield ""
    for name in main_commands(paused):
        yield f"    {name:<14}{COMMAND_HELP[name]}"
    if paused:
        yield f"    {'/next':<14}{COMMAND_HELP['/next']}"
    if dashboard:
        yield ""
        yield "    F1 Activity    F2 Workers    F3 Findings    F4 Questions"
        yield "    ↑ ↓ Select     Enter Open    Esc Back       PgUp/PgDn Scroll"
    yield ""
    yield "    /help all     More commands"
