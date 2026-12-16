<!-- source: DeepWiki mcp.deepwiki.com · repo cloudwego/eino · extra page Reduction and Skill Middlewares · fetched 2026-11-13 -->

# Reduction and Skill Middlewares

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [adk/middlewares/plantask/plantask.go](adk/middlewares/plantask/plantask.go)
- [adk/middlewares/plantask/plantask_test.go](adk/middlewares/plantask/plantask_test.go)
- [adk/middlewares/plantask/task_create.go](adk/middlewares/plantask/task_create.go)
- [adk/middlewares/plantask/task_update_test.go](adk/middlewares/plantask/task_update_test.go)
- [adk/middlewares/reduction/consts.go](adk/middlewares/reduction/consts.go)
- [adk/middlewares/reduction/reduction.go](adk/middlewares/reduction/reduction.go)
- [adk/middlewares/reduction/reduction_generic_test.go](adk/middlewares/reduction/reduction_generic_test.go)
- [adk/middlewares/reduction/reduction_test.go](adk/middlewares/reduction/reduction_test.go)
- [adk/middlewares/skill/doc.go](adk/middlewares/skill/doc.go)
- [adk/middlewares/skill/prompt.go](adk/middlewares/skill/prompt.go)
- [adk/middlewares/skill/skill.go](adk/middlewares/skill/skill.go)
- [adk/middlewares/skill/skill_test.go](adk/middlewares/skill/skill_test.go)
- [adk/middlewares/summarization/customized_action.go](adk/middlewares/summarization/customized_action.go)

</details>



This page documents the internal architecture, configuration models, and execution workflows for Eino's advanced agent middlewares: the **Reduction Middleware** for large tool result offloading and token budgeting, the **Skill Middleware** for YAML-defined agent skills with filesystem backends, and **PlanTask** structured task management [adk/middlewares/reduction/reduction.go:38-54](), [adk/middlewares/skill/doc.go:17-47](), [adk/middlewares/plantask/task_create.go:18-86]().

---

## 1. Reduction Middleware (Large Tool Result Offloading)

The reduction middleware (`adk/middlewares/reduction`) manages tool outputs and conversation context windows to prevent token exhaustion and context overflow [adk/middlewares/reduction/reduction.go:38-54](). It operates via two complementary phases: **Truncation** and **Clear**.

### Phase 1: Truncation Phase
Triggered immediately after a tool execution completes. If a tool's output size exceeds `MaxLengthForTrunc` (default: 50,000 characters), the full content is offloaded to a storage `Backend` (such as an in-memory or filesystem backend), and the active tool output is replaced with a concise preview notice containing character counts and instructions to use the `read_file` tool [adk/middlewares/reduction/reduction.go:41-46]().

### Phase 2: Clear Phase
Triggered prior to forwarding messages to the chat model (`BeforeModelRewriteState`). If the aggregate token count (calculated via `TokenCounter`) exceeds `MaxTokensForClear`, historical tool calls and their results are evaluated [adk/middlewares/reduction/reduction.go:47-53](). Messages outside the retention window defined by `ClearRetentionSuffixLimit` are cleared or offloaded to persistent storage, ensuring the model stays within context limits while retaining access via retrieval tools [adk/middlewares/reduction/reduction.go:107-118]().

### Key Configuration Structs
- `TypedConfig[M adk.MessageType]`: Defines the global configuration including the storage `Backend`, truncation thresholds (`MaxLengthForTrunc`), token limits (`MaxTokensForClear`), retention suffix limits (`ClearRetentionSuffixLimit`), and custom rewriters (`ClearMessageRewriter`) [adk/middlewares/reduction/reduction.go:54-144]().
- `ToolReductionConfig`: Per-tool override configurations [adk/middlewares/reduction/reduction.go:142-144]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["ToolExecutionResultTooLarge"] --> B["TruncationPhase"]
        C["ConversationExceedsTokenLimit"] --> D["ClearPhase"]
    end

    subgraph "Code Entity Space"
        B --> E["reduction.TypedConfig.WrapInvokableToolCall"]
        E --> F["filesystem.Backend.Write"]
        D --> G["BeforeModelRewriteState"]
        G --> H["TokenCounter"]
        H --> I["ClearRetentionSuffixLimit"]
    end
