<!-- source: DeepWiki mcp.deepwiki.com · repo Liquid4All/cookbook · extra page Meeting Intelligence Agent · fetched 2026-11-26 -->

# Meeting Intelligence Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/meeting-intelligence-agent/README.md](examples/meeting-intelligence-agent/README.md)
- [examples/meeting-intelligence-agent/benchmark/results/20260304-123423-LiquidAI-LFM2.5-1.2B-Thinking-GGUF-Q4_0.json](examples/meeting-intelligence-agent/benchmark/results/20260304-123423-LiquidAI-LFM2.5-1.2B-Thinking-GGUF-Q4_0.json)
- [examples/meeting-intelligence-agent/benchmark/results/20260304-124332-LiquidAI-LFM2-8B-A1B-GGUF-Q4_0.json](examples/meeting-intelligence-agent/benchmark/results/20260304-124332-LiquidAI-LFM2-8B-A1B-GGUF-Q4_0.json)
- [examples/meeting-intelligence-agent/benchmark/results/20260304-125834-LiquidAI-LFM2.5-1.2B-Instruct-GGUF-Q4_0.json](examples/meeting-intelligence-agent/benchmark/results/20260304-125834-LiquidAI-LFM2.5-1.2B-Instruct-GGUF-Q4_0.json)
- [examples/meeting-intelligence-agent/benchmark/results/20260304-130730-LiquidAI-LFM2-24B-A2B-GGUF-Q4_0.json](examples/meeting-intelligence-agent/benchmark/results/20260304-130730-LiquidAI-LFM2-24B-A2B-GGUF-Q4_0.json)
- [examples/meeting-intelligence-agent/benchmark/results/summary.md](examples/meeting-intelligence-agent/benchmark/results/summary.md)
- [examples/meeting-intelligence-agent/src/meeting_intelligence/agent.py](examples/meeting-intelligence-agent/src/meeting_intelligence/agent.py)
- [examples/meeting-intelligence-agent/src/meeting_intelligence/config.py](examples/meeting-intelligence-agent/src/meeting_intelligence/config.py)

</details>



## Purpose and Scope

The Meeting Intelligence Agent is a local AI agent designed to process meeting transcripts and transform them into structured outputs. Operating entirely on local hardware via `llama.cpp`, the agent extracts action items, identifies owners from a team directory, records tasks, generates markdown summaries, and logs follow-up emails. This agentic workflow demonstrates multi-turn tool calling, context management with compaction, and automated task validation.

Sources: [examples/meeting-intelligence-agent/README.md:1-20](), [examples/meeting-intelligence-agent/src/meeting_intelligence/agent.py:7-13]()

---

## System Overview

The agent utilizes a tool-calling loop where the LLM (Liquid Foundation Model) orchestrates multiple steps to fulfill a user request. The system provides five primary tools that interact with the local filesystem:

| Tool | Purpose | Implementation File |
|------|---------|---------------------|
| `read_transcript` | Reads meeting transcript text files | [examples/meeting-intelligence-agent/src/meeting_intelligence/tools.py:10-80]() |
| `lookup_team_member` | Queries local team directory for roles/emails | [examples/meeting-intelligence-agent/src/meeting_intelligence/tools.py:10-80]() |
| `create_task` | Appends new action items to a JSON task tracker | [examples/meeting-intelligence-agent/src/meeting_intelligence/tools.py:10-80]() |
| `save_summary` | Writes structured markdown summaries to disk | [examples/meeting-intelligence-agent/src/meeting_intelligence/tools.py:10-80]() |
| `send_email` | Simulates sending emails by logging to a file | [examples/meeting-intelligence-agent/src/meeting_intelligence/tools.py:10-80]() |

Sources: [examples/meeting-intelligence-agent/README.md:31-41](), [examples/meeting-intelligence-agent/src/meeting_intelligence/tools.py:10-80]()

---

## Architecture Overview

