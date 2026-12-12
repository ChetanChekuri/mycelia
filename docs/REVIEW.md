# Mycelia engineering review

This review covers the local Python package, CLI, tool registry, data adapters,
tests, packaging and static website. It evaluates software behavior. No model
accuracy, clinical validity or external API availability was measured.

## Main findings and changes

| Area | Finding | What changed |
| --- | --- | --- |
| Product and distribution | The README referenced a missing site. Packaging advertised a public source repository and the checkout carried an MIT grant. | Added a scroll-driven walkthrough with an interactive mock terminal. Updated the license notice and package metadata. The preview has no account service or research backend. |
| Run lifecycle | Same-second starts could share a log. A timed shutdown could exit before saving, and failed reports could be silently reported as successful. | Each run creates a unique directory. Shutdown waits for active calls, reports use atomic replacement, and fatal loop or output failures signal an unsuccessful exit. |
| Planning and review | The loop paired jobs and questions by list position. Even a rejected artifact could resolve an unrelated question. | Explicit IDs link work to open questions. A job needs an admitted artifact to resolve its question. Planner retirement remains a separate operation. |
| Evidence | A partial URL, empty source or unrelated last result could be counted as support. | Workers cite a numbered tool result or unique exact source. Reviewers receive a bounded evidence excerpt for summarized findings. Candidate attribution checks for matching structures. This records origin, without establishing scientific truth. |
| Worker isolation | Role filtering affected advertised tools but dispatch accepted other names. | Workers enforce the role allowlist before dispatch. Numeric arguments reject booleans and non-finite values. |
| Providers | Malformed arrays broke parsing and some paths swallowed budget exceptions. | Invalid list fields fall back to empty lists. Retries recheck estimated spend. Budget exhaustion propagates through review and induction. Config summaries and representations hide keys. |
| State and reports | Serialized artifact types displaced the event name. Review reasons were hard to inspect. | The event name stays in kind. Artifact type moves to artifact_kind. Added cycle and budget records, review reasons, a mock warning and /review in the harness. |
| External tools | A sleeping rate limiter blocked unrelated hosts. Concurrent cache writes shared a destination. Enabled Python workers shared a script and inherited secrets. | Throttle locks are per host, cache writes replace complete entries, and optional child interpreters use separate working directories and a minimal environment. |
| Terminal | The transcript scrolled away during input, and findings required copying identifiers. | A responsive dashboard keeps the prompt visible. The four-action menu and a keyboard-driven findings list cover common tasks. Advanced commands remain available through `/help all`. |
| Unattended runs | A readable report previously required an explicit save or shutdown. Queued work could look like running work. | Automatic snapshots preserve progress between cycles. Queued, running, completed and cancelled jobs are counted separately. Manual stepping is optional. |
| Onboarding | Mock reasoning still made network requests and runs were unbounded by default. | The new offline demo uses synthetic tools. A cycle limit works with any provider. Normal runs have no fixed cycle count. The default stop threshold is five consecutive cycles without new source data. |
| Duplicate work | Two workers could publish the same claim, and rewording could look like progress. | The board records exact repeats atomically and tracks unique nonempty tool results supporting admitted or deferred claims. Fingerprints include the tool, source, summary and data. Volatile fields can change the fingerprint. |
| Provider failures | The client retried permanent access failures, and retries could outlive a stop request. | HTTP 401 and 403 stop dispatch. Temporary failures use interruptible backoff. A numeric retry delay longer than the request timeout ends the run. The CLI handles SIGTERM on POSIX. |

## Operational limits

1. **Keep generated Python disabled on a workstation with secrets.** A subprocess can still read local files, make network requests and consume resources. A separate execution environment is needed before exposing that option to other users.
2. **Treat spend as an estimate.** Fixed token rates and reported usage drive the counter. Concurrent requests can overshoot. When a provider omits usage, tokens are estimated from text length (about four characters a token) and the report says how many calls were estimated. Use provider-side spending controls for paid workloads.
3. **Review results before acting.** A model can misinterpret a correctly cited record. The chemistry fallback is a heuristic and seven external tool registrations are placeholders. Validate adapter responses against fixtures and measure review quality on a labeled evaluation set before making performance claims.
4. **Plan for long runs.** Job history is capped at 100 records. Artifacts, questions, steering history and disk logs still grow. `--resume <run-dir|latest>` rebuilds the board from `events.jsonl` (design and limits in `mycelia/resume.py`). Jobs in flight at a stop are cancelled and re-planned, and spend from a killed cycle after its last logged job is not recovered. Requests already in progress may delay shutdown.
5. **Treat files as sensitive.** Logs, Markdown and the HTTP cache can contain research topics and external content. Serve only the web directory. The mock terminal accepts commands against a fixed sample in browser memory. A production shared workspace would require authentication, access control and a retention policy.
6. **Check distribution separately.** The local notice and package metadata do not configure remote repository visibility, change Git history or remove previously distributed copies.

## Verification

Run from the repository root after installing the launcher with `uv tool install --editable .`.

```sh
python3 -m unittest discover -s tests
mycelia --demo
mycelia --demo --step
node --test tests/console.test.cjs
mycelia --list-tools
python3 -m http.server 8020 --bind 127.0.0.1 -d web
```

Offline tests cover the harness, dashboard and keyboard. The integration
suite uses the non-demo provider adapter with simulated HTTP responses and
a local catalog. Tests cover duplicate submissions, changed records, access
failure, retry delays and a CLI subprocess receiving SIGTERM. A POSIX
pseudoterminal exercise checked automatic completion, command selection,
record inspection, window resizing and terminal restoration. The images in
the README render frames from those sessions.

The original walkthrough was checked in a browser at desktop and narrow
widths. The latest mock console was checked with Node and a simulated DOM.
A browser was unavailable for the final visual pass. The terminal film used a live
ChatGPT sign-in through Codex with GPT-6-Luna at high reasoning. The recorded
sample made three worker calls and three review calls over synthetic documents.
Other live providers, external databases, GPU tools, native Windows terminals
and deployment remain unverified.
