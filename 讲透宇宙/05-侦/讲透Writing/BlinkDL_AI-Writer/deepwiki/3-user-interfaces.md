<!-- source: DeepWiki mcp.deepwiki.com · repo BlinkDL/AI-Writer · page 3 User Interfaces · fetched 2026-11-12 -->

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- LICENSE
- README.md
- model/wangwen-2022-02-15.json
- run.py
- server.bat
- server.py
- src/model.py
- web-client/index.html
- web-client/index.js

</details>



This document describes the user interfaces available in the AI-Writer system, explaining how users can interact with the RWKV-based text generation model through different interfaces. For details on the underlying RWKV model architecture, see [RWKV Model](#2.1). For information about how text is actually generated, see the [Text Generation Pipeline](#2.2).

The AI-Writer system provides two main user interfaces:
1. Command Line Interface (CLI)
2. Web Interface (local server and browser-based client)

## Interface Architecture Overview

The following diagram shows the high-level architecture of the available user interfaces and how they connect to the AI-Writer core components.

```mermaid
flowchart TD
    User(["User"])
    
    subgraph "User Interfaces"
        CLI["Command Line Interface\n(run.py)"]
        WebServer["Web Server\n(server.py)"]
        WebClient["Web Client\n(web-client/index.html)"]
        
        WebServer <--"WebSocket\nPort 8266"--> WebClient
    end
    
    subgraph "Core Components"
        RWKV["RWKV Language Model\n(src/model.py)"]
        Utils["Sampling Utilities\n(src/utils.py)"]
        Vocab["Vocabulary Files\n(.json)"]
        Weights["Model Weights\n(.pth/.onnx)"]
    end
    
    User --> CLI
    User --> WebClient
    CLI --> RWKV
    WebServer --> RWKV
    RWKV --> Utils
    RWKV --> Vocab
    RWKV --> Weights
```

Sources: [run.py:1-168](), [server.py:1-298](), [web-client/index.html:1-84](), [src/model.py:1-168]()

## Command Line Interface

The Command Line Interface is implemented in `run.py` and provides a straightforward way to interact with the AI-Writer model from a terminal. It loads the model, processes user input, and generates text continuations directly in the console.

### CLI Execution and Configuration

The CLI can be launched by running `python run.py` or by double-clicking the included `run.bat` file on Windows systems. The main configuration parameters are set directly in the `run.py` file:

```mermaid
flowchart TD
    Run["run.py"]
    
    subgraph "Configuration Parameters"
        Device["RUN_DEVICE\n(gpu/dml/cpu)"]
        Model["MODEL_NAME\n(Path to model file)"]
        Vocab["WORD_NAME\n(Path to vocabulary file)"]
        RunCount["NUM_OF_RUNS\n(Number of generation runs)"]
        Length["LENGTH_OF_EACH\n(Characters per generation)"]
        TopP["top_p/top_p_newline\n(Sampling parameters)"]
        Context["context\n(Initial text prompt)"]
    end
    
    Run --> Device
    Run --> Model
    Run --> Vocab
    Run --> RunCount
    Run --> Length
    Run --> TopP
    Run --> Context
```

Sources: [run.py:28-46]()

### CLI Execution Flow

The CLI follows a sequential process flow from initialization to text generation:

```mermaid
sequenceDiagram
    participant User
    participant run.py
    participant Model as "RWKV Model"
    participant Utils as "Sampling Utilities"
    
    User->>run.py: Launch with python run.py
    run.py->>run.py: Load configuration parameters
    run.py->>Model: Initialize model with parameters
    run.py->>run.py: Process initial context
    
    loop For each generation run
        Note over run.py,Model: Generation loop
        run.py->>Model: Forward pass with context
        Model->>run.py: Return logits (token probabilities)
        run.py->>Utils: Sample next token using top_p
        Utils->>run.py: Return sampled token
        run.py->>run.py: Append token to generated text
        run.py->>User: Display current generated text
    end
```

Sources: [run.py:117-159]()

### CLI User Input and Output

The CLI interface takes the initial context (prompt) from the `context` variable defined in the script. Users need to edit the script directly to change this prompt before running. The output is displayed in the terminal, showing the original context followed by the generated text:

Table: CLI Configuration Parameters

| Parameter | Purpose | Default Value | Location |
|-----------|---------|---------------|----------|
| `RUN_DEVICE` | Hardware to use (gpu/dml/cpu) | 'gpu' | [run.py:28]() |
| `MODEL_NAME` | Path to the model file | 'model/wangwen-2022-02-15' | [run.py:30]() |
| `WORD_NAME` | Path to the vocabulary file | 'model/wangwen-2022-02-15' | [run.py:31]() |
| `NUM_OF_RUNS` | Number of generation runs | 999 | [run.py:33]() |
| `LENGTH_OF_EACH` | Characters to generate per run | 512 | [run.py:34]() |
| `top_p` | Sampling diversity parameter | 0.75 | [run.py:36]() |
| `top_p_newline` | Sampling parameter for newlines | 0.9 | [run.py:37]() |
| `context` | Initial prompt text | "这是一颗" | [run.py:44]() |

Sources: [run.py:28-46](), [run.py:116-159]()

## Web Interface

The web interface consists of two main components: a WebSocket server (`server.py`) and a browser-based client (`web-client/index.html` with `index.js`). This interface provides a more user-friendly way to interact with the AI-Writer model through a graphical interface.

### Web Interface Architecture

```mermaid
flowchart TD
    User["User"]
    
    subgraph "Web Interface Components"
        WebClient["Web Client\n(index.html + index.js)"]
        WebSocketClient["WebSocket Client\n(index.js)"]
        
        subgraph "Server (server.py)"
            SocketWorker["SocketWorker\nWebSocket handler"]
            NeuralWorker["NeuralWorker\nText generation"]
            QueueX["queueX\nOutput queue"]
            QueueZ["queueZ\nInput queue"]
        end
        
        RWKV["RWKV Model\n(model.py)"]
    end
    
    User -->|"Interacts with"| WebClient
    WebClient -->|"Sends text via"| WebSocketClient
    WebSocketClient -->|"WebSocket connection\nws://127.0.0.1:8266"| SocketWorker
    SocketWorker -->|"Puts input in"| QueueZ
    QueueZ -->|"Gets input from"| NeuralWorker
    NeuralWorker -->|"Uses"| RWKV
    NeuralWorker -->|"Puts output in"| QueueX
    QueueX -->|"Gets output from"| SocketWorker
    SocketWorker -->|"Sends generated text to"| WebSocketClient
    WebSocketClient -->|"Updates"| WebClient
```

Sources: [server.py:40-67](), [server.py:69-157](), [server.py:159-290](), [web-client/index.js:24-60]()

### Web Server Implementation

The server component is implemented in `server.py` and uses a multi-process architecture to handle both web communication and AI text generation:

1. **Main Process**: Initializes and manages worker processes
2. **SocketWorker**: Handles WebSocket connections with the web client
3. **NeuralWorker**: Performs text generation using the RWKV model

The processes communicate through two queues:
- `queueZ`: Passes input text from SocketWorker to NeuralWorker
- `queueX`: Passes generated text from NeuralWorker back to SocketWorker

```mermaid
sequenceDiagram
    participant C as "Web Client"
    participant SW as "SocketWorker"
    participant QZ as "queueZ"
    participant NW as "NeuralWorker"
    participant M as "RWKV Model"
    participant QX as "queueX"
    
    C->>SW: Connect to WebSocket
    SW->>C: Send client ID
    
    C->>SW: Send text input
    SW->>QZ: Put (client_id, text)
    QZ->>NW: Get (client_id, text)
    NW->>M: Process text
    M->>NW: Return generated text
    NW->>QX: Put (client_id, generated_text)
    QX->>SW: Get (client_id, generated_text)
    SW->>C: Send generated text
```

Sources: [server.py:40-67](), [server.py:69-157](), [server.py:159-290]()

### Web Client Implementation

The web client is a simple HTML interface with JavaScript for interaction:

```mermaid
flowchart TD
    index.html["index.html\nUser Interface"]
    textArea["textArea\nInput/Output field"]
    writeBtn["writeBtn\nContinue writing button"]
    rewriteBtn["rewriteBtn\nRewrite button"]
    
    index.js["index.js\nClient Logic"]
    connect["connect()\nEstablish WebSocket"]
    sendText["sendText()\nSend text to server"]
    rewriteText["rewriteText()\nRewrite text"]
    wsHandlers["WebSocket Event Handlers"]
    
    index.html -->|"Defines UI elements"| textArea
    index.html -->|"Defines UI elements"| writeBtn
    index.html -->|"Defines UI elements"| rewriteBtn
    index.html -->|"Loads"| index.js
    
    writeBtn -->|"Calls"| sendText
    rewriteBtn -->|"Calls"| rewriteText
    
    index.js -->|"Implements"| connect
    index.js -->|"Implements"| sendText
    index.js -->|"Implements"| rewriteText
    index.js -->|"Implements"| wsHandlers
```

Sources: [web-client/index.html:1-84](), [web-client/index.js:1-104]()

The web client offers the following functionality:
- Text input area for entering the initial prompt
- "续写" (Continue writing) button to generate text based on the current content
- "换个写法" (Change writing style) button to regenerate text from the last known point
- Keyboard shortcuts: Alt+Q for generation and Alt+E for regeneration
- Local storage of text to persist between browser sessions

Table: Web Interface Configuration Parameters

| Parameter | Purpose | Default Value | Location |
|-----------|---------|---------------|----------|
| `PORT_NUM` | WebSocket server port | 8266 | [server.py:11]() |
| `_DEBUG_LEVEL_` | Debugging verbosity (0-2) | 2 | [server.py:10]() |
| `RUN_DEVICE` | Hardware to use (gpu/dml/cpu) | 'gpu' | [server.py:20]() |
| `MODEL_NAME` | Path to model file | 'model/wangwen-2022-02-15' | [server.py:22]() |
| `WORD_NAME` | Path to vocabulary file | 'model/wangwen-2022-02-15' | [server.py:23]() |
| `LENGTH_OF_EACH` | Characters to generate per request | 20 | [server.py:28]() |
| `top_p` | Sampling diversity parameter | 0.75 | [server.py:25]() |
| `top_p_newline` | Sampling parameter for newlines | 0.9 | [server.py:26]() |

Sources: [server.py:10-28]()

## User Interface Comparison

This table compares the key features of both user interfaces:

| Feature | Command Line Interface | Web Interface |
|---------|------------------------|--------------|
| Implementation | `run.py` | `server.py` + `web-client/` |
| User experience | Text-based console | Graphical browser interface |
| Input method | Edit script variables | Interactive text area |
| Generation length | 512 characters (default) | 20 characters (default) |
| Interactive editing | Limited (requires script editing) | Full (edit in browser) |
| Persistence | None | Browser local storage |
| Keyboard shortcuts | None | Alt+Q (generate), Alt+E (regenerate) |
| Multi-user support | No | Yes (via WebSocket) |

Sources: [run.py:33-34](), [server.py:28](), [web-client/index.js:61-104]()

## Usage Guidelines

### Command Line Interface Usage

1. Edit `run.py` to set your desired parameters and initial context
2. Run `python run.py` or double-click `run.bat` on Windows
3. View the generated text in the console output

### Web Interface Usage

1. Start the server by running `python server.py` or double-click `server.bat` on Windows
2. Open `web-client/index.html` in a web browser
3. Enter your initial text in the text area
4. Click "续写" (Continue writing) or press Alt+Q to generate text
5. To regenerate from the last known point, click "换个写法" (Change writing style) or press Alt+E
6. Your text is automatically saved in browser local storage

Note: The web interface warns users to frequently back up their content, as there's no server-side persistence of the generated text.

Sources: [README.md:18-29](), [web-client/index.html:65-76]()

---

