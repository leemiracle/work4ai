<!-- source: DeepWiki mcp.deepwiki.com · repo lss233/kirara-ai · extra page Built-in Blocks · fetched 2026-11-19 -->

# Built-In Blocks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pr_review.yml](.github/workflows/pr_review.yml)
- [.github/workflows/project_check.yml](.github/workflows/project_check.yml)
- [data/workflows/chat/dsr_thinking.yaml](data/workflows/chat/dsr_thinking.yaml)
- [data/workflows/chat/normal_multimodal.yaml](data/workflows/chat/normal_multimodal.yaml)
- [data/workflows/chat/talk_break.yaml](data/workflows/chat/talk_break.yaml)
- [kirara_ai/__init__.py](kirara_ai/__init__.py)
- [kirara_ai/llm/format/message.py](kirara_ai/llm/format/message.py)
- [kirara_ai/media/metadata.py](kirara_ai/media/metadata.py)
- [kirara_ai/workflow/implementations/blocks/game/dice.py](kirara_ai/workflow/implementations/blocks/game/dice.py)
- [kirara_ai/workflow/implementations/blocks/im/messages.py](kirara_ai/workflow/implementations/blocks/im/messages.py)
- [kirara_ai/workflow/implementations/blocks/im/user_profile.py](kirara_ai/workflow/implementations/blocks/im/user_profile.py)
- [kirara_ai/workflow/implementations/blocks/llm/chat.py](kirara_ai/workflow/implementations/blocks/llm/chat.py)
- [kirara_ai/workflow/implementations/blocks/system/basic.py](kirara_ai/workflow/implementations/blocks/system/basic.py)
- [kirara_ai/workflow/implementations/blocks/system_blocks.py](kirara_ai/workflow/implementations/blocks/system_blocks.py)
- [kirara_ai/workflow/implementations/blocks/variables/variable_blocks.py](kirara_ai/workflow/implementations/blocks/variables/variable_blocks.py)
- [kirara_ai/workflow/implementations/factories/default_factory.py](kirara_ai/workflow/implementations/factories/default_factory.py)

</details>



This page catalogs the bundled workflow blocks available within the `kirara-ai` system (`[kirara_ai/workflow/implementations/blocks/system_blocks.py:20-79]()`). Built-in blocks provide the primary primitives for constructing conversational bots, handling instant messaging payloads, interacting with LLM providers, manipulating short-term memory, managing execution variables, running utility code, and executing games or system diagnostics.

---

## 1. LLM Chat and Tool Blocks

The LLM block family translates raw IM messages and contextual histories into structured chat request objects, executes model completion calls through backends, and converts model outputs back into messaging elements.

### Key LLM Classes
- **`ChatMessageConstructor`**: Assembles a list of `LLMChatMessage` objects (`[kirara_ai/workflow/implementations/blocks/llm/chat.py:26-126]()`). It substitutes template variables (e.g., `{current_date_time}`, `{user_name}`, `{user_msg}`) into system and user prompt formats, attaches image payloads from `IMMessage.images`, and aggregates historical dialog memories.
- **`ChatCompletion`**: Resolves an active LLM provider via `LLMManager` (`[kirara_ai/workflow/implementations/blocks/llm/chat.py:129-170]()`), constructs an `LLMChatRequest`, and invokes synchronous or asynchronous model inference.
- **`ChatResponseConverter`**: Translates an `LLMChatResponse` back into an `IMMessage` structure for downstream dispatching (`[kirara_ai/workflow/implementations/blocks/llm/chat.py:172-181]()`).

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["ChatMessageConstructorBlock"] --> B["ChatCompletionBlock"]
        B --> C["ChatResponseConverterBlock"]
    end
    subgraph "Code Entity Space"
        D["kirara_ai/workflow/implementations/blocks/llm/chat.py:ChatMessageConstructor"] --> E["kirara_ai/workflow/implementations/blocks/llm/chat.py:ChatCompletion"]
        E --> F["kirara_ai/workflow/implementations/blocks/llm/chat.py:ChatResponseConverter"]
    end
    A -.-> D
    B -.-> E
    C -.-> F
