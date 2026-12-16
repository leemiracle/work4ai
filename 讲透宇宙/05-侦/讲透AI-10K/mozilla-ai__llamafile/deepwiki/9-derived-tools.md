<!-- source: DeepWiki mcp.deepwiki.com · repo mozilla-ai/llamafile · page 9 Derived Tools · fetched 2026-11-19 -->

# Derived Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [diffusionfile/BUILD.mk](diffusionfile/BUILD.mk)
- [tests/transcribefile_smoke.sh](tests/transcribefile_smoke.sh)
- [transcribe.cpp.patches/llamafile-files/BUILD.mk](transcribe.cpp.patches/llamafile-files/BUILD.mk)
- [transcribefile/BUILD.mk](transcribefile/BUILD.mk)
- [transcribefile/main.cpp](transcribefile/main.cpp)
- [whisperfile/BUILD.mk](whisperfile/BUILD.mk)
- [whisperfile/whisperfile.cpp](whisperfile/whisperfile.cpp)

</details>



The llamafile framework extends beyond text-based Large Language Models (LLMs). By leveraging the same core technologies—**Cosmopolitan Libc**, **GGML**, and the **Actually Portable Executable (APE)** format—the project provides a family of specialized tools for speech-to-text transcription and image generation.

These tools share the llamafile philosophy: they are distributed as single-file executables that run on multiple platforms (Linux, macOS, Windows, etc.) with high-performance CPU and GPU acceleration.

### Overview of the Tool Family

| Tool | Core Engine | Primary Function | Key Features |
| :--- | :--- | :--- | :--- |
| **whisperfile** | `whisper.cpp` | Speech-to-Text | HTTP Server, real-time streaming, CLI. |
| **transcribefile** | `transcribe.cpp` | Multi-model Transcription | Supports 16+ model families (Parakeet, Canary, etc.). |
| **diffusionfile** | `stable-diffusion.cpp` | Image Generation | CLI-based image generation with GPU support. |

The relationship between the shared llamafile infrastructure and these derived tools is illustrated below:

**System Component Relationship**
```mermaid
graph TD
    subgraph "Core_Infrastructure"
        [o/MODE/llamafile/llamafile.o]
        [o/MODE/llamafile/gpu.a]
        [o/MODE/llamafile/zip.o]
        [o/MODE/llamafile/check_cpu.o]
    end

    subgraph "Derived_Tools"
        [whisperfile]
        [transcribefile]
        [diffusionfile]
    end

    [whisperfile] --> [o/MODE/llamafile/llamafile.o]
    [whisperfile] --> [o/MODE/llamafile/gpu.a]
    
    [transcribefile] --> [o/MODE/llamafile/llamafile.o]
    [transcribefile] --> [o/MODE/llamafile/gpu.a]

    [diffusionfile] --> [o/MODE/llamafile/llamafile.o]
    [diffusionfile] --> [o/MODE/llamafile/gpu.a]

    [whisperfile] -.-> |"wraps"| [whisper_cli_main]
    [transcribefile] -.-> |"wraps"| [transcribe_cli_main]
    [diffusionfile] -.-> |"wraps"| [diffusion_cli_main]
```
Sources: [whisperfile/BUILD.mk:100-104](), [transcribefile/BUILD.mk:76-80](), [diffusionfile/BUILD.mk:76-80](), [transcribefile/main.cpp:27-27](), [whisperfile/whisperfile.cpp:27-27]()

---

### Whisperfile
`whisperfile` is a high-performance speech-to-text tool built on the `whisper.cpp` engine. It provides a suite of executables for different use cases, including a CLI for batch processing, an OpenAI-compatible HTTP server, and real-time microphone streaming.

*   **Key Entry Point**: `whisperfile/whisperfile.cpp` [whisperfile/whisperfile.cpp:29-48]()
*   **Integration**: It renames the upstream `main()` to `whisper_cli_main()` via `-DWHISPERFILE` and wraps it with llamafile features like `llamafile_check_cpu()` and `cosmo_args()` [whisperfile/whisperfile.cpp:25-42]().
*   **Executables**:
    *   `whisperfile`: Standard CLI transcription [whisperfile/BUILD.mk:115-125]().
    *   `whisper-server`: HTTP API server [whisperfile/BUILD.mk:161-171]().
    *   `stream`: Real-time microphone transcription [whisperfile/BUILD.mk:128-136]().
    *   `mic2txt`: Record-then-transcribe utility [whisperfile/BUILD.mk:139-147]().

