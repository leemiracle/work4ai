<!-- source: DeepWiki mcp.deepwiki.com · repo jingyaogong/minimind · page 7 Evaluation and Testing · fetched 2026-11-26 -->

# Evaluation and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eval_llm.py](eval_llm.py)
- [images/benchmark_radar.jpg](images/benchmark_radar.jpg)

</details>



This section covers the inference and evaluation capabilities of MiniMind models after training. The framework provides multiple interfaces for testing model performance, generating responses, and debugging model behavior through command-line tools, tool-use evaluation scripts, and interactive web interfaces.

For information about training models, see [Training Pipeline](#5). For deployment in production environments, see [Deployment](#8).

---

## Overview

MiniMind provides three primary evaluation interfaces:

1.  **Command-Line Interface** (`eval_llm.py`) - For programmatic testing, manual chat, and scripted workflows.
2.  **Tool Call Evaluation** (`eval_toolcall.py`) - For specialized testing of the model's function-calling and tool-use capabilities.
3.  **Web UI Demo** (`web_demo.py`) - For interactive chat sessions with a visual interface and real-time parameter tuning.

### Key Capabilities
- **Multi-Format Loading**: Supports native PyTorch checkpoints (`.pth`) and HuggingFace Transformers format [eval_llm.py:12-30]().
- **LoRA Integration**: Dynamic application of LoRA adapters to base models during inference via `apply_lora` and `load_lora` [eval_llm.py:24-26]().
- **Context Extension**: Support for YaRN-based RoPE scaling via the `inference_rope_scaling` flag to handle long-context extrapolation [eval_llm.py:41-41]().
- **Reasoning Support**: Toggleable "thinking" process for models trained with reasoning traces using the `open_thinking` parameter [eval_llm.py:45-45]().

---

## Evaluation System Architecture

The following diagram bridges the Natural Language interaction space with the underlying Code Entities used for evaluation.

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserPrompt["User Query / Prompt"]
        AssistantResponse["Assistant Text / <tool_call>"]
    end
    
    subgraph "Code Entity Space: Inference"
        CLI["eval_llm.py"]
        TOOL["eval_toolcall.py"]
        WEB["web_demo.py"]
        
        MODEL["MiniMindForCausalLM"]
        TOKEN["AutoTokenizer"]
        CONFIG["MiniMindConfig"]
        
        LORA_FUNC["apply_lora() / load_lora()"]
    end

    UserPrompt --> CLI
    UserPrompt --> TOOL
    UserPrompt --> WEB
    
    CLI --> MODEL
    TOOL --> MODEL
    WEB --> MODEL
    
    MODEL -.->|uses| CONFIG
    MODEL -.->|modified by| LORA_FUNC
    
    CLI --> TOKEN
    TOOL --> TOKEN
    
    MODEL --> AssistantResponse
```
**Evaluation Workflow: Model Loading to Response Generation**

Sources: [eval_llm.py:7-9](), [eval_llm.py:12-30]()

---

## Command-Line Interface (eval_llm.py)

The `eval_llm.py` script serves as the primary entry point for testing model weights. It supports two modes: **Automatic Test** (using a list of pre-defined `prompts`) and **Manual Input** (interactive chat) [eval_llm.py:51-70]().

### Core Functionality
- **Model Initialization**: The `init_model` function handles loading either local `.pth` weights or remote/Transformers weights, applying half-precision (`.half()`), and moving the model to the target device [eval_llm.py:12-30]().
- **Prompt Formatting**: Uses `tokenizer.apply_chat_template` to structure conversations, including the `open_thinking` flag for reasoning models [eval_llm.py:76-76]().
- **Streaming Inference**: Utilizes `TextStreamer` for real-time output display during `model.generate` [eval_llm.py:65-87]().

For detailed usage, arguments, and LoRA application steps, see [Command-Line Interface](#7.1).

Sources: [eval_llm.py:12-30](), [eval_llm.py:64-91]()

---

## Tool Call Evaluation (eval_toolcall.py)

Testing tool-use capabilities requires a more complex loop than standard chat. `eval_toolcall.py` automates the cycle of generating tool calls, executing them in a mock environment, and providing the observation back to the model.

### Tool Evaluation Logic
```mermaid
sequenceDiagram
    participant U as User Prompt
    participant M as MiniMind (model.generate)
    participant P as Parser (parse_tool_calls)
    participant E as Executor (execute_tool)

    U->>M: "What is the weather in Beijing?"
    M->>P: <tool_call>{'name': 'get_current_weather', ...}</tool_call>
    P->>E: JSON arguments
    E-->>M: <tool_response>{'temp': '22C', ...}</tool_response>
    M-->>U: "Beijing is currently 22C and sunny."
```
**Tool Execution Flow in eval_toolcall.py**

### Components
- **TOOLS Definition**: JSON schemas defining available functions for the model to invoke.
- **Mock Execution**: Provides simulated returns for tool calls to test the model's ability to integrate external data.
- **Tag Parsing**: Logic for identifying `<tool_call>` and `<tool_response>` tags within the conversation stream.

For details on tool schemas and the multi-turn execution loop, see [Tool Call Evaluation](#7.2).

Sources: [eval_llm.py:76-76]()

---

## Web UI Demo (web_demo.py)

The `web_demo.py` script provides a Streamlit-based graphical interface. It is designed for users who prefer interactive testing with visual feedback for reasoning processes and tool calls.

### Key Features
- **Interactive Sidebar**: Real-time adjustment of generation parameters like `temperature`, `top_p`, and `max_new_tokens`.
- **Reasoning Display**: Specifically handles models trained with `<think>` tags, rendering the "thought process" in a distinct UI block when `open_thinking` is enabled.
- **Tool Use Support**: Visual interface for selecting tools and viewing tool-call trajectories.

For instructions on setting up the Streamlit environment and using the UI features, see [Web UI Demo](#7.3).

Sources: [eval_llm.py:43-45]()

---

## Summary of Evaluation Parameters

| Parameter | Script | Default | Description |
|-----------|--------|---------|-------------|
| `--load_from` | `eval_llm.py` | `model` | Path to weights (native or transformers) [eval_llm.py:34]() |
| `--weight` | `eval_llm.py` | `full_sft` | Weight prefix (pretrain, sft, grpo, etc.) [eval_llm.py:36]() |
| `--temperature` | Both | `0.85` | Controls randomness of generation [eval_llm.py:43]() |
| `--historys` | `eval_llm.py` | `0` | Number of previous turns to include [eval_llm.py:46]() |
| `--open_thinking`| Both | `0` | Enables `<think>` tag generation [eval_llm.py:45]()

Sources: [eval_llm.py:33-49]()

---

