<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen-Agent · page 7 Getting Started & Usage · fetched 2026-11-13 -->

# Getting Started & Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [qwen_agent/__init__.py](qwen_agent/__init__.py)
- [qwen_agent/utils/output_beautify.py](qwen_agent/utils/output_beautify.py)

</details>



This page provides comprehensive instructions for installing Qwen-Agent, configuring model services, and creating your first agent applications. It covers the essential steps to get started with the framework, from installation to running basic examples.

For detailed information about specific subsystems, see:
- Agent architecture and implementations: [Agent System](#2)
- LLM backend configuration: [LLM Integration](#3)
- Tool development and usage: [Tool System](#4)
- Server deployment: [Server & Web UI](#6)

---

## Installation Options

Qwen-Agent can be installed from PyPI or from source, with optional dependency groups for specific features.

### PyPI Installation (Recommended)

Install the stable version with all optional features:

```bash
pip install -U "qwen-agent[gui,rag,code_interpreter,mcp]"
```

Or install minimal requirements only:

```bash
pip install -U qwen-agent
```

### Source Installation (Development)

For the latest development version:

```bash
git clone https://github.com/QwenLM/Qwen-Agent.git
cd Qwen-Agent
pip install -e "./"[gui,rag,code_interpreter,mcp]"
```

### Dependency Groups

The optional dependency groups provide specific capabilities:

| Group | Purpose | Key Components |
|-------|---------|----------------|
| `[gui]` | Gradio-based web interface | `gradio>=5.0.0`, requires Python 3.10+ |
| `[rag]` | RAG and document processing | PDF/DOCX parsers, vector search |
| `[code_interpreter]` | Sandboxed code execution | Docker integration for Python kernel |
| `[mcp]` | Model Context Protocol support | MCP client for external tool servers |

**Installation Decision Flow**

```mermaid
flowchart TD
    Start["User needs Qwen-Agent"]
    InstallChoice{"Installation<br/>method?"}
    DepChoice{"Which features<br/>needed?"}
    
    Start --> InstallChoice
    
    InstallChoice -->|"Stable version"| PyPI["pip install -U qwen-agent"]
    InstallChoice -->|"Latest dev"| Source["git clone + pip install -e"]
    
    PyPI --> DepChoice
    Source --> DepChoice
    
    DepChoice -->|"All features"| AllDeps["pip install 'qwen-agent[gui,rag,code_interpreter,mcp]'"]
    DepChoice -->|"Minimal"| MinDeps["pip install qwen-agent"]
    DepChoice -->|"Custom"| CustomDeps["pip install 'qwen-agent[gui,rag]'"]
    
    AllDeps --> Verify["Import qwen_agent<br/>Check version"]
    MinDeps --> Verify
    CustomDeps --> Verify
    
    Verify --> CheckDocker{"Using<br/>code_interpreter?"}
    CheckDocker -->|"Yes"| InstallDocker["Install Docker Desktop<br/>Start Docker daemon"]
    CheckDocker -->|"No"| Ready["Ready to use"]
    InstallDocker --> Ready
```

Sources: [README.md:50-69](), [README_CN.md:47-66]()

---

## Model Service Setup

Qwen-Agent requires an LLM backend. You have three deployment options:

### Option 1: DashScope (Cloud Service)

Use Alibaba Cloud's hosted model service with no local deployment required.

**Configuration Steps:**

1. Set your API key as an environment variable:
```bash
export DASHSCOPE_API_KEY='your_api_key_here'
```

2. Configure in Python:
```python
llm_cfg = {
    'model': 'qwen-max-latest',  # or 'qwen-plus', 'qwen-turbo'
    'model_type': 'qwen_dashscope',
    # 'api_key': 'your_key',  # Optional if DASHSCOPE_API_KEY is set
}
```

### Option 2: OpenAI-Compatible API (Self-Hosted)

Deploy your own model service using vLLM or Ollama.

**vLLM Deployment (High-Throughput GPU):**

```bash
# Start vLLM server
vllm serve Qwen/Qwen2.5-7B-Instruct --port 8000

# For Qwen3/QwQ: Do NOT add --enable-auto-tool-choice or --tool-call-parser
# For Qwen3-Coder: Add both flags for native tool parsing
```

**Ollama Deployment (Local CPU+GPU):**

```bash
# Start Ollama with Qwen model
ollama run qwen2.5:7b
```

**Configuration:**

```python
llm_cfg = {
    'model': 'Qwen2.5-7B-Instruct',
    'model_server': 'http://localhost:8000/v1',  # base_url
    'api_key': 'EMPTY',  # Required but can be any string
}
```

### Option 3: Local Inference

Use OpenVINO or Transformers for local model execution.

```python
llm_cfg = {
    'model': 'Qwen2.5-7B-Instruct',
    'model_type': 'openvino',  # or 'transformers'
    'ov_model_dir': '/path/to/model',  # For OpenVINO
}
```

**Model Service Architecture**

```mermaid
graph TB
    UserCode["User Application Code"]
    
    subgraph "LLM Backend Selection"
        BaseChatModel["BaseChatModel<br/>(qwen_agent.llm)"]
        
        DashScope["QwenChatAtDS<br/>model_type='qwen_dashscope'"]
        OpenAICompat["TextChatAtOAI<br/>model_type='openai'"]
        OpenVINO["model_type='openvino'"]
        Transformers["model_type='transformers'"]
    end
    
    subgraph "External Services"
        DashScopeAPI["DashScope API<br/>DASHSCOPE_API_KEY"]
        vLLM["vLLM Server<br/>:8000/v1"]
        Ollama["Ollama Server<br/>:11434"]
        LocalModel["Local Model Files<br/>.ov or HF cache"]
    end
    
    UserCode -->|"llm_cfg dict"| BaseChatModel
    
    BaseChatModel --> DashScope
    BaseChatModel --> OpenAICompat
    BaseChatModel --> OpenVINO
    BaseChatModel --> Transformers
    
    DashScope -->|"API requests"| DashScopeAPI
    OpenAICompat -->|"model_server param"| vLLM
    OpenAICompat -->|"model_server param"| Ollama
    OpenVINO -->|"ov_model_dir param"| LocalModel
    Transformers -->|"model_dir param"| LocalModel
```

Sources: [README.md:71-84](), [README_CN.md:69-79](), [README.md:242-276]()

---

## Basic Agent Creation

### Minimal Example: Simple Chat

Create a basic conversational agent:

```python
from qwen_agent.agents import Assistant

# Configure LLM
llm_cfg = {
    'model': 'qwen-max-latest',
    'model_type': 'qwen_dashscope',
}

# Create agent
bot = Assistant(llm=llm_cfg)

# Run conversation
messages = [{'role': 'user', 'content': 'Hello!'}]
for response in bot.run(messages=messages):
    print(response)
```

### Example with Custom Tool

Add a custom tool by inheriting from `BaseTool`:

```python
from qwen_agent.tools.base import BaseTool, register_tool
import json5

@register_tool('my_image_gen')
class MyImageGen(BaseTool):
    description = 'AI painting service, input text, return image URL.'
    parameters = [{
        'name': 'prompt',
        'type': 'string',
        'description': 'Detailed image description in English',
        'required': True
    }]
    
    def call(self, params: str, **kwargs) -> str:
        prompt = json5.loads(params)['prompt']
        # Your implementation here
        return json5.dumps({'image_url': 'http://...'})
```

### Example with Files and Built-in Tools

Create an agent that can read PDF files and execute code:

```python
from qwen_agent.agents import Assistant

llm_cfg = {
    'model': 'qwen-max-latest',
    'model_type': 'qwen_dashscope',
}

bot = Assistant(
    llm=llm_cfg,
    system_message='You are a helpful assistant.',
    function_list=['my_image_gen', 'code_interpreter'],
    files=['./document.pdf']
)

messages = [{'role': 'user', 'content': 'Summarize the PDF'}]
for response in bot.run(messages=messages):
    print(response)
```

**Agent Creation and Execution Flow**

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Assistant as "Assistant<br/>(qwen_agent.agents)"
    participant Registry as "TOOL_REGISTRY<br/>(qwen_agent.tools.base)"
    participant Memory as "Memory Component"
    participant LLM as "BaseChatModel"
    participant Tool as "Tool Instance"
    
    User->>Assistant: "Assistant(llm=llm_cfg, function_list=['tool1'], files=['doc.pdf'])"
    Assistant->>Registry: "Get tools by name"
    Registry-->>Assistant: "Tool instances"
    Assistant->>Memory: "process files=['doc.pdf']"
    Memory-->>Assistant: "RAG knowledge base ready"
    
    User->>Assistant: "bot.run(messages)"
    loop "Iterative execution"
        Assistant->>LLM: "_call_llm(messages, functions)"
        LLM-->>Assistant: "Response with tool_calls"
        Assistant->>Assistant: "_detect_tool(response)"
        Assistant->>Tool: "call(params)"
        Tool-->>Assistant: "Result"
        Assistant->>Assistant: "Append FUNCTION message"
    end
    Assistant-->>User: "yield response messages"
```

Sources: [README.md:85-171](), [README_CN.md:81-166]()

---

## Configuration Parameters

### LLM Configuration (`llm_cfg`)

The `llm_cfg` dictionary controls model selection and behavior:

```python
llm_cfg = {
    # Model identification
    'model': 'qwen-max-latest',           # Model name
    'model_type': 'qwen_dashscope',       # Backend type
    'api_key': 'YOUR_API_KEY',            # Authentication
    
    # For OpenAI-compatible services
    'model_server': 'http://localhost:8000/v1',  # API base URL
    
    # Generation parameters
    'generate_cfg': {
        'top_p': 0.8,                     # Sampling parameter
        'temperature': 0.7,               # Randomness control
        'max_input_tokens': 58000,        # Context window limit
        
        # Tool calling behavior
        'fncall_prompt_type': 'nous',     # Template: 'nous' or 'qwen'
        'thought_in_content': False,      # Reasoning in content vs separate
        'use_raw_api': False,             # Use native API tool parsing
        
        # Model-specific features
        'enable_thinking': True,          # For reasoning models
    }
}
```

### Agent Configuration Parameters

```python
from qwen_agent.agents import Assistant

agent = Assistant(
    llm=llm_cfg,                          # LLM configuration dict
    
    system_message='You are...',          # System prompt
    
    function_list=[                       # Tools to enable
        'code_interpreter',               # Built-in: code execution
        'my_custom_tool',                 # Custom registered tool
    ],
    
    files=['doc.pdf', 'data.xlsx'],       # Files for RAG
    
    name='MyAssistant',                   # Agent identifier
    description='Does X',                 # For multi-agent scenarios
)
```

### Message Format

Messages follow the standard chat format:

```python
messages = [
    {
        'role': 'system',                 # or 'user', 'assistant', 'function'
        'content': 'You are a helpful assistant.'
    },
    {
        'role': 'user',
        'content': 'What is 2+2?'
    },
    {
        'role': 'assistant',
        'content': '4',
        'reasoning_content': 'I need to add...',  # Optional reasoning
        'function_call': {                # Optional tool call
            'name': 'calculator',
            'arguments': '{"expr": "2+2"}'
        }
    },
    {
        'role': 'function',
        'name': 'calculator',
        'content': '4'
    }
]
```

**Configuration Structure**

```mermaid
graph TD
    UserConfig["User Configuration"]
    
    subgraph "llm_cfg Dictionary"
        ModelID["model: str<br/>e.g. 'qwen-max-latest'"]
        ModelType["model_type: str<br/>'qwen_dashscope'|'openai'|'openvino'"]
        Auth["api_key: str<br/>DASHSCOPE_API_KEY"]
        Server["model_server: str<br/>Optional for OpenAI API"]
        
        subgraph "generate_cfg"
            Sampling["top_p, temperature"]
            Limits["max_input_tokens"]
            ToolConfig["fncall_prompt_type<br/>thought_in_content<br/>use_raw_api"]
            ModelFeatures["enable_thinking, etc."]
        end
    end
    
    subgraph "Agent Parameters"
        LLMCfg["llm: dict"]
        SysMsg["system_message: str"]
        FnList["function_list: List[str]"]
        Files["files: List[str]"]
    end
    
    UserConfig --> ModelID
    UserConfig --> ModelType
    UserConfig --> Auth
    UserConfig --> Server
    UserConfig --> Sampling
    UserConfig --> Limits
    UserConfig --> ToolConfig
    
    UserConfig --> LLMCfg
    UserConfig --> SysMsg
    UserConfig --> FnList
    UserConfig --> Files
    
    LLMCfg -.references.-> llm_cfg
```

Sources: [README.md:242-276](), [README_CN.md:234-269]()

---

## Running Agents

### Console Interaction

Run an agent in a simple loop:

```python
from qwen_agent.agents import Assistant
from qwen_agent.utils.output_beautify import typewriter_print

bot = Assistant(llm={'model': 'qwen-max-latest', 'model_type': 'qwen_dashscope'})

messages = []
while True:
    query = input('User: ')
    messages.append({'role': 'user', 'content': query})
    
    response = []
    response_text = ''
    for response in bot.run(messages=messages):
        # Streaming output with typewriter effect
        response_text = typewriter_print(response, response_text)
    
    # Update conversation history
    messages.extend(response)
```

### Web UI (Gradio)

Launch a web interface for your agent:

```python
from qwen_agent.gui import WebUI

bot = Assistant(llm=llm_cfg, function_list=['code_interpreter'])

# Start Gradio interface
WebUI(bot).run()
# Opens browser at http://127.0.0.1:7860
```

The `WebUI` class provides:
- File upload interface for RAG
- Chat history management
- Streaming response display
- Multi-tab interface (Editor, Chat, Pure Chat)

### Programmatic Usage

For integration into applications:

```python
# Single-turn interaction
response_messages = list(bot.run(messages=[
    {'role': 'user', 'content': 'Hello'}
]))

# Multi-turn with history management
conversation = []
for user_input in ['Hi', 'What is AI?', 'Tell me more']:
    conversation.append({'role': 'user', 'content': user_input})
    
    responses = list(bot.run(messages=conversation))
    conversation.extend(responses)
    
    # Extract final answer
    final_message = responses[-1]
    print(final_message['content'])
```

**Agent Execution Modes**

```mermaid
flowchart LR
    Agent["Agent Instance<br/>(Assistant/FnCallAgent/ReActChat)"]
    
    RunMethod["agent.run(messages)<br/>Generator[List[Message]]"]
    
    Console["Console Mode<br/>typewriter_print()"]
    WebUI["Web UI Mode<br/>WebUI(agent).run()"]
    Programmatic["API Integration<br/>list(agent.run())"]
    
    Agent --> RunMethod
    
    RunMethod -->|"for msg in bot.run()"| Console
    RunMethod -->|"WebUI class"| WebUI
    RunMethod -->|"list() or iterate"| Programmatic
    
    Console --> Output1["Streaming text output<br/>STDOUT"]
    WebUI --> Output2["Gradio interface<br/>:7860"]
    Programmatic --> Output3["Message list<br/>for processing"]
```

Sources: [README.md:156-171](), [README.md:176-182](), [qwen_agent/utils/output_beautify.py:28-49]()

---

## Code Interpreter Setup

The `code_interpreter` tool executes Python code in a sandboxed Docker container.

### Prerequisites

1. **Install Docker Desktop:**
   - Download from [https://docs.docker.com/desktop/](https://docs.docker.com/desktop/)
   - Start the Docker daemon

2. **Verify Docker is running:**
   ```bash
   docker ps
   ```

### Usage

Enable the tool in your agent:

```python
bot = Assistant(
    llm=llm_cfg,
    function_list=['code_interpreter'],  # Enable code execution
)

# The agent can now write and execute Python code
messages = [{'role': 'user', 'content': 'Calculate fibonacci(20)'}]
for response in bot.run(messages=messages):
    print(response)
```

### How It Works

1. Agent generates Python code based on user request
2. Code is sent to `CodeInterpreter` tool
3. Tool spawns Docker container with IPython kernel
4. Code executes in isolated environment
5. Results (text, images, errors) returned to agent
6. Agent incorporates results into response

### Security Notes

⚠️ The Docker container:
- Only mounts the specified `work_dir` directory
- Implements basic sandbox isolation
- Should be used with caution in production environments

Sources: [README.md:185-190](), [README_CN.md:181-183]()

---

## MCP (Model Context Protocol) Integration

MCP enables integration with external tool servers.

### Prerequisites

Install MCP dependencies:
```bash
pip install "qwen-agent[mcp]"

# Install runtime requirements
# Node.js (https://nodejs.org/)
# uv 0.4.18+ (for Python-based MCP servers)
brew install uv git sqlite3  # macOS
# or
winget install --id=astral-sh.uv -e  # Windows
```

### Configuration

Define MCP servers in a JSON configuration:

```python
mcp_config = {
    "mcpServers": {
        "memory": {
            "command": "npx",
            "args": ["-y", "@modelcontextprotocol/server-memory"]
        },
        "filesystem": {
            "command": "npx",
            "args": ["-y", "@modelcontextprotocol/server-filesystem", "/allowed/path"]
        },
        "sqlite": {
            "command": "uvx",
            "args": ["mcp-server-sqlite", "--db-path", "test.db"]
        }
    }
}
```

### Usage Example

```python
from qwen_agent.agents import Assistant

llm_cfg = {'model': 'qwen-max-latest', 'model_type': 'qwen_dashscope'}

bot = Assistant(
    llm=llm_cfg,
    function_list=['mcp_manager'],  # Enable MCP
    mcp_servers_config=mcp_config,
)

# MCP tools are automatically discovered and available
messages = [{'role': 'user', 'content': 'List files in /allowed/path'}]
for response in bot.run(messages=messages):
    print(response)
```

**MCP Architecture**

```mermaid
graph TB
    Agent["Agent<br/>function_list=['mcp_manager']"]
    
    MCPManager["MCPManager Tool<br/>(Singleton)"]
    
    subgraph "MCP Clients"
        Client1["MCPClient<br/>stdio transport"]
        Client2["MCPClient<br/>SSE transport"]
        Client3["MCPClient<br/>streamable-http"]
    end
    
    subgraph "External MCP Servers"
        Server1["@modelcontextprotocol/<br/>server-memory<br/>(npx)"]
        Server2["@modelcontextprotocol/<br/>server-filesystem<br/>(npx)"]
        Server3["mcp-server-sqlite<br/>(uvx)"]
    end
    
    Agent -->|"mcp_servers_config"| MCPManager
    
    MCPManager --> Client1
    MCPManager --> Client2
    MCPManager --> Client3
    
    Client1 -->|"stdio"| Server1
    Client2 -->|"HTTP SSE"| Server2
    Client3 -->|"HTTP streaming"| Server3
```

Sources: [README.md:192-234](), [README_CN.md:185-226]()

---

## Complete Example Walkthrough

Here's a complete example demonstrating agent creation, tool usage, and interaction:

```python
import pprint
import urllib.parse
import json5
from qwen_agent.agents import Assistant
from qwen_agent.tools.base import BaseTool, register_tool
from qwen_agent.utils.output_beautify import typewriter_print


# Step 1: Define custom tool
@register_tool('my_image_gen')
class MyImageGen(BaseTool):
    description = 'AI painting service, input text, return image URL.'
    parameters = [{
        'name': 'prompt',
        'type': 'string',
        'description': 'Detailed description of desired image content',
        'required': True
    }]

    def call(self, params: str, **kwargs) -> str:
        prompt = json5.loads(params)['prompt']
        prompt = urllib.parse.quote(prompt)
        return json5.dumps(
            {'image_url': f'https://image.pollinations.ai/prompt/{prompt}'},
            ensure_ascii=False)


# Step 2: Configure LLM
llm_cfg = {
    'model': 'qwen-max-latest',
    'model_type': 'qwen_dashscope',
    'generate_cfg': {
        'top_p': 0.8
    }
}

# Step 3: Create agent with tools and files
system_instruction = '''After receiving user request, you should:
- first draw an image and obtain the image url,
- then run code `request.get(image_url)` to download the image,
- and finally select an image operation from the given document to process it.
Please show the image using `plt.show()`.'''

tools = ['my_image_gen', 'code_interpreter']
files = ['./examples/resource/doc.pdf']

bot = Assistant(llm=llm_cfg,
                system_message=system_instruction,
                function_list=tools,
                files=files)

# Step 4: Run conversation
messages = []
while True:
    query = input('\nuser query: ')
    messages.append({'role': 'user', 'content': query})
    
    response = []
    response_plain_text = ''
    print('bot response:')
    for response in bot.run(messages=messages):
        # Streaming output with formatting
        response_plain_text = typewriter_print(response, response_plain_text)
    
    messages.extend(response)
```

**Example Execution Flow**

```mermaid
sequenceDiagram
    participant U as "User Input<br/>'draw a dog and rotate 90°'"
    participant A as "Assistant Agent"
    participant R as "TOOL_REGISTRY"
    participant M as "Memory<br/>(RAG)"
    participant L as "LLM"
    participant T1 as "my_image_gen"
    participant T2 as "code_interpreter"
    
    U->>A: "query + messages history"
    A->>R: "Get tools: ['my_image_gen', 'code_interpreter']"
    R-->>A: "Tool instances"
    A->>M: "Process files=['doc.pdf']"
    M-->>A: "PDF content chunks"
    
    A->>L: "Chat with system_message + knowledge + tools"
    L-->>A: "function_call: my_image_gen('a dog')"
    A->>T1: "call(prompt='a dog')"
    T1-->>A: "{'image_url': 'https://...'}"
    
    A->>L: "Continue with image URL"
    L-->>A: "function_call: code_interpreter('requests.get...')"
    A->>T2: "call(code='import requests...')"
    T2-->>A: "{'output': 'Image saved'}"
    
    A->>L: "Continue with saved image"
    L-->>A: "function_call: code_interpreter('rotate 90°...')"
    A->>T2: "call(code='from PIL import Image...')"
    T2-->>A: "{'image': 'rotated.png'}"
    
    A->>L: "Finalize response"
    L-->>A: "content: 'I've rotated the dog image 90 degrees.'"
    A-->>U: "Streaming response messages"
```

Sources: [README.md:93-171](), [README_CN.md:88-166]()

---

## Quick Reference

### Common Agent Classes

| Class | Purpose | Key Features |
|-------|---------|--------------|
| `Assistant` | General-purpose agent | RAG support, tool calling, file processing |
| `FnCallAgent` | Function-calling base | Tool orchestration, iterative execution |
| `ReActChat` | ReAct prompting | Thought-Action-Observation loop |
| `MemoAssistant` | Persistent storage | Key-value memory across sessions |

### Built-in Tools

| Tool Name | Purpose | Requirements |
|-----------|---------|--------------|
| `code_interpreter` | Execute Python code | Docker installed and running |
| `doc_parser` | Parse PDF/DOCX/PPTX | `[rag]` dependencies |
| `retrieval` | RAG vector search | `[rag]` dependencies |
| `image_gen` | Generate images | DashScope API key |
| `mcp_manager` | External tool servers | `[mcp]` dependencies |

### Environment Variables

| Variable | Purpose | Required For |
|----------|---------|--------------|
| `DASHSCOPE_API_KEY` | DashScope authentication | DashScope model service |
| `OPENAI_API_KEY` | OpenAI API authentication | OpenAI-compatible services (if required) |

### File Paths

| Path | Purpose |
|------|---------|
| `qwen_agent/agents/` | Agent implementations |
| `qwen_agent/llm/` | LLM backend integrations |
| `qwen_agent/tools/` | Built-in and base tool classes |
| `qwen_agent/gui/` | Gradio web UI components |
| `examples/` | Usage examples and demos |

Sources: [README.md:48-293](), [README_CN.md:45-286]()

---

