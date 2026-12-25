"""The terminal app.

Events are produced on the loop thread and pushed through a queue so that all
rendering happens on the UI thread. The UI thread never blocks: it polls the
keyboard, drains the queue, redraws the bottom line, sleeps ~80 ms, repeats.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import queue
import signal
import sys
import threading
import time
from pathlib import Path

from .config import PRESETS, Config
from .dashboard import Dashboard, VIEWS
from . import resume as resume_mod
from .loop import Event, Harness
from .tools import ROLES, build_registry
from .ui import Console, Keyboard, Theme, banner, clean, clip, help_lines, identity, width, _unicode_ok


def build_parser(*, detailed: bool = True) -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="mycelia",
        usage="mycelia [options] [goal]",
        description="Give Mycelia a goal. It runs automatically and saves a report.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Try   mycelia --demo\n"
            "Type / during a run for controls. Use /quit to stop and save."
        ),
    )
    p.add_argument("goal", nargs="*", help="what to investigate")
    p.add_argument("--export", metavar="RUN", help="write the evidence brief of a saved run (name, path or 'latest') and exit")
    p.add_argument("--format", dest="export_format", choices=("html", "md", "csv", "json"), default="html",
                   help="evidence brief format for --export (default html; print it to PDF from the browser)")
    p.add_argument("--out", metavar="PATH", help="file for --export (default: inside the run folder)")
    p.add_argument("--sample", action="store_true", help="use ChatGPT via Codex on three synthetic records")
    p.add_argument("--demo", action="store_true", help="offline walkthrough with one automatic follow-up")
    p.add_argument("--showcase", action="store_true",
                   help="build the bundled public-record JAK1/Crohn decision dossier and exit")
    p.add_argument("--audit", metavar="RUN_DIR",
                   help="verify a run's evidence ledger and files (a run directory, or 'latest')")
    p.add_argument(
        "--provider",
        default=None,
        metavar="NAME",
        choices=sorted(PRESETS),
        help="model backend" + (" · " + ", ".join(sorted(PRESETS)) if detailed else " (mock can use live tools)"),
    )
    p.add_argument("--cycles", type=int, metavar="N", help="limit total cycles (demo 2, Codex 1, sample with --step 2)")
    p.add_argument("--budget", type=float, metavar="USD", help="estimated spend threshold (default $5)")
    p.add_argument("--plain", action="store_true", help="print a scrolling transcript")
    p.add_argument("--resume", metavar="RUN_DIR", help="continue a stopped run from its events.jsonl "
                   "(a run directory, or 'latest'). --cycles is then a total; spend carries over")
    p.add_argument("--mcp", action="store_true", help="serve Mycelia to an MCP client (Claude Code, Claude Desktop, "
                   "Codex) on stdin/stdout; see docs/MCP.md")
    p.add_argument("--watchlist", action="store_true",
                   help="list saved projects with watch status and recent change alerts, then exit")
    p.add_argument("--refresh-project", metavar="ID",
                   help="run a live refresh for one saved project, save the next brief version and show what changed")
    p.add_argument("--monitor", action="store_true",
                   help="refresh every saved project that is due (safe to call from cron/launchd/Task Scheduler)")
    p.add_argument("--watch-interval", type=int, metavar="DAYS",
                   help="with --refresh-project/--monitor, set the project's watch interval in days (1-365)")
    p.add_argument("--due-days", type=int, metavar="N",
                   help="with --watchlist/--monitor, treat projects not checked in N days as due")
    p.add_argument("--limit", type=int, metavar="N",
                   help="with --watchlist/--monitor, cap the number of projects")
    p.add_argument("--dry-run", action="store_true",
                   help="with --monitor/--refresh-project, print what would run without making model calls")
    p.add_argument("--ui", action="store_true", help="open the browser interface instead of the terminal")
    p.add_argument("--help-all", action="help", help="show every option")
    group = p.add_argument_group("advanced options")

    def option(flag, **kwargs):
        if not detailed:
            kwargs["help"] = argparse.SUPPRESS
        group.add_argument(flag, **kwargs)

    option("--step", action="store_true", help="hold after each cycle until /next or /resume")
    option("--model", help="override the model id for all three roles")
    option("--plan-model", help="use a stronger model for planning only")
    option("--critic-model", help="use a different model for the critic only")
    option("--effort", choices=("auto", "low", "medium", "high", "xhigh", "max", "ultra"),
           help="reasoning effort: ChatGPT default high; API providers default auto (provider decides)")
    option("--workers", metavar="auto|solo|N",
           help="parallel workers: auto (default; what the provider and this machine allow), "
                "solo or 0 (one at a time, still verified), or a number")
    option("--max-jobs", type=int, metavar="N", help="cap on jobs for the whole run (default: none)")
    option("--max-calls", type=int, metavar="N", help="cap on model calls for the whole run (default: none)")
    option("--no-followup", action="store_true",
           help="skip the one targeted follow-up job an unclear answer may ask for")
    option("--jobs", type=int, help="jobs planned per cycle")
    option("--steps", type=int, help="max tool calls per job")
    option("--temperature", type=float, help="model sampling temperature")
    option("--induce-every", type=int, help="cycles between skill induction")
    option("--cycle-pause", type=float, help="seconds between cycles")
    option("--stall-cycles", type=int, metavar="N",
           help="stop after N cycles without new source data (default 5, 0 disables)")
    option("--no-falsify", action="store_true",
           help="disable automatic adversarial redteam checks on admitted findings")
    option("--adjudicate", metavar="RUN_DIR",
           help="record an expert ruling on admitted counter-evidence in a run and rewrite its reports (or 'latest')")
    option("--challenge", metavar="ID", help="admitted counter-evidence artifact ID (with --adjudicate)")
    option("--ruling", choices=["uphold", "reject", "narrow"],
           help="uphold counter-evidence, reject it, or narrow the claim (with --adjudicate)")
    option("--note", help="rationale for the ruling, at least 10 characters (with --adjudicate)")
    option("--reviewer", help="reviewer name or role (with --adjudicate; default: operator)")
    option("--run-dir", help="where to write runs (default ./runs)")
    option("--brief", choices=("auto", "off"),
           help="auto (default): read the question into a research brief first, with code templates "
                "for common questions; off: the old path with no brief")
    option(
        "--allow-code-exec",
        action="store_true",
        help="enable python_exec. Read the security note in tools/compute.py first.",
    )
    option("--no-cache", action="store_true", help="disable the HTTP response cache")
    option("--no-color", action="store_true", help="disable ANSI styling and the dashboard")
    option("--list-tools", action="store_true", help="print the registry and exit")
    option("--port", type=int, default=0, help="port for --ui (default: any free port)")
    option("--theme", choices=("playful", "serious"), default="playful", help="look of --ui (the page has a switch too)")
    option("--no-browser", action="store_true", help="with --ui, print the address without opening a browser")
    return p


def _utf8_streams() -> None:
    """Windows consoles and pipes may use a legacy code page that cannot encode
    the transcript's symbols. Switch to UTF-8 instead of crashing mid-run."""
    for stream in (sys.stdout, sys.stderr):
        encoding = (getattr(stream, "encoding", "") or "").lower().replace("-", "")
        if encoding != "utf8" and hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8", errors="replace")
            except (OSError, ValueError):
                pass
    # Piped input (echo "..." | mycelia) is decoded with the locale code page
    # unless told otherwise. Leave an interactive console alone: its line
    # reader already decodes the user's keyboard input.
    stdin = sys.stdin
    try:
        interactive = stdin is None or not hasattr(stdin, "reconfigure") or stdin.isatty()
    except (OSError, ValueError):
        interactive = True
    if not interactive:
        encoding = (getattr(stdin, "encoding", "") or "").lower().replace("-", "")
        if encoding != "utf8":
            try:
                stdin.reconfigure(encoding="utf-8", errors="replace")
            except (OSError, ValueError):
                pass


