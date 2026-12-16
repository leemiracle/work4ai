<!-- source: DeepWiki mcp.deepwiki.com · repo OpenBMB/MiniCPM · page 9 Demo Applications · fetched 2026-11-19 -->

# Demo Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/minicpm3/code_interpreter.gif](assets/minicpm3/code_interpreter.gif)
- [assets/minicpm3/eval_needle.jpeg](assets/minicpm3/eval_needle.jpeg)
- [assets/minicpm3/function_call.gif](assets/minicpm3/function_call.gif)
- [assets/minicpm4/benchmark.png](assets/minicpm4/benchmark.png)
- [demo/minicpm/hf_based_demo.py](demo/minicpm/hf_based_demo.py)
- [demo/minicpm/langchain_demo.py](demo/minicpm/langchain_demo.py)
- [demo/minicpm/mlx_based_demo.py](demo/minicpm/mlx_based_demo.py)
- [demo/minicpm/vllm_based_demo.py](demo/minicpm/vllm_based_demo.py)
- [demo/minicpm3/code_interpreter/code_interpreter.py](demo/minicpm3/code_interpreter/code_interpreter.py)
- [demo/minicpm3/code_interpreter/requirements.txt](demo/minicpm3/code_interpreter/requirements.txt)

</details>



This document covers the interactive demonstration applications that showcase MiniCPM model capabilities across different inference frameworks. These demos provide user-friendly interfaces for testing model performance, exploring features, and understanding integration patterns.

