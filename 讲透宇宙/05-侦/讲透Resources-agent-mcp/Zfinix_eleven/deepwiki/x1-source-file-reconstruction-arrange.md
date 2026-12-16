<!-- source: DeepWiki mcp.deepwiki.com · repo Zfinix/eleven · extra page Source File Reconstruction (arrange) · fetched 2026-11-16 -->

# Source File Reconstruction (arrange)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/workbench/arrange.ts](app/src/workbench/arrange.ts)
- [app/src/workbench/sidebar/SourceFiles.tsx](app/src/workbench/sidebar/SourceFiles.tsx)
- [app/src/workbench/sidebar/SourceRows.tsx](app/src/workbench/sidebar/SourceRows.tsx)
- [app/src/workbench/sidebar/parts.tsx](app/src/workbench/sidebar/parts.tsx)
- [app/src/workbench/sources.ts](app/src/workbench/sources.ts)
- [app/tests/arrange.live.test.tsx](app/tests/arrange.live.test.tsx)
- [app/tests/arrange.test.ts](app/tests/arrange.test.ts)

</details>



The Source File Reconstruction subsystem (colloquially termed `arrange`) is responsible for bridging low-level binary artifacts (such as functions, string literals, and compiler metadata) back to a hierarchical, human-readable source code representation. Because compiled binaries lose original directory layouts, Eleven combines static heuristic tracing with large language model (LLM) intelligence to reconstruct project trees, associate functions with their original source files, and track the logical reasoning behind each placement.

---

## 1. Static Source Tracing (`sources.ts`)

The tracing pipeline begins by parsing binary strings and Swift/Objective-C type metadata to extract known source file references. In `app/src/workbench/sources.ts`, files are filtered to isolate application code from standard library inclusions.

- **`sourceFiles`**: Scans table rows and type signatures to separate project files from runtime library paths (e.g., standard concurrency or string processing runtimes matched by `LIBRARY` regex) [app/src/workbench/sources.ts:5-34]().
- **`traceStatic`**: Performs zero-engine heuristics, mapping type metadata, accessors, and mangled or plain function names matching a file's stem [app/src/workbench/sources.ts:121-136]().
- **`traceFile`**: Asynchronously extends static traces by scanning binary code references (`codeUsing`) that reference string literal paths left behind by compiler assertions and logs [app/src/workbench/sources.ts:139-155]().

```mermaid
graph TD
  A["ProgramStringsAndTypes"] --> B["sourceFiles"]
  B --> C["FilterLibraryPaths"]
  C --> D["traceStatic"]
  D --> E["MatchAccessorsAndMethods"]
  E --> F["traceFile"]
  F --> G["StaticFileTraceResult"]

  sub-space["Code Entity Space"]
  D -.-> F
  F -.-> H["codeUsing"]
```

**Sources:** `app/src/workbench/sources.ts:1-155]()`

---

## 2. Evidence + LLM Pipeline (`arrange.ts`)

When a user initiates arrangement, Eleven executes a hybrid pipeline in `app/src/workbench/arrange.ts`. Deterministic evidence (embedded paths and structural neighbours) is gathered first. Unplaced functions are then sent to the active ACP agent to deduce remaining logical file groupings.

- **`arrangeFromEvidence`**: Groups functions whose paths are explicitly embedded in the binary (`exact`) or whose code sits adjacently between functions belonging to a known file (`neighbour`) [app/src/workbench/arrange.ts:132-147]().
- **Agent Prompting & Fallbacks**: If unplaced functions remain, Eleven batches and prompts the selected LLM agent, parsing structured JSON responses containing folder rationales and function groupings [app/tests/arrange.test.ts:37-42]().
- **Error Handling**: Failure analyzers (`failureReason` and `failureText`) inspect agent error outputs to detect sign-in walls (`signin`), quota limits (`limit`), network timeouts (`offline`), or unexpected exits (`stopped`) [app/src/workbench/arrange.ts:51-75]().

```mermaid
graph TD
  A["BinaryFunctionsAndTypes"] --> B["arrangeFromEvidence"]
  B --> C["ExactAndNeighbourPlacements"]
  C --> D{"UnplacedFunctionsLeft?"}
  D -- "Yes" --> E["ConstructAgentPrompt"]
  E --> F["AgentLLMExecution"]
  F --> G["ParseAgentJSONResponse"]
  G --> H["CombinedArrangement"]
  D -- "No" --> H

  sub-space["Code Entity Space"]
  B -.-> I["arrangeFromEvidence"]
  E -.-> J["arrangePrompt"]
```

**Sources:** `app/src/workbench/arrange.ts:1-408](), app/tests/arrange.test.ts:1-62]()`

---

## 3. Placements, Reasons & "Why" Metadata

Every reconstructed file in an arrangement carries a `Placement` tier and a structured audit trail of `Why` objects [app/src/workbench/arrange.ts:13-37]().

