# What data leaves this computer

Mycelia runs on your computer. This page lists everything it sends elsewhere, so you can decide what to ask it.

## Never sent anywhere
- **Project history, watch schedules and reviewer notes.** The `projects/` folder holds them. Override it with `MYCELIA_PROJECTS`.
- **Saved briefs and exports.** HTML, Markdown, CSV and JSON files.
- **Run logs.** The `runs/` folder holds them.
- **API keys.** They are read from your own environment or `.env` and sent only to the provider they belong to. The local web page never receives them.
- **The MCP server (`mycelia --mcp`).** It talks to your MCP client through pipes on this computer and opens no port. The client's own model sees what the tools return (for example a brief); see [MCP.md](MCP.md).
- **The local web page.** It listens on `127.0.0.1` only and needs a token that is printed for this session.

## Mock demo and recorded sample
- **Offline demo (`--demo`):** sends nothing.
- **Recorded sample:** replays a saved run.

## Sent to the model you choose (live research only)
The model provider receives:
- your question;
- the research brief;
- the findings and evidence excerpts the run has gathered;
- the agents' instructions.

**Where it goes depends on how you choose the model:**

| How you choose the model | Where the text goes |
|---|---|
| `--provider codex` | OpenAI, through your own ChatGPT sign-in in the Codex CLI |
| `--provider claude` | Anthropic, through your own Claude sign-in in Claude Code |
| An API provider (`openai`, `anthropic`, `openrouter`, `groq`, `together`, `deepseek` and others) | That provider's API, with your own key |
| `--provider ollama` | Your own Ollama server; by default on this computer |

Each provider's own data terms apply, including whether it keeps or trains on what you send. Check them before you send anything confidential. A good rule is to ask only about public targets and drugs unless your agreement with the provider covers confidential work.

## Sent to public research databases (live research only)
Lookups send only search terms and identifiers to public services: target and gene names, disease names, drug names, NCT numbers, PMIDs and DOIs. They never send your notes, your whole question or the model's text.

- ClinicalTrials.gov (`clinicaltrials.gov`): trials.
- ChEMBL and other EMBL-EBI services (`www.ebi.ac.uk`): drug mechanisms and targets.
- AlphaFold (`alphafold.ebi.ac.uk`): predicted structures.
- openFDA (`api.fda.gov`): approvals and labels.
- PubMed and NCBI E-utilities (`eutils.ncbi.nlm.nih.gov`): papers.
- Europe PMC (`europepmc.org`): papers.
- bioRxiv (`api.biorxiv.org`): preprints.
- UniProt (`rest.uniprot.org`): proteins.
- RCSB PDB (`search.rcsb.org`, `data.rcsb.org`): structures.
- Open Targets (`api.platform.opentargets.org`): target–disease associations.
- PubChem (`pubchem.ncbi.nlm.nih.gov`): compounds.

These services may log requests like any website. Some responses are cached in `.cache/` on this computer.

## Links in briefs
Briefs and reports link to source pages (for example a PubMed or ClinicalTrials.gov page). Nothing is fetched until you click a link.
