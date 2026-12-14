# Dictionary of Dictionaries · 0.2.0

Read [the working collection](Dictionary_of_Dictionaries.md) for a topical guide to the four included sources. The snapshot also retains 23 external references and 28 native module versions. The JSON and Uypocode files contain the same lookup data. The catalog is a standalone dictionary and makes no change to the kernel, its default scan or existing saves.

## Query before loading

With the general processor on the Python path, point a discovery loader at the index file alone. Normal kernel scans can still parse everything in their configured roots. Passing a dictionary folder as a boot program can eagerly evaluate its contents.

```python
from uypocessor.uypo_loader import UypoLoader

loader = UypoLoader(["Dictionary_of_Dictionaries.uypo"])
loader.scan()
evaluate = loader.evaluator.eval_source
evaluate('Import Dictionary_of_Dictionaries@"0.2.0" as D', mode="Strict")
print(evaluate('D.Operations("Stock.Project")', mode="Strict"))
print(list(loader.workspace.modules))
```

| Question | Example |
| --- | --- |
| Which specifications are in the working folder? | `D.Folder()` |
| Which reference documents or native modules cover a topic? | `D.Search("feedback")` |
| Where is a particular concept discussed? | `D.Locate("virtual shadow", "Ted")` |
| Who directly exports a name? | `D.Providers("Clamp")` returns both Emotions and Computer_Basics |
| What public declarations match a function, receiver or method? | `D.Operations("Stock", "Systems@0.1.0")` |
| Which versions exist? | `D.Versions("Master_Dictionary")` |
| What would the loader need? | `D.Preview("Character_Suit", "1.0.0", [], ["Emotions@1.0.0"])` |

Search and Locate use case-insensitive substrings and treat underscores as spaces. Locate covers Markdown headings and addressed relation declarations. Lines are one-based. Providers and Operations use exact case. Operations reads the source declarations of exported functions and relations on exported receivers. Its signature includes declared effects. Inherited methods, runtime extensions and local aliases may change what is callable.

`Preview(Module_Name, Pin = Null, Grants = [], Active = [])` returns Target, Pending, Missing_Grants and Committed. A missing grant can limit operations while allowing inspection. Supply active pins from the workspace in question, e.g. `[f"{m.name}@{m.version}" for m in workspace.modules.values()]`. Reject conflicting versions and qualify ambiguous providers. This index cannot see another workspace automatically.

Before a real import, map the selected roots, verify source hashes, and let the loader resolve the pinned dependency chain. Compare live bindings and receiver types with the public schema. Use kernel preview or standalone preview for a proposed call. The catalog never performs a target import or an operation on the caller's behalf.

## Add and revise reference files

1. Put Markdown dictionaries in `references/`. Rebuild with `python build_index.py` from the extracted package. New files receive a searchable entry and line map. Their initial name is the filename without its extension.
2. Edit `reference_notes.json` using the existing cards as examples. A card's key is its path relative to the reference folder. Choose a unique Name. Prerequisites reflect the source, Related is an editorial link, and Native_Leads lists possible modules to inspect.
3. After reviewing a revision, copy the SHA256 printed by the builder into Reviewed_SHA256 and rebuild. A changed hash suppresses stale descriptions, version claims and native leads until review. The title and heading map refresh immediately on rebuild.
4. Run `python build_index.py --check` to detect drift without rewriting. Run `python -m unittest -v test_index` with Uypocessor available. The hand-written reading guide and its line numbers should also be updated when revising a featured source.

The reference refresh uses Python 3.11+ and the existing JSON module cache. With Uypocessor installed, it also parses the generated dictionary. No background watcher is installed. To use a different folder, specify `--folder PATH` on each build and check. Keep the guide outside it. The builder indexes Markdown files recursively except README.md.

## Update native sources

Use the general processor checkout with its pinned dependencies. The package includes the four source documents, index, builder, tests and notes. External module bodies and older external documents remain in their source collections.

| Root | Map to |
| --- | --- |
| Folder | Included references directory |
| Local | Directory holding master_dictionary_v7_0_1.uypo |
| Processor | [Uypocessor shared dictionaries](https://github.com/TedMcFerg/Uypocessor/tree/codex/general-processor/dictionaries) |
| Portal | Ten standalone room, portal, editor, generator and curator files from the Uyportal Git collection |
| Uyportal | [Labyrinth modules](https://github.com/TedMcFerg/Uyportal/tree/Second/uyportal/dictionaries/uyportal) |
| Docs | Uypocode parent directory containing external specifications |

Supply the **complete** set of module roots to replace the native snapshot. Roots must be disjoint and exclude this catalog. The optional --docs flag refreshes external titles. Omitting the roots keeps the cached native records and cannot verify changes to their sources.

```text
python build_index.py Local=master_dictionary_v7_0_1.uypo Processor=path/to/Uypocessor/dictionaries Portal=path/to/room-modules Uyportal=path/to/uyportal/dictionaries/uyportal --docs path/to/Uypocode
```

A source hash uses UTF-8 text with any BOM removed and line endings normalized to LF. When using the JSON directly, match each Name@Version in Order to a Modules record and resolve Path under its trusted Root. Check SHA256 against the text that will actually be parsed. Stop on missing or changed sources. Neither a cached module nor a related reference establishes availability in a particular installation.