### Placements
- **`exact`**: The file's path was directly recovered from string literals or symbol tables in the binary.
- **`neighbour`**: The file was inferred because its functions sit contiguously between functions belonging to an `exact` file.
- **`guess`**: The file and its function groupings were hypothesized by an LLM agent.

### Why Metadata Structure
The `Why` discriminated union retains machine-readable proof that can be localized at render time:
- `{ kind: "path", path }`: Direct string match in binary [app/src/workbench/arrange.ts:30]()
- `{ kind: "type", type }`: Type metadata association [app/src/workbench/arrange.ts:31]()
- `{ kind: "neighbours", count }`: Structural code proximity [app/src/workbench/arrange.ts:32]()
- `{ kind: "beside", file }`: Colocation with another file [app/src/workbench/arrange.ts:33]()
- `{ kind: "grouped" }`: Agent grouping [app/src/workbench/arrange.ts:34]()
- `{ kind: "folder", folder, said }`: Hierarchical directory assignment [app/src/workbench/arrange.ts:35]()
- `{ kind: "said", text }`: Raw agent rationale string [app/src/workbench/arrange.ts:36]()

```mermaid
graph TD
  A["ArrangedFile"] --> B["PlacementTier"]
  A --> C["WhyAuditTrail"]
  B --> D["exact"]
  B --> E["neighbour"]
  B --> F["guess"]
  C --> G["pathMatch"]
  C --> H["typeMetadata"]
  C --> I["neighbourProximity"]
  C --> J["agentRationale"]

  sub-space["Code Entity Space"]
  A -.-> K["ArrangedFile"]
  C -.-> L["Why"]
```

**Sources:** `app/src/workbench/arrange.ts:13-103]()`

---

## 4. UI Integration, Progress, and State Handling (`SourceFiles.tsx`)

The sidebar component (`app/src/workbench/sidebar/SourceFiles.tsx`) renders the source tree, triggers arrangement jobs, and manages asynchronous lifecycle states [app/src/workbench/sidebar/SourceFiles.tsx:32-37]().

- **State Machine**:
  - `plain`: Default view before arrangement is computed.
  - `running`: Displays live progress steps (`ArrangeStep[]`) and intermediate evidence [app/src/workbench/sidebar/SourceFiles.tsx:34]().
  - `arranged`: Successfully rendered project file tree.
  - `partial`: Completed with errors or incomplete agent passes, displaying recovery prompts and sign-in actions [app/src/workbench/sidebar/SourceFiles.tsx:36]().
  - `failed`: Terminal failure state with extracted error messages [app/src/workbench/sidebar/SourceFiles.tsx:37]().
- **Interactive Controls**: Includes `ArrangeButton` for triggering runs and contextual menus (`otherAgents`) for switching backing LLM agents mid-flow [app/src/workbench/sidebar/SourceFiles.tsx:130-146]().

```mermaid
graph TD
  A["SourceFilesSidebar"] --> B["useArrangementHook"]
  B --> C{"StateKind"}
  C -- "plain" --> D["RenderArrangeButton"]
  C -- "running" --> E["RenderProgressSteps"]
  C -- "arranged" --> F["RenderFileTree"]
  C -- "partial" --> G["RenderPartialWarningAndSignIn"]
  C -- "failed" --> H["RenderErrorMessage"]

  sub-space["Code Entity Space"]
  B -.-> I["useArrangement"]
  D -.-> J["ArrangeButton"]
  E -.-> K["Running"]
```

**Sources:** `app/src/workbench/sidebar/SourceFiles.tsx:1-448]()`

---

## 5. Caching & Persistence

Arrangements are cached per project identifier (`program.id`) to avoid redundant LLM invocations across application restarts.
- Saved arrangements are retrieved via `savedArrangement(program.id)` on component mount [app/src/workbench/sidebar/SourceFiles.tsx:75-78]().
- Users can clear cached arrangements using `forgetArrangement(program.id)`, resetting the sidebar to its `plain` state [app/src/workbench/arrange.ts:1-12](), [app/src/workbench/sidebar/SourceFiles.tsx:113-117]().

```mermaid
graph TD
  A["WorkbenchLoad"] --> B["savedArrangement"]
  B --> C{"CacheExists?"}
  C -- "Yes" --> D["LoadArrangedState"]
  C -- "No" --> E["DefaultPlainState"]
  D --> F["RenderTree"]
  E --> F
  F --> G["UserActionForget"]
  G --> H["forgetArrangement"]
  H --> E

  sub-space["Code Entity Space"]
  B -.-> I["savedArrangement"]
  H -.-> J["forgetArrangement"]
```

**Sources:** `app/src/workbench/arrange.ts:1-12](), app/src/workbench/sidebar/SourceFiles.tsx:69-126]()`

---

