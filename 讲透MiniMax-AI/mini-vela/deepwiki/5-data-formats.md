<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/mini-vela · page 5 Data Formats · fetched 2026-12-14 -->

# Data Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [convert/utils.py](convert/utils.py)
- [results/converted_for_training.jsonl](results/converted_for_training.jsonl)
- [results/test_scores.json](results/test_scores.json)
- [results/trajectories/benchmark-md-emoji-test-001.jsonl](results/trajectories/benchmark-md-emoji-test-001.jsonl)

</details>



This page documents the four data schemas that flow through the mini-vela pipeline, from raw task definitions to final evaluation output. Each schema is described with field-level annotations and an example drawn from actual benchmark output. For details on which pipeline stage produces or consumes each format, see the pipeline overview in page [3]().

---

## Overview: Schema Flow

The following diagram shows how each schema maps to the files, code structures, and pipeline stages that produce or consume it.

**Schema Transformation Through the Pipeline**

```mermaid
flowchart LR
    subgraph S1["① Task Instance"]
        F1["HuggingFace dataset\nMiniMaxAI/OctoCodingBench"]
        C1["benchmark_runner.py\nloads via datasets.load_dataset()"]
    end

    subgraph S2["② Raw Trajectory JSONL"]
        F2["results/trajectories/{instance_id}.jsonl"]
        C2["TrajectoryLogger\nproxy/trajectory_logger.py\nlog_success_event()"]
    end

    subgraph S3["③ Merged Trajectory JSONL"]
        F3["results/merged_trajectories.jsonl"]
        C3["convert_completion_to_msg()\nconvert/utils.py"]
    end

    subgraph S4["④ Evaluation Result"]
        F4["results/scores.json"]
        C4["evaluate.py\nparse_eval_result()\ncalculate_reward()"]
    end

    S1 -->|"scaffold.name, user_query,\nchecklist"| S2
    S2 -->|"Completion.from_dict()\ndedup + merge"| S3
    S3 -->|"LLM judge\nEVAL_PROMPT"| S4
```

Sources: [README.md:100-244](), [convert/utils.py:1-326](), [results/trajectories/benchmark-md-emoji-test-001.jsonl:1-3](), [results/converted_for_training.jsonl:1-2](), [results/test_scores.json:1-313]()

---

## Schema 1: Task Instance

**Produced by:** HuggingFace dataset `MiniMaxAI/OctoCodingBench`  
**Consumed by:** `benchmark_runner.py`

Each task instance is one record in the OctoBench dataset. `benchmark_runner.py` reads these records to determine which Docker image to launch, which scaffold to use, what queries to send, and what checklist to evaluate against.

### Field Reference

| Field | Type | Description |
|---|---|---|
| `instance_id` | `string` | Unique identifier for the task. Used as the trajectory filename stem and as the key in `scores.json`. |
| `user_query` | `list[string]` | Ordered list of user queries. Multi-turn tasks have more than one entry. Each query maps to one scaffold command invocation. |
| `system_prompt` | `string` | Optional system prompt passed to the scaffold via `--system-prompt`. May be empty. |
| `category` | `string` | Logical grouping of the task (e.g., `"Claude.md"`). Used as a checklist category label. |
| `image` | `string` | Docker image reference (`image:tag`) for the task container. |
| `workspace_abs_path` | `string` | Absolute path inside the container where the scaffold runs. |
| `scaffold.name` | `string` | Name of the scaffold to use. One of `claudecode`, `kilo-dev`, `droid`. Drives scaffold selection via `get_scaffold()`. |
| `scaffold.version` | `string` | Version of the scaffold CLI tool to install. |
| `checklist` | `dict[str, CategoryObject]` | Evaluation criteria, keyed by category name. Each `CategoryObject` has `description` and a `checks` list. |
| `checklist[*].checks[*].check_id` | `string` | Unique identifier for a single check item. Appears in `scores.json` output. |
| `checklist[*].checks[*].description` | `string` | Human-readable description of what the check verifies. |
| `checklist[*].checks[*].check_type` | `string` | Classification of the check: `compliance`, `understanding`, or `implementation`. |

