<!-- source: DeepWiki mcp.deepwiki.com · repo zai-org/ChatGLM3 · page 5 Demo Applications and User Interfaces · fetched 2026-11-19 -->

# Demo Applications and User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [basic_demo/cli_batch_request_demo.py](basic_demo/cli_batch_request_demo.py)
- [basic_demo/web_demo_gradio.py](basic_demo/web_demo_gradio.py)
- [basic_demo/web_demo_streamlit.py](basic_demo/web_demo_streamlit.py)
- [composite_demo/demo_chat.py](composite_demo/demo_chat.py)
- [composite_demo/demo_ci.py](composite_demo/demo_ci.py)
- [composite_demo/demo_tool.py](composite_demo/demo_tool.py)
- [composite_demo/main.py](composite_demo/main.py)
- [composite_demo/requirements.txt](composite_demo/requirements.txt)

</details>



This document describes the demo applications and user interfaces provided in the ChatGLM3 repository. These applications showcase different interaction patterns with the ChatGLM3-6B model, including basic chat, tool integration, and code interpretation capabilities. The demos serve as both functional applications and reference implementations for integrating ChatGLM3 into custom applications.

For information about the underlying API server that powers some of these demos, see [OpenAI-Compatible API Server](#3.1). For details about fine-tuning models used in demos, see [Fine-tuning and Model Customization](#4).

## Demo Application Architecture

The ChatGLM3 repository provides several categories of demo applications, each designed to showcase different capabilities and interaction patterns:

```mermaid
graph TB
    subgraph "Model Layer"
        MODEL["ChatGLM3-6B Model<br/>AutoModel.from_pretrained()"]
        TOKENIZER["AutoTokenizer<br/>apply_chat_template()"]
    end
    
    subgraph "Web Demos"
        GRADIO["web_demo_gradio.py<br/>Gradio Interface"]
        STREAMLIT_SIMPLE["web_demo_streamlit.py<br/>Simple Streamlit"]
        COMPOSITE["composite_demo/main.py<br/>Multi-mode Streamlit"]
    end
    
    subgraph "CLI Demos"
        BATCH_CLI["cli_batch_request_demo.py<br/>Batch Processing"]
    end
    
    subgraph "Composite Demo Modes"
        CHAT_MODE["demo_chat.py<br/>Chat Mode"]
        TOOL_MODE["demo_tool.py<br/>Tool Calling"]
        CI_MODE["demo_ci.py<br/>Code Interpreter"]
    end
    
    subgraph "Supporting Components"
        CLIENT["client.py<br/>HFClient Interface"]
        CONVERSATION["conversation.py<br/>Conversation Management"]
        TOOL_REGISTRY["tool_registry.py<br/>Tool Functions"]
        CODE_KERNEL["CodeKernel<br/>Jupyter Integration"]
    end
    
    MODEL --> GRADIO
    MODEL --> STREAMLIT_SIMPLE
    MODEL --> BATCH_CLI
    TOKENIZER --> GRADIO
    TOKENIZER --> STREAMLIT_SIMPLE
    TOKENIZER --> BATCH_CLI
    
    COMPOSITE --> CHAT_MODE
    COMPOSITE --> TOOL_MODE
    COMPOSITE --> CI_MODE
    
    CLIENT --> CHAT_MODE
    CLIENT --> TOOL_MODE
    CLIENT --> CI_MODE
    
    CONVERSATION --> CHAT_MODE
    CONVERSATION --> TOOL_MODE
    CONVERSATION --> CI_MODE
    
    TOOL_REGISTRY --> TOOL_MODE
    CODE_KERNEL --> CI_MODE
```

Sources: [composite_demo/main.py:1-101](), [basic_demo/web_demo_gradio.py:1-184](), [basic_demo/web_demo_streamlit.py:1-87](), [basic_demo/cli_batch_request_demo.py:1-78]()

## Interaction Patterns and Model Loading

The demos implement different patterns for interacting with the ChatGLM3 model, each optimized for specific use cases:

```mermaid
graph LR
    subgraph "Model Loading Strategies"
        DIRECT_LOAD["load_model_and_tokenizer()<br/>basic_demo files"]
        CACHED_LOAD["@st.cache_resource<br/>get_model()"]
        CLIENT_LOAD["get_client()<br/>HFClient wrapper"]
    end
    
    subgraph "Interaction Methods"
        STREAM_CHAT["model.stream_chat()<br/>Streaming responses"]
        GENERATE_STREAM["client.generate_stream()<br/>Token-level streaming"]
        BATCH_GENERATE["model.generate()<br/>Batch processing"]
    end
    
    subgraph "Response Processing"
        PARSE_TEXT["parse_text()<br/>Markdown formatting"]
        POSTPROCESS["postprocess_text()<br/>Clean output"]
        CONVERSATION_MGR["Conversation class<br/>Role management"]
    end
    
    DIRECT_LOAD --> STREAM_CHAT
    CACHED_LOAD --> STREAM_CHAT
    CLIENT_LOAD --> GENERATE_STREAM
    
    DIRECT_LOAD --> BATCH_GENERATE
    
    STREAM_CHAT --> PARSE_TEXT
    GENERATE_STREAM --> POSTPROCESS
    BATCH_GENERATE --> CONVERSATION_MGR
    
    PARSE_TEXT --> CONVERSATION_MGR
    POSTPROCESS --> CONVERSATION_MGR
```

Sources: [basic_demo/web_demo_gradio.py:52-72](), [basic_demo/web_demo_streamlit.py:28-34](), [composite_demo/demo_chat.py:7](), [composite_demo/conversation.py]()

## Web-Based Demo Implementation

### Gradio Interface (`web_demo_gradio.py`)

The Gradio demo provides an interactive chat interface with real-time streaming responses:

| Component | Implementation | Purpose |
|-----------|---------------|---------|
| Model Loading | `load_model_and_tokenizer()` | Supports both base and PEFT models |
| Streaming | `TextIteratorStreamer` | Real-time token generation |
| Stopping Criteria | `StopOnTokens` class | Handles conversation boundaries |
| Text Processing | `parse_text()` | Converts markdown to HTML |

The demo implements a `predict()` function that manages the conversation flow:

```mermaid
graph TD
    USER_INPUT["User Input<br/>gr.Textbox"] --> HISTORY_UPDATE["History Update<br/>messages list"]
    HISTORY_UPDATE --> CHAT_TEMPLATE["Chat Template<br/>tokenizer.apply_chat_template()"]
    CHAT_TEMPLATE --> MODEL_GENERATE["Model Generation<br/>model.generate()"]
    MODEL_GENERATE --> STREAMER["TextIteratorStreamer<br/>Real-time output"]
    STREAMER --> GRADIO_UPDATE["Gradio Interface Update<br/>yield history"]
    
    subgraph "Parameters"
        MAX_LENGTH["max_length: 16384"]
        TOP_P["top_p: 0.8"]
        TEMPERATURE["temperature: 0.6"]
        SYSTEM_PROMPT["system_prompt"]
    end
    
    MAX_LENGTH --> MODEL_GENERATE
    TOP_P --> MODEL_GENERATE
    TEMPERATURE --> MODEL_GENERATE
    SYSTEM_PROMPT --> HISTORY_UPDATE
```

Sources: [basic_demo/web_demo_gradio.py:115-153](), [basic_demo/web_demo_gradio.py:84-113](), [basic_demo/web_demo_gradio.py:75-82]()

### Composite Demo Architecture

The composite demo (`composite_demo/main.py`) provides a unified interface for three interaction modes:

| Mode | File | Core Function | Special Features |
|------|------|---------------|------------------|
| Chat | `demo_chat.py` | Basic conversation | System prompt support |
| Tool | `demo_tool.py` | Function calling | Manual/automatic tool execution |
| Code Interpreter | `demo_ci.py` | Code execution | Jupyter kernel integration |

```mermaid
graph TB
    MAIN_APP["main.py<br/>Streamlit App"] --> MODE_SELECTOR["st.radio()<br/>Mode Selection"]
    
    MODE_SELECTOR --> CHAT_TAB["💬 Chat"]
    MODE_SELECTOR --> TOOL_TAB["🛠️ Tool"]
    MODE_SELECTOR --> CI_TAB["🧑‍💻 Code Interpreter"]
    
    CHAT_TAB --> DEMO_CHAT["demo_chat.main()<br/>Basic conversation"]
    TOOL_TAB --> DEMO_TOOL["demo_tool.main()<br/>Tool calling"]
    CI_TAB --> DEMO_CI["demo_ci.main()<br/>Code execution"]
    
    subgraph "Shared Parameters"
        TOP_P["top_p: 0.8"]
        TEMPERATURE["temperature: 0.95"]
        REPETITION_PENALTY["repetition_penalty: 1.1"]
        MAX_TOKENS["max_new_tokens: 256"]
    end
    
    subgraph "Session State"
        CHAT_HISTORY["st.session_state.chat_history"]
        TOOL_HISTORY["st.session_state.tool_history"]
        CI_HISTORY["st.session_state.ci_history"]
    end
    
    TOP_P --> DEMO_CHAT
    TOP_P --> DEMO_TOOL
    TOP_P --> DEMO_CI
    
    CHAT_HISTORY --> DEMO_CHAT
    TOOL_HISTORY --> DEMO_TOOL
    CI_HISTORY --> DEMO_CI
```

Sources: [composite_demo/main.py:70-101](), [composite_demo/main.py:26-28](), [composite_demo/main.py:31-43]()

## Tool Integration Demo

The tool demo (`demo_tool.py`) showcases ChatGLM3's function calling capabilities:

```mermaid
graph TB
    USER_QUERY["User Query"] --> TOOL_DETECTION["Model detects tool need<br/>&lt;|assistant|&gt; token"]
    TOOL_DETECTION --> TOOL_CALL_GEN["Generate tool call<br/>YAML format"]
    TOOL_CALL_GEN --> EXTRACT_CODE["extract_code()<br/>Parse tool arguments"]
    EXTRACT_CODE --> MANUAL_CHECK{"Manual Mode?"}
    
    MANUAL_CHECK -->|Yes| USER_INPUT["User provides result"]
    MANUAL_CHECK -->|No| DISPATCH_TOOL["dispatch_tool()<br/>Execute function"]
    
    DISPATCH_TOOL --> TOOL_RESULT["Tool execution result"]
    USER_INPUT --> TOOL_RESULT
    TOOL_RESULT --> OBSERVATION["&lt;|observation|&gt; token<br/>Result processing"]
    OBSERVATION --> CONTINUE_GENERATION["Continue model generation"]
    
    subgraph "Tool Registry"
        GET_TOOLS["get_tools()<br/>Available functions"]
        EXAMPLE_TOOL["get_current_weather<br/>Example tool definition"]
    end
    
    GET_TOOLS --> TOOL_DETECTION
    EXAMPLE_TOOL --> GET_TOOLS
```

Sources: [composite_demo/demo_tool.py:63-209](), [composite_demo/demo_tool.py:12-26](), [composite_demo/demo_tool.py:46-51]()

## Code Interpreter Integration

The code interpreter demo (`demo_ci.py`) integrates Jupyter kernel execution:

```mermaid
graph TB
    USER_REQUEST["User Code Request"] --> CI_DETECTION["Model generates code<br/>&lt;|assistant|&gt;interpreter"]
    CI_DETECTION --> CODE_EXTRACTION["extract_code()<br/>Parse code block"]
    CODE_EXTRACTION --> KERNEL_EXEC["CodeKernel.execute()<br/>Jupyter execution"]
    
    KERNEL_EXEC --> RESULT_TYPE{"Result Type"}
    RESULT_TYPE -->|text| TEXT_RESULT["Text output"]
    RESULT_TYPE -->|image| IMAGE_RESULT["b64_2_img()<br/>Image display"]
    RESULT_TYPE -->|error| ERROR_RESULT["clean_ansi_codes()<br/>Error formatting"]
    
    TEXT_RESULT --> OBSERVATION_TOKEN["&lt;|observation|&gt;<br/>Result injection"]
    IMAGE_RESULT --> OBSERVATION_TOKEN
    ERROR_RESULT --> OBSERVATION_TOKEN
    
    OBSERVATION_TOKEN --> CONTINUE_GEN["Continue generation"]
    
    subgraph "Jupyter Integration"
        KERNEL_MANAGER["jupyter_client.KernelManager<br/>Backend kernel"]
        BLOCKING_CLIENT["blocking_client()<br/>Code execution"]
        IPYKERNEL["IPYKERNEL='chatglm3-demo'<br/>Kernel name"]
    end
    
    KERNEL_MANAGER --> KERNEL_EXEC
    BLOCKING_CLIENT --> KERNEL_EXEC
    IPYKERNEL --> KERNEL_MANAGER
```

Sources: [composite_demo/demo_ci.py:224-345](), [composite_demo/demo_ci.py:24-154](), [composite_demo/demo_ci.py:156-199]()

## CLI Batch Processing

The batch CLI demo (`cli_batch_request_demo.py`) demonstrates efficient processing of multiple requests:

```mermaid
graph LR
    BATCH_QUERIES["List of queries<br/>batch_queries"] --> TOKENIZE["tokenizer()<br/>Batch tokenization"]
    TOKENIZE --> PADDING["padding='longest'<br/>Align sequences"]
    PADDING --> MODEL_GENERATE["model.generate()<br/>Batch generation"]
    
    MODEL_GENERATE --> DECODE_LOOP["Decode each output<br/>tokenizer.decode()"]
    DECODE_LOOP --> BATCH_RESPONSE["List of responses<br/>batched_response"]
    
    subgraph "Generation Parameters"
        MAX_LENGTH["max_length: 2048"]
        DO_SAMPLE["do_sample: True"]
        TOP_P_VAL["top_p: 0.8"]
        TEMPERATURE_VAL["temperature: 0.8"]
        EOS_TOKENS["eos_token_id<br/>[eos, &lt;|user|&gt;, &lt;|assistant|&gt;]"]
    end
    
    MAX_LENGTH --> MODEL_GENERATE
    DO_SAMPLE --> MODEL_GENERATE
    TOP_P_VAL --> MODEL_GENERATE
    TEMPERATURE_VAL --> MODEL_GENERATE
    EOS_TOKENS --> MODEL_GENERATE
```

Sources: [basic_demo/cli_batch_request_demo.py:11-59](), [basic_demo/cli_batch_request_demo.py:62-78]()

## Configuration and Dependencies

### Web Demo Dependencies

The composite demo requires specific dependencies for advanced features:

| Package | Purpose | Used In |
|---------|---------|---------|
| `huggingface_hub>=0.19.4` | Model downloading | All demos |
| `pillow>=10.1.0` | Image processing | Code interpreter |
| `pyyaml>=6.0.1` | Tool configuration | Tool demo |
| `ipykernel>=6.26.0` | Code execution | Code interpreter |
| `jupyter_client>=8.6.0` | Kernel management | Code interpreter |

### Model Configuration

Demo applications support flexible model loading through environment variables:

```mermaid
graph TD
    ENV_VARS["Environment Variables"] --> MODEL_PATH["MODEL_PATH<br/>Default: 'THUDM/chatglm3-6b'"]
    ENV_VARS --> TOKENIZER_PATH["TOKENIZER_PATH<br/>Default: MODEL_PATH"]
    ENV_VARS --> IPYKERNEL_VAR["IPYKERNEL<br/>Default: 'chatglm3-demo'"]
    
    MODEL_PATH --> ADAPTER_CHECK{"adapter_config.json<br/>exists?"}
    ADAPTER_CHECK -->|Yes| PEFT_LOAD["AutoPeftModelForCausalLM<br/>Load PEFT model"]
    ADAPTER_CHECK -->|No| STANDARD_LOAD["AutoModelForCausalLM<br/>Load base model"]
    
    PEFT_LOAD --> TOKENIZER_LOAD
    STANDARD_LOAD --> TOKENIZER_LOAD["AutoTokenizer.from_pretrained()"]
    
    IPYKERNEL_VAR --> KERNEL_MANAGER["KernelManager<br/>Code interpreter setup"]
```

Sources: [basic_demo/web_demo_gradio.py:43-45](), [basic_demo/web_demo_streamlit.py:18-19](), [composite_demo/demo_ci.py:17](), [basic_demo/web_demo_gradio.py:52-69]()

---

