<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/onnxruntime-genai · page 6 Examples and Tutorials · fetched 2026-11-26 -->

# Examples and Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmark/python/README](benchmark/python/README)
- [docs/RuntimeOptions.md](docs/RuntimeOptions.md)
- [examples/c/.gitignore](examples/c/.gitignore)
- [examples/c/CMakeLists.txt](examples/c/CMakeLists.txt)
- [examples/c/README.md](examples/c/README.md)
- [examples/c/src/whisper.cpp](examples/c/src/whisper.cpp)
- [examples/csharp/README.md](examples/csharp/README.md)
- [examples/python/README.md](examples/python/README.md)

</details>



This page provides an overview of the practical examples and tutorials available in the ONNX Runtime GenAI repository. These examples demonstrate how to use the library across different programming languages (Python, C#, and C/C++) for various use cases including text generation, question answering, chat applications, and multimodal scenarios.

## Overview of Examples

ONNX Runtime GenAI includes example applications that demonstrate how to use the library effectively with popular models like Phi, Llama, Qwen, and Whisper. These examples cover a range of scenarios from simple text generation to complex multimodal interactions with vision and audio models.

### Natural Language to Code Entity Mapping
The following diagram bridges conceptual user actions to the specific code entities and files that implement them across the examples.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        chat["'Maintain a conversation'"]
        qa["'Ask a single question'"]
        batch["'Process multiple prompts'"]
        mm["'Analyze images/audio'"]
        speech["'Transcribe speech'"]
    end
    
    subgraph "Code Entity Space"
        chat_impl["model-chat.py / ModelChat.csproj / model_chat.cpp"]
        qa_impl["model-qa.py / model_qa.cpp"]
        batch_impl["model-generate.py"]
        mm_impl["model-mm.py / ModelMM.csproj / model_mm.cpp"]
        speech_impl["whisper.py / nemotron_speech.py / whisper.cpp / nemotron_speech.cpp"]
        
        common["common.py / Common.cs / common.cpp"]
        api["ort_genai.Model / ort_genai.Generator"]
    end
    
    chat --> chat_impl
    qa --> qa_impl
    batch --> batch_impl
    mm --> mm_impl
    speech --> speech_impl
    
    chat_impl & qa_impl & batch_impl & mm_impl & speech_impl -.-> common
    common -.-> api
```
Sources: [examples/python/model-qa.py](), [examples/python/model-chat.py](), [examples/python/model-generate.py](), [examples/python/model-mm.py](), [examples/c/src/whisper.cpp](), [examples/csharp/README.md](), [examples/c/src/nemotron_speech.cpp](), [examples/python/nemotron_speech.py]()

## Typical Workflow

Most examples follow a common workflow pattern, regardless of programming language, centered around the `og.Generator` lifecycle.

```mermaid
sequenceDiagram
    participant User
    participant App as "Application"
    participant Model as "ort_genai.Model"
    participant Tokenizer as "ort_genai.Tokenizer"
    participant Params as "ort_genai.GeneratorParams"
    participant Generator as "ort_genai.Generator"
    
    User->>App: Input prompt
    App->>Model: Create(model_path)
    App->>Tokenizer: Create(Model)
    App->>Params: Create(Model)
    App->>Params: SetSearchOption(...)
    App->>Generator: Create(Model, Params)
    App->>Tokenizer: Encode(text)
    App->>Generator: SetInputs(inputs)
    
    loop !Generator.IsDone()
        Generator->>Generator: GenerateNextToken()
        Generator->>App: Get
        App->>User: Decode & Stream
    end
```
Sources: [examples/python/model-qa.py:32-139](), [examples/python/model-chat.py:22-138](), [examples/python/model-generate.py:35-77](), [examples/c/src/whisper.cpp:51-63]()

## Python Examples

Python examples serve as the primary reference for feature implementation, including advanced features like **Guidance** and **Tool Calling**.

*   **Question Answering (`model-qa.py`)**: Demonstrates a single interaction loop without history preservation. [examples/python/model-qa.py:71-163]().
*   **Chat Application (`model-chat.py`)**: Implements multi-turn conversations by maintaining the `ort_genai.Generator` state and utilizing `generator.rewind_to()` for history management. [examples/python/model-chat.py:89-153]().
*   **Multimodal (`model-mm.py`)**: Uses the `MultiModalProcessor` to handle interleaved text, images, and audio. [examples/python/model-mm.py:47-133]().
*   **Batch Generation (`model-generate.py`)**: Showcases `tokenizer.encode_batch()` and simultaneous sequence generation. [examples/python/model-generate.py:55-83]().
*   **Speech Examples (`whisper.py`, `nemotron_speech.py`)**: Demonstrate audio transcription using `ort_genai.MultiModalProcessor` for Whisper and Nemotron Speech models.
*   **Engine Examples (`engine/`)**: Illustrate continuous batching and tool calling with the `ort_genai.Engine` API. [examples/python/engine/tool-calling.py]()

For details, see [Python Examples](#6.1).

## C# Examples

The C# examples are organized into distinct projects within the `examples/csharp` directory, focusing on .NET integration.

*   **ModelChat & ModelMM**: Managed implementations of the chat and multimodal workflows. [examples/csharp/README.md:20-32]().
*   **NemotronSpeech**: Demonstrates streaming speech transcription with the Nemotron Speech model.
*   **AI Integration**: Demonstrates the `OnnxRuntimeGenAIChatClient` which integrates with `Microsoft.Extensions.AI` for standardized AI service consumption in C#.
*   **Tool Calling**: Provides examples for JSON Schema and Lark Grammar constraints via `GeneratorParams`. [examples/csharp/README.md:79-87]().

For details, see [C# Examples](#6.2).

## C++ Examples

C++ examples provide the highest performance and lowest-level access, demonstrating both the C++ RAII wrapper (`ort_genai.h`) and the raw C API (`ort_genai_c.h`).

*   **Build System**: Uses a unified `CMakeLists.txt` that handles dependencies like `nlohmann_json` and `CLI11`. [examples/c/CMakeLists.txt:6-22]().
*   **Core Examples (`model_qa.cpp`, `model_chat.cpp`, `model_mm.cpp`)**: Implement question answering, chat, and multimodal interactions. [examples/c/README.md:67-101]()
*   **Speech Processing (`whisper.cpp`, `nemotron_speech.cpp`)**: Detailed implementations for Whisper and Nemotron Speech (streaming ASR). [examples/c/src/whisper.cpp:13-75]().
*   **Runtime Control**: Demonstrates dynamic features like `terminate_session` to abort generation mid-loop. [docs/RuntimeOptions.md:5-16]().

For details, see [C++ Examples](#6.3).

## Cross-Language Feature Support

| Feature | Python | C# | C++ |
| :--- | :---: | :---: | :---: |
| **Streaming Output** | Yes | Yes | Yes |
| **Multimodal (Vision/Audio)** | Yes | Yes | Yes |
| **Tool Calling / Guidance** | Yes | Yes | Yes |
| **Batching** | Yes | Yes | Yes |
| **Runtime Profiling** | Yes | Yes | Yes |
| **Nemotron Speech** | Yes | Yes | Yes |

Sources: [examples/python/common.py:13-23](), [docs/RuntimeOptions.md:17-39](), [examples/c/README.md:103-118](), [examples/csharp/README.md:72-87](), [examples/python/nemotron_speech.py](), [examples/c/src/nemotron_speech.cpp]()

---

