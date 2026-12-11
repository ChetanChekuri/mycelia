"""Tools that need a GPU, a licence, or a heavy install.

These are registered as UNAVAILABLE rather than omitted, deliberately. Two
reasons:

  1. The planner can see that the capability exists and is blocked, so it
     routes around it instead of inventing a substitute. A model that cannot
     see `dock_vina` will happily assert a docking score from memory.
  2. Swapping in the real implementation is a one-line change: set
     available=True and replace the body. The loop does not change.

Each `requires` string is the actual command you need.
"""

from __future__ import annotations

from .registry import Tool, ToolRegistry, ToolResult, ToolUnavailable

SPECS: list[dict] = [
    {
        "name": "dock_vina",
        "category": "physical_scoring",
        "roles": ("chem", "structure"),
        "description": (
            "Dock a ligand into a prepared receptor with AutoDock Vina and return a "
            "binding affinity estimate in kcal/mol. Scores near -9 or better are "
            "notable; the correlation with real affinity is weak, so treat ranking as "
            "meaningful and absolute values as not."
        ),
        "requires": "pip install vina ; plus a prepared PDBQT receptor and a defined search box",
        "parameters": {
            "type": "object",
            "properties": {
                "receptor_pdbqt": {"type": "string", "description": "path to prepared receptor"},
                "ligand_smiles": {"type": "string"},
                "center": {"type": "array", "description": "[x, y, z] box centre"},
                "size": {"type": "array", "default": [20, 20, 20]},
                "exhaustiveness": {"type": "integer", "default": 8, "minimum": 1, "maximum": 32},
            },
            "required": ["receptor_pdbqt", "ligand_smiles", "center"],
        },
    },
    {
        "name": "admet_ai",
        "category": "property_prediction",
        "roles": ("chem",),
        "description": (
            "Predict 40+ ADMET endpoints (hERG, CYP inhibition, BBB penetration, "
            "hepatotoxicity, clearance, half-life) with ADMET-AI's Chemprop-RDKit GNN. "
            "Predictions carry wide error bars and are only valid inside the training "
            "distribution."
        ),
        "requires": "pip install admet-ai (pulls torch + chemprop; ~2 GB)",
        "parameters": {
            "type": "object",
            "properties": {
                "smiles": {"type": "array", "description": "list of SMILES strings"}
            },
            "required": ["smiles"],
        },
    },
    {
        "name": "cofold_boltz2",
        "category": "structure_acquisition",
        "roles": ("structure",),
        "description": (
            "Co-fold a protein sequence with a ligand using Boltz-2 and return the "
            "complex plus a predicted affinity. Replaces docking when no holo structure "
            "exists. Needs a GPU with >=24 GB."
        ),
        "requires": "pip install boltz ; CUDA GPU with >=24 GB VRAM",
        "parameters": {
            "type": "object",
            "properties": {
                "sequence": {"type": "string", "description": "protein sequence"},
                "ligand_smiles": {"type": "string"},
            },
            "required": ["sequence", "ligand_smiles"],
        },
    },
    {
        "name": "generate_diffsbdd",
        "category": "generation_editing",
        "roles": ("chem",),
        "description": (
            "Structure-based de novo generation: sample new molecules conditioned on a "
            "binding pocket with DiffSBDD. Output needs validity, synthesizability and "
            "alert filtering before it means anything."
        ),
        "requires": "git clone github.com/arneschneuing/DiffSBDD + CUDA GPU + model checkpoint",
        "parameters": {
            "type": "object",
            "properties": {
                "receptor_pdb": {"type": "string"},
                "pocket_residues": {"type": "array"},
                "n_samples": {"type": "integer", "default": 20, "minimum": 1, "maximum": 200},
            },
            "required": ["receptor_pdb", "pocket_residues"],
        },
    },
    {
        "name": "retrosynth_aizynth",
        "category": "generation_editing",
        "roles": ("chem",),
        "description": (
            "Retrosynthetic route search with AiZynthFinder. Tells you whether a "
            "candidate can actually be made, which kills a large share of generated "
            "molecules. A compound nobody can synthesise is not a candidate."
        ),
        "requires": "pip install aizynthfinder + downloaded USPTO policy models (~1 GB)",
        "parameters": {
            "type": "object",
            "properties": {
                "smiles": {"type": "string"},
                "time_limit_s": {"type": "integer", "default": 60, "minimum": 10, "maximum": 600},
            },
            "required": ["smiles"],
        },
    },
    {
        "name": "pocket_detect",
        "category": "structure_preparation",
        "roles": ("structure",),
        "description": (
            "Detect ligandable pockets in a structure with fpocket or P2Rank and return "
            "ranked pocket centres and volumes. You need a pocket centre before you can "
            "dock anything."
        ),
        "requires": "conda install -c conda-forge fpocket (or install P2Rank)",
        "parameters": {
            "type": "object",
            "properties": {
                "pdb_path": {"type": "string"},
                "top_n": {"type": "integer", "default": 5, "minimum": 1, "maximum": 20},
            },
            "required": ["pdb_path"],
        },
    },
    {
        "name": "prepare_receptor",
        "category": "structure_preparation",
        "roles": ("structure",),
        "description": (
            "Clean a raw PDB for docking: add missing atoms and loops, protonate at a "
            "given pH, strip waters, write PDBQT. Skipping this step is the most common "
            "cause of meaningless docking scores."
        ),
        "requires": "pip install pdbfixer openmm meeko",
        "parameters": {
            "type": "object",
            "properties": {
                "pdb_path": {"type": "string"},
                "ph": {"type": "number", "default": 7.4},
            },
            "required": ["pdb_path"],
        },
    },
]


def register(reg: ToolRegistry) -> None:
    for spec in SPECS:
        _add_stub(reg, spec)


def _add_stub(reg: ToolRegistry, spec: dict) -> None:
    name = spec["name"]
    requires = spec["requires"]

    def body(**_kwargs) -> ToolResult:
        raise ToolUnavailable(
            f"{name} is not installed in this deployment. To enable it: {requires}. "
            f"Do NOT substitute an estimate from memory — report the capability gap "
            f"instead and pick a different approach."
        )

    reg.register(
        Tool(
            name=name,
            category=spec["category"],
            roles=spec["roles"],
            description=spec["description"],
            parameters=spec["parameters"],
            fn=body,
            available=False,
            requires=requires,
        )
    )
