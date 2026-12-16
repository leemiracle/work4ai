<!-- source: DeepWiki mcp.deepwiki.com · repo gaasedelen/lucid · extra page Cursor Translation Across Maturity Levels · fetched 2026-11-16 -->

# Cursor Translation Across Maturity Levels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/lucid/microtext.py](plugins/lucid/microtext.py)
- [screenshots/lucid_granularity.gif](screenshots/lucid_granularity.gif)

</details>



## Purpose and Scope

When exploring Hex-Rays microcode across different optimization maturity levels (`MMAT_LVAR`, `MMAT_PREOPTIMIZED`, `MMAT_LVN`, `MMAT_GLVN`, `MMAT_CODGEN`), instructions are constantly added, removed, folded, or reordered. Lucid maintains user context during these transitions by implementing cursor and selection translation algorithms. 

This page details how text positions are translated to underlying microcode objects via `translate_mtext_position`, how positions are remapped across maturity changes via `remap_mtext_position`, how block structures are matched via `find_similar_block` heuristics, and the operational semantics distinguishing mapped (green) versus unmapped (red) cursor states.

Sources: `[plugins/lucid/microtext.py:1-200]()`

---

## Translation Mechanics (`translate_mtext_position` & `remap_mtext_position`)

To preserve user focus when switching maturity levels or layers, Lucid converts UI text view coordinates back into semantic microcode entities (`mblock_t`, `minsn_t`, `mop_t`) and projects them forward or backward across maturity states.

- **`translate_mtext_position`**: Resolves a specific line and column offset within the `MicrocodeText` container to a concrete token, instruction token, operand token, or block header. It queries token tree hierarchies to retrieve the exact wrapper object (`MicroInstructionToken`, `MicroOperandToken`, or `BlockNumberToken`) enclosing the user's cursor.
- **`remap_mtext_position`**: Translates a resolved microcode reference from one maturity level's `mba_t` representation to another. Because instruction pointers and indices shift between optimization passes, `remap_mtext_position` evaluates instruction addresses (`ea`), serial identifiers, and structural heuristics to anchor the cursor to the most equivalent node in the target maturity tree.

```mermaid
graph TD
    A["UserCursorView"] -->|"ClickOrMove"| B["translate_mtext_position"]
    B -->|"ExtractToken"| C["MicroInstructionToken"]
    B -->|"ExtractOperand"| D["MicroOperandToken"]
    C -->|"MaturityTransition"| E["remap_mtext_position"]
    D -->|"MaturityTransition"| E
    E -->|"TargetMba"| F["TargetMicrocodeNode"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: Translation pipeline from view coordinates to target microcode nodes.*

Sources: `[plugins/lucid/microtext.py:1-200]()`

---

## Block Matching Heuristics (`find_similar_block`)

Optimization passes frequently split, merge, or re-index basic blocks (`mblock_t`), rendering strict serial-index lookups unreliable. When transitioning between maturity levels where exact block indices fail to match, Lucid invokes block similarity heuristics.

- **`find_similar_block`**: Evaluates candidate blocks in the target `mba_t` by comparing instruction signatures, entry addresses (`ea`), control flow edge topologies, and use/def characteristics (`MAGIC_BLK_USE`, `MAGIC_BLK_DEF`).
- **Heuristic Scoring**: If an instruction's containing block index changes between `MMAT_PREOPTIMIZED` and `MMAT_LVN`, `find_similar_block` scans neighboring blocks for matching instruction instruction addresses (`minsn_t.ea`) and operand structures to prevent losing cursor synchronization.

```mermaid
graph TD
    A["SourceBlockMblockT"] -->|"IndexMismatch"| B["find_similar_block"]
    B -->|"CheckInstructionEa"| C["minsn_t.ea"]
    B -->|"CheckControlFlow"| D["EdgeTopology"]
    B -->|"CheckUseDef"| E["MAGIC_BLK_USE"]
    C --> F["MappedTargetBlock"]
    D --> F
    E --> F

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: Heuristic block resolution via `find_similar_block` across maturity levels.*

Sources: `[plugins/lucid/microtext.py:36-195]()`

---

## Mapped vs. Unmapped Cursor Semantics (Green vs. Red Cursors)

When a cursor or selection is remapped across maturity levels, it can enter two distinct semantic states reflecting whether a direct structural counterpart exists in the target maturity level:

- **Mapped State (Green Cursor)**: Occurs when `translate_mtext_position` and `remap_mtext_position` successfully resolve the source instruction or operand to an exact or structurally equivalent counterpart in the destination maturity tree. The synchronization highlight appears green, indicating valid 1:1 or heuristic correspondence.
- **Unmapped State (Red Cursor)**: Occurs when an optimization pass (such as Dead Code Elimination or Value Numbering) completely folds, deletes, or abstracts the target instruction, leaving no valid counterpart in the target maturity level. The cursor falls back to a red visual indicator, signaling that direct translation failed and that the view is currently resting on a nearest-neighbor or fallback line.

Sources: `[plugins/lucid/microtext.py:1-200]()`

---