def _export_brief(args, parser) -> int:
    from .evidence_brief import export, from_run
    from .resume import ResumeError, resolve
    root = Path(args.run_dir) if getattr(args, "run_dir", None) else Path("runs")
    try:
        run = resolve(args.export, root)
        text, _ = export(from_run(run), args.export_format)
    except (ResumeError, ValueError, OSError) as exc:
        parser.error(f"--export: {exc}")
    out = Path(args.out) if args.out else run / f"brief.{args.export_format}"
    out.write_text(text, encoding="utf-8", newline="")
    print(out)
    return 0


def _projects_cli(args, parser) -> int:
    """Handle --watchlist / --refresh-project / --monitor."""
    from . import projects, watchlist
    if args.goal:
        parser.error("watchlist options take no goal; they operate on saved projects")
    if (args.export or args.demo or args.sample or args.showcase or args.audit or args.ui
            or args.mcp or args.adjudicate or args.resume or args.challenge or args.ruling
            or args.note or args.reviewer):
        parser.error("watchlist options cannot be combined with run, export, audit, UI or MCP modes")
    if sum(bool(x) for x in (args.watchlist, args.refresh_project, args.monitor)) > 1:
        parser.error("choose only one of --watchlist, --refresh-project or --monitor")
    if args.watch_interval is not None and not 1 <= args.watch_interval <= 365:
        parser.error("--watch-interval must be from 1 to 365 days")
    if args.due_days is not None and args.due_days < 1:
        parser.error("--due-days must be positive")
    if args.limit is not None and args.limit < 1:
        parser.error("--limit must be positive")
    run_root = Path(args.run_dir) if args.run_dir else Path("runs")
    base = projects.root(run_root)

    if args.watchlist:
        rows = projects.watchlist(base, due_days=args.due_days, limit=args.limit)
        if not rows:
            print(f"No saved projects in {base}. Create one from the browser UI or MCP save_to_project.")
            return 0
        print(f"{'ID':<30} {'ANSWER':<14} {'STATUS':<8} {'LAST CHECKED':<20} {'NEXT DUE':<20} {'REVIEW':<14} CHANGES")
        for r in rows:
            status = "due" if r["due"] else ("off" if not r["enabled"] else "ok")
            changes = r.get("change_summary") or ""
            print(f"{r['id'][:30]:<30} {str(r.get('answer') or '-')[:14]:<14} {status:<8} "
                  f"{str(r.get('last_checked') or '-')[:20]:<20} {str(r.get('next_due') or '-')[:20]:<20} "
                  f"{str(r.get('reviewed') or '')[:14]:<14} {changes}")
        return 0

    provider = args.provider or os.environ.get("MYCELIA_PROVIDER") or "codex"
    common = dict(provider=provider, model=args.model, effort=args.effort,
                  workers=args.workers, cycles=args.cycles, budget=args.budget,
                  no_followup=args.no_followup)

    if args.monitor:
        res = watchlist.monitor(base, run_root, due_days=args.due_days, limit=args.limit,
                                dry_run=args.dry_run, interval_days=args.watch_interval, **common)
        due = res["due"]
        if args.dry_run:
            if not due:
                print("No projects are due.")
            else:
                print(f"Would refresh {len(due)} project(s) with {provider}:")
                for r in due:
                    print(f"  {r['id']} - {r.get('title') or r.get('goal','')}")
            return 0
        if not due:
            print("No projects are due.")
            return 0
        failed = 0
        for item in res["results"]:
            if item["ok"]:
                v = item["version"]
                print(f"Refreshed {item['project']} -> v{v['v']} ({item.get('answer') or 'no answer'})")
                for line in item.get("lines") or []:
                    print("  - " + line)
            else:
                failed += 1
                print(f"Refresh failed for {item['project']}: {item['error']}", file=sys.stderr)
        return 1 if failed else 0

    if args.refresh_project:
        try:
            project = projects.load(base, args.refresh_project)
        except ValueError as exc:
            print(f"cannot refresh project: {exc}", file=sys.stderr)
            return 2
        if args.dry_run:
            print(f"Would refresh {project['id']} - {project.get('goal','')} with {provider} "
                  f"(interval {args.watch_interval or project['watch']['interval_days']} days; "
                  f"next due {project['watch']['next_due'] or 'now'})")
            return 0
        print(f"Refreshing {project['id']} - {project.get('goal','')} with {provider} ...")
        try:
            res = watchlist.refresh_project(base, run_root, project["id"],
                                            interval_days=args.watch_interval, **common)
        except (ValueError, OSError) as exc:
            print(f"refresh failed: {exc}", file=sys.stderr)
            return 1
        v = res["version"]
        print(f"Saved version v{v['v']} ({res['brief']['decision']['answer']}) - {res['run']}")
        for line in res.get("lines") or []:
            print("  - " + line)
        return 0
    return 2


