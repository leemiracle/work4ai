<!-- source: DeepWiki mcp.deepwiki.com · repo mozilla-ai/llamafile · page 6 Multimodal Support (LLaVA) · fetched 2026-11-19 -->

# Multimodal Support (LLaVA)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llama.cpp.patches/llamafile-files/BUILD.mk](llama.cpp.patches/llamafile-files/BUILD.mk)
- [llamafile/BUILD.mk](llamafile/BUILD.mk)
- [tests/integration/tests/test_multimodal.py](tests/integration/tests/test_multimodal.py)

</details>



## Purpose and Scope

This document describes the multimodal vision-language capabilities in llamafile, implemented through the LLaVA (Large Language and Vision Assistant) architecture. This support enables language models to process and understand images by integrating a CLIP vision encoder with the LLaMA text model. The system processes images into embeddings that are combined with text tokens, allowing the model to answer questions about visual content.

In addition to the core inference engine, llamafile provides a rich interactive chatbot interface with multimodal support, including image uploading and data URI extraction. Integration tests verify these capabilities across CLI, TUI, and Server modes [tests/integration/tests/test_multimodal.py:1-173]().

For deep technical details on the image processing pipeline, see [Image Processing Pipeline](#6.1).

---

## Architecture Overview

The multimodal system consists of three main components: the CLIP vision encoder, a multimodal projector, and the LLaMA language model. Images are processed independently through CLIP to generate embeddings, which are then projected into LLaMA's embedding space and interleaved with text tokens for unified processing. The build system includes `clip.cpp` and specific multimodal tools to support these operations [llama.cpp.patches/llamafile-files/BUILD.mk:68](), [llamafile/BUILD.mk:48]().

### High-Level Component Diagram

```mermaid
graph TB
    subgraph Input["Input Layer"]
        IMG["Image File<br/>(JPG/PNG)"]
        TEXT["Text Prompt<br/>(string)"]
        URI["Data URI Extraction<br/>ApiBackend::build_content"]
    end
    
    subgraph Vision["Vision Processing"]
        STBI["stbi_load_from_memory<br/>(stb_image.h)"]
        PREP["clip_image_preprocess<br/>bicubic_resize + normalize"]
    end
    
    subgraph CLIP["CLIP Vision Encoder<br/>(clip.cpp)"]
        LAYERS["clip_layer structs<br/>Transformer Layers"]
        ATTN["ggml_mul_mat<br/>Attention"]
    end
    
    subgraph Integration["LLaMA Integration"]
        EMBED["llava_image_embed struct"]
        MTMD["mtmd_context g_mtmd"]
    end
    
    subgraph Chatbot["Chatbot Interface"]
        REPL["repl() loop<br/>chatbot_repl.cpp"]
        UPLOAD["on_upload command<br/>chatbot_file.cpp"]
        PENDING["g_pending_file_content"]
    end
    
    IMG --> UPLOAD
    UPLOAD --> STBI
    URI --> STBI
    STBI --> PREP
    PREP --> LAYERS
    LAYERS --> ATTN
    ATTN --> EMBED
    
    TEXT --> REPL
    REPL --> URI
    UPLOAD --> PENDING
    PENDING --> MTMD
    EMBED --> MTMD
```

**Sources:** [llamafile/chatbot_main.cpp:52-60](), [llamafile/chatbot_file.cpp:39-96](), [llamafile/chatbot_repl.cpp:154-210](), [llamafile/chatbot_api.cpp:58-102](), [llama.cpp.patches/llamafile-files/BUILD.mk:68]()

---

## Chatbot Multimodal Integration

The llamafile chatbot provides a user-friendly way to interact with multimodal models through both a Command Line Interface (CLI) and a REPL.

### Image Uploading and Handling
Users can provide images to the model using the `/upload` command in the REPL or by embedding data URIs in their text input.

| Feature | Implementation | Description |
|-----------|----------|---------|
| `/upload` Command | [llamafile/chatbot_file.cpp:39-96]() | Loads a local image file, displays it in the terminal, and queues it for the next prompt. |
| Data URI Handling | [llamafile/chatbot_api.cpp:58-102]() | `ApiBackend::build_content` parses input text for `data:image/` URIs and converts them to JSON `image_url` parts. |
| Pending Content | [llamafile/chatbot_main.cpp:60]() | Stores uploaded file content in `g_pending_file_content` until the user sends a message. |
| Image Placeholder | [llamafile/chatbot_main.cpp:84-87]() | Uses `IMAGE_PLACEHOLDER_TOKEN` (-31337) to mark image positions in the sequence. |

### Multimodal Context
The chatbot maintains a global multimodal context `g_mtmd` initialized during startup if the `--mmproj` flag is provided. This context is used by the `DirectBackend` to process images locally.

```mermaid
graph LR
    subgraph GlobalState["Global Multimodal State"]
        MTMD["mtmd_context *g_mtmd"]
        PARAMS["common_params *g_params"]
        PENDING["string g_pending_file_content"]
    end

    subgraph Logic["Processing Logic"]
        UPLOAD["on_upload()"]
        REPL["repl()"]
        API["ApiBackend::build_content()"]
    end

    UPLOAD -->|Updates| PENDING
    PENDING -->|Injected into| REPL
    API -->|Transforms URIs| REPL
    REPL -->|Uses| MTMD
```

**Sources:** [llamafile/chatbot_main.cpp:52-60](), [llamafile/chatbot_file.cpp:67-96](), [llamafile/chatbot_api.cpp:58-64]()

---

## Image Processing Pipeline (Summary)

The pipeline converts raw image bytes into high-dimensional vectors that the language model can understand. For a detailed breakdown of this process, see [Image Processing Pipeline](#6.1).

1.  **Loading**: Images are read from disk via `/upload` [llamafile/chatbot_file.cpp:56-60]() or extracted from data URIs [llamafile/chatbot_api.cpp:58-102]().
2.  **Preprocessing**: Images are resized and normalized using CLIP-specific parameters.
3.  **Encoding**: The CLIP Vision Transformer processes image patches through self-attention layers.
4.  **Projection**: A projector maps CLIP outputs to the LLaMA embedding dimension.
5.  **Interleaving**: Resulting image embeddings are inserted at the position of the image placeholder token [llamafile/chatbot_main.cpp:84-87]().

---

## Interactive Commands

The chatbot REPL includes specific commands to manage multimodal interactions and the conversation state.

| Command | Function | File Reference |
|---------|----------|----------------|
| `/upload FILE` | Shares a local image or text file with the assistant. | [llamafile/chatbot_file.cpp:39-96]() |
| `/clear` | Restarts the conversation, clearing the context window. | [llamafile/chatbot_comm.cpp:63-64]() |
| `/undo` | Erases the last exchange, restoring the conversation to the previous state. | [llamafile/chatbot_hist.cpp:181-194]() |
| `/forget` | Erases the oldest chat message to free up context space. | [llamafile/chatbot_hist.cpp:195-215]() |

**Sources:** [llamafile/chatbot_comm.cpp:33-87](), [llamafile/chatbot_hist.cpp:181-215](), [llamafile/chatbot_file.cpp:39-96]()

---

## Model Loading and Initialization

When running in multimodal mode, llamafile initializes both the LLM and the vision encoder.

1.  **GPU Initialization**: GPU support is initialized before loading models to ensure backends like Metal or CUDA are ready [llamafile/chatbot_main.cpp:125-138]().
2.  **Model Loading**: The main model is loaded via `llama_model_load_from_file` [llamafile/chatbot_main.cpp:189]().
3.  **Multimodal Context**: If a projector is provided via `--mmproj`, the `mtmd_context` is created to handle vision tasks [llamafile/chatbot_main.cpp:55]().
4.  **Compute Description**: The system identifies the active compute backend (e.g., "Apple Metal GPU") for logging [llamafile/chatbot_main.cpp:68-81]().

**Sources:** [llamafile/chatbot_main.cpp:55](), [llamafile/chatbot_main.cpp:68-81](), [llamafile/chatbot_main.cpp:125-189]()

---

## Child Pages

- [Image Processing Pipeline](#6.1) — Detailed documentation of image upload, base64 encoding, compression, CLIP vision encoder integration, and embedding generation.

---