```
*Diagram 1: Mapping LLM Workflow Concept Names to Python Implementation Classes*

Sources: `[kirara_ai/workflow/implementations/blocks/llm/chat.py:26-181]()`, `[kirara_ai/workflow/implementations/blocks/system_blocks.py:43-61]()`

---

## 2. IM Message and User Profile Blocks

Instant Messaging (IM) blocks integrate platform adapters into workflows, allowing message acquisition, platform routing, editing state toggles, and metadata/profile lookups.

### Key IM Classes
- **`GetIMMessage`**: Injects the active `IMMessage` and its associated `ChatSender` from the scoped dependency container (`[kirara_ai/workflow/implementations/blocks/im/messages.py:15-28]()`).
- **`SendIMMessage`**: Dispatches an `IMMessage` to a target `ChatSender` via an resolved `IMAdapter` instance (`[kirara_ai/workflow/implementations/blocks/im/messages.py:30-65]()`).
- **`QueryUserProfileBlock`**: Fetches user profile data (`UserProfile`) using platforms supporting the `UserProfileAdapter` protocol (`[kirara_ai/workflow/implementations/blocks/im/user_profile.py:12-42]()`).
- **`ToggleEditState`**: Signals typing or editing indicators on supported IM chat channels (`[kirara_ai/workflow/implementations/blocks/system_blocks.py:34]()`).

Sources: `[kirara_ai/workflow/implementations/blocks/im/messages.py:1-113]()`, `[kirara_ai/workflow/implementations/blocks/im/user_profile.py:1-42]()`, `[kirara_ai/workflow/implementations/blocks/system_blocks.py:30-42]()`

---

## 3. Memory and Variable Blocks

Workflows manage conversation context and state via memory retention blocks and general variable store/retrieve nodes.

### Key Memory & Variable Classes
- **`ChatMemoryQuery` / `ChatMemoryStore`**: Retrieve and persist dialogue histories across scopes (e.g., group or private scopes) (`[kirara_ai/workflow/implementations/blocks/system_blocks.py:44,59]()`).
- **`ClearMemory`**: Flushes conversational memory records for a given session (`[kirara_ai/workflow/implementations/blocks/system_blocks.py:76]()`).
- **`SetVariableBlock` / `GetVariableBlock`**: Store and fetch arbitrary typed values within the `WorkflowExecutor` scope (`[kirara_ai/workflow/implementations/blocks/variables/variable_blocks.py:11-48]()`).

Sources: `[kirara_ai/workflow/implementations/blocks/variables/variable_blocks.py:1-48]()`, `[kirara_ai/workflow/implementations/blocks/system_blocks.py:44-76]()`

---

## 4. System, Help, and Game Blocks

Utility blocks handle text transformations, custom sandboxed code execution, built-in games (dice, gacha simulations), and dynamic help generation.

### Key System & Game Classes
- **`TextBlock` / `TextConcatBlock` / `TextReplaceBlock` / `TextExtractByRegexBlock`**: Manipulate strings and parse tokens using regular expressions (`[kirara_ai/workflow/implementations/blocks/system/basic.py:10-76]()`).
- **`CodeBlock`**: Dynamically executes arbitrary user-defined Python code snippets by evaluating an `execute(**kwargs)` function inside a controlled scope (`[kirara_ai/workflow/implementations/blocks/system/basic.py:87-139]()`).
- **`DiceRoll` / `GachaSimulator`**: Provide interactive game simulations (`[kirara_ai/workflow/implementations/blocks/system_blocks.py:71-72]()`).
- **`GenerateHelp`**: Compiles workflow command documentation and help instructions (`[kirara_ai/workflow/implementations/blocks/system_blocks.py:75]()`).

Sources: `[kirara_ai/workflow/implementations/blocks/system/basic.py:1-139]()`, `[kirara_ai/workflow/implementations/blocks/system_blocks.py:70-79]()`

---

## 5. Default Workflow Factories and YAML Presets

Workflows can be declared via Python builder factories or serialized YAML templates. The `DefaultWorkflowFactory` provides a production-ready conversational pipeline setup out-of-the-box (`[kirara_ai/workflow/implementations/factories/default_factory.py:11-123]()`).

```mermaid
graph TD
    subgraph "Natural Language Space"
        WFactory["DefaultWorkflowFactory"] --> WBuilder["WorkflowBuilder DSL"]
        YAMLFile["dsr_thinking.yaml"] --> YAMLParser["Workflow Parser"]
    end
    subgraph "Code Entity Space"
        CP1["kirara_ai/workflow/implementations/factories/default_factory.py:DefaultWorkflowFactory"] --> CP2["kirara_ai/workflow/core/workflow/builder.py:WorkflowBuilder"]
        CP2 --> CP3["kirara_ai/workflow/core/execution/executor.WorkflowExecutor"]
    end
    WFactory -.-> CP1
    WBuilder -.-> CP2
    YAMLParser -.-> CP3
```
*Diagram 2: Bridging Workflow Factories and DSL Builders to Execution Runtime Code Entities*

### Workflow Definition Example
Complex behavioral workflows, such as DeepSeek thought-tag filtering (`[data/workflows/chat/dsr_thinking.yaml:1-164]()`), wire together `get_message`, `query_memory`, `ChatMessageConstructor`, `chat_completion`, regex extraction (`text_extract_by_regex_block`), and message splitting (`text_to_im_message`) to clean reasoning artifacts before posting back to the IM adapter.

Sources: `[data/workflows/chat/dsr_thinking.yaml:1-164]()`, `[kirara_ai/workflow/implementations/factories/default_factory.py:11-123]()`

---

