<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/nemotron-january-2026 · extra page Context Management · fetched 2026-11-25 -->

# Context Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pipecat_bots/bot_interleaved_streaming.py](pipecat_bots/bot_interleaved_streaming.py)
- [pipecat_bots/bot_vllm.py](pipecat_bots/bot_vllm.py)

</details>



This page documents the context management system used in Pipecat bots to maintain conversation history and manage LLM prompts. Context management is implemented through two primary classes from the Pipecat framework: `LLMContext` and `LLMContextAggregatorPair`. These components ensure that the LLM has access to the full conversation history while automatically updating that history as the conversation progresses.

For information about how the LLM services process these contexts, see [LLM Service Architecture](#6.3). For details on the overall pipeline flow, see [Bot Architecture Overview](#7.1).

## Purpose and Responsibilities

The context management system serves three critical functions:

1.  **Conversation Memory**: Maintains the full history of messages exchanged between user and assistant.
2.  **Prompt Engineering**: Provides the system prompt that defines the bot's behavior and capabilities.
3.  **Automatic Updates**: Transparently updates the context as new user inputs arrive and assistant responses are generated.

The context flows through the pipeline in a specific pattern: user speech is transcribed by STT, aggregated into the context by the user aggregator, passed to the LLM for response generation, and finally updated with the assistant's response by the assistant aggregator.

**Sources**: [pipecat_bots/bot_interleaved_streaming.py:41-42](), [pipecat_bots/bot_vllm.py:34-35]()

## Core Components

### LLMContext

`LLMContext` is a data container that holds the conversation messages in the standard OpenAI message format. It is initialized with an array of message dictionaries, each containing a `role` field (`"system"`, `"user"`, or `"assistant"`) and a `content` field with the message text.

**LLMContext Message Structure**

```mermaid
classDiagram
    class LLMContext {
        +messages: List[Dict]
        +__init__(messages)
    }
    
    class Message {
        +role: str
        +content: str
    }
    
    LLMContext "1" *-- "many" Message : "contains"
    
    note for Message "role: 'system' | 'user' | 'assistant'"
```

**Sources**: [pipecat_bots/bot_interleaved_streaming.py:204](), [pipecat_bots/bot_vllm.py:156]()

### LLMContextAggregatorPair

`LLMContextAggregatorPair` is a composite processor that creates two linked pipeline processors: a user aggregator and an assistant aggregator. Both share the same underlying `LLMContext` instance, ensuring consistency across the pipeline.

**LLMContextAggregatorPair Architecture**

```mermaid
graph TB
    subgraph "LLMContextAggregatorPair"
        ["SharedContext"]
        ["UserAgg"]
        ["AssistantAgg"]
    end
    
    "UserAgg" --> "SharedContext"
    "AssistantAgg" --> "SharedContext"
    
    ["NVidiaWebSocketSTTService"] --> "UserAgg"
    "UserAgg" --> ["LlamaCppBufferedLLMService/OpenAILLMService"]
    ["LlamaCppBufferedLLMService/OpenAILLMService"] --> ["MagpieWebSocketTTSService"]
    ["MagpieWebSocketTTSService"] --> "AssistantAgg"
    
    note1["Emits LLMMessagesFrame<br/>with updated context"]
    note2["Updates context with<br/>assistant response"]
    
    "UserAgg" -.-> note1
    "AssistantAgg" -.-> note2
```

The pair is created with a single context instance and produces two processors that are placed at different positions in the pipeline:

| Component | Pipeline Position | Function |
|-----------|------------------|----------|
| `context_aggregator.user()` | After STT, before LLM | Collects user transcripts and emits `LLMMessagesFrame` |
| `context_aggregator.assistant()` | After transport output | Updates context with assistant's generated response |

**Sources**: [pipecat_bots/bot_interleaved_streaming.py:205](), [pipecat_bots/bot_interleaved_streaming.py:230](), [pipecat_bots/bot_interleaved_streaming.py:242](), [pipecat_bots/bot_vllm.py:157](), [pipecat_bots/bot_vllm.py:168](), [pipecat_bots/bot_vllm.py:174]()

## Message Format and System Prompt

### Standard Message Structure

Each message in the context follows the OpenAI chat format:

```python
{
    "role": "system" | "user" | "assistant",
    "content": "<message text>"
}
```

### System Prompt Configuration

The system prompt defines the bot's personality, capabilities, and response constraints. Both bot implementations use similar system prompts that emphasize:

1.  **Identity**: "You are a helpful AI assistant running on an NVIDIA DGX Spark."
2.  **Model**: "You are built with Nemotron Three Nano."
3.  **Response Style**: Concise, conversational, plain text, and spelled-out numbers.

**Sources**: [pipecat_bots/bot_interleaved_streaming.py:185-202](), [pipecat_bots/bot_vllm.py:137-154]()

### Initial User Message

Both bots include an initial user message that triggers the greeting:

```python
{
    "role": "user",
    "content": "Say hello and ask how you can help."
}
```

This message is processed when the `LLMRunFrame` is queued after the RTVI client becomes ready, causing the bot to speak first.

**Sources**: [pipecat_bots/bot_interleaved_streaming.py:198-201](), [pipecat_bots/bot_vllm.py:150-153]()

## Context Flow Through Pipeline

### Pipeline Integration

The context management components integrate into the pipeline at specific points to ensure proper message flow and history updates:

**Context Update Sequence**

```mermaid
sequenceDiagram
    participant "User"
    participant STT as "NVidiaWebSocketSTTService"
    participant UserAgg as "context_aggregator.user()"
    participant Context as "LLMContext"
    participant LLM as "LlamaCppBufferedLLMService"
    participant TTS as "MagpieWebSocketTTSService"
    participant Transport as "Transport Output"
    participant AsstAgg as "context_aggregator.assistant()"
    
    "User"->>STT: "Audio stream"
    STT->>UserAgg: "TranscriptionFrame"
    UserAgg->>UserAgg: "Accumulate transcript"
    UserAgg->>Context: "Append user message"
    UserAgg->>LLM: "LLMMessagesFrame(context.messages)"
    
    LLM->>LLM: "Generate response"
    LLM->>TTS: "TextFrame (tokens)"
    TTS->>Transport: "AudioRawFrame (chunks)"
    Transport->>AsstAgg: "AudioRawFrame (passthrough)"
    
    Note over AsstAgg,Context: "Assistant aggregator intercepts<br/>text frames to build response"
    
    AsstAgg->>Context: "Append assistant message"
    AsstAgg->>AsstAgg: "Context updated for next turn"
```

**Sources**: [pipecat_bots/bot_interleaved_streaming.py:226-243](), [pipecat_bots/bot_vllm.py:163-175]()

### Frame Types and Context Updates

The context aggregators respond to specific frame types:

| Frame Type | Handling Aggregator | Action |
|-----------|-------------------|--------|
| `TranscriptionFrame` | `user()` | Accumulates user speech into a message |
| `LLMMessagesFrame` | (Pipeline) | Carries full context to LLM |
| `TextFrame` | `assistant()` | Accumulates assistant response tokens |
| `LLMFullResponseEndFrame` | `assistant()` | Finalizes assistant message and updates context |

**Sources**: [pipecat_bots/bot_interleaved_streaming.py:230](), [pipecat_bots/bot_interleaved_streaming.py:242](), [pipecat_bots/bot_vllm.py:158]()

## Initialization and Lifecycle

### Context Creation Pattern

Both bot implementations follow the same initialization pattern:

**Context Initialization Flow**

```mermaid
graph LR
    ["Step1: Define messages array"]
    ["Step2: Create LLMContext"]
    ["Step3: Create LLMContextAggregatorPair"]
    ["Step4: Add user() to pipeline"]
    ["Step5: Add assistant() to pipeline"]
    
    ["Step1: Define messages array"] --> ["Step2: Create LLMContext"]
    ["Step2: Create LLMContext"] --> ["Step3: Create LLMContextAggregatorPair"]
    ["Step3: Create LLMContextAggregatorPair"] --> ["Step4: Add user() to pipeline"]
    ["Step3: Create LLMContextAggregatorPair"] --> ["Step5: Add assistant() to pipeline"]
```

**Sources**: [pipecat_bots/bot_interleaved_streaming.py:185-205](), [pipecat_bots/bot_interleaved_streaming.py:226-243]()

### First Turn Trigger

The initial greeting is triggered by queueing an `LLMRunFrame` when the RTVI client becomes ready:

```python
@rtvi.event_handler("on_client_ready")
async def on_client_ready(rtvi):
    logger.info("RTVI client ready")
    await rtvi.set_bot_ready()
    await task.queue_frames([LLMRunFrame()])
```

**Sources**: [pipecat_bots/bot_interleaved_streaming.py:256-263](), [pipecat_bots/bot_vllm.py:188-192]()

## Context Timing and Latency

### ContextTimingWrapper

The `bot_interleaved_streaming.py` implementation includes a custom `ContextTimingWrapper` processor for V2V latency investigation.

**ContextTimingWrapper Flow**

```mermaid
graph LR
    ["context_aggregator.user()"]
    ["ContextTimingWrapper"]
    ["LlamaCppBufferedLLMService"]
    
    ["context_aggregator.user()"] -->|"LLMMessagesFrame"| ["ContextTimingWrapper"]
    ["ContextTimingWrapper"] -->|"Log timestamp"| ["LlamaCppBufferedLLMService"]
    
    note["Logs: 'ContextTiming: LLMMessagesFrame at {time}'"]
    ["ContextTimingWrapper"] -.-> note
```

**Sources**: [pipecat_bots/bot_interleaved_streaming.py:58-67](), [pipecat_bots/bot_interleaved_streaming.py:231]()

## Usage Across Bot Variants

### bot_interleaved_streaming.py

- **Context**: Initialized at [line 204]().
- **Aggregator**: Created at [line 205]().
- **Pipeline positions**: `user()` at [line 230](), `assistant()` at [line 242]().

### bot_vllm.py

- **Context**: Initialized at [line 156]().
- **Aggregator**: Created at [line 157]().
- **Pipeline positions**: `user()` at [line 168](), `assistant()` at [line 174]().

**Sources**: [pipecat_bots/bot_interleaved_streaming.py:204-242](), [pipecat_bots/bot_vllm.py:156-174]()

---