For information about production deployment and inference optimization, see [Inference and Deployment](#4). For advanced applications like function calling and code interpretation, see [Advanced Applications](#7).

## Overview

The MiniCPM repository includes several demonstration applications that provide interactive web interfaces for testing model capabilities. These demos are designed to showcase different inference frameworks and specialized features while maintaining consistent user experiences.

**Diagram: Demo Application to Code Entity Mapping**
```mermaid
graph TB
    subgraph "Demo Applications"
        HFDEMO["hf_based_demo.py<br/>Gradio + HuggingFace"]
        VLLMDEMO["vllm_based_demo.py<br/>Gradio + vLLM"] 
        MLXDEMO["mlx_based_demo.py<br/>MLX CLI Interface"]
        LANGCHAINDEMO["langchain_demo.py<br/>RAG Demo + Gradio"]
        CODEDEMO["code_interpreter.py<br/>Agent Demo"]
    end
    
    subgraph "Inference Backends"
        HF["AutoModelForCausalLM<br/>TextIteratorStreamer"]
        VLLM["LLM + SamplingParams"]
        MLX["mlx_lm.load + generate"]
        LANGCHAIN["MiniCPM_LLM + vectorstore"]
        VLLMCODE["LLM + execute_code"]
    end
    
    subgraph "User Interfaces"
        GRADIO["gr.Blocks + gr.Chatbot"]
        CLI["Command Line Chat"]
        RAGUI["File Upload + Query"]
        CODEUI["Automated Code Execution"]
    end
    
    HFDEMO --> HF
    VLLMDEMO --> VLLM
    MLXDEMO --> MLX
    LANGCHAINDEMO --> LANGCHAIN
    CODEDEMO --> VLLMCODE
    
    HF --> GRADIO
    VLLM --> GRADIO
    MLX --> CLI
    LANGCHAIN --> RAGUI
    VLLMCODE --> CODEUI
```

Sources: [demo/minicpm/hf_based_demo.py:1-251](), [demo/minicpm/vllm_based_demo.py:1-182](), [demo/minicpm/mlx_based_demo.py:1-43](), [demo/minicpm/langchain_demo.py:1-417](), [demo/minicpm3/code_interpreter/code_interpreter.py:1-186]()

## Framework-Specific Demo Implementations

### HuggingFace-Based Demo

The `hf_based_demo.py` provides a comprehensive Gradio interface using HuggingFace transformers with streaming support and multimodal capabilities.

| Component | Implementation | Purpose |
|-----------|---------------|---------|
| Model Loading | `AutoModelForCausalLM.from_pretrained()` | Load MiniCPM models with trust_remote_code [demo/minicpm/hf_based_demo.py:37]() |
| Tokenizer | `AutoTokenizer.from_pretrained()` | Handle chat template application [demo/minicpm/hf_based_demo.py:36]() |
| Streaming | `TextIteratorStreamer` | Real-time token generation [demo/minicpm/hf_based_demo.py:80]() |
| Multimodal | `check_model_v()` + `Image.open()` | Support for MiniCPMV vision models [demo/minicpm/hf_based_demo.py:42-55]() |

**Diagram: HuggingFace Demo Logic Flow**
```mermaid
graph TB
    subgraph "hf_based_demo.py Components"
        PARSER["parser = argparse.ArgumentParser()"]
        TOKENIZER["tokenizer = AutoTokenizer.from_pretrained()"]
        MODEL["model = AutoModelForCausalLM.from_pretrained()"]
        CHECKER["check_model_v()"]
    end
    
    subgraph "Generation Functions"
        HFGEN["hf_gen(dialog, top_p, temperature, repetition_penalty, max_dec_len)"]
        HFVGEN["hf_v_gen() # Vision model support"]
        GENERATE["generate(chat_history, query, ...)"]
        REGENERATE["regenerate(chat_history, ...)"]
    end
    
    subgraph "Gradio Interface"
        BLOCKS["gr.Blocks(theme='soft')"]
        CHATBOT["gr.Chatbot(bubble_full_width=False)"]
        SLIDERS["top_p, temperature, repetition_penalty, max_dec_len"]
        IMGUPLOAD["gr.Image(type='filepath')"]
    end
    
    PARSER --> TOKENIZER
    PARSER --> MODEL
    MODEL --> CHECKER
    
    TOKENIZER --> HFGEN
    MODEL --> HFGEN
    CHECKER --> HFVGEN
    
    HFGEN --> GENERATE
    HFVGEN --> GENERATE
    GENERATE --> REGENERATE
    
    GENERATE --> BLOCKS
    CHATBOT --> BLOCKS
    SLIDERS --> BLOCKS
    IMGUPLOAD --> BLOCKS
```

Sources: [demo/minicpm/hf_based_demo.py:16-64](), [demo/minicpm/hf_based_demo.py:66-98](), [demo/minicpm/hf_based_demo.py:100-129]()

### vLLM-Based Demo

The `vllm_based_demo.py` implements high-throughput inference using vLLM with optimized sampling parameters and batch processing.

Key implementation details:
- **Model Initialization**: Uses `LLM()` class with `tensor_parallel_size=1` and `gpu_memory_utilization=0.9` [demo/minicpm/vllm_based_demo.py:31-38]().
- **Sampling Configuration**: Comprehensive `SamplingParams` with stop tokens like `<|im_end|>` and length penalties [demo/minicpm/vllm_based_demo.py:60-79]().
- **Chat Template**: Applies tokenizer chat template with `add_generation_prompt=False` [demo/minicpm/vllm_based_demo.py:58]().

Sources: [demo/minicpm/vllm_based_demo.py:29-39](), [demo/minicpm/vllm_based_demo.py:45-82]()

### MLX-Based Demo

The `mlx_based_demo.py` provides a command-line interface optimized for Apple Silicon using the MLX framework. It utilizes the `mlx_lm` library for model loading and generation [demo/minicpm/mlx_based_demo.py:21]().

- **Template**: Uses `jinja2.Template` to format messages for the MiniCPM-2B-sft model [demo/minicpm/mlx_based_demo.py:29-30]().
- **Loop**: An interactive `while True` loop handles user input and model responses [demo/minicpm/mlx_based_demo.py:32-39]().

Sources: [demo/minicpm/mlx_based_demo.py:24-42]()

## RAG and Advanced Demos

### LangChain RAG Demo

The `langchain_demo.py` implements a complete Retrieval-Augmented Generation system with document processing and vector search capabilities.

| Component | Class/Function | Purpose |
|-----------|---------------|---------|
| Custom LLM | `MiniCPM_LLM(LLM)` | LangChain-compatible wrapper [demo/minicpm/langchain_demo.py:115]() |
| Document Loading | `load_documents()` | PDF/TXT file processing [demo/minicpm/langchain_demo.py:208]() |
| Text Splitting | `RecursiveCharacterTextSplitter` | Chunk documents [demo/minicpm/langchain_demo.py:237]() |
| Vector Store | `Chroma.from_documents()` | Embedding storage [demo/minicpm/langchain_demo.py:246]() |

**Diagram: LangChain RAG System Data Flow**
```mermaid
graph TB
    subgraph "langchain_demo.py Architecture"
        MINICPMLLM["class MiniCPM_LLM(LLM)"]
        LOADDOCS["load_documents(file_paths)"]
        EMBEDMODELS["HuggingFaceBgeEmbeddings(model_name=args.encode_model)"]
        VECTORSTORE["Chroma.from_documents(texts, embedding_models)"]
    end
    
    subgraph "Document Processing Pipeline"
        PDFLOADER["PyPDFLoader(file_path) / TextLoader(file_path)"]
        TEXTSPLITTER["RecursiveCharacterTextSplitter(chunk_size=256, chunk_overlap=50)"]
        CLEANTEXT["clean_text(doc[0].page_content)"]
        EMBEDDINGS["embed_documents(documents, embedding_models)"]
    end
    
    subgraph "Query Processing"
        SIMILARITY["vectorstore.similarity_search(query, k=5)"]
        ANALYSISLINKS["analysis_links(docs)"]
        PROMPTTEMPLATE["create_prompt_template()"]
        RAGCHAIN["rag_chain.invoke({'context': all_links, 'question': query})"]
    end
    
    LOADDOCS --> PDFLOADER
    PDFLOADER --> CLEANTEXT
    CLEANTEXT --> TEXTSPLITTER
    TEXTSPLITTER --> EMBEDDINGS
    EMBEDMODELS --> EMBEDDINGS
    EMBEDDINGS --> VECTORSTORE
    
    VECTORSTORE --> SIMILARITY
    SIMILARITY --> ANALYSISLINKS
    PROMPTTEMPLATE --> RAGCHAIN
    ANALYSISLINKS --> RAGCHAIN
    MINICPMLLM --> RAGCHAIN
```

Sources: [demo/minicpm/langchain_demo.py:115-204](), [demo/minicpm/langchain_demo.py:208-278]()

### Code Interpreter Demo

The `code_interpreter.py` implements an AI agent with Python code execution capabilities using a vLLM backend [demo/minicpm3/code_interpreter/code_interpreter.py:10-115]().

- **Code Execution**: The `execute_code(code)` function uses `contextlib.redirect_stdout` and `exec()` to run generated Python code safely [demo/minicpm3/code_interpreter/code_interpreter.py:58-79]().
- **Agent Logic**: The `process(model_path)` function manages the turn-based loop (up to `max_turns=5`), extracting code via regex and feeding execution results back to the model [demo/minicpm3/code_interpreter/code_interpreter.py:141-183]().

Sources: [demo/minicpm3/code_interpreter/code_interpreter.py:12-186]()

## Configuration and Usage Patterns

### Common Configuration Parameters

All demos support standardized configuration through command-line arguments:

| Parameter | Purpose | Default | Supported Demos |
|-----------|---------|---------|-----------------|
| `--model_path` | Model identifier or local path | varies | All |
| `--torch_dtype` | Precision for inference | `"bfloat16"` | HF, vLLM [demo/minicpm/hf_based_demo.py:18](), [demo/minicpm/vllm_based_demo.py:10]() |
| `--server_name` | Gradio server host | `"127.0.0.1"` | HF, vLLM [demo/minicpm/hf_based_demo.py:19](), [demo/minicpm/vllm_based_demo.py:11]() |
| `--server_port` | Gradio server port | `7860` | HF, vLLM [demo/minicpm/hf_based_demo.py:20](), [demo/minicpm/vllm_based_demo.py:12]() |
| `--max_tokens` | Maximum generation length | `2048` | vLLM [demo/minicpm/vllm_based_demo.py:13]() |

### Interactive Features

The Gradio-based demos provide consistent user interface components:
- **Chat Interface**: `gr.Chatbot()` with bubble display and conversation history [demo/minicpm/vllm_based_demo.py:168]().
- **Parameter Controls**: Sliders for `top_p`, `temperature`, and `max_dec_len` [demo/minicpm/vllm_based_demo.py:164-166]().
- **Action Buttons**: `Submit`, `Clear`, `Regenerate`, and `Reverse` for conversation management [demo/minicpm/vllm_based_demo.py:171-174]().

**Diagram: Gradio UI Component Interaction**
```mermaid
graph TB
    subgraph "Common UI Components"
        CHATBOT["gr.Chatbot(bubble_full_width=False, height=400)"]
        USERINPUT["gr.Textbox(label='User', placeholder='Input your query here!', lines=8)"]
        SLIDERS["gr.Slider() # top_p, temperature, repetition_penalty, max_dec_len"]
        BUTTONS["gr.Button() # Submit, Clear, Regenerate, Reverse"]
    end
    
    subgraph "Event Handlers"
        SUBMITCLICK["submit.click(generate, inputs=[...], outputs=[...])"]
        CLEARCLICK["clear.click(clear_history, inputs=[], outputs=[chatbot])"]
        REGENCLICK["regen.click(regenerate, inputs=[...], outputs=[...])"]
        REVERSECLICK["reverse.click(reverse_last_round, inputs=[chatbot], outputs=[chatbot])"]
    end
    
    subgraph "Core Functions"
        GENERATEFUNC["generate(chat_history, query, top_p, temperature, repetition_penalty, max_dec_len)"]
        CLEARFUNC["clear_history() -> []"]
        REGENFUNC["regenerate(chat_history, ...) # Re-run last query"]
        REVERSEFUNC["reverse_last_round(chat_history) -> chat_history[:-1]"]
    end
    
    BUTTONS --> SUBMITCLICK
    BUTTONS --> CLEARCLICK
    BUTTONS --> REGENCLICK
    BUTTONS --> REVERSECLICK
    
    SUBMITCLICK --> GENERATEFUNC
    CLEARCLICK --> CLEARFUNC
    REGENCLICK --> REGENFUNC
    REVERSECLICK --> REVERSEFUNC
```

Sources: [demo/minicpm/hf_based_demo.py:221-251](), [demo/minicpm/vllm_based_demo.py:158-182](), [demo/minicpm/vllm_based_demo.py:136-155]()

---

