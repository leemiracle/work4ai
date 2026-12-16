<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/MiniMax-M2 · page 7 Tool Calling System · fetched 2026-12-14 -->

# Tool Calling System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/tool_calling_guide.md](docs/tool_calling_guide.md)
- [docs/tool_calling_guide_cn.md](docs/tool_calling_guide_cn.md)

</details>



The Tool Calling System enables MiniMax-M2 to invoke external functions during inference. The model identifies when tools are needed, outputs structured XML-format invocations, and processes tool execution results to continue generation. This system supports both OpenAI SDK-based integration (with automatic parsing via vLLM/SGLang) and manual parsing workflows for other inference frameworks.

For information about interleaved thinking during tool calls, see [Interleaved Thinking System](#2.2). For deployment configuration of tool parsers, see [SGLang Configuration Parameters](#5.4) and [vLLM Configuration Parameters](#6.4).

## System Architecture

The tool calling system operates through a four-stage pipeline: tool definition, model invocation generation, parsing, and result reinjection.

```mermaid
flowchart TB
    subgraph "Stage 1: Tool Definition"
        UserDef["User defines tools<br/>JSON Schema format"]
        ChatTemplate["tokenizer.apply_chat_template<br/>Converts to XML instructions"]
        SystemPrompt["System prompt with<br/>&lt;tools&gt;...&lt;/tools&gt; block"]
    end
    
    subgraph "Stage 2: Model Generation"
        ModelInput["Model receives:<br/>• Conversation history<br/>• Tool definitions<br/>• User query"]
        ThinkGenerate["Model generates<br/>&lt;think&gt;...&lt;/think&gt;<br/>reasoning"]
        ToolGenerate["Model generates<br/>&lt;minimax:tool_call&gt;<br/>&lt;invoke name=...&gt;"]
    end
    
    subgraph "Stage 3: Parsing"
        ParseChoice{"Parsing<br/>method?"}
        VLLMParser["vLLM/SGLang<br/>built-in parser<br/>tool-call-parser config"]
        ManualParser["parse_tool_calls()<br/>Regex extraction<br/>Type conversion"]
        ParsedOutput["Structured output:<br/>{name, arguments}"]
    end
    
    subgraph "Stage 4: Execution & Reinjection"
        Execute["Execute tool function<br/>with parsed arguments"]
        FormatResult["Format result as<br/>role: 'tool'<br/>content: [...]"]
        Reinject["Append to conversation<br/>history for next turn"]
    end
    
    UserDef --> ChatTemplate
    ChatTemplate --> SystemPrompt
    SystemPrompt --> ModelInput
    ModelInput --> ThinkGenerate
    ThinkGenerate --> ToolGenerate
    ToolGenerate --> ParseChoice
    ParseChoice -->|"Built-in"| VLLMParser
    ParseChoice -->|"Manual"| ManualParser
    VLLMParser --> ParsedOutput
    ManualParser --> ParsedOutput
    ParsedOutput --> Execute
    Execute --> FormatResult
    FormatResult --> Reinject
    Reinject --> ModelInput
    
    style SystemPrompt fill:#f5f5f5
    style ToolGenerate fill:#f5f5f5
    style ParsedOutput fill:#f5f5f5
    style FormatResult fill:#f5f5f5
```

**Sources:** [docs/tool_calling_guide.md:1-485]()

## Integration Paths

MiniMax-M2 supports two integration approaches for tool calling.

| Integration Path | Parsing Method | Requirements | Use Case |
|-----------------|----------------|--------------|----------|
| **OpenAI SDK** | Automatic (vLLM/SGLang) | `tool-call-parser: minimax-m2` or `minimax_m2` | Recommended for production deployments |
| **Manual Parsing** | `parse_tool_calls()` function | Any inference framework | Required for transformers, TGI, or custom servers |

The OpenAI SDK path provides automatic parsing through the `response.choices[0].message.tool_calls` interface. Manual parsing requires implementing XML extraction logic.

**Sources:** [docs/tool_calling_guide.md:9-64](), [docs/tool_calling_guide.md:62-131]()

## Tool Definition Format

Tools are defined using JSON Schema format in the `tools` parameter. Each tool specifies function metadata and parameter schemas.

```mermaid
graph TB
    subgraph "Tool Definition Structure"
        ToolsArray["tools: []<br/>Array of tool objects"]
        
        subgraph "OpenAI SDK Format"
            TypeField["type: 'function'"]
            FunctionObj["function: {}"]
            FuncName["name: string"]
            FuncDesc["description: string"]
            FuncParams["parameters: {}"]
        end
        
        subgraph "Direct Format"
            DirectName["name: string"]
            DirectDesc["description: string"]
            DirectParams["parameters: {}"]
        end
        
        subgraph "Parameters Schema"
            ParamType["type: 'object'"]
            Properties["properties: {}"]
            Required["required: []"]
            
            subgraph "Property Definition"
                PropType["type: 'string'|'integer'|<br/>'number'|'boolean'|<br/>'array'|'object'"]
                PropDesc["description: string"]
                PropEnum["enum: [] (optional)"]
                PropItems["items: {} (for arrays)"]
            end
        end
    end
    
    ToolsArray --> TypeField
    ToolsArray --> DirectName
    TypeField --> FunctionObj
    FunctionObj --> FuncName
    FunctionObj --> FuncDesc
    FunctionObj --> FuncParams
    DirectName --> DirectDesc
    DirectDesc --> DirectParams
    FuncParams --> ParamType
    DirectParams --> ParamType
    ParamType --> Properties
    ParamType --> Required
    Properties --> PropType
    PropType --> PropDesc
    PropType --> PropEnum
    PropType --> PropItems
```

### Example Tool Definition

The following structure defines a weather query function:

```json
{
  "type": "function",
  "function": {
    "name": "get_weather",
    "description": "Get the current weather in a given location",
    "parameters": {
      "type": "object",
      "properties": {
        "location": {
          "type": "string",
          "description": "City and state, e.g., 'San Francisco, CA'"
        },
        "unit": {
          "type": "string",
          "enum": ["celsius", "fahrenheit"]
        }
      },
      "required": ["location", "unit"]
    }
  }
}
```

The `tokenizer.apply_chat_template()` function transforms this JSON Schema into XML format embedded in the system prompt. See [docs/tool_calling_guide.md:174-214]() for the internal transformation format.

**Sources:** [docs/tool_calling_guide.md:133-173](), [docs/tool_calling_guide.md:13-53]()

## Model Output Format

MiniMax-M2 outputs tool calls using structured XML tags within the generation stream. The output includes both thinking content and tool invocations.

### XML Structure

```xml


<minimax:tool_call>
<invoke name="function_name">
<parameter name="param1">value1</parameter>
<parameter name="param2">value2</parameter>
</invoke>
</minimax:tool_call>
```

### Multiple Tool Calls

The model can invoke multiple tools in a single response by including multiple `<invoke>` blocks within one `<minimax:tool_call>` section:

```xml
<minimax:tool_call>
<invoke name="search_web">
<parameter name="query_tag">["technology", "events"]</parameter>
<parameter name="query_list">["\"OpenAI\" \"latest\" \"release\""]</parameter>
</invoke>
<invoke name="search_web">
<parameter name="query_tag">["technology", "events"]</parameter>
<parameter name="query_list">["\"Gemini\" \"latest\" \"release\""]</parameter>
</invoke>
</minimax:tool_call>
```

### Output Format Flow

```mermaid
sequenceDiagram
    participant User
    participant Model as "MiniMax-M2"
    participant Parser as "Parser<br/>(vLLM/SGLang/Manual)"
    
    User->>Model: Query with tools defined
    activate Model
    Model->>Model: Generate &lt;think&gt; content
    Model->>Model: Generate &lt;minimax:tool_call&gt;
    Model->>Parser: Raw text output
    deactivate Model
    
    activate Parser
    Parser->>Parser: Extract &lt;minimax:tool_call&gt; blocks
    Parser->>Parser: Extract &lt;invoke name=...&gt;
    Parser->>Parser: Extract &lt;parameter name=...&gt;
    Parser->>Parser: Convert types based on schema
    Parser-->>User: Structured {name, arguments}
    deactivate Parser
```

**Sources:** [docs/tool_calling_guide.md:216-233](), [docs/tool_calling_guide.md:220-231]()

## Parsing Mechanisms

### Built-in Parser Configuration

Both vLLM and SGLang provide automatic parsing when configured with the appropriate parser string.

| Inference Engine | Parser Configuration | Parameter Name |
|------------------|---------------------|----------------|
| vLLM | `--tool-call-parser minimax-m2` | `tool-call-parser` |
| SGLang | `--tool-call-parser minimax_m2` | `tool-call-parser` |

These parsers automatically extract tool calls and populate the `tool_calls` field in the OpenAI-compatible response format.

### Manual Parsing Implementation

The `parse_tool_calls()` function extracts tool invocations from raw model output using regex patterns.

```mermaid
graph TB
    subgraph "parse_tool_calls Function Flow"
        Input["Input:<br/>model_output: str<br/>tools: List[Dict]"]
        QuickCheck{"Contains<br/>&lt;minimax:tool_call&gt;?"}
        ReturnEmpty["Return []"]
        
        subgraph "Regex Extraction"
            ToolCallRegex["tool_call_regex<br/>Match &lt;minimax:tool_call&gt;<br/>blocks"]
            InvokeRegex["invoke_regex<br/>Match &lt;invoke name=...&gt;<br/>blocks"]
            ParamRegex["parameter_regex<br/>Match &lt;parameter name=...&gt;<br/>tags"]
        end
        
        subgraph "Name Extraction"
            ExtractFuncName["extract_name()<br/>Remove quotes from<br/>function name"]
            MatchSchema["Find matching tool<br/>in tools list"]
            GetParamConfig["Extract parameter<br/>type configuration"]
        end
        
        subgraph "Parameter Processing"
            ExtractParamName["extract_name()<br/>Remove quotes from<br/>parameter name"]
            ExtractParamValue["Extract value<br/>Strip whitespace"]
            ConvertType["convert_param_value()<br/>Type conversion based<br/>on schema"]
        end
        
        BuildOutput["Build output:<br/>{name: str,<br/>arguments: dict}"]
        ReturnList["Return List[Dict]"]
    end
    
    Input --> QuickCheck
    QuickCheck -->|No| ReturnEmpty
    QuickCheck -->|Yes| ToolCallRegex
    ToolCallRegex --> InvokeRegex
    InvokeRegex --> ExtractFuncName
    ExtractFuncName --> MatchSchema
    MatchSchema --> GetParamConfig
    InvokeRegex --> ParamRegex
    ParamRegex --> ExtractParamName
    ExtractParamName --> ExtractParamValue
    ExtractParamValue --> ConvertType
    GetParamConfig --> ConvertType
    ConvertType --> BuildOutput
    BuildOutput --> ReturnList
```

#### Core Functions

| Function | Purpose | Input | Output |
|----------|---------|-------|--------|
| `extract_name()` | Remove quotes from name strings | `name_str: str` | Unquoted string |
| `convert_param_value()` | Convert string values to typed values | `value: str, param_type: str` | Typed value (int, float, bool, dict, list, str) |
| `parse_tool_calls()` | Extract all tool calls from output | `model_output: str, tools: List[Dict]` | `List[Dict[str, Any]]` |

The `convert_param_value()` function performs type conversion based on JSON Schema types:

| Schema Type | Conversion Logic | Example |
|-------------|------------------|---------|
| `string` | Return as-is | `"San Francisco"` → `"San Francisco"` |
| `integer` | `int()` conversion | `"42"` → `42` |
| `number` | `float()` or `int()` | `"3.14"` → `3.14`, `"3.0"` → `3` |
| `boolean` | Check for `"true"` or `"1"` | `"true"` → `True` |
| `array` / `object` | `json.loads()` | `'["a","b"]'` → `["a", "b"]` |

**Sources:** [docs/tool_calling_guide.md:235-392](), [docs/tool_calling_guide.md:247-254](), [docs/tool_calling_guide.md:257-289](), [docs/tool_calling_guide.md:292-391]()

## Tool Execution and Result Formatting

After parsing, tool functions are executed with the extracted arguments. Results must be formatted as `role: "tool"` messages before reinjection into the conversation.

### Execution Pattern

```python
def execute_function_call(function_name: str, arguments: dict):
    """Execute function call and return result"""
    if function_name == "get_weather":
        location = arguments.get("location", "Unknown location")
        unit = arguments.get("unit", "celsius")
        return {
            "role": "tool", 
            "content": [
              {
                "name": function_name,
                "type": "text",
                "text": json.dumps({
                    "location": location, 
                    "temperature": "25", 
                    "unit": unit, 
                    "weather": "Sunny"
                }, ensure_ascii=False)
              }
            ] 
        }
```

### Result Message Structure

Tool execution results use a specific message format for reinjection:

| Field | Type | Description |
|-------|------|-------------|
| `role` | `"tool"` | Identifies message as tool result |
| `content` | `List[Dict]` | Array of content items |
| `content[].name` | `str` | Function name that produced this result |
| `content[].type` | `"text"` | Content type identifier |
| `content[].text` | `str` | Serialized result (typically JSON string) |

### Conversation Flow with Tool Calls

```mermaid
sequenceDiagram
    participant User
    participant System as "Inference System"
    participant Model as "MiniMax-M2"
    participant Tools as "Tool Functions"
    
    User->>System: Initial request with tools defined
    System->>Model: messages + tools schema
    activate Model
    Model-->>System: &lt;think&gt; + &lt;minimax:tool_call&gt;
    deactivate Model
    
    System->>System: Parse tool calls
    System->>Tools: Execute function(args)
    activate Tools
    Tools-->>System: Execution result
    deactivate Tools
    
    System->>System: Format as role="tool" message
    System->>Model: Updated messages with tool result
    activate Model
    Model-->>System: Final response using tool data
    deactivate Model
    
    System->>User: Complete answer
```

The tool result message is appended to the conversation history before the next model generation. The model can access tool execution results in subsequent turns to formulate responses.

**Sources:** [docs/tool_calling_guide.md:432-474](), [docs/tool_calling_guide.md:476-478]()

## End-to-End Examples

### OpenAI SDK Integration

This example demonstrates automatic parsing via vLLM or SGLang with the OpenAI SDK:

```python
from openai import OpenAI
import json

client = OpenAI(base_url="http://localhost:8000/v1", api_key="dummy")

# Define tool function
def get_weather(location: str, unit: str):
    return f"Getting the weather for {location} in {unit}..."

# Tool schema
tools = [{
    "type": "function",
    "function": {
        "name": "get_weather",
        "description": "Get the current weather in a given location",
        "parameters": {
            "type": "object",
            "properties": {
                "location": {"type": "string"},
                "unit": {"type": "string", "enum": ["celsius", "fahrenheit"]}
            },
            "required": ["location", "unit"]
        }
    }
}]

# Request with tool calling
response = client.chat.completions.create(
    model=client.models.list().data[0].id,
    messages=[{"role": "user", "content": "What's the weather like in San Francisco? use celsius."}],
    tools=tools,
    tool_choice="auto"
)

# Extract and execute tool call
tool_call = response.choices[0].message.tool_calls[0].function
print(f"Function called: {tool_call.name}")
print(f"Arguments: {tool_call.arguments}")
print(f"Result: {get_weather(**json.loads(tool_call.arguments))}")
```

**Output:**
```
Function called: get_weather
Arguments: {"location": "San Francisco, CA", "unit": "celsius"}
Result: Getting the weather for San Francisco, CA in celsius...
```

### Manual Parsing with Transformers

This example shows manual parsing for frameworks without built-in support:

```python
from transformers import AutoTokenizer
import requests

tokenizer = AutoTokenizer.from_pretrained("MiniMaxAI/MiniMax-M2")

tools = [
    {
      "name": "get_current_weather",
      "description": "Get the latest weather for a location",
      "parameters": {
          "type": "object", 
          "properties": {
              "location": {"type": "string"}
          },
          "required": ["location"]
      }
    }
]

messages = [
    {"role": "system", "content": "You are a helpful assistant."},
    {"role": "user", "content": "What's the weather like in Shanghai today?"}
]

# Apply chat template with tools
text = tokenizer.apply_chat_template(
    messages,
    tokenize=False,
    add_generation_prompt=True,
    tools=tools
)

# Send to inference server
payload = {
    "model": "MiniMaxAI/MiniMax-M2",
    "prompt": text,
    "max_tokens": 4096
}
response = requests.post(
    "http://localhost:8000/v1/completions",
    headers={"Content-Type": "application/json"},
    json=payload
)

# Manual parsing required
raw_output = response.json()["choices"][0]["text"]
tool_calls = parse_tool_calls(raw_output, tools)
```

The `parse_tool_calls()` function extracts structured data from the raw XML output, enabling tool execution in any inference framework.

**Sources:** [docs/tool_calling_guide.md:9-53](), [docs/tool_calling_guide.md:62-131]()

## Integration with Chat Template

The `tokenizer.apply_chat_template()` function transforms tool definitions into the model's expected input format. The transformation adds tool schemas and invocation instructions to the system prompt.

### Internal Format Transformation

```mermaid
graph LR
    subgraph "Input"
        JSONTools["tools: List[Dict]<br/>JSON Schema format"]
        Messages["messages: List[Dict]<br/>role + content"]
    end
    
    subgraph "apply_chat_template"
        ChatTemplateJinja["chat_template.jinja"]
        Concatenate["Concatenate:<br/>• System prompt<br/>• Tool definitions<br/>• Instructions<br/>• Messages"]
    end
    
    subgraph "Output Format"
        SystemMarker["]~!b[]~b]system"]
        ToolsBlock["&lt;tools&gt;<br/>&lt;tool&gt;...&lt;/tool&gt;<br/>&lt;/tools&gt;"]
        Instructions["XML invocation<br/>format instructions"]
        UserMarker["]~b]user<br/>...query...<br/>[e~["]
        AIMarker["]~b]ai"]
    end
    
    JSONTools --> ChatTemplateJinja
    Messages --> ChatTemplateJinja
    ChatTemplateJinja --> Concatenate
    Concatenate --> SystemMarker
    SystemMarker --> ToolsBlock
    ToolsBlock --> Instructions
    Instructions --> UserMarker
    UserMarker --> AIMarker
```

The tool definition section includes:
- `<tools>` wrapper containing all tool definitions
- Each tool wrapped in `<tool>` tag with JSON Schema as content
- XML format instructions showing the `<minimax:tool_call>` structure
- Special markers: `]~!b[]~b]system`, `]~b]user`, `]~b]ai`, `]~b]tool`, `[e~[`

For the complete transformation format, refer to [docs/tool_calling_guide.md:174-214](). The `chat_template.jinja` file defines the exact concatenation logic.

**Sources:** [docs/tool_calling_guide.md:174-214](), [docs/tool_calling_guide.md:476-478]()

## Configuration Requirements

### Inference Engine Configuration

Tool calling requires specific parser configuration strings in the server startup command:

**vLLM:**
```bash
vllm serve MiniMaxAI/MiniMax-M2 \
  --tool-call-parser minimax-m2 \
  --tensor-parallel-size 4
```

**SGLang:**
```bash
python -m sglang.launch_server \
  --model-path MiniMaxAI/MiniMax-M2 \
  --tool-call-parser minimax_m2 \
  --tp-size 4
```

Note the parser string difference: `minimax-m2` (hyphen) for vLLM, `minimax_m2` (underscore) for SGLang.

### Important Constraints

1. **Preserve `` tags must be preserved in conversation history. Removing them degrades model performance significantly. See [Interleaved Thinking System](#2.2) for details.

2. **Recommended Parameters**: Use `temperature=1.0`, `top_p=0.95`, `top_k=40` for optimal tool calling behavior, as specified in [README.md:160]().

3. **Tool Definition Format**: Both OpenAI SDK format (with `type: "function"` wrapper) and direct format (without wrapper) are supported. The `parse_tool_calls()` function handles both via [docs/tool_calling_guide.md:350-358]().

**Sources:** [docs/tool_calling_guide.md:62-64](), [README.md:160-163]()

---

