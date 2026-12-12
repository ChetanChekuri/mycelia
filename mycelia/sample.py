"""A fixed three-document audit. The model supplies all assessments and verdicts."""
from .tools import Tool, ToolRegistry, ToolResult

GOAL = "Which claims in the Study 17 brief can we support?"
RECORDS = {
    "literature": ("Citations", "Both cited papers appear in the index.",
                   "Brief citations: L-21 and L-34. Index entries: L-21, L-34, L-53."),
    "clinical": ("Trial outcomes", "The trial met its primary endpoint.",
                 "Registry S-17. Status: complete. Primary endpoint listed. Results: not posted."),
    "target": ("Record link", "The linked identifier matches the source.",
               "The brief links entry T-412. The source lists T-421 as its only identifier."),
}


def registry():
    tools = ToolRegistry()
    for role, (title, claim, record) in RECORDS.items():
        def lookup(role=role, record=record):
            return ToolResult(ok=True, summary=record, source="sample://study-17/" + role)
        tools.register(Tool("read_" + role, "sample", (role,), "Read the supplied sample record.",
                            {"type": "object", "properties": {}}, lookup))
    return tools


REVIEW = """Audit one claim in a fictional brief using only the supplied excerpt.
Admit if supported, reject if directly contradicted, defer if evidence is insufficient.
Return JSON with verdict (admit, reject or defer), confidence (0 to 1), and reason
(one specific sentence of at most 48 characters)."""
