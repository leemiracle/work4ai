<!-- source: DeepWiki mcp.deepwiki.com · repo ymcui/Chinese-LLaMA-Alpaca · extra page Gradio Web Interface · fetched 2026-11-19 -->

# Gradio Web Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [SHA256.md](SHA256.md)
- [data/README.md](data/README.md)
- [notebooks/README.md](notebooks/README.md)
- [notebooks/gradio_web_demo.ipynb](notebooks/gradio_web_demo.ipynb)
- [pics/banner.png](pics/banner.png)
- [pics/models.png](pics/models.png)
- [pics/screencast.gif](pics/screencast.gif)
- [scripts/crawl_prompt.py](scripts/crawl_prompt.py)
- [scripts/inference/gradio_demo.py](scripts/inference/gradio_demo.py)

</details>



This document covers the Gradio web interface implementation for Chinese-LLaMA-Alpaca models. The interface provides an interactive web-based chat experience for engaging with the Chinese Alpaca instruction-tuned models. For information about other inference methods, see [Transformers Inference](#2.3.1) or [OpenAI API Server](#2.3.3).

## Overview

The Gradio web interface creates a user-friendly chat interface that allows users to interact with Chinese Alpaca models directly in their browser. It provides real-time streaming responses and customizable generation parameters while requiring minimal setup.

```mermaid
flowchart TD
    subgraph "User Interface"
        UI["Gradio Web UI"]
        Params["Generation Parameters"]
        Chat["Chat History"]
    end
    
    subgraph "Model Backend"
        TokenProcess["Tokenizer"]
        ModelInf["LLaMA Model Inference"]
        StreamGen["Streaming Generation"]
    end
    
    User("User") --> UI
    UI --> TokenProcess
    Params --> ModelInf
    TokenProcess --> ModelInf
    ModelInf --> StreamGen
    StreamGen --> Chat
    Chat --> User
    
    class User person
```

Sources: [scripts/inference/gradio_demo.py:288-378]()

## Installation and Setup

### Prerequisites

- Python 3.8+
- PyTorch
- Transformers library
- PEFT library
- Gradio
- A merged model (see [Model Merging](#2.2))

### Setup Instructions

1. Install required dependencies:
```bash
pip install -r requirements.txt
pip install peft==0.3.0
pip install gradio
pip install sentencepiece
```

2. Run the web interface script with a path to your base model and LoRA weights:
```bash
python scripts/inference/gradio_demo.py --base_model /path/to/base_model --lora_model /path/to/lora_model
```

Sources: [scripts/inference/gradio_demo.py:16-54](), [notebooks/gradio_web_demo.ipynb:74-78](), [notebooks/gradio_web_demo.ipynb:131-133]()

## Usage and Configuration

### Command-line Arguments

The web interface supports various configuration options:

| Argument | Description | Default |
|----------|-------------|---------|
| `--base_model` | Path to the base model (required) | None |
| `--lora_model` | Path to the LoRA model | None |
| `--tokenizer_path` | Path to the tokenizer | Auto-detected |
| `--gpus` | GPU devices to use | "0" |
| `--share` | Share Gradio domain name | True |
| `--port` | Port for the Gradio demo | 19324 |
| `--max_memory` | Maximum input prompt length | 256 |
| `--load_in_8bit` | Use 8-bit quantization | False |
| `--only_cpu` | Use only CPU for inference | False |
| `--alpha` | Scaling factor for NTK method | "1.0" |

Sources: [scripts/inference/gradio_demo.py:16-54]()

### User Interface Components

The interface consists of the following elements:

1. **Chat Area**: Displays conversation history
2. **Input Text Box**: For entering user messages
3. **Submit Button**: Sends the message
4. **Clear History Button**: Resets the conversation
5. **Generation Parameters**:
   - Maximum New Token Length: Controls response length
   - Top P: Controls diversity via nucleus sampling
   - Temperature: Controls randomness
   - Top K: Limits vocabulary for next token selection
   - Do Sample: Enables random sampling
   - Repetition Penalty: Reduces repetition in generated text

```mermaid
flowchart TB
    subgraph "Gradio Interface Components"
        Chat["Chat History Display"]
        Input["User Input Text Area"]
        Submit["Submit Button"]
        Clear["Clear History Button"]
        
        subgraph "Generation Parameters"
            MaxToken["Maximum New Token Length"]
            TopP["Top P Value"]
            Temp["Temperature"]
            TopK["Top K Value"]
            Sample["Do Sample Checkbox"]
            RepPen["Repetition Penalty"]
        end
    end
    
    User("User") --> Input
    Input --> Submit
    Submit --> ModelProcess("Model Processing")
    ModelProcess --> Chat
    Clear --> ResetChat("Reset Chat History")
    
    MaxToken --> ModelProcess
    TopP --> ModelProcess
    Temp --> ModelProcess
    TopK --> ModelProcess
    Sample --> ModelProcess
    RepPen --> ModelProcess
    
    Chat --> User
    
    class User person
```

Sources: [scripts/inference/gradio_demo.py:289-335]()

## Technical Implementation

### System Architecture

The Gradio web interface integrates with the Chinese-LLaMA-Alpaca models through a series of components that handle model loading, text generation, and user interaction.

```mermaid
flowchart TD
    subgraph "Gradio Demo Application"
        Setup["setup()"] 
        UserFn["user()"]
        Predict["predict()"]
        ResetInput["reset_user_input()"]
        ResetState["reset_state()"]
        GenPrompt["generate_prompt()"]
    end
    
    subgraph "Model Management"
        ModelLoad["LlamaForCausalLM.from_pretrained()"]
        TokenizerLoad["LlamaTokenizer.from_pretrained()"]
        PeftLoad["PeftModel.from_pretrained()"]
        CacheClearing["clear_torch_cache()"]
    end
    
    subgraph "Generation System"
        Stream["Stream (StoppingCriteria)"]
        Iterator["Iteratorize"]
        ModelGen["model.generate()"]
    end
    
    Setup --> ModelLoad
    Setup --> TokenizerLoad
    Setup --> PeftLoad
    
    UserFn --> Predict
    Predict --> GenPrompt
    Predict --> ModelGen
    ModelGen --> Stream
    Stream --> Iterator
    
    ResetInput --> UserFn
    ResetState --> UserFn
    
    CacheClearing --> ModelGen
    
    Iterator --"token stream"--> ChatUI["Gradio Chat UI"]
```

Sources: [scripts/inference/gradio_demo.py:73-121](), [scripts/inference/gradio_demo.py:147-212](), [scripts/inference/gradio_demo.py:221-281]()

### Key Components

1. **Model Initialization (`setup`)**:
   - Loads the base model and tokenizer
   - Applies LoRA weights if specified
   - Handles vocabulary resizing if needed
   - Sets up device mapping (CPU/GPU)

2. **User Interaction (`user`, `reset_user_input`, `reset_state`)**:
   - Manages user inputs and chatbot state
   - Formats input for the model

3. **Prompt Generation (`generate_prompt`)**:
   - Creates the final prompt by combining instruction and user input

4. **Text Generation (`predict`)**:
   - Manages generation parameters
   - Calls the model for text generation
   - Handles output processing

5. **Streaming Mechanism (`Stream`, `Iteratorize`)**:
   - Enables real-time token streaming to the UI
   - Implements custom stopping criteria for generation

Sources: [scripts/inference/gradio_demo.py:73-121](), [scripts/inference/gradio_demo.py:124-144](), [scripts/inference/gradio_demo.py:147-212](), [scripts/inference/gradio_demo.py:221-281]()

## Generation Process Flow

The following diagram illustrates the complete flow of text generation in the Gradio web interface:

```mermaid
sequenceDiagram
    participant User
    participant GradioUI as "Gradio UI"
    participant UserFn as "user() Function"
    participant PredictFn as "predict() Function"
    participant ModelGen as "model.generate()"
    participant Streaming as "Streaming System"
    
    User->>GradioUI: Input message
    GradioUI->>UserFn: Process input
    UserFn->>GradioUI: Update UI (show user message)
    UserFn->>PredictFn: Submit for generation
    
    PredictFn->>PredictFn: Format prompt
    PredictFn->>PredictFn: Set generation parameters
    PredictFn->>ModelGen: Request text generation
    
    ModelGen->>Streaming: Generate with callback
    
    loop For each token
        Streaming->>PredictFn: Yield next token
        PredictFn->>GradioUI: Update response in real-time
        GradioUI->>User: Display partial response
    end
    
    PredictFn->>GradioUI: Complete generation
    GradioUI->>User: Show final response
```

Sources: [scripts/inference/gradio_demo.py:221-281](), [scripts/inference/gradio_demo.py:347-373]()

## Running in Google Colab

For users without local GPU resources, the Gradio interface can be run in Google Colab. The project provides a notebook (`notebooks/gradio_web_demo.ipynb`) that:

1. Clones the repository
2. Installs required dependencies
3. Downloads model weights from Hugging Face
4. Launches the Gradio interface with appropriate parameters

This allows users to experience the Chinese-LLaMA-Alpaca models without local hardware requirements.

Sources: [notebooks/gradio_web_demo.ipynb]()

## Troubleshooting

### Common Issues

1. **Out of Memory Errors**:
   - Try using `--load_in_8bit` for quantization
   - Reduce model size (e.g., use 7B instead of 13B)
   - Add `--only_cpu` flag (slower but requires less VRAM)

2. **Model Loading Errors**:
   - Ensure you're using the correct paths for base model and LoRA weights
   - Verify SHA256 checksums of downloaded model files (see [SHA256.md]())

3. **Poor Generation Quality**:
   - Ensure you're using the Alpaca model (not base LLaMA) for instruction following
   - Adjust generation parameters (temperature, top_p, etc.)
   - For better responses, consider using Pro version models which are optimized for longer outputs

Sources: [README.md:106-108](), [README.md:192-199](), [SHA256.md]()

## Integration with Other Components

The Gradio web interface is one part of the larger Chinese-LLaMA-Alpaca ecosystem, specifically designed for interactive chat-based use of the instruction-tuned Alpaca models.

```mermaid
flowchart TD
    subgraph "Inference Methods"
        GradioWeb["Gradio Web Interface"]
        TransInf["Transformers Inference"]
        OpenAIAPI["OpenAI API Server"]
        LlamaCPP["llama.cpp"]
        WebUI["text-generation-webui"]
        LC["LangChain Integration"]
    end
    
    subgraph "Model Types"
        LLaMA["Chinese-LLaMA\n(Base Models)"]
        Alpaca["Chinese-Alpaca\n(Instruction Models)"]
    end
    
    subgraph "Deployment Options"
        CPUDeploy["CPU Deployment"]
        GPUDeploy["GPU Deployment"]
        Quantized["Quantized Models"]
    end
    
    Alpaca --> GradioWeb
    LLaMA -.-> |"Not optimal for"| GradioWeb
    
    CPUDeploy --> GradioWeb
    GPUDeploy --> GradioWeb
    Quantized --> GradioWeb
    
    GradioWeb --- TransInf
    GradioWeb --- OpenAIAPI
    GradioWeb --- LlamaCPP
    GradioWeb --- WebUI
    GradioWeb --- LC
```

Sources: [README.md:96-108](), [README.md:186-208]()

The Gradio web interface is specifically optimized for interaction with Chinese Alpaca models, providing a chat-like experience similar to ChatGPT. It's not recommended for use with base LLaMA models, which are better suited for text continuation rather than instruction following.

---

