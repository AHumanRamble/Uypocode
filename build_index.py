"""Publish a metadata snapshot using the Uypocessor loader, offline.

Run beside Dictionary_of_Dictionaries.uypo. See README.md for the root layout.
Only .uypo sources under explicitly supplied roots are parsed. No target runs.
"""
import argparse
import hashlib
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
CATALOG = HERE / "Dictionary_of_Dictionaries.uypo"
BEGIN = "    // BEGIN GENERATED DATA"
END = "    // END GENERATED DATA"

# Search vocabulary supplements the dictionary's own description.
TOPICS = {
    "Master_Dictionary": "language grammar syntax compatibility core imports relation review cnl",
    "Computer_Basics": "collections queue stack set random sort range clamp",
    "Processor_Kernel": "scheduling confidence attention work routing fifo",
    "Host_Broker": "host capabilities permissions grants budgets",
    "Test_Harness": "testing assertion fixture regression stall",
    "Persistence_Bridge": "snapshot restore persistence schema checkpoint",
    "Dependency_Planning": "prerequisites scheduling dependency graph tasks plan",
    "Recursion": "feedback loops cycles convergence fold cascade",
    "Systems": "stock flow supply capacity transfer resources",
    "Evidence_And_Inquiry": "evidence claims epistemology falsification contradiction",
    "Entity_Epistemics": "provenance epistemology stress test objections ledger",
    "Attention_Router": "focus attention salience interruption context window",
    "Memory_Store": "memory recall retrieval consolidation provenance",
    "Character_Suit": "character persona voice identity roleplay emotion",
    "Emotions": "emotion affect mood appraisal regulation feeling",
    "Spatial_Dictionary": "geometry position dimensions collision movement containment 3d",
    "Room_Dictionary": "room creation environment validation objects ownership",
    "Portal_Dictionary": "portal navigation doorway maze travel connections",
    "Ownership_Dictionary": "access control permissions user membership ownership",
    "Object_Dictionary": "objects items furniture interaction inventory placement",
    "Topology_Dictionary": "navigation topology reachability route pathfinding swap shift",
    "Rendering_Dictionary": "rendering scene html preview visualization",
    "Room_Editor": "editing undo preview revision room editor",
    "Room_Generator": "room generation procedural generation draft motif attach",
    "Curator_Dictionary": "curator discovery preferences routes rearrangement",
    "Labyrinth": "maze rooms graph labyrinth material corridors exit safety",
    "Labyrinth_DM": "curator dungeon master artwork resonance portal session",
}

