<!-- source: DeepWiki mcp.deepwiki.com · repo cloudwego/eino · extra page Summarization Middleware · fetched 2026-11-13 -->

# Summarization Middleware

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [adk/middlewares/summarization/consts.go](adk/middlewares/summarization/consts.go)
- [adk/middlewares/summarization/finalizer_builder.go](adk/middlewares/summarization/finalizer_builder.go)
- [adk/middlewares/summarization/finalizer_builder_test.go](adk/middlewares/summarization/finalizer_builder_test.go)
- [adk/middlewares/summarization/prompt.go](adk/middlewares/summarization/prompt.go)
- [adk/middlewares/summarization/summarization.go](adk/middlewares/summarization/summarization.go)
- [adk/middlewares/summarization/summarization_test.go](adk/middlewares/summarization/summarization_test.go)

</details>



This page details the implementation and configuration of the summarization middleware in the CloudWeGo Eino Agent Development Kit (ADK). The summarization middleware automatically condenses conversation history when token counts or message quantities exceed configured thresholds, preventing context window overflow during long-running agent executions [adk/middlewares/summarization/summarization.go:17-19]().

---

## 1. Core Configuration (`TypedConfig` and `Config`)

The summarization middleware configuration is defined by `TypedConfig[M adk.MessageType]`, which is generic over the message type `M`. For standard schema messages, `Config` serves as a backward-compatible type alias [adk/middlewares/summarization/summarization.go:54-154]().

### Key Configuration Fields

- **`Model`**: The `model.BaseModel[M]` instance used specifically to generate conversation summaries [adk/middlewares/summarization/summarization.go:57-58]().
- **`ModelOptions`**: Optional slice of `model.Option` applied during summary generation [adk/middlewares/summarization/summarization.go:60-62]().
- **`TokenCounter`**: A `TypedTokenCounterFunc[M]` callback used to compute token counts. If omitted, it falls back to a default baseline calculation using the last assistant message and incremental estimates (~4 characters/token) [adk/middlewares/summarization/summarization.go:72-74]().
- **`Trigger`**: A `TriggerCondition` pointer determining when summarization activates [adk/middlewares/summarization/summarization.go:76-78]().
- **`EmitInternalEvents`**: A boolean flag enabling internal event tracing (`ActionTypeBeforeSummarize`, `ActionTypeGenerateSummary`, `ActionTypeAfterSummarize`) [adk/middlewares/summarization/summarization.go:81-89]().
- **`UserInstruction`**: Custom text instructing the model how to summarize the conversation [adk/middlewares/summarization/summarization.go:91-95]().
- **`TranscriptFilePath`**: Path to a full transcript file appended to the summary when `Finalize` is unset [adk/middlewares/summarization/summarization.go:97-101]().
- **`GenModelInput`**: Custom input builder function `TypedGenModelInputFunc[M]` [adk/middlewares/summarization/summarization.go:117]().
- **`Finalize`**: Custom finalizer function `TypedFinalizeFunc[M]` [adk/middlewares/summarization/summarization.go:132]().
- **`Callback`**: Read-only state inspection callback `TypedCallbackFunc[M]` [adk/middlewares/summarization/summarization.go:142]().
- **`Retry` & `Failover`**: Fault tolerance configurations via `TypedRetryConfig[M]` and `TypedFailoverConfig[M]` [adk/middlewares/summarization/summarization.go:146-150]().

```mermaid
graph TD
    UserReq["Natural Language User Request"] --> StateUpdate["ChatModelAgentState Update"]
    StateUpdate --> CheckTrigger["TriggerCondition Evaluation"]
    CheckTrigger -->|Exceeds Threshold| GenInput["TypedGenModelInputFunc Execution"]
    GenInput --> ModelGen["BaseModel.Generate Summary"]
    ModelGen --> FinalizeStep["TypedFinalizerBuilder / DefaultFinalize"]
    FinalizeStep --> NewState["Truncated & Summarized State"]

    classDef default stroke:#000,fill:#fff;
```
*Diagram 1: Mapping Natural Language State Flow to `TypedConfig` Execution Entities (`TypedMiddleware`, `TriggerCondition`, `BaseModel`)*

Sources: [adk/middlewares/summarization/summarization.go:54-154]()

---

## 2. Trigger Conditions (`TriggerCondition`)

The `TriggerCondition` struct defines activation criteria for summarization. Summarization triggers if *any* of the configured conditions evaluate to true [adk/middlewares/summarization/summarization.go:167-168]().

