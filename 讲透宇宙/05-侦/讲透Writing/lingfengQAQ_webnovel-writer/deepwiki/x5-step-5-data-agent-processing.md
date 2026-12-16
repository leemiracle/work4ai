<!-- source: DeepWiki mcp.deepwiki.com · repo lingfengQAQ/webnovel-writer · extra page Step 5: Data Agent Processing · fetched 2026-11-12 -->

# Step 5: Data Agent Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- webnovel-writer/agents/context-agent.md
- webnovel-writer/agents/data-agent.md
- webnovel-writer/agents/deconstruction-agent.md
- webnovel-writer/agents/reviewer.md
- webnovel-writer/scripts/chapter_commit.py
- webnovel-writer/scripts/data_modules/chapter_commit_service.py
- webnovel-writer/scripts/data_modules/story_contracts.py
- webnovel-writer/scripts/data_modules/tests/test_chapter_commit_service.py

</details>



## Purpose and Scope

Step 5 is the **data chain processing phase** of the chapter writing workflow, executed after the chapter has been polished and quality-checked. The Data Agent (数据链工程师) is responsible for extracting structured information from the completed chapter text and writing it to the project's data layer, enabling future chapters to query this information via the Context Agent.

This page documents the Data Agent's invocation, processing pipeline, disambiguation strategy, and storage operations. It also covers the observability timing system and the minimal rollback strategy.

**Key Characteristics**:
- **Write-only agent**: The Data Agent only writes to storage; it never reads for context assembly [webnovel-writer/agents/data-agent.md:24-25]().
- **AI-driven extraction**: Uses LLM capabilities to extract entities semantically, replacing regex matching with confidence-controlled quality [webnovel-writer/agents/data-agent.md:30-31]().
- **Observability**: Records per-step execution time to `data_agent_timing.jsonl` [webnovel-writer/agents/data-agent.md:119-120]() (though the file is not explicitly named in the provided `data-agent.md` content, the concept of timing is present).
- **v5.1 SQLite-first**: Writes structured data to `index.db`, keeping `state.json` minimal [webnovel-writer/agents/data-agent.md:28-29]().

Sources: [webnovel-writer/agents/data-agent.md:1-31]()

---

## Invocation from Workflow

The Data Agent is invoked after Step 4 (Polish Process) completes successfully. It requires a valid `chapter_file` and the `review_score` from the previous review gate.

### Invocation Parameters

```json
{
  "chapter": 100,
  "chapter_file": "正文/第0100章-标题.md",
  "project_root": "D:/wk/斗破苍穹"
}
```

**Required Parameters**:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `chapter` | int | Chapter number for indexing [webnovel-writer/agents/data-agent.md:59-59](). |
| `chapter_file` | string | Actual chapter file path [webnovel-writer/agents/data-agent.md:59-59](). |
| `project_root` | string | Absolute path to project directory [webnovel-writer/agents/data-agent.md:59-59](). |

The `review_score` is not directly passed to the Data Agent as an input parameter in `data-agent.md` but is a condition for style extraction in the overall workflow.

Sources: [webnovel-writer/agents/data-agent.md:57-60]()

---

## Processing Pipeline Overview

The Data Agent executes a sequence of steps (A-D) to transform unstructured text into structured data. The overall process is described in `data-agent.md` as "流程" (Flow).

### Pipeline Execution Flow

```mermaid
graph TD
    Input["Chapter File<br/>(Markdown)"]
    
    StepA["A 加载<br/>(Load Chapter Text, Entity Index, Aliases)"]
    StepB["B 提取与消歧<br/>(Extraction & Disambiguation)"]
    StepC["C 生成 artifacts<br/>(Generate JSON Artifacts to .webnovel/tmp/)"]
    StepD["D 摘要与场景切片<br/>(Summarize & Scene Chunking)"]
    
    Input --> StepA
    StepA --> StepB
    StepB --> StepC
    StepC --> StepD
```

The `chapter-commit` process, which is distinct from the Data Agent's direct execution, then takes these artifacts and applies projections to various stores. The Data Agent itself does not directly write to `state.json`, `index.db`, `summaries`, `memory`, or `vectors`. Instead, it generates temporary artifacts that the `chapter-commit` service consumes.

Sources: [webnovel-writer/agents/data-agent.md:28-36](), [webnovel-writer/agents/data-agent.md:63-67]()

---

## Entity Extraction and Disambiguation

The Data Agent performs semantic extraction of entities and resolves mentions using a confidence-based strategy. This is part of "B 提取与消歧" (Extraction & Disambiguation) [webnovel-writer/agents/data-agent.md:30-31]().

### Confidence Tiers

| Range | Action | Write to Artifact? | Log Warning? |
|-------|--------|--------------------|--------------|
| **> 0.8** | Auto-adopt | ✅ Yes | ❌ No |
| **0.5 - 0.8** | Adopt with warning | ✅ Yes | ⚠️ Yes |
| **< 0.5** | Pending manual review | ❌ No | ⚠️ Yes |

Sources: [webnovel-writer/agents/data-agent.md:30-31]()

### Data Flow: Extraction to Artifacts

The Data Agent uses tools like `index get-core-entities`, `index recent-appearances`, `index get-aliases`, and `index get-by-alias` to aid in extraction and disambiguation [webnovel-writer/agents/data-agent.md:16-21](). However, it explicitly states that it does not directly write to `state/index/summaries/memory/vectors/projection` [webnovel-writer/agents/data-agent.md:64-65](). Instead, it generates three JSON artifacts in `.webnovel/tmp/` [webnovel-writer/agents/data-agent.md:32-32]().

