"""Terminal primitives: colour, a non-blocking line editor, and a sticky prompt.

The requirement is that the loop keeps printing while you type, and your
half-typed input survives. `input()` cannot do that, so we read the keyboard a
character at a time and own the redraw: events scroll upward, the bottom line
is always the prompt plus whatever you have typed.

Windows uses msvcrt; POSIX uses termios in cbreak mode. No dependencies.
"""

from __future__ import annotations

import os
import shutil
import sys
import time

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
        return f"\033[{code}m{s}\033[0m" if self.on else s

    def dim(self, s):      return self._w("2;37", s)
    def grey(self, s):     return self._w("38;5;245", s)
    def white(self, s):    return self._w("97", s)
    def bold(self, s):     return self._w("1", s)
    def cyan(self, s):     return self._w("38;5;80", s)
    def teal(self, s):     return self._w("38;5;43", s)
    def green(self, s):    return self._w("38;5;78", s)
    def yellow(self, s):   return self._w("38;5;221", s)
    def orange(self, s):   return self._w("38;5;215", s)
    def red(self, s):      return self._w("38;5;203", s)
    def violet(self, s):   return self._w("38;5;141", s)
    def blue(self, s):     return self._w("38;5;111", s)


def _supports_colour() -> bool:
    if os.environ.get("NO_COLOR"):
        return False
    if not sys.stdout.isatty():
        return False
    if WINDOWS:
        try:
            import ctypes

            k = ctypes.windll.kernel32
            # ENABLE_VIRTUAL_TERMINAL_PROCESSING on stdout
            k.SetConsoleMode(k.GetStdHandle(-11), 7)
            return True
        except Exception:
            return False
    return True


def width(default: int = 100) -> int:
    try:
        return max(60, min(shutil.get_terminal_size().columns, 200))
    except Exception:
        return default


SPINNER = "⠋⠙⠹⠸⠼⠴⠦⠧⠇⠏"
ASCII_SPINNER = "|/-\\"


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
        self._bottom_drawn = False
        self._status = ""
        self._spin = 0
        self._unicode_ok = _unicode_ok()
        # Piping to a file or another process means \r is not a cursor move, so
        # a sticky prompt would smear redraws through the log. Fall back to
        # plain sequential output.
        self.interactive = sys.stdout.isatty()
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
        line = self.t.teal(self.prompt) + self.buffer
        plain_len = len(self.prompt) + len(self.buffer)

        if status:
            room = cols - plain_len - 4
            if room > 20:
                tail = f"{spin} {status}"[:room]
                pad = " " * max(1, room - len(tail) + 1)
                line += pad + self.t.dim(tail)

        if self.t.on:
            sys.stdout.write(self.CLEAR_LINE + line)
        else:
            sys.stdout.write("\r" + line[: cols - 1])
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
    """Non-blocking character reader with a tiny line editor and history."""

    def __init__(self, console: Console) -> None:
        self.c = console
        self.history: list[str] = []
        self._hidx = 0
        self._old: object | None = None
        self.interrupted = False

    def __enter__(self) -> "Keyboard":
        if not WINDOWS and sys.stdin.isatty():
            self._old = termios.tcgetattr(sys.stdin.fileno())
            tty.setcbreak(sys.stdin.fileno())
        return self

    def __exit__(self, *exc) -> None:
        if not WINDOWS and self._old is not None:
            termios.tcsetattr(sys.stdin.fileno(), termios.TCSADRAIN, self._old)

    # ------------------------------------------------------------------

    def _getch(self) -> str | None:
        if WINDOWS:
            if not msvcrt.kbhit():
                return None
            ch = msvcrt.getwch()
            if ch in ("\x00", "\xe0"):          # function / arrow prefix
                code = msvcrt.getwch()
                return {"H": "\x1bA", "P": "\x1bB"}.get(code, "")
            return ch
        if not sys.stdin.isatty():
            return None
        if not select.select([sys.stdin], [], [], 0)[0]:
            return None
        ch = sys.stdin.read(1)
        if ch == "\x1b":
            if select.select([sys.stdin], [], [], 0.02)[0]:
                seq = sys.stdin.read(2)
                return {"[A": "\x1bA", "[B": "\x1bB"}.get(seq, "")
            return ""
        return ch

    def poll(self) -> str | None:
        """Returns a finished line, or None. Never blocks."""
        got_input = False
        while True:
            ch = self._getch()
            if ch is None:
                break
            got_input = True

            if ch in ("\r", "\n"):
                line = self.c.buffer
                self.c.buffer = ""
                if line.strip():
                    self.history.append(line)
                    self._hidx = len(self.history)
                self.c.draw_bottom()
                return line

            if ch in ("\x08", "\x7f"):
                self.c.buffer = self.c.buffer[:-1]
            elif ch == "\x03":
                self.interrupted = True
                return "\x03"
            elif ch == "\x04":
                return "/quit"
            elif ch == "\x15":                  # ctrl-u
                self.c.buffer = ""
            elif ch == "\x17":                  # ctrl-w
                self.c.buffer = self.c.buffer.rstrip()
                if " " in self.c.buffer:
                    self.c.buffer = self.c.buffer[: self.c.buffer.rfind(" ") + 1]
                else:
                    self.c.buffer = ""
            elif ch == "\x1bA":                 # up
                if self.history:
                    self._hidx = max(0, self._hidx - 1)
                    self.c.buffer = self.history[self._hidx]
            elif ch == "\x1bB":                 # down
                if self.history:
                    self._hidx = min(len(self.history), self._hidx + 1)
                    self.c.buffer = (
                        self.history[self._hidx] if self._hidx < len(self.history) else ""
                    )
            elif ch == "\t":
                pass
            elif ch.isprintable():
                self.c.buffer += ch

        if got_input:
            self.c.draw_bottom()
        return None


