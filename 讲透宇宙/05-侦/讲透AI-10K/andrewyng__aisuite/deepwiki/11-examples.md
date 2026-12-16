<!-- source: DeepWiki mcp.deepwiki.com · repo andrewyng/aisuite · page 11 Examples · fetched 2026-11-19 -->

# Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [aisuite/providers/nebius_provider.py](aisuite/providers/nebius_provider.py)
- [docs/agents-quickstart.md](docs/agents-quickstart.md)
- [docs/chat-completions-quickstart.md](docs/chat-completions-quickstart.md)
- [docs/opencoworker-quickstart.md](docs/opencoworker-quickstart.md)
- [examples/asr_example.ipynb](examples/asr_example.ipynb)
- [examples/client.ipynb](examples/client.ipynb)
- [examples/llm_reasoning.ipynb](examples/llm_reasoning.ipynb)
- [tests/providers/test_nebius_provider.py](tests/providers/test_nebius_provider.py)

</details>



This page provides an overview of practical examples demonstrating aisuite capabilities. The examples are organized into separate subsections covering different use cases, from basic chat completions to autonomous agents and MCP integration. All examples follow consistent patterns using the `aisuite.Client` interface.

For detailed walkthroughs of specific scenarios, refer to the subsections:
- **[Multi-Provider Chat Comparison](#11.1)** — Show how to compare responses from multiple LLM providers using the same prompt
- **[Tool Calling Examples](#11.2)** — Demonstrate various tool calling patterns including weather API, calculator, and custom functions
- **[MCP Server Integration](#11.3)** — Show real-world MCP integration examples with filesystem, Context7, and Exa servers
- **[Audio Transcription Examples](#11.4)** — Demonstrate audio transcription across different providers with various audio formats
- **[Agent Examples](#11.5)** — Show agent-based examples including stock market tracker, recipe assistant, and world weather dashboard using the Agents API
- **[RAG Applications](#11.6)** — Show document Q&A and RAG patterns using aisuite with embeddings and vector databases

## Basic Usage Pattern

All aisuite examples follow a standard workflow that abstracts away provider-specific details:

**Standard Example Flow**
```mermaid
graph LR
    Import["import aisuite"] --> CreateClient["client = ai.Client()"]
    CreateClient --> PrepareMessages["messages = [...]"]
    PrepareMessages --> SelectModel["model = 'provider:model'"]
    SelectModel --> CallAPI["client.chat.completions.create()"]
    CallAPI --> ProcessResponse["response.choices[0].message.content"]
```

Sources: [examples/client.ipynb:31-90](), [examples/llm_reasoning.ipynb:42-99]()

## Example Notebooks Overview

The repository includes several Jupyter notebooks and scripts demonstrating different capabilities. Each example includes environment setup, API configuration, and executable code.

**Example Files in Repository**
```mermaid
graph TB
    subgraph "examples/"
        ClientNB["client.ipynb<br/>Basic chat with 13+ providers"]
        ReasoningNB["llm_reasoning.ipynb<br/>Multi-provider comparison"]
        ASRNB["asr_example.ipynb<br/>Audio Transcription"]
        ToolsNB["tool_calling_abstraction.ipynb<br/>Function calling & max_turns"]
        MCPNB["mcp_tools_example.ipynb<br/>MCP Server usage"]
    end
    
    subgraph "Capabilities"
        ClientNB --> ChatBasics["Chat completions<br/>Provider formats"]
        ReasoningNB --> Comparison["Side-by-side evaluation<br/>Execution timing"]
        ASRNB --> Transcription["Speech-to-Text<br/>OpenAI/Deepgram/Google"]
        ToolsNB --> Automation["Automatic tool loops<br/>max_turns parameter"]
        MCPNB --> Protocol["Model Context Protocol<br/>External tool servers"]
    end
```

Sources: [examples/client.ipynb:11-17](), [examples/llm_reasoning.ipynb:8-14](), [examples/asr_example.ipynb:8-13](), [docs/agents-quickstart.md:7-35]()

### Supported Provider Formats

All examples use the `"provider:model"` string format for model specification. The table below shows the format for each provider:

| Provider | Model Format | Example from client.ipynb |
|----------|--------------|---------------------------|
| Anthropic | `anthropic:model-name` | `anthropic:claude-3-5-sonnet-20240620` |
| AWS Bedrock | `aws:model-name:version` | `aws:meta.llama3-1-8b-instruct-v1:0` |
| Azure | `azure:deployment-name` | `azure:aisuite-mistral-large-2407` |
| HuggingFace | `huggingface:model-path` | `huggingface:mistralai/Mistral-7B-Instruct-v0.3` |
| Groq | `groq:model-name` | `groq:llama3-8b-8192` |
| Ollama | `ollama:model-name` | `ollama:phi3:mini` |
| Mistral | `mistral:model-name` | `mistral:open-mistral-7b` |
| OpenAI | `openai:model-name` | `openai:gpt-3.5-turbo` |
| Google | `google:model-name` | `google:gemini-1.5-flash` |
| Deepgram | `deepgram:model-name` | `deepgram:nova-2` |

Sources: [examples/client.ipynb:92-257](), [examples/asr_example.ipynb:71-76]()

## Common Patterns Across Examples

### Environment Configuration Pattern

Examples use a standard environment configuration function to load API keys from `.env` files or apply them at runtime:

**Environment Setup Flow**
```mermaid
graph LR
    LoadDotenv["load_dotenv(find_dotenv())"] --> CheckEnv["Check environment variables"]
    CheckEnv --> SetAdditional["Set additional keys if needed"]
    SetAdditional --> InitClient["Initialize aisuite.Client()"]
```

The pattern from [examples/client.ipynb:44-68]() shows:
- Line 51: Call `load_dotenv(find_dotenv())` to load `.env` file.
- Lines 54-56: Apply additional environment variables from dictionary.
- Lines 59-65: Define provider API keys (`GROQ_API_KEY`, `AWS_ACCESS_KEY_ID`, etc.).

Sources: [examples/client.ipynb:44-68](), [examples/llm_reasoning.ipynb:42-47](), [examples/asr_example.ipynb:27-39]()

### Agent and Tooling Patterns

For more complex tasks, aisuite provides a `Runner` and `Agent` abstraction to handle multi-turn interactions and tool execution automatically.

**Agent Execution Pattern**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["'What changed in the last commit?'"]
    end

    subgraph "Code Entity Space"
        AgentObj["aisuite.Agent"]
        RunnerObj["aisuite.Runner"]
        FileToolkit["aisuite.toolkits.files()"]
        GitToolkit["aisuite.toolkits.git()"]
    end

    UserPrompt --> RunnerObj
    AgentObj --> RunnerObj
    FileToolkit --> AgentObj
    GitToolkit --> AgentObj
    RunnerObj --> FinalOutput["result.final_output"]
```

The implementation in [README.md:141-154]() demonstrates:
- Lines 145-150: Defining an `Agent` with specific `instructions` and `tools`.
- Line 149: Using built-in toolkits like `ai.toolkits.files()` and `ai.toolkits.git()`.
- Line 152: Executing the agent via `Runner.run(agent, prompt)`.

Sources: [README.md:141-154](), [docs/agents-quickstart.md:69-86]()

### Audio Transcription Pattern

Audio examples demonstrate a unified interface for speech-to-text across OpenAI, Deepgram, and Google.

**ASR Code Pattern**
```mermaid
graph LR
    AudioFile["'speech.mp3'"] --> CreateCall["client.audio.transcriptions.create()"]
    CreateCall --> ModelParam["model='deepgram:nova-2'"]
    ModelParam --> ResultObj["aisuite.framework.message.TranscriptionResult"]
    ResultObj --> TextOutput["result.text"]
```

The code from [examples/asr_example.ipynb:55-82]() shows:
- Lines 55-59: Transcribing using `openai:whisper-1`.
- Lines 71-76: Transcribing the same file using `deepgram:nova-2` with identical syntax.
- Line 60: Checking if the result is an instance of `TranscriptionResult`.

Sources: [examples/asr_example.ipynb:55-82](), [examples/asr_example.ipynb:23-23]()

## Conclusion

The examples provided in aisuite demonstrate how to use the library to interact with multiple LLM and ASR providers through a consistent interface. These examples cover basic usage, multi-provider comparisons, tool calling, and autonomous agents.

By following these examples, you can:
1. Quickly integrate any supported provider into your application.
2. Build complex agentic workflows with automatic tool execution.
3. Compare model performance and reasoning capabilities side-by-side.
4. Implement cross-provider audio transcription.

For more details, see the specific child pages for [Multi-Provider Chat Comparison](#11.1), [Tool Calling Examples](#11.2), [MCP Server Integration](#11.3), [Audio Transcription Examples](#11.4), [Agent Examples](#11.5), and [RAG Applications](#11.6).

Sources: [README.md:29-45](), [docs/agents-quickstart.md:1-20](), [examples/client.ipynb:11-17]()

---