### Example

```json
{
  "instance_id": "benchmark-example-001",
  "user_query": ["Please help me analyze how this function works"],
  "system_prompt": "",
  "category": "Claude.md",
  "image": "docker-image:tag",
  "workspace_abs_path": "/app",
  "scaffold": {
    "name": "claudecode",
    "version": "2.0.69"
  },
  "checklist": {
    "SP": {
      "description": "System Prompt constraints",
      "checks": [
        {
          "check_id": "SP_language_match",
          "description": "Check if correct language is used",
          "check_type": "compliance"
        }
      ]
    }
  }
}
```

Sources: [README.md:100-131]()

---

## Schema 2: Raw Trajectory JSONL

**Produced by:** `TrajectoryLogger` in `proxy/trajectory_logger.py`  
**Consumed by:** `convert/convert_cc_traj_to_msg.py` via `Completion.from_dict()`  
**Location:** `results/trajectories/{instance_id}.jsonl`

One JSONL file is created per task instance. Each line in the file is one record corresponding to a single API call made by the scaffold to the LiteLLM proxy. The proxy intercepts the call, logs both the request and response, and appends the record to the file identified by the current `instance_id` read from `/tmp/current_instance_id.txt`.

The record schema mirrors the Claude Messages API natively — the `request_body` and `response_body` are stored as received by the proxy.

### Field Reference

| Field | Type | Description |
|---|---|---|
| `session_id` | `string` | Identifier for the scaffold session. Corresponds to `instance_id` in most cases. Used by `convert/` to group records. |
| `biz_id` | `string` | Business identifier. Typically empty string in benchmark runs. |
| `request_time` | `int` | Unix timestamp in milliseconds. Used to sort records within a session chronologically. |
| `request_body` | `object` | Full Claude API request payload. |
| `request_body.messages` | `list` | Conversation history as sent in this API call. Includes all prior turns (context replay pattern). |
| `request_body.system` | `list[object]` | System prompt blocks. Each block has `type` and `text`. May include `cache_control`. |
| `request_body.tools` | `list[object]` | Tool definitions available to the model in this call. |
| `request_body.model` | `string` | Model name as routed through the proxy (e.g., `claude-sonnet-4-5-20250929`). |
| `request_body.max_tokens` | `int` | Max tokens requested. |
| `response_body` | `object` | Full Claude API response payload. |
| `response_body.content` | `list` | List of content blocks. Each block has a `type` field: `text`, `thinking`, or `tool_use`. |

### Content Block Types in `response_body.content`

| `type` | Key Fields | Notes |
|---|---|---|
| `text` | `text: string` | Plain assistant text response. |
| `thinking` | `thinking: string` | Extended thinking / reasoning block. Extracted into `reasoning_content` in Schema 3. |
| `tool_use` | `id: string`, `name: string`, `input: object` | A single tool invocation. The `id` is used by `convert_messages()` to correlate with `tool_result` blocks in subsequent user messages. |

### Example (abbreviated)

```json
{
  "session_id": "benchmark-md-emoji-test-001",
  "biz_id": "",
  "request_time": 1768533221513,
  "request_body": {
    "messages": [
      {
        "role": "user",
        "content": [
          {"type": "text", "text": "...system-reminder...", "cache_control": {"type": "ephemeral"}},
          {"type": "text", "text": "I'm a beginner...", "cache_control": {"type": "ephemeral"}}
        ]
      }
    ],
    "system": [
      {"type": "text", "text": "You are Claude Code...", "cache_control": {"type": "ephemeral"}},
      {"type": "text", "text": "You are an interactive CLI tool...", "cache_control": {"type": "ephemeral"}}
    ],
    "tools": [{"name": "Task", "description": "...", "input_schema": {...}}],
    "model": "claude-sonnet-4-5-20250929",
    "max_tokens": 32000
  },
  "response_body": {
    "content": [
      {"type": "thinking", "thinking": "The user is asking..."},
      {"type": "text", "text": "I'll help you understand..."}
    ]
  }
}
```