- **`ContextTokens`**: Triggers when estimated or calculated context tokens exceed the specified integer limit [adk/middlewares/summarization/summarization.go:170-172]().
- **`Messages`**: Triggers when the total count of messages in the session exceeds the specified integer limit [adk/middlewares/summarization/summarization.go:174-176]().

Sources: [adk/middlewares/summarization/summarization.go:167-176]()

---

## 3. Retry and Failover Configurations

To handle failures during summary generation, the middleware integrates retry and failover capabilities through typed configurations [adk/middlewares/summarization/summarization.go:144-151]().

- **`TypedRetryConfig`**: Manages retry attempts, backoff strategies, and error evaluation for primary summarization model calls.
- **`TypedFailoverConfig`**: Integrates `TypedGetFailoverModelFunc[M]`, which allows falling back to an alternative `model.BaseModel[M]` and custom input message sets when the primary model fails [adk/middlewares/summarization/summarization.go:44-45]().

Sources: [adk/middlewares/summarization/summarization.go:44-50](), [adk/middlewares/summarization/summarization.go:144-151]()

---

## 4. Finalizer Builder and `PreserveSkills`

The finalizer processes the generated summary and merges it back into the conversation history. `TypedFinalizerBuilder[M]` provides a fluent builder pattern to chain custom finalization steps [adk/middlewares/summarization/finalizer_builder.go:54-85]().

### `DefaultFinalize`
`DefaultFinalize` performs standard post-processing:
1. Splits system messages from context messages [adk/middlewares/summarization/finalizer_builder.go:38]().
2. Replaces `<all_user_messages>` tags with recent original user messages [adk/middlewares/summarization/finalizer_builder.go:33-36]().
3. Wraps the summary with standard preambles and postambles, returning a consolidated message list [adk/middlewares/summarization/finalizer_builder.go:35-51]().

### `PreserveSkills`
The `PreserveSkills` method integrates skill tool outputs into the finalization phase so that loaded agent skills are not lost during summarization [adk/middlewares/summarization/finalizer_builder.go:174-190]().

- **`PreserveSkillsConfig` Fields**:
  - `SkillToolName`: Tool name for loading skills (defaults to `"skill"`) [adk/middlewares/summarization/finalizer_builder.go:151]().
  - `MaxSkills`: Maximum number of skills to preserve (defaults to `5`) [adk/middlewares/summarization/finalizer_builder.go:156]().
  - `MaxTokensPerSkill`: Token limit per skill before truncation (defaults to `5000`) [adk/middlewares/summarization/finalizer_builder.go:164]().
  - `SkillsTokenBudget`: Total combined token budget for preserved skills (defaults to `25000`) [adk/middlewares/summarization/finalizer_builder.go:171]().

```mermaid
graph TD
    RawMsgs["Original Conversation Messages"] --> SplitSys["splitSystemAndContextMsgs"]
    SplitSys --> ChainHandlers["TypedFinalizerBuilder Handlers"]
    ChainHandlers --> PreserveSkills["PreserveSkills Filter"]
    PreserveSkills --> PostProcess["postProcessSummary"]
    PostProcess --> FinalOutput["Consolidated System + Skills + Summary Messages"]

    classDef default stroke:#000,fill:#fff;
```
*Diagram 2: Mapping Finalization Processing to `TypedFinalizerBuilder` and `PreserveSkills` Code Structures*

Sources: [adk/middlewares/summarization/finalizer_builder.go:37-189]()

---

## 5. Prompts and Model Input Generation

The middleware uses internal localized prompts (supporting English and Chinese) to instruct the summarization model [adk/middlewares/summarization/prompt.go:27-74]().

### Key Prompt Components
- **`getSystemInstruction`**: Defines the summarization system role [adk/middlewares/summarization/prompt.go:27-32]().
- **`getUserSummaryInstruction`**: Mandates text-only output, prohibiting tool calls during summarization, and outlines required structural sections (Primary Request, Key Technical Concepts, Files and Code Sections, Errors and Fixes, All User Messages, Pending Tasks, Current Work, and Optional Next Steps) [adk/middlewares/summarization/prompt.go:34-39]().
- **`getSummaryPreamble`**: Prepares the model context frame [adk/middlewares/summarization/prompt.go:41-46]().

Sources: [adk/middlewares/summarization/prompt.go:27-74]()

---