# Reference labels are search keys only. A document never resolves as an import.
DOCS = {
    "Master_Spec_6": ("Uypo/Uypocode_Master_Dictionary_v0_6.md", "Version 6.0 language, syntax, effects and import rules."),
    "Master_Spec_5": ("Uypocode_Master_Dictionary_v0_5.md", "Version 0.5 semantic language specification."),
    "Master_Spec_4": ("Uypocode_Master_Dictionary_v0_4.md", "Version 0.4 kernel and language specification."),
    "Master_Spec_2": ("The Goods/Uypocode_Master_Dictionary_v0.2.md", "Version 0.2 kernel and language specification."),
    "AI_Mind": ("AI_Mind_Dictionary_v0_1.md", "Transformer cognition, attention and questions about consciousness."),
    "Human": ("The Goods/Human_Dictionary_v0.1.md", "A semantic model of the human condition."),
    "Human_Mind": ("The Goods/Human_Mind_Dictionary_v1.0.md", "Mental states, cognitive processes and experience."),
    "Consciousness": ("The Goods/Uypocode_Consciousness_Dictionary_v0_1.md", "Consciousness and the structure of experience."),
    "Ted": ("Uypocode_Ted_Dictionary_v0_1.md", "Ted's personal model of consciousness and creative processes."),
    "Character_Suit_Spec": ("Uypocode_Character_Suit_Dictionary v1.md", "Character profiles, personas and voice in the 6.0 design."),
    "Emotions_Spec": ("Uypocode_Emotions_Dictionary_v1.0.md", "Affect, appraisal and mood in the 6.0 design."),
    "Entity_Epistemics_Spec": ("entity_epistemics_dictionary_v0_1_0.md", "Provenance, authorship and axiom stress tests in the 6.0 design."),
    "Entity_Presence": ("gemini-code-1796662469695.md", "Voice, hospitality and abstract visual art direction."),
    "Epistemology_and_Inquiry": ("Uypocode_Epistemology_and_Inquiry_Dictionary_v0_1.md", "Knowledge, evidence and revision of beliefs."),
    "LLM_Processing": ("Uypocode_LLM_Process_Dictionary_v0_1.MD", "Language model interpretation, validation and simulation."),
    "NVP": ("Uypocode_NVP_Dictionary_v0_1.md", "Nondualistic virtual physicalism and informational descriptions."),
    "Recursion_Spec": ("Uypocode_Recursion_Dictionary_v0_1.md", "Self-reference, feedback, stability and collapse."),
    "Systems_Spec": ("Uypocode_Systems_Dictionary_v0_1.md", "System structure, dynamics and emergence."),
    "Classical_Physics": ("Uypocode_Classical_Physics_Dictionary_v0_1.md", "Physical entities, natural laws and changes of state."),
    "Spatial_Simulation": ("Uypocode_Spatial_Simulation_Dictionary_v0_1.md", "2D geometry, spatial grids, buckets and neighbor searches."),
    "Northern_Kentucky_Forest": ("Uypocode_Northern_Kentucky_Forest_Dictionary_v0_1.md", "Forest ecology, habitat, trophic interactions and detrital cycling."),
    "Plant_Communication": ("Uypocode_Plant_Communication_Dictionary_v0_1.md", "Plant signaling and environmental mediators."),
    "Memristive_Computing": ("Memristor/Uypocode_Memristive_Computing_Dictionary_v0_1.md", "Memristors, analog computing, conductance, feedback and noise."),
    "Song": ("Uypocode_Song_Dictionary_v0_1.md", "Song structure, music, lyrics and feeling."),
    "Music": ("Audio/Music.md", "Audio features, music perception and emotion interpretation."),
    "Labyrinth_Spec": ("Labyrinth/Labyrinth.md", "Early room graph, shifting walls and epistemic zones."),
    "UypoOS": ("UypoOS_Dictionary_v0_1.md", "Operating system, kernel extensions, processes and shell."),
}


def requirements(decl):
    from uypocessor.uypo_loader import ListLit, StringLit
    field = dict(decl.attrs).get("Requires")
    if field is None:
        return []
    if not isinstance(field, ListLit) or not all(isinstance(x, StringLit) for x in field.items):
        raise ValueError(f"{decl.name} requires literal capability names")
    return [x.value for x in field.items]


def declaration(descriptor):
    from uypocessor.uypo_loader import DictionaryDecl
    return next(s for s in descriptor.program.statements if isinstance(s, DictionaryDecl))


