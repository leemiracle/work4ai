<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/MiniMax-M2.5 · page 7 Tool Calling · fetched 2026-12-14 -->

# Tool Calling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/tool_calling_guide.md](docs/tool_calling_guide.md)
- [docs/tool_calling_guide_cn.md](docs/tool_calling_guide_cn.md)

</details>



## Purpose and Scope

This page provides a comprehensive overview of the tool calling system in MiniMax-M2.5, which enables the model to invoke external functions and integrate their results into multi-turn conversations. Tool calling allows the model to identify when external tools are needed, generate structured tool call parameters, and incorporate execution results to produce final responses.

This page covers:
- Tool calling architecture and cross-platform availability
- Tool definition using JSON Schema format
- Internal format transformation and model output structure
- Automatic vs. manual parsing approaches
- Execution patterns and multi-turn workflows

For detailed specifications:
- Tool definition schema details: see [Tool Definition Format](#7.1)
- Using built-in parsers with SGLang/vLLM: see [Automatic Tool Call Parsing](#7.2)
- Manual parsing implementation: see [Manual Tool Call Parsing](#7.3)
- Execution and result formatting: see [Tool Execution and Results](#7.4)

For deployment configuration:
- SGLang setup with parser configuration: see [SGLang Deployment](#6.2)
- vLLM setup with parser configuration: see [vLLM Deployment](#6.3)
- Transformers direct usage: see [Transformers Deployment](#6.4)

## Tool Calling System Overview

MiniMax-M2.5 inherits tool calling capabilities from MiniMax-M2, supporting the same XML-based tool invocation syntax. The tool calling system operates consistently across all deployment options—cloud API, local SGLang, local vLLM, and Transformers—though parsing implementation differs by platform.

The system uses a specialized parser (`minimax-m2`) built into the model architecture, with model outputs using `<minimax:tool_call>` XML tags to structure function invocations. This design enables the model to generate tool calls that can be automatically parsed by compatible inference engines (SGLang, vLLM, cloud API) or manually parsed when using other frameworks.

**Sources:** [docs/tool_calling_guide.md:1-10](), [docs/tool_calling_guide_cn.md:1-10]()

## Complete Tool Calling Architecture

```mermaid
graph TB
    subgraph UserDefinition["User Space: Tool Definition"]
        JSONSchema["JSON Schema Definition<br/>name, description, parameters"]
        Properties["Parameter Properties<br/>type, enum, required"]
    end
    
    subgraph Tokenizer["Tokenizer Layer"]
        ApplyChatTemplate["tokenizer.apply_chat_template()<br/>tools parameter"]
        InternalXML["Internal XML Format<br/>&lt;tools&gt;&lt;tool&gt;...&lt;/tool&gt;&lt;/tools&gt;"]
    end
    
    subgraph ModelLayer["Model Processing"]
        M25Model["MiniMax-M2.5 Model<br/>minimax-m2 parser"]
        GenerateOutput["Generate XML Output<br/>&lt;minimax:tool_call&gt;"]
    end
    
    subgraph ParsingLayer["Parsing Layer"]
        AutomaticPath["Automatic Parsing Path"]
        ManualPath["Manual Parsing Path"]
        
        SGLangParser["SGLang Built-in Parser<br/>tool_calls field"]
        vLLMParser["vLLM Built-in Parser<br/>tool_calls field"]
        CloudParser["Cloud API Parser<br/>tool_calls field"]
        
        ParseToolCalls["parse_tool_calls()<br/>regex extraction"]
        ExtractName["extract_name()<br/>helper function"]
        ConvertParamValue["convert_param_value()<br/>type conversion"]
    end
    
    subgraph ExecutionLayer["Execution Layer"]
        FunctionMapping["Function Name Mapping<br/>tool_functions dict"]
        ExecuteCall["execute_function_call()<br/>invoke actual function"]
        FormatResult["Format as Tool Message<br/>role: tool"]
    end
    
    subgraph ReturnFlow["Model Continuation"]
        AppendToMessages["Append to messages list<br/>conversation history"]
        FinalResponse["Model generates final response<br/>with tool context"]
    end
    
    JSONSchema --> Properties
    Properties --> ApplyChatTemplate
    ApplyChatTemplate --> InternalXML
    InternalXML --> M25Model
    M25Model --> GenerateOutput
    
    GenerateOutput --> AutomaticPath
    GenerateOutput --> ManualPath
    
    AutomaticPath --> SGLangParser
    AutomaticPath --> vLLMParser
    AutomaticPath --> CloudParser
    
    ManualPath --> ParseToolCalls
    ParseToolCalls --> ExtractName
    ParseToolCalls --> ConvertParamValue
    
    SGLangParser --> FunctionMapping
    vLLMParser --> FunctionMapping
    CloudParser --> FunctionMapping
    ExtractName --> FunctionMapping
    ConvertParamValue --> FunctionMapping
    
    FunctionMapping --> ExecuteCall
    ExecuteCall --> FormatResult
    FormatResult --> AppendToMessages
    AppendToMessages --> FinalResponse
    
    style GenerateOutput fill:#f9f9f9
    style ParseToolCalls fill:#f9f9f9
    style AutomaticPath fill:#e8f5e9
    style ManualPath fill:#fff3e0
```

This architecture illustrates the complete flow from tool definition to final response generation. Tools defined in JSON Schema format are transformed by the tokenizer into an internal XML format. The model processes this format and generates structured tool call outputs. The parsing layer branches into automatic (for SGLang/vLLM/Cloud) or manual (for Transformers) paths, both converging at function execution. Results are formatted and returned to the model for final response generation.

**Sources:** [docs/tool_calling_guide.md:11-63](), [docs/tool_calling_guide.md:134-166](), [docs/tool_calling_guide.md:176-233]()

## Tool Definition Format

Tools are defined using JSON Schema format with three required components: `name`, `description`, and `parameters`. The parameters object follows JSON Schema conventions with `properties`, `required`, and `type` fields.

### Basic Structure

```json
{
  "name": "get_weather",
  "description": "Get the current weather in a given location",
  "parameters": {
    "type": "object",
    "properties": {
      "location": {"type": "string", "description": "City and state"},
      "unit": {"type": "string", "enum": ["celsius", "fahrenheit"]}
    },
    "required": ["location", "unit"]
  }
}
```

When using the OpenAI SDK format, tools are wrapped in a `function` object:

```json
{
  "type": "function",
  "function": {
    "name": "get_weather",
    "description": "...",
    "parameters": {...}
  }
}
```

The tokenizer's `apply_chat_template()` function accepts tools via the `tools` parameter and transforms them into the model's internal format. For comprehensive tool definition specifications including parameter types, nested objects, and arrays, see [Tool Definition Format](#7.1).

**Sources:** [docs/tool_calling_guide.md:26-40](), [docs/tool_calling_guide.md:136-175]()

## Internal Format Transformation

The tokenizer transforms JSON Schema tool definitions into an XML-based internal format that is concatenated to the input prompt. This transformation occurs when calling `tokenizer.apply_chat_template()` with the `tools` parameter.

```mermaid
graph LR
    subgraph Input["Input Format"]
        ToolsArray["tools = [<br/>{name, description, parameters}<br/>]"]
    end
    
    subgraph Transformation["apply_chat_template()"]
        ChatTemplate["chat_template.jinja<br/>template processing"]
    end
    
    subgraph Output["Internal Format"]
        SystemMarker["]~!b[]~b]system"]
        ToolsSection["# Tools<br/>&lt;tools&gt;<br/>&lt;tool&gt;{JSON}&lt;/tool&gt;<br/>&lt;/tools&gt;"]
        InstructionSection["XML format instructions<br/>&lt;minimax:tool_call&gt; example"]
        UserMarker["]~b]user"]
    end
    
    ToolsArray --> ChatTemplate
    ChatTemplate --> SystemMarker
    SystemMarker --> ToolsSection
    ToolsSection --> InstructionSection
    InstructionSection --> UserMarker
```

### Internal Format Structure

The internal format includes special markers and XML tags:

| Component | Format | Purpose |
|-----------|--------|---------|
| System marker | `]~!b[]~b]system` | Start of system message |
| Message end | `[e~[` | End of message segment |
| User marker | `]~b]user` | Start of user message |
| AI marker | `]~b]ai` | Start of assistant message |
| Tool marker | `]~b]tool` | Start of tool result message |
| Tool definitions | `<tools><tool>{JSON}</tool></tools>` | Wrapped JSON Schema |
| Tool call format | `<minimax:tool_call><invoke>...</invoke></minimax:tool_call>` | Expected output format |

The system message includes instructions explaining how to format tool calls using XML tags with `<invoke name="...">` and `<parameter name="...">` structures. See [docs/tool_calling_guide.md:176-217]() for the complete internal format example.

**Sources:** [docs/tool_calling_guide.md:103-111](), [docs/tool_calling_guide.md:176-217](), [docs/tool_calling_guide.md:480]()

## Model Output Format

MiniMax-M2.5 generates tool calls using structured XML tags with the `<minimax:tool_call>` wrapper. Each tool invocation uses an `<invoke name="function_name">` tag containing `<parameter name="param_name">value</parameter>` elements.

### Single Tool Call Example

```xml
<minimax:tool_call>
<invoke name="get_weather">
<parameter name="location">San Francisco</parameter>
<parameter name="unit">celsius</parameter>
</invoke>
</minimax:tool_call>
```

### Multiple Tool Calls Example

The model can generate multiple tool invocations within a single `<minimax:tool_call>` block:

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

Parameter values are encoded as strings. Complex types (arrays, objects) are JSON-serialized within the parameter value. The parser must deserialize these values based on the parameter type definition from the tool schema.

**Sources:** [docs/tool_calling_guide.md:218-236](), [docs/tool_calling_guide.md:414-422]()

## Parsing Approaches

The tool calling system supports two parsing approaches depending on the deployment method. Inference engines with built-in parser support (SGLang, vLLM, Cloud API) automatically parse model outputs into structured `tool_calls` objects. Other frameworks (Transformers, TGI) require manual parsing using regex-based extraction functions.

```mermaid
graph TB
    subgraph ModelOutput["Model Output"]
        RawXML["Raw XML Output<br/>&lt;minimax:tool_call&gt;...&lt;/minimax:tool_call&gt;"]
    end
    
    subgraph DeploymentChoice["Deployment Method"]
        IsAutomatic{"Built-in<br/>Parser?"}
    end
    
    subgraph AutomaticParsing["Automatic Parsing"]
        SGLangEngine["SGLang Engine<br/>deployment"]
        vLLMEngine["vLLM Engine<br/>deployment"]
        CloudAPIEngine["Cloud API<br/>platform.minimax.io"]
        
        OpenAISDK["OpenAI SDK<br/>client.chat.completions.create()"]
        ToolCallsField["response.choices[0].message.tool_calls"]
        StructuredOutput["Structured Output<br/>{name, arguments}"]
    end
    
    subgraph ManualParsing["Manual Parsing"]
        TransformersEngine["Transformers<br/>deployment"]
        TGIEngine["TGI<br/>deployment"]
        
        ParseFunction["parse_tool_calls()<br/>function"]
        RegexExtraction["Regex Pattern Matching<br/>tool_call_regex, invoke_regex"]
        TypeConversion["convert_param_value()<br/>type casting"]
        ManualOutput["Manual Output<br/>[{name, arguments}]"]
    end
    
    RawXML --> IsAutomatic
    
    IsAutomatic -->|Yes| SGLangEngine
    IsAutomatic -->|Yes| vLLMEngine
    IsAutomatic -->|Yes| CloudAPIEngine
    
    IsAutomatic -->|No| TransformersEngine
    IsAutomatic -->|No| TGIEngine
    
    SGLangEngine --> OpenAISDK
    vLLMEngine --> OpenAISDK
    CloudAPIEngine --> OpenAISDK
    OpenAISDK --> ToolCallsField
    ToolCallsField --> StructuredOutput
    
    TransformersEngine --> ParseFunction
    TGIEngine --> ParseFunction
    ParseFunction --> RegexExtraction
    RegexExtraction --> TypeConversion
    TypeConversion --> ManualOutput
    
    style StructuredOutput fill:#f9f9f9
    style ManualOutput fill:#f9f9f9
```

### Automatic Parsing (Recommended)

SGLang, vLLM, and the cloud API provide built-in parser support through the OpenAI SDK interface. When using these engines, the `response.choices[0].message.tool_calls` field automatically contains parsed tool call objects with `name` and `arguments` attributes. No manual parsing is required.

See [Automatic Tool Call Parsing](#7.2) for detailed usage with OpenAI SDK integration.

### Manual Parsing

When using Transformers or TGI, the raw model output must be manually parsed using the `parse_tool_calls()` function provided in [docs/tool_calling_guide.md:294-394](). This function uses regex patterns to extract tool invocations and parameters, then converts parameter values based on their defined types.

The manual parsing process involves:
1. Extracting all `<minimax:tool_call>` blocks using `tool_call_regex`
2. Finding `<invoke>` tags and extracting function names using `invoke_regex`
3. Parsing `<parameter>` tags and extracting values using `parameter_regex`
4. Converting parameter values with `convert_param_value()` based on type schema
5. Returning a list of `{name, arguments}` dictionaries

See [Manual Tool Call Parsing](#7.3) for complete implementation details.

**Sources:** [docs/tool_calling_guide.md:64-66](), [docs/tool_calling_guide.md:237-394]()

## Parsing Support by Deployment Method

| Deployment Method | Parser Support | Access Method | Documentation |
|-------------------|---------------|---------------|---------------|
| SGLang | Built-in automatic | OpenAI SDK `tool_calls` field | [SGLang Deployment](#6.2) |
| vLLM | Built-in automatic | OpenAI SDK `tool_calls` field | [vLLM Deployment](#6.3) |
| Cloud API | Built-in automatic | OpenAI SDK `tool_calls` field | [API Platform](#5) |
| Transformers | Manual required | `parse_tool_calls()` function | [Transformers Deployment](#6.4) |
| TGI | Manual required | `parse_tool_calls()` function | N/A |

**Recommendation:** Use SGLang or vLLM for local deployments to leverage automatic parser support and simplified integration via the OpenAI SDK interface.

**Sources:** [docs/tool_calling_guide.md:64-66]()

## Tool Execution and Multi-Turn Workflow

After parsing tool calls (automatically or manually), the application executes the corresponding functions and returns results to the model for final response generation. This multi-turn workflow enables the model to incorporate real-world data into its responses.

```mermaid
sequenceDiagram
    participant User
    participant Model as MiniMax-M2.5
    participant Parser as Parser Layer
    participant App as Application
    participant Tools as External Tools
    
    User->>Model: Initial query with tools defined
    Model->>Model: Generate tool call XML
    Model->>Parser: Raw output with &lt;minimax:tool_call&gt;
    Parser->>Parser: Extract name and arguments
    Parser->>App: Parsed tool calls list
    App->>App: Lookup function in tool_functions dict
    App->>Tools: Execute function with arguments
    Tools->>App: Return function result
    App->>App: Format as role:tool message
    App->>Model: Append tool result to messages
    Model->>Model: Generate final response with context
    Model->>User: Final answer incorporating tool results
```

### Execution Pattern

The execution pattern follows these steps:

1. **Parse Tool Calls**: Extract function name and arguments from model output
2. **Function Mapping**: Lookup function implementation in `tool_functions` dictionary
3. **Execute Function**: Invoke the actual function with parsed arguments
4. **Format Result**: Structure output as a message with `"role": "tool"`
5. **Return to Model**: Append formatted result to conversation history
6. **Final Response**: Model generates answer incorporating tool results

### Function Mapping Example

```python
def get_weather(location: str, unit: str):
    return f"Temperature in {location}: 25°{unit[0].upper()}"

tool_functions = {
    "get_weather": get_weather,
    "search_web": search_web_function
}

# Execute based on parsed tool call
function_name = tool_call['name']
arguments = tool_call['arguments']
result = tool_functions[function_name](**arguments)
```

### Result Formatting

Tool execution results must be formatted with `"role": "tool"` and structured content:

```python
tool_result = {
    "role": "tool",
    "content": [
        {
            "name": "get_weather",
            "type": "text",
            "text": json.dumps({
                "location": "San Francisco",
                "temperature": "25",
                "unit": "celsius",
                "weather": "Sunny"
            }, ensure_ascii=False)
        }
    ]
}
```

The formatted result is appended to the `messages` list and sent back to the model. The tokenizer's `apply_chat_template()` function processes the tool message using the `]~b]tool` marker, allowing the model to incorporate the tool results into its final response.

For detailed execution implementation including error handling and multiple tool result formatting, see [Tool Execution and Results](#7.4).

**Sources:** [docs/tool_calling_guide.md:22-55](), [docs/tool_calling_guide.md:434-481]()

## Complete Usage Example

The following example demonstrates the complete tool calling workflow using SGLang with automatic parsing:

```python
from openai import OpenAI
import json

# Initialize client (SGLang/vLLM/Cloud API)
client = OpenAI(base_url="http://localhost:8000/v1", api_key="dummy")

# Define tool function
def get_weather(location: str, unit: str):
    return f"Temperature in {location}: 25°{unit[0].upper()}, Sunny"

tool_functions = {"get_weather": get_weather}

# Define tool schema
tools = [{
    "type": "function",
    "function": {
        "name": "get_weather",
        "description": "Get the current weather in a given location",
        "parameters": {
            "type": "object",
            "properties": {
                "location": {"type": "string", "description": "City and state"},
                "unit": {"type": "string", "enum": ["celsius", "fahrenheit"]}
            },
            "required": ["location", "unit"]
        }
    }
}]

# Initial request
response = client.chat.completions.create(
    model=client.models.list().data[0].id,
    messages=[{"role": "user", "content": "What's the weather in San Francisco? Use celsius."}],
    tools=tools,
    tool_choice="auto"
)

# Parse tool call (automatic with SGLang/vLLM)
tool_call = response.choices[0].message.tool_calls[0].function
print(f"Function: {tool_call.name}")
print(f"Arguments: {tool_call.arguments}")

# Execute tool
result = tool_functions[tool_call.name](**json.loads(tool_call.arguments))
print(f"Result: {result}")
```

For manual parsing with Transformers, replace the automatic parsing section with calls to `parse_tool_calls()` as documented in [Manual Tool Call Parsing](#7.3).

**Sources:** [docs/tool_calling_guide.md:11-63]()

## Cross-Platform Availability

Tool calling is available across all MiniMax-M2.5 deployment options:

- **Cloud API**: Access via `platform.minimax.io` with OpenAI SDK - see [API Platform](#5)
- **Agent Platform**: Integrated into autonomous workflows at `agent.minimax.io` - see [MiniMax Agent Platform](#4)
- **Local SGLang**: Deploy with built-in parser support - see [SGLang Deployment](#6.2)
- **Local vLLM**: Deploy with built-in parser support - see [vLLM Deployment](#6.3)
- **Local Transformers**: Deploy with manual parsing - see [Transformers Deployment](#6.4)

Each deployment method uses the same tool definition format (JSON Schema) and model output format (`<minimax:tool_call>` XML tags), ensuring consistent behavior across platforms.

**Sources:** [docs/tool_calling_guide.md:1-10](), [docs/tool_calling_guide.md:482-487]()

---