# --------------------------------------------------------------------------
# chrome
# --------------------------------------------------------------------------


def banner(t: Theme, goal: str, cfg, n_tools: int, n_avail: int, run_dir: str) -> list[str]:
    """The opening frame.

    Two jobs beyond looking tidy: state the run's actual configuration so a
    surprising result can be traced to a setting, and teach the colour code
    once, up front, so admit/defer/reject need no explanation later.
    """
    from . import __version__

    cols = min(width(), 96)
    inner = cols - 2
    uni = _unicode_ok()

    if uni:
        tl, tr, bl, br, h, v = "╭", "╮", "╰", "╯", "─", "│"
        glyph, dot, sep = "∴", "●", "·"
    else:
        tl = tr = bl = br = "+"
        h, v, glyph, dot, sep = "-", "|", "*", "o", "-"

    name, tag, ver = "mycelia", "perpetual drug-discovery harness", f"v{__version__}"
    left = f" {glyph} {name}   {tag}"
    right = f"{ver} "
    pad = max(1, inner - len(left) - len(right))

    def row(label: str, body: str) -> str:
        return t.dim(f"  {label:<9} ") + body

    model = cfg.model_work or "—"
    gated = n_tools - n_avail
    bar = h * inner

    rows = [
        t.teal(tl + bar + tr),
        t.teal(v)
        + t.bold(t.white(f" {glyph} {name}"))
        + t.dim(f"   {tag}")
        + " " * pad
        + t.grey(right)
        + t.teal(v),
        t.teal(bl + bar + br),
        "",
        row("goal", t.white(goal[: cols - 14])),
        row("provider", f"{cfg.provider} " + t.dim(f"{sep} {model}")),
        row(
            "workers",
            f"{cfg.max_workers} parallel "
            + t.dim(f"{sep} {cfg.jobs_per_cycle} jobs/cycle {sep} budget ${cfg.budget_usd:.2f}"),
        ),
        row(
            "registry",
            t.green(f"{n_avail} available ")
            + t.dim(f"{sep} ")
            + (t.yellow(f"{gated} gated") if gated else t.dim("none gated"))
            + t.dim(" behind a GPU or licence"),
        ),
        row("run dir", t.dim(run_dir)),
        "",
        row(
            "gate",
            t.green(f"{dot} admit") + t.dim(f"   ")
            + t.yellow(f"{dot} defer") + t.dim(f"   ")
            + t.red(f"{dot} reject")
            + t.dim("    scored before it counts"),
        ),
        "",
        t.dim("  it will not stop on its own. ")
        + t.grey(f"type to steer {sep} /help {sep} /quit"),
        "",
    ]
    return rows


HELP = """\
  steering (just type, no slash, to steer)
    <text>              nudge priorities for the next cycle
    /focus <subject>    pin the frontier to a subject; everything else decays
    /nofocus            release the focus
    /constrain <rule>   add a standing rule obeyed by every future prompt
    /rules              list standing rules
    /drop <n>           remove standing rule n
    /ask <question>     answer from the blackboard only, without disturbing the loop

  run control
    /pause  /resume     hold the loop at the next cycle boundary
    /status             full run state
    /board              admitted findings
    /cands              candidate molecules
    /skills             induced skills
    /questions          the open frontier
    /tools              the registry, by role
    /report             write report.md now
    /quit               stop and write the report
"""