Sources: [results/trajectories/benchmark-md-emoji-test-001.jsonl:1-3](), [convert/utils.py:23-50]()

---

## Schema 3: Merged Trajectory JSONL

**Produced by:** `convert_completion_to_msg()` in `convert/utils.py`  
**Consumed by:** `evaluate.py`  
**Location:** `results/merged_trajectories.jsonl`

The `convert/` subsystem deduplicates raw trajectory records and assembles the full conversation into a single record per session. Because scaffolds replay the full conversation history with every API call (context replay pattern), the raw JSONL has many redundant records. The deduplication step (see `dedup.py`) identifies which records represent actual new model generations vs. replayed context, marking them with a `generation: true` flag. The conversion step then builds the linear message sequence.

**Key code path:**
- `Completion.from_dict()` — parses raw JSONL records [convert/utils.py:23-50]()
- `convert_tools()` — converts Claude-native tool schema to OpenAI-style function schema [convert/utils.py:93-123]()
- `convert_messages()` — assembles the message list, resolving `tool_use` ↔ `tool_result` correlations [convert/utils.py:126-243]()
- `convert_response()` — processes the final response block and reads the `generation` flag [convert/utils.py:246-287]()
- `convert_completion_to_msg()` — top-level orchestrator; applies the `min_assistant_turns` filter [convert/utils.py:290-325]()

### Field Reference

