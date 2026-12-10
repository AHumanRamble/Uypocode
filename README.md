# Uypocode v6

**A lightweight, dual-surface modeling and semantic-execution language built for human–AI collaboration.**

Uypocode v6 bridges the gap between human readability and LLM backend precision. Instead of forcing humans to write heavy boilerplate—or forcing AI agents to guess through loose, ambiguous prose—Uypocode v6 provides a **Dual-Surface, Single-Core** architecture where **Precise English** and **Canonical v6 Syntax** compile to the exact same semantic graph.

---

## Core Architecture

Uypocode v6 is structured around two layers that meet in the middle, backed by a strict three-way runtime boundary.

### 1. Dual-Surface, Single-Core
| Layer | Role | Optimization |
| :--- | :--- | :--- |
| **Human Frontend** *(Precise English)* | Authoring, querying, and refining models | Low friction, readable intent, deterministic English-to-structure compilation |
| **The Middle** *(Canonical v6 Core)* | Shared source of truth (`Structure`, `Instance`, `Relation`, `Stall`) | Minimal syntax, symbolic identity, explicit state transitions |
| **LLM Backend** *(Agent Runtime Protocol)* | Translation, evaluation, proposal generation, and narration | Strict separation of execution vs. inference, epistemic guardrails, low token overhead |

### 2. The Three-Way Runtime Boundary
* **Registry (Immutable Declarations):** Stores loaded `Dictionary`, `Structure`, `Relation`, and `Function` definitions. Loaded atomically and version-pinned per run.
* **Workspace (Mutable Runtime State):** Owns allocated instances, lexical bindings, `Snapshot` captures, active stalls, pending proposals, and an append-only audit log.
* **Host (Concrete Capabilities):** The underlying runtime environment—either `Deterministic` (e.g., a Python + SQLite engine) or `Simulated` (an LLM agent tracing the spec)—that gates concrete capabilities (`Emit`, `Capture`, `Clock`, `Random`, `File_Read`, `File_Write`, `Network`, `Semantic_Provider`, `External_Tool`).

---

## Key Features

* **Precise English Bridge (Controlled Natural Language):** Disciplined English statements compile deterministically via `Core.English.Compile()` into canonical v6 AST. Ambiguity never silently mutates state: in `Strict` mode it stalls (`English_Parse_Failed`); in `Guided`/`Open` mode it produces a reviewable `Semantic_Proposal`.
* **Symbolic-First Addressing:** Human-readable semantic paths (`Systems.Stock`, `Counter.Increment`) serve as canonical identity, eliminating manual numeric address trees and cross-dictionary collisions.
* **Hybrid Expressions & Lean Defaults:** Keeps dot-chaining for relational pipelines (`Pulse.Propagate(Channel).Attenuate(0.5)`) while supporting standard infix operators (`+`, `-`, `*`, `/`, `==`, `!=`, `>`, `<`, `and`, `or`, `not`). Everything defaults to safe boundaries (`Mode = Strict`, `Effects = Pure`, closed schemas unless `: Extensible`).
* **First-Class Epistemic Values:**
  * `Stall` — A recoverable suspension for missing data, type mismatches, unavailable capabilities, or exceeded budgets.
  * `Productive_Stall` — An intentional, non-failing open boundary or load-bearing paradox (e.g., `Subject_Equals_Object`, `Functional_Vs_Felt`) that persists intact rather than forcing false resolution.
  * `Semantic_Proposal` — A boxed candidate inference generated in `Guided` or `Open` mode; inert until explicitly confirmed with `.Accept()`.
* **Explicit Capability & Epistemic Boundaries:** Every dictionary can declare a `Boundary` block (`Models` vs. `Does_Not_Grant`), preventing LLM agents from conflating ontological vocabulary with empirical truth or fabricating unexecuted tool outputs.
* **Bounded, Recoverable Execution:** Built-in `Snapshot`/`Diff`/`Restore`, `Transaction` rollbacks, explicit effect contracts (`Pure`, `Read`, `Write`, `External`), and finite resource budgets (`Max_Steps`, `Max_Call_Depth`, `Max_Retries`, `Max_Allocations`).

---

## Quick Start: Canonical v6 vs. Precise English

Both examples below compile to the exact same type constraints, default `Strict` mode, and `Write` effect contract.

### Canonical v6
```uypocode
Structure Counter {
    "Counter state"
    Value: Number = 0
}

Relation Counter.Increment() -> Counter : Write {
    Self.Value = Self.Value + 1
    Self
}

C := Counter.New(Value = 2)
3.Times { C.Increment() }
```

