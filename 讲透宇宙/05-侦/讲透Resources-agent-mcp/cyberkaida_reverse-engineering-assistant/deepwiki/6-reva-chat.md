<!-- source: DeepWiki mcp.deepwiki.com · repo cyberkaida/reverse-engineering-assistant · page 6 reva-chat · fetched 2026-11-16 -->

# reva-chat

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [reverse-engineering-assistant/pyproject.toml](reverse-engineering-assistant/pyproject.toml)
- [reverse-engineering-assistant/reverse_engineering_assistant/chat_client.py](reverse-engineering-assistant/reverse_engineering_assistant/chat_client.py)
- [reverse-engineering-assistant/reverse_engineering_assistant/crash_dump.py](reverse-engineering-assistant/reverse_engineering_assistant/crash_dump.py)

</details>



The `reva-chat` component serves as the primary command-line interface for interacting with the Reverse Engineering Assistant (ReVa). It provides a user-friendly chat interface that connects to a running instance of the `reva-server`, which is typically hosted within the Ghidra extension. This document outlines the architecture, functionality, and usage of the `reva-chat` component.

For information about the server component that `reva-chat` connects to, see [reva-server](#5).

## Architecture Overview

`reva-chat` is designed as a standalone Python application that can discover and connect to running Ghidra instances with the ReVa extension. It handles communication with the server via gRPC, provides a user interface for chat interaction, and supports multiple language model providers.

```mermaid
graph TD
    subgraph "User Interface"
        User["User"] --> |"enters queries"| RC["reva-chat CLI"]
        RC --> |"displays responses"| User
    end
    
    subgraph "Communication"
        RC <--> |"gRPC streaming"| RS["reva-server"]
        RS <--> |"gRPC"| GP["RevaPlugin in Ghidra"]
    end
    
    subgraph "Configuration"
        RC --> |"configures"| LLMConfig["LLM Configuration"]
        LLMConfig --> OpenAI["OpenAI Settings"]
        LLMConfig --> Ollama["Ollama Settings"]
    end
    
    subgraph "Discovery"
        RC --> |"searches for"| CF["Connection Files in ~/.reva/"]
        CF --> |"created by"| GP
    end
```

Sources: [reverse-engineering-assistant/reverse_engineering_assistant/chat_client.py:130-146](), [reverse-engineering-assistant/pyproject.toml:38-39]()

## Command-Line Interface

`reva-chat` is installed as a command-line script through the Python package. The entry point is defined in `pyproject.toml` and implemented in the `chat_client.py` file.

### Usage and Options

```
reva-chat [options]
```

Key command-line options include:

| Option | Default | Description |
|--------|---------|-------------|
| `--host` | `localhost` | The host to connect to |
| `--port` | (auto-discovered) | The port to connect to |
| `--project` | (auto-discovered) | The project to connect to |
| `--program` | (none) | The program to connect to |
| `--debug` | (disabled) | Enable debug logging |
| `--provider` | `openai` or `ollama` | The inference provider to use |
| `--openai-api-key` | `$OPENAI_API_KEY` | The OpenAI API key |
| `--ollama-url` | `http://127.0.0.1:11434` | The Ollama URL |
| `--model` | Provider-dependent | The LLM model to use |

Sources: [reverse-engineering-assistant/reverse_engineering_assistant/chat_client.py:131-160]()

## Extension Discovery

One of the key features of `reva-chat` is its ability to automatically discover running Ghidra instances with the ReVa extension enabled. This eliminates the need for users to manually specify connection details.

```mermaid
sequenceDiagram
    participant User as "User"
    participant RC as "reva-chat"
    participant FS as "File System"
    participant GE as "Ghidra Extension"
    
    User->>RC: Launch reva-chat
    RC->>FS: Search for connection files in ~/.reva/
    FS-->>RC: Return connection file paths
    
    loop For each connection file
        RC->>FS: Read file content (host:port)
        FS-->>RC: Return connection string
        RC->>GE: Send heartbeat request to validate connection
        alt Connection valid
            GE-->>RC: Return heartbeat response with project info
        else Connection invalid
            RC->>FS: Remove stale connection file
        end
    end
    
    alt Multiple valid extensions found
        RC->>User: Display selection dialog
        User-->>RC: Select desired extension
    else Single valid extension found
        RC->>RC: Auto-select the extension
    end
    
    RC->>GE: Establish gRPC connection
```

Sources: [reverse-engineering-assistant/reverse_engineering_assistant/chat_client.py:75-90](), [reverse-engineering-assistant/reverse_engineering_assistant/chat_client.py:92-128](), [reverse-engineering-assistant/reverse_engineering_assistant/chat_client.py:164-214]()

### Connection File Mechanism

The `reva-chat` client discovers Ghidra extensions by checking for connection files in the `.reva` directory within the user's home directory. These files:

- Follow the naming pattern: `reva-connection-*.connection`
- Contain a simple string in the format `hostname:port`
- Are created by the Ghidra extension when it starts

Connection files are verified through a heartbeat mechanism that sends a `RevaHeartbeatRequest` to the specified host and port. If the server responds, the connection is considered valid.

Sources: [reverse-engineering-assistant/reverse_engineering_assistant/chat_client.py:75-90](), [reverse-engineering-assistant/reverse_engineering_assistant/chat_client.py:92-112]()

## Communication Flow

`reva-chat` communicates with the server using gRPC bidirectional streaming, which allows for real-time updates and responses.

```mermaid
graph TD
    subgraph "reva-chat Client"
        UI["User Interface\n(prompt_toolkit)"] --> |"input"| SQ["Send Queue"]
        SQ --> |"message"| GT["gRPC Thread"]
        GT --> |"response"| RQ["Receive Queue"]
        RQ --> |"formatted output"| RC["Rich Console"]
        RC --> |"display"| UI
    end
    
    GT <--> |"bidirectional stream\nRevaChatService.chatStream"| RS["reva-server"]
    
    subgraph "Message Types"
        GT --> |"sends"| CM["RevaChatMessage\n- chatId\n- project\n- message\n- provider config"]
        GT --> |"receives"| CR["RevaChatMessageResponse\n- thought\n- message"]
    end
```

Sources: [reverse-engineering-assistant/reverse_engineering_assistant/chat_client.py:238-245](), [reverse-engineering-assistant/reverse_engineering_assistant/chat_client.py:253-266]()

### Message Structure

Messages sent to the server use the `RevaChatMessage` protocol buffer definition, which includes:

- `chatId`: A unique identifier for the chat session
- `project`: The project name
- `message`: The user's query
- Provider-specific configuration (either `openai` or `ollama` fields)

Responses from the server use the `RevaChatMessageResponse` protocol buffer definition, which can include:
- `thought`: Intermediate "thinking" output from the LLM
- `message`: The final response to the user's query

Sources: [reverse-engineering-assistant/reverse_engineering_assistant/chat_client.py:25-26](), [reverse-engineering-assistant/reverse_engineering_assistant/chat_client.py:253-266]()

## User Interface

`reva-chat` provides a simple yet effective command-line interface using the `prompt_toolkit` and `rich` libraries.

### Input Processing

The client uses `prompt_toolkit` to handle user input, providing features like:
- Command history with persistence across sessions
- Line editing capabilities
- Support for keyboard shortcuts

### Output Formatting

Responses from the server are formatted using the `rich` library, which enables:
- Markdown rendering for structured content
- Visual differentiation between "thinking" steps and final responses
- Status indicators with rotating "thinking" emojis during processing

Sources: [reverse-engineering-assistant/reverse_engineering_assistant/chat_client.py:218-231](), [reverse-engineering-assistant/reverse_engineering_assistant/chat_client.py:269-283](), [reverse-engineering-assistant/reverse_engineering_assistant/chat_client.py:59-73]()

## Interactive Chat Session Flow

```mermaid
sequenceDiagram
    participant User
    participant Chat as "reva-chat"
    participant Server as "reva-server"
    participant LLM as "Language Model"
    
    User->>Chat: Enter query
    Chat->>Chat: Generate unique chat ID if new session
    Chat->>Server: Send RevaChatMessage with query and LLM config
    
    Server->>LLM: Process query
    
    loop During processing
        LLM-->>Server: Generate intermediate thought
        Server-->>Chat: Stream thought in RevaChatMessageResponse
        Chat-->>User: Display thought with thinking emoji
    end
    
    LLM-->>Server: Generate final response
    Server-->>Chat: Stream final message in RevaChatMessageResponse
    Chat-->>User: Display formatted response
```

Sources: [reverse-engineering-assistant/reverse_engineering_assistant/chat_client.py:246-285]()

## LLM Provider Integration

`reva-chat` supports multiple language model providers, allowing users to choose the one that best fits their needs.

### Provider Configuration

The client currently supports two providers:

1. **OpenAI**
   - Configuration includes model name (default: `gpt-4o`) and API key
   - API key can be provided via command-line or environment variable

2. **Ollama**
   - Configuration includes model name (default: `llama3`) and server URL
   - Default URL is `http://127.0.0.1:11434`

The provider configuration is embedded in the `RevaChatMessage` sent to the server, allowing the server to communicate with the appropriate LLM.

Sources: [reverse-engineering-assistant/reverse_engineering_assistant/chat_client.py:152-160](), [reverse-engineering-assistant/reverse_engineering_assistant/chat_client.py:258-266]()

## Error Handling and Logging

`reva-chat` includes robust error handling and logging mechanisms to help diagnose issues.

### Logging

Logs are written to an OS-appropriate temporary directory:
- Windows: `%TEMP%\reva-chat.log`
- Unix/Linux/macOS: `/tmp/reva-chat.log`

Debug logging can be enabled with the `--debug` flag, which increases verbosity and outputs logs to stdout.

Sources: [reverse-engineering-assistant/reverse_engineering_assistant/chat_client.py:37-45](), [reverse-engineering-assistant/reverse_engineering_assistant/chat_client.py:148-150]()

### Crash Handling

In case of errors, the client can generate crash dumps to help diagnose issues. Crash dumps include information about the exception, traceback, and assistant details and are saved to a location accessible to the user.

Sources: [reverse-engineering-assistant/reverse_engineering_assistant/crash_dump.py:13-112]()

## Summary

The `reva-chat` component provides a streamlined user interface for interacting with the Reverse Engineering Assistant. Its key features include:

1. **Extension Discovery** - Automatically finds and connects to running Ghidra instances with the ReVa extension
2. **Provider Flexibility** - Supports both OpenAI and Ollama as LLM providers
3. **Real-time Responses** - Uses bidirectional streaming for immediate feedback
4. **Formatted Output** - Renders Markdown responses for improved readability
5. **Session Persistence** - Maintains chat history per project

For information about the server component that `reva-chat` connects to, see [reva-server](#5). For details on the UI and interaction patterns, see [UI and Interaction](#6.1).

---