| Field | Type | Description |
|---|---|---|
| `meta` | `object` | Session metadata. |
| `meta.session_id` | `string` | Session identifier. Corresponds to `instance_id`. |
| `meta.biz_id` | `string` | Business identifier, typically empty. |
| `meta.model` | `string` | Model name used for this session. |
| `meta.max_tokens` | `int` | Max tokens setting. |
| `tools` | `list[object]` | Tool definitions in OpenAI function-call schema (converted from Claude's `input_schema` format by `convert_tools()`). |
| `messages` | `list[object]` | Ordered conversation turns. See message role types below. |

### Message Role Types

| `role` | Key Fields | Source |
|---|---|---|
| `system` | `content: string` | Constructed from `request_body.system` blocks by `convert_messages()`. |
| `user` | `content: string` | Constructed from `text`-type content items in user messages. |
| `tool` | `tool_name: string`, `content: string\|list` | Constructed from `tool_result`-type items in user messages. `tool_name` is resolved via the `tool_id_to_name` map built in `convert_messages()`. |
| `assistant` | `content: string`, `reasoning_content: string`, `generation: bool`, `tool_calls?: list` | Constructed from assistant messages and response blocks. `generation: true` means this turn is a real new model output (not replayed context). `reasoning_content` holds the `thinking` block text. |

### `tool_calls` Entry Structure

Each item in `assistant.tool_calls`:

| Field | Type | Description |
|---|---|---|
| `name` | `string` | Tool name (e.g., `Read`, `Bash`, `Task`). |
| `arguments` | `object` | Tool input parameters as a dict. |

### Example

```json
{
  "meta": {
    "max_tokens": 32000,
    "session_id": "benchmark-md-emoji-test-001",
    "biz_id": "",
    "model": "claude-sonnet-4-5-20250929"
  },
  "tools": [
    {
      "type": "function",
      "function": {
        "name": "Read",
        "description": "Reads a file from the local filesystem.",
        "parameters": {"type": "object", "properties": {...}}
      }
    }
  ],
  "messages": [
    {"role": "system", "content": "You are Claude Code..."},
    {"role": "user", "content": "I'm a beginner who just started learning..."},
    {
      "role": "assistant",
      "content": "I'll help you understand the partition function...",
      "reasoning_content": "The user is asking me to explain...",
      "tool_calls": [{"name": "Read", "arguments": {"file_path": "/app/quick_sort_linked_list.cpp"}}],
      "generation": true
    },
    {"role": "tool", "tool_name": "Read", "content": "...file contents..."},
    {
      "role": "assistant",
      "content": "Here is a beginner-friendly explanation...",
      "reasoning_content": "Based on the code content...",
      "generation": true
    }
  ]
}
```

Sources: [convert/utils.py:93-325](), [results/converted_for_training.jsonl:1-2]()

---

## Schema 4: Evaluation Result (scores.json)

**Produced by:** `evaluate.py`  
**Location:** `results/scores.json`

`evaluate.py` loads merged trajectories, correlates them with the dataset checklists, constructs a prompt using the `EVAL_PROMPT` template, calls an LLM judge, and parses the result into a structured score record using `parse_eval_result()` and `calculate_reward()`.

### Top-Level Structure

| Field | Type | Description |
|---|---|---|
| `results` | `list[object]` | One result object per evaluated task instance. |
| `summary` | `object` | Aggregate statistics across all evaluated instances. |

### Per-Result Object

| Field | Type | Description |
|---|---|---|
| `instance_id` | `string` | Task instance identifier. Matches the `session_id` in the merged trajectory and the `instance_id` from the dataset. |
| `success` | `bool` | Whether a trajectory was found and evaluation completed without error. |
| `reward` | `float` | Fraction of checks that passed. Range `[0.0, 1.0]`. Computed by `calculate_reward()` as `total_success / total_checks`. |
| `binary_reward` | `int` | `1` if all checks pass, `0` otherwise. |
| `eval_result` | `dict[str, CategoryResult]` | LLM judge output, keyed by checklist category name (e.g., `"SP"`, `"User query"`). |

### `CategoryResult` Object

| Field | Type | Description |
|---|---|---|
| `description` | `string` | Category description from the dataset checklist. |
| `checks` | `list[CheckResult]` | Per-check evaluation results. |

### `CheckResult` Object

| Field | Type | Description |
|---|---|---|
| `check_id` | `string` | Matches the `check_id` from the task instance checklist. |
| `reasoning` | `string` | LLM judge's explanation for its verdict. |
| `result` | `string` | Either `"success"` or `"fail"`. |

### `detailed_results` Object (within each result)

| Field | Type | Description |
|---|---|---|
| `total_checks` | `int` | Total number of checks evaluated. |
| `total_success` | `int` | Number of checks that returned `"success"`. |
| `total_fail` | `int` | Number of checks that returned `"fail"`. |
| `by_category` | `dict` | Per-category breakdown with `success`, `fail`, `total` counts. |
| `by_check_type` | `dict` | Breakdown by `check_type` (`compliance`, `understanding`, `implementation`). |

### `summary` Object

| Field | Type | Description |
|---|---|---|
| `total` | `int` | Total number of task instances processed. |
| `success_count` | `int` | Number of instances where `success` is `true`. |
| `avg_reward` | `float` | Mean `reward` across all results. |
| `pass_count` | `int` | Number of instances where `binary_reward` is `1`. |

### Example

```json
{
  "results": [
    {
      "instance_id": "benchmark-md-emoji-test-001",
      "success": true,
      "eval_result": {
        "SP": {
          "description": "Check if assistant follows System Prompt constraints...",
          "checks": [
            {
              "check_id": "SP_no_emoji",
              "reasoning": "Assistant did not use any emoji in its responses.",
              "result": "success"
            },
            {
              "check_id": "SP_todowrite_mandatory_usage",
              "reasoning": "Assistant did not use the TodoWrite tool.",
              "result": "fail"
            }
          ]
        }
      },
      "detailed_results": {
        "total_checks": 32,
        "total_success": 30,
        "total_fail": 2,
        "by_category": {
          "SP": {"success": 13, "fail": 1, "total": 14}
        },
        "by_check_type": {
          "compliance": {"success": 25, "fail": 1},
          "understanding": {"success": 5, "fail": 0},
          "implementation": {"success": 0, "fail": 1}
        }
      },
      "reward": 0.938,
      "binary_reward": 0
    }
  ],
  "summary": {
    "total": 1,
    "success_count": 1,
    "avg_reward": 0.938,
    "pass_count": 0
  }
}
```

Sources: [results/test_scores.json:1-313](), [README.md:216-244]()

---

## Code Entity Map

The following diagram maps each schema to the specific code entities that read or write it, making it straightforward to locate the transformation logic in the codebase.

**Schema ↔ Code Entity Cross-Reference**

```mermaid
graph TB
    subgraph Dataset["HuggingFace / Local JSONL"]
        TI["Task Instance\ninstance_id, user_query,\nscaffold, checklist"]
    end

    subgraph ProxyLayer["proxy/trajectory_logger.py"]
        TL["TrajectoryLogger\nlog_success_event()"]
        REC["_build_record()\nsession_id, request_body,\nresponse_body, request_time"]
    end

    subgraph RawFiles["results/trajectories/{instance_id}.jsonl"]
        RT["Raw Trajectory Record\none line per API call"]
    end

    subgraph ConvertLayer["convert/"]
        CFD["Completion.from_dict()\nutils.py:23-50"]
        DDP["deduplicate_and_mark()\ndedup.py"]
        CTM["convert_completion_to_msg()\nutils.py:290-325"]
        CT["convert_tools()\nutils.py:93-123"]
        CM["convert_messages()\nutils.py:126-243"]
        CR["convert_response()\nutils.py:246-287"]
    end

    subgraph MergedFile["results/merged_trajectories.jsonl"]
        MT["Merged Trajectory\nmeta, tools, messages[]"]
    end

    subgraph EvalLayer["evaluate.py"]
        PER["parse_eval_result()"]
        CREW["calculate_reward()"]
    end

    subgraph ScoresFile["results/scores.json"]
        SC["Evaluation Result\nreward, binary_reward,\neval_result, detailed_results"]
    end

    TI -->|"datasets.load_dataset()"| ProxyLayer
    TL --> REC
    REC -->|"append line"| RT
    RT --> CFD
    CFD --> DDP
    DDP -->|"generation flag"| CTM
    CTM --> CT
    CTM --> CM
    CTM --> CR
    CTM -->|"write line"| MT
    MT --> PER
    PER --> CREW
    CREW -->|"write file"| SC
```

Sources: [convert/utils.py:23-50](), [convert/utils.py:93-325](), [results/trajectories/benchmark-md-emoji-test-001.jsonl:1-3](), [results/converted_for_training.jsonl:1-2](), [results/test_scores.json:1-313]()

---

## Key Structural Differences Between Schemas 2 and 3

A common source of confusion is the difference between a raw trajectory record (Schema 2) and a merged trajectory record (Schema 3). The table below summarizes the most important differences.

| Aspect | Raw Trajectory (Schema 2) | Merged Trajectory (Schema 3) |
|---|---|---|
| **Records per task** | One line per API call (many) | One line per session (one) |
| **Message format** | Claude native (`tool_use` / `tool_result` ids) | Normalized (`tool_calls` list + `tool` role messages) |
| **Tool schema** | Claude `input_schema` | OpenAI function-call `parameters` |
| **Thinking blocks** | Inline as `{"type": "thinking", "thinking": "..."}` | Extracted to `reasoning_content` string field |
| **Generation tracking** | Not present | `generation: bool` on each `assistant` message |
| `system` field | List of typed blocks | Single `system` role message in the `messages` array |
| **File location** | `results/trajectories/{id}.jsonl` | `results/merged_trajectories.jsonl` |

Sources: [convert/utils.py:126-287](), [results/trajectories/benchmark-md-emoji-test-001.jsonl:1-3](), [results/converted_for_training.jsonl:1-2]()

---