```mermaid
graph TB
    subgraph "CLI Entry Point"
        MAIN["main.py<br/>CLI argument parsing<br/>Model loading"]
    end
    
    subgraph "Agent Core"
        AGENT["Agent<br/>run_turn()<br/>Orchestrates loop"]
        CONTEXT["ContextManager<br/>Message history<br/>Compaction logic"]
    end
    
    subgraph "LLM Interface"
        LLM_CLIENT["LLMClient<br/>Abstract base"]
        LOCAL_LLM["LocalLLM<br/>OpenAI SDK wrapper<br/>llama.cpp server"]
    end
    
    subgraph "Tool Execution"
        TOOLS["TOOLS list<br/>Tool definitions"]
        EXECUTE["execute_tool()<br/>Dispatcher"]
        READ["read_transcript()"]
        LOOKUP["lookup_team_member()"]
        CREATE["create_task()"]
        SAVE["save_summary()"]
        EMAIL["send_email()"]
    end
    
    subgraph "Data Storage"
        TRANSCRIPTS["data/*.txt<br/>Transcript files"]
        TEAM["data/team.json<br/>Team directory"]
        TASKS["data/tasks.json<br/>Task records"]
        SUMMARIES["data/summaries/*.md<br/>Meeting summaries"]
        EMAILS["data/sent_emails.log<br/>Email log"]
    end
    
    subgraph "External Runtime"
        LLAMA_SERVER["llama-server<br/>Port 8080<br/>OpenAI-compatible API"]
    end
    
    MAIN --> AGENT
    AGENT --> CONTEXT
    AGENT --> LLM_CLIENT
    LLM_CLIENT --> LOCAL_LLM
    LOCAL_LLM --> LLAMA_SERVER
    
    AGENT --> TOOLS
    EXECUTE --> READ
    EXECUTE --> LOOKUP
    EXECUTE --> CREATE
    EXECUTE --> SAVE
    EXECUTE --> EMAIL
    
    READ --> TRANSCRIPTS
    LOOKUP --> TEAM
    CREATE --> TASKS
    SAVE --> SUMMARIES
    EMAIL --> EMAILS
```

**Architecture: Meeting Intelligence Agent components and data flow**

The system follows a layered architecture connecting code entities to runtime execution:

1. **Entry point** ([examples/meeting-intelligence-agent/src/meeting_intelligence/config.py:1-34]()) handles configuration loading.
2. **Agent core** ([examples/meeting-intelligence-agent/src/meeting_intelligence/agent.py:7-75]()) implements the agentic loop.
3. **LLM interface** ([examples/meeting-intelligence-agent/src/meeting_intelligence/llm/base.py:1-24]()) abstracts inference details via `LLMClient`.
4. **Tool execution** ([examples/meeting-intelligence-agent/src/meeting_intelligence/tools.py:10-80]()) provides the `execute_tool` dispatcher.
5. **Data storage** uses JSON and text files in the `data/` directory for local-first persistence.

Sources: [examples/meeting-intelligence-agent/src/meeting_intelligence/agent.py:7-75](), [examples/meeting-intelligence-agent/src/meeting_intelligence/tools.py:1-80]()

---

## Agentic Loop

The `Agent.run_turn()` method implements the multi-step reasoning loop where the model can call multiple tools sequentially or in parallel.

```mermaid
stateDiagram-v2
    [*] --> AddUserMessage: "User input"
    AddUserMessage --> CheckContext: "Append to history"
    CheckContext --> CompactContext: "If > max_messages"
    CheckContext --> LLMChat: "chat(messages, tools)"
    CompactContext --> LLMChat
    
    LLMChat --> CheckToolCalls: "Get response"
    
    CheckToolCalls --> NudgeModel: "No tools, first attempt"
    CheckToolCalls --> PrintResponse: "No tools, already nudged"
    CheckToolCalls --> ExecuteTools: "Has tool_use blocks"
    
    NudgeModel --> AddUserMessage: "You must call a tool"
    PrintResponse --> [*]: "End turn"
    
    ExecuteTools --> AddToolResults: "execute_tool()"
    AddToolResults --> CheckMaxTurns: "Add results as user msg"
    
    CheckMaxTurns --> LLMChat: "< max_turns"
    CheckMaxTurns --> [*]: ">= max_turns (safety)"
```

**Agentic Loop: State machine for single user turn**

### Key Logic Components
- **Nudging**: If the model provides a text response without calling a tool on its first turn, the agent adds a hidden user message forcing tool usage ([examples/meeting-intelligence-agent/src/meeting_intelligence/agent.py:44-54]()).
- **Safety**: A `max_turns` limit (default 30) prevents infinite tool-calling loops ([examples/meeting-intelligence-agent/src/meeting_intelligence/agent.py:24-26]()).
- **Feedback**: Tool results are collected and fed back to the LLM as a single `user` message containing `tool_result` blocks ([examples/meeting-intelligence-agent/src/meeting_intelligence/agent.py:63-75]()).

Sources: [examples/meeting-intelligence-agent/src/meeting_intelligence/agent.py:15-75](), [examples/meeting-intelligence-agent/src/meeting_intelligence/config.py:22]()

---

## Context Management

The `ContextManager` handles the conversation history and prevents context window overflow through proactive compaction.

