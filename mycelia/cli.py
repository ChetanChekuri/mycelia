"""The terminal app.

Events are produced on the loop thread and pushed through a queue so that all
rendering happens on the UI thread. The UI thread never blocks: it polls the
keyboard, drains the queue, redraws the bottom line, sleeps ~80 ms, repeats.
"""

from __future__ import annotations

import argparse
import queue
import sys
import time
from pathlib import Path

from .config import PRESETS, Config
from .loop import Event, Harness
from .tools import build_registry
from .ui import HELP, Console, Keyboard, Theme, banner, width


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="mycelia",
        description="A steerable, perpetual agent harness for computational drug discovery.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "examples:\n"
            "  py -m mycelia --provider mock \"find a tractable target for Crohn disease\"\n"
            "  py -m mycelia --provider deepseek --workers 8 --budget 2 \"...\"\n"
            "  py -m mycelia --list-tools\n"
        ),
    )
    p.add_argument("goal", nargs="*", help="the research goal; prompted for if omitted")
    p.add_argument(
        "--provider",
        default=None,
        choices=sorted(PRESETS),
        help="model backend (default: mock, which needs no API key)",
    )
    p.add_argument("--model", default=None, help="override the model id for all three roles")
    p.add_argument("--plan-model", default=None, help="use a stronger model for planning only")
    p.add_argument("--workers", type=int, default=None, help="parallel workers (default 6)")
    p.add_argument("--jobs", type=int, default=None, help="jobs planned per cycle")
    p.add_argument("--steps", type=int, default=None, help="max tool calls per job")
    p.add_argument("--budget", type=float, default=None, help="spend cap in USD (default 5)")
    p.add_argument("--temperature", type=float, default=None)
    p.add_argument("--induce-every", type=int, default=None, help="cycles between skill induction")
    p.add_argument("--cycle-pause", type=float, default=None, help="seconds between cycles")
    p.add_argument("--run-dir", default=None, help="where to write runs (default ./runs)")
    p.add_argument(
        "--allow-code-exec",
        action="store_true",
        help="enable python_exec. Read the security note in tools/compute.py first.",
    )
    p.add_argument("--no-cache", action="store_true", help="disable the HTTP response cache")
    p.add_argument("--no-color", action="store_true")
    p.add_argument("--list-tools", action="store_true", help="print the registry and exit")
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    theme = Theme(enabled=not args.no_color)

    if args.list_tools:
        return _list_tools(theme, args.allow_code_exec)

    overrides: dict = {}
    if args.workers is not None:
        overrides["max_workers"] = max(1, args.workers)
    if args.jobs is not None:
        overrides["jobs_per_cycle"] = max(1, args.jobs)
    if args.steps is not None:
        overrides["max_job_steps"] = max(1, args.steps)
    if args.budget is not None:
        overrides["budget_usd"] = max(0.01, args.budget)
    if args.temperature is not None:
        overrides["temperature"] = args.temperature
    if args.induce_every is not None:
        overrides["induce_every"] = max(1, args.induce_every)
    if args.cycle_pause is not None:
        overrides["cycle_pause"] = max(0.0, args.cycle_pause)
    if args.run_dir:
        overrides["run_dir"] = Path(args.run_dir)
    if args.no_cache:
        overrides["http_cache"] = False

    try:
        cfg = Config.load(provider=args.provider, **overrides)
    except SystemExit as exc:
        print(theme.red("configuration error:"), exc, file=sys.stderr)
        return 2

    if args.model:
        cfg.model_plan = cfg.model_work = cfg.model_crit = args.model
    if args.plan_model:
        cfg.model_plan = args.plan_model

    goal = " ".join(args.goal).strip()
    if not goal:
        print(theme.teal("what should it work on?"))
        print(theme.dim("  e.g. find a tractable small-molecule target for Crohn disease"))
        try:
            goal = input(theme.teal("› ")).strip()
        except (EOFError, KeyboardInterrupt):
            return 1
        if not goal:
            print(theme.red("no goal given."))
            return 1

    return App(goal, cfg, theme, allow_code_exec=args.allow_code_exec).run()