For details, see [Whisperfile](#9.1).

---

### Transcribefile
`transcribefile` is a specialized transcription CLI built on `transcribe.cpp`. Unlike whisperfile, which focuses on the Whisper architecture, transcribefile supports a wide array of modern model families including Parakeet, Canary, Voxtral, and Moonshine.

*   **Key Entry Point**: `transcribefile/main.cpp` [transcribefile/main.cpp:114-158]()
*   **Model Support**: Supports 16+ families (e.g., `arch/parakeet`, `arch/canary`, `arch/cohere`) by linking against a comprehensive `transcribe.cpp.a` library [transcribe.cpp.patches/llamafile-files/BUILD.mk:140-165]().
*   **GPU Support**: Currently features a runtime-compiled Metal backend for macOS/Apple Silicon, managed by `llamafile_has_metal()` [transcribefile/main.cpp:89-112]().
*   **Packaging**: Uses `cosmo_args("/zip/.args", &argv)` to allow bundling GGUF models directly inside the executable using `zipalign` [transcribefile/main.cpp:132-134]().

For details, see [Transcribefile](#9.2).

---

### Diffusionfile
`diffusionfile` provides image generation capabilities by integrating `stable-diffusion.cpp`. It allows users to generate images from text prompts using various Stable Diffusion models.

*   **Key Entry Point**: `diffusionfile/diffusionfile.cpp` [diffusionfile/diffusionfile.cpp:28-43]()
*   **Integration**: Similar to the transcription tools, it renames the upstream entry point to `diffusion_cli_main()` [diffusionfile/BUILD.mk:93-97]().
*   **Math Compatibility**: Includes a specialized `sd_math_shim.o` to ensure compatibility between llamafile's environment and the requirements of `stable-diffusion.cpp` [diffusionfile/BUILD.mk:100]().

For details, see [Diffusionfile](#9.3).

---

### Shared Implementation Patterns

All derived tools follow a consistent architectural pattern to maintain portability and feature parity with the main `llamafile` project.

**Execution Flow for Derived Tools**
```mermaid
sequenceDiagram
    participant OS as "Operating System"
    participant Main as "Tool main()"
    participant Cosmo as "cosmo_args()"
    participant Llama as "llamafile Core"
    participant Upstream as "Upstream Engine"

    OS->>Main: "Execute APE"
    Main->>Llama: "llamafile_check_cpu()"
    Llama-->>Main: "CPU Verified"
    Main->>Cosmo: "cosmo_args('/zip/.args')"
    Cosmo-->>Main: "Default Args Loaded"
    Main->>Llama: "load_gpu_backends() / llamafile_has_metal()"
    Llama->>Llama: "Runtime DSO Compilation"
    Main->>Upstream: "transcribe_cli_main / whisper_cli_main"
```
Sources: [transcribefile/main.cpp:114-158](), [whisperfile/whisperfile.cpp:29-48](), [transcribefile/main.cpp:89-112](), [transcribefile/main.cpp:134-134]()

#### Common Characteristics
1.  **Argument Injection**: They all use `cosmo_args()` to read a `.args` file from the embedded ZIP store, enabling "zero-config" executables where the model and parameters are pre-baked [transcribefile/main.cpp:134](), [whisperfile/whisperfile.cpp:41]().
2.  **GPU Runtime Loading**: They utilize the `gpu.a` library and `llamafile/llamafile.o` to handle dynamic loading of GPU backends (CUDA, Metal, ROCm) at runtime [whisperfile/BUILD.mk:100-104](), [transcribefile/BUILD.mk:76-80]().
3.  **Crash Reporting**: They invoke `ShowCrashReports()` to provide symbolized backtraces across different operating systems [transcribefile/main.cpp:116](), [whisperfile/whisperfile.cpp:32]().

---