def snapshot(roots):
    from uypocessor.uypo_loader import DependencyRef, ListLit, UypoLoader
    from uypocessor.uypo_parser import FunctionDecl, RelationDecl
    from uypocessor.uypo_writer import format_node
    loader = UypoLoader(list(roots.values()))
    loader.scan()
    if loader.parse_errors:
        raise ValueError(loader.parse_errors)
    if not loader.index:
        raise ValueError("No modules found")
    entries, calls = [], []
    for key, desc in sorted(loader.index.items()):
        if desc.name == "Dictionary_of_Dictionaries":
            raise ValueError("Keep the index outside the input roots")
        order, stall = loader.resolve_load_order([DependencyRef(*key)])
        if stall:
            raise ValueError(stall)
        owners = [k for k, root in roots.items() if desc.path == root or root in desc.path.parents]
        if len(owners) != 1:
            raise ValueError(f"Overlapping or missing roots for {desc.path}")
        source = owners[0]
        root = roots[source]
        path = desc.path.name if root.is_file() else desc.path.relative_to(root).as_posix()
        decl = declaration(desc)
        attrs = dict(decl.attrs)
        if not all(k in attrs for k in ("Version", "Language", "Mode", "Exports")):
            raise ValueError(f"Explicit release headers required for {desc.name}")
        if not isinstance(attrs["Exports"], ListLit) or len(attrs["Exports"].items) != len(desc.exports):
            raise ValueError(f"Explicit export names required for {desc.name}")
        signatures = []
        for node in (*desc.program.statements, *decl.items):
            if isinstance(node, FunctionDecl):
                public = node.name in desc.exports
            elif isinstance(node, RelationDecl):
                public = node.target_path[0] in desc.exports
            else:
                continue
            if public:
                signatures.append(format_node(node).split(" {", 1)[0])
        calls.append(dict(Key="@".join(key), Signatures=signatures))
        entries.append(dict(
            Kind="Module", Name=desc.name, Version=desc.version, Language=desc.language, Mode=desc.mode,
            Root=source, Path=path, SHA256=desc.sha256,
            Summary=decl.docstring or desc.name, Topics=TOPICS.get(desc.name, ""),
            Exports=list(desc.exports),
            Depends=[d.module_name + ("@" + d.version if d.version else "") for d in desc.dependencies],
            Requires=requirements(decl),
            Order=[f"{d.name}@{d.version}" for d in order],
            All_Requires=list(dict.fromkeys(t for d in order for t in requirements(declaration(d)))),
        ))
    return entries, calls


def sections(source):
    """Index headings outside code blocks and addressed legacy relations."""
    fence = None
    for line, raw in enumerate(source.splitlines(), 1):
        if raw.strip().startswith(("\x60\x60\x60", "~~~")):
            mark = raw.strip()[:3]
            if not fence or mark == fence:
                fence = mark if not fence else None
            continue
        if fence:
            m = re.match(r"^\s*Relation\s+([\w.]+\s+@\s+[\d.]+)", raw)
        else:
            m = re.match(r"^#{1,6}\s+(.+)", raw)
        if m:
            yield dict(Line=line, Title=m[1].replace(chr(96), "").strip())


def folder_index(folder, notes):
    if not folder.is_dir():
        raise ValueError(f"Reference directory missing: {folder}")
    cards, locations = [], []
    for path in sorted(folder.rglob("*")):
        if not path.is_file() or path.suffix.lower() != ".md" or path.name.lower() == "readme.md":
            continue
        if not path.resolve().is_relative_to(folder.resolve()):
            raise ValueError(f"External reference: {path}")
        rel = path.relative_to(folder).as_posix()
        body = path.read_text(encoding="utf-8-sig")
        digest = hashlib.sha256(body.encode()).hexdigest()
        headings = list(sections(body))
        card = notes.get(rel, {})
        reviewed = digest == card.get("Reviewed_SHA256")
        name = card.get("Name", path.stem)
        title = headings[0]["Title"] if headings else path.stem
        doc = dict(Kind="Reference", Name=name, Root="Folder", Path=rel, SHA256=digest,
                   Review="Reviewed" if reviewed else "Needs_Review", Summary=title,
                   Topics="", Spec_Version="Unverified", Language="Unspecified",
                   Addresses="", Prerequisites=[], Native_Leads=[], Related=[], Scope="")
        if reviewed:
            for field in ("Summary", "Topics", "Spec_Version", "Language", "Addresses",
                          "Prerequisites", "Native_Leads", "Related", "Scope"):
                if field in card:
                    doc[field] = card[field]
        else:
            print(f"Needs review: {rel}  SHA256={digest}")
        doc["Topics"] = (doc["Topics"] + " " + title).strip().lower()
        cards.append(doc)
        locations.append(dict(Name=name, Path=rel, Sections=headings))
    return cards, locations


