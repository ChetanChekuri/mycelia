"""Responsive VT dashboard. Frame construction is independent of stdout."""
from __future__ import annotations

import shutil
import sys
import textwrap
import time
from collections import deque

from .ui import COMMAND_HELP, SGR, Console, cells, clean, clip, edit_window, identity, main_commands, wrap_styled

VIEWS = ("activity", "workers", "findings", "questions")
# Keep the alternate screen readable on light as well as dark terminal themes.
CANVAS = "\033[38;5;255;48;5;232m"


def wrap_row(text, width, prefix=None):
    """Wrap a styled row to cells, keeping its leading indent on continuation lines."""
    plain = SGR.sub("", str(text))
    if prefix is None:
        lead = len(plain) - len(plain.lstrip(" "))
        prefix = " " * min(lead, max(0, width // 3))
    return wrap_styled(str(text), width, prefix=prefix)


def artifact_stance(art):
    data = art.data or {}
    stance = str(data.get("stance") or (
        "opposes" if str(getattr(art.provenance, "agent", "")).lower() == "redteam" else "supports"
    )).lower()
    return stance if stance in ("supports", "opposes", "qualifies", "context") else "context"


def claim_text(data):
    claim = data.get("claim") if isinstance(data.get("claim"), dict) else {}
    return " · ".join(clean(claim.get(k)) for k in ("subject", "predicate", "object") if claim.get(k))


def pair(left, right, width):
    """Keep the right-hand value aligned, truncating the label first."""
    left = clip(left, width - cells(right) - 1)
    return left + " " * max(0, width - cells(left) - cells(right)) + right


def duration(seconds):
    minutes, seconds = divmod(max(0, int(seconds)), 60)
    hours, minutes = divmod(minutes, 60)
    return (f"{hours}:" if hours else "") + f"{minutes:02}:{seconds:02}"


class Dashboard(Console):
    def __init__(self, theme, harness):
        super().__init__(theme)
        self.h = harness
        self.view = VIEWS[0]
        self.feed = deque(maxlen=600)
        self.panel = []
        self.offset = 0
        self.page = 8
        self.page_width = 72
        self.previous = []
        self.size = None
        self.open = False
        self.notice = ""
        self.until = 0.0
        self.refresh_at = 0.0
        self.last_edit = None
        self.selection = 0
        self.query = ""
        self.record_id = None
        self.record_range = None
        self.jobs = {}
        self.reviewing = False
        self.prompt_row = 1

    def start(self):
        self.open = True
        sys.stdout.write("\033[?1049h" + CANVAS + "\033[2J\033[H")
        sys.stdout.flush()

    def finish(self):
        if self.open:
            self.open = False
            sys.stdout.write("\033[0m\033[?25h\033[?1049l")
            sys.stdout.flush()

    def navigate(self, action):
        self.refresh_at = 0.0
        if action in ("up", "down"):
            if self.view == "findings" and not self.panel:
                self._move_record(max(1, self.page // 4) * (-1 if action == "up" else 1))
                return
            backwards = self.view == "activity" and not self.panel
            self.offset = max(0, self.offset + (self.page if (action == "up") == backwards else -self.page))
            return
        if action == "escape" and self.view == "findings" and self.panel:
            action = "findings"
        self.view = action if action in VIEWS else "activity"
        if self.view != "findings":
            self.record_id = None
        self.offset = 0
        self.panel.clear()

    def begin_command(self, line):
        cmd = line.split()[0].lower()
        self.navigate("findings" if self.view == "findings" and cmd == "/inspect" else "activity")
        if not cmd.startswith("/"):
            self.append(self.t.echo(" ❯ " + clean(line) + " "))
        if cmd in ("/help", "/h", "/?", "/review", "/inspect", "/status", "/board",
                   "/tools", "/rules", "/skills", "/cands", "/candidates", "/dossier",
                   "/adjudicate"):
            self.panel.append(self.t.gold(line) + self.t.dim("    Esc to return"))

    def alert(self, text):
        self.refresh_at = 0.0
        self.notice, self.until = text, time.monotonic() + 3

    def print(self, *parts):
        # Only command output goes to the panel. Live events keep arriving
        # behind it, so reading /help or /review never stops the harness.
        text = " ".join(str(p) for p in parts)
        if self.panel:
            self.panel.append(text)
        elif self.view != "activity":
            self.notice, self.until = text, time.monotonic() + 3
        else:
            self.append(text)

    def append(self, text):
        self.refresh_at = 0.0
        if self.view == "activity" and self.offset and not self.panel:
            self.offset += 1
        self.feed.append([text])

    def event(self, ev):
        """A job owns a single updating row, so tool calls don't bury the work."""
        t, k, text, data = self.t, ev.kind, clean(ev.text), ev.data or {}
        if k == "boot":
            self.append(t.gold("● ") + t.grey("Opening research questions…"))
            self.opening = self.feed[-1]
        elif k == "brief":
            from .brief import brief_lines, brief_path_text
            self.append(t.gold("● ") + t.white("How the question was read ") + t.dim(brief_path_text(data)))
            for label, value, src in brief_lines(data):
                self.append(t.dim(f"  {label}: ") + t.grey(value) + ("" if src == "question" else t.dim(f" ({src})")))
            for chk in data.get("required_checks") or []:
                self.append(t.dim("  check: ") + t.grey(chk))
        elif k == "seeded":
            heading = t.gold("● ") + t.grey(text)
            if getattr(self, "opening", None):
                self.opening[0] = heading
                self.refresh_at = 0.0
            else:
                self.append(heading)
        elif k == "cycle":
            self.jobs.clear()
            self.reviewing = False
            self.append("")
            self.append(t.gold("● ") + t.bold(t.white(text.capitalize())))
        elif k == "dispatch":
            self.append(t.dim("  ⎿  " + text))
        elif k == "job_start":
            self.append("")
            self.jobs[ev.job.id] = self.feed[-1]
            self._job_line(ev.job, "Working")
        elif k == "job_tool":
            self._job_line(ev.job, text.partition("(")[0])
        elif k in ("job_done", "job_cancelled", "job_fail"):
            outcome = {"job_done": f"{ev.job.elapsed:.1f}s", "job_cancelled": "Cancelled",
                       "job_fail": "Failed"}[k]
            if k == "job_done" and self.h.cfg.demo and not ev.job.artifacts:
                outcome = ev.job.note + "  ·  " + outcome
            self._job_line(ev.job, outcome, finished=True)
            if k != "job_done":
                self.append(t.gold("      ⎿  " + text))
        elif k == "verdict":
            if not self.reviewing:
                self.reviewing = True
                self.append("")
                self.append(t.gold("● ") + t.bold(t.white("Evidence review")))
            state = data["verdict"]
            label = {"admit": "✓ Admitted", "defer": "◷ Deferred", "reject": "× Rejected"}[state]
            self.append("    " + t.verdict(state)(label.ljust(14)) +
                        t.white(clean(data["title"]).ljust(18)) + t.grey("  " + clean(data["reason"])))
        elif k == "error":
            self.append(t.warning("! " + text))
        elif k == "ask_answer":
            self.append(t.echo(" ❯ " + clean(data["question"]) + " "))
            for part in textwrap.wrap(text, max(20, self.page_width - 4)):
                self.append(t.white("  " + part))
        elif k == "conclusion":
            from .blackboard import conclusion_view
            v = conclusion_view(data)
            w = max(20, self.page_width - 4)
            self.append("")
            self.append(t.gold("● ") + t.bold(t.white("Conclusion: " + v["label"])))
            for part in textwrap.wrap(v["statement"] or v["note"], w):
                self.append(t.white("  " + part))
            extra = ([("evidence for: " + ", ".join(v["for"]))] if v["for"] else []) \
                + ([("evidence against: " + ", ".join(v["against"]))] if v["against"] else []) \
                + ([("blocking problem: " + v["blocking"])] if v["blocking"] else []) \
                + ([v["note"]] if v["note"] and v["statement"] else [])
            for line in extra:
                for part in textwrap.wrap(line, w):
                    self.append(t.dim("  " + part))
        elif k == "cycle_done":
            self.append("")
            self.append(t.dim("✦  " + text))
        elif k == "plan":
            self.append(t.dim("  ⎿ plan  ") + t.grey(text))
        elif k == "questions":
            self.append(t.dim("  ⎿ ") + t.grey(text))
        elif k == "focus":
            self.append(t.gold("  ↳ focus  ") + t.grey(text))
        elif k == "steer_applied":
            self.append(t.gold("  ↯ steering  ") + t.white(text))
        elif k == "job_strike":
            self.append(t.gold("      ⚠ ") + t.grey(text))
        elif k == "falsify_queued":
            self.append(t.gold("  ⚔ falsify  ") + t.grey(text))
        elif k == "falsify_clear":
            self.append(t.verdict("admit")("  ⚔ survived  ") + t.grey(text))
        elif k == "falsify_challenge":
            self.append(t.warning("  ⚔ challenge  ") + t.white(text))
        elif k == "falsify_invalid":
            self.append(t.warning("  ⚠ falsify  ") + t.grey(text))
        elif k == "falsify_grace":
            self.append(t.gold("  ⚔ falsify  ") + t.grey(text))
        elif k == "adjudication":
            d = data or {}
            self.append(t.gold("  ⚖ ruling  ") + t.white(
                f"{d.get('ruling', '')} on {d.get('challenge', '')}") + t.grey("  " + str(d.get("note", ""))))
        else:
            self.append(t.grey("   " + text))

    def _job_line(self, job, note, finished=False):
        row = self.jobs.get(job.id)
        if row is None:
            return
        t = self.t
        icon = t.dim("✓ ") if finished else t.gold("· ")
        if finished and job.status != "done":
            icon = t.warning("× ")
        row[0] = ("    " + icon + t.white(job.role.capitalize().ljust(13)) +
                  t.grey(clean(job.objective)) + t.dim("  " + note))
        self.refresh_at = 0.0

    def _move_record(self, delta):
        records = self.h.bb.recent_artifacts(60)
        if not records:
            return
        # Anchor the selection by ID even as new results arrive above it.
        index = next((i for i, a in enumerate(records) if a.id == self.record_id), 0)
        self.record_id = records[min(len(records) - 1, max(0, index + delta))].id
        self.refresh_at = 0.0

    def _matches(self):
        if self.buffer != self.query:
            self.selection, self.query = 0, self.buffer
        query = self.query.lower()
        if not query.startswith("/"):
            return []
        primary = [(cmd, COMMAND_HELP[cmd]) for cmd in main_commands(self.h.paused)
                   if cmd.startswith(query)]
        if query.startswith("/inspect "):
            options = [(f"/inspect {a.id}", clean(a.title)) for a in self.h.bb.recent_artifacts(60)]
        elif query.startswith("/review "):
            options = [("/review " + v, "Show matching records")
                       for v in ("admit", "defer", "reject", "pending")]
        else:
            primary_names = {name for name, _ in primary}
            inactive = {"/resume", "/next"} if not self.h.paused else {"/pause"}
            options = primary + [(name, desc) for name, desc in COMMAND_HELP.items()
                                 if name.lower().startswith(query) and name not in primary_names
                                 and name not in inactive]
        return [(name, desc) for name, desc in options if name.lower().startswith(query)]

    def menu_key(self, key):
        if not self.buffer and self.view == "findings" and not self.panel:
            if key in ("prev", "next"):
                self._move_record(1 if key == "next" else -1)
                return True
            if key == "enter" and self.record_id:
                self.buffer = "/inspect " + self.record_id
                self.cursor = len(self.buffer)
                return False
        matches = self._matches()
        if key == "escape" and self.buffer.startswith("/"):
            self.buffer, self.cursor, self.query = "", 0, ""
            return True
        if not matches:
            return False
        self.refresh_at = 0.0
        if key == "enter" and self.query.lower() in ("/q", "/h"):
            return False
        if key in ("prev", "next"):
            if len(matches) == 1 and matches[0][0].split()[0] == self.query.lower():
                return False
            self.selection = (self.selection + (1 if key == "next" else -1)) % len(matches)
            return True
        choice = matches[self.selection % len(matches)][0]
        if key == "enter" and self.buffer.lower() == "/review " and not self.selection:
            return False
        if key == "enter" and self.buffer.lower() != choice and choice in ("/quit", "/resume", "/next"):
            # Require a second Enter for commands that start or stop work.
            key = "tab"
        needs_arg = "<" in choice
        command = choice.split(" <")[0].split(" [")[0]
        self.buffer = command + (" " if needs_arg or (key == "tab" and "[" in choice) else "")
        self.cursor = len(self.buffer)
        return key == "tab" or needs_arg

    def _picker(self, w, limit):
        matches = self._matches()
        if not matches or not limit:
            return []
        self.selection %= len(matches)
        first = min(max(0, self.selection - limit + 2), max(0, len(matches) - limit))
        result = []
        column = max(len(name) for name, _ in matches) + 4
        for i in range(first, min(len(matches), first + limit)):
            name, desc = matches[i]
            if i == self.selection:
                row = " ❯ " + name.ljust(column) + desc + " "
                result.append(self.t.selected(clip(row, w).ljust(w)))
            else:
                result.append("   " + self.t.white(name.ljust(column)) + self.t.dim(desc))
        return result

    def _header(self, snap, w, rows):
        t, cfg, b = self.t, self.h.cfg, snap["budget"]
        header = identity(t, cfg, w, large=rows >= 30 and w >= 68)
        if rows < 20:
            header = [t.bold(t.white("Mycelia")) + t.dim("  ·  " + ("Offline demo" if cfg.demo else cfg.provider))]
        phase = snap["phase"]
        icon = "Ⅱ" if phase == "paused" else "✳✴✶✷✸✷✶✴"[int(snap["board"]["elapsed_s"] * 5) % 8]
        status = t.gold(icon + " " + phase.capitalize())
        if self.h.stop_reason:
            status = t.gold("Stopping…")
        elif any(j.get("role") == "redteam" for j in snap.get("active") or []):
            status = t.gold("⚔ Redteaming")
        elif snap["paused"] and phase != "paused":
            status += t.dim(" · pausing after cycle")
        header[0] = pair(header[0], status, w)
        if len(header) > 1 and w >= 58:
            header[1] = pair(header[1], t.grey(duration(snap["board"]["elapsed_s"])), w)
        if len(header) > 2 and w >= 62:
            usage = f"${b['spent_usd']:.4f} / ${b['budget_usd']:.2f}"
            if b.get("subscription"):
                usage = f"{b.get('plan') or 'plan'}  ·  {b['calls']} calls"
            header[2] = pair(header[2], t.dim(usage), w)
        if rows >= 23:
            header.append("")
        if not self.panel and self.view == "activity":
            prompt = " ❯ " + clean(self.h.goal)
            header += [t.echo(clip(prompt, w).ljust(w))]
        elif not self.panel:
            if w < 48:
                header.append(t.gold(self.view.title()) + t.dim("   Esc back"))
            else:
                header.append("   ".join(t.gold("F" + str(i) + " " + name.title())
                                         if self.view == name else t.dim(name.title())
                                         for i, name in enumerate(VIEWS, 1)))
        if rows >= 18:
            header.append("")
        return header

    def _summary_line(self, s, w):
        t, cfg = self.t, self.h.cfg
        cycle = str(s["cycle"]) + (f"/{cfg.max_cycles}" if cfg.max_cycles else "")
        focus = s["steering"]["focus"]
        left = t.gold("  ↳ " + clean(focus)) if focus else ""
        if not left and not s["paused"] and w >= 76 and s["running"]:
            left = t.gold("● ") + t.dim("Automatic")
        if s["active"] or s["queued"]:
            right = f"{len(s['active'])} running · {len(s['queued'])} queued"
        else:
            v = s["board"]["verdicts"]
            right = f"{v.get('admit', 0)} admitted · {s['board']['frontier_open']} open"
        if w >= 60:
            right = "Cycle " + cycle + "  ·  " + right
        if w >= 76:
            f = s.get("falsification") or {}
            if f.get("questions"):
                right += f"  ·  ⚔ {f.get('closed', 0)}/{f['questions']} closed"
        if w >= 98 and s["board"].get("adjudications"):
            n = s["board"]["adjudications"]
            right += f"  ·  ⚖ {n} ruling" + ("s" if n != 1 else "")
        if w >= 84:
            right += f"  ·  {s['budget']['tokens_in'] + s['budget']['tokens_out']:,} tokens"
        return pair(left, t.grey(right), w)

    def _content(self, s, w):
        t = self.t
        if self.panel:
            result = []
            for row in self.panel:
                result.extend(wrap_row(row, w))
            return result
        if self.view == "workers":
            rows = [t.dim("   ROLE          STATUS     TIME    TASK" if w >= 54 else "   ROLE          STATUS     TIME")]
            for j in s["active"] + s["queued"] + s["recent"]:
                state = j["status"]
                paint = {"done": t.white, "failed": t.warning, "running": t.gold}.get(state, t.dim)
                label = "queued" if state == "pending" else state
                elapsed = j["elapsed"]
                age = "—" if label == "queued" else (f"{elapsed:.1f}s" if elapsed < 60 else duration(elapsed))
                title = paint(f"●  {j['role']:<14}{label:<11}") + t.grey(f"{age:<8}")
                task = t.white(clean(j["objective"]))
                if w < 54:
                    rows.extend([title, "   " + task])
                else:
                    rows.append(title + task)
                calls = f"{j['steps']} tool call" + ("s" if j["steps"] != 1 else "")
                rows.append(t.dim(f"   {j['id']}  ·  {calls}  ·  {clean(j['note'])}".rstrip(" ·")))
            return rows if len(rows) > 1 else [t.grey("Waiting for the first jobs…")]
        if self.view == "findings":
            rows = []
            records = self.h.bb.recent_artifacts(60)
            if records and not any(a.id == self.record_id for a in records):
                self.record_id = records[0].id
            for a in records:
                start = len(rows)
                selected = self.record_id == a.id
                paint = t.verdict(a.verdict)
                if selected:
                    title = f" ❯ {a.verdict:<9}" + clean(a.title)
                    rows.append(t.selected(pair(title, a.id + " ", w)))
                else:
                    title = paint(f"   {a.verdict:<9}") + t.white(clean(a.title))
                    rows.append(pair(title, t.dim(a.id + " "), w))
                data = a.data or {}
                stance = artifact_stance(a)
                stance_paint = {"supports": t.white, "opposes": t.warning,
                                "qualifies": t.gold, "context": t.dim}.get(stance, t.dim)
                meta = [stance_paint(stance)]
                if "quote_verified" in data:
                    meta.append(t.verdict("admit")("✓ quote verified") if data.get("quote_verified")
                                else t.warning("✗ quote unverified"))
                elif data.get("quote"):
                    meta.append(t.dim("quote present"))
                claim = claim_text(data)
                if claim:
                    meta.append(t.grey(claim))
                if data.get("challenge_target"):
                    meta.append(t.gold("challenge → " + clean(data["challenge_target"])))
                rows.extend(wrap_row("   " + " · ".join(meta), w))
                rows.extend(wrap_row(t.grey("   " + clean(a.verdict_reason or "Awaiting review")), w))
                rows.extend(wrap_row(t.dim("   " + clean(a.provenance.source or "Unspecified")), w))
                if selected:
                    self.record_range = (start, len(rows))
                rows.append("")
            return rows or [t.grey("Findings will appear as workers return records.")]
        if self.view == "questions":
            rows = []
            for q in self.h.bb.open_questions()[:60]:
                rows.append(t.gold(q.id) + t.dim(f"   priority {q.priority:.2f}"))
                rows.extend(t.white(part) for part in textwrap.wrap(clean(q.text), w))
                rows.append("")
            return rows or [t.grey("No open questions.")]
        return self.feed

    def frame(self, snap, cols, rows):
        t, w = self.t, max(1, cols - 4)
        head = self._header(snap, w, rows) if rows >= 10 else []
        picker = self._picker(w, min(6, max(0, rows - len(head) - 7)))
        self.prompt_row = max(1, rows - 2 - len(picker))
        height = max(1, rows - len(head) - len(picker) - 5)
        self.page = max(1, height - 1)
        self.page_width = w
        self.record_range = None
        data = self._content(snap, w)
        moving = not self.panel and self.view == "activity"
        if moving:
            flat = []
            for row in data:
                text = row[0] if isinstance(row, list) else str(row)
                flat.extend(wrap_row(text, w))
            data = flat
        if self.record_range:
            first, end = self.record_range
            self.offset = min(first, max(self.offset, end - height))
        self.offset = min(self.offset, max(0, len(data) - height))
        start = max(0, len(data) - height - self.offset) if moving else self.offset
        shown = data[start:start + height]
        head.extend(shown)
        head.extend([""] * (height - len(shown)))
        prompt, caret = edit_window(self.buffer, self.cursor, w - 2)
        line = t.gold("❯ ") + t.white(prompt)
        if not self.buffer:
            final_cycle = self.h.cfg.max_cycles and snap["cycle"] >= self.h.cfg.max_cycles
            line += t.dim("/ for controls" if final_cycle or w < 42 else "Add a direction or type / for controls")
        hint = t.dim("  ? shortcuts    F3 findings    /quit to stop and save")
        if self.view == "findings":
            hint = t.grey("  ↑ ↓ select    Enter details    Esc back")
        elif snap["phase"] == "paused":
            hint = t.gold("  /resume") + t.dim(" automatic    /next one cycle    /quit save")
        if self.panel or (self.offset and self.view != "findings"):
            hint = t.grey("  Esc back    PgUp/PgDn scroll")
        if picker:
            hint = t.dim("  ↑ ↓ select    Tab complete    Enter choose    Esc cancel")
        if self.until > time.monotonic():
            hint = self.notice
        if len(data) > height:
            hint = pair(hint, t.dim(f"{start+1}–{start+len(shown)} / {len(data)}"), w)
        rule = t.rule("─" * w)
        output = head + [self._summary_line(snap, w), rule, line, rule, *picker, hint]
        return ["  " + clip(row, w) for row in output[-rows:]], min(cols, 5 + caret)

    def draw_bottom(self, tick=False):
        if not self.open or not tick:
            return
        size = shutil.get_terminal_size()
        # Keep input responsive while limiting expensive board snapshots and
        # text wrapping to the animation rate when the operator is idle.
        now = time.monotonic()
        edit = (self.buffer, self.cursor, size)
        if now < self.refresh_at and self.last_edit == edit:
            return
        self.refresh_at = now + .18
        self.last_edit = edit
        cols, rows = min(size.columns, 220), min(size.lines, 90)
        frame, x = self.frame(self.h.snapshot(), cols, rows)
        chunks = []
        if size != self.size:
            self.previous = []
            self.size = size
            chunks.append("\033[2J")
        for y, row in enumerate(frame, 1):
            if y > len(self.previous) or row != self.previous[y-1]:
                painted = row.replace("\033[0m", "\033[0m" + CANVAS)
                chunks.append(f"\033[{y};1H\033[2K{painted}\033[0m" + CANVAS)
        self.previous = frame
        if chunks or self.cursor != getattr(self, "_old_cursor", None):
            self._old_cursor = self.cursor
            sys.stdout.write("\033[?25l" + "".join(chunks) + f"\033[{self.prompt_row};{x}H\033[?25h")
            sys.stdout.flush()
