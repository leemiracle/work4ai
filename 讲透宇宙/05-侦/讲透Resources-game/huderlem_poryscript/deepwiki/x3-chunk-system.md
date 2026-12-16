<!-- source: DeepWiki mcp.deepwiki.com · repo huderlem/poryscript · extra page Chunk System · fetched 2026-11-16 -->

# Chunk System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [emitter/chunk.go](emitter/chunk.go)
- [emitter/emitter.go](emitter/emitter.go)

</details>



The **Chunk System** is the core abstraction used by the `emitter` package to lower high-level Poryscript control flow (like `if`, `while`, and `switch`) into linear GBA assembly. Instead of attempting to emit assembly in a single pass, Poryscript decomposes scripts into discrete `chunk` objects that logically branch to one another.

## The Chunk Abstraction

A `chunk` represents a contiguous sequence of assembly commands that ends in either a branch (jump), a terminal command (`end`/`return`), or a fallthrough to another chunk.

### Chunk Structure
The `chunk` struct is defined in `emitter/chunk.go` and contains the following key fields:
*   **`id`**: A unique integer identifying the chunk within a script. `id: 0` is reserved for the main script entrypoint [emitter/chunk.go:22-25]().
*   **`returnID`**: The ID of the chunk that this chunk should return to after completing its logic. If `-1`, the chunk ends the script execution [emitter/chunk.go:15](), [emitter/chunk.go:74-76]().
*   **`statements`**: A slice of `ast.Statement` (specifically commands and labels) that make up the body of the chunk [emitter/chunk.go:17]().
*   **`branchBehavior`**: An implementation of the `brancher` interface that defines how this chunk branches to other chunks (e.g., `if` conditions or `switch` cases) [emitter/chunk.go:18]().

### Data Flow: AST to Chunks
The `Emitter.emitScriptStatement` function initializes the process by creating the first chunk from the script's body [emitter/emitter.go:167-169](). It then iterates through statements, splitting the current chunk whenever it encounters a control-flow statement [emitter/emitter.go:172-218]().

#### Mapping Poryscript to Chunk Entities
The following diagram shows how the `Emitter` transforms high-level Poryscript constructs into `chunk` objects.

**Entity Mapping: Poryscript Source to Chunk Objects**
```mermaid
graph TD
    subgraph "Natural Language / Source Space"
        P_SCRIPT["script MyScript { ... }"]
        P_IF["if (flag(FLAG_A)) { ... }"]
        P_CMD["message('Hello')"]
    end

    subgraph "Code Entity Space (emitter package)"
        E_EMITTER["Emitter.emitScriptStatement"]
        E_CHUNK_0["chunk (id: 0)"]
        E_CHUNK_IF["chunk (id: 1, branchBehavior: jump)"]
        E_CHUNK_POST["chunk (id: 2, returnID: -1)"]
    end

    P_SCRIPT --> E_EMITTER
    E_EMITTER --> E_CHUNK_0
    P_IF --> E_CHUNK_IF
    P_CMD --> E_CHUNK_0
    E_CHUNK_0 -.->|"splitChunkForBranch"| E_CHUNK_IF
    E_CHUNK_IF -.->|"returnID"| E_CHUNK_POST
```
Sources: [emitter/emitter.go:159-172](), [emitter/chunk.go:13-19](), [emitter/chunk.go:94-111]()

---

## Splitting and Branching

### `splitChunkForBranch`
When the emitter encounters a control-flow node (like an `IfStatement`), it must split the current sequence of statements. The function `splitChunkForBranch` handles this logic [emitter/chunk.go:94-111]().

1.  **Check Position**: If the control-flow statement is the last in the current chunk, the `returnID` remains the same as the current chunk's `returnID` [emitter/chunk.go:96-99]().
2.  **Create Post-Logic Chunk**: If there are statements following the branch, `createPostLogicChunk` is called to wrap the remaining statements into a new chunk [emitter/chunk.go:104-108]().
3.  **Update Links**: The current chunk's `returnID` is updated to point to this new "post-logic" chunk, ensuring that once the branch logic finishes, execution resumes at the correct point [emitter/chunk.go:108]().

### ReturnID Semantics
The `returnID` is critical for maintaining the call stack of nested blocks.
*   **`returnID = -1`**: Signals that the chunk should emit a terminal command (`end` or `return`) [emitter/chunk.go:74-76]().
*   **`returnID > 0`**: Signals that the chunk should `goto` the specified chunk ID unless it can fall through [emitter/chunk.go:77-81]().

---

## Label Rendering and Collision Avoidance

### Label Formats
Chunks are rendered into assembly labels using the script name and the chunk ID [emitter/chunk.go:21-27]().
*   **Main Entrypoint**: Rendered as `ScriptName::` (Global) or `ScriptName:` (Local) [emitter/chunk.go:31-37]().
*   **Sub-Chunks**: Rendered as `ScriptName_ID:`. These are always rendered with a single colon as they are internal to the script [emitter/chunk.go:35]().

### User-Defined Labels
Poryscript allows users to define their own labels within a `script` block. To prevent conflicts with the auto-generated chunk system:
1.  The `Emitter` maintains a map of `chunkLabels` and `textLabels` [emitter/chunk.go:39]().
2.  During `renderStatements`, if a `LabelStatement` matches an existing auto-generated label, a `ParseError` is thrown [emitter/chunk.go:51-56]().
3.  User labels support scope modifiers: `label::` renders as a global assembly label, while `label:` renders as local [emitter/chunk.go:136-144]().

---

## Optimization and Fallthrough

The emitter attempts to minimize the number of `goto` commands in the final output by utilizing **Fallthrough Optimization**.

### Fallthrough Logic
In `renderBranching`, the emitter checks if the `returnID` of the current chunk is equal to the `nextChunkID` (the ID of the chunk immediately following it in the emission order) [emitter/chunk.go:77-81]().
*   If `returnID == nextChunkID`, no `goto` is emitted, and the code "falls through" naturally into the next label [emitter/chunk.go:84-85]().
*   If they differ, an explicit `goto ScriptName_ID` is emitted [emitter/chunk.go:79]().

**Chunk Emission Flow**
```mermaid
graph LR
    subgraph "Emitter.Emit()"
        C0["Chunk 0"]
        C1["Chunk 1"]
        C2["Chunk 2"]
    end

    C0 -->|renderStatements| S0["ASM: commands..."]
    C0 -->|renderBranching| B0{ReturnID == Next?}
    B0 -- Yes --> FT["Fallthrough (No Goto)"]
    B0 -- No --> GT["ASM: goto Script_1"]
    
    S0 --> B0
    FT --> C1
    GT --> C1
```
Sources: [emitter/chunk.go:67-85](), [emitter/emitter.go:160-172]()

### Terminator Selection
Chunks determine their termination command via `getTerminatorCommand` [emitter/chunk.go:87-92](). 
*   If the chunk was terminated by an explicit `end` in the source, it uses `end` [emitter/chunk.go:88-90]().
*   Otherwise, it defaults to `return` [emitter/chunk.go:91]().

Sources:
* [emitter/emitter.go:159-218]() (Chunk generation loop)
* [emitter/chunk.go:13-19]() (Chunk struct definition)
* [emitter/chunk.go:21-37]() (Label rendering logic)
* [emitter/chunk.go:39-65]() (Statement rendering and collision check)
* [emitter/chunk.go:67-85]() (Branching and fallthrough logic)
* [emitter/chunk.go:94-111]() (Chunk splitting logic)

---