```
Sources: [adk/middlewares/reduction/reduction.go:38-144](), [adk/middlewares/reduction/reduction_test.go:133-169]()

---

## 2. Skill Middleware and Filesystem Backend

The skill middleware (`adk/middlewares/skill`) implements a progressive disclosure pattern for agent capabilities [adk/middlewares/skill/doc.go:17-47](). Skills are defined as standalone markdown files (`SKILL.md`) containing YAML frontmatter and instructional bodies.

### Core Data Structures
- `FrontMatter`: Parses the skill metadata including `name`, `description`, `context` execution mode, associated `agent`, and `model` [adk/middlewares/skill/skill.go:48-54]().
- `Skill`: Combines `FrontMatter`, markdown `Content`, and the absolute `BaseDirectory` path [adk/middlewares/skill/skill.go:57-63]().
- `Backend`: Interface responsible for listing and retrieving skills (`List`, `Get`) [adk/middlewares/skill/skill.go:66-69]().

### Execution Modes
Skill execution behavior is governed by the `ContextMode` frontmatter field [adk/middlewares/skill/doc.go:29-35]():
- `ContextMode` ("inline"): Returns skill content directly as the tool response within the current agent scope [adk/middlewares/skill/skill.go:40]().
- `ContextModeFork` ("fork"): Instantiates an isolated sub-agent via `TypedAgentHub` without parent message history [adk/middlewares/skill/skill.go:41-42]().
- `ContextModeForkWithContext` ("fork_with_context"): Instantiates a sub-agent carrying parent message history [adk/middlewares/skill/skill.go:43-45]().

### Filesystem Backend
The filesystem backend scans first-level subdirectories under a designated `BaseDir`, parsing each child `SKILL.md` file after stripping line numbers [adk/middlewares/skill/filesystem_backend.go:32-64]() [adk/middlewares/skill/filesystem_backend.go:123-150]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["UserRequestsTaskRequiringSpecializedSkill"] --> B["AgentReadsSkillMetadataList"]
        B --> C["AgentInvokesSkillTool"]
        C --> D["SubAgentOrInlineExecution"]
    end

    subgraph "Code Entity Space"
        B --> E["skill.Backend.List"]
        E --> F["skill.filesystemBackend.List"]
        F --> G["filesystem.Backend.GlobInfo"]
        C --> H["skill.typedSkillTool.InvokableRun"]
        D --> I["skill.TypedAgentHub.Get"]
    end
```
Sources: [adk/middlewares/skill/skill.go:37-97](), [adk/middlewares/skill/filesystem_backend.go:32-150]()

---

## 3. Plantask Structured Task Management

The `plantask` middleware provides structured task management tools that enable agents to plan, track progress, and organize multi-step coding sessions or complex workflows [adk/middlewares/plantask/task_create.go:18-86]().

### Task Creation and Storage
- `taskCreateTool`: Exposes the `TaskCreate` tool to generate sequential task items (`{id}.json`) inside a designated task directory [adk/middlewares/plantask/task_create.go:36-86]().
- **Highwatermark Tracking**: Uses a `highwatermark.json` state file protected by a synchronization mutex (`*sync.Mutex`) to ensure thread-safe, monotonically increasing task IDs across concurrent tool invocations [adk/middlewares/plantask/task_create.go:105-125]() [adk/middlewares/plantask/task_update_test.go:31-34]().
- `task`: Internal struct tracking task properties including `ID`, `Subject`, `Description`, `Status` (`pending`, `in_progress`, `completed`), `Blocks`, `BlockedBy`, `ActiveForm`, and arbitrary `Metadata` [adk/middlewares/plantask/task_update_test.go:35-42]() [adk/middlewares/plantask/task_create.go:135-144]().

---

## Summary of Cited Files
- `adk/middlewares/reduction/reduction.go` [adk/middlewares/reduction/reduction.go:1-2084]()
- `adk/middlewares/reduction/consts.go` [adk/middlewares/reduction/consts.go:1-122]()
- `adk/middlewares/reduction/reduction_test.go` [adk/middlewares/reduction/reduction_test.go:1-3591]()
- `adk/middlewares/skill/skill.go` [adk/middlewares/skill/skill.go:1-711]()
- `adk/middlewares/skill/doc.go` [adk/middlewares/skill/doc.go:1-47]()
- `adk/middlewares/skill/filesystem_backend.go` [adk/middlewares/skill/filesystem_backend.go:1-186]()
- `adk/middlewares/plantask/task_create.go` [adk/middlewares/plantask/task_create.go:1-265]()
- `adk/middlewares/plantask/task_update_test.go` [adk/middlewares/plantask/task_update_test.go:1-739]()

---

