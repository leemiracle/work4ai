<!-- source: DeepWiki mcp.deepwiki.com · repo voocel/ainovel-cli · page 8 Rules Engine · fetched 2026-11-12 -->

# Rules Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- assets/README.md
- assets/testdata/writer-golden.md
- docs/user-rules-runtime.md
- internal/arbiter/arbiter.go
- internal/diag/rules_flow.go
- internal/domain/review.go
- internal/domain/review_test.go
- internal/host/arbiter_model.go
- internal/host/arbiter_model_test.go
- internal/rules/loader.go
- internal/rules/loader_test.go
- internal/rules/types.go
- internal/store/chapter_records.go
- internal/tools/commit_validation.go
- internal/userrules/normalize.go
- internal/userrules/normalize_test.go

</details>



The Rules Engine is the system responsible for defining, loading, and enforcing both mechanical and semantic constraints on the narrative generation process. It operates as a "Policy" layer [internal/rules/types.go:1-12](), ensuring that the output aligns with user preferences, genre standards, and quality baselines.

## Three-Tier Hierarchy

The system employs a "nearest-wins" merge strategy across three distinct layers. This allows users to set global defaults while overriding them for specific projects.

| Layer | Path | Priority | Purpose |
| :--- | :--- | :--- | :--- |
| **Runtime** | `AddRuntimeRule` | Highest | User interventions during a run ("From now on..."). |
| **Project** | `./.ainovel/rules/*.md` | High | Book-specific rules and settings. |
| **Global** | `~/.ainovel/rules/*.md` | Medium | Reusable user preferences across all projects. |
| **Default** | `SystemDefaults()` | Lowest | Built-in anti-AI-tone baselines and mechanical defaults. |

Sources: [internal/rules/loader.go:64-65](), [internal/rules/types.go:17-34](), [docs/user-rules-runtime.md:208-220]()

### Loading and Merging Flow
The `rules.LoadOptions` defines the source directories [internal/rules/loader.go:11-17](). The `RawFileSources` function scans these directories for `.md` files, merging them by filename lexicographical order [internal/rules/loader.go:59-60]().

Title: Rule Normalization and Merging Sequence
```mermaid
sequenceDiagram
    participant H as Host
    participant N as userrules.Normalizer
    participant S as userrules.Service
    participant M as rules.Snapshot (Go)

    H->>S: PrepareUserRules(prompt, options)
    S->>N: Normalize(Source, Text)
    Note over N: LLM extracts Structured + Preferences
    N-->>S: Candidate{Structured, Preferences}
    
    S->>M: Merge(SystemDefaults, Candidates...)
    Note over M: Nearest-wins for Structured fields
    M-->>S: Final user_rules.json
    S->>H: Ready
```
Sources: [internal/rules/loader.go:86-100](), [docs/user-rules-runtime.md:7-19](), [internal/userrules/normalize.go:20-40]()

## Mechanical vs. Semantic Rules

The engine distinguishes between "Mechanical" rules (enforced by code) and "Semantic" rules (interpreted by the LLM).

### 1. Mechanical Rules (`Structured`)
These are strictly checked by the system during the `commit_chapter` tool execution. They are stored in the `structured` field of the rules snapshot [internal/rules/types.go:39-44]().

*   **`forbidden_chars`**: Triggers a `SeverityError` if specific characters appear [internal/rules/types.go:57-64]().
*   **`forbidden_phrases`**: Literal substring matching for banned AI clichés, also a `SeverityError` [internal/rules/types.go:58-64]().
*   **`fatigue_words`**: A map of `word -> threshold`. If a word appears more than the threshold, it triggers a `SeverityWarning` [internal/rules/types.go:43-64]().

### 2. Semantic Rules (`Preferences`)
These are qualitative rules (e.g., "protagonist should be cold and detached") that cannot be mechanically counted. They are passed as natural language to the `working_memory.user_rules.preferences` field for the **Writer** and **Editor** agents to follow [assets/testdata/writer-golden.md:56-62]().

Sources: [internal/rules/types.go:39-78](), [docs/user-rules-runtime.md:165-182](), [assets/testdata/writer-golden.md:52-55]()

## Violation Reporting at Commit Time

When the `Writer` calls `commit_chapter`, the tool executes mechanical validation. Violations are returned as `Violation` facts [internal/rules/types.go:72-78]().

Title: Rule Enforcement in Commit Pipeline
```mermaid
graph TD
    subgraph "Code Entity Space"
        CC["tools.CommitChapterTool"]
        US["userrules.Service"]
        RC["domain.ReviewEntry"]
    end

    subgraph "Natural Language Space"
        D["Draft Content"]
        V["Violation Facts"]
        ED["Editor Review Verdict"]
    end

    D --> CC
    CC -- "Check against structured rules" --> US
    US -- "Return []Violation" --> CC
    CC -- "Inject violations into episodic_memory" --> RC
    RC -- "LLM decides if violations require rewrite" --> ED
```
Sources: [internal/rules/types.go:67-71](), [internal/tools/commit_validation.go:10-15](), [assets/testdata/writer-golden.md:60-62]()

### Fatigue Words Deduplication
The `fatigue_words` logic uses a threshold-based counter. During the `Merge` phase, if multiple sources define the same word, the higher priority source (e.g., Project over Global) overrides the value [docs/user-rules-runtime.md:224-225](). In the `commit_chapter` phase, the actual count is compared against this limit to produce a `Violation` [internal/rules/types.go:72-78]().

## Semantic Normalization (Normalizer)

Because user rules are written in "plain language" [internal/rules/loader.go:46-56](), the system uses an `arbiter` called the `Normalizer` to convert Markdown/Text into the `Structured` schema [internal/userrules/normalize.go:20-25]().

*   **Conservative Elevation**: The LLM is instructed to only move rules to `Structured` if they are unambiguous and threshold-based. Vague requests like "use fewer metaphors" remain in `Preferences` [docs/user-rules-runtime.md:165-175]().
*   **Feedback Self-Healing**: If the LLM produces invalid JSON or violates the schema, the `llmcontract.Execute` wrapper provides the error back to the model for a correction attempt [internal/userrules/normalize_test.go:165-200]().
*   **Degraded Mode**: If normalization fails completely (e.g., network error or repeated bad JSON), the source is treated as raw text in `Preferences` with a `status: degraded` flag to ensure the writing process is not blocked [docs/user-rules-runtime.md:184-192]().

Sources: [internal/userrules/normalize.go:20-40](), [internal/arbiter/arbiter.go:32-57](), [docs/user-rules-runtime.md:131-163]()

---