def main(argv: list[str] | None = None) -> int:
    _utf8_streams()
    argv = sys.argv[1:] if argv is None else argv
    parser = build_parser(detailed="--help-all" in argv)
    args = parser.parse_args(argv)
    if args.watchlist or args.refresh_project or args.monitor:
        return _projects_cli(args, parser)
    if args.export:
        return _export_brief(args, parser)
    if args.workers is not None:
        from .workers import parse as parse_workers
        try:
            parse_workers(args.workers)
        except ValueError as exc:
            parser.error(str(exc))
    for name in ("max_jobs", "max_calls"):
        value = getattr(args, name)
        if value is not None and value < 1:
            parser.error(f"--{name.replace('_', '-')} must be positive")
    for name in ("cycles", "jobs", "steps", "induce_every"):
        value = getattr(args, name)
        if value is not None and value < 1:
            parser.error(f"--{name.replace('_', '-')} must be positive")
    if args.sample:
        if args.demo or args.allow_code_exec or args.provider not in (None, "codex") or args.goal:
            parser.error("--sample is a fixed ChatGPT audit with no external tools or custom goal")
        args.provider = "codex"
    if args.demo and (args.provider not in (None, "mock") or args.allow_code_exec):
        parser.error("--demo requires mock mode with code execution disabled")
    for name in ("budget", "cycle_pause", "temperature"):
        value = getattr(args, name)
        if value is not None and (not math.isfinite(value) or value < 0):
            parser.error(f"--{name.replace('_', '-')} must be finite and nonnegative")
    if args.budget == 0:
        parser.error("--budget must be positive")
    if args.stall_cycles is not None and args.stall_cycles < 0:
        parser.error("--stall-cycles must be nonnegative")
    adj_flags = bool(args.challenge or args.ruling or args.note or args.reviewer)
    if args.adjudicate:
        if not (args.challenge and args.ruling and args.note):
            parser.error("--adjudicate requires --challenge, --ruling and --note")
        if (args.goal or args.demo or args.sample or args.provider not in (None, "mock")
                or args.allow_code_exec or args.resume or args.cycles is not None
                or args.budget is not None or args.showcase or args.audit):
            parser.error("--adjudicate operates on an existing run and takes no goal, provider, "
                         "resume, mode, cycles or budget flags")
    elif adj_flags:
        parser.error("--challenge, --ruling, --note and --reviewer require --adjudicate")
    if args.showcase and (args.goal or args.demo or args.sample or args.provider not in (None, "mock")
                          or args.allow_code_exec or args.resume or args.audit
                          or args.adjudicate or adj_flags):
        parser.error("--showcase builds the bundled public-record case and takes no goal, provider, audit or mode flags")
    if args.audit and (args.goal or args.demo or args.sample or args.provider not in (None, "mock")
                       or args.allow_code_exec or args.resume or args.cycles is not None
                       or args.budget is not None or args.adjudicate or adj_flags):
        parser.error("--audit verifies an existing run and takes no goal, provider, resume, cycles or budget flags")
    if args.mcp:
        if (args.goal or args.resume or args.demo or args.sample or args.ui or args.allow_code_exec
                or args.showcase or args.audit or args.adjudicate or adj_flags):
            parser.error("--mcp serves an MCP client; the client chooses the goal and mode")
        from .mcp_server import default_run_dir, serve as serve_mcp
        run_dir = Path(args.run_dir).expanduser() if args.run_dir else default_run_dir()
        run_dir.mkdir(parents=True, exist_ok=True)
        return serve_mcp(run_dir)

    theme = Theme(enabled=not args.no_color)
    if args.ui:
        if args.goal or args.resume or args.demo or args.sample or args.allow_code_exec:
            parser.error("--ui starts the browser interface; choose the goal and mode there")
        if not 0 <= args.port <= 65535:
            parser.error("--port must be between 0 and 65535")
        from .webui import serve
        return serve(args.port, args.run_dir or "runs", open_browser=not args.no_browser, theme=args.theme)

    if args.adjudicate:
        from .evidence import adjudicate_run
        try:
            adj_dir = resume_mod.resolve(args.adjudicate, Path(args.run_dir or "runs"))
            result = adjudicate_run(adj_dir, args.challenge.strip(), args.ruling, args.note,
                                    args.reviewer or "operator")
        except (resume_mod.ResumeError, RuntimeError, OSError, ValueError) as exc:
            print(theme.warning("cannot adjudicate:"), exc, file=sys.stderr)
            return 2
        adj = result["adjudication"]
        group = result["group"]
        print(theme.verdict("admit")(f"  ✓ adjudication {adj['id']} recorded")
              + theme.dim(f"  ·  {adj['ruling']} on {adj['challenge']}"))
        print(theme.dim("    reviewer   ") + theme.white(adj["reviewer"]))
        for line in _wrap(adj["note"], width() - 20)[:3]:
            print(theme.dim("    rationale  ") + theme.grey(line))
        if group:
            print(theme.dim("    group      ") + theme.white(group["title"]))
            print(theme.dim("    posture    ") + f"{group['readiness']} · {group['posture']} · "
                  f"{group['score']}/100")
            for line in _wrap(group["decision"], width() - 20)[:3]:
                print(theme.gold("    decision   ") + theme.white(line))
        s = result["ledger"]["summary"]
        print(theme.dim("    ledger     ") + f"expert rulings {s['adjudications']} "
              f"(uphold {s['rulings']['uphold']}, reject {s['rulings']['reject']}, "
              f"narrow {s['rulings']['narrow']}) · {s['conflicts']} open conflict(s)")
        print(theme.dim("    files      ") + "report.md · report.html · dossier.md · dossier.html · evidence.json rewritten\n")
        return 0

    if args.audit:
        from .evidence import audit_run
        try:
            audit_dir = resume_mod.resolve(args.audit, Path(args.run_dir or "runs"))
            report = audit_run(audit_dir)
        except (resume_mod.ResumeError, RuntimeError, OSError) as exc:
            print(theme.warning("cannot audit:"), exc, file=sys.stderr)
            return 2
        mark = theme.verdict("admit")("  ✓ verified") if report["ok"] else theme.warning("  ✗ audit failed")
        print(mark + theme.dim("  " + report["run_dir"]))
        print(theme.dim("    audit id   ") + theme.white(str(report["recomputed_audit_id"])))
        print(theme.dim("    provider   ") + theme.white(str(report["provider"]) + f" · cycle {report['cycle']}"))
        s = report["summary"]
        print(theme.dim("    ledger     ") + f"{s['admitted_claims']} admitted · {s['groups']} groups · "
              f"{s['conflicts']} conflicts · {s['adjudications']} expert rulings · "
              f"{s['falsification_closed']}/{s['falsification_questions']} falsification checks closed")
        print(theme.dim("    files      ") + " · ".join(
            f"{name} {'ok' if present else 'MISSING'}" for name, present in report["files"].items()))
        if report["problems"]:
            for problem in report["problems"]:
                print(theme.warning("    ! ") + problem)
        print(theme.dim("    note       ") + "content-hash integrity check only; not a signature or scientific validation\n")
        return 0 if report["ok"] else 1

    if args.showcase:
        from .showcase import build_showcase
        try:
            result = build_showcase(Path(args.run_dir or "runs"))
        except Exception as exc:  # noqa: BLE001
            print(theme.warning("showcase failed:"), f"{type(exc).__name__}: {exc}", file=sys.stderr)
            return 1
        ledger = result["ledger"]
        print(theme.gold("\n  Mycelia showcase · curated public-record snapshot\n"))
        print(theme.white("  " + result["goal"] + "\n"))
        for g in ledger["groups"]:
            print(theme.gold(f"  {g['title']}"))
            print(theme.white(f"    {g['readiness']} · {g['posture']} · {g['score']}/100"))
            print(theme.grey(f"    {g['decision']}"))
            for check in g["next_checks"][:3]:
                print(theme.dim(f"      - {check}"))
        print()
        print(theme.dim("  dossier  ") + theme.white(str(result["dossier_html"])))
        print(theme.dim("  summary  ") + theme.white(str(result["dossier_md"])))
        print(theme.dim("  evidence ") + theme.white(str(result["evidence_json"])))
        print(theme.dim("  report   ") + theme.white(str(result["report_html"]) + " · " + str(result["report_md"])))
        print(theme.dim("  snapshot ") + theme.grey(result["snapshot_date"] + " · no model calls · re-query live sources before acting\n"))
        return 0

    replayed = None
    if args.resume:
        if args.goal:
            parser.error("--resume continues the goal stored in the run; do not pass a new goal")
        try:
            resume_dir = resume_mod.resolve(args.resume, Path(args.run_dir or "runs"))
            replayed = resume_mod.load(resume_dir)
        except resume_mod.ResumeError as exc:
            print(theme.warning("cannot resume:"), exc, file=sys.stderr)
            return 2
        for w in replayed.warnings:
            print(theme.warning("warning:"), w, file=sys.stderr)
        if replayed.sample:
            if args.demo or args.allow_code_exec or args.provider not in (None, "codex"):
                parser.error("this sample resumes only with Codex and the built-in records")
            args.sample = True
            args.provider = "codex"
        elif replayed.demo:
            if args.provider not in (None, "mock") or args.allow_code_exec:
                parser.error("this is a demo run; it resumes in demo mode only")
            args.demo = True
        elif args.provider is None:
            args.provider = replayed.provider or None

    if args.list_tools:
        return _list_tools(theme, args.allow_code_exec)
    if args.step and not (sys.stdin.isatty() and sys.stdout.isatty()):
        parser.error("--step needs an interactive terminal to receive /next or /resume")

    overrides = {"sample": args.sample, "demo": args.demo, "max_cycles": args.cycles,
                 "stall_cycles": args.stall_cycles, "falsify": False if args.no_falsify else None}
    if args.demo:
        args.provider = "mock"
        overrides["max_cycles"] = args.cycles or (replayed.cycle + 2 if replayed else 2)
    if args.sample:
        overrides.update(max_workers=3, jobs_per_cycle=3, max_cycles=args.cycles or (2 if args.step else 1))
    if replayed and args.provider == "codex" and args.cycles is None:
        overrides["max_cycles"] = replayed.cycle + (2 if args.sample and args.step else 1)
    if args.workers is not None:
        overrides["workers"] = str(args.workers)
    if args.max_jobs is not None:
        overrides["max_jobs"] = args.max_jobs
    if args.max_calls is not None:
        overrides["max_calls"] = args.max_calls
    if args.no_followup:
        overrides["followup"] = False
    if args.jobs is not None:
        overrides["jobs_per_cycle"] = args.jobs
    if args.steps is not None:
        overrides["max_job_steps"] = args.steps
    if args.budget is not None:
        overrides["budget_usd"] = args.budget
    if args.temperature is not None:
        overrides["temperature"] = args.temperature
    if args.induce_every is not None:
        overrides["induce_every"] = args.induce_every
    if args.cycle_pause is not None:
        overrides["cycle_pause"] = max(0.0, args.cycle_pause)
    if args.run_dir:
        overrides["run_dir"] = Path(args.run_dir)
    if args.brief:
        overrides["brief"] = args.brief
    if args.no_cache:
        overrides["http_cache"] = False
    if args.model:
        overrides.update(model_plan=args.model, model_work=args.model, model_crit=args.model)
    if args.plan_model:
        overrides["model_plan"] = args.plan_model
    if args.critic_model:
        overrides["model_crit"] = args.critic_model
    if args.effort:
        overrides["effort"] = "" if args.effort == "auto" else args.effort

    try:
        cfg = Config.load(provider=args.provider, **overrides)
    except SystemExit as exc:
        print(theme.warning("configuration error:"), exc, file=sys.stderr)
        return 2


    goal = " ".join(args.goal).strip()
    if replayed:
        goal = replayed.goal
        if cfg.stall_cycles and replayed.stalled >= cfg.stall_cycles:
            print(theme.warning("note:"), f"the run stopped with {replayed.stalled} cycles without new "
                  "data; it will stop again after one cycle unless new data appears. "
                  "Raise --stall-cycles or pass 0 to disable.", file=sys.stderr)
    elif cfg.sample:
        from .sample import GOAL
        goal = GOAL
    elif args.demo:
        goal = goal or "Review the sample evidence library"
    if not goal:
        quick_start = not argv and sys.stdin.isatty() and sys.stdout.isatty()
        if sys.stdout.isatty() and _unicode_ok():
            print("\n" + "\n".join(identity(theme, cfg, width() - 1, large=quick_start, welcome=quick_start)) + "\n")
        print(theme.white("What would you like to investigate?"))
        if quick_start:
            print(theme.dim("  Type a goal or press ") + theme.gold("Enter") +
                  theme.dim(" for the Study 17 sample."))
            print(theme.dim("  The sample uses your ChatGPT plan."))
        else:
            print(theme.dim("  Enter a goal to start. Type / during a run for controls."))
        try:
            goal = input(theme.gold("❯ ")).strip()
        except (EOFError, KeyboardInterrupt):
            return 1
        if quick_start and not goal:
            return main(["--sample", "--step"])
        if not goal:
            print(theme.warning("no goal given."))
            return 1

    try:
        app = App(goal, cfg, theme, allow_code_exec=args.allow_code_exec,
                  step=args.step, plain=args.plain, resume=resume_dir if replayed else None)
    except resume_mod.ResumeError as exc:
        print(theme.warning("cannot resume:"), exc, file=sys.stderr)
        return 2
    if os.name != "posix" or threading.current_thread() is not threading.main_thread():
        return app.run()

    def terminate(signum, frame):
        # Signal handlers can interrupt a lock holder. Let the UI thread do
        # the normal cooperative cancellation and final report on its next tick.
        app.termination_requested = True

    previous = signal.signal(signal.SIGTERM, terminate)
    try:
        return app.run()
    finally:
        signal.signal(signal.SIGTERM, previous)


