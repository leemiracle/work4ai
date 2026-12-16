<!-- source: DeepWiki mcp.deepwiki.com · repo cursor/plugins · extra page Continual Learning Plugin · fetched 2026-11-19 -->

# Continual Learning Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [continual-learning/.cursor-plugin/plugin.json](continual-learning/.cursor-plugin/plugin.json)
- [continual-learning/LICENSE](continual-learning/LICENSE)
- [continual-learning/README.md](continual-learning/README.md)
- [continual-learning/agents/agents-memory-updater.md](continual-learning/agents/agents-memory-updater.md)
- [continual-learning/assets/avatar.png](continual-learning/assets/avatar.png)
- [continual-learning/hooks/continual-learning-stop.ts](continual-learning/hooks/continual-learning-stop.ts)
- [continual-learning/hooks/hooks.json](continual-learning/hooks/hooks.json)
- [continual-learning/skills/continual-learning/SKILL.md](continual-learning/skills/continual-learning/SKILL.md)

</details>



The Continual Learning plugin provides an automated mechanism for Cursor to incrementally extract durable user preferences and workspace facts from chat transcripts. It combines event-driven hook logic (`continual-learning-stop.ts`) [continual-learning/hooks/continual-learning-stop.ts:7-10]() with a specialized subagent (`agents-memory-updater.md`) [continual-learning/agents/agents-memory-updater.md:1-5]() to maintain an up-to-date `AGENTS.md` memory store without generating noisy rewrites or redundant LLM processing.

Sources: [continual-learning/README.md:1-10](), [continual-learning/hooks/continual-learning-stop.ts:7-10](), [continual-learning/agents/agents-memory-updater.md:1-5]()

## Architecture and Data Flow

The plugin operates through three primary layers: the stop-hook execution script (`continual-learning-stop.ts`), the orchestrator skill (`continual-learning`), and the underlying subagent (`agents-memory-updater`). Runtime state is persisted locally, and transcript processing is managed incrementally via an index file.

### Component Interaction Diagram

Title: Continual Learning Flow
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserIntent["UserTurnCompleted"]
    end

    subgraph "CodeEntitySpace"
        StopInput["StopHookInput"]
        StopScript["continual-learning-stop.ts"]
        StateStore["ContinuousLearningState"]
        Skill["continual-learning Skill"]
        Updater["agents-memory-updater.md"]
        AgentsMD["AGENTS.md"]
    end

    UserIntent --> StopInput
    StopInput --> StopScript
    StopScript --> StateStore
    StopScript --> Skill
    Skill --> Updater
    Updater --> AgentsMD
