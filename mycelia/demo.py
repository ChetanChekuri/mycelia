"""Synthetic records for exercising the full loop without external services."""

import re

from .tools import Tool, ToolRegistry, ToolResult

_RECORDS = {
    "literature": "The sample bibliography includes two reviews and one primary study.",
    "clinical": "The sample registry has one trial record with no posted outcomes.",
    "target": "The proposed identifier differs from the one in the sample index.",
    "chem": "The sample catalog has two entries with matching identifiers.",
    "structure": "The sample archive contains a structure record and a revision.",
    "compute": "The sample table contains three records with one duplicate.",
}

_CHECKS = {
    "literature": ("Do the citations match the bibliography?", "admit", .9,
                   "Both citations match the sample index."),
    "clinical": ("Has the trial posted results?", "defer", .5,
                 "The record lists planned outcomes only."),
    "target": ("Does the proposed protein identifier match?", "reject", .1,
               "The two record identifiers differ."),
}


def demo_response(context: str) -> dict | None:
    """Fixed mock completions for a reproducible, offline console walkthrough."""
    if context.startswith("Break a drug-discovery goal"):
        return {"questions": [item[0] for item in _CHECKS.values()]}
    if context.startswith("You are the verifier"):
        for role, (_, verdict, score, reason) in _CHECKS.items():
            if f"\nCITED SOURCE: demo://records/{role}\n" in context:
                return {"verdict": verdict, "confidence": score, "reason": reason}
    if context.startswith("You write the conclusion of a research run"):
        ids = re.findall(r"^\[([\w-]+)\]", context, re.M)
        return {"answer": "unclear", "for": ids[:1], "against": [],
                "statement": "Only the citations check out. The trial record has no posted "
                             "outcomes and the protein identifier does not match, so the sample "
                             "records do not settle the question."}
    if context.startswith("You are the planner"):
        open_ids = {text: qid for qid, text in re.findall(r"^  - \[(q-\d+)\] (.+)$", context, re.M)}
        focus = re.search(r"^ACTIVE FOCUS .*?: (.+)$", context, re.M)
        directions = context.partition("NEW OPERATOR DIRECTIVES")[2].split("\n\n")[0]
        topic = (directions or (focus[1] if focus else "")).lower()
        # The fixed library has one deferred record worth a second look.
        follow_up = "RUN STATE: cycle 1," not in context
        roles = ["clinical"] if follow_up else list(_CHECKS)
        label = "Check for newly posted results" if follow_up else "Check the sample records"
        for role, terms in (("clinical", ("trial", "clinical", "outcome", "registry", "result")),
                            ("target", ("protein", "target", "identifier")),
                            ("literature", ("citation", "literature", "paper", "review"))):
            if any(term in topic for term in terms):
                roles = [role]
                label = "Check the requested record"
                break
        jobs = [{"role": role, "objective": _CHECKS[role][0],
                 "question_id": open_ids.get(_CHECKS[role][0], "")} for role in roles]
        return {"rationale": label, "jobs": jobs}
    return None


def demo_registry() -> ToolRegistry:
    registry = ToolRegistry()
    for role, text in _RECORDS.items():
        def lookup(role=role, text=text):
            return ToolResult(ok=True, summary=text, source=f"demo://records/{role}")

        registry.register(Tool(
            name=f"sample_{role}", category="offline", roles=(role,),
            description="Read a synthetic record from the demo dataset.",
            parameters={"type": "object", "properties": {}}, fn=lookup,
        ))
    return registry