```mermaid
graph TB
    subgraph "ContextManager State"
        MESSAGES["_messages: List[Dict]<br/>Full conversation history"]
        MAX["max_messages: int<br/>Compaction threshold"]
    end
    
    subgraph "Operations"
        ADD["add(message)<br/>Append to history"]
        GET["get_messages()<br/>Return all messages"]
        SHOULD["should_compact()<br/>len > max_messages"]
        COMPACT["compact()<br/>Keep first + last N"]
    end
    
    subgraph "Compaction Strategy"
        FIRST["Keep system message<br/>Keep first 2 user turns"]
        LAST["Keep last N messages<br/>(max_messages / 2)"]
        SUMMARY["Insert compaction marker<br/>'[context compacted]'"]
    end
    
    ADD --> MESSAGES
    GET --> MESSAGES
    SHOULD --> MAX
    COMPACT --> FIRST
    COMPACT --> LAST
    COMPACT --> SUMMARY
    SUMMARY --> MESSAGES
```

**Context Management: Message retention and truncation**

### Compaction Strategy
When the message count exceeds `max_context_messages` (default 40), the agent triggers `ContextManager.compact()`:
1. It retains the `SYSTEM_PROMPT`.
2. It preserves the initial user request (the first few messages).
3. It keeps the most recent half of the conversation history to maintain immediate context for the next reasoning step.

Sources: [examples/meeting-intelligence-agent/src/meeting_intelligence/context.py:1-54](), [examples/meeting-intelligence-agent/src/meeting_intelligence/config.py:21-33]()

---

## Configuration

Runtime behavior is controlled via the `Config` dataclass, which loads settings from environment variables.

| Parameter | Default | Environment Variable |
|-----------|---------|----------------------|
| `local_base_url` | `http://localhost:8080/v1` | `MIA_LOCAL_BASE_URL` |
| `local_ctx_size` | `32768` | `MIA_LOCAL_CTX_SIZE` |
| `max_turns` | `30` | N/A |
| `max_context_messages`| `40` | `MIA_MAX_CONTEXT_MESSAGES` |
| `local_n_gpu_layers` | `99` | `MIA_LOCAL_GPU_LAYERS` |

Sources: [examples/meeting-intelligence-agent/src/meeting_intelligence/config.py:10-34](), [examples/meeting-intelligence-agent/README.md:131-138]()

---

## Benchmark and Performance

The agent includes a 10-task benchmark suite that evaluates model performance across different difficulty levels, from simple transcript reading to complex multi-step pipelines.

### Comparative Results

| Model | Score | Avg Time | Key Observation |
|-------|-------|----------|-----------------|
| **LFM2-24B-A2B Q4_0** | **9/10** | 36.8s | High reliability in complex pipelines ([examples/meeting-intelligence-agent/README.md:105]()). |
| LFM2.5-1.2B-Instruct Q4_0 | 4/10 | 24.7s | Prone to excessive tool-call loops ([examples/meeting-intelligence-agent/README.md:106]()). |
| LFM2.5-1.2B-Thinking Q4_0 | 3/10 | 2.1s | Often "simulates" tool results instead of calling them ([examples/meeting-intelligence-agent/README.md:107]()). |
| LFM2-8B-A1B Q4_0 | 0/10 | 6.5s | Failed to format tool calls correctly ([examples/meeting-intelligence-agent/README.md:108]()). |

### Detailed Execution Trace (LFM2-24B)
In Task 7 ("Full pipeline"), the LFM2-24B model successfully orchestrated multiple turns involving `read_transcript`, `lookup_team_member`, `create_task`, `save_summary`, and `send_email`.

Sources: [examples/meeting-intelligence-agent/benchmark/results/summary.md:1-85](), [examples/meeting-intelligence-agent/README.md:99-110]()

---

## Data Flow Example

```mermaid
sequenceDiagram
    participant U as User
    participant A as Agent.run_turn()
    participant C as ContextManager
    participant L as LLMClient
    participant T as execute_tool()
    
    U->>A: "Summarize data/sample_transcript.txt"
    A->>C: add(user_input)
    loop Tool Loop
        A->>L: chat(messages, tools)
        L-->>A: response (tool_calls)
        A->>C: add(assistant_response)
        A->>T: execute_tool(call.name, call.input)
        T-->>A: result_string
        A->>C: add(tool_results as user)
    end
    A->>L: chat(messages, tools)
    L-->>A: response (text)
    A-->>U: Final summary text
```

**Data Flow: Multi-turn tool execution sequence**

The loop continues until the LLM determines no further tools are required to satisfy the user's intent. All tool results are aggregated and presented to the model in the next turn to maintain state across the sequence.

Sources: [examples/meeting-intelligence-agent/src/meeting_intelligence/agent.py:15-75](), [examples/meeting-intelligence-agent/README.md:5-20]()

---