def _list_tools(theme: Theme, allow_exec: bool) -> int:
    reg = build_registry(allow_code_exec=allow_exec)
    rows = reg.inventory()
    avail = sum(1 for r in rows if r["available"])
    print(theme.bold(f"\n  {len(rows)} tools registered, {avail} available\n"))
    cat = ""
    for r in rows:
        if r["category"] != cat:
            cat = r["category"]
            print(theme.gold(f"  {cat.replace('_', ' ')}"))
        mark = theme.white("  ✓") if r["available"] else theme.dim("  ·")
        line = f"{mark} {r['name']:<28}" + theme.dim(f"roles: {r['roles']}")
        if not r["available"]:
            line += "\n" + theme.dim(f"      needs: {r['requires']}")
        print(line)
    print()
    print(theme.dim("  roles see only their own tools, which is why the counts below are small:"))
    for role in ROLES:
        print(theme.dim(f"    {role:<11} {len(reg.for_role(role))} tools"))
    print()
    return 0


# ==========================================================================


class App:
    def __init__(self, goal: str, cfg: Config, theme: Theme, *, allow_code_exec: bool,
                 step: bool = False, plain: bool = False, resume=None) -> None:
        self.t = theme
        self.cfg = cfg
        self.goal = goal
        self.q: "queue.Queue[Event]" = queue.Queue()
        self.step = step
        self.harness = Harness(
            goal,
            cfg,
            on_event=self.q.put,
            allow_code_exec=allow_code_exec,
            resume=resume,
        )
        self.dashboard = (Dashboard(theme, self.harness)
                          if not plain and theme.on and sys.stdin.isatty() and _unicode_ok()
                          else None)
        self.console = self.dashboard or Console(theme)
        self.quitting = False
        self.termination_requested = False
        self.last_error = ""
        self._last_interrupt = 0.0

    # ------------------------------------------------------------------

    def _welcome(self) -> None:
        reg = self.harness.registry
        rows = reg.inventory()
        for line in banner(
            self.t,
            clean(self.goal),
            self.cfg,
            len(rows),
            sum(1 for r in rows if r["available"]),
            str(self.harness.run_dir),
        ):
            print(line)

        if self.cfg.sample:
            print(self.t.gold("  Synthetic records · ChatGPT via Codex · High reasoning"))
        if self.cfg.demo:
            print(self.t.gold("  Offline demo · synthetic records and simulated costs"))
        elif self.cfg.provider == "mock":
            print(
                self.t.gold("  running with the mock model provider.")
                + self.t.dim(" the control flow, tools and UI are real; the reasoning is not.")
            )
            print(
                self.t.dim("  for real work: --provider deepseek (or groq, together, "
                           "openrouter, anthropic, ollama)")
            )
            print()
        if self.step:
            print(self.t.gold("  Step mode · /next for one cycle · /resume to run continuously"))

    def run(self) -> int:
        try:
            if self.dashboard:
                self.dashboard.start()
            else:
                self._welcome()
            with Keyboard(self.console) as kb:
                self.harness.start(step=self.step)
                while not self.termination_requested:
                    line = kb.poll()
                    if line is not None:
                        if line == "\x03":
                            if not self._confirm_interrupt():
                                break
                        elif line.strip():
                            if self.dashboard:
                                self.dashboard.begin_command(line.strip())
                            self.handle(line.strip())
                            if self.quitting:
                                break

                    self.drain()
                    if not self.dashboard and self.console.interactive:
                        self.console.set_status(self.status_text())
                    self.console.draw_bottom(tick=True)

                    if not self.harness.running and self.q.empty():
                        break
                    time.sleep(0.055)
        except KeyboardInterrupt:
            pass
        finally:
            self.harness.stop("SIGTERM received" if self.termination_requested else "operator quit")
            try:
                try:
                    if self.harness.running:
                        if self.dashboard:
                            self.dashboard.alert(self.t.gold("Finishing in-flight calls and saving the report…"))
                            self.dashboard.draw_bottom(tick=True)
                        else:
                            self.console.print(self.t.dim("  Finishing in-flight calls and saving the report…"))
                finally:
                    # Even if stdout disappears, let the run finish its report.
                    self.harness.join()
                while not self.q.empty():
                    self.drain()
                if self.dashboard:
                    self.console.draw_bottom(tick=True)
            finally:
                self.console.finish()
            self.epilogue()
        return int(self.harness.failed)

    def _confirm_interrupt(self) -> bool:
        now = time.time()
        if now - self._last_interrupt < 2.0:
            self.console.print(self.t.warning("  interrupted twice — stopping."))
            return False
        self._last_interrupt = now
        message = self.t.gold("  Ctrl+C again within 2s to stop, or type /quit")
        if self.dashboard:
            self.dashboard.alert(message)
        else:
            self.console.print(message)
        return True

    # ------------------------------------------------------------------ status

    def status_text(self) -> str:
        h = self.harness
        snap = h.snapshot()
        act = snap["active"]
        b = snap["budget"]
        limit = f"/{self.cfg.max_cycles}" if self.cfg.max_cycles else ""
        bits = [f"cycle {snap['cycle']}{limit}", f"{snap['board']['verdicts'].get('admit', 0)} admitted"]
        if h.paused:
            bits.insert(0, "PAUSED · /next" if snap["phase"] == "paused" else "PAUSING")
        bits.append(f"{len(act)} running")
        if snap["queued"]:
            bits.append(f"{len(snap['queued'])} queued")
        bits.append(f"{snap['board']['frontier_open']} open")
        bits.append(b.get("plan") or "plan" if b["subscription"] else f"${b['spent_usd']:.3f}/${b['budget_usd']:.2f}")
        return " · ".join(bits)

    # ------------------------------------------------------------------ render

    def drain(self) -> None:
        n = 0
        while n < 60:
            try:
                ev = self.q.get_nowait()
            except queue.Empty:
                return
            if ev.kind == "error":
                self.last_error = clean(ev.text)
            if self.dashboard:
                self.dashboard.event(ev)
            else:
                ev.text = clean(ev.text)
                self.render(ev)
            n += 1

    def render(self, ev: Event) -> None:
        t, c = self.t, self.console
        k = ev.kind
        job = ev.job
        tag = f"{job.role}" if job else ""

        if k == "boot":
            c.print(t.dim("  " + ev.text))
        elif k == "brief":
            from .brief import brief_lines, brief_path_text
            d = ev.data or {}
            c.print(t.gold("  ● ") + t.white("How the question was read") + t.dim("  " + brief_path_text(d)))
            for label, value, src in brief_lines(d):
                tag = "" if src == "question" else f" ({src})"
                for i, part in enumerate(_wrap(f"{label}: {value}{tag}", width() - 10)):
                    c.print(t.dim("      " if i == 0 else "        ") + t.grey(part))
            for chk in d.get("required_checks") or []:
                for i, part in enumerate(_wrap("check: " + chk, width() - 10)):
                    c.print(t.dim("      " if i == 0 else "        ") + t.grey(part))
            c.blank()
        elif k == "seeded":
            c.print(t.gold("  ● ") + t.white(ev.text))
            for qn in (ev.data or {}).get("questions", [])[:8]:
                c.print(t.dim("      - ") + t.grey(qn[: width() - 10]))
            c.blank()
        elif k == "cycle":
            c.blank()
            label = f"  {ev.text.upper()}  "
            c.print(t.bold(t.gold(label)) + t.dim("─" * max(0, min(78, width()-2) - len(label))))
        elif k == "plan":
            c.print(t.dim("  ⎿ plan  ") + t.grey(ev.text[: width() - 12]))
        elif k == "questions":
            c.print(t.dim("  ⎿ ") + t.grey(ev.text))
        elif k == "focus":
            c.print(t.gold("  ⎿ focus  ") + t.grey(ev.text))
        elif k == "steer_applied":
            c.print(t.gold("  ↯ steering  ") + t.white(ev.text))
        elif k == "dispatch":
            c.print(t.gold("  ├─ ") + t.white(ev.text))
        elif k == "job_start":
            c.print(
                t.grey("  ◇ ") + t.dim(f"[{tag}] ") + t.white(ev.text[: width() - 16])
            )
        elif k == "job_tool":
            c.print(t.dim(f"    ↳ {tag:<11} ") + t.grey(ev.text[: max(10, width() - 20)]))
        elif k == "job_strike":
            c.print(t.gold("      ⚠ ") + t.grey(ev.text[: width() - 12]))
        elif k == "job_done":
            c.print(t.white("    ✓ ") + t.dim(f"{job.id if job else ''} ") + t.grey(ev.text))
        elif k in ("job_fail", "job_cancelled"):
            c.print(t.warning("    ✗ ") + t.dim(f"{job.id if job else ''} ") + t.grey(ev.text))
        elif k == "verdict":
            v = (ev.data or {}).get("verdict", "")
            c.print(t.verdict(v)(f"    ● {v:<7}") + t.white(clean(ev.data["title"]))
                    + t.dim(f"  {ev.data['artifact']}  {ev.data['score']:.2f}"))
            c.print(t.grey("      " + clean(ev.data["reason"])))
        elif k == "cycle_done":
            c.print(t.dim("  ⎿ ") + t.white(ev.text))
        elif k == "falsify_queued":
            c.print(t.gold("  ⚔ falsify  ") + t.grey(ev.text))
        elif k == "falsify_clear":
            c.print(t.verdict("admit")(f"  ⚔ survived  ") + t.grey(ev.text))
        elif k == "falsify_challenge":
            c.print(t.warning("  ⚔ challenge  ") + t.white(ev.text))
        elif k == "falsify_invalid":
            c.print(t.warning("  ⚠ falsify  ") + t.grey(ev.text))
        elif k == "falsify_grace":
            c.print(t.gold("  ⚔ falsify  ") + t.grey(ev.text))
        elif k == "skill":
            c.print(t.gold("  ★ skill  ") + t.white(ev.text[: width() - 14]))
        elif k == "skill_none":
            c.print(t.dim("  ⎿ ") + t.grey(ev.text))
        elif k == "ask_answer":
            qn = (ev.data or {}).get("question", "")
            c.blank()
            c.print(t.gold("  ? ") + t.dim(qn))
            for line in _wrap(ev.text, width() - 8):
                c.print(t.gold("    ") + t.white(line))
            c.blank()
        elif k == "idle":
            c.print(t.gold("  ⎿ ") + t.grey(ev.text))
        elif k == "error":
            c.print(t.warning("  ! ") + t.grey(ev.text[: width() - 8]))
        elif k in ("concluding", "evidence", "followup"):
            c.print(t.dim("  ⎿ ") + t.grey(ev.text))
        elif k == "conclusion":
            from .blackboard import conclusion_view
            v = conclusion_view(ev.data or {})
            c.blank()
            c.print(t.gold("● conclusion  ") + t.bold(t.white(v["label"])))
            for line in _wrap(v["statement"] or v["note"], width() - 8):
                c.print(t.gold("    ") + t.white(line))
            if v["for"]:
                c.print(t.dim("    evidence for: " + ", ".join(v["for"])))
            if v["against"]:
                c.print(t.dim("    evidence against: " + ", ".join(v["against"])))
            if v["blocking"]:
                c.print(t.dim("    blocking problem: " + v["blocking"]))
            if v["note"] and v["statement"]:
                for line in _wrap(v["note"], width() - 8):
                    c.print(t.dim("    " + line))
        elif k == "report":
            c.print(t.dim("  ⎿ report  ") + t.grey(ev.text))
        elif k == "stopped":
            c.blank()
            c.print(t.gold("● stopped  ") + t.grey(ev.text))
        else:
            c.print(t.dim(f"  {k}  ") + t.grey(ev.text))

    # ------------------------------------------------------------------ cmds

    def handle(self, line: str) -> None:
        t, c, h = self.t, self.console, self.harness
        if not line.startswith("/"):
            if self.cfg.max_cycles and h.bb.cycle >= self.cfg.max_cycles:
                c.print(t.dim("  The final cycle is running. No further directions can be applied."))
                return
            h.steering.push("steer", line)
            c.print(t.dim("  Queued for the next cycle."))
            return

        cmd, _, rest = line[1:].partition(" ")
        cmd, rest = cmd.lower().strip(), rest.strip()

        if self.dashboard and cmd in VIEWS:
            self.dashboard.navigate(cmd)
            return
        if cmd == "activity":
            c.print(t.dim("  Activity is shown in the transcript."))
            return
        if cmd == "workers":
            snap = h.snapshot()
            for job in snap["active"] + snap["queued"] + snap["recent"]:
                c.print(t.grey(f"  {job['id']}  {job['role']:<12} {job['status']:<10} ")
                        + t.white(clean(job["objective"])))
            if not any(snap[key] for key in ("active", "queued", "recent")):
                c.print(t.grey("  No jobs yet."))
            return
        if cmd == "findings":
            cmd = "review"

        if cmd in ("quit", "exit", "stop", "q"):
            self.quitting = True
            h.stop("operator quit")
            return

        if cmd in ("help", "h", "?"):
            for ln in help_lines(paused=h.paused, dashboard=bool(self.dashboard), expanded=rest == "all"):
                c.print(t.grey(ln) if ln.startswith("    ") else t.gold(ln))
            return

        if cmd in ("model", "effort"):
            self._model_command(cmd, rest)
            return

        if cmd == "focus":
            if not rest:
                c.print(t.warning("  usage: /focus <subject>"))
                return
            h.steering.push("focus", rest)
            c.print(t.gold("  ↯ focus set  ") + t.white(rest))
            return

        if cmd == "nofocus":
            h.steering.clear_focus()
            c.print(t.dim("  focus released"))
            return

        if cmd == "constrain":
            if not rest:
                c.print(t.warning("  usage: /constrain <rule>"))
                return
            d = h.steering.push("constrain", rest)
            c.print(t.gold(f"  ↯ rule c{d.id} added  ") + t.white(rest))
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
                c.print(t.warning("  usage: /drop <rule number>"))
                return
            c.print(t.dim("  dropped" if h.steering.drop_constraint(cid) else "  no such rule"))
            return

        if cmd == "ask":
            if not rest:
                c.print(t.warning("  usage: /ask <question>"))
                return
            h.steering.push("ask", rest)
            c.print(t.dim("  queued; answered at the next cycle boundary"))
            return

        if cmd == "pause":
            h.pause()
            c.print(t.gold("  Pausing after this cycle. Use /resume to continue."))
            return

        if cmd == "next":
            if h.next_cycle():
                c.print(t.gold("  Running one cycle."))
            else:
                c.print(t.gold("  Use /pause and wait for the cycle to finish before /next."))
            return

        if cmd == "resume":
            h.resume()
            c.print(t.white("  resumed"))
            return

        if cmd == "status":
            self._print_status()
            return

        if cmd == "board":
            arts = h.bb.admitted()
            if not arts:
                c.print(t.dim("  nothing admitted yet"))
            for a in arts[:25]:
                c.print(t.white("  ✓ ") + t.white(a.title[:70]) + t.dim(f"  {a.score:.2f}"))
                for ln in _wrap(str(a.data.get("summary", ""))[:600], width() - 10):
                    c.print(t.dim("      ") + t.grey(ln))
                if a.provenance.source:
                    c.print(t.dim("      source ") + t.grey(a.provenance.source[:100]))
            return

        if cmd in ("cands", "candidates"):
            cands = h.bb.candidates()
            if not cands:
                c.print(t.dim("  no candidate molecules yet"))
            for a in cands[:30]:
                paint = t.verdict(a.verdict)
                c.print(
                    paint(f"  {a.verdict:<7}")
                    + t.white(f" {a.data.get('name','')[:28]:<28}")
                    + t.grey(str(a.data.get("smiles", ""))[:60])
                )
            return

        if cmd == "inspect":
            item = h.bb.get_artifact(rest.lower())
            if item is None:
                c.print(t.gold("  Choose a record ID from /findings or /review."))
                return
            paint = t.verdict(item.verdict)
            c.print(paint(f"  ● {item.verdict}  ") + t.white(item.title) + t.dim(f"   {item.id}"))
            summary = str(item.data.get("summary") or item.data.get("why") or item.data.get("text") or "")
            evidence = str(item.data.get("evidence") or "")
            data = item.data or {}
            stance = str(data.get("stance") or (
                "opposes" if str(item.provenance.agent).lower() == "redteam" else "supports")).lower()
            claim = data.get("claim") if isinstance(data.get("claim"), dict) else {}
            claim_line = " · ".join(str(claim.get(k)) for k in ("subject", "predicate", "object") if claim.get(k))
            quote = data.get("quote")
            quote_line = ""
            if quote:
                verified = data.get("quote_verified")
                quote_line = (("✓ verified " if verified is True else "✗ unverified " if verified is False else "")
                              + f'"{clean(quote)}"')
            rulings = [x for x in h.bb.adjudications if x.get("challenge") == item.id]
            ruling_line = ""
            if rulings:
                last = rulings[-1]
                ruling_line = f"{last.get('ruling', '')} · {last.get('note', '')} ({last.get('reviewer', '')})"
            for label, body in [
                ("Finding", summary), ("Stance", stance), ("Claim", claim_line),
                ("Challenges", data.get("challenge_target")),
                ("Quote", quote_line), ("Ruling", ruling_line),
                ("Worker", data.get("assessment")), ("Review", item.verdict_reason or "Awaiting review"),
                ("Score", f"{item.score:.2f}" if item.verdict != "pending" else ""),
                ("Source", item.provenance.source or "Unspecified"),
                ("Tool", item.provenance.tool), ("Job", item.job_id),
                ("Excerpt", evidence if evidence != summary else ""),
            ]:
                if body:
                    for i, part in enumerate(_wrap(clean(str(body)), max(24, width() - 20)) or [""]):
                        if i == 0:
                            c.print(t.dim(f"    {label:<10}") + t.white(part))
                        else:
                            c.print(t.dim(" " * 15) + t.white(part))
            return

        if cmd == "review":
            colors = {"admit": t.white, "defer": t.gold, "reject": t.warning, "pending": t.grey}
            if rest and rest not in colors:
                c.print(t.warning("  usage: /review [admit|defer|reject|pending]"))
                return
            for state, paint in colors.items():
                if rest and state != rest:
                    continue
                items = h.bb.by_verdict(state)
                c.print(paint(f"  ● {state}  {len(items)}"))
                for item in items[-5:]:
                    c.print(t.dim(f"    {item.id}  ") + t.white(item.title))
                    c.print(t.grey(f"      {item.verdict_reason or 'Awaiting review'}"))
            return

        if cmd == "skills":
            if not h.bb.skills:
                c.print(t.dim("  no skills induced yet"))
            for s in h.bb.skills:
                c.print(t.gold("  ★ ") + t.white(str(s.get("name"))))
                c.print(t.dim("      when ") + t.grey(str(s.get("condition"))))
                c.print(t.dim("      then ") + t.grey(str(s.get("action"))))
            return

        if cmd == "questions":
            opens = h.bb.open_questions()
            c.print(t.dim(f"  {len(opens)} open of {len(h.bb.frontier)} total"))
            for q in opens[:25]:
                c.print(t.dim(f"  {q.id}  p={q.priority:.2f}  ") + t.grey(q.text[:110]))
            return

        if cmd == "tools":
            reg = h.registry
            for role in ROLES:
                names = reg.names_for_role(role)
                c.print(t.gold(f"  {role:<11}") + t.dim(f"{len(names)}  ") + t.grey(", ".join(names)))
            un = [r for r in reg.inventory() if not r["available"]]
            if un:
                c.print(t.dim(f"  unavailable ({len(un)}): ") + t.grey(", ".join(r["name"] for r in un)))
            return

        if cmd == "adjudicate":
            parts = rest.split(None, 2)
            if len(parts) < 3:
                c.print(t.warning("  usage: /adjudicate <challenge-id> <uphold|reject|narrow> <note>"))
                return
            try:
                adj = h.bb.adjudicate(parts[0].lower(), parts[1], parts[2], reviewer="operator (in-run)")
            except ValueError as exc:
                c.print(t.warning(f"  {exc}"))
                return
            c.print(t.gold(f"  ⚖ adjudication {adj['id']} recorded  ")
                    + t.white(f"{adj['ruling']} on {adj['challenge']}"))
            c.print(t.grey("      " + adj["note"]))
            c.print(t.dim("      dossier and report will reflect this on the next save (/dossier or /report)"))
            return

        if cmd == "dossier":
            try:
                h.bb.write_report(provider=self.cfg.provider,
                                  budget=h.budget.snapshot(), reason="snapshot")
                from .evidence import build_ledger
                ledger = build_ledger(h.bb, provider=self.cfg.provider,
                                      budget=h.budget.snapshot(), reason="snapshot")
            except OSError as exc:
                c.print(t.warning(f"  Could not build dossier: {exc}"))
                return
            s = ledger["summary"]
            c.print(t.gold("  Decision dossier  ") + t.dim(f"audit {ledger['audit_id']}"))
            c.print(t.dim("    groups ") + f"{s['groups']}   " + t.dim("admitted ") + f"{s['admitted_claims']}   "
                    + t.dim("contested ") + f"{s['contested_groups']}   "
                    + t.dim("falsification closed ") + f"{s['falsification_closed']}/{s['falsification_questions']}")
            if not ledger["groups"]:
                c.print(t.dim("    no admitted claim yet"))
            for g in ledger["groups"][:8]:
                paint = t.verdict("admit") if g["readiness"] == "diligence_ready" else (
                    t.gold if g["posture"] in ("contested", "qualified") or g["readiness"] == "hypothesis"
                    else t.white)
                c.print(paint(f"    {g['title'][:44]:<44}") + t.white(f" {g['readiness']:<15} {g['posture']:<20} {g['score']:>3}/100"))
                for ln in _wrap(g["decision"], width() - 12)[:3]:
                    c.print(t.grey("        " + ln))
                if g["oppose_ids"] or g["qualify_ids"]:
                    c.print(t.warning("        counter-evidence: " + ", ".join(g["oppose_ids"] + g["qualify_ids"])))
            c.print(t.dim("    files  ") + t.white("dossier.md · dossier.html · evidence.json"))
            return

        if cmd == "report":
            try:
                path = h.bb.write_report(provider=self.cfg.provider,
                                         budget=h.budget.snapshot(), reason="snapshot")
            except OSError as exc:
                c.print(t.warning(f"  Could not save snapshot: {exc}"))
                return
            c.print(t.dim("  wrote ") + t.white(str(path)) + t.dim("  + dossier.md / dossier.html / evidence.json"))
            return

        c.print(t.warning(f"  unknown command /{cmd}") + t.dim("  — /help"))

    def _model_command(self, cmd: str, rest: str) -> None:
        """/model lists choices with the current one marked; /model N|id picks one.
        /model plan|work|critic <id> changes one role. /effort [level] likewise."""
        from .loop import describe_models
        from .model_catalog import efforts_for, list_models
        t, c, h, cfg = self.t, self.console, self.harness, self.cfg
        args = rest.split()
        need_list = cmd == "effort" and not args or cmd == "model" and (
            not args or args[0].isdigit() or args[0] in ("plan", "work", "critic") and len(args) > 1 and args[1].isdigit())
        models, problem = list_models(cfg.provider, cfg.base_url, cfg.api_key) if need_list else ([], "")
        try:
            if cmd == "effort":
                if not efforts_for(cfg.provider):
                    c.print(t.dim(f"  {cfg.provider} has no effort setting."))
                    return
                if not args:
                    cur = next((m for m in models if m["id"] == cfg.model_work), None)
                    levels = (cur or {}).get("efforts") or list(efforts_for(cfg.provider))
                    if cfg.provider != "codex":
                        levels = ["auto"] + levels
                    now = cfg.effort or "auto"
                    c.print(t.gold("  Effort  ") + "  ".join(
                        t.bold(t.white(f"[{e}]")) if e == now else t.grey(e) for e in levels))
                    c.print(t.dim("  /effort <level> to change. Higher is slower and uses more of your plan."))
                    return
                c.print(t.gold("  ✓ ") + t.white(h.set_model(effort=args[0])))
                return
            role = "all"
            if args and args[0] in ("plan", "work", "critic"):
                role, args = args[0], args[1:]
            if not args:
                c.blank()
                c.print(t.gold("  Select model") + t.dim("  ·  now: " + describe_models(cfg)))
                if not models:
                    c.print(t.dim(f"  {problem or 'No model list.'} Type /model <model id> to change it."))
                    return
                shown = models if len(models) <= 60 else [
                    m for m in models if m["id"] == cfg.model_work] + models[:59]
                for n, m in enumerate(shown, 1):
                    mark = "❯" if m["id"] == cfg.model_work else " "
                    name = m["name"] if m["name"] != m["id"] else ""
                    line = f"  {mark} {n:>2}. {name:<18} {m['id']:<24} {m.get('note', '')}".rstrip()
                    c.print(t.bold(t.white(line)) if mark == "❯" else t.grey(line))
                if len(models) > len(shown):
                    c.print(t.dim(f"  … {len(models) - len(shown)} more. Type /model <id> for any of them."))
                models = shown
                c.print(t.dim("  /model <number or id> to switch · /model plan|work|critic <id> for one role"
                              " · /effort <level>"))
                return
            pick = args[0]
            if pick.isdigit() and models:
                n = int(pick)
                if not 1 <= n <= len(models):
                    c.print(t.warning(f"  choose 1 to {len(models)}"))
                    return
                pick = models[n - 1]["id"]
            effort = args[1] if len(args) > 1 else None
            c.print(t.gold("  ✓ ") + t.white(h.set_model(model=pick, effort=effort, role=role)))
        except ValueError as exc:
            c.print(t.warning(f"  {exc}"))

    def _print_status(self) -> None:
        t, c = self.t, self.console
        s = self.harness.snapshot()
        b, board = s["budget"], s["board"]
        c.blank()
        c.print(t.gold("  run state"))
        c.print(t.dim("    cycle        ") + f"{s['cycle']}   {s['phase']}")
        c.print(t.dim("    jobs         ") + f"{len(s['active'])} running, {len(s['queued'])} queued, "
                f"{board['jobs_done']} done, {board['jobs_failed']} failed, {board['jobs_cancelled']} cancelled")
        c.print(t.dim("    artifacts    ") + "   ".join(
            t.verdict(v)(f"{board['verdicts'].get(v, 0)} {v}") for v in ("admit","defer","reject","pending")))
        c.print(t.dim("    frontier     ") + f"{board['frontier_open']} open / {board['frontier_total']} total")
        c.print(t.dim("    source data  ") + f"distinct results {board['distinct_results']}  ·  "
                f"repeats skipped {board['repeats']}  ·  cycles since new data {board['stalled_cycles']}")
        c.print(
            t.dim("    critic       ")
            + f"{s['critic']['hard_rejects']} killed by hard gates, "
            + f"{s['critic']['model_calls']} needed a model call"
        )
        fq = s.get("falsification") or {}
        c.print(
            t.dim("    falsify      ")
            + f"{fq.get('closed', 0)}/{fq.get('questions', 0)} adversarial checks closed"
            + ("  ·  off" if not self.cfg.falsify else "")
        )
        c.print(
            t.dim("    skills       ")
            + f"{s['skills']['admitted']} admitted / {s['skills']['proposed']} proposed"
            + f" ({s['skills']['rejected']} rejected)"
        )
        c.print(
            t.dim("    usage        ")
            + (f"{b.get('plan') or 'plan'}  " if b["subscription"] else f"${b['spent_usd']:.4f} of ${b['budget_usd']:.2f}  ")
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
        title = t.warning("Run failed") if self.harness.failed else t.gold("Run finished")
        if self.dashboard:
            for row in identity(t, self.cfg, width() - 4):
                print("  " + row)
            print()
        print(t.gold("  ● ") + title + t.grey(f"   {board['elapsed_s']:.1f}s"))
        if self.dashboard:
            print(t.white("    " + clean(self.goal)))
            if self.cfg.provider == "mock":
                print(t.gold("    Simulation · mock decisions and estimated spend"))
            print()
            for a in self.harness.bb.recent_artifacts(5):
                print(t.verdict(a.verdict)(f"    ● {a.verdict:<9}") +
                      t.white(clip(clean(a.title), width() - 30)) + t.dim(f"  {a.id}"))
                if a.verdict_reason:
                    for part in _wrap(clean(a.verdict_reason), width() - 8):
                        print(t.grey("      " + part))
            print()
        # Evidence Court final state: conclusion, dossier/audit and open conflicts
        # stay visible in scrollback after the alternate screen closes.
        from .blackboard import conclusion_view
        view = conclusion_view(getattr(self.harness.bb, "conclusion", None))
        ledger = None
        ev_path = self.harness.run_dir / "evidence.json"
        try:
            if ev_path.is_file():
                ledger = json.loads(ev_path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            ledger = None
        if view or ledger:
            print()
            if view:
                print(t.dim("    conclusion ") + t.bold(t.white(view["label"])))
                body = view.get("statement") or view.get("note") or ""
                for part in _wrap(clean(body), max(24, width() - 8)):
                    print(t.white("      " + part))
            if ledger:
                s = ledger.get("summary") or {}
                dossier = self.harness.run_dir / "dossier.html"
                print(t.dim("    dossier    ") + t.white(str(dossier))
                      + t.dim("  ·  audit ") + t.white(str(ledger.get("audit_id") or "")))
                line = (f"{s.get('admitted_claims', 0)} admitted · {s.get('groups', 0)} group(s) · "
                        f"{s.get('conflicts', 0)} conflict(s) · "
                        f"falsification {s.get('falsification_closed', 0)}/{s.get('falsification_questions', 0)} closed")
                if s.get("adjudications"):
                    line += f" · {s['adjudications']} ruling(s)"
                print(t.dim("    evidence   ") + t.grey(line))
                if s.get("conflicts"):
                    print(t.warning("    review     ") + t.grey(
                        f"{s['conflicts']} unresolved conflict(s) — open dossier.html or /adjudicate"))
        print(
            t.dim("    cycles ")
            + f"{board['cycle']}"
            + t.dim("  jobs ")
            + f"{board['jobs_done']} ok / {board['jobs_failed']} failed / {board['jobs_cancelled']} cancelled"
            + t.dim("  artifacts ")
            + f"{board['artifacts']}"
            + t.dim("  admitted ")
            + f"{board['verdicts'].get('admit', 0)}"
        )
        print(
            t.dim("    usage  ")
            + ((b.get("plan") or "plan") if b["subscription"] else f"${b['spent_usd']:.4f}")
            + t.dim(f"  over {b['calls']} model calls")
        )
        stages = b.get("stages") or {}
        if stages:
            parts = [f"{k} {v.get('calls', 0)}" for k, v in sorted(stages.items(), key=lambda kv: -kv[1].get("calls", 0))
                     if v.get("calls")]
            print(t.dim("    calls  ") + t.grey(" · ".join(parts) or "none")
                  + t.dim(f"  ·  {b.get('tool_calls', 0)} source calls"))
        if self.harness.stop_reason:
            print(t.dim("    reason ") + t.grey(clean(self.harness.stop_reason)))
        if self.dashboard and self.harness.failed and self.last_error:
            print(t.warning("    " + self.last_error))
        if self.harness.report_path:
            print(t.dim("    report ") + t.white(str(self.harness.report_path)))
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
