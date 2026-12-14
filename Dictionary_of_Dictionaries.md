# Dictionary of Dictionaries

**Working collection · Edition 0.2.0**

Start with the question the program needs to answer. Each row points to a document and a place to begin reading it. The four sources use older Uypocode conventions. They supply concepts, examples and constraints for revision. Only entries in `D.Modules()` participate in a native import plan.

| Question | Reference | First stop |
| --- | --- | --- |
| How does a pattern relate to its physical realization? | [NVP](references/Uypocode_NVP_Dictionary_v0_1.md) | §2, especially 30.5–30.8, then §3 |
| What would count as continuity between Ted and a digital model? | NVP | 30.14, line 300, then the worked example in §7.3, line 670 |
| Which feedback loop dominates, and where could a delay change behavior? | [Systems](references/Uypocode_Systems_Dictionary_v0_1.md) | §11.6, line 784, especially 11.63–11.64 |
| How could we model a stock changing over time? | Systems | §§11.4–11.5, then Appendix D, line 2232 |
| Why does a ramble keep coming back to the same idea? | [Ted](references/Uypocode_Ted_Dictionary_v0_1.md) | §8.31, line 557, then Appendix C, line 1140 |
| What does Ted mean by the virtual shadow? | Ted | §8.12, line 280, then NVP §7.3 |
| What information is reconstructed from context? | [AI Mind](references/AI_Mind_Dictionary_v0_1.md) | §7.3.4, line 908, then §7.5, line 1235 |
| What can a model claim about its own experience? | AI Mind | §7.7, line 1589, then §7.8, line 1803 |

## One question across all four dictionaries

*Could a model keep The Rambles going?*

1. **Ted** supplies the creative behavior to look for. In §8.31, the writer circles an idea and returns from a different angle.
2. **Systems** supplies a way to study that recurrence. Treat earlier passages as a stock and ask which feedback encourages a fresh pass and which leads to repetition.
3. **AI Mind** distinguishes what the model can attend to now from what it would have to retrieve. Check what survives after earlier passages leave the context window.
4. **NVP** distinguishes the corpus, its realization in a model, and a claim of personal continuity. A good continuation supplies evidence about writing behavior. Identity remains a separate question.

This is a proposed way to combine the sources. It introduces no import dependencies.

## Before choosing a native dictionary

| Reference key | Possible native starting point | What remains open |
| --- | --- | --- |
| `Systems_Spec` | `Systems@0.1.0` and `Recursion@0.1.0` | Stock operations and bounded feedback are available. The broader claims about resilience and collapse need their own models. |
| `AI_Mind` | `Attention_Router@1.0.0` and `Memory_Store@1.0.0` | Attention routing and memory storage cover part of the design. The old spec also names Consciousness and Recursion as prerequisites. |
| `Ted` | `Character_Suit@1.0.0` and `Emotions@1.0.0` | A profile and voice still need authoring. The portrait itself activates nothing. |
| `NVP` | `Evidence_And_Inquiry@1.0.0` | A ledger can track evidence. NVP's three read operations remain legacy declarations. |

### An example lookup

```uypo
Import Dictionary_of_Dictionaries@"0.2.0" as D
D.Locate("balancing loop", "Systems_Spec")
D.Operations("Stock", "Systems@0.1.0")
D.Preview("Systems", "0.1.0")
```

The first query points to line 828. The second finds `Stock.Project` with a Read effect and `Stock.Advance` with a Write effect. The third gives a tentative load plan. Check the receiver, bindings and permissions in the actual workspace before calling either method.

### Revision practice

Keep each original specification readable. When a concept becomes executable, give the native module its own explicit version, public names and tests. Rebuild the index and check that a concept search, a source lookup and a native operation lookup each tell the right story.