def _list_tools(theme: Theme, allow_exec: bool) -> int:
    reg = build_registry(allow_code_exec=allow_exec)
    rows = reg.inventory()
    avail = sum(1 for r in rows if r["available"])
    print(theme.bold(f"\n  {len(rows)} tools registered, {avail} available\n"))
    cat = ""
    for r in rows:
        if r["category"] != cat:
            cat = r["category"]
            print(theme.teal(f"  {cat.replace('_', ' ')}"))
        mark = theme.green("  ✓") if r["available"] else theme.dim("  ·")
        line = f"{mark} {r['name']:<28}" + theme.dim(f"roles: {r['roles']}")
        if not r["available"]:
            line += theme.dim(f"\n      needs: {r['requires']}")
        print(line)
    print()
    print(theme.dim("  roles see only their own tools, which is why the counts below are small:"))
    for role in ("literature", "target", "structure", "chem", "clinical", "compute"):
        print(theme.dim(f"    {role:<11} {len(reg.for_role(role))} tools"))
    print()
    return 0


# ==========================================================================


class App:
    def __init__(self, goal: str, cfg: Config, theme: Theme, *, allow_code_exec: bool) -> None:
        self.t = theme
        self.cfg = cfg
        self.goal = goal
        self.q: "queue.Queue[Event]" = queue.Queue()
        self.console = Console(theme)
        self.harness = Harness(
            goal,
            cfg,
            on_event=self.q.put,
            allow_code_exec=allow_code_exec,
        )
        self.quitting = False
        self._last_interrupt = 0.0

    # ------------------------------------------------------------------

    def run(self) -> int:
        reg = self.harness.registry
        rows = reg.inventory()
        for line in banner(
            self.t,
            self.goal,
            self.cfg,
            len(rows),
            sum(1 for r in rows if r["available"]),
            str(self.harness.run_dir),
        ):
            print(line)

        if self.cfg.provider == "mock":
            print(
                self.t.yellow("  running with the mock model provider.")
                + self.t.dim(" the control flow, tools and UI are real; the reasoning is not.")
            )
            print(
                self.t.dim("  for real work: --provider deepseek (or groq, together, "
                           "openrouter, anthropic, ollama)")
            )
            print()

        self.harness.start()
        code = 0
        try:
            with Keyboard(self.console) as kb:
                self.console.draw_bottom()
                while True:
                    line = kb.poll()
                    if line is not None:
                        if line == "\x03":
                            if not self._confirm_interrupt():
                                break
                        elif line.strip():
                            self.handle(line.strip())
                            if self.quitting:
                                break

                    self.drain()
                    self.console.set_status(self.status_text())
                    self.console.draw_bottom(tick=True)

                    if not self.harness.running and self.q.empty():
                        break
                    time.sleep(0.08)
        except KeyboardInterrupt:
            pass
        finally:
            self.harness.stop("operator quit")
            self.harness.join(timeout=20.0)
            self.drain()
            self.console.finish()
            self.epilogue()
        return code

    def _confirm_interrupt(self) -> bool:
        now = time.time()
        if now - self._last_interrupt < 2.0:
            self.console.print(self.t.red("  interrupted twice — stopping."))
            return False
        self._last_interrupt = now
        self.console.print(
            self.t.yellow("  ctrl-c again within 2s to stop, or type /quit")
        )
        return True

    # ------------------------------------------------------------------ status

    def status_text(self) -> str:
        h = self.harness
        snap = h.snapshot()
        act = snap["active"]
        b = snap["budget"]
        bits = [f"cycle {snap['cycle']}"]
        if h.paused:
            bits.append("PAUSED")
        bits.append(f"{len(act)} running")
        bits.append(f"{snap['board']['frontier_open']} open")
        bits.append(f"${b['spent_usd']:.3f}/${b['budget_usd']:.2f}")
        return " · ".join(bits)

    # ------------------------------------------------------------------ render

    def drain(self) -> None:
        n = 0
        while n < 60:
            try:
                ev = self.q.get_nowait()
            except queue.Empty:
                return
            self.render(ev)
            n += 1

    def render(self, ev: Event) -> None:
        t, c = self.t, self.console
        k = ev.kind
        job = ev.job
        tag = f"{job.role}" if job else ""

        if k == "boot":
            c.print(t.dim("  " + ev.text))
        elif k == "seeded":
            c.print(t.teal("  ● ") + t.white(ev.text))
            for qn in (ev.data or {}).get("questions", [])[:8]:
                c.print(t.dim("      - ") + t.grey(qn[: width() - 10]))
            c.blank()
        elif k == "cycle":
            c.blank()
            c.print(t.bold(t.teal("● " + ev.text)))
        elif k == "plan":
            c.print(t.dim("  ⎿ plan  ") + t.grey(ev.text[: width() - 12]))
        elif k == "questions":
            c.print(t.dim("  ⎿ ") + t.grey(ev.text))
        elif k == "focus":
            c.print(t.violet("  ⎿ focus  ") + t.grey(ev.text))
        elif k == "steer_applied":
            c.print(t.violet("  ↯ steering  ") + t.white(ev.text))
        elif k == "dispatch":
            c.print(t.dim("  ⎿ ") + t.grey(ev.text))
        elif k == "job_start":
            c.print(
                t.blue("  ◇ ") + t.dim(f"[{tag}] ") + t.white(ev.text[: width() - 16])
            )
        elif k == "job_tool":
            c.print(t.dim("      ↳ ") + t.grey(ev.text[: width() - 12]))
        elif k == "job_strike":
            c.print(t.orange("      ⚠ ") + t.grey(ev.text[: width() - 12]))
        elif k == "job_done":
            c.print(t.green("    ✓ ") + t.dim(f"{job.id if job else ''} ") + t.grey(ev.text))
        elif k == "job_fail":
            c.print(t.red("    ✗ ") + t.dim(f"{job.id if job else ''} ") + t.grey(ev.text))
        elif k == "verdict":
            v = (ev.data or {}).get("verdict", "")
            paint = {"admit": t.green, "reject": t.red, "defer": t.yellow}.get(v, t.grey)
            c.print(t.dim("    ") + paint("· " + ev.text[: width() - 8]))
        elif k == "cycle_done":
            c.print(t.dim("  ⎿ ") + t.white(ev.text))
        elif k == "skill":
            c.print(t.violet("  ★ skill  ") + t.white(ev.text[: width() - 14]))
        elif k == "skill_none":
            c.print(t.dim("  ⎿ ") + t.grey(ev.text))
        elif k == "ask_answer":
            qn = (ev.data or {}).get("question", "")
            c.blank()
            c.print(t.cyan("  ? ") + t.dim(qn))
            for line in _wrap(ev.text, width() - 8):
                c.print(t.cyan("    ") + t.white(line))
            c.blank()
        elif k == "idle":
            c.print(t.yellow("  ⎿ ") + t.grey(ev.text))
        elif k == "error":
            c.print(t.red("  ! ") + t.grey(ev.text[: width() - 8]))
        elif k == "report":
            c.print(t.dim("  ⎿ report  ") + t.grey(ev.text))
        elif k == "stopped":
            c.blank()
            c.print(t.orange("● stopped  ") + t.grey(ev.text))
        else:
            c.print(t.dim(f"  {k}  ") + t.grey(ev.text))

    # ------------------------------------------------------------------ cmds

    def handle(self, line: str) -> None:
        t, c, h = self.t, self.console, self.harness
        if not line.startswith("/"):
            d = h.steering.push("steer", line)
            c.print(t.violet("  ↯ queued  ") + t.dim("applies at the next cycle boundary"))
            return

        cmd, _, rest = line[1:].partition(" ")
        cmd, rest = cmd.lower().strip(), rest.strip()

        if cmd in ("quit", "exit", "stop", "q"):
            self.quitting = True
            h.stop("operator quit")
            return

        if cmd in ("help", "h", "?"):
            for ln in HELP.splitlines():
                c.print(t.grey(ln) if ln.startswith("    ") else t.teal(ln))
            return

        if cmd == "focus":
            if not rest:
                c.print(t.red("  usage: /focus <subject>"))
                return
            h.steering.push("focus", rest)
            c.print(t.violet("  ↯ focus set  ") + t.white(rest))
            return

        if cmd == "nofocus":
            h.steering.clear_focus()
            c.print(t.dim("  focus released"))
            return

        if cmd == "constrain":
            if not rest:
                c.print(t.red("  usage: /constrain <rule>"))
                return
            d = h.steering.push("constrain", rest)
            c.print(t.violet(f"  ↯ rule c{d.id} added  ") + t.white(rest))
            return

        if cmd == "rules":
            cons = h.steering.constraints()
            if not cons:
                c.print(t.dim("  no standing rules"))
            for x in cons:
                c.print(t.dim(f"  c{x.id}  ") + t.white(x.text))
            return

        if cmd == "drop":
            try:
                cid = int(rest.lstrip("c"))
            except ValueError:
                c.print(t.red("  usage: /drop <rule number>"))
                return
            c.print(t.dim("  dropped" if h.steering.drop_constraint(cid) else "  no such rule"))
            return

        if cmd == "ask":
            if not rest:
                c.print(t.red("  usage: /ask <question>"))
                return
            h.steering.push("ask", rest)
            c.print(t.dim("  queued; answered at the next cycle boundary"))
            return

        if cmd == "pause":
            h.pause()
            c.print(t.yellow("  paused at the next cycle boundary"))
            return

        if cmd == "resume":
            h.resume()
            c.print(t.green("  resumed"))
            return

        if cmd == "status":
            self._print_status()
            return

        if cmd == "board":
            arts = h.bb.admitted()
            if not arts:
                c.print(t.dim("  nothing admitted yet"))
            for a in arts[:25]:
                c.print(t.green("  ✓ ") + t.white(a.title[:70]) + t.dim(f"  {a.score:.2f}"))
                for ln in _wrap(str(a.data.get("summary", ""))[:600], width() - 10):
                    c.print(t.dim("      ") + t.grey(ln))
                if a.provenance.source:
                    c.print(t.dim("      source ") + t.blue(a.provenance.source[:100]))
            return

        if cmd in ("cands", "candidates"):
            cands = h.bb.candidates()
            if not cands:
                c.print(t.dim("  no candidate molecules yet"))
            for a in cands[:30]:
                paint = t.green if a.verdict == "admit" else t.yellow
                c.print(
                    paint(f"  {a.verdict:<7}")
                    + t.white(f" {a.data.get('name','')[:28]:<28}")
                    + t.grey(str(a.data.get("smiles", ""))[:60])
                )
            return

        if cmd == "skills":
            if not h.bb.skills:
                c.print(t.dim("  no skills induced yet"))
            for s in h.bb.skills:
                c.print(t.violet("  ★ ") + t.white(str(s.get("name"))))
                c.print(t.dim("      when ") + t.grey(str(s.get("condition"))))
                c.print(t.dim("      then ") + t.grey(str(s.get("action"))))
            return

        if cmd == "questions":
            opens = [q for q in h.bb.frontier.values() if q.status == "open"]
            opens.sort(key=lambda q: -q.priority)
            c.print(t.dim(f"  {len(opens)} open of {len(h.bb.frontier)} total"))
            for q in opens[:25]:
                c.print(t.dim(f"  {q.id}  p={q.priority:.2f}  ") + t.grey(q.text[:110]))
            return

        if cmd == "tools":
            reg = h.registry
            for role in ("literature", "target", "structure", "chem", "clinical", "compute"):
                names = reg.names_for_role(role)
                c.print(t.teal(f"  {role:<11}") + t.dim(f"{len(names)}  ") + t.grey(", ".join(names)))
            un = [r for r in reg.inventory() if not r["available"]]
            if un:
                c.print(t.dim(f"  unavailable ({len(un)}): ") + t.grey(", ".join(r["name"] for r in un)))
            return

        if cmd == "report":
            path = h.bb.write_report()
            c.print(t.dim("  wrote ") + t.white(str(path)))
            return

        c.print(t.red(f"  unknown command /{cmd}") + t.dim("  — /help"))

    def _print_status(self) -> None:
        t, c = self.t, self.console
        s = self.harness.snapshot()
        b, board = s["budget"], s["board"]
        c.blank()
        c.print(t.teal("  run state"))
        c.print(t.dim("    cycle        ") + f"{s['cycle']}" + (t.yellow("  PAUSED") if s["paused"] else ""))
        c.print(t.dim("    jobs         ") + f"{board['jobs_done']} done, {board['jobs_failed']} failed")
        c.print(t.dim("    artifacts    ") + f"{board['artifacts']}  " + t.dim(str(board["verdicts"])))
        c.print(t.dim("    frontier     ") + f"{board['frontier_open']} open / {board['frontier_total']} total")
        c.print(
            t.dim("    critic       ")
            + f"{s['critic']['hard_rejects']} killed by hard gates, "
            + f"{s['critic']['model_calls']} needed a model call"
        )
        c.print(
            t.dim("    skills       ")
            + f"{s['skills']['admitted']} admitted / {s['skills']['proposed']} proposed"
            + f" ({s['skills']['rejected']} rejected)"
        )
        c.print(
            t.dim("    spend        ")
            + f"${b['spent_usd']:.4f} of ${b['budget_usd']:.2f}  "
            + t.dim(f"{b['calls']} calls, {b['tokens_in']+b['tokens_out']:,} tokens, {b['errors']} errors")
        )
        if s["active"]:
            c.print(t.dim("    in flight"))
            for a in s["active"]:
                c.print(t.dim(f"      {a['id']} [{a['role']}] ") + t.grey(a["objective"][:80]))
        st = s["steering"]
        if st["focus"]:
            c.print(t.dim("    focus        ") + t.white(st["focus"]))
        if st["constraints"]:
            for x in st["constraints"]:
                c.print(t.dim(f"    rule c{x['id']}      ") + t.white(x["text"]))
        c.blank()

    # ------------------------------------------------------------------

    def epilogue(self) -> None:
        t = self.t
        s = self.harness.snapshot()
        board, b = s["board"], s["budget"]
        print()
        print(t.teal("  run finished"))
        print(
            t.dim("    cycles ")
            + f"{board['cycle']}"
            + t.dim("  jobs ")
            + f"{board['jobs_done']} ok / {board['jobs_failed']} failed"
            + t.dim("  artifacts ")
            + f"{board['artifacts']}"
            + t.dim("  admitted ")
            + f"{board['verdicts'].get('admit', 0)}"
        )
        print(
            t.dim("    spend  ")
            + f"${b['spent_usd']:.4f}"
            + t.dim(f"  over {b['calls']} model calls")
        )
        if self.harness.stop_reason:
            print(t.dim("    reason ") + t.grey(self.harness.stop_reason))
        print(t.dim("    report ") + t.white(str(self.harness.run_dir / "report.md")))
        print(t.dim("    events ") + t.white(str(self.harness.run_dir / "events.jsonl")))
        print()


def _wrap(text: str, cols: int) -> list[str]:
    words, lines, cur = str(text).split(), [], ""
    for w in words:
        if len(cur) + len(w) + 1 > cols:
            if cur:
                lines.append(cur)
            cur = w
        else:
            cur = f"{cur} {w}".strip()
    if cur:
        lines.append(cur)
    return lines[:14]
