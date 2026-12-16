<!-- source: DeepWiki mcp.deepwiki.com · repo cyberkaida/reverse-engineering-assistant · page 5 reva-server · fetched 2026-11-16 -->

# reva-server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [reverse-engineering-assistant/pyproject.toml](reverse-engineering-assistant/pyproject.toml)
- [reverse-engineering-assistant/reverse_engineering_assistant/assistant_api_server.py](reverse-engineering-assistant/reverse_engineering_assistant/assistant_api_server.py)
- [reverse-engineering-assistant/reverse_engineering_assistant/crash_dump.py](reverse-engineering-assistant/reverse_engineering_assistant/crash_dump.py)

</details>



The `reva-server` is a critical component in the Reverse Engineering Assistant (ReVa) architecture that serves as the bridge between the AI capabilities (Language Models) and the Ghidra reverse engineering platform. This server handles the communication infrastructure, manages tools that interface with Ghidra, and coordinates AI inference requests.

For information about the core AI assistant implementation, see [ReverseEngineeringAssistant Core](#3). For details about the Ghidra plugin that connects to this server, see [Ghidra Integration](#4).

## 1. Purpose and Responsibilities

The `reva-server` component has several key responsibilities:

- Establish and maintain bidirectional gRPC communication with the Ghidra extension
- Host the AI inference capabilities by integrating with language models (OpenAI or Ollama)
- Expose reverse engineering tools to the AI assistant via a standardized API
- Process chat requests and coordinate the execution of reverse engineering actions
- Manage heartbeat connections to ensure the system remains operational

Sources: [reverse-engineering-assistant/pyproject.toml:37-39](), [reverse-engineering-assistant/reverse_engineering_assistant/assistant_api_server.py:3-6]()

## 2. Architecture Overview

```mermaid
graph TD
    subgraph "Ghidra Process"
        GhidraExt["Ghidra Extension"]
    end

    subgraph "reva-server"
        GRPC["gRPC Server"]
        REA["ReverseEngineeringAssistant"]
        RETools["Reverse Engineering Tools"]
        LLMIntegration["LLM Integration"]
    end

    subgraph "LLM Providers"
        OpenAI["OpenAI"]
        Ollama["Ollama"]
    end

    GhidraExt <--> |"gRPC Bidirectional"| GRPC
    GRPC --> REA
    REA --> RETools
    RETools --> GRPC
    REA --> LLMIntegration
    LLMIntegration --> OpenAI
    LLMIntegration --> Ollama
```

The `reva-server` connects to the Ghidra extension via gRPC and uses either OpenAI or Ollama for language model capabilities. The server is started by the Ghidra extension and runs as a separate process, communicating back to Ghidra to execute reverse engineering actions.

Sources: [reverse-engineering-assistant/reverse_engineering_assistant/assistant_api_server.py:3-6](), [reverse-engineering-assistant/reverse_engineering_assistant/assistant_api_server.py:140-151]()

## 3. Server Initialization and Configuration

When initialized, `reva-server`:

1. Parses command-line arguments to determine configuration
2. Sets up logging to a temporary file location
3. Initializes the chosen language model (OpenAI or Ollama)
4. Creates a gRPC server and registers service handlers
5. Connects to the Ghidra extension via gRPC
6. Performs a handshake to establish bidirectional communication
7. Starts a heartbeat thread to maintain the connection

```mermaid
sequenceDiagram
    participant GhidraExt as "Ghidra Extension"
    participant Server as "reva-server"
    participant LLM as "Language Model"
    
    GhidraExt->>Server: Start process with args
    Server->>Server: Parse arguments
    Server->>Server: Configure logging
    Server->>LLM: Initialize LLM (OpenAI/Ollama)
    Server->>Server: Create gRPC server
    Server->>Server: Register service handlers
    Server->>GhidraExt: Connect to extension
    Server->>GhidraExt: Send handshake
    GhidraExt-->>Server: Accept handshake
    Server->>Server: Start heartbeat thread
    Note right of Server: Server now running
```

Configuration is provided via command-line arguments, including:

- Connection parameters (host/port for both server and extension)
- LLM provider selection (OpenAI or Ollama)
- Model-specific parameters (API keys, URLs, model names)

Sources: [reverse-engineering-assistant/reverse_engineering_assistant/assistant_api_server.py:114-159](), [reverse-engineering-assistant/reverse_engineering_assistant/assistant_api_server.py:72-112]()

## 4. gRPC Communication

The server uses gRPC for all communication with the Ghidra extension. The protocol definitions are generated from Protocol Buffer files during the build process.

### 4.1 Protocol Generation

The Makefile in the project handles the generation of gRPC Python code from Protocol Buffer definitions:

```mermaid
graph LR
    Proto[".proto files"] -->|"protoc compiler"| PythonCode["Generated Python Code"]
    PythonCode -->|"imported by"| ServerCode["reva-server code"]
```

Sources: [Makefile:34-42]()

### 4.2 Service Registration

The `reva-server` registers several gRPC services to handle different aspects of the communication:

- **RevaChat**: Handles chat interactions with the AI assistant
- **RevaHeartbeat**: Maintains connection liveness
- **RevaHandshake**: Establishes initial connection

Additional services are registered for specific reverse engineering functions like decompilation, symbol management, etc.

Sources: [reverse-engineering-assistant/reverse_engineering_assistant/assistant_api_server.py:82](), [reverse-engineering-assistant/reverse_engineering_assistant/assistant_api_server.py:23-25]()

## 5. Connection Management

### 5.1 Handshake Process

The handshake process establishes bidirectional communication between the server and the Ghidra extension:

```mermaid
graph TD
    subgraph "Handshake Process"
        Server["reva-server"] -->|"1. Connect to"| Extension["Ghidra Extension"]
        Server -->|"2. Send handshake with own host:port"| Extension
        Extension -->|"3. Connect back to"| Server
        Server -->|"4. Communication established"| Extension
    end
```

The server first connects to the Ghidra extension at the specified host and port. Then it sends a handshake message containing its own host and port. This allows the Ghidra extension to connect back to the server, establishing a bidirectional communication channel.

Sources: [reverse-engineering-assistant/reverse_engineering_assistant/assistant_api_server.py:89-102]()

### 5.2 Heartbeat Mechanism

To maintain the connection and detect when the Ghidra extension is closed:

1. The server starts a thread that periodically sends heartbeat messages
2. If a heartbeat fails (e.g., the extension is closed), the server shuts down gracefully
3. This thread runs every 30 seconds for the lifetime of the server

```mermaid
sequenceDiagram
    participant Server as "reva-server"
    participant Extension as "Ghidra Extension"
    
    loop Every 30 seconds
        Server->>Extension: HeartbeatRequest()
        alt Successful response
            Extension-->>Server: HeartbeatResponse()
        else Extension closed/crashed
            Note over Server,Extension: Connection fails
            Server->>Server: Stop server
        end
    end
```

Sources: [reverse-engineering-assistant/reverse_engineering_assistant/assistant_api_server.py:63-70](), [reverse-engineering-assistant/reverse_engineering_assistant/assistant_api_server.py:104-106]()

## 6. LLM Integration

The `reva-server` can be configured to use different LLM providers:

### 6.1 OpenAI Integration

When using OpenAI, the server requires:
- OpenAI API key
- Model name (e.g., "gpt-4")

### 6.2 Ollama Integration

For local Ollama deployment, the server requires:
- Ollama server URL (default: http://127.0.0.1:11434)
- Model name (default: "llama3")

The appropriate language model is instantiated based on command-line arguments and passed to the server's services.

```mermaid
graph TD
    CLI["Command-line Arguments"] --> Provider["Provider Selection"]
    Provider -->|"openai"| OpenAIConfig["OpenAI Configuration"]
    Provider -->|"ollama"| OllamaConfig["Ollama Configuration"]
    
    OpenAIConfig --> |"get_llm_openai()"| LLM["Language Model"]
    OllamaConfig --> |"get_llm_ollama()"| LLM
    
    LLM --> Server["reva-server"]
```

Sources: [reverse-engineering-assistant/reverse_engineering_assistant/assistant_api_server.py:121-151]()

## 7. Error Handling

The `reva-server` includes a robust error handling system that generates detailed crash dumps when unexpected errors occur. These dumps include:

- Exception information
- Stack trace
- Assistant state (if available)
- LLM-generated analysis of the error

Crash dumps are saved to either the project-specific directory or a generic location (`~/.cache/reverse-engineering-assistant/crash`).

Sources: [reverse-engineering-assistant/reverse_engineering_assistant/crash_dump.py:13-112]()

## 8. Command-Line Interface

The `reva-server` can be started directly through the command line using the entry point defined in `pyproject.toml`. A typical command might look like:

```
reva-server --connect-host localhost --connect-port 8080 --provider openai --openai-model gpt-4 --openai-api-key YOUR_API_KEY
```

For Ollama:

```
reva-server --connect-host localhost --connect-port 8080 --provider ollama --ollama-model llama3 --ollama-server-url http://localhost:11434
```

Sources: [reverse-engineering-assistant/pyproject.toml:37-39](), [reverse-engineering-assistant/reverse_engineering_assistant/assistant_api_server.py:114-159]()

## 9. Summary

The `reva-server` is the crucial bridge component in the ReVa system architecture. It connects the AI capabilities provided by language models to the Ghidra reverse engineering platform, enabling AI-assisted reverse engineering. The server manages gRPC communication, integrates with language models, and coordinates the execution of reverse engineering tools based on AI-generated plans.

For more information on the gRPC services provided by the server, see [gRPC Services](#5.1).

---