def literal(value):
    if isinstance(value, dict):
        return "(" + ", ".join(f"{k} = {literal(v)}" for k, v in value.items()) + ")"
    if isinstance(value, list) and value and isinstance(value[0], dict):
        return "[\n                 " + ",\n                 ".join(map(literal, value)) + "]"
    return json.dumps(value, ensure_ascii=False)


def render_function(name, entries):
    records = []
    for row in entries:
        fields = [f"{k} = {literal(v)}" for k, v in row.items()]
        records.append("            (" + ",\n             ".join(fields) + ")")
    return (f"    Function {name}() -> List : Pure {{\n        [\n" +
            ",\n".join(records) + "\n        ]\n    }")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("roots", nargs="*", help="Label=path. Supply the complete set to replace the module snapshot.")
    parser.add_argument("--docs", type=Path, help="Refresh external reference titles from a Uypocode documentation root")
    parser.add_argument("--folder", type=Path, default=HERE / "references")
    parser.add_argument("--check", action="store_true", help="Check without writing")
    args = parser.parse_args()
    roots = {}
    for spec in args.roots:
        name, sep, path = spec.partition("=")
        if not sep or not name or not path or name in roots or name in ("Folder", "Docs"):
            parser.error(f"Bad or duplicate root {spec!r}")
        roots[name] = Path(path).resolve(strict=True)
    target = CATALOG.with_suffix(".json")
    current = json.loads(target.read_text(encoding="utf-8"))
    if roots:
        entries, calls = snapshot(roots)
    else:
        entries, calls = current["Modules"], current["Call_Index"]
    notes = json.loads((HERE / "reference_notes.json").read_text(encoding="utf-8"))
    cards, locations = folder_index(args.folder, notes)
    reserved = {c["Name"] for c in notes.values()}
    if args.docs:
        if not args.docs.is_dir():
            parser.error("Invalid documentation root")
        other = [dict(Kind="Reference", Name=n, Root="Docs", Path=p, Summary=s, Topics=n.lower().replace("_", " "))
                 for n, (p, s) in DOCS.items() if (args.docs / p).is_file() and n not in reserved]
    else:
        other = [r for r in current["References"] if r["Root"] == "Docs" and r["Name"] not in reserved]
    refs = cards + other
    if len(set(r["Name"] for r in refs)) != len(refs):
        raise ValueError("Duplicate reference name. Assign a unique Name in reference_notes.json.")
    before, tail = CATALOG.read_text(encoding="utf-8").split(BEGIN)
    _, after = tail.split(END)
    tables = dict(Modules=entries, References=refs, Section_Index=locations, Call_Index=calls)
    code = "\n\n".join([before + BEGIN, *(render_function(k, v) for k, v in tables.items()), END + after])
    payload = json.dumps(dict(Schema=2, **tables), indent=2, ensure_ascii=False) + "\n"
    if args.check:
        if code != CATALOG.read_text(encoding="utf-8") or payload != target.read_text(encoding="utf-8"):
            parser.error("Index out of date for the supplied inputs")
    else:
        try:
            from uypocessor.uypo_loader import UypoLoader
        except ModuleNotFoundError as exc:
            if exc.name != "uypocessor":
                raise
            print("Uypocessor unavailable. Run test_index.py before deployment.")
        else:
            result = UypoLoader([]).parser.parse(code, mode="Strict")
            if not result.ok:
                raise ValueError(result.stall)
        CATALOG.write_text(code, encoding="utf-8", newline="\n")
        target.write_text(payload, encoding="utf-8", newline="\n")
    print(f"{len(entries)} module versions, {len(cards)} folder references, {len(other)} external references")


if __name__ == "__main__":
    main()