```
Sources: [continual-learning/hooks/continual-learning-stop.ts:20-35](), [continual-learning/hooks/continual-learning-stop.ts:65-123](), [continual-learning/skills/continual-learning/SKILL.md:15-18](), [continual-learning/agents/agents-memory-updater.md:1-32]()

## Stop-Hook Cadence Logic

The plugin registers a `stop` hook in `hooks.json` [continual-learning/hooks/hooks.json:4-8]() that executes `continual-learning-stop.ts` via the Bun runtime after every agent turn [continual-learning/hooks/hooks.json:6]().

### Cadence State and Evaluation Functions

The script parses incoming JSON from `stdin` into a `StopHookInput` interface [continual-learning/hooks/continual-learning-stop.ts:20-26]() and loads runtime parameters via `loadState()` [continual-learning/hooks/continual-learning-stop.ts:65-115](). It verifies whether a turn should be counted using `shouldCountTurn(input)` [continual-learning/hooks/continual-learning-stop.ts:137-139](), which checks if `input.status === "completed"` and `input.loop_count === 0` [continual-learning/hooks/continual-learning-stop.ts:138]().

The cadence evaluation uses:
*   **Turn Count**: Managed via `turnsSinceLastRun` [continual-learning/hooks/continual-learning-stop.ts:31]() against `CONTINUAL_LEARNING_MIN_TURNS` [continual-learning/hooks/continual-learning-stop.ts:195-198]().
*   **Time Interval**: Evaluates elapsed time against `CONTINUAL_LEARNING_MIN_MINUTES` [continual-learning/hooks/continual-learning-stop.ts:199-202]().
*   **Generation Deduplication**: Prevents duplicate processing by comparing `input.generation_id` against `state.lastProcessedGenerationId` [continual-learning/hooks/continual-learning-stop.ts:151-155]().

Sources: [continual-learning/hooks/continual-learning-stop.ts:20-35](), [continual-learning/hooks/continual-learning-stop.ts:65-115](), [continual-learning/hooks/continual-learning-stop.ts:137-202]()

### Trial Mode Configuration

When `CONTINUAL_LEARNING_TRIAL_MODE` (or legacy `CONTINUOUS_LEARNING_TRIAL_MODE`) is enabled, the plugin activates aggressive trigger thresholds during an initial window defined by `CONTINUAL_LEARNING_TRIAL_DURATION_MINUTES` [continual-learning/hooks/continual-learning-stop.ts:162-194]().

| Setting | Default Value | Trial Mode Value | Environment Variable |
| :--- | :--- | :--- | :--- |
| Min Turns | 10 | 3 | `CONTINUAL_LEARNING_MIN_TURNS` / `CONTINUOUS_LEARNING_MIN_TURNS` |
| Min Minutes | 120 | 15 | `CONTINUAL_LEARNING_MIN_MINUTES` / `CONTINUOUS_LEARNING_MIN_MINUTES` |
| Trial Duration | N/A | 1440 (24h) | `CONTINUAL_LEARNING_TRIAL_DURATION_MINUTES` / `CONTINUOUS_LEARNING_TRIAL_DURATION_MINUTES` |

Sources: [continual-learning/hooks/continual-learning-stop.ts:11-15](), [continual-learning/hooks/continual-learning-stop.ts:20-35](), [continual-learning/hooks/continual-learning-stop.ts:137-205](), [continual-learning/README.md:37-58]()

## Memory Update Implementation

When cadence thresholds are satisfied, the hook emits a `FOLLOWUP_MESSAGE` instructing the agent to invoke the `continual-learning` skill [continual-learning/hooks/continual-learning-stop.ts:17-18]().

### Orchestration and Subagent Delegation

The `continual-learning` skill has `disable-model-invocation: true` set in its frontmatter to prevent autonomous triggering during standard coding workflows [continual-learning/skills/continual-learning/SKILL.md:4](). It delegates execution entirely to the `agents-memory-updater` subagent [continual-learning/skills/continual-learning/SKILL.md:17]().

Title: Memory Update
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        UserCorr["UserCorrectionsAndPreferences"]
        WorkFact["DurableWorkspaceFacts"]
    end

    subgraph "CodeEntitySpace"
        Updater["agents-memory-updater.md"]
        IndexFile["continual-learning-index.json"]
        AgentsMD["AGENTS.md"]
        TranscriptDir["agent-transcripts/"]
    end

    Updater -- "scans" --> TranscriptDir
    Updater -- "reads" --> IndexFile
    Updater -- "extracts" --> UserCorr
    Updater -- "extracts" --> WorkFact
    UserCorr -- "updates" --> AgentsMD
    WorkFact -- "updates" --> AgentsMD
    Updater -- "refreshes" --> IndexFile
```
Sources: [continual-learning/skills/continual-learning/SKILL.md:1-5](), [continual-learning/skills/continual-learning/SKILL.md:15-18](), [continual-learning/agents/agents-memory-updater.md:1-32]()

### Incremental Transcript Processing

To optimize performance and avoid redundant processing, `agents-memory-updater` inspects transcript files under `~/.cursor/projects/<workspace-slug>/agent-transcripts/` using an incremental index stored at `.cursor/hooks/state/continual-learning-index.json` [continual-learning/agents/agents-memory-updater.md:20-22](). It evaluates file modification times (`mtime`), refreshes active entries, and removes index records for deleted transcripts [continual-learning/agents/agents-memory-updater.md:30]().

Sources: [continual-learning/agents/agents-memory-updater.md:20-30]()

### AGENTS.md Update Constraints

The updater enforces strict content and formatting guardrails:
*   **Allowed Sections**: Permits only `## Learned User Preferences` and `## Learned Workspace Facts` [continual-learning/agents/agents-memory-updater.md:37-39]().
*   **Bullet Limits**: Caps each learned section at a maximum of 12 bullet points [continual-learning/agents/agents-memory-updater.md:29]().
*   **Exclusions**: Explicitly excludes secrets, private data, one-off instructions, rationale blocks, and evidence/confidence tags [continual-learning/agents/agents-memory-updater.md:40-42]().
*   **Idempotency**: If no net-new facts or preferences emerge, `AGENTS.md` remains untouched, and the subagent responds with the exact string: `No high-signal memory updates.` [continual-learning/agents/agents-memory-updater.md:31-32]().

Sources: [continual-learning/agents/agents-memory-updater.md:15-47](), [continual-learning/README.md:11-16](), [continual-learning/README.md:60-68]()

---