### Precise English (Human Frontend)
> Define a `Counter` structure representing "Counter state" with a Number field `Value` defaulting to 0.
> Define a Write relation `Increment` on `Counter` that increases `Value` by 1 and returns `Self`.
> Create `C` as a new `Counter` with `Value` 2, then run `C.Increment` 3 times.

### Dictionary Header Example
```uypocode
Dictionary Plant_Signals {
    "Causal vocabulary for inter-plant chemical and electrical signaling"
    Version  = "1.0.0"
    Language = "6.0"
    Mode     = Strict
    Depends  = [Systems@"1.0.0"]
    Requires = ["Emit"]
    Exports  = [Signal, Channel, Communication_Event]

    Boundary {
        Models         = "Traceable records of plant signaling pathways and evidence status"
        Does_Not_Grant = ["Diffusion_Solver", "Clock", "Intentional_Plant_Language"]
    }
}
```

---

## Master Dictionary v6.0 Specification

The core language specification is organized into six compact sections:

1. **Section 0.0 — Kernel, Modules & Capabilities:** Core primitives, symbolic namespaces, implicit `Session` module, atomic loading, `Dictionary` headers, and `Boundary` contracts.
2. **Section 1.0 — Ontology & Values:** `Structure` vs. `Instance`, immutable values, `Stall` / `Productive_Stall` / `Semantic_Proposal`, modes (`Strict`, `Guided`, `Open`), and `Snapshot` semantics.
3. **Section 2.0 — Relations, Effects & Operations:** Hybrid dot/infix syntax, `Self` binding, `Contract` lists, and `Pure`/`Read`/`Write`/`External` effect boundaries.
4. **Section 3.0 — Grammar & Control Flow:** Lexical scoping, strict-Boolean `If`/`Else`, `When` pattern matching, loops, `Try`/`On_Stall`, `Must`, and scoped pronouns (`Self`, `It`, `Item`, `Index`).
5. **Section 4.0 — The Precise English Bridge (CNL Spec):** Deterministic English phrase mappings, typographic rules, round-trip auditability, and epistemic firewalls.
6. **Section 5.0 — Workspace & LLM Agent Runtime:** State stores, five-stage execution pipeline, resource budgets, stall policies (`Halt`, `Continue`, `Interactive`, `Speculative`), and the three-role LLM Agent Protocol (`Translator`, `Evaluator`, `Collaborator`).

---

## Running Uypocode v6

Uypocode v6 supports two explicit Host execution profiles:

* **`Host.Profile = Simulated` (LLM Runtime):** Load the Master Dictionary (and any domain dictionaries) into an LLM session. The agent operates strictly under Section 5.4 rules—separating committed workspace state from commentary, preserving `Productive_Stall` values, refusing to fabricate missing Host capabilities, and reporting outcomes honestly as `Simulated`.
* **`Host.Profile = Deterministic` (Python + SQLite Runtime):** Wire Uypocode to a local deterministic host (e.g., Python + SQLite + FastAPI/Ollama) where:
  * **Registry** tables store append-only, versioned declarations.
  * **Workspace** tables store mutable instances, snapshots, and `SAVEPOINT`-backed transactions.
  * **Host Capabilities** dispatch allowlisted Python tools and route `Semantic_Proposal` confirmations to a human UI.

---

## Ecosystem & Domain Dictionaries

Uypocode v6 is designed to be extended through modular, versioned dictionaries:

* **Cognitive & Persona Modules:** `Emotions` (relational affective processing submodule), `Character_Suit` (composable AI persona runtime), `Entity_Presence`, `Entity_Epistemics`.
* **Systems & Domain Models:** `Systems`, `Recursion`, `Plant_Signals`, `Labyrinth` / `Labyrinth_DM`.
* **Host & Infrastructure Bridges:** `Host_Broker` (capability dispatch, proposal queue, turn budgets), `Persistence_Bridge` (SQLite state & ledger store), `Portal_Renderer` (diegetic room-to-HTML compiler), `Artwork_Catalog` (multi-modal provenance registry).

---

## Strengths & Intentional Limits

**Good At:**
* Modeling complex domains, ontologies, relational systems, and mind/persona architectures.
* Auditable human–AI collaboration with zero silent guessing.
* Treating ambiguity (`Stall`) and irreducible paradox (`Productive_Stall`) as first-class values.
* Enforcing strict epistemic boundaries between what a model *describes* and what a runtime *can actually do*.

**Not Built For:**
* Standalone high-throughput numerical computation or low-level systems programming (delegate heavy compute to `External_Tool` host capabilities).
* Casual, free-form natural-language prompting (Precise English intentionally stalls on ambiguity).
* Legacy v0.1–v0.5 syntax without migration (legacy compatibility adapters live outside the v6 core).