```mermaid
graph LR
    Agent["Data Agent"]
    
    subgraph "Tools"
        GetCoreEntities["index get-core-entities"]
        RecentAppearances["index recent-appearances"]
        GetAliases["index get-aliases"]
        GetByAlias["index get-by-alias"]
    end
    
    ArtifactsDir[".webnovel/tmp/"]
    
    Agent -- "A 加载" --> GetCoreEntities
    Agent -- "A 加载" --> RecentAppearances
    Agent -- "A 加载" --> GetAliases
    Agent -- "A 加载" --> GetByAlias
    
    Agent -- "B 提取与消歧" --> ArtifactsDir
    Agent -- "C 生成 artifacts" --> ArtifactsDir
    Agent -- "D 摘要与场景切片" --> ArtifactsDir
    
    ArtifactsDir -- "Consumed by chapter-commit" --> ChapterCommitService["ChapterCommitService"]
```

The `ChapterCommitService` then validates these artifacts and applies them to the actual data stores [webnovel-writer/scripts/data_modules/chapter_commit_service.py:33-44]().

Sources: [webnovel-writer/agents/data-agent.md:16-21](), [webnovel-writer/agents/data-agent.md:32-32](), [webnovel-writer/agents/data-agent.md:64-65](), [webnovel-writer/scripts/data_modules/chapter_commit_service.py:33-44]()

---

## Scene Chunking and Vector Embedding

Scene chunking and summarization are part of "D 摘要与场景切片" (Summarize & Scene Chunking) [webnovel-writer/agents/data-agent.md:34-36](). The Data Agent writes the `scenes` field into `extraction_result.json` [webnovel-writer/agents/data-agent.md:35-36]().

### Scene Schema
Each scene object includes `index`, `start_line`, `end_line`, `location`, `summary`, `characters`, and `content` [webnovel-writer/agents/data-agent.md:36-36]().

```json
{
  "scenes": [
    {
      "index": 1,
      "start_line": 1,
      "end_line": 30,
      "location": "萧炎房间",
      "summary": "药老提醒三年之约",
      "characters": ["xiaoyan", "yaolao"]
    }
  ]
}
```

The actual vector embedding (RAG Indexing) is performed by the `VectorProjectionWriter` as part of the `chapter-commit` process, not directly by the Data Agent [webnovel-writer/scripts/data_modules/chapter_commit_service.py:104-111]().

Sources: [webnovel-writer/agents/data-agent.md:34-36](), [webnovel-writer/agents/data-agent.md:100-101](), [webnovel-writer/scripts/data_modules/chapter_commit_service.py:104-111]()

---

## Observability: Timing and Bottlenecks

The Data Agent is designed to record its execution duration. The main process (not the agent itself) is responsible for timing and reporting.

### Timing Log (`data_agent_timing.jsonl`)
The `SubagentRun` signal mechanism indicates that the main process records `duration_ms` for the Data Agent [webnovel-writer/agents/data-agent.md:119-119](). If processing takes longer than 30 seconds, the agent should provide a reason [webnovel-writer/agents/data-agent.md:108-108]().

```json
{
  "status": "completed",
  "problems": [],
  "auto_handled": [],
  "needs_user_action": false,
  "duration_ms": 12345,
  "outputs": {
    "fulfillment_result.json": "path/to/fulfillment_result.json",
    "disambiguation_result.json": "path/to/disambiguation_result.json",
    "extraction_result.json": "path/to/extraction_result.json"
  }
}
```

Sources: [webnovel-writer/agents/data-agent.md:108-108](), [webnovel-writer/agents/data-agent.md:113-121]()

---

## Style Extraction and Debt Management

### Style Extraction Threshold
The provided `data-agent.md` does not explicitly mention a `review_score` threshold for style extraction. The `data-agent` is focused on extracting facts and generating artifacts. The `context-agent.md` mentions `style_priority` and `genre` from the `reasoning` object in the chapter contract, which are consumed by the Context Agent, not extracted by the Data Agent [webnovel-writer/agents/context-agent.md:38-39]().

### Debt Interest Calculation
The `data-agent.md` does not describe debt accrual. The `extraction_result.json` schema includes `accepted_events` which can contain `open_loop_created` or `promise_paid_off` events [webnovel-writer/agents/data-agent.md:47-48](), which are related to managing story promises and debts, but the calculation of "interest" is not part of the Data Agent's direct responsibilities.

Sources: [webnovel-writer/agents/data-agent.md:47-48](), [webnovel-writer/agents/context-agent.md:38-39]()

---

## Minimal Rollback Strategy

The Data Agent adheres to a minimal rollback strategy by focusing on generating temporary artifacts and clearly defining its boundaries.

1.  **Artifact Generation**: The Data Agent generates three temporary JSON artifacts (`fulfillment_result.json`, `disambiguation_result.json`, `extraction_result.json`) to `.webnovel/tmp/` [webnovel-writer/agents/data-agent.md:32-32](). It does not directly modify the persistent state or index databases [webnovel-writer/agents/data-agent.md:64-65](). This means any issues during Data Agent processing do not corrupt the main data stores.
2.  **Disambiguation Warnings**: Entities with confidence `< 0.5` are marked for manual review and are not automatically written to the artifacts, preventing "data poisoning" [webnovel-writer/agents/data-agent.md:30-31]().
3.  **Error Handling**: If artifact generation fails, the process can simply re-run steps C/D. If the `chapter-commit` (which consumes these artifacts) fails, the JSON artifacts can be fixed and re-submitted [webnovel-writer/agents/data-agent.md:107-108](). Projection failures are handled by the main process via `projections retry`, not by the Data Agent [webnovel-writer/agents/data-agent.md:108-108]().

Sources: [webnovel-writer/agents/data-agent.md:30-32](), [webnovel-writer/agents/data-agent.md:64-65](), [webnovel-writer/agents/data-agent.md:107-108]()

---

