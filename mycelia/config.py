"""Configuration. Env vars, optional .env file, CLI overrides. Zero dependencies."""

from __future__ import annotations

import os
from dataclasses import dataclass, field, asdict
from pathlib import Path


def _load_dotenv(path: Path) -> None:
    """Minimal .env reader. Does not override already-set environment variables."""
    if not path.is_file():
        return
    for raw in path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, val = line.partition("=")
        key = key.strip()
        val = val.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = val


# Known cheap OpenAI-compatible endpoints, for --provider shorthand.
PRESETS: dict[str, dict[str, str]] = {
    "deepseek": {
        "base_url": "https://api.deepseek.com/v1",
        "key_env": "DEEPSEEK_API_KEY",
        "model": "deepseek-chat",
    },
    "groq": {
        "base_url": "https://api.groq.com/openai/v1",
        "key_env": "GROQ_API_KEY",
        "model": "llama-3.3-70b-versatile",
    },
    "together": {
        "base_url": "https://api.together.xyz/v1",
        "key_env": "TOGETHER_API_KEY",
        "model": "Qwen/Qwen2.5-72B-Instruct-Turbo",
    },
    "openrouter": {
        "base_url": "https://openrouter.ai/api/v1",
        "key_env": "OPENROUTER_API_KEY",
        "model": "qwen/qwen-2.5-72b-instruct",
    },
    "openai": {
        "base_url": "https://api.openai.com/v1",
        "key_env": "OPENAI_API_KEY",
        "model": "gpt-4o-mini",
    },
    "ollama": {
        "base_url": "http://localhost:11434/v1",
        "key_env": "OLLAMA_API_KEY",
        "model": "qwen2.5:14b",
    },
    "anthropic": {
        "base_url": "https://api.anthropic.com/v1",
        "key_env": "ANTHROPIC_API_KEY",
        "model": "claude-haiku-5-5",
    },
    "codex": {"base_url": "", "key_env": "", "model": "gpt-6-luna"},
    # Claude plan (Pro or Max) through the local Claude Code sign-in.
    "claude": {"base_url": "", "key_env": "", "model": "claude-opus-5-5"},
    "mock": {"base_url": "", "key_env": "", "model": "mock"},
}


# Providers that use a signed-in plan on this computer instead of an API key.
# Calls count against the plan's usage limits; there is no dollar spend.
PLANS = {"codex": "ChatGPT plan", "claude": "Claude plan"}


@dataclass
class Config:
    # --- model routing -------------------------------------------------
    provider: str = "mock"
    base_url: str = ""
    api_key: str = field(default="", repr=False)
    # Three roles, so you can route the planner to something smarter than
    # the workers if you want. Default: same cheap model everywhere.
    model_plan: str = ""
    model_work: str = ""
    model_crit: str = ""
    temperature: float = 0.3
    max_tokens: int = 2048
    request_timeout: int = 120
    # Reasoning effort for every role. ChatGPT (Codex) defaults to "high";
    # for API providers "" sends nothing and leaves it to the provider.
    effort: str = ""
    native_tools: bool = True

    # --- loop ----------------------------------------------------------
    max_workers: int = 6
    workers: str = "auto"           # auto | solo | N (0 = solo); see workers.py
    max_jobs: int = 0               # total jobs for the whole run, 0 = no cap
    max_calls: int = 0              # total model calls for the whole run, 0 = no cap
    followup: bool = True           # one targeted job when a single fact could change an unclear answer
    jobs_per_cycle: int = 6
    max_job_steps: int = 8          # tool calls allowed inside one job
    max_tool_strikes: int = 2       # malformed/failed calls before the job dies
    induce_every: int = 3           # cycles between skill-induction passes
    max_cycles: int | None = None
    stall_cycles: int = 5        # consecutive cycles without fresh source data, 0 disables
    falsify: bool = True         # adversarial redteam pass on admitted claims (off in demo/sample)
    max_challenges_per_cycle: int = 2   # cap new falsification questions queued per cycle
    demo: bool = False
    sample: bool = False
    brief: str = "auto"             # auto: read the question into a brief first; off: old seed path
    cycle_pause: float = 0.0        # seconds between cycles, for rate limits

    # --- money ---------------------------------------------------------
    budget_usd: float = 5.0
    price_in_per_mtok: float = 0.30
    price_out_per_mtok: float = 1.20

    # --- io ------------------------------------------------------------
    run_dir: Path = field(default_factory=lambda: Path("runs"))
    http_cache: bool = True
    verbose: bool = False

    @classmethod
    def load(cls, provider: str | None = None, **overrides) -> "Config":
        _load_dotenv(Path(".env"))
        cfg = cls()

        prov = provider or os.environ.get("MYCELIA_PROVIDER") or "mock"
        prov = prov.lower()
        cfg.provider = prov

        preset = PRESETS.get(prov)
        if preset is None:
            raise SystemExit(
                f"unknown provider {prov!r}. known: {', '.join(sorted(PRESETS))}"
            )

        cfg.base_url = os.environ.get("MYCELIA_BASE_URL") or preset["base_url"]
        if preset["key_env"]:
            cfg.api_key = os.environ.get("MYCELIA_API_KEY") or os.environ.get(
                preset["key_env"], ""
            )

        default_model = preset["model"] if prov in PLANS else os.environ.get("MYCELIA_MODEL") or preset["model"]
        cfg.model_plan = default_model
        cfg.model_work = default_model
        cfg.model_crit = default_model

        if prov == "anthropic":
            cfg.native_tools = True

        explicit_workers = overrides.get("max_workers") is not None
        for key, val in overrides.items():
            if val is None:
                continue
            if not hasattr(cfg, key):
                raise SystemExit(f"unknown config key {key!r}")
            cur = getattr(cfg, key)
            if isinstance(cur, Path):
                val = Path(val)
            setattr(cfg, key, val)

        if not explicit_workers:
            from .workers import resolve
            try:
                cfg.max_workers, cfg.jobs_per_cycle, _ = resolve(cfg.workers, prov, cfg.jobs_per_cycle)
            except ValueError as exc:
                raise SystemExit(str(exc)) from None
        if prov in PLANS and cfg.max_cycles is None:
            cfg.max_cycles = 1
        if prov == "codex":
            from .codex_models import check
            cfg.effort = str(cfg.effort or "high").lower()
        else:
            from .model_catalog import check_effort
            cfg.effort = str(cfg.effort or "").lower()
            problem = check_effort(prov, cfg.effort)
            if problem:
                raise SystemExit(problem)
        if prov == "codex":
            for model in dict.fromkeys((cfg.model_plan, cfg.model_work, cfg.model_crit)):
                problem = check(model, cfg.effort)
                if problem:
                    raise SystemExit(problem)
        if prov not in ("mock", "ollama", *PLANS) and not cfg.api_key:
            raise SystemExit(
                f"no API key for provider {prov!r}.\n"
                f"  set {preset['key_env']} in your environment or a .env file,\n"
                f"  or run with --provider mock to try the harness with no key."
            )
        return cfg

    def price(self, tokens_in: int, tokens_out: int) -> float:
        return (
            tokens_in / 1_000_000 * self.price_in_per_mtok
            + tokens_out / 1_000_000 * self.price_out_per_mtok
        )

    def summary(self) -> dict:
        d = asdict(self)
        d["run_dir"] = str(self.run_dir)
        if d["api_key"]:
            d["api_key"] = "[redacted]"
        return d
