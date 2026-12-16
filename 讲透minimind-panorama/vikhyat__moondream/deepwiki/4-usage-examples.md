<!-- source: DeepWiki mcp.deepwiki.com · repo vikhyat/moondream · page 4 Usage Examples · fetched 2026-11-26 -->

# Usage Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gradio_demo.py](gradio_demo.py)
- [sample.py](sample.py)
- [webcam_gradio_demo.py](webcam_gradio_demo.py)

</details>



This document demonstrates practical applications and usage patterns for the Moondream vision-language model system. It covers the primary interfaces for interacting with Moondream models, including command-line tools, web-based demos, and streaming applications. These examples show how to integrate Moondream's multimodal capabilities into different application contexts.

For detailed information about the underlying model architecture, see [Core Architecture](#2). For finetuning and customization approaches, see [Finetuning](#6).

## Command Line Interface Usage

The primary command-line interface is provided through `sample.py`, which demonstrates basic image captioning and interactive question-answering workflows.

### Basic Image Captioning

The simplest usage pattern involves generating captions for static images using the `--caption` flag:

```bash
python sample.py --image path/to/image.jpg --caption
```

This mode loads the model, processes the image, and outputs a descriptive caption. The implementation uses the `Moondream.from_pretrained()` method to load the model and the `moondream.caption()` method for generation [sample.py:32-44]().

### Interactive Question Answering

For interactive sessions, the CLI provides a prompt-based interface where users can ask multiple questions about a single image:

```bash
python sample.py --image path/to/image.jpg
```

This initiates an interactive loop where users can type questions and receive streaming responses. The system maintains chat history to enable follow-up questions [sample.py:48-80]().

### CLI Architecture Flow

```mermaid
flowchart TD
    CLI["sample.py CLI"] --> ARG["argparse.ArgumentParser"]
    ARG --> DEVICE["detect_device()"]
    ARG --> MODEL["Moondream.from_pretrained()"]
    
    MODEL --> TOKENIZER["AutoTokenizer.from_pretrained()"]
    MODEL --> MOON["moondream instance"]
    
    MOON --> CAPTION["moondream.caption()"]
    MOON --> ENCODE["moondream.encode_image()"]
    
    ENCODE --> QA["moondream.answer_question()"]
    QA --> STREAM["TextIteratorStreamer"]
    STREAM --> THREAD["Threading for async output"]
    
    THREAD --> QUEUE["result_queue.get()"]
    QUEUE --> HISTORY["chat_history update"]
```

Sources: [sample.py:1-85]()

## Web Interface Demonstrations

The Gradio-based demos provide interactive web interfaces for demonstrating Moondream's capabilities through browser-based applications.

### Standard Gradio Demo

The main web demo (`gradio_demo.py`) offers a complete interface for image upload and question answering with visual annotation capabilities:

| Component | Function | Implementation |
|-----------|----------|----------------|
| Image Upload | `gr.Image(type="pil")` | PIL image processing |
| Text Input | `gr.Textbox(label="Input Prompt")` | Question/prompt entry |
| Response Display | `gr.Markdown(label="Response")` | Streaming text output |
| Bbox Annotation | `gr.Image(visible=False)` | Object detection visualization |

The demo includes bounding box extraction and visualization when the model outputs coordinate arrays [gradio_demo.py:55-84]().

### Webcam Streaming Demo

The webcam demo (`webcam_gradio_demo.py`) provides real-time processing of camera input:

```mermaid
flowchart LR
    WEBCAM["gr.Image(streaming=True)"] --> CHANGE["@img.change"]
    CHANGE --> GLOBAL["latest_img global"]
    
    PROMPT["gr.Textbox"] --> PCHANGE["@prompt.change"]  
    PCHANGE --> PGLOBAL["latest_prompt global"]
    
    LOAD["@demo.load"] --> LOOP["while True loop"]
    LOOP --> CHECK["latest_img check"]
    CHECK --> ANSWER["answer_question()"]
    ANSWER --> YIELD["yield text chunks"]
```

This architecture enables continuous processing of webcam frames with configurable prompts [webcam_gradio_demo.py:90-99]().

Sources: [gradio_demo.py:1-107](), [webcam_gradio_demo.py:1-102]()

## Core Integration Patterns

### Model Loading and Device Management

All usage examples follow a consistent pattern for model initialization and device detection:

```mermaid
graph TD
    ARGS["Command Line Args"] --> CPU["--cpu flag check"]
    CPU --> DETECT["detect_device()"]
    DETECT --> DEVICE["torch.device selection"]
    DETECT --> DTYPE["dtype assignment"]
    
    DEVICE --> LOAD["Moondream.from_pretrained()"]
    DTYPE --> LOAD
    LOAD --> TOKENIZER["AutoTokenizer.from_pretrained()"]
    LOAD --> EVAL["moondream.eval()"]
    
    EVAL --> READY["Model Ready for Inference"]
```

The device detection automatically selects optimal hardware (CUDA, MPS, or CPU) and corresponding data types [sample.py:19-39](), [gradio_demo.py:17-32]().

### Streaming Response Handling

Both CLI and web interfaces implement streaming responses using the `TextIteratorStreamer` pattern:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `TextIteratorStreamer` | Token-by-token output | `transformers.TextIteratorStreamer` |
| `Thread` | Async model execution | `threading.Thread` |
| `Queue` | Result collection | `queue.Queue` (CLI only) |
| Buffer management | Partial text handling | String concatenation |

This pattern enables responsive user interfaces that display partial results as they're generated [sample.py:54-80](), [gradio_demo.py:35-53]().

### Image Encoding and Question Processing

The core workflow across all interfaces follows this pattern:

```mermaid
sequenceDiagram
    participant USER as "User Interface"
    participant MODEL as "moondream instance" 
    participant ENCODE as "encode_image()"
    participant QA as "answer_question()"
    participant STREAM as "TextIteratorStreamer"
    
    USER->>MODEL: Load image
    MODEL->>ENCODE: Process PIL Image
    ENCODE->>MODEL: Return image_embeds
    
    USER->>MODEL: Submit question
    MODEL->>QA: image_embeds + question + tokenizer
    QA->>STREAM: Generate tokens
    STREAM->>USER: Yield text chunks
```

This sequence demonstrates the separation between image encoding (computationally expensive, done once) and question answering (can be repeated with the same image embeddings) [sample.py:46-84](), [gradio_demo.py:35-53]().

Sources: [sample.py:1-85](), [gradio_demo.py:1-107](), [webcam_gradio_demo.py:1-102]()

---

