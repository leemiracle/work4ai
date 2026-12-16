# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CMakeLists.txt](CMakeLists.txt)
- [Makefile](Makefile)
- [README.md](README.md)
- [examples/CMakeLists.txt](examples/CMakeLists.txt)
- [examples/talk-llama/CMakeLists.txt](examples/talk-llama/CMakeLists.txt)
- [include/whisper.h](include/whisper.h)
- [models/for-tests-ggml-parakeet-tdt-bad-nfft0.bin](models/for-tests-ggml-parakeet-tdt-bad-nfft0.bin)
- [models/for-tests-silero-v6.2.0-ggml.bin](models/for-tests-silero-v6.2.0-ggml.bin)
- [models/generate-parakeet-test-model.py](models/generate-parakeet-test-model.py)
- [scripts/sync-llama.sh](scripts/sync-llama.sh)
- [src/parakeet-arch.h](src/parakeet-arch.h)
- [src/parakeet.cpp](src/parakeet.cpp)
- [src/whisper.cpp](src/whisper.cpp)
- [tests/CMakeLists.txt](tests/CMakeLists.txt)
- [tests/test-parakeet.cpp](tests/test-parakeet.cpp)
- [tests/test-vad-full.cpp](tests/test-vad-full.cpp)
- [tests/test-vad.cpp](tests/test-vad.cpp)
- [tests/test-whisper-buffer-loader.cpp](tests/test-whisper-buffer-loader.cpp)
- [tests/test-whisper-lang-detect-abort.cpp](tests/test-whisper-lang-detect-abort.cpp)
- [tests/test-whisper-zero-samples.cpp](tests/test-whisper-zero-samples.cpp)

</details>



## Purpose and Scope

This document provides a high-level introduction to **whisper.cpp**, a high-performance C/C++ implementation of OpenAI's automatic speech recognition (ASR) Whisper model, alongside alternative architectures such as Parakeet ASR [README.md:1-15](), [tests/CMakeLists.txt:140-150](). It covers the project's core capabilities, high-level architecture, pre-built application ecosystem, and foundational bindings.

As a parent overview page, this document keeps technical details high-level. For setup instructions, cloning, downloading models, building with CMake, and running a first transcription with `whisper-cli`, see [Getting Started](#1.1). For an exhaustive breakdown of the source tree organization (`src/`, `include/`, `ggml/`, `examples/`, `bindings/`, `models/`, `scripts/`, `tests/`), see [Repository Layout](#1.2).

Sources: [README.md:1-17](), [tests/CMakeLists.txt:140-150]()

---

## What is whisper.cpp?

`whisper.cpp` is designed to provide lightweight, high-performance offline speech recognition across a wide array of consumer and enterprise hardware platforms. Its primary design tenets include:

- **Plain C/C++ Implementation**: Built with zero external dependencies to simplify cross-platform embedding [README.md:17-17]().
- **Alternative Model Support**: Implements both OpenAI's Whisper transformer models and NVIDIA Parakeet TDT ASR architectures (`src/parakeet.cpp`, `include/parakeet.h`) [tests/CMakeLists.txt:140-150]().
- **Hardware Acceleration**: Pluggable backend support spanning CPUs (AVX, NEON, VSX), GPUs (CUDA, Metal, Vulkan, SYCL), and NPUs (CANN, OpenVINO) [README.md:18-31]().
- **Zero Runtime Allocations**: Memory layouts are statically managed after initialization to guarantee predictable, low-latency inference [README.md:23-23]().

Sources: [README.md:17-34](), [src/parakeet.cpp:1-8]()

---

## Key Features

| Feature Category | Capabilities & Code References |
|-----------------|--------------------------------|
| **Supported Models** | OpenAI Whisper (tiny, base, small, medium, large-v3) & Parakeet TDT ASR (`src/parakeet.cpp`) [README.md:131-140](), [tests/CMakeLists.txt:140-150]() |
| **Hardware Backends** | CPU SIMD (`ggml-cpu`), NVIDIA CUDA (`ggml-cuda`), Apple Metal (`ggml-metal`), Vulkan (`ggml-vulkan`), SYCL (`ggml-sycl`), CANN (`ggml-cann`) [README.md:18-31]() |
| **Quantization** | Integer quantization formats (`Q4_0`, `Q5_0`, `Q8_0`, K-quants, IQ) implemented via `examples/quantize` [README.md:22-22](), [examples/CMakeLists.txt:108-108]() |
| **Voice Activity Detection** | Integrated Voice Activity Detection (`whisper_vad_params` in `include/whisper.h`) and isolated VAD unit tests (`tests/test-vad.cpp`) [include/whisper.h:192-199](), [tests/CMakeLists.txt:116-126]() |
| **Language Bindings** | JavaScript/WASM (`examples/whisper.wasm`), Java JNI (`bindings/java`), Ruby (`bindings/ruby`), Go/Node addons [README.md:38-42](), [examples/CMakeLists.txt:96-103]() |

Sources: [README.md:17-45](), [include/whisper.h:192-199](), [tests/CMakeLists.txt:116-150]()

---

## Three-Layer Architecture

### System Architecture Overview

`whisper.cpp` is structured into three clear layers: the Application Layer containing tools and servers, the Core Engine Layer implementing audio preprocessing and transformer decoding via `whisper_init_from_file_with_params()` [include/whisper.h:56-56](), and the underlying `ggml` Tensor and Backend Abstraction layers [README.md:42-48]().

```mermaid
graph TB
    subgraph ApplicationLayer["Application Layer (Code Entity Space)"]
        WhisperCLI["whisper-cli<br/>examples/cli/cli.cpp"]
        WhisperServer["whisper-server<br/>examples/server/server.cpp"]
        ParakeetCLI["parakeet-cli<br/>examples/parakeet-cli"]
    end
    
    subgraph WhisperCore["Whisper Core Library (Natural Language & Code Space)"]
        WhisperAPI["whisper_context<br/>include/whisper.h"]
        WhisperImpl["whisper_full() / whisper_encode()<br/>src/whisper.cpp"]
        ParakeetImpl["parakeet_context<br/>src/parakeet.cpp"]
    end
    
    subgraph GGMLBase["GGML Foundation Engine"]
        GGMLCore["ggml_cgraph<br/>ggml/src/ggml.c"]
        GGMLBackend["ggml_backend_t<br/>ggml/src/ggml-backend.cpp"]
    end
    
    subgraph HardwareBackends["Hardware Acceleration Layer"]
        CPUBackend["ggml-cpu<br/>ggml/src/ggml-cpu.c"]
        CUDABackend["ggml-cuda<br/>ggml/src/ggml-cuda.cu"]
        MetalBackend["ggml-metal<br/>ggml/src/ggml-metal.m"]
        VulkanBackend["ggml-vulkan<br/>ggml/src/ggml-vulkan.cpp"]
    end
    
    WhisperCLI --> WhisperAPI
    WhisperServer --> WhisperAPI
    ParakeetCLI --> ParakeetImpl
    
    WhisperAPI --> WhisperImpl
    WhisperImpl --> GGMLCore
    ParakeetImpl --> GGMLCore
    
    GGMLCore --> GGMLBackend
    GGMLBackend --> CPUBackend
    GGMLBackend --> CUDABackend
    GGMLBackend --> MetalBackend
    GGMLBackend --> VulkanBackend
```

Sources: [README.md:42-48](), [include/whisper.h:80-86](), [src/whisper.cpp:1-8](), [src/parakeet.cpp:1-8]()

---

## Core API and Execution Flow

### Execution Pipeline Mapping

The diagram below bridges natural language request flows to concrete C API entry points and core execution structures defined in `include/whisper.h` and `src/whisper.cpp`.

```mermaid
sequenceDiagram
    participant User as "Natural Language / User Code"
    participant API as "C API Layer (include/whisper.h)"
    participant Core as "Core Engine (src/whisper.cpp)"
    participant Backend as "GGML Backend (ggml/src/ggml-backend.cpp)"

    User->>API: whisper_init_from_file_with_params(path, cparams)
    API->>Core: whisper_model_load()
    Core->>Backend: ggml_backend_init_by_type()
    Backend-->>Core: initialized device
    Core-->>API: struct whisper_context * ctx

    User->>API: whisper_full(ctx, wparams, pcm32, size)
    API->>Core: whisper_pcm_to_mel()
    Core->>Backend: whisper_encode() (Transformer Encoder)
    Backend-->>Core: encoder output features
    Core->>Backend: whisper_decode() (Transformer Decoder)
    Backend-->>Core: token logits & sampling
    Core-->>API: transcription complete (return 0)
    
    API-->>User: Retrieve segments via whisper_full_get_segment_text()
```

Sources: [include/whisper.h:43-79](), [src/whisper.cpp:1-10]()

---

## Pre-Built Applications and Examples

The repository includes a rich set of reference applications located under `examples/`:
- **`whisper-cli`**: Batch audio transcription utility supporting multiple output formats (`examples/cli`) [examples/CMakeLists.txt:105-105]()
- **`whisper-server`**: HTTP API server compatible with OpenAI endpoints (`examples/server`) [examples/CMakeLists.txt:107-107]()
- **`whisper-stream`**: Real-time microphone audio capture and streaming via SDL2 (`examples/stream`) [examples/CMakeLists.txt:113-113]()
- **`talk-llama`**: Conversational voice agent integrating `llama.cpp` for text generation and speech synthesis (`examples/talk-llama`) [examples/talk-llama/CMakeLists.txt:29-35]()
- **`parakeet-cli`**: Command-line tool for Parakeet TDT ASR inference (`examples/parakeet-cli`) [examples/CMakeLists.txt:110-110]()

Sources: [examples/CMakeLists.txt:104-123](), [examples/talk-llama/CMakeLists.txt:29-35]()

---

## Build System and Deployment

The project uses CMake as its primary build configuration framework (`CMakeLists.txt`), supporting modular backend flags and transition helpers [CMakeLists.txt:1-150](). For details on compilation, containerization, and platform-specific deployments, refer to [Building and Deployment](#4).

Sources: [CMakeLists.txt:1-150](), [README.md:35-46]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CMakeLists.txt](CMakeLists.txt)
- [Makefile](Makefile)
- [README.md](README.md)
- [bindings/go/examples/go-model-download/context.go](bindings/go/examples/go-model-download/context.go)
- [bindings/go/examples/go-model-download/main.go](bindings/go/examples/go-model-download/main.go)
- [examples/CMakeLists.txt](examples/CMakeLists.txt)
- [examples/livestream.sh](examples/livestream.sh)
- [examples/talk-llama/CMakeLists.txt](examples/talk-llama/CMakeLists.txt)
- [examples/twitch.sh](examples/twitch.sh)
- [models/README.md](models/README.md)
- [models/convert-h5-to-coreml.py](models/convert-h5-to-coreml.py)
- [models/convert-whisper-to-openvino.py](models/convert-whisper-to-openvino.py)
- [models/download-coreml-model.sh](models/download-coreml-model.sh)
- [models/download-ggml-model.cmd](models/download-ggml-model.cmd)
- [models/download-ggml-model.sh](models/download-ggml-model.sh)
- [models/requirements-coreml.txt](models/requirements-coreml.txt)
- [models/requirements-openvino.txt](models/requirements-openvino.txt)
- [scripts/bench-all-gg.txt](scripts/bench-all-gg.txt)
- [scripts/bench-all.sh](scripts/bench-all.sh)
- [scripts/sync-llama.sh](scripts/sync-llama.sh)
- [tests/run-tests.sh](tests/run-tests.sh)

</details>



## Purpose and Scope

This page provides comprehensive setup instructions for `whisper.cpp`, a high-performance inference implementation of OpenAI's Whisper automatic speech recognition (ASR) model written in plain C/C++ [README.md:15-17](). It covers cloning the repository [README.md:65-69](), obtaining pre-converted model weights [README.md:77-80](), building the project using CMake [README.md:87-88](), and running the primary command-line interface (`whisper-cli`) [README.md:83-92]().

Sources: `README.md:15-17`, `README.md:65-92`

---

## 1. Cloning the Repository

The first step is to obtain the source code from the official GitHub repository [README.md:65-69]():

```bash
git clone https://github.com/ggml-org/whisper.cpp.git
cd whisper.cpp
```

The repository structure includes model download utilities, the core library (`src/whisper.cpp` and `include/whisper.h`) [README.md:47](), and various frontend examples (`examples/` directory) [examples/CMakeLists.txt:105-120]().

Sources: `README.md:47`, `README.md:65-69`, `examples/CMakeLists.txt:105-120`

---

## 2. Model Management and Downloading

Whisper PyTorch models provided by OpenAI [models/README.md:3-5]() must be converted into the custom `ggml` binary format [models/README.md:1-4]() before they can be loaded by `whisper.cpp`. Pre-converted weights are hosted on Hugging Face [models/download-ggml-model.sh:9-10]() and can be retrieved using shell or batch scripts [models/download-ggml-model.sh:1-11](), [models/download-ggml-model.cmd:79-81]().

### Using the Shell Download Script (Linux / macOS)
The `models/download-ggml-model.sh` script automates downloading model files [models/download-ggml-model.sh:1-11]():

```bash
./models/download-ggml-model.sh base.en
```

Supported model size arguments include `tiny`, `tiny.en`, `base`, `base.en`, `small`, `small.en`, `medium`, `medium.en`, `large-v1`, `large-v2`, `large-v3`, and `large-v3-turbo` [models/download-ggml-model.sh:36-65](). Quantized variants (e.g., `-q5_0`, `-q5_1`, `-q8_0`) are also available [models/download-ggml-model.sh:38-64]().

### Using the Windows Batch Script
For Windows environments, use the corresponding batch script [models/download-ggml-model.cmd:1-10]():

```cmd
models\download-ggml-model.cmd base.en
```

### Manual Conversion
Alternatively, original PyTorch weights can be converted manually using the Python conversion script `models/convert-pt-to-ggml.py` [models/README.md:3-5]():

```bash
python models/convert-pt-to-ggml.py ~/.cache/whisper/medium.pt ~/path/to/repo/whisper/ ./models/whisper-medium
```

Sources: `models/download-ggml-model.sh:1-65`, `models/download-ggml-model.cmd:1-39`, `models/README.md:1-37`

---

## 3. Building with CMake

`whisper.cpp` utilizes CMake as its primary build configuration system [CMakeLists.txt:2](). The build system compiles both the core `whisper` library and the example binaries (such as `whisper-cli`) [CMakeLists.txt:105]().

### Compilation Commands

```bash
# Configure the build directory
cmake -B build

# Build the targets in Release configuration
cmake --build build -j --config Release
```

### Build Options and Acceleration Flags
Key configuration flags defined in `CMakeLists.txt` [CMakeLists.txt:87-119]() and `examples/CMakeLists.txt` [examples/CMakeLists.txt:1-127]() include:
* `-DWHISPER_SDL2=ON`: Enables SDL2 support for audio capture streaming (`examples/stream`, `examples/command`) [CMakeLists.txt:109](), [examples/CMakeLists.txt:112-116]().
* `-DWHISPER_COREML=ON`: Enables Apple Core ML encoder acceleration [CMakeLists.txt:115]().
* `-DGGML_CUDA=ON`: Enables NVIDIA CUDA acceleration (mapping from legacy `WHISPER_CUDA`) [CMakeLists.txt:138-139]().
* `-DGGML_METAL=ON`: Enables Apple Metal GPU support [CMakeLists.txt:141]().

Sources: `CMakeLists.txt:2-141`, `examples/CMakeLists.txt:7-128`, `README.md:87-92`

---

## 4. Running a First Transcription with `whisper-cli`

The `whisper-cli` application is the standard command-line utility for batch audio transcription [README.md:83-92](). It resides under `examples/cli/` and links against `libwhisper` and the `common` helper library [examples/CMakeLists.txt:50-64]().

### Audio Requirements
The default `whisper-cli` utility expects input audio formatted as a **16-bit PCM WAV file sampled at 16 kHz** [README.md:102](). Other audio formats can be converted using `ffmpeg` [README.md:103-106]():

```bash
ffmpeg -i input.mp3 -ar 16000 -ac 1 -c:a pcm_s16le output.wav
```

### Executing Transcription
Run the CLI tool specifying the model file and the input audio sample [README.md:91]():

```bash
./build/bin/whisper-cli -m models/ggml-base.en.bin -f samples/jfk.wav
```

For detailed command-line options and parameters, display the usage help [README.md:100]():

```bash
./build/bin/whisper-cli -h
```

Sources: `README.md:83-107`, `examples/CMakeLists.txt:50-64`

---

## 5. System Workflows and Architecture Mapping

### Natural Language to Code Mapping: Setup and Build

```mermaid
graph TD
    subgraph NaturalLanguageSetup["Natural Language Setup"]
        NL_CLONE["Clone Source Repository"]
        NL_DOWNLOAD["Download Pre-trained Model"]
        NL_BUILD["Build with CMake"]
    end
    
    subgraph CodeSetup["Code Entity Setup"]
        CE_REPO["git remote: ggml-org/whisper.cpp"]
        CE_SCRIPT["models/download-ggml-model.sh"]
        CE_CMAKE["CMakeLists.txt"]
    end
    
    NL_CLONE --> CE_REPO
    NL_DOWNLOAD --> CE_SCRIPT
    NL_BUILD --> CE_CMAKE
```

Sources: `README.md:65-88`, `models/download-ggml-model.sh:1-11`, `CMakeLists.txt:1-50`

### Natural Language to Code Mapping: Runtime Execution

```mermaid
graph TD
    subgraph NaturalLanguageRuntime["Natural Language Runtime"]
        NL_CONVERT["Convert Audio File"]
        NL_CLI["Execute Batch Transcription"]
        NL_INFERENCE["Perform Neural Inference"]
        NL_TENSOR["Evaluate Tensor Graph"]
    end
    
    subgraph CodeRuntime["Code Entity Runtime"]
        CE_FFMPEG["examples/ffmpeg-transcode.cpp"]
        CE_CLI["examples/cli/whisper-cli.cpp"]
        CE_WHISPER["src/whisper.cpp"]
        CE_GGML["ggml/src/ggml.c"]
    end
    
    NL_CONVERT --> CE_FFMPEG
    NL_CLI --> CE_CLI
    NL_INFERENCE --> CE_WHISPER
    NL_TENSOR --> CE_GGML
```

Sources: `README.md:83-107`, `examples/CMakeLists.txt:50-64`, `src/whisper.cpp:1-50`

---

# Page: Repository Layout

# Repository Layout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-android.yml](.github/workflows/build-android.yml)
- [.gitignore](.gitignore)
- [CMakeLists.txt](CMakeLists.txt)
- [Makefile](Makefile)
- [README.md](README.md)
- [examples/CMakeLists.txt](examples/CMakeLists.txt)
- [examples/talk-llama/CMakeLists.txt](examples/talk-llama/CMakeLists.txt)
- [models/convert-silero-vad-to-ggml.py](models/convert-silero-vad-to-ggml.py)
- [scripts/sync-llama.sh](scripts/sync-llama.sh)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/aneforge/whisper-aneforge.cpp](src/aneforge/whisper-aneforge.cpp)
- [src/aneforge/whisper-aneforge.h](src/aneforge/whisper-aneforge.h)
- [src/whisper-arch.h](src/whisper-arch.h)

</details>





This page documents the source tree architecture of `whisper.cpp`. It maps out each top-level directory (`src/`, `include/`, `ggml/`, `examples/`, `bindings/`, `models/`, `scripts/`, and `tests/`) and explains the precise roles of files, data structures, build targets, and subcomponents within the codebase.

---

## 1. Top-Level Directory Tree

The `whisper.cpp` repository is structured to isolate the core C-style API, model implementations, third-party backend foundations (`ggml`), sample applications, and cross-language bindings.

```
whisper.cpp/
├── CMakeLists.txt         # Root CMake build configuration [CMakeLists.txt:1-50]
├── Makefile               # Convenience Makefile wrappers for samples and models [Makefile:1-58]
├── README.md              # Project overview, quick start, and build instructions [README.md:1-182]
├── bindings/              # Language bindings (Java, JavaScript, Ruby, Node.js)
├── cmake/                 # CMake helper modules and package find scripts [CMakeLists.txt:36-36]
├── examples/              # Executable applications, CLI tools, servers, and common helpers [examples/CMakeLists.txt:1-127]
├── ggml/                  # GGML machine learning tensor framework (submodule/directory) [CMakeLists.txt:168-168]
├── include/               # Public C/C++ API headers (whisper.h, parakeet.h)
├── models/                # Model download shell scripts, conversion tools, and documentation [README.md:77-81]
├── scripts/               # Maintenance and upstream synchronization scripts [scripts/sync-llama.sh:1-21]
├── src/                   # Core engine implementations and hardware backend plugins [src/CMakeLists.txt:1-199]
└── tests/                 # Unit tests, accuracy verification, and CI validation scripts
```

Sources: [README.md:1-182](), [CMakeLists.txt:1-50](), [Makefile:1-58](), [examples/CMakeLists.txt:1-127](), [src/CMakeLists.txt:1-199]()

---

## 2. Core Engine and Public Headers (`include/` and `src/`)

The public interface and core model architectures reside in `include/` and `src/`. The engine is written in standard C/C++ with zero runtime memory allocations after initialization [README.md:1-34].

### Public Headers (`include/`)
* `include/whisper.h`: The primary C-style API definitions for OpenAI Whisper. Defines structs like `whisper_context`, `whisper_state`, `whisper_full_params`, and functions such as `whisper_init_from_file()`, `whisper_pcm_to_mel()`, and `whisper_encode()`.
* `include/parakeet.h`: Public API for the alternative Parakeet TDT ASR model support, defining `parakeet_context`, `parakeet_state`, and tokenization entry points [include/parakeet.h:1-164].

### Core Implementation (`src/`)
* `src/whisper.cpp`: Core Whisper architecture, tensor graph construction, decoding/sampling loops, and mel spectrogram preprocessing.
* `src/whisper-arch.h`: Internal architecture helper structures, mapping `asr_tensor` enums (such as `ASR_TENSOR_ENC_POS_EMBD`, `ASR_TENSOR_CONV1_WEIGHT`) to GGUF tensor name strings via `ASR_TENSOR_NAMES` and operator types via `ASR_TENSOR_INFO` [src/whisper-arch.h:1-141].
* `src/parakeet.cpp` & `src/parakeet-arch.h`: Implementation of the Parakeet transducer model pipeline [examples/parakeet-cli/README.md:1-107].
* `src/CMakeLists.txt`: Defines the core libraries `whisper`, `parakeet`, and platform-specific object libraries [src/CMakeLists.txt:1-199].

### Hardware Backend Integration Subdirectories (`src/`)
* `src/coreml/`: Objective-C/C++ compatibility wrappers and encoder execution bindings for Apple Neural Engine (ANE) via CoreML [src/CMakeLists.txt:110-138].
* `src/aneforge/`: Alternative ANE encoder backend (`whisper_aneforge_init`, `whisper_aneforge_encode`) that dynamically loads `libane_e5rt_dispatch.dylib` via `dlopen()` to execute compiled MIL programs on the Apple Neural Engine [src/aneforge/whisper-aneforge.h:1-26, src/aneforge/whisper-aneforge.cpp:1-154].
* `src/openvino/`: OpenVINO runtime integration for Intel hardware acceleration (`whisper-openvino-encoder.cpp`) [src/CMakeLists.txt:140-157].
* `src/vitisai/`: AMD/Xilinx Vitis AI / FlexMLRT runtime helpers for NPU acceleration on Ryzen AI processors (`whisper-vitisai-encoder.cpp`) [src/CMakeLists.txt:159-184].

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NS1["WhisperPublicAPI"]
        NS2["ParakeetASRModel"]
        NS3["AppleNeuralEngineBackend"]
    end

    subgraph "CodeEntitySpace"
        CE1["include/whisper.h"]
        CE2["include/parakeet.h"]
        CE3["src/whisper.cpp"]
        CE4["src/parakeet.cpp"]
        CE5["src/aneforge/whisper-aneforge.cpp"]
        CE6["struct whisper_aneforge_context"]
    end

    NS1 --> CE1
    NS1 --> CE3
    NS2 --> CE2
    NS2 --> CE4
    NS3 --> CE5
    CE5 --> CE6
```

Sources: [include/parakeet.h:1-164](), [src/CMakeLists.txt:1-199](), [src/whisper-arch.h:1-141](), [src/aneforge/whisper-aneforge.h:1-25](), [src/aneforge/whisper-aneforge.cpp:1-154]()

---

## 3. Computational Foundation (`ggml/`)

The `ggml/` directory houses the GGML tensor library, which provides the underlying tensor operations (`struct ggml_tensor`), computation graphs (`struct ggml_cgraph`), memory allocators (`struct ggml_gallocr`), GGUF file serialization, and pluggable hardware acceleration backends (CUDA, Vulkan, Metal, SYCL, OpenCL, RPC, CPU SIMD routines). `whisper.cpp` relies entirely on GGML for tensor allocation and graph execution [README.md:47-48].

Sources: [README.md:47-48](), [CMakeLists.txt:160-168]()

---

## 4. Applications and Shared Utilities (`examples/`)

The `examples/` directory contains complete command-line tools, servers, real-time audio applications, and a shared helper library (`common`).

### Subdirectories and Tools
* `examples/cli/`: Source for `whisper-cli`, the primary command-line batch transcription utility [README.md:83-92].
* `examples/server/`: Source for `whisper-server`, an HTTP API server built with `cpp-httplib`.
* `examples/stream/`: Real-time streaming audio transcription using SDL2 input capture.
* `examples/command/`: Grammar-constrained voice command recognition (`whisper-command`) [README.md:55-57].
* `examples/talk-llama/`: Conversational AI integration combining Whisper speech recognition with `llama.cpp` dialogue generation and text-to-speech [examples/talk-llama/CMakeLists.txt:1-43].
* `examples/parakeet-cli/` & `examples/parakeet-quantize/`: CLI and quantization tools for the Parakeet model [examples/CMakeLists.txt:110-111].
* `examples/common`: Shared helper library (`common.cpp`, `common-whisper.cpp`, `grammar-parser.cpp`) linked by all examples [examples/CMakeLists.txt:50-60].

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        N1["CommandLineTranscriptionTool"]
        N2["HTTPServerAPI"]
        N3["StreamingAudioCapture"]
        N4["ConversationalTalkLLaMA"]
    end

    subgraph "CodeEntitySpace"
        E1["examples/cli/ (whisper-cli)"]
        E2["examples/server/ (whisper-server)"]
        E3["examples/stream/ (whisper-stream)"]
        E4["examples/talk-llama/ (talk-llama.cpp)"]
        E5["examples/common/common.cpp"]
    end

    N1 --> E1
    N2 --> E2
    N3 --> E3
    N4 --> E4
    E1 --> E5
    E2 --> E5
    E3 --> E5
    E4 --> E5
```

Sources: [examples/CMakeLists.txt:1-127](), [examples/talk-llama/CMakeLists.txt:1-43]()

---

## 5. Bindings and Interoperability (`bindings/`)

The `bindings/` directory contains language wrappers that allow calling `whisper.cpp` from higher-level ecosystems:
* `bindings/java/`: Java Native Access (JNA) bindings and Android integration modules [README.md:39-40].
* `bindings/javascript/`: Emscripten and browser-based WebAssembly bindings and package templates [CMakeLists.txt:47-47].
* Ruby, Go, and Node.js (`examples/addon.node`) wrappers are organized across `bindings/` and target-specific example subdirectories [examples/CMakeLists.txt:102-103].

Sources: [README.md:39-42](), [CMakeLists.txt:47-47](), [examples/CMakeLists.txt:102-103]()

---

## 6. Tooling, Models, Scripts, and Tests (`models/`, `scripts/`, `tests/`)

### Model Management (`models/`)
* Contains shell scripts (`download-ggml-model.sh`), PowerShell scripts (`download-vitisai-model.ps1`), and Python conversion utilities (`convert-parakeet-to-ggml.py`) used to fetch and translate model weights into GGUF/GGML format [README.md:77-81, examples/parakeet-cli/README.md:93-104].

### Maintenance Scripts (`scripts/`)
* `scripts/sync-llama.sh`: Synchronizes version tags and build constraints with upstream `llama.cpp` subprojects [scripts/sync-llama.sh:1-21].

### Test Infrastructure (`tests/`)
* Contains unit tests, regression suites, and accuracy validation scripts executed via `run-tests.sh` and GitHub Actions CI pipelines [.github/workflows/build-android.yml:1-81].

Sources: [README.md:77-81](), [scripts/sync-llama.sh:1-20](), [.github/workflows/build-android.yml:1-80]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ggml/include/ggml-cpu.h](ggml/include/ggml-cpu.h)
- [ggml/include/ggml.h](ggml/include/ggml.h)
- [ggml/src/ggml-cpu/ggml-cpu.c](ggml/src/ggml-cpu/ggml-cpu.c)
- [ggml/src/ggml-cpu/ggml-cpu.cpp](ggml/src/ggml-cpu/ggml-cpu.cpp)
- [ggml/src/ggml-cpu/ops.cpp](ggml/src/ggml-cpu/ops.cpp)
- [ggml/src/ggml-cpu/ops.h](ggml/src/ggml-cpu/ops.h)
- [ggml/src/ggml-impl.h](ggml/src/ggml-impl.h)
- [ggml/src/ggml.c](ggml/src/ggml.c)
- [include/whisper.h](include/whisper.h)
- [models/for-tests-ggml-parakeet-tdt-bad-nfft0.bin](models/for-tests-ggml-parakeet-tdt-bad-nfft0.bin)
- [models/for-tests-silero-v6.2.0-ggml.bin](models/for-tests-silero-v6.2.0-ggml.bin)
- [models/generate-parakeet-test-model.py](models/generate-parakeet-test-model.py)
- [src/parakeet-arch.h](src/parakeet-arch.h)
- [src/parakeet.cpp](src/parakeet.cpp)
- [src/whisper.cpp](src/whisper.cpp)
- [tests/CMakeLists.txt](tests/CMakeLists.txt)
- [tests/test-parakeet.cpp](tests/test-parakeet.cpp)
- [tests/test-vad-full.cpp](tests/test-vad-full.cpp)
- [tests/test-vad.cpp](tests/test-vad.cpp)
- [tests/test-whisper-buffer-loader.cpp](tests/test-whisper-buffer-loader.cpp)
- [tests/test-whisper-lang-detect-abort.cpp](tests/test-whisper-lang-detect-abort.cpp)
- [tests/test-whisper-zero-samples.cpp](tests/test-whisper-zero-samples.cpp)

</details>



This wiki page explains the overall system architecture of whisper.cpp, detailing how whisper.cpp layers on top of the GGML tensor library and how its pluggable backend system enables efficient hardware acceleration across diverse computing platforms [ggml/include/ggml.h:11-31](), [src/whisper.cpp:1-21](). 

For deep technical details, refer to the following child pages:
- [Core Transcription Pipeline](#2.1)
- [GGML Foundation](#2.2)
- [Backend System](#2.3)
- [Hardware Acceleration](#2.4)
- [Parakeet Model Support](#2.5)

---

## 1. Overview and Three-Layer Architecture

whisper.cpp uses a modular three-layer architecture that cleanly separates user applications, core speech recognition algorithms, and low-level tensor computation [ggml/include/ggml.h:11-31](). This layering allows the library to support multiple deployment targets—such as CLI tools, HTTP servers, and embedded bindings—while sharing a single optimized inference engine [src/whisper.cpp:1-21]().

### Title: Three-Layer System Architecture
```mermaid
graph TB
    subgraph ApplicationLayer["Application Layer"]
        CLI["whisper-cli<br/>examples/cli/cli.cpp"]
        Server["whisper-server<br/>examples/server/server.cpp"]
        Stream["whisper-stream<br/>examples/stream/server.cpp"]
    end
    
    subgraph WhisperCore["Whisper Core Layer (src/whisper.cpp)"]
        WhisperAPI["whisper_context<br/>whisper_full() [include/whisper.h]"]
        ModelLoad["whisper_model_load()<br/>GGUF parser"]
        AudioEncode["log_mel_spectrogram_worker_thread()<br/>Audio preprocessing"]
        TextDecode["whisper_decode()<br/>Encoder-Decoder"]
    end
    
    subgraph GGMLFoundation["GGML Foundation Layer (ggml/)"]
        GGMLCore["struct ggml_context<br/>struct ggml_cgraph [ggml/include/ggml.h]"]
        BackendSched["ggml_backend_sched<br/>ggml-backend.cpp"]
        Backends["ggml_backend_t<br/>ggml_backend_cpu_init [ggml/include/ggml-cpu.h]"]
    end
    
    CLI --> WhisperAPI
    Server --> WhisperAPI
    Stream --> WhisperAPI
    
    WhisperAPI --> ModelLoad
    WhisperAPI --> AudioEncode
    WhisperAPI --> TextDecode
    
    ModelLoad --> GGMLCore
    AudioEncode --> GGMLCore
    TextDecode --> GGMLCore
    
    GGMLCore --> BackendSched
    BackendSched --> Backends
```

### Layer Responsibilities

| Layer | Primary Responsibilities | Key Code Entities & Structures |
| :--- | :--- | :--- |
| **Application Layer** | User interfaces, audio capture, streaming, network APIs | `whisper_params`, HTTP request handlers, SDL audio loops |
| **Whisper Core** | Speech recognition pipelines, encoder/decoder flow, sampling | `whisper_context`, `whisper_state`, `whisper_model`, `src/whisper.cpp` |
| **GGML Foundation** | Tensor primitives, computation graph construction, hardware execution | `ggml_tensor`, `ggml_cgraph`, `ggml_backend_sched`, `ggml/src/ggml.c` |

Sources: [ggml/src/ggml.c:1-56](), [ggml/include/ggml.h:11-31](), [src/whisper.cpp:1-21]()

---

## 2. Core Transcription Pipeline

The Whisper Core layer (`src/whisper.cpp`) transforms raw PCM audio into transcribed text through a multi-stage pipeline. Audio is first converted into log-mel spectrogram features using parallel worker threads. The features are then processed by a transformer encoder, followed by an autoregressive decoder with beam search or greedy sampling strategies [src/whisper.cpp:1-150]().

For detailed documentation on audio preprocessing, the encoder-decoder architecture, Voice Activity Detection (VAD), and sampling routines, see [Core Transcription Pipeline](#2.1).

Sources: [src/whisper.cpp:1-221]()

---

## 3. GGML Foundation

The GGML tensor library provides the computational foundation for whisper.cpp. It implements multi-dimensional tensor representations (`struct ggml_tensor`), automatic memory management via custom contexts (`struct ggml_context`), and static computation graphs (`struct ggml_cgraph`) [ggml/include/ggml.h:32-130](). GGML allows defining neural network forward passes once and re-executing them efficiently without runtime memory allocation overhead.

### Title: GGML Tensor and Computation Graph Workflow
```mermaid
graph TB
    subgraph GGMLCore["GGML Core (ggml.h / ggml.c)"]
        Tensor["struct ggml_tensor<br/>{type, ne[], nb[], data, op} [ggml/include/ggml.h]"]
        Context["struct ggml_context<br/>{mem_buffer, objects} [ggml/include/ggml.h]"]
        CGraph["struct ggml_cgraph<br/>{nodes[], leafs[]} [ggml/include/ggml.h]"]
    end
    
    subgraph Execution["Graph Execution"]
        GraphBuild["ggml_build_forward_expand() [ggml/include/ggml.h]"]
        GraphCompute["ggml_graph_compute() [ggml/include/ggml-cpu.h]"]
    end
    
    Context -->|allocates| Tensor
    CGraph -->|contains| Tensor
    GraphBuild -->|builds| CGraph
    CGraph -->|computed by| GraphCompute
```

For detailed documentation on tensor operations, GGUF serialization, and graph memory management, see [GGML Foundation](#2.2).

Sources: [ggml/include/ggml.h:32-130](), [ggml/src/ggml.c:57-70]()

---

## 4. Backend System

The backend abstraction layer decouples tensor operations from specific hardware implementations [ggml/include/ggml-backend.h:24-31](). It defines a uniform device interface (`ggml_backend_dev_t`), stream-based execution contexts (`ggml_backend_t`), and typed memory buffers (`ggml_backend_buffer_t`) [ggml/src/ggml-backend.cpp:32-110]().

The backend scheduler (`ggml_backend_sched`) inspects computation graphs, partitions them, and dispatches sub-graphs across heterogeneous devices [ggml/src/ggml-backend.cpp:1-25]().

### Title: Backend Scheduler and Device Dispatch
```mermaid
graph LR
    subgraph Scheduler["Backend Scheduler"]
        Sched["ggml_backend_sched"]
        Alloc["ggml_gallocr"]
    end
    
    subgraph Devices["Backend Devices"]
        CPU["CPU Device<br/>ggml-cpu.cpp"]
        GPU["GPU Device<br/>CUDA / Metal / Vulkan"]
        RPC["Remote Device<br/>ggml-rpc.cpp"]
        Meta["Meta Device (Tensor Parallelism)<br/>ggml-backend-meta.cpp"]
    end
    
    Sched -->|splits graph| Alloc
    Alloc -->|allocates buffers| Devices
    Sched -->|dispatches to| CPU
    Sched -->|dispatches to| GPU
    Sched -->|dispatches to| RPC
    Sched -->|dispatches to| Meta
```

For details on buffer types, allocation strategies, and remote execution, see [Backend System](#2.3). For distributed and paravirtualized transports, see [Remote and Distributed Backends](#2.3.1).

Sources: [ggml/src/ggml-backend.cpp:32-216](), [ggml/src/ggml-backend-meta.cpp:54-120](), [ggml/src/ggml-rpc.cpp:211-244]()

---

## 5. Hardware Acceleration

To achieve real-time speech recognition performance, whisper.cpp integrates multiple hardware acceleration backends. Each backend implements vendor-specific kernels for matrix multiplication (`ggml_mul_mat`), attention mechanisms, and normalization layers [ggml/src/ggml-cpu/ggml-cpu.c:215-240]().

### Title: Hardware Acceleration Ecosystem
```mermaid
graph TB
    subgraph Acceleration["Hardware Acceleration Ecosystem"]
        CPU["CPU Backend<br/>AVX2 / NEON / SVE / RVV / AMX / KleidiAI"]
        CUDA["CUDA & HIP Backend<br/>MMQ / Flash Attention"]
        Metal["Metal Backend<br/>Apple Silicon MPS / CoreML"]
        Vulkan["Vulkan Backend<br/>Cross-platform SPIR-V"]
        Other["Other Backends<br/>SYCL / CANN / OpenCL / WebGPU / Hexagon"]
    end
    
    CPU -->|used by| WhisperCore
    CUDA -->|used by| WhisperCore
    Metal -->|used by| WhisperCore
    Vulkan -->|used by| WhisperCore
    Other -->|used by| WhisperCore
```

For an overview of platform-specific acceleration, see [Hardware Acceleration](#2.4). Detailed documentation for individual backends is available in their respective child pages:
- [Vulkan Backend](#2.4.1)
- [CUDA Backend](#2.4.2) (including [Flash Attention](#2.4.2.1))
- [Metal Backend](#2.4.3)
- [SYCL Backend](#2.4.4)
- [CANN Backend](#2.4.5)
- [OpenCL Backend](#2.4.6)
- [CPU Optimizations](#2.4.7)
- [WebGPU Backend](#2.4.8)
- [Hexagon and NPU Backends](#2.4.9)

Sources: [ggml/src/ggml-cpu/ggml-cpu.c:215-240](), [ggml/src/ggml-cpu/ggml-cpu.cpp:42-74]()

---

## 6. Parakeet Model Support

In addition to OpenAI's Whisper encoder-decoder architecture, whisper.cpp supports the alternative Parakeet TDT ASR model implementation (`src/parakeet.cpp`, `parakeet-arch.h`, `include/parakeet.h`). This alternative architecture uses connectionist temporal classification and token-and-duration transducer decoders optimized through GGML backends.

For details on the Parakeet pipeline, quantization tools, and test suites, see [Parakeet Model Support](#2.5).

Sources: [src/parakeet.cpp:1-50]()

---

# Page: Core Transcription Pipeline

# Core Transcription Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/lsp/CMakeLists.txt](examples/lsp/CMakeLists.txt)
- [examples/quantize/CMakeLists.txt](examples/quantize/CMakeLists.txt)
- [examples/vad-speech-segments/CMakeLists.txt](examples/vad-speech-segments/CMakeLists.txt)
- [examples/vad-speech-segments/README.md](examples/vad-speech-segments/README.md)
- [examples/vad-speech-segments/speech.cpp](examples/vad-speech-segments/speech.cpp)
- [include/whisper.h](include/whisper.h)
- [models/for-tests-ggml-parakeet-tdt-bad-nfft0.bin](models/for-tests-ggml-parakeet-tdt-bad-nfft0.bin)
- [models/for-tests-silero-v6.2.0-ggml.bin](models/for-tests-silero-v6.2.0-ggml.bin)
- [models/generate-parakeet-test-model.py](models/generate-parakeet-test-model.py)
- [src/parakeet-arch.h](src/parakeet-arch.h)
- [src/parakeet.cpp](src/parakeet.cpp)
- [src/whisper.cpp](src/whisper.cpp)
- [tests/CMakeLists.txt](tests/CMakeLists.txt)
- [tests/test-parakeet.cpp](tests/test-parakeet.cpp)
- [tests/test-vad-full.cpp](tests/test-vad-full.cpp)
- [tests/test-vad.cpp](tests/test-vad.cpp)
- [tests/test-whisper-buffer-loader.cpp](tests/test-whisper-buffer-loader.cpp)
- [tests/test-whisper-lang-detect-abort.cpp](tests/test-whisper-lang-detect-abort.cpp)
- [tests/test-whisper-zero-samples.cpp](tests/test-whisper-zero-samples.cpp)

</details>



This page documents the audio-to-text transcription pipeline in `whisper.cpp`, covering the complete flow from raw audio input to formatted text output (`src/whisper.cpp`). This includes audio preprocessing, feature extraction via log-mel spectrograms, transformer-based encoder-decoder inference, voice activity detection (VAD), sampling strategies, and result formatting.

For information about the underlying GGML computation engine, see **2.2 GGML Foundation**. For hardware acceleration details, see **2.4 Hardware Acceleration**.

## Pipeline Overview

The core transcription pipeline transforms audio samples through five major stages. The primary entry point for the high-level API is `whisper_full()`, which encapsulates the entire process from feature extraction to autoregressive token decoding.

```mermaid
graph TB
    subgraph "Stage 1: Input Processing"
        AudioInput["AudioInput<br/>(WAV/MP3/OGG/FLAC)"]
        FFmpegConv["FFmpegTranscoding<br/>(ffmpeg_decode_audio)"]
        Resample["Resample16kHzMono<br/>(ma_decoder)"]
        VADCheck["VADDetection<br/>(whisper_vad_detect_speech)"]
    end
    
    subgraph "Stage 2: Feature Extraction"
        LogMel["LogMelSpectrogram<br/>80 channels, 10ms stride<br/>whisper_pcm_to_mel()"]
        Normalize["FeatureNormalization"]
    end
    
    subgraph "Stage 3: Encoder Inference"
        WhisperInit["whisper_init_from_file_with_params()"]
        SetMel["whisper_set_mel()"]
        Encode["whisper_encode()<br/>TransformerEncoder"]
    end
    
    subgraph "Stage 4: Decoder Inference"
        DecodeSetup["whisper_full_params setup<br/>Greedy vs Beam Search"]
        FullAPI["whisper_full()<br/>AutoregressiveDecoding"]
        Sampling["SamplingStrategy<br/>Temperature/Entropy thresholds"]
    end
    
    subgraph "Stage 5: Output Extraction"
        GetSegments["whisper_full_n_segments()"]
        GetText["whisper_full_get_segment_text()"]
        GetTimestamps["whisper_full_get_segment_t0/t1()"]
        FormatOutput["FormatOutput<br/>JSON/SRT/VTT/Text"]
    end
    
    AudioInput --> FFmpegConv
    FFmpegConv --> Resample
    Resample --> VADCheck
    VADCheck --> LogMel
    LogMel --> Normalize
    Normalize --> WhisperInit
    WhisperInit --> SetMel
    SetMel --> Encode
    Encode --> DecodeSetup
    DecodeSetup --> FullAPI
    FullAPI --> Sampling
    Sampling --> GetSegments
    GetSegments --> GetText
    GetSegments --> GetTimestamps
    GetText --> FormatOutput
    GetTimestamps --> FormatOutput
```
Sources: [include/whisper.h:48-74](), [src/whisper.cpp:1-20](), [examples/common-whisper.cpp:78-149]()

## Context and State Initialization

The pipeline distinguishes between `struct whisper_context`, which holds the model weights and shared parameters, and `struct whisper_state`, which contains the computation graph and activation buffers for a specific inference task.

Diagram: Context and State Initialization Code Entity Mapping
```mermaid
graph LR
    ModelFile["GGMLModelFile"]
    CParams["whisper_context_params<br/>use_gpu, flash_attn"]
    
    InitCtx["whisper_init_from_file_with_params()"]
    Context["struct whisper_context"]
    
    InitState["whisper_init_state()"]
    State["struct whisper_state"]
    
    ModelFile --> InitCtx
    CParams --> InitCtx
    InitCtx --> Context
    Context --> InitState
    InitState --> State
```
Sources: [include/whisper.h:80-129](), [src/whisper.cpp:1-20]()

The `whisper_context_params` structure configures the hardware backend and experimental features:

| Parameter | Type | Description | Code Reference |
|-----------|------|-------------|----------------|
| `use_gpu` | `bool` | Enable hardware acceleration (CUDA, Metal, etc.) | [include/whisper.h:117]() |
| `flash_attn` | `bool` | Enable Flash Attention optimizations | [include/whisper.h:118]() |
| `gpu_device` | `int` | Specify the GPU device ID | [include/whisper.h:119]() |
| `dtw_token_timestamps` | `bool` | Enable token-level timestamps via Dynamic Time Warping | [include/whisper.h:122]() |

Sources: [include/whisper.h:116-129]()

## Input Processing & Voice Activity Detection (VAD)

### Audio Transcoding and Resampling
`whisper.cpp` requires mono audio at a 16kHz sample rate (`WHISPER_SAMPLE_RATE`). The `common-whisper.cpp` utility provides `read_audio_data()` which uses `miniaudio` (via `ma_decoder`) to handle various formats. 

- **Sample Rate**: `16000` Hz [include/whisper.h:33]()
- **Format**: 32-bit floating point PCM (`pcmf32`) [include/whisper.h:74]()
- **Channel**: Mono (Stereo is downmixed by averaging channels) [examples/common-whisper.cpp:60-65]()

### Voice Activity Detection (VAD)
VAD segments audio into speech chunks using standalone models (e.g., Silero VAD) to prevent the model from processing long periods of silence. The `whisper_vad_params` struct configures this behavior:

| Parameter | Type | Description | Code Reference |
|-----------|------|-------------|----------------|
| `threshold` | `float` | Probability threshold to consider as speech | [include/whisper.h:193]() |
| `min_speech_duration_ms` | `int` | Min duration for a valid speech segment | [include/whisper.h:194]() |
| `min_silence_duration_ms` | `int` | Min silence duration to split segments | [include/whisper.h:195]() |
| `max_speech_duration_s` | `float` | Max duration before forcing a new segment | [include/whisper.h:196]() |
| `speech_pad_ms` | `int` | Padding added before and after speech segments | [include/whisper.h:197]() |
| `samples_overlap` | `float` | Overlap in seconds between sample windows | [include/whisper.h:198]() |

During full transcription with VAD enabled (`wparams.vad = true`), `whisper_full_parallel()` invokes VAD detection via `whisper_vad_detect_speech()` and records internal VAD segments retrieved via `whisper_full_n_vad_segments()` and `whisper_full_get_vad_segment_t0()` [tests/test-vad-full.cpp:38-77]().

Sources: [include/whisper.h:192-199](), [tests/test-vad-full.cpp:38-77](), [examples/vad-speech-segments/speech.cpp:11-23]()

## Feature Extraction

The model operates on Log-Mel spectrograms. Audio is processed in fixed 30-second chunks (`WHISPER_CHUNK_SIZE`).

- **FFT Window**: `WHISPER_N_FFT` (400 samples / 25ms) [include/whisper.h:34]()
- **Hop Length**: `WHISPER_HOP_LENGTH` (160 samples / 10ms) [include/whisper.h:35]()
- **Mel Bins**: 80 frequency channels.
- **Chunk Size**: `WHISPER_CHUNK_SIZE` (30 seconds) [include/whisper.h:36]()

The function `whisper_pcm_to_mel()` converts raw PCM samples into the mel-frequency space required by the encoder. Edge cases such as zero samples (`n_samples == 0`) are handled safely without uninitialized reads [tests/test-whisper-zero-samples.cpp:24]().

Sources: [include/whisper.h:33-37](), [src/whisper.cpp:1-20](), [tests/test-whisper-zero-samples.cpp:24-27]()

## Encoder-Decoder Architecture

The pipeline uses a Transformer-based architecture implemented across `src/whisper.cpp` and `src/whisper-arch.h`.

### Encoder
The encoder processes the log-mel spectrogram into dense representations. It supports offloading to platform-specific acceleration runtimes:
- **CoreML**: `whisper-encoder.h` for Apple Neural Engine / Apple Silicon [src/whisper.cpp:9-11]()
- **OpenVINO**: `whisper-openvino-encoder.h` for Intel hardware [src/whisper.cpp:15-17]()
- **Vitis AI**: `whisper-vitisai-encoder.h` for Xilinx accelerators [src/whisper.cpp:19-21]()
- **Standard GGML**: Fallback transformer block computation graph [src/whisper.cpp:4-8]()

### Decoder and Sampling Strategy
The decoder generates text tokens autoregressively. The `whisper_full_params` struct defines the sampling strategy and constraints.

Diagram: Decoder Sampling Code Entity Mapping
```mermaid
graph TB
    subgraph "Sampling Strategies"
        Greedy["WHISPER_SAMPLING_GREEDY"]
        Beam["WHISPER_SAMPLING_BEAM_SEARCH"]
    end
    
    Logits["whisper_get_logits()"]
    Grammar["Grammar Constraints<br/>(whisper_grammar_element)"]
    
    Logits --> Grammar
    Grammar --> Greedy
    Grammar --> Beam
    
    Greedy --> NextToken["SelectedToken"]
    Beam --> NextToken
```
Sources: [include/whisper.h:131-151](), [include/whisper.h:162-185](), [src/whisper.cpp:1-20]()

Key decoding features include:
- **Temperature Control**: History conditioning cutoff (`WHISPER_HISTORY_CONDITIONING_TEMP_CUTOFF = 0.5f`) [src/whisper.cpp:151]().
- **Grammar Constraints**: Restricts token generation using `whisper_grammar_element` rules [include/whisper.h:187-190]().
- **Abort Handlers**: Supports `abort_callback` and `encoder_begin_callback` to gracefully terminate language auto-detection or inference mid-flight [tests/test-whisper-lang-detect-abort.cpp:38-41]().

Sources: [include/whisper.h:131-190](), [src/whisper.cpp:148-152](), [tests/test-whisper-lang-detect-abort.cpp:38-41]()

## Output Extraction and Formatting

Once `whisper_full()` completes execution, results reside inside the `whisper_state` structure and can be queried using public C APIs:

1. **Segments**: Text is split into timestamped segments. Retrieve the segment count via `whisper_full_n_segments()` [include/whisper.h:63]().
2. **Text Retrieval**: Obtain string content via `whisper_full_get_segment_text()` [include/whisper.h:65]().
3. **Timestamps**: Query start and end times using `whisper_full_get_segment_t0()` and `whisper_full_get_segment_t1()`.
4. **Token-Level Data**: `whisper_token_data` exposes token IDs (`id`), probabilities (`p`), log probabilities (`plog`), and DTW-aligned timestamps (`t_dtw`) [include/whisper.h:131-151]().

Formatting utilities in `examples/common.cpp` serialize these segments into standard formats such as JSON, SRT, VTT, or plain text.

Sources: [include/whisper.h:58-74](), [tests/test-vad-full.cpp:49-82]()

---

# Page: GGML Foundation

# GGML Foundation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ggml/include/ggml-cpu.h](ggml/include/ggml-cpu.h)
- [ggml/include/ggml-opt.h](ggml/include/ggml-opt.h)
- [ggml/include/ggml.h](ggml/include/ggml.h)
- [ggml/include/gguf.h](ggml/include/gguf.h)
- [ggml/src/ggml-cpu/ggml-cpu.c](ggml/src/ggml-cpu/ggml-cpu.c)
- [ggml/src/ggml-cpu/ggml-cpu.cpp](ggml/src/ggml-cpu/ggml-cpu.cpp)
- [ggml/src/ggml-cpu/ops.cpp](ggml/src/ggml-cpu/ops.cpp)
- [ggml/src/ggml-cpu/ops.h](ggml/src/ggml-cpu/ops.h)
- [ggml/src/ggml-cuda/opt-step-sgd.cu](ggml/src/ggml-cuda/opt-step-sgd.cu)
- [ggml/src/ggml-cuda/opt-step-sgd.cuh](ggml/src/ggml-cuda/opt-step-sgd.cuh)
- [ggml/src/ggml-impl.h](ggml/src/ggml-impl.h)
- [ggml/src/ggml-opt.cpp](ggml/src/ggml-opt.cpp)
- [ggml/src/ggml-vulkan/vulkan-shaders/opt_step_sgd.comp](ggml/src/ggml-vulkan/vulkan-shaders/opt_step_sgd.comp)
- [ggml/src/ggml.c](ggml/src/ggml.c)
- [ggml/src/gguf.cpp](ggml/src/gguf.cpp)

</details>



## Purpose and Scope

This document details the core GGML (Georgi Gerganov Machine Learning) tensor library, which acts as the computational foundation for whisper.cpp. GGML provides low-level tensor abstractions, multi-dimensional tensor operations, execution computation graphs, memory arenas, quantization primitives, and the GGUF model serialization format.

For information on how GGML integrates into the speech processing pipeline, see [Core Transcription Pipeline](#2.1). For details on backend execution and hardware acceleration, see [Backend System](#2.3).

Sources: [ggml/include/ggml.h:1-175]()

---

## Tensor Data Structure and Type System

### Tensor Metadata (`struct ggml_tensor`)

The fundamental unit of computation in GGML is `struct ggml_tensor`, which manages metadata, dimensions (`ne`), memory strides (`nb`), data types, and source tracking for automatic differentiation and graph tracing.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        Tensor["TensorAbstraction"]
        GraphNode["GraphOperationNode"]
    end

    subgraph "CodeEntitySpace"
        GGMLTensor["struct ggml_tensor<br/>ggml/include/ggml.h"] --> Type["enum ggml_type type"]
        GGMLTensor --> Data["void * data"]
        GGMLTensor --> NE["int64_t ne[4]"]
        GGMLTensor --> NB["size_t nb[4]"]
        GGMLTensor --> Op["enum ggml_op op"]
        GGMLTensor --> Src["struct ggml_tensor * src[10]"]
    end

    Tensor -.-> GGMLTensor
    GraphNode -.-> Op
```
*Figure 1: Bridging tensor abstractions to `struct ggml_tensor` code entities.*

Sources: [ggml/include/ggml.h:112-147]()

### Memory Layout and Non-Contiguous Strides

Tensors support non-contiguous memory access patterns via dimension strides (`nb`). Element addressing is computed dynamically without requiring physical memory reallocation during operations like transposition:

| Field | Description | Code Reference |
|-------|-------------|----------------|
| `ne[4]` | Number of elements per dimension | [ggml/include/ggml.h:125-129]() |
| `nb[4]` | Stride in bytes to the next element per dimension | [ggml/include/ggml.h:125-129]() |
| `data` | Raw pointer to underlying memory buffer | [ggml/include/ggml.h:131-147]() |

Sources: [ggml/include/ggml.h:112-149]()

---

## Type System & CPU Traits

GGML defines a wide variety of numerical and quantized types via `enum ggml_type`. CPU-specific execution traits (such as vector dot product routines and block sizes) are mapped through `struct ggml_type_traits_cpu`:

```c
static const struct ggml_type_traits_cpu type_traits_cpu[GGML_TYPE_COUNT] = {
    [GGML_TYPE_F32] = {
        .from_float               = (ggml_from_float_t) ggml_cpu_fp32_to_fp32,
        .vec_dot                  = (ggml_vec_dot_t) ggml_vec_dot_f32,
        .vec_dot_type             = GGML_TYPE_F32,
        .nrows                    = 1,
    },
    [GGML_TYPE_F16] = {
        .from_float               = (ggml_from_float_t) ggml_cpu_fp32_to_fp16,
        .vec_dot                  = (ggml_vec_dot_t) ggml_vec_dot_f16,
        .vec_dot_type             = GGML_TYPE_F16,
        .nrows                    = 1,
    },
    // ...
};
```

Sources: [ggml/src/ggml-cpu/ggml-cpu.c:215-240](), [ggml/include/ggml-cpu.h:117-122]()

---

## Computation Graphs & Execution Plans

Computation graphs (`struct ggml_cgraph`) record execution order for forward and backward passes. 

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        ExecPlan["ComputationExecutionPlan"]
        ComputeGraph["TopologicalOperationGraph"]
    end

    subgraph "CodeEntitySpace"
        CGraph["struct ggml_cgraph<br/>ggml/include/ggml.h"] --> Nodes["struct ggml_tensor ** nodes"]
        CGraph --> Leafs["struct ggml_tensor ** leafs"]
        CPlan["struct ggml_cplan<br/>ggml/include/ggml-cpu.h"] --> WorkData["uint8_t * work_data"]
        CPlan --> ThreadPool["struct ggml_threadpool * threadpool"]
        CPUBackend["ggml_backend_cpu_graph_compute<br/>ggml/src/ggml-cpu/ggml-cpu.cpp"] --> CPlan
    end

    ComputeGraph -.-> CGraph
    ExecPlan -.-> CPlan
```
*Figure 2: Computation Graph and Execution Plan mapping to code entities.*

### Graph Planning and Execution Flow
1. **Graph Construction**: Tensors are linked via operations, and expanded into a topologically sorted array.
2. **Plan Creation**: `ggml_graph_plan()` evaluates thread count, buffer requirements, and generates a `struct ggml_cplan` [ggml/include/ggml-cpu.h:66-69]().
3. **Execution**: `ggml_backend_cpu_graph_compute()` or `ggml_graph_compute()` executes the nodes using the allocated work buffers and thread pool [ggml/src/ggml-cpu/ggml-cpu.cpp:130-191]().

Sources: [ggml/include/ggml.h:744-762](), [ggml/include/ggml-cpu.h:12-25](), [ggml/src/ggml-cpu/ggml-cpu.cpp:130-191]()

---

## Memory Management

### Context Arenas (`struct ggml_context`)
To avoid runtime allocation overhead, tensors are allocated from a pre-sized arena managed by `struct ggml_context`:

```c
struct ggml_init_params params = {
    .mem_size   = 16*1024*1024,
    .mem_buffer = NULL,
    .no_alloc   = false,
};
struct ggml_context * ctx = ggml_init(params);
```

Sources: [ggml/include/ggml.h:35-41]()

---

## GGUF Serialization Format

GGUF is the binary format used to serialize models and tensors. It stores header metadata, key-value pairs, tensor descriptions, and raw alignment-padded binary data blobs.

```mermaid
graph TB
    subgraph "GGUF File Structure"
        Magic["File Magic 'GGUF'<br/>4 bytes"] --> Version["Version (uint32_t)"]
        Version --> TensorCount["Tensor Count (int64_t)"]
        TensorCount --> KVCount["KV Pairs Count (int64_t)"]
        KVCount --> KVPairs["Metadata KV Pairs<br/>struct gguf_kv"]
        KVPairs --> TensorInfos["Tensor Metadata Info<br/>struct gguf_tensor_info"]
        TensorInfos --> TensorBlob["Tensor Data Binary Blob<br/>Aligned to general.alignment"]
    end
```
*Figure 3: GGUF binary format serialization flow.*

### Key Context Structure
The parsing and generation API centers around `struct gguf_context`:
- `kv`: Vector of parsed key-value configuration items (`struct gguf_kv`) [ggml/src/gguf.cpp:217-220]().
- `info`: Vector of tensor metadata entries (`struct gguf_tensor_info`) [ggml/src/gguf.cpp:217-221]().
- `alignment`: Boundary alignment (default `GGUF_DEFAULT_ALIGNMENT` = 32 bytes) [ggml/src/gguf.cpp:223]().

Sources: [ggml/include/gguf.h:1-35](), [ggml/src/gguf.cpp:131-227]()

---

## High-Level Optimization (`ggml-opt`)

In addition to core inference primitives, the `ggml-opt` module provides high-level abstractions for dataset management, loss calculation, and optimization algorithms (such as AdamW and SGD) built on top of GGML computation graphs [ggml/include/ggml-opt.h:1-131]().

Sources: [ggml/include/ggml-opt.h:1-149](), [ggml/src/ggml-opt.cpp:16-83]()

---

# Page: Backend System

# Backend System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ggml/CMakeLists.txt](ggml/CMakeLists.txt)
- [ggml/cmake/common.cmake](ggml/cmake/common.cmake)
- [ggml/include/ggml-alloc.h](ggml/include/ggml-alloc.h)
- [ggml/include/ggml-backend.h](ggml/include/ggml-backend.h)
- [ggml/include/ggml-opencl.h](ggml/include/ggml-opencl.h)
- [ggml/include/ggml-rpc.h](ggml/include/ggml-rpc.h)
- [ggml/include/ggml-webgpu.h](ggml/include/ggml-webgpu.h)
- [ggml/src/CMakeLists.txt](ggml/src/CMakeLists.txt)
- [ggml/src/ggml-alloc.c](ggml/src/ggml-alloc.c)
- [ggml/src/ggml-backend-impl.h](ggml/src/ggml-backend-impl.h)
- [ggml/src/ggml-backend-meta.cpp](ggml/src/ggml-backend-meta.cpp)
- [ggml/src/ggml-backend-reg.cpp](ggml/src/ggml-backend-reg.cpp)
- [ggml/src/ggml-backend.cpp](ggml/src/ggml-backend.cpp)
- [ggml/src/ggml-cpu/CMakeLists.txt](ggml/src/ggml-cpu/CMakeLists.txt)
- [ggml/src/ggml-cpu/llamafile/sgemm.cpp](ggml/src/ggml-cpu/llamafile/sgemm.cpp)
- [ggml/src/ggml-cpu/llamafile/sgemm.h](ggml/src/ggml-cpu/llamafile/sgemm.h)
- [ggml/src/ggml-cuda/CMakeLists.txt](ggml/src/ggml-cuda/CMakeLists.txt)
- [ggml/src/ggml-hip/CMakeLists.txt](ggml/src/ggml-hip/CMakeLists.txt)
- [ggml/src/ggml-musa/CMakeLists.txt](ggml/src/ggml-musa/CMakeLists.txt)
- [ggml/src/ggml-rpc/ggml-rpc.cpp](ggml/src/ggml-rpc/ggml-rpc.cpp)

</details>



## Purpose and Scope

The Backend System is GGML's foundational abstraction layer that provides unified access to diverse hardware acceleration platforms including CPUs, GPUs, and specialized AI accelerators. This system handles backend registration, device enumeration, memory management, graph allocation, and computation scheduling across heterogeneous hardware environments.

For information about remote and distributed execution models, see [Remote and Distributed Backends](#2.3.1). For specific hardware backend implementations, see [Hardware Acceleration](#2.4). For details about core GGML tensor operations and graph construction, see [GGML Foundation](#2.2).

Sources: [ggml/include/ggml-backend.h:1-113](), [ggml/src/ggml-backend.cpp:1-92]()

## Backend Architecture Overview

The backend system implements a multi-layered architecture that abstracts hardware differences through standardized interfaces for registration, memory management, and computation.

### Backend System Components

```mermaid
graph TB
    subgraph "Registration Layer"
        Registry["ggml_backend_registry"]
        RegEntry["ggml_backend_reg_entry"]
        DynLoader["dl_load_library"]
    end
    
    subgraph "Device Layer"
        DevMgmt["ggml_backend_dev_t"]
        DevProps["ggml_backend_dev_props"]
        DevInterface["ggml_backend_dev_i"]
    end
    
    subgraph "Memory Layer"
        BufferType["ggml_backend_buffer_type_t"]
        Buffer["ggml_backend_buffer_t"]
        Allocator["ggml_tallocr / ggml_dyn_tallocr"]
    end
    
    subgraph "Computation Layer"
        Backend["ggml_backend_t"]
        GraphPlan["ggml_backend_graph_plan_t"]
    end
    
    subgraph "Hardware Backends"
        CPU["ggml_backend_cpu_reg"]
        CUDA["ggml_backend_cuda_reg"]
        Metal["ggml_backend_metal_reg"]
        Vulkan["ggml_backend_vk_reg"]
        SYCL["ggml_backend_sycl_reg"]
    end
    
    Registry --> RegEntry
    RegEntry --> DevMgmt
    DevMgmt --> DevInterface
    DevMgmt --> BufferType
    BufferType --> Buffer
    Buffer --> Allocator
    Backend --> DevMgmt
    Backend --> GraphPlan
    
    CPU --> DevInterface
    CUDA --> DevInterface
    Metal --> DevInterface
    Vulkan --> DevInterface
    SYCL --> DevInterface
```

Sources: [ggml/src/ggml-backend.cpp:31-240](), [ggml/src/ggml-backend-reg.cpp:106-212](), [ggml/include/ggml-backend.h:24-31]()

## Backend Registration System

The registration system manages backend discovery, initialization, and dynamic loading through a centralized registry that maintains all available compute backends.

### Backend Registry Implementation

The `ggml_backend_registry` structure manages all registered backends. The registry maintains two primary collections: a vector of `ggml_backend_reg_entry` structures for backends and a vector of `ggml_backend_dev_t` pointers for devices [ggml/src/ggml-backend-reg.cpp:115-117]().

**Registry Initialization and Registration Flow**

```mermaid
graph TB
    subgraph "Singleton Registry"
        Registry["ggml_backend_registry"]
        Constructor["ggml_backend_registry()"]
    end
    
    subgraph "Backend Entry Storage"
        BackendsVec["std::vector<ggml_backend_reg_entry>"]
        RegEntry["ggml_backend_reg_entry"]
    end
    
    subgraph "Device Storage"
        DevicesVec["std::vector<ggml_backend_dev_t>"]
    end
    
    subgraph "Registration Methods"
        RegisterBackend["register_backend(reg, handle)"]
        RegisterDevice["register_device(device)"]
    end
    
    subgraph "Statically Linked Backends"
        CPUReg["ggml_backend_cpu_reg()"]
        CUDAReg["ggml_backend_cuda_reg()"]
        MetalReg["ggml_backend_metal_reg()"]
        VulkanReg["ggml_backend_vk_reg()"]
        SYCLReg["ggml_backend_sycl_reg()"]
        CANNReg["ggml_backend_cann_reg()"]
        OpenCLReg["ggml_backend_opencl_reg()"]
    end
    
    Registry --> Constructor
    Constructor --> RegisterBackend
    
    Registry --> BackendsVec
    Registry --> DevicesVec
    BackendsVec --> RegEntry
    
    RegisterBackend --> BackendsVec
    RegisterBackend --> RegisterDevice
    RegisterDevice --> DevicesVec
    
    Constructor --> CUDAReg
    Constructor --> MetalReg
    Constructor --> SYCLReg
    Constructor --> VulkanReg
    Constructor --> CANNReg
    Constructor --> OpenCLReg
    Constructor --> CPUReg
    
    CUDAReg --> RegisterBackend
    MetalReg --> RegisterBackend
    SYCLReg --> RegisterBackend
    VulkanReg --> RegisterBackend
    CANNReg --> RegisterBackend
    OpenCLReg --> RegisterBackend
    CPUReg --> RegisterBackend
```

The registry constructor automatically invokes backend registration functions for all statically-linked backends [ggml/src/ggml-backend-reg.cpp:119-174](). Each registered backend may expose multiple devices through `ggml_backend_reg_dev_count()` and `ggml_backend_reg_dev_get()` [ggml/src/ggml-backend-reg.cpp:202-204]().

Sources: [ggml/src/ggml-backend-reg.cpp:111-174](), [ggml/src/ggml-backend-reg.cpp:186-211]()

### Dynamic Backend Loading

The system supports loading backends from shared libraries at runtime via `ggml_backend_load()` and automatic discovery through dynamic loading helpers [ggml/src/ggml-backend-reg.cpp:220-248]().

**Dynamic Loading and Validation Process**

```mermaid
graph TB
    subgraph "Public API"
        LoadPath["ggml_backend_load(path)"]
    end
    
    subgraph "Library Loading"
        DLLoad["dl_load_library(path)"]
    end
    
    subgraph "Symbol Resolution"
        ScoreFunc["ggml_backend_score_t score_fn"]
        InitFunc["ggml_backend_init_t init_fn"]
    end
    
    subgraph "Validation"
        ScoreCheck["score_fn() > 0"]
        APIVersionCheck["reg->api_version == GGML_BACKEND_API_VERSION"]
        RegCreate["backend_init_fn() -> ggml_backend_reg_t"]
    end
    
    subgraph "Registration"
        RegBackend["register_backend(reg, handle)"]
    end
    
    LoadPath --> DLLoad
    DLLoad --> ScoreFunc
    DLLoad --> InitFunc
    
    ScoreFunc --> ScoreCheck
    InitFunc --> RegCreate
    RegCreate --> APIVersionCheck
    APIVersionCheck --> RegBackend
```

Sources: [ggml/src/ggml-backend-reg.cpp:220-254](), [ggml/src/ggml-backend-reg.cpp:450-549]()

## Memory Management System

The backend system implements a hierarchical memory management architecture that abstracts device-specific memory allocation and provides unified buffer interfaces via `ggml_backend_buffer_type_t` and `ggml_backend_buffer_t` [ggml/include/ggml-backend.h:24-25]().

### Buffer Type and Buffer Hierarchy

```mermaid
graph TB
    subgraph "Buffer Types"
        BufferTypeInterface["ggml_backend_buffer_type_i"]
        BufferType["ggml_backend_buffer_type_t"]
    end
    
    subgraph "Buffer Implementation"
        BufferInterface["ggml_backend_buffer_i"]
        Buffer["ggml_backend_buffer_t"]
        BasePtr["get_base()"]
    end
    
    subgraph "Memory Operations"
        AllocBuffer["alloc_buffer()"]
        SetTensor["set_tensor()"]
        GetTensor["get_tensor()"]
    end
    
    BufferType --> BufferTypeInterface
    Buffer --> BufferInterface
    
    BufferTypeInterface --> AllocBuffer
    BufferInterface --> BasePtr
    BufferInterface --> SetTensor
    BufferInterface --> GetTensor
```

Sources: [ggml/src/ggml-backend-impl.h:17-35](), [ggml/src/ggml-backend-impl.h:46-67](), [ggml/src/ggml-backend.cpp:34-150]()

## Graph Allocator and Scheduling

The system provides memory allocation for computation graphs with support for memory reuse through `ggml_tallocr` and `ggml_dyn_tallocr` [ggml/src/ggml-alloc.c:60-125]().

```mermaid
graph TB
    subgraph "Allocator Components"
        TAllocr["ggml_tallocr"]
        DynTAllocr["ggml_dyn_tallocr"]
        FreeBlock["free_block"]
    end
    
    subgraph "Allocation Strategy"
        StaticAlloc["ggml_tallocr_alloc()"]
        DynamicAlloc["ggml_dyn_tallocr_insert_block()"]
    end
    
    TAllocr --> StaticAlloc
    DynTAllocr --> DynamicAlloc
    DynamicAlloc --> FreeBlock
```

Sources: [ggml/src/ggml-alloc.c:60-91](), [ggml/src/ggml-alloc.c:120-150]()

## Remote and Distributed Backends

GGML supports remote execution and tensor parallelism through specialized backends such as the RPC backend and meta backend [ggml/src/ggml-rpc/ggml-rpc.cpp:1-85](), [ggml/src/ggml-backend-meta.cpp:1-50]().

- For details, see [Remote and Distributed Backends](#2.3.1).

Sources: [ggml/src/ggml-rpc/ggml-rpc.cpp:1-85](), [ggml/src/ggml-backend-meta.cpp:1-50]()

---

# Page: Remote and Distributed Backends

# Remote and Distributed Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ggml/include/ggml-alloc.h](ggml/include/ggml-alloc.h)
- [ggml/include/ggml-backend.h](ggml/include/ggml-backend.h)
- [ggml/include/ggml-rpc.h](ggml/include/ggml-rpc.h)
- [ggml/src/ggml-alloc.c](ggml/src/ggml-alloc.c)
- [ggml/src/ggml-backend-impl.h](ggml/src/ggml-backend-impl.h)
- [ggml/src/ggml-backend-meta.cpp](ggml/src/ggml-backend-meta.cpp)
- [ggml/src/ggml-backend.cpp](ggml/src/ggml-backend.cpp)
- [ggml/src/ggml-rpc/CMakeLists.txt](ggml/src/ggml-rpc/CMakeLists.txt)
- [ggml/src/ggml-rpc/ggml-rpc.cpp](ggml/src/ggml-rpc/ggml-rpc.cpp)
- [ggml/src/ggml-rpc/transport-apple.cpp](ggml/src/ggml-rpc/transport-apple.cpp)
- [ggml/src/ggml-rpc/transport-apple.h](ggml/src/ggml-rpc/transport-apple.h)
- [ggml/src/ggml-rpc/transport.cpp](ggml/src/ggml-rpc/transport.cpp)
- [ggml/src/ggml-rpc/transport.h](ggml/src/ggml-rpc/transport.h)

</details>



## Purpose and Scope
This page documents the remote and distributed computation architecture provided by `ggml` and utilized by `whisper.cpp`. This subsystem enables scaling inference workloads beyond a single host or local hardware accelerator. It covers the **RPC backend** (`ggml-rpc`) for executing computation on remote server nodes, the **Meta backend** (`ggml-backend-meta`) for orchestrating tensor parallelism across multiple devices or nodes, and the **paravirtualized/hardware transports** (including TCP, Linux InfiniBand/RoCE, and Apple RDMA-over-Thunderbolt) used to transport tensor data across machines and virtualized environments [ggml/src/ggml-rpc/ggml-rpc.cpp:1-85](), [ggml/src/ggml-backend-meta.cpp:1-83](), [ggml/src/ggml-rpc/transport.cpp:1-125]().

Sources: [ggml/src/ggml-rpc/ggml-rpc.cpp:1-85](), [ggml/src/ggml-backend-meta.cpp:1-83](), [ggml/src/ggml-rpc/transport.cpp:1-125]()

---

## 1. The RPC Backend (`ggml-rpc`)

The RPC backend implements a client-server proxy pattern over the standard `ggml_backend_t` interface. This allows a local `whisper.cpp` client instance to offload tensor memory allocation, buffer management, and graph computation to one or more remote servers over a network socket [ggml/include/ggml-rpc.h:1-35]().

### Core Components and Data Structures
- **`ggml_backend_rpc_init`**: Defined in [ggml/include/ggml-rpc.h:20](), this function initializes a client backend instance connected to a remote endpoint and selects a target device index on that server.
- **`rpc_tensor`**: To transmit tensor graphs and descriptors across the network, `ggml_tensor` structures are packed into a serialized `rpc_tensor` layout [ggml/src/ggml-rpc/ggml-rpc.cpp:38-56](). Every field including dimensions (`ne`), strides (`nb`), operator type (`op`), operator parameters (`op_params`), and source pointer IDs is serialized with strict 8-byte alignment assertions [ggml/src/ggml-rpc/ggml-rpc.cpp:58]().
- **`rpc_cmd` Protocol Enum**: Defines the command set transmitted from client to server, including buffer allocation (`RPC_CMD_ALLOC_BUFFER`), tensor transfer (`RPC_CMD_SET_TENSOR`, `RPC_CMD_GET_TENSOR`), and graph execution (`RPC_CMD_GRAPH_COMPUTE`) [ggml/src/ggml-rpc/ggml-rpc.cpp:61-82]().

```mermaid
graph TD
    ClientApp["whisper.cpp Client"] -->| "ggml_backend_rpc_init" | RpcBackend["ggml_backend_t (ggml-rpc)"]
    RpcBackend -->| "socket_t::connect" | Transport["socket_t & Transport Layer"]
    Transport -->| "send_msg (RPC_CMD_GRAPH_COMPUTE)" | Server["ggml_backend_rpc_start_server"]
    Server -->| "Dispatch to Local Device" | LocalBackend["Local ggml_backend_t"]
    LocalBackend -->| "Return Computation Result" | Transport
    Transport -->| "Response Data" | RpcBackend
```
*Diagram: Code Entity Architecture for the RPC Client-Server Pipeline*

Sources: [ggml/include/ggml-rpc.h:1-35](), [ggml/src/ggml-rpc/ggml-rpc.cpp:38-82](), [ggml/src/ggml-rpc/transport.cpp:1-35]()

---

## 2. Meta Backend and Tensor Parallelism (`ggml-backend-meta`)

The meta backend (`ggml-backend-meta`) acts as an aggregator and scheduler that unites multiple underlying simple backends (`simple_devs`) into a single logical device [ggml/src/ggml-backend-meta.cpp:54-83](). It is primarily used for **tensor parallelism**, splitting large model layers across multiple local accelerators or remote RPC endpoints.

### Implementation and Sharding Logic
- **`ggml_backend_meta_device_context`**: Manages a vector of underlying device pointers (`simple_devs`), a custom splitting state callback (`get_split_state`), and a unified device name and description string [ggml/src/ggml-backend-meta.cpp:54-83]().
- **`ggml_backend_meta_split_axis`**: Defines how tensor operations and weights are partitioned across parallel devices. Supported axes include:
  - `GGML_BACKEND_SPLIT_AXIS_0` through `3`: Split tensor dimensions along axes 0 to 3 [ggml/src/ggml-backend-meta.cpp:27-36]().
  - `GGML_BACKEND_SPLIT_AXIS_MIRRORED`: Replicates identical weights/tensors across all devices for redundant execution [ggml/src/ggml-backend-meta.cpp:37-38]().
  - `GGML_BACKEND_SPLIT_AXIS_PARTIAL`: Partitions reduction operations or partial sums across devices [ggml/src/ggml-backend-meta.cpp:39-40]().

```mermaid
graph TD
    MetaInit["ggml_backend_meta_device_init_backend"] --> MetaCtx["ggml_backend_meta_device_context"]
    MetaCtx --> SupportsOp["ggml_backend_meta_device_supports_op"]
    MetaCtx --> GetProps["ggml_backend_meta_device_get_props"]
    GetProps --> Dev0["simple_devs[0] (ggml_backend_t)"]
    GetProps --> Dev1["simple_devs[1] (ggml_backend_t)"]
    GetProps --> DevN["simple_devs[N] (ggml_backend_t)"]
```
*Diagram: Meta Backend Device Aggregation and Sharding Flow*

Sources: [ggml/src/ggml-backend-meta.cpp:1-167]()

---

## 3. Transports and Low-Latency Network Layers

Communication between the RPC client and server is handled by the `socket_t` abstraction layer located in `ggml/src/ggml-rpc/transport.cpp` [ggml/src/ggml-rpc/transport.h:1-38](), [ggml/src/ggml-rpc/transport.cpp:1-152](). It supports standard TCP sockets as a fallback, alongside specialized high-performance RDMA transports [ggml/src/ggml-rpc/CMakeLists.txt:1-49]().

### Transport Modes
1. **TCP Sockets**: Default fallback transport using standard BSD sockets with `TCP_NODELAY` enabled to minimize packetization latency [ggml/src/ggml-rpc/transport.cpp:11-19]().
2. **Linux RDMA / RoCE (`ibverbs`)**: Enabled via `GGML_RPC_RDMA`, utilizing `libibverbs` to perform Zero-Copy RDMA data transfers over InfiniBand or RoCEv2 interfaces [ggml/src/ggml-rpc/CMakeLists.txt:21-49](), [ggml/src/ggml-rpc/transport.cpp:49-122]().
3. **Apple RDMA-over-Thunderbolt (`transport-apple.cpp`)**: A specialized paravirtualized transport optimized for Apple Silicon machines interconnected via Thunderbolt bridges [ggml/src/ggml-rpc/transport-apple.cpp:16-35](). 
   - Uses Unreliable Connection (UC) queue pairs with a fixed 128 KiB stride frame structure [ggml/src/ggml-rpc/transport-apple.cpp:21-32]().
   - Manages hardware credit-based flow control matching Apple's TN3205 low-latency recommendations [ggml/src/ggml-rpc/transport-apple.cpp:21-27]().

Sources: [ggml/src/ggml-rpc/transport.h:1-38](), [ggml/src/ggml-rpc/transport.cpp:1-152](), [ggml/src/ggml-rpc/CMakeLists.txt:1-49](), [ggml/src/ggml-rpc/transport-apple.cpp:16-35]()

---

## 4. Execution Flow & Data Movement

When a computation graph is executed over distributed backends, tensors are mapped to remote memory buffers, and operations are dispatched asynchronously or synchronously across the network link.

```mermaid
sequenceDiagram
    participant App as whisper.cpp Engine
    participant RPC as ggml_backend_rpc
    participant Trans as socket_t & Transport
    participant Srv as Remote Server Node

    App->>RPC: ggml_backend_graph_compute(backend, cgraph)
    Note over RPC: Serialize cgraph and rpc_tensors
    RPC->>Trans: send_msg(RPC_CMD_GRAPH_COMPUTE)
    Trans->>Srv: Stream Network Packets (TCP / RDMA / Thunderbolt)
    Note over Srv: Deserialize graph and resolve remote pointers
    Srv->>Srv: Execute local hardware graph compute
    Srv->>Trans: Send execution status and output tensors
    Trans->>RPC: Receive response payload
    RPC->>App: Return GGML_STATUS_SUCCESS
```
*Diagram: Sequence Flow of Distributed Graph Execution*

Sources: [ggml/src/ggml-rpc/ggml-rpc.cpp:1-85](), [ggml/src/ggml-rpc/transport.h:1-35](), [ggml/src/ggml-rpc/transport-apple.cpp:43-129]()

---

# Page: Hardware Acceleration

# Hardware Acceleration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ggml/CMakeLists.txt](ggml/CMakeLists.txt)
- [ggml/cmake/common.cmake](ggml/cmake/common.cmake)
- [ggml/include/ggml-blas.h](ggml/include/ggml-blas.h)
- [ggml/include/ggml-opencl.h](ggml/include/ggml-opencl.h)
- [ggml/include/ggml-sycl.h](ggml/include/ggml-sycl.h)
- [ggml/include/ggml-vulkan.h](ggml/include/ggml-vulkan.h)
- [ggml/include/ggml-webgpu.h](ggml/include/ggml-webgpu.h)
- [ggml/src/CMakeLists.txt](ggml/src/CMakeLists.txt)
- [ggml/src/ggml-backend-reg.cpp](ggml/src/ggml-backend-reg.cpp)
- [ggml/src/ggml-cpu/CMakeLists.txt](ggml/src/ggml-cpu/CMakeLists.txt)
- [ggml/src/ggml-cpu/llamafile/sgemm.cpp](ggml/src/ggml-cpu/llamafile/sgemm.cpp)
- [ggml/src/ggml-cpu/llamafile/sgemm.h](ggml/src/ggml-cpu/llamafile/sgemm.h)
- [ggml/src/ggml-cuda/CMakeLists.txt](ggml/src/ggml-cuda/CMakeLists.txt)
- [ggml/src/ggml-hip/CMakeLists.txt](ggml/src/ggml-hip/CMakeLists.txt)
- [ggml/src/ggml-musa/CMakeLists.txt](ggml/src/ggml-musa/CMakeLists.txt)

</details>



## Purpose and Scope

This document provides an overview of hardware acceleration support in `whisper.cpp`, describing the available acceleration backends, their integration with the GGML tensor library, and build configuration options. For details on the backend abstraction layer and registration mechanism, see [Backend System](#2.3). For implementation details of specific backends, see sections [Vulkan Backend](#2.4.1) through [Hexagon and NPU Backends](#2.4.9).

Hardware acceleration in `whisper.cpp` is provided through the GGML backend system, which supports multiple hardware platforms including NVIDIA GPUs, Apple Silicon, Intel GPUs, AMD GPUs, NPUs, and various CPU optimizations. The modular architecture allows the same binary to leverage different hardware depending on availability and configuration.

Sources: [ggml/src/ggml-backend-reg.cpp:180-325](), [ggml/src/ggml-backend-reg.cpp:417-425]()

## Backend Architecture Overview

The backend architecture consists of three layers:
1. **Application Layer**: The `whisper.cpp` core library interfaces with GGML for tensor operations.
2. **Backend Registry**: The `ggml_backend_registry` (`ggml/src/ggml-backend-reg.cpp`) manages backend registration and device enumeration [ggml/src/ggml-backend-reg.cpp:115-218]().
3. **Backend Implementations**: Modular backends for different hardware platforms.

### Hardware to Code Mapping

The following diagram maps physical hardware and acceleration APIs to their respective implementation files and primary entry points within the codebase.

Title: "Hardware Acceleration Backend Mapping"
```mermaid
graph TB
    subgraph "NVIDIA / AMD / Moore Threads"
        CUDA_HW["NVIDIA GPU"] --> CUDA_BE["ggml-cuda.cu<br/>ggml_backend_cuda_init"]
        HIP_HW["AMD GPU"] --> HIP_BE["ggml-hip/CMakeLists.txt<br/>GGML_USE_HIP"]
        MUSA_HW["Moore Threads"] --> MUSA_BE["ggml-musa/CMakeLists.txt<br/>GGML_USE_MUSA"]
    end

    subgraph "Apple Silicon"
        METAL_HW["Apple GPU"] --> METAL_BE["ggml-metal.h<br/>ggml_backend_metal_init"]
        ANE_HW["Neural Engine"] --> COREML_BE["whisper-encoder-coreml.mm"]
    end

    subgraph "Cross-Platform / Intel / Huawei"
        VK_HW["Vulkan Devices"] --> VK_BE["ggml-vulkan.cpp<br/>ggml_backend_vk_init"]
        SYCL_HW["Intel GPU"] --> SYCL_BE["ggml-sycl.cpp<br/>ggml_backend_sycl_init"]
        CANN_HW["Huawei Ascend"] --> CANN_BE["ggml-cann.cpp<br/>ggml_backend_cann_init"]
    end

    subgraph "CPU Architectures"
        ARM_HW["ARMv8/v9"] --> KAI_BE["repack.cpp<br/>ggml_cpu_repack"]
        X86_HW["x86-64"] --> AMX_BE["amx.cpp<br/>ggml_cpu_amx"]
    end

    CUDA_BE --> REG["ggml_backend_reg_t"]
    METAL_BE --> REG
    VK_BE --> REG
    SYCL_BE --> REG
    CANN_BE --> REG
```
Sources: [ggml/src/ggml-backend-reg.cpp:115-218](), [ggml/src/ggml-cpu/ggml-cpu/repack.cpp:1-40](), [ggml/src/ggml-cpu/amx/amx.cpp:1-40]()

## Backend Registration and Initialization

Backends are registered in priority order during static initialization. GPU backends are registered first, followed by accelerators, then CPU-based backends. The CPU backend is always registered last as a fallback. Each backend registers one or more devices through `ggml_backend_reg_dev_get()` [ggml/src/ggml-backend-reg.cpp:184-221]().

The registration order affects backend selection when using `ggml_backend_init_best()` [ggml/src/ggml-backend-reg.cpp:417-425](), which selects the first available backend of type GPU, integrated GPU, or CPU in priority order.

Sources: [ggml/src/ggml-backend-reg.cpp:184-221](), [ggml/src/ggml-backend-reg.cpp:417-425]()

## Hardware Acceleration Backends

### Vulkan Backend
The Vulkan backend provides cross-platform GPU acceleration using SPIR-V shaders, custom pipeline management, cooperative matrix operations, and flash-attention shaders across multi-vendor GPUs [ggml/src/ggml-backend-reg.cpp:130-136](). For details, see [Vulkan Backend](#2.4.1).

Sources: [ggml/src/ggml-backend-reg.cpp:130-136]()

### CUDA Backend
The CUDA backend provides NVIDIA GPU acceleration using custom MMQ/MMF/MMVQ kernels, robust memory management pools, and individual operation dispatch. It also includes HIP and MUSA vendor layers for AMD and Moore Threads hardware [ggml/src/ggml-backend-reg.cpp:33-36](). For details, including Flash Attention optimizations, see [CUDA Backend](#2.4.2).

Sources: [ggml/src/ggml-backend-reg.cpp:33-36]()

### Metal Backend
The Metal backend delivers native GPU acceleration on macOS and iOS platforms using embedded shader libraries, pipeline caching, custom operator encoding, and automatic performance tuning, along with CoreML/ANE offloading for encoders [ggml/src/ggml-backend-reg.cpp:37-40](). For details, see [Metal Backend](#2.4.3).

Sources: [ggml/src/ggml-backend-reg.cpp:37-40]()

### SYCL Backend
The SYCL backend enables Intel GPU acceleration using DPC++ kernels, oneDNN/oneMKL GEMM routines, flash attention primitives, and modular per-op source files [ggml/src/ggml-backend-reg.cpp:41-44](). For details, see [SYCL Backend](#2.4.4).

Sources: [ggml/src/ggml-backend-reg.cpp:41-44]()

### CANN Backend
The CANN backend integrates Huawei Ascend NPUs using ACLNN operations, specialized memory pools, NZ weight layouts, and ACL graph execution mode [ggml/src/ggml-backend-reg.cpp:77-80](). For details, see [CANN Backend](#2.4.5).

Sources: [ggml/src/ggml-backend-reg.cpp:77-80]()

### OpenCL Backend
The OpenCL backend provides broad GPU support (such as Qualcomm Adreno and Intel integrated GPUs) featuring kernel compilation caching, noshuffle quantized GEMM/GEMV kernels, MoE kernels, and opencl flash attention [ggml/src/ggml-backend-reg.cpp:57-60](). For details, see [OpenCL Backend](#2.4.6).

Sources: [ggml/src/ggml-backend-reg.cpp:57-60]()

### CPU Optimizations
The CPU backend optimizes performance via SIMD instruction mappings (AVX2, NEON, SVE, RVV, VSX), weight repacking, llamafile sgemm routines, AMX tiles, KleidiAI micro-kernels, SpacemiT IME, and runtime variant dispatch [ggml/src/ggml-cpu/CMakeLists.txt:20-100](). For details, see [CPU Optimizations](#2.4.7).

Sources: [ggml/src/ggml-cpu/CMakeLists.txt:20-100]()

### WebGPU Backend
The WebGPU/Dawn backend provides browser and native execution using WGSL shader templating and embedding pipelines, along with high-performance matmul and flash-attention shaders [ggml/src/ggml-backend-reg.cpp:49-52](). For details, see [WebGPU Backend](#2.4.8).

Sources: [ggml/src/ggml-backend-reg.cpp:49-52]()

### Hexagon and NPU Backends
This category covers specialized neural processing units and accelerators such as Qualcomm Hexagon HTP/HVX/HMX, zDNN, ZenDNN, BLAS, OpenVINO, and Vitis AI for targeted op offload and DSP acceleration [ggml/src/ggml-backend-reg.cpp:53-88](). For details, see [Hexagon and NPU Backends](#2.4.9).

Sources: [ggml/src/ggml-backend-reg.cpp:53-88]()

## Dynamic Backend Loading

When `GGML_BACKEND_DL` is enabled, backends are loaded as dynamic libraries at runtime [ggml/src/ggml-backend-reg.cpp:220-250]().

Title: "Dynamic Backend Loading Sequence"
```mermaid
sequenceDiagram
    participant App as whisper.cpp
    participant Reg as ggml_backend_registry
    participant DL as DynamicLoader
    participant BE as libggml-backend-cuda.so

    App->>Reg: ggml_backend_registry()
    Reg->>DL: Search for dynamic libraries
    DL->>BE: dl_load_library()
    BE->>Reg: ggml_backend_score()
    Note over BE,Reg: Check if driver/hardware present
    Reg->>BE: backend_init_fn()
    BE->>Reg: Return ggml_backend_reg_t
    Reg->>App: Registration Complete
```
Sources: [ggml/src/ggml-backend-reg.cpp:220-250]()

## Build Configuration Reference

### Common CMake Options

| Option | Description |
| :--- | :--- |
| `GGML_CUDA=ON` | NVIDIA GPUs support |
| `GGML_METAL=ON` | Apple Silicon (default ON on macOS) |
| `GGML_VULKAN=ON` | Cross-platform GPU |
| `GGML_SYCL=ON` | Intel GPUs |
| `GGML_CANN=ON` | Huawei Ascend NPU |
| `GGML_NATIVE=ON` | Auto-detect CPU features |
| `GGML_CPU_KLEIDIAI=ON` | ARM KleidiAI optimizations |
| `GGML_BACKEND_DL=ON` | Dynamic backend loading |

Sources: [ggml/CMakeLists.txt:121-160](), [ggml/src/CMakeLists.txt:188-195]()

---

# Page: Vulkan Backend

# Vulkan Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ggml/src/ggml-cuda/lightning-indexer.cu](ggml/src/ggml-cuda/lightning-indexer.cu)
- [ggml/src/ggml-metal/kernels/fa_aux.metal](ggml/src/ggml-metal/kernels/fa_aux.metal)
- [ggml/src/ggml-vulkan/CMakeLists.txt](ggml/src/ggml-vulkan/CMakeLists.txt)
- [ggml/src/ggml-vulkan/ggml-vulkan-buffers.cpp](ggml/src/ggml-vulkan/ggml-vulkan-buffers.cpp)
- [ggml/src/ggml-vulkan/ggml-vulkan-common.h](ggml/src/ggml-vulkan/ggml-vulkan-common.h)
- [ggml/src/ggml-vulkan/ggml-vulkan-debug.cpp](ggml/src/ggml-vulkan/ggml-vulkan-debug.cpp)
- [ggml/src/ggml-vulkan/ggml-vulkan-push-constants.h](ggml/src/ggml-vulkan/ggml-vulkan-push-constants.h)
- [ggml/src/ggml-vulkan/ggml-vulkan-types.h](ggml/src/ggml-vulkan/ggml-vulkan-types.h)
- [ggml/src/ggml-vulkan/ggml-vulkan.cpp](ggml/src/ggml-vulkan/ggml-vulkan.cpp)
- [ggml/src/ggml-vulkan/vulkan-shaders/CMakeLists.txt](ggml/src/ggml-vulkan/vulkan-shaders/CMakeLists.txt)
- [ggml/src/ggml-vulkan/vulkan-shaders/conv2d_mm.comp](ggml/src/ggml-vulkan/vulkan-shaders/conv2d_mm.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/conv3d_mm.comp](ggml/src/ggml-vulkan/vulkan-shaders/conv3d_mm.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/count_experts.comp](ggml/src/ggml-vulkan/vulkan-shaders/count_experts.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/cumsum.comp](ggml/src/ggml-vulkan/vulkan-shaders/cumsum.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/cumsum_multipass1.comp](ggml/src/ggml-vulkan/vulkan-shaders/cumsum_multipass1.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/cumsum_multipass2.comp](ggml/src/ggml-vulkan/vulkan-shaders/cumsum_multipass2.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/dequant_funcs.glsl](ggml/src/ggml-vulkan/vulkan-shaders/dequant_funcs.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/dequant_funcs_cm2.glsl](ggml/src/ggml-vulkan/vulkan-shaders/dequant_funcs_cm2.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/dsv4_hc_comb.comp](ggml/src/ggml-vulkan/vulkan-shaders/dsv4_hc_comb.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/dsv4_hc_post.comp](ggml/src/ggml-vulkan/vulkan-shaders/dsv4_hc_post.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/dsv4_hc_pre.comp](ggml/src/ggml-vulkan/vulkan-shaders/dsv4_hc_pre.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/fa_types.glsl](ggml/src/ggml-vulkan/vulkan-shaders/fa_types.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/feature-tests/coopmat2_decode_vector.comp](ggml/src/ggml-vulkan/vulkan-shaders/feature-tests/coopmat2_decode_vector.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn.comp](ggml/src/ggml-vulkan/vulkan-shaders/flash_attn.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_base.glsl](ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_base.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_cm1.comp](ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_cm1.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_cm2.comp](ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_cm2.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_decode_phase_1.comp](ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_decode_phase_1.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_decode_phase_2.comp](ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_decode_phase_2.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_dequant.glsl](ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_dequant.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_mmq_funcs.glsl](ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_mmq_funcs.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_sparse_compact.comp](ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_sparse_compact.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_split_k_reduce.comp](ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_split_k_reduce.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/generic_unary_head.glsl](ggml/src/ggml-vulkan/vulkan-shaders/generic_unary_head.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/ggml_type_ids.glsl](ggml/src/ggml-vulkan/vulkan-shaders/ggml_type_ids.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/glu_head.glsl](ggml/src/ggml-vulkan/vulkan-shaders/glu_head.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/glu_main.glsl](ggml/src/ggml-vulkan/vulkan-shaders/glu_main.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/iq_shmem_init.glsl](ggml/src/ggml-vulkan/vulkan-shaders/iq_shmem_init.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/lightning_indexer.comp](ggml/src/ggml-vulkan/vulkan-shaders/lightning_indexer.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/mul_mat_vec.comp](ggml/src/ggml-vulkan/vulkan-shaders/mul_mat_vec.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/mul_mat_vec_iface.glsl](ggml/src/ggml-vulkan/vulkan-shaders/mul_mat_vec_iface.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/mul_mat_vec_q2_k.comp](ggml/src/ggml-vulkan/vulkan-shaders/mul_mat_vec_q2_k.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/mul_mat_vec_q3_k.comp](ggml/src/ggml-vulkan/vulkan-shaders/mul_mat_vec_q3_k.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/mul_mat_vec_q4_k.comp](ggml/src/ggml-vulkan/vulkan-shaders/mul_mat_vec_q4_k.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/mul_mat_vec_q5_k.comp](ggml/src/ggml-vulkan/vulkan-shaders/mul_mat_vec_q5_k.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/mul_mat_vec_q6_k.comp](ggml/src/ggml-vulkan/vulkan-shaders/mul_mat_vec_q6_k.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/mul_mat_vecq.comp](ggml/src/ggml-vulkan/vulkan-shaders/mul_mat_vecq.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/mul_mat_vecq_funcs.glsl](ggml/src/ggml-vulkan/vulkan-shaders/mul_mat_vecq_funcs.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/mul_mm.comp](ggml/src/ggml-vulkan/vulkan-shaders/mul_mm.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/mul_mm_cm2.comp](ggml/src/ggml-vulkan/vulkan-shaders/mul_mm_cm2.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/mul_mm_funcs.glsl](ggml/src/ggml-vulkan/vulkan-shaders/mul_mm_funcs.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/mul_mm_id_funcs.glsl](ggml/src/ggml-vulkan/vulkan-shaders/mul_mm_id_funcs.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/mul_mmq.comp](ggml/src/ggml-vulkan/vulkan-shaders/mul_mmq.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/mul_mmq_cm1.comp](ggml/src/ggml-vulkan/vulkan-shaders/mul_mmq_cm1.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/mul_mmq_cm1_funcs.glsl](ggml/src/ggml-vulkan/vulkan-shaders/mul_mmq_cm1_funcs.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/mul_mmq_funcs.glsl](ggml/src/ggml-vulkan/vulkan-shaders/mul_mmq_funcs.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/mul_mmq_shmem_types.glsl](ggml/src/ggml-vulkan/vulkan-shaders/mul_mmq_shmem_types.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/quantize_q8_1.comp](ggml/src/ggml-vulkan/vulkan-shaders/quantize_q8_1.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/rms_norm.comp](ggml/src/ggml-vulkan/vulkan-shaders/rms_norm.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/rope_funcs.glsl](ggml/src/ggml-vulkan/vulkan-shaders/rope_funcs.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/rope_head.glsl](ggml/src/ggml-vulkan/vulkan-shaders/rope_head.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/rope_multi.comp](ggml/src/ggml-vulkan/vulkan-shaders/rope_multi.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/rope_neox.comp](ggml/src/ggml-vulkan/vulkan-shaders/rope_neox.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/rope_norm.comp](ggml/src/ggml-vulkan/vulkan-shaders/rope_norm.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/rope_params.glsl](ggml/src/ggml-vulkan/vulkan-shaders/rope_params.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/rope_vision.comp](ggml/src/ggml-vulkan/vulkan-shaders/rope_vision.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/soft_max.comp](ggml/src/ggml-vulkan/vulkan-shaders/soft_max.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/sum_rows.comp](ggml/src/ggml-vulkan/vulkan-shaders/sum_rows.comp)
- [ggml/src/ggml-vulkan/vulkan-shaders/sum_rows.glsl](ggml/src/ggml-vulkan/vulkan-shaders/sum_rows.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/types.glsl](ggml/src/ggml-vulkan/vulkan-shaders/types.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/utils.glsl](ggml/src/ggml-vulkan/vulkan-shaders/utils.glsl)
- [ggml/src/ggml-vulkan/vulkan-shaders/vulkan-shaders-gen.cpp](ggml/src/ggml-vulkan/vulkan-shaders/vulkan-shaders-gen.cpp)

</details>



## Purpose and Scope

The Vulkan backend provides cross-platform GPU acceleration for `whisper.cpp` through the Vulkan graphics API. It enables computation on GPUs from multiple vendors (NVIDIA, AMD, Intel, ARM, Qualcomm) without vendor-specific code paths. This page documents the Vulkan backend's architecture, shader compilation system, pipeline management, and compute operations.

For other GPU backends, see [CUDA Backend](#2.4.2), [Metal Backend](#2.4.3), and [SYCL Backend](#2.4.4). For CPU optimizations, see [CPU Optimizations](#2.4.7).

Sources: `ggml/src/ggml-vulkan/ggml-vulkan.cpp:1-50` [ggml/src/ggml-vulkan/ggml-vulkan.cpp:1-50]()

---

## Architecture Overview

The Vulkan backend is structured around device abstraction, compute queues, and command buffer management. The system supports both unified memory architectures (UMA) and discrete GPUs with separate host/device memory.

### Device and Queue Structure

Diagram mapping system concepts to underlying code entities (`vk_device_struct` and queue structures):

```mermaid
graph TB
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        Device["Vulkan Logical Device"]
        Queue["Compute Queue & Transfer Queue"]
        Pipelines["Compiled Pipeline Registry"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        vk_device_struct["struct vk_device_struct (ggml/src/ggml-vulkan/ggml-vulkan.cpp)"]
        physical_device["vk::PhysicalDevice physical_device"]
        device["vk::Device device"]
        compute_queue["vk_queue compute_queue"]
        transfer_queue["vk_queue transfer_queue"]
        all_pipelines["std::vector<vk_pipeline_ref> all_pipelines"]
    end

    Device --> vk_device_struct
    vk_device_struct --> physical_device
    vk_device_struct --> device
    Queue --> compute_queue
    Queue --> transfer_queue
    compute_queue --> vk_queue["struct vk_queue (ggml/src/ggml-vulkan/ggml-vulkan.cpp)"]
    Pipelines --> all_pipelines
```

Sources: `ggml/src/ggml-vulkan/ggml-vulkan.cpp:550-628` [ggml/src/ggml-vulkan/ggml-vulkan.cpp:550-628]()

The `vk_device_struct` represents a single Vulkan device and manages all resources associated with it. Key components:

| Component | Type | Purpose |
|-----------|------|---------|
| `physical_device` | `vk::PhysicalDevice` | Hardware device handle |
| `device` | `vk::Device` | Logical device for operations |
| `compute_queue` | `vk_queue` | Primary compute command queue |
| `transfer_queue` | `vk_queue` | Optional dedicated transfer queue |
| `all_pipelines` | `vector<vk_pipeline_ref>` | Registry of all compiled pipelines |

Sources: `ggml/src/ggml-vulkan/ggml-vulkan.cpp:550-628` [ggml/src/ggml-vulkan/ggml-vulkan.cpp:550-628]()

### Command Buffer Management

```mermaid
graph LR
    subgraph CommandRecording ["Command Recording"]
        GetBuffer["vk_command_pool::cmd_buffers[cmd_buffer_idx]"]
        BeginCmd["vkBeginCommandBuffer"]
        BindPipe["vkCmdBindPipeline"]
        BindDesc["vkCmdBindDescriptorSets"]
        Dispatch["vkCmdDispatch(x, y, z)"]
        EndCmd["vkEndCommandBuffer"]
    end
    
    subgraph Submission ["Submission"]
        QueueLock["std::mutex queue_mutex"]
        Submit["vk::Queue::submit"]
        Fence["vk::Fence / vk::Semaphore"]
    end
    
    GetBuffer --> BeginCmd
    BeginCmd --> BindPipe
    BindPipe --> BindDesc
    BindDesc --> Dispatch
    Dispatch --> EndCmd
    EndCmd --> QueueLock
    QueueLock --> Submit
    Submit --> Fence
```

Sources: `ggml/src/ggml-vulkan/ggml-vulkan.cpp:204-218` [ggml/src/ggml-vulkan/ggml-vulkan.cpp:204-218]()

The `vk_command_pool` structure manages command buffer allocation and reuse:
- **Command Pool**: Encapsulates `vk::CommandPool` and a vector of `vk_command_buffer` `[ggml/src/ggml-vulkan/ggml-vulkan.cpp:210-218]`.
- **In-use Tracking**: Each `vk_command_buffer` tracks its `use_counter` and `in_use` status `[ggml/src/ggml-vulkan/ggml-vulkan.cpp:204-208]`.

Sources: `ggml/src/ggml-vulkan/ggml-vulkan.cpp:204-218` [ggml/src/ggml-vulkan/ggml-vulkan.cpp:204-218]()

---

## Shader Compilation System

The Vulkan backend uses a sophisticated shader generation system that compiles GLSL compute shaders into SPIR-V binaries at build time. This enables extensive shader specialization without runtime compilation overhead.

### Shader Generation Pipeline

Diagram mapping build-time shader generation to code entities:

```mermaid
graph TB
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        ShaderGen["Shader Generator Tool"]
        GLSLCompiler["GLSL-to-SPIRV Compiler"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        vulkan_shaders_gen["vulkan-shaders-gen.cpp (ggml/src/ggml-vulkan/vulkan-shaders/vulkan-shaders-gen.cpp)"]
        execute_command["execute_command()"]
        glslc_exe["Vulkan_GLSLC_EXECUTABLE / glslc"]
        ShaderFiles["mul_mm.comp, flash_attn.comp"]
    end

    ShaderGen --> vulkan_shaders_gen
    vulkan_shaders_gen --> execute_command
    execute_command --> glslc_exe
    ShaderFiles --> vulkan_shaders_gen
```

Sources: `ggml/src/ggml-vulkan/vulkan-shaders/vulkan-shaders-gen.cpp:45-192` [ggml/src/ggml-vulkan/vulkan-shaders/vulkan-shaders-gen.cpp:45-192]()

### Shader Variant Generation

The generator iterates through supported `type_names` (e.g., `f32`, `f16`, `q4_0`, `bf16`) to create specialized kernels `[ggml/src/ggml-vulkan/vulkan-shaders/vulkan-shaders-gen.cpp:45-71]()`.

Key variant dimensions:

| Dimension | Options | Purpose |
|-----------|---------|---------|
| Input Type | `f32`, `f16`, `bf16`, `q4_0`, `q5_0`, `q8_0`, `q*_k`, `iq*` | Source data quantization `[ggml/src/ggml-vulkan/vulkan-shaders/vulkan-shaders-gen.cpp:45-71]()` |
| Flash Attention | `cm1`, `cm2`, `mmq`, `base` | Hardware-specific attention kernels `[ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_cm2.comp:1]()`, `[ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_cm1.comp:1]()` |
| Cooperative Matrix | `NONE`, `DEFAULT`, `SUBGROUP` | MatMul ID types `[ggml/src/ggml-vulkan/vulkan-shaders/vulkan-shaders-gen.cpp:80-84]()` |

Sources: `ggml/src/ggml-vulkan/vulkan-shaders/vulkan-shaders-gen.cpp:45-84` [ggml/src/ggml-vulkan/vulkan-shaders/vulkan-shaders-gen.cpp:45-84]()

### Shader Compilation Process

The generator uses `execute_command()` to invoke `glslc` `[ggml/src/ggml-vulkan/vulkan-shaders/vulkan-shaders-gen.cpp:88-193]()`. It handles platform-specific process management, using `CreateProcessA` on Windows `[ggml/src/ggml-vulkan/vulkan-shaders/vulkan-shaders-gen.cpp:89-142]()` and `fork`/`execvp` on Unix `[ggml/src/ggml-vulkan/vulkan-shaders/vulkan-shaders-gen.cpp:143-192]()`.

Sources: `ggml/src/ggml-vulkan/vulkan-shaders/vulkan-shaders-gen.cpp:88-193` [ggml/src/ggml-vulkan/vulkan-shaders/vulkan-shaders-gen.cpp:88-193]()

---

## Pipeline Management

Pipelines in Vulkan encapsulate the entire compute shader configuration. The backend manages hundreds of pipeline variants optimized for different operation types and hardware capabilities.

### Pipeline Specialization

Vulkan specialization constants allow parameterizing shaders at runtime without full recompilation. Common constants include:

| Constant ID | Name | Purpose |
|-------------|------|---------|
| 0 | `BLOCK_SIZE` | Total threads per workgroup `[ggml/src/ggml-vulkan/vulkan-shaders/mul_mm.comp:161]()` |
| 1 | `BM` | Block size in M dimension `[ggml/src/ggml-vulkan/vulkan-shaders/mul_mm.comp:162]()` |
| 2 | `BN` | Block size in N dimension `[ggml/src/ggml-vulkan/vulkan-shaders/mul_mm.comp:163]()` |
| 3 | `BK` | Block size in K dimension `[ggml/src/ggml-vulkan/vulkan-shaders/mul_mm.comp:176]()` |
| 10 | `WARP` | Subgroup size `[ggml/src/ggml-vulkan/vulkan-shaders/mul_mm.comp:170]()` |

Sources: `ggml/src/ggml-vulkan/vulkan-shaders/mul_mm.comp:161-176` [ggml/src/ggml-vulkan/vulkan-shaders/mul_mm.comp:161-176]()

### Flash Attention Variants

The backend provides specialized kernels for Flash Attention:
- **`flash_attn_cm1.comp`**: Uses `gl_KHR_cooperative_matrix` `[ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_cm1.comp:13-17]()`.
- **`flash_attn_cm2.comp`**: Uses `gl_NV_cooperative_matrix2` for NVIDIA-specific optimizations `[ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_cm2.comp:13-17]()`.
- **`flash_attn.comp`**: Base implementation with optional `MMQ` (Multi-Matrix Quantization) support `[ggml/src/ggml-vulkan/vulkan-shaders/flash_attn.comp:1-25]()`.

Sources: `ggml/src/ggml-vulkan/vulkan-shaders/flash_attn.comp:1-25`, `ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_cm1.comp:13-17`, `ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_cm2.comp:13-17` [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn.comp:1-25]() [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_cm1.comp:13-17]() [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_cm2.comp:13-17]()

---

## Memory Management

### Quantization Support

The backend supports extensive dequantization within shaders. For example, `fa_block_elems` determines the number of matrix elements per buffer block based on the `ggml_type` `[ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_base.glsl:104-110]()`:

| Type | Block Elements |
|------|----------------|
| `FA_TYPE_F32` | 4 |
| `FA_TYPE_F16` | 1 |
| `FA_TYPE_Q4_0` | `QUANT_K_Q4_0` |
| `FA_TYPE_Q8_0` | `QUANT_K_Q8_0` |

Sources: `ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_base.glsl:104-110` [ggml/src/ggml-vulkan/vulkan-shaders/flash_attn_base.glsl:104-110]()

---

## Compute Operations

### Matrix Multiplication (`mul_mm.comp`)

The standard matrix multiplication kernel uses a tiling strategy with shared memory caching.

```mermaid
graph LR
    subgraph SharedMemoryLoad ["Shared Memory Load"]
        LoadA["load_a_to_shmem()"]
        LoadB["load_b_to_shmem()"]
    end
    
    subgraph Computation ["Computation"]
        LoopK["Loop over K dimension"]
        ComputeTile["Compute TM x TN tile"]
    end
    
    LoadA --> LoopK
    LoadB --> LoopK
    LoopK --> ComputeTile
```

Sources: `ggml/src/ggml-vulkan/vulkan-shaders/mul_mm.comp:144-223` [ggml/src/ggml-vulkan/vulkan-shaders/mul_mm.comp:144-223](), `ggml/src/ggml-vulkan/vulkan-shaders/mul_mm_funcs.glsl:1-133` [ggml/src/ggml-vulkan/vulkan-shaders/mul_mm_funcs.glsl:1-133]()

For quantized weights, the `load_a_to_shmem` function handles dequantization on-the-fly:
- **Q4_0**: Unpacks 4-bit nibbles and scales by block delta `[ggml/src/ggml-vulkan/vulkan-shaders/mul_mm_funcs.glsl:72-87]()`.
- **Q8_0**: Unpacks 8-bit integers and scales by block delta `[ggml/src/ggml-vulkan/vulkan-shaders/mul_mm_funcs.glsl:141-142]()`.

Sources: `ggml/src/ggml-vulkan/vulkan-shaders/mul_mm_funcs.glsl:72-142` [ggml/src/ggml-vulkan/vulkan-shaders/mul_mm_funcs.glsl:72-142]()

### Matrix-Vector Multiplication (`mul_mat_vec.comp`)

Optimized for the case where one dimension is 1 (common in autoregressive decoding).
- **Iteration**: The `iter()` function processes `K_PER_ITER` elements per thread `[ggml/src/ggml-vulkan/vulkan-shaders/mul_mat_vec.comp:45-115]()`.
- **Dequantization**: Calls `dequantize4` or `dequantize` based on the quantization format `[ggml/src/ggml-vulkan/vulkan-shaders/mul_mat_vec.comp:77-80]()`.
- **Reduction**: Aggregates partial sums across the workgroup.

Sources: `ggml/src/ggml-vulkan/vulkan-shaders/mul_mat_vec.comp:45-151` [ggml/src/ggml-vulkan/vulkan-shaders/mul_mat_vec.comp:45-151]()

---

## Hardware Support and Optimization

### Feature Detection

The build system checks for shader extension support using `test_shader_extension_support()` in CMake `[ggml/src/ggml-vulkan/CMakeLists.txt:38-57]()`. Key extensions tested:
- `GL_KHR_cooperative_matrix` `[ggml/src/ggml-vulkan/CMakeLists.txt:80-84]()`
- `GL_NV_cooperative_matrix2` `[ggml/src/ggml-vulkan/CMakeLists.txt:86-90]()`
- `GL_EXT_integer_dot_product` `[ggml/src/ggml-vulkan/CMakeLists.txt:99-102]()`
- `GL_EXT_bfloat16` `[ggml/src/ggml-vulkan/CMakeLists.txt:105-108]()`

Sources: `ggml/src/ggml-vulkan/CMakeLists.txt:38-111` [ggml/src/ggml-vulkan/CMakeLists.txt:38-111]()

### Vendor-Specific Logic

The backend identifies hardware vendors (AMD, Intel, NVIDIA, Qualcomm) via `get_device_architecture()` to apply specific optimizations and query vendor-specific pipeline properties `[ggml/src/ggml-vulkan/ggml-vulkan.cpp:8-149]()`.

Sources: `ggml/src/ggml-vulkan/ggml-vulkan.cpp:8-149` [ggml/src/ggml-vulkan/ggml-vulkan.cpp:8-149]()

### Cooperative Matrix 2 (NVIDIA)

On supported NVIDIA hardware, `mul_mm_cm2.comp` utilizes cooperative matrix operations for high-performance tensor core utilization `[ggml/src/ggml-vulkan/vulkan-shaders/mul_mm_cm2.comp:11-23]()`. It supports dynamic row ID loading for MoE (Mixture of Experts) via `load_row_ids()` `[ggml/src/ggml-vulkan/vulkan-shaders/mul_mm_cm2.comp:165-218]()`.

Sources: `ggml/src/ggml-vulkan/vulkan-shaders/mul_mm_cm2.comp:11-23`, `ggml/src/ggml-vulkan/vulkan-shaders/mul_mm_cm2.comp:165-218` [ggml/src/ggml-vulkan/vulkan-shaders/mul_mm_cm2.comp:11-23]() [ggml/src/ggml-vulkan/vulkan-shaders/mul_mm_cm2.comp:165-218]()

---

# Page: CUDA Backend

# CUDA Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ggml/src/ggml-cuda/acc.cu](ggml/src/ggml-cuda/acc.cu)
- [ggml/src/ggml-cuda/argsort.cu](ggml/src/ggml-cuda/argsort.cu)
- [ggml/src/ggml-cuda/argsort.cuh](ggml/src/ggml-cuda/argsort.cuh)
- [ggml/src/ggml-cuda/common.cuh](ggml/src/ggml-cuda/common.cuh)
- [ggml/src/ggml-cuda/convert.cu](ggml/src/ggml-cuda/convert.cu)
- [ggml/src/ggml-cuda/convert.cuh](ggml/src/ggml-cuda/convert.cuh)
- [ggml/src/ggml-cuda/cpy-utils.cuh](ggml/src/ggml-cuda/cpy-utils.cuh)
- [ggml/src/ggml-cuda/cpy.cu](ggml/src/ggml-cuda/cpy.cu)
- [ggml/src/ggml-cuda/cpy.cuh](ggml/src/ggml-cuda/cpy.cuh)
- [ggml/src/ggml-cuda/cross-entropy-loss.cuh](ggml/src/ggml-cuda/cross-entropy-loss.cuh)
- [ggml/src/ggml-cuda/cumsum.cu](ggml/src/ggml-cuda/cumsum.cu)
- [ggml/src/ggml-cuda/dequantize.cuh](ggml/src/ggml-cuda/dequantize.cuh)
- [ggml/src/ggml-cuda/getrows.cu](ggml/src/ggml-cuda/getrows.cu)
- [ggml/src/ggml-cuda/ggml-cuda.cu](ggml/src/ggml-cuda/ggml-cuda.cu)
- [ggml/src/ggml-cuda/mean.cu](ggml/src/ggml-cuda/mean.cu)
- [ggml/src/ggml-cuda/mean.cuh](ggml/src/ggml-cuda/mean.cuh)
- [ggml/src/ggml-cuda/mma.cuh](ggml/src/ggml-cuda/mma.cuh)
- [ggml/src/ggml-cuda/mmf.cu](ggml/src/ggml-cuda/mmf.cu)
- [ggml/src/ggml-cuda/mmf.cuh](ggml/src/ggml-cuda/mmf.cuh)
- [ggml/src/ggml-cuda/mmid.cu](ggml/src/ggml-cuda/mmid.cu)
- [ggml/src/ggml-cuda/mmid.cuh](ggml/src/ggml-cuda/mmid.cuh)
- [ggml/src/ggml-cuda/mmq-config-ampere.cuh](ggml/src/ggml-cuda/mmq-config-ampere.cuh)
- [ggml/src/ggml-cuda/mmq-config-blackwell.cuh](ggml/src/ggml-cuda/mmq-config-blackwell.cuh)
- [ggml/src/ggml-cuda/mmq-config-cdna.cuh](ggml/src/ggml-cuda/mmq-config-cdna.cuh)
- [ggml/src/ggml-cuda/mmq-config-pascal-dp4a.cuh](ggml/src/ggml-cuda/mmq-config-pascal-dp4a.cuh)
- [ggml/src/ggml-cuda/mmq-config-pascal-older.cuh](ggml/src/ggml-cuda/mmq-config-pascal-older.cuh)
- [ggml/src/ggml-cuda/mmq-config-rdna2.cuh](ggml/src/ggml-cuda/mmq-config-rdna2.cuh)
- [ggml/src/ggml-cuda/mmq-config-rdna3-5.cuh](ggml/src/ggml-cuda/mmq-config-rdna3-5.cuh)
- [ggml/src/ggml-cuda/mmq-config-rdna3.cuh](ggml/src/ggml-cuda/mmq-config-rdna3.cuh)
- [ggml/src/ggml-cuda/mmq-config-rdna4.cuh](ggml/src/ggml-cuda/mmq-config-rdna4.cuh)
- [ggml/src/ggml-cuda/mmq-load-tiles.cuh](ggml/src/ggml-cuda/mmq-load-tiles.cuh)
- [ggml/src/ggml-cuda/mmq-vec-dot.cuh](ggml/src/ggml-cuda/mmq-vec-dot.cuh)
- [ggml/src/ggml-cuda/mmq.cu](ggml/src/ggml-cuda/mmq.cu)
- [ggml/src/ggml-cuda/mmq.cuh](ggml/src/ggml-cuda/mmq.cuh)
- [ggml/src/ggml-cuda/mmvf.cu](ggml/src/ggml-cuda/mmvf.cu)
- [ggml/src/ggml-cuda/mmvf.cuh](ggml/src/ggml-cuda/mmvf.cuh)
- [ggml/src/ggml-cuda/mmvq.cu](ggml/src/ggml-cuda/mmvq.cu)
- [ggml/src/ggml-cuda/mmvq.cuh](ggml/src/ggml-cuda/mmvq.cuh)
- [ggml/src/ggml-cuda/quantize.cu](ggml/src/ggml-cuda/quantize.cu)
- [ggml/src/ggml-cuda/quantize.cuh](ggml/src/ggml-cuda/quantize.cuh)
- [ggml/src/ggml-cuda/reduce_rows.cuh](ggml/src/ggml-cuda/reduce_rows.cuh)
- [ggml/src/ggml-cuda/set-rows.cu](ggml/src/ggml-cuda/set-rows.cu)
- [ggml/src/ggml-cuda/set-rows.cuh](ggml/src/ggml-cuda/set-rows.cuh)
- [ggml/src/ggml-cuda/ssm-conv.cu](ggml/src/ggml-cuda/ssm-conv.cu)
- [ggml/src/ggml-cuda/ssm-conv.cuh](ggml/src/ggml-cuda/ssm-conv.cuh)
- [ggml/src/ggml-cuda/ssm-scan.cu](ggml/src/ggml-cuda/ssm-scan.cu)
- [ggml/src/ggml-cuda/ssm-scan.cuh](ggml/src/ggml-cuda/ssm-scan.cuh)
- [ggml/src/ggml-cuda/sum.cu](ggml/src/ggml-cuda/sum.cu)
- [ggml/src/ggml-cuda/sumrows.cu](ggml/src/ggml-cuda/sumrows.cu)
- [ggml/src/ggml-cuda/sumrows.cuh](ggml/src/ggml-cuda/sumrows.cuh)
- [ggml/src/ggml-cuda/template-instances/mmq-instance-mxfp4.cu](ggml/src/ggml-cuda/template-instances/mmq-instance-mxfp4.cu)
- [ggml/src/ggml-cuda/template-instances/mmq-instance-nvfp4.cu](ggml/src/ggml-cuda/template-instances/mmq-instance-nvfp4.cu)
- [ggml/src/ggml-cuda/template-instances/mmq-instance-q1_0.cu](ggml/src/ggml-cuda/template-instances/mmq-instance-q1_0.cu)
- [ggml/src/ggml-cuda/top-k.cu](ggml/src/ggml-cuda/top-k.cu)
- [ggml/src/ggml-cuda/top-k.cuh](ggml/src/ggml-cuda/top-k.cuh)
- [ggml/src/ggml-cuda/topk-moe.cu](ggml/src/ggml-cuda/topk-moe.cu)
- [ggml/src/ggml-cuda/topk-moe.cuh](ggml/src/ggml-cuda/topk-moe.cuh)
- [ggml/src/ggml-cuda/vecdotq.cuh](ggml/src/ggml-cuda/vecdotq.cuh)
- [ggml/src/ggml-cuda/vendors/cuda.h](ggml/src/ggml-cuda/vendors/cuda.h)
- [ggml/src/ggml-cuda/vendors/hip.h](ggml/src/ggml-cuda/vendors/hip.h)
- [ggml/src/ggml-cuda/vendors/musa.h](ggml/src/ggml-cuda/vendors/musa.h)
- [ggml/src/ggml-cuda/wkv.cu](ggml/src/ggml-cuda/wkv.cu)

</details>



## Purpose and Scope

The CUDA backend provides high-performance GPU acceleration for `whisper.cpp` on NVIDIA GPUs, with extended support for AMD GPUs via the HIP/ROCm compatibility layer (`ggml/src/ggml-hip/CMakeLists.txt` [ggml/src/ggml-cuda/ggml-cuda.cu:146-164]()) and Moore Threads GPUs via MUSA. This document covers the backend architecture, device and memory management, kernel dispatch mechanisms (MMQ, MMF, MMVQ, and per-op kernels), and vendor layers. 

For deep technical details on the Flash Attention optimization, see [Flash Attention](#2.4.2.1). For alternative GPU backends, see [Vulkan Backend](#2.4.1) and [Metal Backend](#2.4.3).

Sources: [ggml/src/ggml-cuda/ggml-cuda.cu:1-170]()

---

## Architecture Overview

The CUDA backend implements the GGML backend interface (`ggml_backend_cuda`), handling buffer allocation, memory transfer, graph execution, and dispatching specialized CUDA kernels across various compute capabilities.

```mermaid
graph TB
    subgraph "BackendSystem [ggml-cuda.cu]"
        REG["ggml_backend_cuda<br/>ggml/src/ggml-cuda/ggml-cuda.cu"]
        BUFT["ggml_backend_cuda_buffer_type<br/>ggml/src/ggml-cuda/ggml-cuda.cu"]
        BUF["ggml_backend_cuda_buffer<br/>ggml/src/ggml-cuda/ggml-cuda.cu"]
    end

    subgraph "KernelDispatch [mmq.cu / mmvq.cu]"
        MMQ_SW["mul_mat_q_switch_type()<br/>ggml/src/ggml-cuda/mmq.cu"]
        MMVQ_SEL["get_vec_dot_q_cuda()<br/>ggml/src/ggml-cuda/mmvq.cu"]
        TOPK["topk_moe_cuda()<br/>ggml/src/ggml-cuda/topk-moe.cu"]
    end

    subgraph "HardwareVendors"
        NVIDIA["CudaRuntime<br/>ggml/src/ggml-cuda/vendors/cuda.h"]
        HIP["HipRuntime<br/>ggml/src/ggml-cuda/vendors/hip.h"]
        MUSA["MusaRuntime<br/>ggml/src/ggml-cuda/vendors/musa.h"]
    end

    REG --> BUFT
    BUFT --> BUF
    BUF --> MMQ_SW
    BUF --> MMVQ_SEL
    MMQ_SW --> NVIDIA
    MMVQ_SEL --> NVIDIA
    TOPK --> NVIDIA
    NVIDIA --> HIP
    NVIDIA --> MUSA
```

**Diagram: CUDA Backend Component to Code Entity Mapping**

Sources: [ggml/src/ggml-cuda/ggml-cuda.cu:1-100](), [ggml/src/ggml-cuda/mmq.cu:8-83](), [ggml/src/ggml-cuda/mmvq.cu:11-38]()

---

## Device Initialization and Architecture Detection

The backend initializes through `ggml_cuda_init()` [ggml/src/ggml-cuda/ggml-cuda.cu:113-138](), querying device properties and mapping physical versus virtual device IDs (`ggml_cuda_get_physical_device`) [ggml/src/ggml-cuda/ggml-cuda.cu:112-117](). Compute capabilities are categorized using architectural macros defined in `common.cuh`:

- **NVIDIA Architectures**: Pascal (`GGML_CUDA_CC_PASCAL`, 600), Volta (`GGML_CUDA_CC_VOLTA`, 700), Turing (`GGML_CUDA_CC_TURING`, 750), Ampere (`GGML_CUDA_CC_AMPERE`, 800), Ada Lovelace (`GGML_CUDA_CC_ADA_LOVELACE`, 890), Hopper (`GGML_CUDA_CC_HOPPER`, 900), and Blackwell (`GGML_CUDA_CC_BLACKWELL`, 1200) [ggml/src/ggml-cuda/common.cuh:50-60]().
- **AMD ROCm/HIP Architectures**: CDNA (`GGML_CUDA_CC_CDNA1`-`CDNA4`) and RDNA (`GGML_CUDA_CC_RDNA1`-`RDNA4`) wave-size and MFMA capability mapping [ggml/src/ggml-cuda/common.cuh:67-97]().
- **Moore Threads**: QY1, QY2, and PH1 targets (`GGML_CUDA_CC_QY1`-`PH1`) [ggml/src/ggml-cuda/common.cuh:102-112]().

Sources: [ggml/src/ggml-cuda/ggml-cuda.cu:111-138](), [ggml/src/ggml-cuda/common.cuh:46-112]()

---

## Memory Management

Memory allocation relies on `ggml_cuda_device_malloc()`, which routes allocations to `cudaMalloc` or `cudaMallocManaged` when unified memory is enabled via `GGML_CUDA_ENABLE_UNIFIED_MEMORY` [ggml/src/ggml-cuda/ggml-cuda.cu:140-168](). Virtual Memory Management (VMM) pools optimize memory reuse across graph execution. Quantized weight tensors are padded to align with `MATRIX_ROW_PADDING` to prevent out-of-bounds reads during parallel thread execution [ggml/src/ggml-cuda/mmq.cu:170]().

Sources: [ggml/src/ggml-cuda/ggml-cuda.cu:140-168](), [ggml/src/ggml-cuda/mmq.cu:170-172]()

---

## Kernel Families and Dispatch

### MMQ (Quantized Matrix Multiplication) Kernels

The MMQ subsystem executes quantized matrix multiplication (`GGML_OP_MUL_MAT` and `GGML_OP_MUL_MAT_ID`) by dynamically dispatching based on tensor quantization types [ggml/src/ggml-cuda/mmq.cu:8-92]().

```mermaid
graph TB
    subgraph "DispatchSpace"
        DISPATCH["ggml_cuda_mul_mat_q()<br/>ggml/src/ggml-cuda/mmq.cu"]
        SWITCH["ggml_cuda_mul_mat_q_switch_type()<br/>ggml/src/ggml-cuda/mmq.cu"]
    end

    subgraph "KernelTemplates"
        CASE_Q4["mul_mat_q_case&lt;GGML_TYPE_Q4_0&gt;<br/>ggml/src/ggml-cuda/mmq.cu"]
        CASE_K["mul_mat_q_case&lt;GGML_TYPE_Q4_K&gt;<br/>ggml/src/ggml-cuda/mmq.cu"]
        CASE_FP4["mul_mat_q_case&lt;GGML_TYPE_MXFP4&gt;<br/>ggml/src/ggml-cuda/mmq.cu"]
    end

    DISPATCH --> SWITCH
    SWITCH --> CASE_Q4
    SWITCH --> CASE_K
    SWITCH --> CASE_FP4
```

**Diagram: MMQ Quantization Dispatch Routing**

`block_q8_1_mmq` and `block_fp4_mmq` structures layout activations and weights in shared memory (`SRAM`) with padding to eliminate bank conflicts [ggml/src/ggml-cuda/mmq.cuh:27-58]().

Sources: [ggml/src/ggml-cuda/mmq.cu:8-92](), [ggml/src/ggml-cuda/mmq.cuh:27-151]()

### MMF & MMVQ Kernels

- **MMF (Matrix-Float)**: Handles matrix multiplications involving unquantized floating-point formats (`f16`, `bf16`, `f32`) using cuBLAS or custom tiled MMA instructions (`ggml/src/ggml-cuda/mma.cuh`) [ggml/src/ggml-cuda/mma.cuh:1-20]().
- **MMVQ (Matrix-Vector Quantized)**: Optimized for narrow batch sizes and latency-critical operations. `get_vec_dot_q_cuda()` routes vector dot products to format-specific device functions (e.g., `vec_dot_q4_0_q8_1`, `vec_dot_nvfp4_q8_1`) [ggml/src/ggml-cuda/mmvq.cu:38-67]().

Sources: [ggml/src/ggml-cuda/mmvq.cu:38-67](), [ggml/src/ggml-cuda/mma.cuh:1-20]()

### Per-Op Kernels

Beyond matrix multiplication, the CUDA backend implements individual operation kernels, including:
- **Copy and Conversion**: `dequantize_block`, `dequantize_block_q8_0_f16`, and tensor copy operations (`cpy.cu`, `convert.cu`) [ggml/src/ggml-cuda/convert.cu:8-83]().
- **Mixture of Experts (MoE)**: Fused softmax, top-k selection, and biased reduction routines (`topk_moe_cuda`) in `topk-moe.cu` [ggml/src/ggml-cuda/topk-moe.cu:90-110]().
- **Activation and Normalization**: Softmax, RMSNorm, RoPE, and SSM scans [ggml/src/ggml-cuda/ggml-cuda.cu:37-64]().

Sources: [ggml/src/ggml-cuda/ggml-cuda.cu:5-72](), [ggml/src/ggml-cuda/topk-moe.cu:90-110]()

---

## Flash Attention

Transformer attention operations utilize Flash Attention (`fattn.cuh`) with MMA, tile, and vector kernel variants. For full details on kernel selection logic, template instance generation, and block-level reductions, see [Flash Attention](#2.4.2.1).

Sources: [ggml/src/ggml-cuda/ggml-cuda.cu:28-28]()

---

## Vendor Compatibility Layers

The CUDA backend code is shared across NVIDIA, AMD, and Moore Threads via vendor abstraction headers located in `ggml/src/ggml-cuda/vendors/`:
- **HIP (`vendors/hip.h`)**: Maps `cudaMalloc` to `hipMalloc`, `cublasSgemm` to `hipblasSgemm`, and manages device attributes for ROCm [ggml/src/ggml-cuda/vendors/hip.h:80-147]().
- **MUSA (`vendors/musa.h`)**: Provides equivalent bindings for Moore Threads hardware accelerators [ggml/src/ggml-cuda/vendors/musa.h:76-153]().

Sources: [ggml/src/ggml-cuda/vendors/hip.h:80-147](), [ggml/src/ggml-cuda/vendors/musa.h:76-153](), [ggml/src/ggml-cuda/common.cuh:35-41]()

---

# Page: Flash Attention

# Flash Attention

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ggml/src/ggml-cuda/fattn-common.cuh](ggml/src/ggml-cuda/fattn-common.cuh)
- [ggml/src/ggml-cuda/fattn-mma-f16.cuh](ggml/src/ggml-cuda/fattn-mma-f16.cuh)
- [ggml/src/ggml-cuda/fattn-tile.cu](ggml/src/ggml-cuda/fattn-tile.cu)
- [ggml/src/ggml-cuda/fattn-tile.cuh](ggml/src/ggml-cuda/fattn-tile.cuh)
- [ggml/src/ggml-cuda/fattn-vec.cuh](ggml/src/ggml-cuda/fattn-vec.cuh)
- [ggml/src/ggml-cuda/fattn.cu](ggml/src/ggml-cuda/fattn.cu)
- [ggml/src/ggml-cuda/template-instances/fattn-mma-f16-instance-ncols1_1-ncols2_8.cu](ggml/src/ggml-cuda/template-instances/fattn-mma-f16-instance-ncols1_1-ncols2_8.cu)
- [ggml/src/ggml-cuda/template-instances/fattn-mma-f16-instance-ncols1_16-ncols2_4.cu](ggml/src/ggml-cuda/template-instances/fattn-mma-f16-instance-ncols1_16-ncols2_4.cu)
- [ggml/src/ggml-cuda/template-instances/fattn-mma-f16-instance-ncols1_2-ncols2_4.cu](ggml/src/ggml-cuda/template-instances/fattn-mma-f16-instance-ncols1_2-ncols2_4.cu)
- [ggml/src/ggml-cuda/template-instances/fattn-mma-f16-instance-ncols1_2-ncols2_8.cu](ggml/src/ggml-cuda/template-instances/fattn-mma-f16-instance-ncols1_2-ncols2_8.cu)
- [ggml/src/ggml-cuda/template-instances/fattn-mma-f16-instance-ncols1_4-ncols2_4.cu](ggml/src/ggml-cuda/template-instances/fattn-mma-f16-instance-ncols1_4-ncols2_4.cu)
- [ggml/src/ggml-cuda/template-instances/fattn-mma-f16-instance-ncols1_4-ncols2_8.cu](ggml/src/ggml-cuda/template-instances/fattn-mma-f16-instance-ncols1_4-ncols2_8.cu)
- [ggml/src/ggml-cuda/template-instances/fattn-mma-f16-instance-ncols1_8-ncols2_4.cu](ggml/src/ggml-cuda/template-instances/fattn-mma-f16-instance-ncols1_8-ncols2_4.cu)
- [ggml/src/ggml-cuda/template-instances/fattn-mma-f16-instance-ncols1_8-ncols2_8.cu](ggml/src/ggml-cuda/template-instances/fattn-mma-f16-instance-ncols1_8-ncols2_8.cu)
- [ggml/src/ggml-cuda/template-instances/generate_cu_files.py](ggml/src/ggml-cuda/template-instances/generate_cu_files.py)

</details>



## Purpose and Scope

This page documents the Flash Attention implementation in the CUDA backend of `whisper.cpp` (`ggml/src/ggml-cuda/fattn.cu`) [ggml/src/ggml-cuda/fattn.cu:1-](). Flash Attention is a memory-efficient attention algorithm that reduces memory bandwidth requirements by fusing operations and computing attention scores in tiles without materializing the full attention matrix. The implementation provides specialized Matrix Multiply-Accumulate (MMA), Tile, and Vector kernels for different NVIDIA GPU architectures and quantization configurations.

For general CUDA backend architecture, see [CUDA Backend](#2.4.2).

Sources: [ggml/src/ggml-cuda/fattn.cu:1-]()

## Algorithm Overview

Flash Attention computes the standard attention operation `softmax(QK^T / sqrt(d)) V` in a tiled fashion to minimize global memory transfers. Instead of materializing the full `QK^T` matrix, the algorithm:
1. Divides query (`Q`), key (`K`), and value (`V`) tensors into blocks.
2. Computes partial attention scores using thread-block shared memory and hardware tensor cores via configuration factories like `ggml_cuda_fattn_mma_get_config_ampere()` [ggml/src/ggml-cuda/fattn-mma-f16.cuh:38-89]().
3. Maintains running online softmax statistics (maximums and sums) across blocks to avoid numerical overflow, using adjustments such as `FATTN_KQ_MAX_OFFSET` [ggml/src/ggml-cuda/fattn-common.cuh:10-20]().
4. Accumulates final output vectors (`dst`) defined in the core function signatures [ggml/src/ggml-cuda/fattn-common.cuh:21-42]().

Sources: [ggml/src/ggml-cuda/fattn-common.cuh:10-42](), [ggml/src/ggml-cuda/fattn-mma-f16.cuh:38-89]()

## Kernel Dispatch Architecture

The dispatcher selects the optimal kernel implementation based on compute capability, head size, tensor quantization formats, and mask sparsity. It uses specialized routines like `ggml_cuda_flash_attn_ext_mma_f16_switch_ncols1` and `ggml_cuda_flash_attn_ext_tile` [ggml/src/ggml-cuda/fattn.cu:132-167](), [ggml/src/ggml-cuda/fattn-tile.cu:4-60](). Additionally, sparse index compaction is handled by `ggml_cuda_flash_attn_ext_compact_mask` and `flash_attn_mask_to_sparse_indices` [ggml/src/ggml-cuda/fattn.cu:106-126]().

Diagram: Kernel Dispatch and Code Entities Mapping

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        EntryPoint["FlashAttentionEntryPoint"]
        SparseCheck["SparseMaskSelector"]
        TileFallback["TileBasedFallback"]
        VectorKernel["VectorDotKernel"]
    end

    subgraph "CodeEntitySpace"
        DispatchFunc["ggml_cuda_flash_attn_ext_mma_f16_switch_ncols1"]
        SparseFunc["ggml_cuda_flash_attn_ext_mma_f16_shall_use_sparse"]
        TileFunc["ggml_cuda_flash_attn_ext_tile"]
        VecFunc["flash_attn_ext_vec"]
    end

    EntryPoint --> DispatchFunc
    SparseCheck --> SparseFunc
    TileFallback --> TileFunc
    VectorKernel --> VecFunc
```

Sources: [ggml/src/ggml-cuda/fattn.cu:106-167](), [ggml/src/ggml-cuda/fattn-tile.cu:4-60](), [ggml/src/ggml-cuda/fattn-vec.cuh:19-42]()

### Kernel Selection Logic

| Selection Function / Wrapper | Target Architecture / Condition | Coded Entity |
|------------------------------|---------------------------------|--------------|
| `ggml_cuda_flash_attn_ext_mma_f16_switch_ncols1` | Turing, Ampere, Hopper, Blackwell | [ggml/src/ggml-cuda/fattn.cu:132-167]() |
| `ggml_cuda_flash_attn_ext_tile` | Legacy / Non-standard head dimensions | [ggml/src/ggml-cuda/fattn-tile.cu:4-60]() |
| `flash_attn_ext_vec` | Vector-quantized KV variants | [ggml/src/ggml-cuda/fattn-vec.cuh:19-42]() |

Sources: [ggml/src/ggml-cuda/fattn.cu:132-167](), [ggml/src/ggml-cuda/fattn-tile.cu:4-60](), [ggml/src/ggml-cuda/fattn-vec.cuh:19-42]()

## MMA Implementation & Configuration

### Configuration System

The MMA path uses the `fattn_mma_config` structure to specify thread counts, batch dimensions, and pipeline stages per head size (`HEAD_SIZES_KQ`) [ggml/src/ggml-cuda/fattn-mma-f16.cuh:10-24](), [ggml/src/ggml-cuda/template-instances/generate_cu_files.py:6](). Helper methods like `ggml_cuda_fattn_mma_get_config_ampere()` and `ggml_cuda_fattn_mma_get_config_turing()` populate these settings [ggml/src/ggml-cuda/fattn-mma-f16.cuh:38-94]().

Diagram: Configuration Class Association

```mermaid
classDiagram
    class fattn_mma_config {
        +int nthreads
        +int occupancy
        +int nbatch_fa
        +int nbatch_K2
        +int nbatch_V2
        +int nbatch_combine
        +int nstages_target
        +bool Q_in_reg
    }

    class AmpereConfigGen {
        +ggml_cuda_fattn_mma_get_config_ampere()
    }

    class TuringConfigGen {
        +ggml_cuda_fattn_mma_get_config_turing()
    }

    AmpereConfigGen ..> fattn_mma_config : "creates"
    TuringConfigGen ..> fattn_mma_config : "creates"
```

Sources: [ggml/src/ggml-cuda/fattn-mma-f16.cuh:10-24](), [ggml/src/ggml-cuda/fattn-mma-f16.cuh:38-94]()

## Template Instance Generation

To handle combinatorial blowup across head sizes (`HEAD_SIZES_KQ`) and quantization types (`TYPES_KV`), a Python build script (`generate_cu_files.py`) automatically generates compilation units (`.cu` files) for tile, vector, and MMA variants [ggml/src/ggml-cuda/template-instances/generate_cu_files.py:1-119]().

Diagram: Code Generator to Compilation Units Mapping

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        GeneratorTool["TemplateInstanceGenerator"]
    end

    subgraph "CodeEntitySpace"
        Script["generate_cu_files.py"]
        TileInst["fattn-tile-instance-dkq-dv.cu"]
        VecInst["fattn-vec-instance-type.cu"]
        MmaInst["fattn-mma-f16-instance.cu"]
    end

    GeneratorTool --> Script
    Script --> TileInst
    Script --> VecInst
    Script --> MmaInst
```

Sources: [ggml/src/ggml-cuda/template-instances/generate_cu_files.py:1-119]()

## Quantization and Vector Kernels

Flash Attention supports quantized key and value representations (e.g., `GGML_TYPE_Q4_0`, `GGML_TYPE_Q8_0`), evaluated via `vec_dot_KQ_t` function pointers and dequantization routines defined in `fattn-common.cuh` [ggml/src/ggml-cuda/fattn-common.cuh:44-46](), [ggml/src/ggml-cuda/template-instances/generate_cu_files.py:11](). Additionally, `ggml_cuda_flash_attn_ext_get_f16_extra_data()` manages fallback memory buffers for unquantized or converted F16 tensors [ggml/src/ggml-cuda/fattn-common.cuh:53-85]().

Sources: [ggml/src/ggml-cuda/fattn-common.cuh:44-85](), [ggml/src/ggml-cuda/fattn-vec.cuh:19-42](), [ggml/src/ggml-cuda/template-instances/generate_cu_files.py:11-12]()

---

# Page: Metal Backend

# Metal Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ggml/src/ggml-metal/CMakeLists.txt](ggml/src/ggml-metal/CMakeLists.txt)
- [ggml/src/ggml-metal/ggml-metal-common.cpp](ggml/src/ggml-metal/ggml-metal-common.cpp)
- [ggml/src/ggml-metal/ggml-metal-common.h](ggml/src/ggml-metal/ggml-metal-common.h)
- [ggml/src/ggml-metal/ggml-metal-context.h](ggml/src/ggml-metal/ggml-metal-context.h)
- [ggml/src/ggml-metal/ggml-metal-context.m](ggml/src/ggml-metal/ggml-metal-context.m)
- [ggml/src/ggml-metal/ggml-metal-device.cpp](ggml/src/ggml-metal/ggml-metal-device.cpp)
- [ggml/src/ggml-metal/ggml-metal-device.h](ggml/src/ggml-metal/ggml-metal-device.h)
- [ggml/src/ggml-metal/ggml-metal-device.m](ggml/src/ggml-metal/ggml-metal-device.m)
- [ggml/src/ggml-metal/ggml-metal-fusion.cpp](ggml/src/ggml-metal/ggml-metal-fusion.cpp)
- [ggml/src/ggml-metal/ggml-metal-fusion.h](ggml/src/ggml-metal/ggml-metal-fusion.h)
- [ggml/src/ggml-metal/ggml-metal-impl.h](ggml/src/ggml-metal/ggml-metal-impl.h)
- [ggml/src/ggml-metal/ggml-metal-ops.cpp](ggml/src/ggml-metal/ggml-metal-ops.cpp)
- [ggml/src/ggml-metal/ggml-metal-ops.h](ggml/src/ggml-metal/ggml-metal-ops.h)
- [ggml/src/ggml-metal/ggml-metal-tuning.cpp](ggml/src/ggml-metal/ggml-metal-tuning.cpp)
- [ggml/src/ggml-metal/ggml-metal-tuning.h](ggml/src/ggml-metal/ggml-metal-tuning.h)
- [ggml/src/ggml-metal/ggml-metal.cpp](ggml/src/ggml-metal/ggml-metal.cpp)
- [ggml/src/ggml-metal/kernels/binbcast.metal](ggml/src/ggml-metal/kernels/binbcast.metal)
- [ggml/src/ggml-metal/kernels/common.h](ggml/src/ggml-metal/kernels/common.h)
- [ggml/src/ggml-metal/kernels/conv.metal](ggml/src/ggml-metal/kernels/conv.metal)
- [ggml/src/ggml-metal/kernels/dequantize.h](ggml/src/ggml-metal/kernels/dequantize.h)
- [ggml/src/ggml-metal/kernels/fa_common.metal](ggml/src/ggml-metal/kernels/fa_common.metal)
- [ggml/src/ggml-metal/kernels/fa_f16.metal](ggml/src/ggml-metal/kernels/fa_f16.metal)
- [ggml/src/ggml-metal/kernels/fa_f32.metal](ggml/src/ggml-metal/kernels/fa_f32.metal)
- [ggml/src/ggml-metal/kernels/fa_q4_0.metal](ggml/src/ggml-metal/kernels/fa_q4_0.metal)
- [ggml/src/ggml-metal/kernels/fa_q4_1.metal](ggml/src/ggml-metal/kernels/fa_q4_1.metal)
- [ggml/src/ggml-metal/kernels/fa_q5_0.metal](ggml/src/ggml-metal/kernels/fa_q5_0.metal)
- [ggml/src/ggml-metal/kernels/misc.metal](ggml/src/ggml-metal/kernels/misc.metal)
- [ggml/src/ggml-metal/kernels/mul_mm.metal](ggml/src/ggml-metal/kernels/mul_mm.metal)
- [models/convert-whisper-to-coreml.py](models/convert-whisper-to-coreml.py)
- [models/generate-coreml-interface.sh](models/generate-coreml-interface.sh)
- [models/generate-coreml-model.sh](models/generate-coreml-model.sh)
- [src/coreml/whisper-compat.h](src/coreml/whisper-compat.h)
- [src/coreml/whisper-compat.m](src/coreml/whisper-compat.m)
- [src/coreml/whisper-decoder-impl.h](src/coreml/whisper-decoder-impl.h)
- [src/coreml/whisper-decoder-impl.m](src/coreml/whisper-decoder-impl.m)
- [src/coreml/whisper-encoder-impl.h](src/coreml/whisper-encoder-impl.h)
- [src/coreml/whisper-encoder-impl.m](src/coreml/whisper-encoder-impl.m)

</details>



The Metal backend provides high-performance GPU acceleration for GGML operations on Apple hardware (macOS and iOS) using Apple's Metal framework. It implements the GGML backend interface with optimized compute kernels for tensor operations on Apple Silicon and AMD GPUs, and integrates with CoreML and the Apple Neural Engine (ANE) for specialized model components.

## Architecture Overview

The Metal backend is organized into several specialized layers managing device initialization, shader libraries, pipeline compilation, command encoding, and memory management.

**Metal Backend Architecture**
```mermaid
graph TB
    subgraph "Backend Interface Layer"
        BackendReg["ggml_backend_reg"]
        BackendDev["ggml_backend_device"]
        BackendImpl["ggml_backend"]
    end
    
    subgraph "Device Management Layer"
        Device["ggml_metal_device_t"]
        MTLDevice["id<MTLDevice>"]
        MTLQueue["id<MTLCommandQueue>"]
        Props["ggml_metal_device_props"]
    end
    
    subgraph "Library and Pipeline Layer"
        Library["ggml_metal_library_t"]
        MTLLibrary["id<MTLLibrary>"]
        Pipelines["ggml_metal_pipelines_t"]
        Pipeline["ggml_metal_pipeline_t"]
    end
    
    subgraph "Execution Context Layer"
        Context["ggml_metal_t"]
        CmdBufs["ggml_metal_command_buffer"]
        Encoder["ggml_metal_encoder_t"]
    end
    
    subgraph "Operation Layer"
        OpContext["ggml_metal_op_t"]
        OpFunctions["ggml_metal_op_*"]
        Shaders["kernels/*.metal"]
    end
    
    subgraph "Memory Layer"
        BufferType["ggml_backend_buffer_type"]
        Buffer["ggml_metal_buffer_t"]
        MTLBuffer["id<MTLBuffer>"]
    end
    
    BackendReg --> BackendDev
    BackendDev --> BackendImpl
    BackendImpl --> Context
    BackendImpl --> BufferType
    
    Context --> Device
    Context --> Library
    Context --> CmdBufs
    
    Device --> MTLDevice
    Device --> MTLQueue
    Device --> Props
    Device --> Library
    
    Library --> MTLLibrary
    Library --> Pipelines
    Pipelines --> Pipeline
    
    CmdBufs --> Encoder
    Encoder --> OpContext
    OpContext --> OpFunctions
    OpFunctions --> Pipeline
    Pipeline --> Shaders
    
    BufferType --> Buffer
    Buffer --> MTLBuffer
```
Sources: [ggml/src/ggml-metal/ggml-metal.cpp:1-181](), [ggml/src/ggml-metal/ggml-metal-device.m:1-201](), [ggml/src/ggml-metal/ggml-metal-device.h:1-132](), [ggml/src/ggml-metal/ggml-metal-context.m:1-198]()

## Device Management

The Metal backend uses a singleton device pattern managed via `ggml_metal_device_get()`. The device encapsulates the underlying Metal device handle, command queue, compiled shader libraries, and hardware properties.

### Device Initialization and Code Entity Mapping

**Device Initialization and Library Loading Flow**
```mermaid
graph TB
    subgraph "Natural Language Space"
        UserGet["Get Metal Device Singleton"]
        InitLib["Load and Index Shader Libraries"]
    end

    subgraph "Code Entity Space"
        GetDev["ggml_metal_device_get"] --> InitDev["ggml_metal_device_init"]
        InitDev --> CreateDef["MTLCreateSystemDefaultDevice"]
        CreateDef --> NewQueue["newCommandQueue"]
        NewQueue --> InitLibrary["ggml_metal_library_init"]
        InitLibrary --> CompileLibs["Compile per-kind libraries"]
        CompileLibs --> BuildIdx["ggml_metal_library_build_index"]
    end

    UserGet --> GetDev
    InitLib --> InitLibrary
```
Sources: [ggml/src/ggml-metal/ggml-metal-device.cpp:21-28](), [ggml/src/ggml-metal/ggml-metal-device.m:106-197]()

## Shader Library and Pipeline Management

The Metal backend compiles and caches compute pipelines from Metal Shading Language (MSL) source files. Pipelines are cached in an `std::unordered_map` and retrieved or compiled on demand.

### Library Loading Strategy and Partitioning

The backend defines per-kind metal libraries using the `GGML_METAL_LIBS` macro in [ggml/src/ggml-metal/ggml-metal-device.m:112-148](). These partition kernels into modular compilation units (e.g., `fa_f16`, `mul_mv`, `quantize`, `softmax`, `norm`, `unary`, `ssm`).

**Library Loading Strategy**
```mermaid
graph TB
    Init["ggml_metal_library_init"] --> CheckEmbed{"GGML_METAL_EMBED_LIBRARY?"}
    
    CheckEmbed -->|Yes| EmbedSrc["Load from embedded source<br/>ggml_metallib_start/end"]
    CheckEmbed -->|No| CheckBundle["Search for default.metallib"]
    
    CheckBundle --> TryBundle["Try NSBundle pathForResource"]
    TryBundle --> CheckBundleSuccess{"Found?"}
    CheckBundleSuccess -->|Yes| LoadPrecompiled["newLibraryWithURL"]
    CheckBundleSuccess -->|No| TryBinary["Try binary directory"]
    
    TryBinary --> CheckBinarySuccess{"Found?"}
    CheckBinarySuccess -->|Yes| LoadPrecompiled
    CheckBinarySuccess -->|No| LoadSource["Load ggml-metal.metal source"]
    
    EmbedSrc --> CompileSrc["Compile source with options"]
    LoadSource --> CompileSrc
    LoadPrecompiled --> CreateLib["Create ggml_metal_library_t"]
    CompileSrc --> CreateLib
    
    CreateLib --> InitPipelines["ggml_metal_pipelines_init"]
    InitPipelines --> Return["Return library"]
```
Sources: [ggml/src/ggml-metal/ggml-metal-device.m:106-197](), [ggml/src/ggml-metal/CMakeLists.txt:77-144]()

### Pipeline Caching

Pipeline states (`id<MTLComputePipelineState>`) are managed through cache helpers:
- `ggml_metal_pipelines_init()` initializes the pipeline map [ggml/src/ggml-metal/ggml-metal-device.cpp:34-38]().
- `ggml_metal_pipelines_add()` stores compiled pipelines [ggml/src/ggml-metal/ggml-metal-device.cpp:52-54]().
- `ggml_metal_pipelines_get()` retrieves pipelines by name [ggml/src/ggml-metal/ggml-metal-device.cpp:56-62]().
- `ggml_metal_library_compile_pipeline()` compiles pipelines with optional `MTLFunctionConstantValues` [ggml/src/ggml-metal/ggml-metal-device.h:107-108]().

Sources: [ggml/src/ggml-metal/ggml-metal-device.m:106-197](), [ggml/src/ggml-metal/ggml-metal-device.cpp:30-62]()

## Implementation of Operations

GGML operations are mapped to Metal compute kernels and encoded via `ggml_metal_op` structs [ggml/src/ggml-metal/ggml-metal-ops.cpp:34-125]().

### Operation Encoding and Code Entity Mapping

**Operation Encoding and Execution Flow**
```mermaid
graph TB
    subgraph "Natural Language Space"
        StartEnc["Initialize Operation Encoder"]
        CheckConc["Verify Memory Concurrency"]
        DispatchKernel["Dispatch Kernel to GPU"]
    end

    subgraph "Code Entity Space"
        InitOp["ggml_metal_op_init"] --> EncImpl["ggml_metal_op_encode_impl"]
        EncImpl --> CheckRng["ggml_metal_op_concurrency_check"]
        CheckRng -->|Conflict| ResetRng["ggml_metal_op_concurrency_reset"]
        EncImpl --> SpecificOp["ggml_metal_op_flash_attn_ext / mul_mat / unary"]
        SpecificOp --> SetPipe["ggml_metal_encoder_set_pipeline"]
        SetPipe --> Disp["ggml_metal_encoder_dispatch_threadgroups"]
    end

    StartEnc --> InitOp
    CheckConc --> CheckRng
    DispatchKernel --> Disp
```
Sources: [ggml/src/ggml-metal/ggml-metal-ops.cpp:127-186](), [ggml/src/ggml-metal/ggml-metal-ops.cpp:187-226]()

### Concurrency and Memory Barriers

To maximize parallelism, nodes without data hazards execute concurrently. When a memory hazard is detected, a synchronization barrier is inserted:
- `ggml_metal_op_concurrency_check()` validates non-overlapping tensor ranges [ggml/src/ggml-metal/ggml-metal-ops.cpp:171-177]().
- `ggml_metal_encoder_memory_barrier()` issues a Metal threadgroup memory/device barrier [ggml/src/ggml-metal/ggml-metal-device.m:374-380]() (referenced from header API).
- `ggml_mem_ranges_add()` tracks buffer access regions [ggml/src/ggml-metal/ggml-metal-common.cpp:169-173]().

Sources: [ggml/src/ggml-metal/ggml-metal-ops.cpp:159-186](), [ggml/src/ggml-metal/ggml-metal-common.cpp:135-187]()

## Kernel Tuning

Kernel execution parameters (such as SIMD group counts, threadgroup memory allocation, and Flash Attention bucket dimensions) are tuned per device architecture in `ggml-metal-tuning.cpp` and `ggml-metal-tuning.h`.
- `fa_vec_ne11_bucket()` maps sequence length `ne11` to optimized lookup buckets [ggml/src/ggml-metal/ggml-metal-tuning.cpp:9-16]().
- `fa_vec_ne01_bucket()` maps source tensor dimension `ne01` [ggml/src/ggml-metal/ggml-metal-tuning.cpp:18-25]().
- `fa_vec_baseline_cfg()` provides fallback configurations for custom tensor dimensions [ggml/src/ggml-metal/ggml-metal-tuning.cpp:64-66]().

Sources: [ggml/src/ggml-metal/ggml-metal-tuning.cpp:1-66](), [ggml/src/ggml-metal/ggml-metal-tuning.h]()

## CoreML Integration and Neural Engine

Whisper.cpp includes Python conversion scripts to target CoreML and execute models on the Apple Neural Engine (ANE).

### Model Conversion

The script `models/convert-whisper-to-coreml.py` transforms PyTorch Whisper architectures into CoreML packages:
- `LayerNormANE` adjusts layer normalization for ANE compatibility [models/convert-whisper-to-coreml.py:53-59]().
- `MultiHeadAttentionANE` maps `nn.Linear` layers to 1x1 `nn.Conv2d` layers to satisfy ANE tensor layout requirements [models/convert-whisper-to-coreml.py:60-90]().
- `AudioEncoderANE` orchestrates the ANE-optimized audio feature encoder [models/convert-whisper-to-coreml.py:138-167]().

Sources: [models/convert-whisper-to-coreml.py:1-173]()

## Shader Implementation (MSL)

Metal Shading Language kernels handle low-level device operations. Threadgroup dimensions and parameters are configured in `ggml-metal-impl.h` (e.g., `SZ_SIMDGROUP` set to `16`, and op-specific threadgroup sizes like `OP_SSM_SCAN_SSD_CS` set to `64`) [ggml/src/ggml-metal/ggml-metal-impl.h:8-182]().

Sources: [ggml/src/ggml-metal/ggml-metal-impl.h:1-243](), [ggml/src/ggml-metal/CMakeLists.txt:39-75]()

---

# Page: SYCL Backend

# SYCL Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ggml/src/ggml-cuda/rope.cu](ggml/src/ggml-cuda/rope.cu)
- [ggml/src/ggml-cuda/rope.cuh](ggml/src/ggml-cuda/rope.cuh)
- [ggml/src/ggml-sycl/CMakeLists.txt](ggml/src/ggml-sycl/CMakeLists.txt)
- [ggml/src/ggml-sycl/backend.hpp](ggml/src/ggml-sycl/backend.hpp)
- [ggml/src/ggml-sycl/base.hpp](ggml/src/ggml-sycl/base.hpp)
- [ggml/src/ggml-sycl/binbcast.cpp](ggml/src/ggml-sycl/binbcast.cpp)
- [ggml/src/ggml-sycl/binbcast.hpp](ggml/src/ggml-sycl/binbcast.hpp)
- [ggml/src/ggml-sycl/common.cpp](ggml/src/ggml-sycl/common.cpp)
- [ggml/src/ggml-sycl/common.hpp](ggml/src/ggml-sycl/common.hpp)
- [ggml/src/ggml-sycl/concat.cpp](ggml/src/ggml-sycl/concat.cpp)
- [ggml/src/ggml-sycl/conv.cpp](ggml/src/ggml-sycl/conv.cpp)
- [ggml/src/ggml-sycl/convert.cpp](ggml/src/ggml-sycl/convert.cpp)
- [ggml/src/ggml-sycl/convert.hpp](ggml/src/ggml-sycl/convert.hpp)
- [ggml/src/ggml-sycl/cpy.cpp](ggml/src/ggml-sycl/cpy.cpp)
- [ggml/src/ggml-sycl/cpy.hpp](ggml/src/ggml-sycl/cpy.hpp)
- [ggml/src/ggml-sycl/cumsum.cpp](ggml/src/ggml-sycl/cumsum.cpp)
- [ggml/src/ggml-sycl/cumsum.hpp](ggml/src/ggml-sycl/cumsum.hpp)
- [ggml/src/ggml-sycl/dequantize.hpp](ggml/src/ggml-sycl/dequantize.hpp)
- [ggml/src/ggml-sycl/diag.cpp](ggml/src/ggml-sycl/diag.cpp)
- [ggml/src/ggml-sycl/diag.hpp](ggml/src/ggml-sycl/diag.hpp)
- [ggml/src/ggml-sycl/dmmv.cpp](ggml/src/ggml-sycl/dmmv.cpp)
- [ggml/src/ggml-sycl/dpct/helper.hpp](ggml/src/ggml-sycl/dpct/helper.hpp)
- [ggml/src/ggml-sycl/element_wise.cpp](ggml/src/ggml-sycl/element_wise.cpp)
- [ggml/src/ggml-sycl/element_wise.hpp](ggml/src/ggml-sycl/element_wise.hpp)
- [ggml/src/ggml-sycl/esimd.hpp](ggml/src/ggml-sycl/esimd.hpp)
- [ggml/src/ggml-sycl/fattn-common.hpp](ggml/src/ggml-sycl/fattn-common.hpp)
- [ggml/src/ggml-sycl/fattn-mkl.cpp](ggml/src/ggml-sycl/fattn-mkl.cpp)
- [ggml/src/ggml-sycl/fattn-onednn.cpp](ggml/src/ggml-sycl/fattn-onednn.cpp)
- [ggml/src/ggml-sycl/fattn-onednn.hpp](ggml/src/ggml-sycl/fattn-onednn.hpp)
- [ggml/src/ggml-sycl/fattn-sparse.cpp](ggml/src/ggml-sycl/fattn-sparse.cpp)
- [ggml/src/ggml-sycl/fattn-sparse.hpp](ggml/src/ggml-sycl/fattn-sparse.hpp)
- [ggml/src/ggml-sycl/fattn-tile.cpp](ggml/src/ggml-sycl/fattn-tile.cpp)
- [ggml/src/ggml-sycl/fattn-tile.hpp](ggml/src/ggml-sycl/fattn-tile.hpp)
- [ggml/src/ggml-sycl/fattn-vec.hpp](ggml/src/ggml-sycl/fattn-vec.hpp)
- [ggml/src/ggml-sycl/fattn.cpp](ggml/src/ggml-sycl/fattn.cpp)
- [ggml/src/ggml-sycl/fattn.hpp](ggml/src/ggml-sycl/fattn.hpp)
- [ggml/src/ggml-sycl/fill.cpp](ggml/src/ggml-sycl/fill.cpp)
- [ggml/src/ggml-sycl/fill.hpp](ggml/src/ggml-sycl/fill.hpp)
- [ggml/src/ggml-sycl/fusion.cpp](ggml/src/ggml-sycl/fusion.cpp)
- [ggml/src/ggml-sycl/fusion.hpp](ggml/src/ggml-sycl/fusion.hpp)
- [ggml/src/ggml-sycl/fwht.cpp](ggml/src/ggml-sycl/fwht.cpp)
- [ggml/src/ggml-sycl/fwht.hpp](ggml/src/ggml-sycl/fwht.hpp)
- [ggml/src/ggml-sycl/gated_delta_net.cpp](ggml/src/ggml-sycl/gated_delta_net.cpp)
- [ggml/src/ggml-sycl/gated_delta_net.hpp](ggml/src/ggml-sycl/gated_delta_net.hpp)
- [ggml/src/ggml-sycl/gemm.hpp](ggml/src/ggml-sycl/gemm.hpp)
- [ggml/src/ggml-sycl/getrows.cpp](ggml/src/ggml-sycl/getrows.cpp)
- [ggml/src/ggml-sycl/getrows.hpp](ggml/src/ggml-sycl/getrows.hpp)
- [ggml/src/ggml-sycl/ggml-sycl.cpp](ggml/src/ggml-sycl/ggml-sycl.cpp)
- [ggml/src/ggml-sycl/gla.cpp](ggml/src/ggml-sycl/gla.cpp)
- [ggml/src/ggml-sycl/im2col.cpp](ggml/src/ggml-sycl/im2col.cpp)
- [ggml/src/ggml-sycl/im2col.hpp](ggml/src/ggml-sycl/im2col.hpp)
- [ggml/src/ggml-sycl/mem.cpp](ggml/src/ggml-sycl/mem.cpp)
- [ggml/src/ggml-sycl/mem.hpp](ggml/src/ggml-sycl/mem.hpp)
- [ggml/src/ggml-sycl/mmq.cpp](ggml/src/ggml-sycl/mmq.cpp)
- [ggml/src/ggml-sycl/mmvq.cpp](ggml/src/ggml-sycl/mmvq.cpp)
- [ggml/src/ggml-sycl/mmvq.hpp](ggml/src/ggml-sycl/mmvq.hpp)
- [ggml/src/ggml-sycl/norm.cpp](ggml/src/ggml-sycl/norm.cpp)
- [ggml/src/ggml-sycl/norm.hpp](ggml/src/ggml-sycl/norm.hpp)
- [ggml/src/ggml-sycl/outprod.cpp](ggml/src/ggml-sycl/outprod.cpp)
- [ggml/src/ggml-sycl/pool.cpp](ggml/src/ggml-sycl/pool.cpp)
- [ggml/src/ggml-sycl/pool.hpp](ggml/src/ggml-sycl/pool.hpp)
- [ggml/src/ggml-sycl/presets.hpp](ggml/src/ggml-sycl/presets.hpp)
- [ggml/src/ggml-sycl/quants.hpp](ggml/src/ggml-sycl/quants.hpp)
- [ggml/src/ggml-sycl/rope.cpp](ggml/src/ggml-sycl/rope.cpp)
- [ggml/src/ggml-sycl/rope.hpp](ggml/src/ggml-sycl/rope.hpp)
- [ggml/src/ggml-sycl/set.cpp](ggml/src/ggml-sycl/set.cpp)
- [ggml/src/ggml-sycl/set.hpp](ggml/src/ggml-sycl/set.hpp)
- [ggml/src/ggml-sycl/set_rows.cpp](ggml/src/ggml-sycl/set_rows.cpp)
- [ggml/src/ggml-sycl/set_rows.hpp](ggml/src/ggml-sycl/set_rows.hpp)
- [ggml/src/ggml-sycl/softmax.cpp](ggml/src/ggml-sycl/softmax.cpp)
- [ggml/src/ggml-sycl/solve_tri.cpp](ggml/src/ggml-sycl/solve_tri.cpp)
- [ggml/src/ggml-sycl/solve_tri.hpp](ggml/src/ggml-sycl/solve_tri.hpp)
- [ggml/src/ggml-sycl/ssm_conv.cpp](ggml/src/ggml-sycl/ssm_conv.cpp)
- [ggml/src/ggml-sycl/ssm_conv.hpp](ggml/src/ggml-sycl/ssm_conv.hpp)
- [ggml/src/ggml-sycl/template-instances/fattn-vec-instance-f16-f16.cpp](ggml/src/ggml-sycl/template-instances/fattn-vec-instance-f16-f16.cpp)
- [ggml/src/ggml-sycl/template-instances/fattn-vec-instance-f16-q4_0.cpp](ggml/src/ggml-sycl/template-instances/fattn-vec-instance-f16-q4_0.cpp)
- [ggml/src/ggml-sycl/template-instances/fattn-vec-instance-f16-q4_1.cpp](ggml/src/ggml-sycl/template-instances/fattn-vec-instance-f16-q4_1.cpp)
- [ggml/src/ggml-sycl/template-instances/fattn-vec-instance-f16-q5_0.cpp](ggml/src/ggml-sycl/template-instances/fattn-vec-instance-f16-q5_0.cpp)
- [ggml/src/ggml-sycl/template-instances/fattn-vec-instance-f16-q5_1.cpp](ggml/src/ggml-sycl/template-instances/fattn-vec-instance-f16-q5_1.cpp)
- [ggml/src/ggml-sycl/template-instances/fattn-vec-instance-f16-q8_0.cpp](ggml/src/ggml-sycl/template-instances/fattn-vec-instance-f16-q8_0.cpp)
- [ggml/src/ggml-sycl/topk-radix.cpp](ggml/src/ggml-sycl/topk-radix.cpp)
- [ggml/src/ggml-sycl/topk-radix.hpp](ggml/src/ggml-sycl/topk-radix.hpp)
- [ggml/src/ggml-sycl/tsembd.cpp](ggml/src/ggml-sycl/tsembd.cpp)
- [ggml/src/ggml-sycl/vecdotq.hpp](ggml/src/ggml-sycl/vecdotq.hpp)

</details>



## Purpose and Scope

The SYCL Backend provides GPU acceleration for whisper.cpp on Intel GPUs (Arc, Data Center GPU Flex/Max, and integrated GPUs) using the SYCL programming model and oneAPI DPC++. SYCL is a cross-platform abstraction layer that enables heterogeneous computing across various hardware vendors while maintaining a single-source C++ codebase.

This document covers the SYCL backend implementation within the GGML tensor library, including device management, virtual memory (VMM) handling, DPC++ kernels, oneDNN/oneMKL GEMM and Flash Attention integration, and per-op source file organization. For general backend architecture and scheduling, see [Backend System](2.3) [ggml/src/ggml-sycl/ggml-sycl.cpp:1-56](). For CPU-specific optimizations, see [CPU Optimizations](2.4.7) [ggml/src/ggml-sycl/common.hpp:1-40](). For other GPU backends, see [CUDA Backend](2.4.2), [Vulkan Backend](2.4.1), and [Metal Backend](2.4.3).

Sources: [ggml/src/ggml-sycl/ggml-sycl.cpp:1-56](), [ggml/src/ggml-sycl/common.hpp:1-40]()

## Architecture Overview

The SYCL backend implements a modular, multi-file source layout in `ggml/src/ggml-sycl/` that interfaces between GGML's tensor operations and Intel GPU hardware via the DPC++ compiler (`icpx` or `clang++` with `-fsycl`) [ggml/src/ggml-sycl/CMakeLists.txt:1-10] [ggml/src/ggml-sycl/backend.hpp:1-53]().

Title: SYCLBackendArchitecture
```mermaid
graph TB
    subgraph GGMLCore["GGML Core Layer"]
        TENSOR["ggml_tensor"]
        BACKEND["ggml_backend"]
    end
    
    subgraph SYCLBackend["SYCL Backend Layer"]
        INIT["ggml_sycl_init"]
        BUFFER_TYPE["ggml_backend_sycl_buffer_type"]
        CONTEXT["ggml_backend_sycl_context"]
        POOL["ggml_sycl_pool"]
    end
    
    subgraph OpDispatch["Operation Dispatch (backend.hpp)"]
        ELEMENT["element_wise.cpp"]
        GEMM["mmvq.cpp / dmmv.cpp"]
        NORM["norm.cpp"]
        CONV["conv.cpp"]
    end
    
    subgraph Runtime["SYCL Runtime & Vendor APIs"]
        QUEUE["sycl::queue"]
        DEVICE["sycl::device"]
        L0["Level Zero ze_api.h"]
        DNNL["oneDNN DNNL::dnnl"]
    end
    
    TENSOR --> BACKEND
    BACKEND --> INIT
    INIT --> BUFFER_TYPE
    BUFFER_TYPE --> CONTEXT
    CONTEXT --> POOL
    CONTEXT --> QUEUE
    
    CONTEXT --> ELEMENT
    CONTEXT --> GEMM
    CONTEXT --> NORM
    CONTEXT --> CONV
    
    GEMM --> DNNL
    ELEMENT --> QUEUE
    GEMM --> QUEUE
    NORM --> QUEUE
    CONV --> QUEUE
    
    QUEUE --> DEVICE
    DEVICE --> L0
```

Sources: [ggml/src/ggml-sycl/ggml-sycl.cpp:65-112](), [ggml/src/ggml-sycl/backend.hpp:1-52](), [ggml/src/ggml-sycl/common.hpp:1-50](), [ggml/src/ggml-sycl/CMakeLists.txt:21-34]()

### Component Interaction

Title: SYCLInitializationAndBufferFlow
```mermaid
graph LR
    subgraph InitFlow["Initialization Flow"]
        CHECK["ggml_check_sycl"]
        INFO["ggml_sycl_init"]
        VMM_CHECK["ggml_sycl_device_info"]
    end
    
    subgraph BufferOps["Buffer Operations"]
        ALLOC["ggml_backend_sycl_buffer_type_alloc_buffer"]
        INIT_TENSOR["ggml_backend_sycl_buffer_init_tensor"]
        SET_TENSOR["ggml_backend_sycl_buffer_set_tensor"]
        GET_TENSOR["ggml_backend_sycl_buffer_get_tensor"]
    end
    
    subgraph ExecFlow["Execution Flow"]
        SELECT["ggml_sycl_set_device"]
        DISPATCH["backend.hpp"]
        STREAM["stream->parallel_for"]
    end
    
    CHECK --> INFO
    INFO --> VMM_CHECK
    
    ALLOC --> INIT_TENSOR
    INIT_TENSOR --> SET_TENSOR
    SET_TENSOR --> GET_TENSOR
    
    SELECT --> DISPATCH
    DISPATCH --> STREAM
```

Sources: [ggml/src/ggml-sycl/ggml-sycl.cpp:115-186](), [ggml/src/ggml-sycl/ggml-sycl.cpp:317-433](), [ggml/src/ggml-sycl/backend.hpp:1-52]()

## Device Management

### Device Initialization

The SYCL backend initializes by enumerating available devices and collecting hardware capabilities. The `ggml_sycl_init()` function queries the SYCL device manager (`dpct::dev_mgr`) for all available devices, validates Level Zero backend compatibility on GPUs, checks virtual memory (`vmm`) support with a 2 MiB physical page granularity clamp, and populates the `ggml_sycl_device_info` structure [ggml/src/ggml-sycl/ggml-sycl.cpp:115-185].

**Key Data Structures:**

| Structure | Purpose | Key Fields |
|-----------|---------|------------|
| `ggml_sycl_device_info` | Global device registry | `device_count`, `devices[]`, `default_tensor_split[]`, `ext_oneapi_level_zero` |
| `sycl_device_info` | Per-device capabilities | `cc` (compute capability), `nsm` (compute units), `smpbo` (shared memory), `vmm`, `usm_system_support` |
| `optimize_feature` | Device-specific optimizations | `reorder` (Intel GPU reordering optimization flag) |

Title: SYCLDeviceDiscoverySequence
```mermaid
sequenceDiagram
    participant APP as Application
    participant INIT as ggml_sycl_init
    participant MGR as dpct::dev_mgr
    participant DEV as sycl::device
    
    APP->>INIT: "Initialize SYCL backend"
    INIT->>MGR: "instance().device_count()"
    MGR-->>INIT: "device_count"
    
    loop For each device index i
        INIT->>MGR: "get_device(i)"
        MGR-->>DEV: "sycl::device reference"
        INIT->>DEV: "dpct::get_device_info()"
        DEV-->>INIT: "prop (compute units, global mem)"
        INIT->>DEV: "has(sycl::aspect::ext_oneapi_virtual_mem)"
        INIT->>INIT: "Clamp VMM granularity to 2 MiB"
        INIT->>DEV: "Check Level Zero backend"
    end
    
    INIT-->>APP: "Return ggml_sycl_device_info"
```

Sources: [ggml/src/ggml-sycl/ggml-sycl.cpp:115-185]()

### Device Selection and Context

Device selection is managed through `ggml_sycl_set_device()` [ggml/src/ggml-sycl/common.hpp:189-207] and backend contexts. Global configuration flags such as `g_ggml_sycl_enable_dnn`, `g_ggml_sycl_fa_onednn`, `g_ggml_sycl_enable_mkl_fa`, `g_ggml_sycl_enable_vmm`, and `g_ggml_sycl_enable_esimd` control runtime optimizations [ggml/src/ggml-sycl/ggml-sycl.cpp:92-113].

Sources: [ggml/src/ggml-sycl/ggml-sycl.cpp:92-113](), [ggml/src/ggml-sycl/common.hpp:189-207]()

## Memory Management

### Buffer Types and Allocation

The SYCL backend manages device memory allocations via SYCL USM (`sycl::malloc_device`) and optional Level Zero loader APIs (`ze_api.h`) to bypass DMA-buf/TTM system RAM staging during multi-GPU inference [ggml/src/ggml-sycl/CMakeLists.txt:109-123].

**Buffer Operations & Lifecycle:**
- `ggml_backend_sycl_buffer_type_alloc_buffer`: Allocates device memory [ggml/src/ggml-sycl/ggml-sycl.cpp:317-344].
- `ggml_backend_sycl_buffer_init_tensor`: Initializes tensor extras and quantization alignment [ggml/src/ggml-sycl/ggml-sycl.cpp:370-405].
- `ggml_backend_sycl_buffer_set_tensor` / `get_tensor`: Transfers data between host and device queues [ggml/src/ggml-sycl/ggml-sycl.cpp:407-433].

Sources: [ggml/src/ggml-sycl/ggml-sycl.cpp:317-433](), [ggml/src/ggml-sycl/CMakeLists.txt:109-123]()

## Operation Execution & Per-Op Source Files

The SYCL backend organizes operation implementations across dedicated source and header files included via `ggml/src/ggml-sycl/backend.hpp` [ggml/src/ggml-sycl/backend.hpp:1-53]:

| Module / File Path | Role and Operations |
|--------------------|---------------------|
| `element_wise.cpp` / `element_wise.hpp` | Unary/binary element-wise ops (`op_gelu`, `op_silu`, `op_tanh`, `op_relu`, `op_sigmoid`, `op_exp`, etc.) supporting `sycl::ext::oneapi::bfloat16` and float types [ggml/src/ggml-sycl/element_wise.cpp:52-202] |
| `mmvq.cpp` / `mmvq.hpp` | Matrix-vector multiplication for quantized weights (`mul_mat_vec_q_reorder`, `mul_mat_vec_q_reorder_ncols` with fused GLU epilogues) [ggml/src/ggml-sycl/mmvq.cpp:27-129] |
| `dmmv.cpp` | Dequantization and matrix-vector product kernels with ESIMD optimizations (`GGML_SYCL_DMMV_HAS_ESIMD`) [ggml/src/ggml-sycl/dmmv.cpp:1-44] |
| `vecdotq.hpp` | Quantized vector dot product routines (`vec_dot_q2_K_q8_1_impl_mmvq`, `get_int_from_table_16`) [ggml/src/ggml-sycl/vecdotq.hpp:1-210] |
| `dequantize.hpp` | Inline dequantization helpers for Q2_0, Q4_0, Q4_1, Q4_K, Q6_K (`dequantize_q4_0`, `dequantize_q4_K`, etc.) [ggml/src/ggml-sycl/dequantize.hpp:28-210] |
| `norm.cpp` / `norm.hpp` | Normalization routines (`norm_f32`, `group_norm_f32`, `rms_norm_f32`) with warp and block reductions [ggml/src/ggml-sycl/norm.cpp:5-155] |
| `convert.cpp` / `convert.hpp` | Tensor conversion and dequantization block dispatch (`dequantize_block_sycl`, `dequantize_row_q2_K_sycl`) [ggml/src/ggml-sycl/convert.cpp:1-90] |

Title: SYCLOperationExecutionFlow
```mermaid
graph TB
    DISPATCH["ggml_backend_sycl_context Dispatch"] --> MOD_SELECT{"Select Module"}
    
    MOD_SELECT -->|Element-wise| Elem["ggml_sycl_gelu / ggml_sycl_silu"]
    MOD_SELECT -->|Quantized MatVec| MMVQ["mul_mat_vec_q_reorder"]
    MOD_SELECT -->|Normalization| Norm["rms_norm_f32"]
    MOD_SELECT -->|Dequantization| Deq["dequantize_block_sycl"]
    
    Elem --> PAR_FOR["stream->parallel_for"]
    MMVQ --> PAR_FOR
    Norm --> PAR_FOR
    Deq --> PAR_FOR
    
    PAR_FOR --> GPU["Intel GPU Execution"]
```

Sources: [ggml/src/ggml-sycl/backend.hpp:1-52](), [ggml/src/ggml-sycl/element_wise.cpp:52-202](), [ggml/src/ggml-sycl/mmvq.cpp:27-129](), [ggml/src/ggml-sycl/norm.cpp:5-155](), [ggml/src/ggml-sycl/dequantize.hpp:28-210]()

### Quantized Matrix-Vector Multiplication & Fusion (`mmvq.cpp`)

The matrix-vector multiplication module (`mmvq.cpp`) implements optimized multi-column kernels (`mul_mat_vec_q_reorder_ncols`) that support fused GLU epilogues (`has_fusion`, `vgate`) [ggml/src/ggml-sycl/mmvq.cpp:80-114]. A row-pairing threshold (`Q4_K_MMVQ_ROW_PAIR_MIN_NROWS = 6272`) determines whether subgroups process one or two output rows concurrently to balance activation load reuse and workgroup parallelism [ggml/src/ggml-sycl/mmvq.cpp:25-26].

Sources: [ggml/src/ggml-sycl/mmvq.cpp:1-129]()

## oneDNN and Flash Attention Integration

The SYCL backend integrates Intel oneDNN (`DNNL::dnnl`) and oneMKL for accelerated GEMM and Flash Attention operations when enabled via CMake (`GGML_SYCL_DNN`) [ggml/src/ggml-sycl/CMakeLists.txt:125-159].

- **Flash Attention Source Generation**: Tile and vector Flash Attention kernels are instantiated via template sources located in `ggml/src/ggml-sycl/template-instances/fattn-tile*.cpp` and `fattn-vec*.cpp` [ggml/src/ggml-sycl/CMakeLists.txt:28-31].
- **oneDNN Interoperability**: `ggml_backend_sycl_context` builds interop engines and streams via `dnnl::sycl_interop::make_engine()` and `dnnl::sycl_interop::make_stream()` [ggml/src/ggml-sycl/common.hpp:40-43].

Sources: [ggml/src/ggml-sycl/CMakeLists.txt:28-31](), [ggml/src/ggml-sycl/common.hpp:40-43]()

## Configuration and Optimization

### Environment Variables & Runtime Flags

The SYCL backend exposes several global configuration variables defined in `ggml-sycl.cpp` [ggml/src/ggml-sycl/ggml-sycl.cpp:92-113]:

| Global Variable | Default | Purpose |
|-----------------|---------|---------|
| `g_ggml_sycl_debug` | 0 | Enable SYCL debug logging |
| `g_ggml_sycl_enable_optimize` | 1 | Enable reordering and tensor optimizations |
| `g_ggml_sycl_enable_dnn` | 1 | Enable oneDNN integration |
| `g_ggml_sycl_fa_onednn` | 1 | Enable oneDNN backend for Flash Attention |
| `g_ggml_sycl_enable_mkl_fa` | 1 | Enable oneMKL Flash Attention acceleration |
| `g_ggml_sycl_enable_vmm` | 1 | Enable Virtual Memory Management |
| `g_ggml_sycl_enable_esimd` | 1 | Enable ESIMD vector extensions |

Sources: [ggml/src/ggml-sycl/ggml-sycl.cpp:92-113]()

---

# Page: CANN Backend

# CANN Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ggml/include/ggml-cann.h](ggml/include/ggml-cann.h)
- [ggml/src/ggml-cann/CMakeLists.txt](ggml/src/ggml-cann/CMakeLists.txt)
- [ggml/src/ggml-cann/acl_tensor.cpp](ggml/src/ggml-cann/acl_tensor.cpp)
- [ggml/src/ggml-cann/acl_tensor.h](ggml/src/ggml-cann/acl_tensor.h)
- [ggml/src/ggml-cann/aclnn_ops.cpp](ggml/src/ggml-cann/aclnn_ops.cpp)
- [ggml/src/ggml-cann/aclnn_ops.h](ggml/src/ggml-cann/aclnn_ops.h)
- [ggml/src/ggml-cann/common.h](ggml/src/ggml-cann/common.h)
- [ggml/src/ggml-cann/ggml-cann.cpp](ggml/src/ggml-cann/ggml-cann.cpp)

</details>



The CANN (Compute Architecture for Neural Networks) backend provides hardware acceleration support for Huawei Ascend NPUs within the GGML framework. This backend implements the GGML backend interface using Huawei's ACL (Ascend Computing Language) and ACLNN (ACL Neural Network) APIs to execute tensor operations on Ascend devices, featuring optimized memory pools, NZ weight layouts, and ACL graph execution mode.

For information about other GPU backends, see [Vulkan Backend](#2.4.1), [CUDA Backend](#2.4.2), [Metal Backend](#2.4.3), [SYCL Backend](#2.4.4), and [OpenCL Backend](#2.4.6). For CPU optimizations, see [CPU Optimizations](#2.4.7).

## Architecture Overview

The CANN backend integrates into GGML's backend system as a hardware acceleration provider for Ascend NPUs. It translates GGML operations into ACLNN API calls and manages device memory through specialized memory pools.

Title: "CANN Backend Integration Architecture"
```mermaid
graph TB
    subgraph "GGML Core Layer"
        GGMLOps["GGMLOperations<br/>(ggml_tensor, ggml_op)"]
        BackendInterface["BackendInterface<br/>(ggml_backend)"]
    end
    
    subgraph "CANN Backend Implementation"
        CANNBackend["ggml_backend_cann<br/>[ggml-cann.cpp:2297-2463]"]
        CANNContext["ggml_backend_cann_context<br/>[common.h:549-640]"]
        CANNBuffer["ggml_backend_cann_buffer<br/>[ggml-cann.cpp:784-1073]"]
    end
    
    subgraph "Memory Management"
        PoolInterface["ggml_cann_pool<br/>[common.h:112-137]"]
        PoolBuf["ggml_cann_pool_buf<br/>[ggml-cann.cpp:398-592]"]
        PoolPrio["ggml_cann_pool_buf_prio<br/>[ggml-cann.cpp:200-391]"]
        PoolVMM["ggml_cann_pool_vmm<br/>[ggml-cann.cpp:600-756]"]
    end
    
    subgraph "Operation Execution"
        ACLNNOps["ACLNNOperations<br/>[aclnn_ops.cpp/h]"]
        TensorUtils["ACL金具TensorUtils<br/>[acl_tensor.cpp/h]"]
    end
    
    subgraph "Huawei Ascend Runtime"
        ACL["ACLRuntime<br/>(aclrt*)"]
        ACLNN["ACLNNLibrary<br/>(aclnn*)"]
    end
    
    GGMLOps --> BackendInterface
    BackendInterface --> CANNBackend
    CANNBackend --> CANNContext
    CANNBackend --> CANNBuffer
    
    CANNContext --> PoolInterface
    PoolInterface --> PoolBuf
    PoolInterface --> PoolPrio
    PoolInterface --> PoolVMM
    
    CANNContext --> ACLNNOps
    ACLNNOps --> TensorUtils
    TensorUtils --> ACLNN
    
    PoolBuf --> ACL
    PoolPrio --> ACL
    PoolVMM --> ACL
    ACLNNOps --> ACLNN
```

Sources: [ggml/src/ggml-cann/ggml-cann.cpp:2297-2463](), [ggml/src/ggml-cann/common.h:112-137](), [ggml/src/ggml-cann/aclnn_ops.h]()

## Device Management

The CANN backend manages Ascend NPU devices through the `ggml_cann_device_info` structure and device-scoped operations [ggml/src/ggml-cann/common.h:81-99]().

### Device Information Structure

| Component | Type | Description |
|-----------|------|-------------|
| `device_count` | `int32_t` | Number of available Ascend devices |
| `devices[]` | `cann_device_info[GGML_CANN_MAX_DEVICES]` | Per-device information array |
| `vmm` | `bool` | Virtual memory management support |
| `vmm_granularity` | `size_t` | Allocation granularity for VMM |
| `total_vram` | `size_t` | Total device memory available |

Sources: [ggml/src/ggml-cann/common.h:81-99](), [ggml/src/ggml-cann/ggml-cann.cpp:147-178]()

### Device Selection and Context

The backend maintains thread-local device state (`g_current_cann_device`) to support multi-device execution and avoid redundant context switching [ggml/src/ggml-cann/ggml-cann.cpp:74-97]().

Title: "Device Selection Flow"
```mermaid
graph LR
    ThreadLocal["g_current_cann_device<br/>[ggml-cann.cpp:74]"]
    SetDevice["ggml_cann_set_device()<br/>[ggml-cann.cpp:81-97]"]
    ACLRTSet["aclrtSetDevice()"]
    
    SetDevice --> ThreadLocal
    SetDevice --> ACLRTSet
```

The `ggml_backend_cann_context` structure manages per-device resources including streams, memory pools, and execution state [ggml/src/ggml-cann/common.h:549-640]().

Sources: [ggml/src/ggml-cann/ggml-cann.cpp:74-97](), [ggml/src/ggml-cann/common.h:549-640]()

## Memory Management

The CANN backend implements three memory pool strategies, selected based on device capabilities and environment configuration via `ggml_cann_pool` [ggml/src/ggml-cann/common.h:112-137]().

Title: "Memory Pool Selection Logic"
```mermaid
graph TD
    Start["new_pool_for_device()<br/>[ggml-cann.cpp:766-781]"]
    CheckEnv{"GGML_CANN_MEM_POOL<br/>== 'prio'?"}
    CheckVMM{"VMM supported<br/>AND env != 'leg'?"}
    
    UsePrio["ggml_cann_pool_buf_prio<br/>[ggml-cann.cpp:200-391]"]
    UseVMM["ggml_cann_pool_vmm<br/>[ggml-cann.cpp:600-756]"]
    UseLegacy["ggml_cann_pool_buf<br/>[ggml-cann.cpp:398-592]"]
    
    Start --> CheckEnv
    CheckEnv -->|Yes| UsePrio
    CheckEnv -->|No| CheckVMM
    CheckVMM -->|Yes| UseVMM
    CheckVMM -->|No| UseLegacy
```

Sources: [ggml/src/ggml-cann/ggml-cann.cpp:766-781](), [ggml/src/ggml-cann/common.h:112-137]()

### Segment Buffer Pool (`ggml_cann_pool_buf`)

The segment buffer pool maintains a fixed-size array of pre-allocated buffers with reuse logic [ggml/src/ggml-cann/ggml-cann.cpp:398-592]().

| Parameter | Value | Description |
|-----------|-------|-------------|
| `MAX_BUFFERS` | 256 | Maximum number of buffer slots |
| `alignment` | 128 bytes | Buffer alignment requirement |
| `max_reuse_margin` | 4 MB | Maximum size difference for reuse |
| `min_free_margin` | 1 MB | Minimum size for cleanup eligibility |

Sources: [ggml/src/ggml-cann/ggml-cann.cpp:398-592]()

### Priority Queue Buffer Pool (`ggml_cann_pool_buf_prio`)

This pool uses a priority queue to efficiently manage buffer reuse based on size, implementing the `ggml_cann_pool` interface [ggml/src/ggml-cann/common.h:112-137]().

Title: "Priority Pool Structure"
```mermaid
graph LR
    subgraph "PoolState"
        BufferPool["buffer_pool<br/>unordered_map&lt;void*, size_t&gt;"]
        FreeBuffers["free_buffers<br/>priority_queue"]
    end
    
    Alloc["alloc(size)<br/>[ggml-cann.cpp:248]"]
    Free["free(ptr)<br/>[ggml-cann.cpp:333]"]
    
    Alloc --> FreeBuffers
    Free --> FreeBuffers
```

Sources: [ggml/src/ggml-cann/ggml-cann.cpp:200-391](), [ggml/src/ggml-cann/common.h:112-137]()

### Virtual Memory Management Pool (`ggml_cann_pool_vmm`)

When supported by the device, the VMM pool uses virtual memory addressing for efficient address space management [ggml/src/ggml-cann/ggml-cann.cpp:600-756]().

Title: "VMM Pool Architecture"
```mermaid
graph TB
    VirtualSpace["VirtualAddressSpace<br/>(max_size = total_vram)<br/>[ggml-cann.cpp:604]"]
    PhysicalMem["PhysicalMemoryHandles<br/>vector&lt;aclrtDrvMemHandle&gt;<br/>[ggml-cann.cpp:634]"]
    
    ReserveAddr["aclrtReserveMemAddress()<br/>[ggml-cann.cpp:707]"]
    MallocPhys["aclrtMallocPhysical()<br/>[ggml-cann.cpp:703]"]
    MapMem["aclrtMapMem()<br/>[ggml-cann.cpp:711]"]
    
    VirtualSpace --> ReserveAddr
    PhysicalMem --> MallocPhys
    
    ReserveAddr --> VirtualSpace
    MallocPhys --> PhysicalMem
```

Sources: [ggml/src/ggml-cann/ggml-cann.cpp:600-756]()

## Tensor Representation & NZ Weight Layouts

The CANN backend uses ACL tensors (`aclTensor`) wrapped via RAII (`acl_tensor_ptr`) to represent GGML tensors [ggml/src/ggml-cann/acl_tensor.h:48-56]().

Title: "Type Mapping Architecture"
```mermaid
graph LR
    subgraph "GGMLTypes"
        F32["GGML_TYPE_F32"]
        F16["GGML_TYPE_F16"]
        BF16["GGML_TYPE_BF16"]
        Q4_0["GGML_TYPE_Q4_0"]
        Q8_0["GGML_TYPE_Q8_0"]
        I32["GGML_TYPE_I32"]
    end
    
    subgraph "ACLTypes"
        ACL_F32["ACL_FLOAT"]
        ACL_F16["ACL_FLOAT16"]
        ACL_BF16["ACL_BF16"]
        ACL_I4["ACL_INT4"]
        ACL_I8["ACL_INT8"]
        ACL_I32["ACL_INT32"]
    end
    
    TypeMap["ggml_cann_type_mapping()<br/>[acl_tensor.cpp:28-51]"]
    
    F32 --> TypeMap
    F16 --> TypeMap
    BF16 --> TypeMap
    Q4_0 --> TypeMap
    Q8_0 --> TypeMap
    I32 --> TypeMap
    
    TypeMap --> ACL_F32
    TypeMap --> ACL_F16
    TypeMap --> ACL_BF16
    TypeMap --> ACL_I4
    TypeMap --> ACL_I8
    TypeMap --> ACL_I32
```

Sources: [ggml/src/ggml-cann/acl_tensor.cpp:28-51](), [ggml/src/ggml-cann/acl_tensor.h:48-56]()

### Tensor Creation and Weight Layouts (NZ Format)

The `ggml_cann_create_tensor()` function converts GGML tensors to ACL tensors, handling dimension reversal and stride calculation [ggml/src/ggml-cann/acl_tensor.cpp:53-93]():
1. Extract dimensions (`ne`) and strides (`nb`) [ggml/src/ggml-cann/acl_tensor.cpp:64-68]().
2. Convert strides from bytes to elements [ggml/src/ggml-cann/acl_tensor.cpp:67]().
3. Reverse dimension and stride arrays to match ACL's expected ordering [ggml/src/ggml-cann/acl_tensor.cpp:86-87]().
4. Create `aclTensor` via `aclCreateTensor()` [ggml/src/ggml-cann/acl_tensor.cpp:89]().

For high-performance matrix multiplication on Ascend NPUs, weights are repacked into specialized blocked formats such as **NZ weight layouts** using `aclnnTransMatMulWeight` [ggml/src/ggml-cann/ggml-cann.cpp:32](). This layout optimizes memory access patterns for the DaVinci matrix multiplication units (Cube units).

Sources: [ggml/src/ggml-cann/acl_tensor.cpp:53-93](), [ggml/src/ggml-cann/ggml-cann.cpp:32]()

## Quantization Support

The CANN backend supports Q4_0 and Q8_0 quantization formats with specific transformation functions [ggml/src/ggml-cann/ggml-cann.cpp:863-1029]().

Title: "Quantization Transformation Pipeline"
```mermaid
graph LR
    subgraph "Q4Format"
        GGML_Q4_0["GGML block_q4_0"]
        CANN_Q4_0["CANNFormat (INT4)"]
    end
    
    subgraph "Q8Format"
        GGML_Q8_0["GGML block_q8_0"]
        CANN_Q8_0["CANNFormat (INT8)"]
    end
    
    Transform["ggml_backend_cann_transform()<br/>[ggml-cann.cpp:1018-1029]"]
    
    Q4Transform["ggml_backend_cann_transform_q4_0()<br/>[ggml-cann.cpp:863-895]"]
    Q8Transform["ggml_backend_cann_transform_q8_0()<br/>[ggml-cann.cpp:957-973]"]
    
    GGML_Q4_0 --> Transform
    Transform --> Q4Transform
    Q4Transform --> CANN_Q4_0
    
    GGML_Q8_0 --> Transform
    Transform --> Q8Transform
    Q8Transform --> CANN_Q8_0
```

Sources: [ggml/src/ggml-cann/ggml-cann.cpp:863-1029]()

## Operation Execution

The CANN backend implements GGML operations using the ACLNN API [ggml/src/ggml-cann/aclnn_ops.cpp:29-88](). Operations are dispatched through `ggml_backend_cann_graph_compute()` [ggml/src/ggml-cann/ggml-cann.cpp:1985-2290]().

Title: "Operation Dispatch Flow"
```mermaid
graph TD
    GraphCompute["ggml_backend_cann_graph_compute()<br/>[ggml-cann.cpp:1985-2290]"]
    OpSwitch{"OperationType"}
    
    MatMul["ggml_cann_mul_mat()<br/>[aclnn_ops.cpp:1547-1913]"]
    RMSNorm["ggml_cann_rms_norm()<br/>[aclnn_ops.cpp:1150-1236]"]
    Softmax["ggml_cann_softmax()<br/>[aclnn_ops.cpp:1251-1325]"]
    
    GraphCompute --> OpSwitch
    OpSwitch -->|"GGML_OP_MUL_MAT"| MatMul
    OpSwitch -->|"GGML_OP_RMS_NORM"| RMSNorm
    OpSwitch -->|"GGML_OP_SOFT_MAX"| Softmax
```

Sources: [ggml/src/ggml-cann/ggml-cann.cpp:1985-2290](), [ggml/src/ggml-cann/aclnn_ops.cpp:29-88]()

### Matrix Multiplication

Matrix multiplication supports multiple data types and quantization formats, utilizing `aclnnMatmul` or `aclnnWeightQuantBatchMatmulV2` [ggml/src/ggml-cann/aclnn_ops.cpp:1547-1913]().

| Input Type | Weight Type | Operation | Source |
|------------|-------------|-----------|--------|
| F32/F16 | F32/F16 | `aclnnMatmul()` | [ggml/src/ggml-cann/aclnn_ops.cpp:1816-1854]() |
| F32/F16 | Q8_0 | `aclnnWeightQuantBatchMatmulV2()` | [ggml/src/ggml-cann/aclnn_ops.cpp:1765-1813]() |

Sources: [ggml/src/ggml-cann/aclnn_ops.cpp:1547-1913]()

## Graph Execution Mode

When compiled with `USE_ACL_GRAPH`, the backend supports graph-based execution. ACL graph mode allows recording execution graphs and replaying them with low host overhead, bypassing per-node dispatch bottlenecks on Ascend NPUs [ggml/src/ggml-cann/CMakeLists.txt:34-40]().

Title: "ACL Graph Execution Architecture"
```mermaid
graph TB
    subgraph "GraphCompilation"
        CGRaph["ggml_cgraph"]
        Properties["ggml_graph_node_properties<br/>[common.h:218-286]"]
        CANNGraph["ggml_cann_graph<br/>[common.h:288-371]"]
    end
    
    subgraph "GraphCache"
        LRUCache["ggml_cann_graph_lru_cache<br/>[common.h:380-438]"]
    end
    
    CGRaph --> Properties
    Properties --> CANNGraph
    CANNGraph --> LRUCache
```

Sources: [ggml/src/ggml-cann/common.h:217-438](), [ggml/src/ggml-cann/CMakeLists.txt:34-40]()

## Build Configuration

The CANN backend requires Huawei's CANN toolkit and supports automatic SoC type detection via `npu-smi` [ggml/src/ggml-cann/CMakeLists.txt:1-40]().

Title: "Build System Architecture"
```mermaid
graph TB
    CMakeLists["CMakeLists.txt<br/>[CMakeLists.txt:1-90]"]
    DetectSOC["detect_ascend_soc_type()<br/>[CMakeLists.txt:8-19]"]
    NPUSmi["npu-smi info"]
    
    Backend["ggml-cann library"]
    
    CMakeLists --> DetectSOC
    DetectSOC --> NPUSmi
    NPUSmi --> Backend
```

Sources: [ggml/src/ggml-cann/CMakeLists.txt:1-89]()

---

# Page: OpenCL Backend

# OpenCL Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ggml/src/ggml-opencl/CMakeLists.txt](ggml/src/ggml-opencl/CMakeLists.txt)
- [ggml/src/ggml-opencl/fa_tune.h](ggml/src/ggml-opencl/fa_tune.h)
- [ggml/src/ggml-opencl/ggml-opencl.cpp](ggml/src/ggml-opencl/ggml-opencl.cpp)
- [ggml/src/ggml-opencl/kernels/add_id.cl](ggml/src/ggml-opencl/kernels/add_id.cl)
- [ggml/src/ggml-opencl/kernels/clamp.cl](ggml/src/ggml-opencl/kernels/clamp.cl)
- [ggml/src/ggml-opencl/kernels/concat.cl](ggml/src/ggml-opencl/kernels/concat.cl)
- [ggml/src/ggml-opencl/kernels/cpy.cl](ggml/src/ggml-opencl/kernels/cpy.cl)
- [ggml/src/ggml-opencl/kernels/cvt.cl](ggml/src/ggml-opencl/kernels/cvt.cl)
- [ggml/src/ggml-opencl/kernels/diag_mask_inf.cl](ggml/src/ggml-opencl/kernels/diag_mask_inf.cl)
- [ggml/src/ggml-opencl/kernels/flash_attn_f16.cl](ggml/src/ggml-opencl/kernels/flash_attn_f16.cl)
- [ggml/src/ggml-opencl/kernels/flash_attn_f32.cl](ggml/src/ggml-opencl/kernels/flash_attn_f32.cl)
- [ggml/src/ggml-opencl/kernels/flash_attn_f32_f16.cl](ggml/src/ggml-opencl/kernels/flash_attn_f32_f16.cl)
- [ggml/src/ggml-opencl/kernels/flash_attn_f32_q4_0.cl](ggml/src/ggml-opencl/kernels/flash_attn_f32_q4_0.cl)
- [ggml/src/ggml-opencl/kernels/flash_attn_f32_q8_0.cl](ggml/src/ggml-opencl/kernels/flash_attn_f32_q8_0.cl)
- [ggml/src/ggml-opencl/kernels/flash_attn_pre_f16.cl](ggml/src/ggml-opencl/kernels/flash_attn_pre_f16.cl)
- [ggml/src/ggml-opencl/kernels/flash_attn_repack.cl](ggml/src/ggml-opencl/kernels/flash_attn_repack.cl)
- [ggml/src/ggml-opencl/kernels/gelu.cl](ggml/src/ggml-opencl/kernels/gelu.cl)
- [ggml/src/ggml-opencl/kernels/gemm_noshuffle_q4_1_f32.cl](ggml/src/ggml-opencl/kernels/gemm_noshuffle_q4_1_f32.cl)
- [ggml/src/ggml-opencl/kernels/gemv_noshuffle_q4_0_f32_32b_trans.cl](ggml/src/ggml-opencl/kernels/gemv_noshuffle_q4_0_f32_32b_trans.cl)
- [ggml/src/ggml-opencl/kernels/gemv_noshuffle_q4_k_f32_32b_trans.cl](ggml/src/ggml-opencl/kernels/gemv_noshuffle_q4_k_f32_32b_trans.cl)
- [ggml/src/ggml-opencl/kernels/gemv_noshuffle_q5_k_f32.cl](ggml/src/ggml-opencl/kernels/gemv_noshuffle_q5_k_f32.cl)
- [ggml/src/ggml-opencl/kernels/gemv_noshuffle_q5_k_f32_32b_trans.cl](ggml/src/ggml-opencl/kernels/gemv_noshuffle_q5_k_f32_32b_trans.cl)
- [ggml/src/ggml-opencl/kernels/gemv_noshuffle_q6_k_f32_32b_trans.cl](ggml/src/ggml-opencl/kernels/gemv_noshuffle_q6_k_f32_32b_trans.cl)
- [ggml/src/ggml-opencl/kernels/get_rows.cl](ggml/src/ggml-opencl/kernels/get_rows.cl)
- [ggml/src/ggml-opencl/kernels/glu.cl](ggml/src/ggml-opencl/kernels/glu.cl)
- [ggml/src/ggml-opencl/kernels/mul_mm_f16_f32_l4_lm.cl](ggml/src/ggml-opencl/kernels/mul_mm_f16_f32_l4_lm.cl)
- [ggml/src/ggml-opencl/kernels/mul_mm_f32_f32_l4_lm.cl](ggml/src/ggml-opencl/kernels/mul_mm_f32_f32_l4_lm.cl)
- [ggml/src/ggml-opencl/kernels/mul_mm_q8_0_f32_l4_lm.cl](ggml/src/ggml-opencl/kernels/mul_mm_q8_0_f32_l4_lm.cl)
- [ggml/src/ggml-opencl/kernels/mul_mv_f16_f32_l4.cl](ggml/src/ggml-opencl/kernels/mul_mv_f16_f32_l4.cl)
- [ggml/src/ggml-opencl/kernels/mul_mv_id_mxfp4_f32.cl](ggml/src/ggml-opencl/kernels/mul_mv_id_mxfp4_f32.cl)
- [ggml/src/ggml-opencl/kernels/mul_mv_mxfp4_f32.cl](ggml/src/ggml-opencl/kernels/mul_mv_mxfp4_f32.cl)
- [ggml/src/ggml-opencl/kernels/mul_mv_q6_k_f32.cl](ggml/src/ggml-opencl/kernels/mul_mv_q6_k_f32.cl)
- [ggml/src/ggml-opencl/kernels/mul_mv_q6_k_f32_flat.cl](ggml/src/ggml-opencl/kernels/mul_mv_q6_k_f32_flat.cl)
- [ggml/src/ggml-opencl/kernels/pad.cl](ggml/src/ggml-opencl/kernels/pad.cl)
- [ggml/src/ggml-opencl/kernels/repeat.cl](ggml/src/ggml-opencl/kernels/repeat.cl)
- [ggml/src/ggml-opencl/kernels/scale.cl](ggml/src/ggml-opencl/kernels/scale.cl)
- [ggml/src/ggml-opencl/kernels/set_rows.cl](ggml/src/ggml-opencl/kernels/set_rows.cl)
- [ggml/src/ggml-opencl/kernels/tanh.cl](ggml/src/ggml-opencl/kernels/tanh.cl)
- [ggml/src/ggml-opencl/kernels/transpose.cl](ggml/src/ggml-opencl/kernels/transpose.cl)
- [ggml/src/ggml-opencl/kernels/unary_ext.cl](ggml/src/ggml-opencl/kernels/unary_ext.cl)
- [ggml/src/ggml-opencl/kernels/upscale.cl](ggml/src/ggml-opencl/kernels/upscale.cl)

</details>



## Purpose and Scope

The OpenCL backend provides hardware acceleration for GGML tensor operations on GPUs and other compute devices that support OpenCL. It targets multi-vendor GPU compatibility, including AMD, Intel, ARM Mali, and Qualcomm Adreno GPUs. The backend compiles and executes OpenCL C kernels at runtime to accelerate matrix multiplications, element-wise operations, normalization, attention operations, and Mixture of Experts (MoE) layers.

For other GPU backends with vendor-specific optimizations, see [CUDA Backend]() for NVIDIA GPUs, [Vulkan Backend]() for cross-platform GPU support, [Metal Backend]() for Apple Silicon, and [SYCL Backend]() for Intel GPUs.

Sources: [ggml/src/ggml-opencl/ggml-opencl.cpp:10-75]()

## Backend Architecture

The OpenCL backend integrates into the GGML backend registry system as a dynamically loadable compute backend. It provides a device-agnostic interface that dispatches operations to OpenCL compute units while supporting vendor-specific optimizations, particularly for Qualcomm Adreno and Intel GPUs.

```mermaid
graph TB
    subgraph "GGML Backend System"
        SCHED["ggml_backend_sched<br/>Operation Scheduler"]
        REG["Backend Registry"]
    end
    
    subgraph "OpenCL Backend [ggml-opencl.cpp]"
        DEV_CTX["ggml_backend_opencl_device_context<br/>Device Management"]
        BACK_CTX["ggml_backend_opencl_context<br/>Runtime Context"]
        
        subgraph "Kernel Management"
            LOAD["load_cl_kernels()<br/>Kernel Loading"]
            CACHE["cl-program-cache.cpp<br/>Binary Compilation Caching"]
            BUILD["build_program_from_source()<br/>Program Compilation"]
            PROGRAMS["cl_program handles"]
            KERNELS["cl_kernel handles"]
        end
        
        subgraph "Operation Dispatch"
            COMPUTE["ggml_cl_compute_forward()<br/>Main Dispatcher"]
            NOSHUFFLE["Noshuffle Quantized GEMV/GEMM"]
            MOE["MoE Kernels & Routing"]
            ATTN["Flash Attention Kernels"]
            NORM["Normalization & Activations"]
        end
        
        subgraph "Device Detection"
            GPU_FAM["GPU_FAMILY Detection<br/>ADRENO/INTEL/UNKNOWN"]
            ADRENO_GEN["ADRENO_GPU_GEN<br/>A7X/A8X/X1E"]
            COMPILER_VER["Compiler Version<br/>E031/DX"]
        end
    end
    
    subgraph "OpenCL Runtime"
        CL_CTX["cl_context"]
        CL_QUEUE["cl_command_queue"]
        CL_DEV["cl_device_id"]
        CL_PLAT["cl_platform_id"]
    end
    
    subgraph "Profiling [GGML_OPENCL_PROFILING]"
        PROF_INFO["ProfilingInfo Vector"]
        CSV_OUT["cl_profiling.csv"]
        JSON_OUT["cl_trace.json"]
    end
    
    SCHED --> REG
    REG --> DEV_CTX
    DEV_CTX --> BACK_CTX
    BACK_CTX --> COMPUTE
    
    BACK_CTX --> LOAD
    LOAD --> CACHE
    CACHE --> BUILD
    BUILD --> PROGRAMS
    PROGRAMS --> KERNELS
    
    COMPUTE --> NOSHUFFLE
    COMPUTE --> MOE
    COMPUTE --> ATTN
    COMPUTE --> NORM
    
    BACK_CTX --> GPU_FAM
    GPU_FAM --> ADRENO_GEN
    GPU_FAM --> COMPILER_VER
    
    BACK_CTX --> CL_CTX
    BACK_CTX --> CL_QUEUE
    DEV_CTX --> CL_DEV
    DEV_CTX --> CL_PLAT
    
    BACK_CTX --> PROF_INFO
    PROF_INFO -.-> CSV_OUT
    PROF_INFO -.-> JSON_OUT
    
    KERNELS --> CL_QUEUE
```

Sources: [ggml/src/ggml-opencl/ggml-opencl.cpp:331-663](), [ggml/src/ggml-opencl/CMakeLists.txt:1-12]()

## Backend Context and Device Management

The OpenCL backend maintains two primary context structures that manage device state and runtime resources.

### Device Context Structure

```mermaid
graph LR
    subgraph "ggml_backend_opencl_device_context"
        PLATFORM["cl_platform_id platform"]
        DEVICE["cl_device_id device"]
        PNAME["string platform_name"]
        DNAME["string device_name"]
        DTYPE["cl_device_type device_type"]
        DVER["string device_version"]
        BCTX["backend_ctx pointer"]
        BUFTYPE["buffer_type"]
        CONTEXT["cl_context context"]
    end
    
    PLATFORM --> DEVICE
    DEVICE --> CONTEXT
    BCTX --> CONTEXT
```

The device context stores platform and device identification information, including device name for GPU family detection. Each device context links to a backend context that manages the actual OpenCL runtime state.

Sources: [ggml/src/ggml-opencl/ggml-opencl.cpp:333-350]()

### Backend Context Structure

The `ggml_backend_opencl_context` structure maintains the active OpenCL runtime state, compiled programs, and kernel handles:

| Component | Type | Purpose |
|-----------|------|---------|
| `device` | `cl_device_id` | OpenCL device handle [ggml/src/ggml-opencl/ggml-opencl.cpp:355]() |
| `context` | `cl_context` | OpenCL context for the device [ggml/src/ggml-opencl/ggml-opencl.cpp:356]() |
| `queue` | `cl_command_queue` | Command queue for kernel execution [ggml/src/ggml-opencl/ggml-opencl.cpp:357]() |
| `program_*` | `cl_program` | Compiled program objects [ggml/src/ggml-opencl/ggml-opencl.cpp:379-463]() |
| `kernel_*` | `cl_kernel` | Executable kernel objects [ggml/src/ggml-opencl/ggml-opencl.cpp:379-521]() |
| `gpu_family` | `GPU_FAMILY` | Detected GPU family (`ADRENO`/`INTEL`/`UNKNOWN`) [ggml/src/ggml-opencl/ggml-opencl.cpp:359]() |
| `adreno_gen` | `ADRENO_GPU_GEN` | Adreno GPU generation (`A7X`/`A8X`/`X1E`) [ggml/src/ggml-opencl/ggml-opencl.cpp:360]() |
| `fp16_support` | `bool` | Half-precision floating point support [ggml/src/ggml-opencl/ggml-opencl.cpp:365]() |
| `profiling_info` | `vector<ProfilingInfo>` | Performance profiling data [ggml/src/ggml-opencl/ggml-opencl.cpp:611]() |

Sources: [ggml/src/ggml-opencl/ggml-opencl.cpp:353-663]()

### GPU Family and Feature Detection

The backend detects GPU vendor and generation to enable optimizations:

```mermaid
graph TB
    START["Device Detection"]
    
    GET_NAME["Get device_name from<br/>CL_DEVICE_NAME"]
    
    CHECK_ADRENO{"Contains 'Adreno'?"}
    CHECK_INTEL{"Contains 'Intel'?"}
    
    ADRENO_FAM["GPU_FAMILY = ADRENO"]
    INTEL_FAM["GPU_FAMILY = INTEL"]
    UNKNOWN_FAM["GPU_FAMILY = UNKNOWN"]
    
    ADRENO_GEN["get_adreno_gpu_gen()<br/>Check for 730/740/750/830/X1"]
    COMPILER["get_adreno_cl_compiler_version()<br/>Parse E031 or DX version"]
    
    FEATURES["Detect Features:<br/>fp16_support<br/>has_vector_subgroup_broadcast<br/>non_uniform_workgroups"]
    
    START --> GET_NAME
    GET_NAME --> CHECK_ADRENO
    CHECK_ADRENO -->|Yes| ADRENO_FAM
    CHECK_ADRENO -->|No| CHECK_INTEL
    CHECK_INTEL -->|Yes| INTEL_FAM
    CHECK_INTEL -->|No| UNKNOWN_FAM
    
    ADRENO_FAM --> ADRENO_GEN
    ADRENO_GEN --> COMPILER
    
    ADRENO_FAM --> FEATURES
    INTEL_FAM --> FEATURES
    UNKNOWN_FAM --> FEATURES
```

Sources: [ggml/src/ggml-opencl/ggml-opencl.cpp:87-126](), [ggml/src/ggml-opencl/ggml-opencl.cpp:222-264]()

## Kernel Compilation, Loading, and Caching

To mitigate long online compilation times typical of OpenCL drivers, the backend integrates compilation caching (`cl-program-cache.cpp` / `cl-program-cache.h`) alongside embedded source options.

### Kernel Loading and Caching Flow

```mermaid
graph TB
    START["load_cl_kernels()<br/>Backend Initialization"]
    
    CHECK_CACHE["cl_program_cache_load()<br/>Check cached binary"]
    
    CACHE_HIT{"Cache Hit?"}
    
    LOAD_BIN["clCreateProgramWithBinary()"]
    
    COMPILE["clCreateProgramWithSource()<br/>clBuildProgram()"]
    
    STORE_CACHE["cl_program_cache_save()<br/>Store compiled binary"]
    
    CREATE_KERNELS["clCreateKernel()<br/>Extract kernel handles"]
    
    START --> CHECK_CACHE
    CHECK_CACHE --> CACHE_HIT
    CACHE_HIT -->|Yes| LOAD_BIN
    CACHE_HIT -->|No| COMPILE
    COMPILE --> STORE_CACHE
    LOAD_BIN --> CREATE_KERNELS
    STORE_CACHE --> CREATE_KERNELS
```

Sources: [ggml/src/ggml-opencl/ggml-opencl.cpp:16-17](), [ggml/src/ggml-opencl/CMakeLists.txt:6-10]()

## Noshuffle Quantized GEMM and GEMV Kernels

The OpenCL backend implements specialized "noshuffle" quantized matrix multiplication (`gemm_noshuffle_*`) and matrix-vector (`gemv_noshuffle_*`) kernels. Unlike conventional backends that require costly preprocessing or layout transposition (shuffling) of weights at runtime, noshuffle kernels operate directly on standard GGUF block formats (such as `Q4_0`, `Q4_1`, `Q5_0`, `Q5_1`, `Q8_0`, `Q4_K`, `Q5_K`, `Q6_K`, and `IQ4_NL`).

### Key Mechanics of Noshuffle Kernels
- **Subgroup Broadcasts & Dot Products:** They leverage OpenCL subgroup extensions (`cl_khr_subgroups`, `cl_qcom_reqd_sub_group_size`, `cl_khr_integer_dot_product`) to perform warp/wave-level reductions and hardware accelerated `dp4a` dot-products where available [ggml/src/ggml-opencl/kernels/gemv_noshuffle_q4_k_f32.cl:1-8](), [ggml/src/ggml-opencl/kernels/flash_attn_f32_q4_0.cl:2-5]().
- **Split-K Decodes:** For small-M decode GEMVs (e.g., batch size 1 generation), kernels like `kernel_gemv_noshuffle_q8_0_f32_splitk` partition the K-dimension across multiple subgroups and workgroups, resolving under-occupation on high-core-count GPUs [ggml/src/ggml-opencl/kernels/gemv_noshuffle_q8_0_f32.cl:121-140]().

Sources: [ggml/src/ggml-opencl/CMakeLists.txt:135-193](), [ggml/src/ggml-opencl/kernels/gemv_noshuffle_q4_k_f32.cl:1-32]()

## Mixture of Experts (MoE) Kernels

For models featuring Mixture of Experts architectures, the backend provides dedicated MoE routing, sorting, and GEMM/GEMV kernels:
- **Expert Sorting & Reordering:** Kernels like `moe_sort_by_expert`, `moe_reorder_b`, and `moe_reorder_quant_a_q8_1` group activation vectors by target expert to maximize tensor core and arithmetic unit efficiency [ggml/src/ggml-opencl/CMakeLists.txt:134-155]().
- **MoE GEMM/GEMV:** Specialized operations (`gemm_moe_q4_0_f32_ns`, `gemm_moe_q4_0_q8_1_dp4a`, `gemv_moe_q4_0_f32_ns`, `gemm_moe_mxfp4_f32`) execute expert weight computations concurrently or sequentially depending on batch dimensions [ggml/src/ggml-opencl/CMakeLists.txt:120-153]().
- **Combination:** `moe_combine` aggregates expert output tensors weighted by gating routing probabilities [ggml/src/ggml-opencl/CMakeLists.txt:154]().

Sources: [ggml/src/ggml-opencl/CMakeLists.txt:120-155]()

## Flash Attention Implementation

Flash Attention is implemented across multiple precision and quantization combinations (`flash_attn_f32`, `flash_attn_f16`, `flash_attn_f32_f16`, `flash_attn_f32_q4_0`, `flash_attn_f32_q8_0`) to eliminate high global memory round-trips for the $O(N^2)$ attention matrix.

### Flash Attention Data Flow

```mermaid
graph TB
    subgraph "Inputs"
        Q["Query Tensor (Q)"]
        K["Key Tensor (K) [FP16 / Q4_0 / Q8_0]"]
        V["Value Tensor (V)"]
        MASK["Causal / ALiBi Mask"]
    end
    
    subgraph "Workgroup Tile Processing (BLOCK_M x BLOCK_N)"
        LOAD_KV["Load K, V Tiles into __local memory"]
        COMPUTE_QW["Compute Q * K^T dot products<br/>with scaling & softcap"]
        MASK_APPLY["Apply ALiBi slopes & Causal Mask"]
        ONLINE_SOFTMAX["Online Softmax scaling & m_i, l_i updates"]
        ACC_V["Accumulate weighted V into o_acc"]
    end
    
    subgraph "Output"
        DST["Output Tensor (O)"]
    end
    
    Q --> LOAD_KV
    K --> LOAD_KV
    V --> LOAD_KV
    MASK --> MASK_APPLY
    
    LOAD_KV --> COMPUTE_QW
    COMPUTE_QW --> MASK_APPLY
    MASK_APPLY --> ONLINE_SOFTMAX
    ONLINE_SOFTMAX --> ACC_V
    ACC_V --> DST
```

### Key Flash Attention Features
- **Tiled Shared Memory Loading:** Queries, Keys, and Values are loaded into `__local` memory blocks (`l_k`, `l_v`) to reuse data across threads in a workgroup [ggml/src/ggml-opencl/kernels/flash_attn_f32.cl:118-151]().
- **Quantized Key-Value Support:** Flash attention kernels support quantized K/V states (such as `q4_0` and `q8_0`), dequantizing on-the-fly or leveraging integer dot-product instructions (`FA_HAVE_INT_DOT`) to preserve memory bandwidth on mobile GPUs [ggml/src/ggml-opencl/kernels/flash_attn_f32_q4_0.cl:2-77]().
- **ALiBi and Soft-Cap Support:** Built-in calculation of ALiBi slope offsets (`get_alibi_slope`) and logit soft-capping directly inside the attention kernel [ggml/src/ggml-opencl/kernels/flash_attn_f32.cl:33-43]().

Sources: [ggml/src/ggml-opencl/kernels/flash_attn_f32.cl:1-176](), [ggml/src/ggml-opencl/kernels/flash_attn_f16.cl:1-174](), [ggml/src/ggml-opencl/kernels/flash_attn_f32_f16.cl:1-202](), [ggml/src/ggml-opencl/kernels/flash_attn_f32_q4_0.cl:1-181]()

## Adreno and Intel GPU Optimizations

The backend includes specialized code paths and compilation parameters depending on the target GPU family:
- **Qualcomm Adreno:** Utilizes extension pragmas (`cl_qcom_reqd_sub_group_size`, `cl_qcom_subgroup_shuffle`), constant memory loading (`cl_qcom_subgroup_constant_load`), and wave-pair arithmetic optimizations [ggml/src/ggml-opencl/kernels/cvt.cl:13-18](), [ggml/src/ggml-opencl/kernels/gemv_noshuffle_q4_k_f32.cl:4-8]().
- **Intel GPUs:** Utilizes Intel subgroup extensions (`cl_intel_subgroups`, `intel_reqd_sub_group_size`) and 16/32 element subgroup size tuning [ggml/src/ggml-opencl/kernels/cvt.cl:8-12](), [ggml/src/ggml-opencl/kernels/rms_norm.cl:1-20]().

Sources: [ggml/src/ggml-opencl/kernels/cvt.cl:1-19](), [ggml/src/ggml-opencl/kernels/rms_norm.cl:1-20]()

## Profiling and Performance Analysis

When compiled with `GGML_OPENCL_PROFILING` enabled, the backend collects detailed timing information for every kernel execution [ggml/src/ggml-opencl/CMakeLists.txt:14-17]().

### Profiling Metadata
The backend context tracks performance using a `profiling_info` vector [ggml/src/ggml-opencl/ggml-opencl.cpp:611](). It captures:
- **Kernel Name**: The specific OpenCL function executed.
- **Execution Duration**: Time taken on the device.
- **Workgroup Sizes**: Global and local sizes for performance tuning.

Sources: [ggml/src/ggml-opencl/ggml-opencl.cpp:524-624](), [ggml/src/ggml-opencl/CMakeLists.txt:14-17]()

---

# Page: CPU Optimizations

# CPU Optimizations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ggml/src/ggml-cpu/amx/amx.cpp](ggml/src/ggml-cpu/amx/amx.cpp)
- [ggml/src/ggml-cpu/amx/mmq.cpp](ggml/src/ggml-cpu/amx/mmq.cpp)
- [ggml/src/ggml-cpu/arch-fallback.h](ggml/src/ggml-cpu/arch-fallback.h)
- [ggml/src/ggml-cpu/arch/arm/cpu-feats.cpp](ggml/src/ggml-cpu/arch/arm/cpu-feats.cpp)
- [ggml/src/ggml-cpu/arch/arm/repack.cpp](ggml/src/ggml-cpu/arch/arm/repack.cpp)
- [ggml/src/ggml-cpu/arch/loongarch/quants.c](ggml/src/ggml-cpu/arch/loongarch/quants.c)
- [ggml/src/ggml-cpu/arch/powerpc/quants.c](ggml/src/ggml-cpu/arch/powerpc/quants.c)
- [ggml/src/ggml-cpu/arch/riscv/quants.c](ggml/src/ggml-cpu/arch/riscv/quants.c)
- [ggml/src/ggml-cpu/arch/riscv/repack.cpp](ggml/src/ggml-cpu/arch/riscv/repack.cpp)
- [ggml/src/ggml-cpu/arch/s390/quants.c](ggml/src/ggml-cpu/arch/s390/quants.c)
- [ggml/src/ggml-cpu/arch/s390/repack.cpp](ggml/src/ggml-cpu/arch/s390/repack.cpp)
- [ggml/src/ggml-cpu/arch/wasm/quants.c](ggml/src/ggml-cpu/arch/wasm/quants.c)
- [ggml/src/ggml-cpu/arch/x86/repack.cpp](ggml/src/ggml-cpu/arch/x86/repack.cpp)
- [ggml/src/ggml-cpu/binary-ops.cpp](ggml/src/ggml-cpu/binary-ops.cpp)
- [ggml/src/ggml-cpu/binary-ops.h](ggml/src/ggml-cpu/binary-ops.h)
- [ggml/src/ggml-cpu/cmake/FindSMTIME.cmake](ggml/src/ggml-cpu/cmake/FindSMTIME.cmake)
- [ggml/src/ggml-cpu/common.h](ggml/src/ggml-cpu/common.h)
- [ggml/src/ggml-cpu/ggml-cpu-impl.h](ggml/src/ggml-cpu/ggml-cpu-impl.h)
- [ggml/src/ggml-cpu/hbm.cpp](ggml/src/ggml-cpu/hbm.cpp)
- [ggml/src/ggml-cpu/kleidiai/CMakeLists.txt](ggml/src/ggml-cpu/kleidiai/CMakeLists.txt)
- [ggml/src/ggml-cpu/kleidiai/kernels.cpp](ggml/src/ggml-cpu/kleidiai/kernels.cpp)
- [ggml/src/ggml-cpu/kleidiai/kernels.h](ggml/src/ggml-cpu/kleidiai/kernels.h)
- [ggml/src/ggml-cpu/kleidiai/kleidiai.cpp](ggml/src/ggml-cpu/kleidiai/kleidiai.cpp)
- [ggml/src/ggml-cpu/kleidiai/kleidiai.h](ggml/src/ggml-cpu/kleidiai/kleidiai.h)
- [ggml/src/ggml-cpu/repack.cpp](ggml/src/ggml-cpu/repack.cpp)
- [ggml/src/ggml-cpu/repack.h](ggml/src/ggml-cpu/repack.h)
- [ggml/src/ggml-cpu/simd-gemm.h](ggml/src/ggml-cpu/simd-gemm.h)
- [ggml/src/ggml-cpu/simd-mappings.h](ggml/src/ggml-cpu/simd-mappings.h)
- [ggml/src/ggml-cpu/spacemit/ime.cpp](ggml/src/ggml-cpu/spacemit/ime.cpp)
- [ggml/src/ggml-cpu/spacemit/ime.h](ggml/src/ggml-cpu/spacemit/ime.h)
- [ggml/src/ggml-cpu/spacemit/ime1_kernels.cpp](ggml/src/ggml-cpu/spacemit/ime1_kernels.cpp)
- [ggml/src/ggml-cpu/spacemit/ime2_kernels.cpp](ggml/src/ggml-cpu/spacemit/ime2_kernels.cpp)
- [ggml/src/ggml-cpu/spacemit/ime_env.cpp](ggml/src/ggml-cpu/spacemit/ime_env.cpp)
- [ggml/src/ggml-cpu/spacemit/ime_env.h](ggml/src/ggml-cpu/spacemit/ime_env.h)
- [ggml/src/ggml-cpu/spacemit/ime_kernels.h](ggml/src/ggml-cpu/spacemit/ime_kernels.h)
- [ggml/src/ggml-cpu/spacemit/repack.cpp](ggml/src/ggml-cpu/spacemit/repack.cpp)
- [ggml/src/ggml-cpu/vec.cpp](ggml/src/ggml-cpu/vec.cpp)
- [ggml/src/ggml-cpu/vec.h](ggml/src/ggml-cpu/vec.h)
- [ggml/src/ggml-cuda/binbcast.cu](ggml/src/ggml-cuda/binbcast.cu)
- [ggml/src/ggml-cuda/binbcast.cuh](ggml/src/ggml-cuda/binbcast.cuh)
- [ggml/src/ggml-cuda/cross-entropy-loss.cu](ggml/src/ggml-cuda/cross-entropy-loss.cu)
- [ggml/src/ggml-cuda/norm.cu](ggml/src/ggml-cuda/norm.cu)
- [ggml/src/ggml-cuda/norm.cuh](ggml/src/ggml-cuda/norm.cuh)
- [ggml/src/ggml-cuda/out-prod.cu](ggml/src/ggml-cuda/out-prod.cu)
- [ggml/src/ggml-cuda/scale.cu](ggml/src/ggml-cuda/scale.cu)
- [ggml/src/ggml-cuda/softmax.cu](ggml/src/ggml-cuda/softmax.cu)
- [ggml/src/ggml-cuda/unary.cu](ggml/src/ggml-cuda/unary.cu)
- [ggml/src/ggml-cuda/unary.cuh](ggml/src/ggml-cuda/unary.cuh)
- [ggml/src/ggml-feats.h](ggml/src/ggml-feats.h)

</details>



## Purpose and Scope

This page documents the CPU backend (`ggml-cpu`) optimizations in whisper.cpp, covering SIMD instruction set mappings (AVX2, NEON, SVE, RVV, VSX), runtime variant dispatch, weight repacking, the Llamafile SGEMM matrix multiplication engine, Intel AMX, Arm KleidiAI, and SpacemiT IME extensions. CPU optimizations provide high-performance baseline inference across x86, ARM, RISC-V, PowerPC, and other architectures.

For overall backend coordination, see [Backend System](#2.3). For GPU acceleration alternatives, see [Vulkan Backend](#2.4.1), [Metal Backend](#2.4.3), and other accelerator pages.

---

## Runtime Variant Dispatch and Feature Detection

The CPU backend can be built with multiple architecture-specific variants (e.g., AVX2, AVX512, Arm SVE) that are dynamically or statically dispatched at runtime. Feature detection code is compiled as separate object targets without Link Time Optimization (LTO) to ensure that architecture-specific probes do not cause illegal instructions (`SIGILL`) on mismatched hardware.

```mermaid
graph TD
    subgraph "Build System Configuration"
        CMake["ggml/src/ggml-cpu/CMakeLists.txt"] --> FeatsObj["ggml_add_cpu_backend_features<br/>-fno-lto"]
        FeatsObj --> ArchFeats["cpu-feats.cpp"]
    end

    subgraph "Runtime Dispatch"
        Reg["ggml_backend_registry<br/>ggml-backend-reg.cpp"] --> Score["ggml_backend_score()"]
        Score --> FeatCheck["cpu_feature detection"]
        FeatCheck --> LoadVar["Load optimal ggml-cpu variant"]
    end
```

**Sources:** `ggml/src/ggml-cpu/CMakeLists.txt:1-18]`, `ggml/src/ggml-backend-reg.cpp:171-173`

---

## SIMD Instruction Set Mappings

The CPU backend abstracts architecture-specific SIMD intrinsics through `simd-mappings.h` and `vec.h`. Operations are mapped via uniform macros (`GGML_F32xt`, `GGML_F32xt_LOAD`, `GGML_F32xt_FMA`) across supported architectures.

### Architectural Mapping Table

| Architecture | SIMD Extension | Key Code Symbols & Files |
| :--- | :--- | :--- |
| **x86 / x86_64** | AVX2, AVX512, FMA, F16C | `__AVX2__`, `__AVX512F__`, `__FMA__`, `_mm256_fmadd_ps` [ggml/src/ggml-cpu/llamafile/sgemm.cpp:87-103]() |
| **ARM / AArch64** | NEON, DotProd, SVE, SME | `__ARM_NEON`, `__ARM_FEATURE_DOTPROD`, `__ARM_FEATURE_SVE` [ggml/src/ggml-cpu/simd-mappings.h:5-15](), [ggml/src/ggml-cpu/vec.h:17-44]() |
| **RISC-V** | Vector Extension (RVV) | `__riscv_v_intrinsic`, `<riscv_vector.h>`, `vfloat32m1_t` [ggml/src/ggml-cpu/simd-mappings.h:17-19](), [ggml/src/ggml-cpu/llamafile/sgemm.cpp:183-189]() |
| **PowerPC** | VSX / Power9 | `__POWER9_VECTOR__`, `xscvhpdp`, `mtfprd` [ggml/src/ggml-cpu/simd-mappings.h:66-96]() |
| **s390x** | VXE / VXE2 | `__VXE__`, `__VXE2__`, `vec_add` [ggml/src/ggml-cpu/ggml-cpu-impl.h:65-72]() |

```mermaid
graph TB
    subgraph "Generic Operation Layer"
        VecOps["ggml_vec_* functions<br/>vec.h / vec.cpp"]
    end

    subgraph "SIMD Abstraction (simd-mappings.h)"
        Macro["GGML_F32xt_FMA"]
    end

    subgraph "Hardware Intrinsics"
        AVX2["_mm256_fmadd_ps<br/>(x86)"]
        NEON["vfmaq_f32<br/>(ARM)"]
        SVE["svmad_f32_m<br/>(ARM SVE)"]
        RVV["__riscv_vfmacc<br/>(RISC-V)"]
    end

    VecOps --> Macro
    Macro --> AVX2
    Macro --> NEON
    Macro --> SVE
    Macro --> RVV
```

**Sources:** `ggml/src/ggml-cpu/simd-mappings.h:1-200]`, `ggml/src/ggml-cpu/vec.h:1-100]`, `ggml/src/ggml-cpu/ggml-cpu-impl.h:45-72]`

---

## Weight Repacking and Quantization Layouts

To eliminate unpacking overhead during matrix multiplication, whisper.cpp supports runtime weight conversion and interleaving (controlled by `GGML_CPU_REPACK`). Quantized blocks such as `Q4_0`, `Q8_0`, and `Q8_K` are repacked into multi-row interleaved layouts (`block_q8_0x4`, etc.) in `repack.cpp` and architecture-specific subdirectories.

```mermaid
graph LR
    RawWeights["Standard Quantized Weights<br/>(Q4_0, Q8_0, QK_K)"] --> RepackFn["ggml_quantize_mat_*<br/>repack.cpp"]
    RepackFn --> Interleaved["Interleaved Block Layout<br/>(block_q8_0x4, block_q8_Kx4)"]
    Interleaved --> GEMV["Optimized GEMV / GEMM Kernels"]
```

- **Generic Repack Functions**: Implemented in `ggml/src/ggml-cpu/repack.cpp` (e.g., `ggml_quantize_mat_q8_0_4x4_generic`, `ggml_quantize_mat_q8_0_4x8_generic`) [ggml/src/ggml-cpu/repack.cpp:135-204]().
- **Architecture Fallbacks**: Selected via `ggml/src/ggml-cpu/arch-fallback.h` to hook native assembly routines where available [ggml/src/ggml-cpu/arch-fallback.h:1-119]().
- **ARM Vector Repack**: Optimized NEON/DotProd repack variants in `ggml/src/ggml-cpu/arch/arm/repack.cpp` [ggml/src/ggml-cpu/arch/arm/repack.cpp:51-178]().

**Sources:** `ggml/src/ggml-cpu/repack.cpp:1-204]`, `ggml/src/ggml-cpu/arch-fallback.h:1-119]`, `ggml/src/ggml-cpu/arch/arm/repack.cpp:51-178]`

---

## Llamafile SGEMM

Multithreaded CPU matrix multiplication for contiguous tensors ($C = A^T \cdot B$) is implemented using the Llamafile SGEMM engine located in `ggml/src/ggml-cpu/llamafile/sgemm.cpp`. 

- **Design**: Optimized for matrix blocks fitting within CPU caches without invoking dynamic memory allocation (`malloc`) during execution [ggml/src/ggml-cpu/llamafile/sgemm.cpp:33-36]().
- **Template Dispatch**: The `madd` template function specializes across SSE, AVX, AVX2, AVX-512, ARM NEON, SVE, and RISC-V vector intrinsics [ggml/src/ggml-cpu/llamafile/sgemm.cpp:130-189]().

```mermaid
graph TD
    SGEMM["ggml_row_gemm / sgemm.cpp"] --> Template["madd<T, U>(a, b, c)"]
    Template --> AVX512["_mm512_fmadd_ps"]
    Template --> FMA["_mm256_fmadd_ps"]
    Template --> NEON["vfmaq_f32"]
    Template --> RISCV["__riscv_vfmacc_vv_f32m1"]
```

**Sources:** `ggml/src/ggml-cpu/llamafile/sgemm.cpp:1-196]`, `ggml/src/ggml-cpu/llamafile/sgemm.h:1-50]`

---

## Advanced Hardware Acceleration Modules

### Intel AMX (Advanced Matrix Extensions)
Intel AMX support provides high-throughput matrix multiplication using tile registers (`AMX-TILE`, `AMX-INT8`, `AMX-BF16`).
- **Files**: `ggml/src/ggml-cpu/amx/amx.cpp`, `ggml/src/ggml-cpu/amx/mmq.cpp`
- **Capabilities**: Directly offloads quantized and bfloat16 matrix multiplication blocks to AMX tiles.

### Arm KleidiAI
KleidiAI provides Arm-optimized micro-kernels for matrix multiplication and dot products, leveraging SVE and SME (Scalable Matrix Extension) capabilities.
- **File**: `ggml/src/ggml-cpu/kleidiai/kleidiai.cpp`
- **Implementation**: Dynamically inspects runtime CPU features (such as `has_sme` and Streaming Mode Compute Units via `SMIDR_EL1`) to select specialized micro-kernels for Q4, Q8, and FP32 operations [ggml/src/ggml-cpu/kleidiai/kleidiai.cpp:151-221]().

### SpacemiT IME (Instruction Matrix Extensions)
SpacemiT custom vector extensions for RISC-V platforms are supported via dedicated kernels.
- **Files**: `ggml/src/ggml-cpu/spacemit/ime.cpp`, `ggml/src/ggml-cpu/spacemit/ime1_kernels.cpp`, `ggml/src/ggml-cpu/spacemit/ime2_kernels.cpp`
- **Capabilities**: Provides accelerated vector operations tailored for SpacemiT X60 processors.

```mermaid
graph TB
    subgraph "Advanced CPU Accelerator Modules"
        AMX["Intel AMX<br/>amx.cpp / mmq.cpp"]
        KLAI["Arm KleidiAI<br/>kleidiai.cpp"]
        IME["SpacemiT IME<br/>ime.cpp"]
    end

    subgraph "Dispatch & Execution"
        CPUCore["ggml-cpu Engine"]
    end

    CPUCore --> AMX
    CPUCore --> KLAI
    CPUCore --> IME
```

**Sources:** `ggml/src/ggml-cpu/amx/amx.cpp:1-50]`, `ggml/src/ggml-cpu/kleidiai/kleidiai.cpp:1-221]`, `ggml/src/ggml-cpu/spacemit/ime.cpp:1-50]`

---

# Page: WebGPU Backend

# WebGPU Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ggml/src/ggml-opencl/kernels/rope.cl](ggml/src/ggml-opencl/kernels/rope.cl)
- [ggml/src/ggml-webgpu/CMakeLists.txt](ggml/src/ggml-webgpu/CMakeLists.txt)
- [ggml/src/ggml-webgpu/ggml-webgpu-shader-lib.hpp](ggml/src/ggml-webgpu/ggml-webgpu-shader-lib.hpp)
- [ggml/src/ggml-webgpu/ggml-webgpu.cpp](ggml/src/ggml-webgpu/ggml-webgpu.cpp)
- [ggml/src/ggml-webgpu/pre_wgsl.hpp](ggml/src/ggml-webgpu/pre_wgsl.hpp)
- [ggml/src/ggml-webgpu/wgsl-shaders/argmax.wgsl](ggml/src/ggml-webgpu/wgsl-shaders/argmax.wgsl)
- [ggml/src/ggml-webgpu/wgsl-shaders/argsort.wgsl](ggml/src/ggml-webgpu/wgsl-shaders/argsort.wgsl)
- [ggml/src/ggml-webgpu/wgsl-shaders/argsort_merge.wgsl](ggml/src/ggml-webgpu/wgsl-shaders/argsort_merge.wgsl)
- [ggml/src/ggml-webgpu/wgsl-shaders/binary.wgsl](ggml/src/ggml-webgpu/wgsl-shaders/binary.wgsl)
- [ggml/src/ggml-webgpu/wgsl-shaders/common_decls.tmpl](ggml/src/ggml-webgpu/wgsl-shaders/common_decls.tmpl)
- [ggml/src/ggml-webgpu/wgsl-shaders/concat.wgsl](ggml/src/ggml-webgpu/wgsl-shaders/concat.wgsl)
- [ggml/src/ggml-webgpu/wgsl-shaders/conv2d.wgsl](ggml/src/ggml-webgpu/wgsl-shaders/conv2d.wgsl)
- [ggml/src/ggml-webgpu/wgsl-shaders/conv2d_dw.wgsl](ggml/src/ggml-webgpu/wgsl-shaders/conv2d_dw.wgsl)
- [ggml/src/ggml-webgpu/wgsl-shaders/cpy.wgsl](ggml/src/ggml-webgpu/wgsl-shaders/cpy.wgsl)
- [ggml/src/ggml-webgpu/wgsl-shaders/cumsum.wgsl](ggml/src/ggml-webgpu/wgsl-shaders/cumsum.wgsl)
- [ggml/src/ggml-webgpu/wgsl-shaders/embed_wgsl.py](ggml/src/ggml-webgpu/wgsl-shaders/embed_wgsl.py)
- [ggml/src/ggml-webgpu/wgsl-shaders/flash_attn.wgsl](ggml/src/ggml-webgpu/wgsl-shaders/flash_attn.wgsl)
- [ggml/src/ggml-webgpu/wgsl-shaders/flash_attn_decls.tmpl](ggml/src/ggml-webgpu/wgsl-shaders/flash_attn_decls.tmpl)
- [ggml/src/ggml-webgpu/wgsl-shaders/flash_attn_staging.tmpl](ggml/src/ggml-webgpu/wgsl-shaders/flash_attn_staging.tmpl)
- [ggml/src/ggml-webgpu/wgsl-shaders/flash_attn_tile.wgsl](ggml/src/ggml-webgpu/wgsl-shaders/flash_attn_tile.wgsl)
- [ggml/src/ggml-webgpu/wgsl-shaders/flash_attn_vec_blk.wgsl](ggml/src/ggml-webgpu/wgsl-shaders/flash_attn_vec_blk.wgsl)
- [ggml/src/ggml-webgpu/wgsl-shaders/flash_attn_vec_reduce.wgsl](ggml/src/ggml-webgpu/wgsl-shaders/flash_attn_vec_reduce.wgsl)
- [ggml/src/ggml-webgpu/wgsl-shaders/flash_attn_vec_split.wgsl](ggml/src/ggml-webgpu/wgsl-shaders/flash_attn_vec_split.wgsl)
- [ggml/src/ggml-webgpu/wgsl-shaders/get_rows.wgsl](ggml/src/ggml-webgpu/wgsl-shaders/get_rows.wgsl)
- [ggml/src/ggml-webgpu/wgsl-shaders/glu.wgsl](ggml/src/ggml-webgpu/wgsl-shaders/glu.wgsl)
- [ggml/src/ggml-webgpu/wgsl-shaders/memset.wgsl](ggml/src/ggml-webgpu/wgsl-shaders/memset.wgsl)
- [ggml/src/ggml-webgpu/wgsl-shaders/mul_mat_decls.tmpl](ggml/src/ggml-webgpu/wgsl-shaders/mul_mat_decls.tmpl)
- [ggml/src/ggml-webgpu/wgsl-shaders/mul_mat_id.wgsl](ggml/src/ggml-webgpu/wgsl-shaders/mul_mat_id.wgsl)
- [ggml/src/ggml-webgpu/wgsl-shaders/mul_mat_id_gather.wgsl](ggml/src/ggml-webgpu/wgsl-shaders/mul_mat_id_gather.wgsl)
- [ggml/src/ggml-webgpu/wgsl-shaders/mul_mat_id_vec.wgsl](ggml/src/ggml-webgpu/wgsl-shaders/mul_mat_id_vec.wgsl)
- [ggml/src/ggml-webgpu/wgsl-shaders/mul_mat_reg_tile.wgsl](ggml/src/ggml-webgpu/wgsl-shaders/mul_mat_reg_tile.wgsl)
- [ggml/src/ggml-webgpu/wgsl-shaders/mul_mat_subgroup_matrix.wgsl](ggml/src/ggml-webgpu/wgsl-shaders/mul_mat_subgroup_matrix.wgsl)
- [ggml/src/ggml-webgpu/wgsl-shaders/mul_mat_vec.wgsl](ggml/src/ggml-webgpu/wgsl-shaders/mul_mat_vec.wgsl)
- [ggml/src/ggml-webgpu/wgsl-shaders/mul_mat_vec_acc.tmpl](ggml/src/ggml-webgpu/wgsl-shaders/mul_mat_vec_acc.tmpl)
- [ggml/src/ggml-webgpu/wgsl-shaders/mul_mat_vec_q_acc.tmpl](ggml/src/ggml-webgpu/wgsl-shaders/mul_mat_vec_q_acc.tmpl)
- [ggml/src/ggml-webgpu/wgsl-shaders/pad.wgsl](ggml/src/ggml-webgpu/wgsl-shaders/pad.wgsl)
- [ggml/src/ggml-webgpu/wgsl-shaders/quant_inner_loops.tmpl](ggml/src/ggml-webgpu/wgsl-shaders/quant_inner_loops.tmpl)
- [ggml/src/ggml-webgpu/wgsl-shaders/quantize_q8.wgsl](ggml/src/ggml-webgpu/wgsl-shaders/quantize_q8.wgsl)
- [ggml/src/ggml-webgpu/wgsl-shaders/rope.wgsl](ggml/src/ggml-webgpu/wgsl-shaders/rope.wgsl)
- [ggml/src/ggml-webgpu/wgsl-shaders/scale.wgsl](ggml/src/ggml-webgpu/wgsl-shaders/scale.wgsl)
- [ggml/src/ggml-webgpu/wgsl-shaders/set_rows.wgsl](ggml/src/ggml-webgpu/wgsl-shaders/set_rows.wgsl)
- [ggml/src/ggml-webgpu/wgsl-shaders/set_rows_quant.wgsl](ggml/src/ggml-webgpu/wgsl-shaders/set_rows_quant.wgsl)
- [ggml/src/ggml-webgpu/wgsl-shaders/sum_rows.wgsl](ggml/src/ggml-webgpu/wgsl-shaders/sum_rows.wgsl)
- [ggml/src/ggml-webgpu/wgsl-shaders/unary.wgsl](ggml/src/ggml-webgpu/wgsl-shaders/unary.wgsl)

</details>



The WebGPU backend provides high-performance GPU acceleration for `whisper.cpp` and `ggml` across both web browsers (via WebAssembly and Emscripten) and native environments (via Dawn or wgpu-native). It utilizes WGSL (WebGPU Shading Language) compute shaders, custom register-tiled matrix multiplication kernels, subgroup matrix operations, and an online softmax flash-attention implementation.

---

## 1. Architecture and Memory Management

The WebGPU backend manages tensors by mapping GGML memory spaces to WebGPU storage buffers (`wgpu::Buffer`). Because WebGPU buffers lack native host pointers, the backend implements a fake base pointer (`webgpu_ptr_base`) to compute tensor offsets [ggml/src/ggml-webgpu/ggml-webgpu.cpp:99-106]().

Compute graph encoding relies on a slot-based uniform parameter arena (`webgpu_param_arena`) which pre-allocates a large uniform buffer divided into aligned slots. Each encoded kernel receives a unique uniform-buffer slice, and the slot cursor is reset immediately after batch submission [ggml/src/ggml-webgpu/ggml-webgpu.cpp:120-146]().

Diagram: Architecture to Code Entity Mapping for Tensor Addressing and Uniform Arenas
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["GGML Tensor Graph"] --> B["Parameter Arena Allocation"]
        B --> C["Uniform Buffer Slicing"]
    end
    subgraph "Code Entity Space"
        D["ggml_tensor"] --> E["ggml_webgpu_tensor_offset"]
        E --> F["webgpu_param_arena"]
        F --> G["alloc_slot()"]
        G --> H["wgpu::Buffer"]
    end
    A -.-> D
    B -.-> F
    C -.-> H
```
Sources: [ggml/src/ggml-webgpu/ggml-webgpu.cpp:99-156]()

---

## 2. WGSL Shader Templating and Embedding Pipeline

To bundle compute shaders directly into the compiled library without external file loading dependencies at runtime, the build system uses an automated Python embedding script (`embed_wgsl.py`) driven by CMake custom commands [ggml/src/ggml-webgpu/CMakeLists.txt:20-32]().

Diagram: Shader Embedding Pipeline Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["WGSL Source Files"] --> B["Include Expansion"]
        B --> C["Chunking & Raw String Formatting"]
        C --> D["C++ Shader Library Header"]
    end
    subgraph "Code Entity Space"
        E[".wgsl & .tmpl files"] --> F["embed_wgsl.py"]
        F --> G["generate_shaders"]
        G --> H["ggml-wgsl-shaders.hpp"]
    end
    A -.-> E
    B -.-> F
    C -.-> G
    D -.-> H
```

### Shader Preprocessing and Inclusion
The build pipeline scans for `#include "filename"` directives within `.wgsl` and `.tmpl` files, replacing them inline with target file contents [ggml/src/ggml-webgpu/CMakeLists.txt:14-30]().

Sources: [ggml/src/ggml-webgpu/CMakeLists.txt:1-40](), [ggml/src/ggml-webgpu/ggml-webgpu-shader-lib.hpp:76-97]()

---

## 3. Matrix Multiplication Shaders

Matrix multiplication and vector operations in the WebGPU backend support both floating-point types (`f16`, `f32`) and quantized formats (`Q4_0`, `Q4_1`, `Q5_0`, `Q5_1`, `Q8_0`, `K-quants`) [ggml/src/ggml-webgpu/ggml-webgpu-shader-lib.hpp:30-59]().

### Matrix-Vector Multiplication (`mul_mat_vec.wgsl`)
The `mul_mat_vec.wgsl` compute shader handles matrix-vector products across varying quantizations and float layouts, utilizing workgroup reductions and subgroup operations [ggml/src/ggml-webgpu/wgsl-shaders/mul_mat_vec.wgsl:67-167]().

```cpp
struct MulMatParams {
    offset_src0: u32,
    offset_src1: u32,
    offset_dst: u32,
    m: u32,
    n: u32,
    k: u32,
    stride_01: u32,
    stride_11: u32,
    // ...
};
```
*[ggml/src/ggml-webgpu/wgsl-shaders/mul_mat_vec.wgsl:24-41]*

### Quantized Inner Loops
Quantized weight loading is handled via inclusion templates (`mul_mat_decls.tmpl`, `common_decls.tmpl`) which unpack bitfields into half-precision shared memory arrays prior to dot product accumulation [ggml/src/ggml-webgpu/wgsl-shaders/common_decls.tmpl:51-85](), [ggml/src/ggml-webgpu/wgsl-shaders/mul_mat_decls.tmpl:81-112]().

Sources: [ggml/src/ggml-webgpu/wgsl-shaders/mul_mat_vec.wgsl:1-167](), [ggml/src/ggml-webgpu/wgsl-shaders/common_decls.tmpl:1-125](), [ggml/src/ggml-webgpu/wgsl-shaders/mul_mat_decls.tmpl:1-112]()

---

## 4. Flash Attention Optimizations

The WebGPU backend implements Flash Attention to compute scaled dot-product attention without materializing the full $N \times N$ attention matrix. Depending on hardware capabilities, it dispatches specialized shaders:

1. **Subgroup Matrix Attention (`flash_attn.wgsl`)**: Leverages Chromium's experimental subgroup matrix extensions (`chromium_experimental_subgroup_matrix`) to perform hardware-accelerated tile-matrix multiply-accumulate operations [ggml/src/ggml-webgpu/wgsl-shaders/flash_attn.wgsl:1-50]().
2. **Tile Path (`flash_attn_tile.wgsl`)**: Stages $K$ and $V$ tiles in workgroup shared memory (`kv_shmem`), iterating across query rows with explicit vector dot products [ggml/src/ggml-webgpu/wgsl-shaders/flash_attn_tile.wgsl:21-118]().
3. **Vector Split Path (`flash_attn_vec_split.wgsl`)**: Optimized for autoregressive generation steps where sequence lengths are small, splitting workgroups across dimensions to maintain high ALU utilization [ggml/src/ggml-webgpu/wgsl-shaders/flash_attn_vec_split.wgsl:1-107]().

### Online Softmax Accumulation
All flash attention shaders maintain running row maxima (`row_max_shmem`) and exponential normalization sums (`exp_sum_shmem`) to update running outputs dynamically per KV tile [ggml/src/ggml-webgpu/wgsl-shaders/flash_attn.wgsl:53-70]().

Sources: [ggml/src/ggml-webgpu/wgsl-shaders/flash_attn.wgsl:1-170](), [ggml/src/ggml-webgpu/wgsl-shaders/flash_attn_tile.wgsl:1-172](), [ggml/src/ggml-webgpu/wgsl-shaders/flash_attn_vec_split.wgsl:1-176]()

---

## 5. Browser and Native Integration

The WebGPU backend compiles seamlessly for both environments via CMake configuration options [ggml/src/ggml-webgpu/CMakeLists.txt:48-71]():

* **Browser (Emscripten / WASM)**: When compiled with Emscripten (`EMSCRIPTEN`), WebGPU calls map directly to browser-native `navigator.gpu` contexts through `emdawnwebgpu` ports [ggml/src/ggml-webgpu/CMakeLists.txt:48-67]().
* **Native (Dawn / wgpu-native)**: Links against the Google Dawn C++ WebGPU headers (`webgpu/webgpu_cpp.h`), providing cross-platform GPU execution on Vulkan, Metal, and DirectX 12 runtimes [ggml/src/ggml-webgpu/CMakeLists.txt:68-71]().

Sources: [ggml/src/ggml-webgpu/CMakeLists.txt:1-89]()

---

# Page: Hexagon and NPU Backends

# Hexagon and NPU Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ggml/include/ggml-zdnn.h](ggml/include/ggml-zdnn.h)
- [ggml/include/ggml-zendnn.h](ggml/include/ggml-zendnn.h)
- [ggml/src/ggml-blas/CMakeLists.txt](ggml/src/ggml-blas/CMakeLists.txt)
- [ggml/src/ggml-blas/ggml-blas.cpp](ggml/src/ggml-blas/ggml-blas.cpp)
- [ggml/src/ggml-hexagon/CMakeLists.txt](ggml/src/ggml-hexagon/CMakeLists.txt)
- [ggml/src/ggml-hexagon/ggml-hexagon.cpp](ggml/src/ggml-hexagon/ggml-hexagon.cpp)
- [ggml/src/ggml-hexagon/htp-opnode.h](ggml/src/ggml-hexagon/htp-opnode.h)
- [ggml/src/ggml-hexagon/htp/CMakeLists.txt](ggml/src/ggml-hexagon/htp/CMakeLists.txt)
- [ggml/src/ggml-hexagon/htp/act-ops.c](ggml/src/ggml-hexagon/htp/act-ops.c)
- [ggml/src/ggml-hexagon/htp/allreduce-ops.c](ggml/src/ggml-hexagon/htp/allreduce-ops.c)
- [ggml/src/ggml-hexagon/htp/allreduce-ops.h](ggml/src/ggml-hexagon/htp/allreduce-ops.h)
- [ggml/src/ggml-hexagon/htp/argsort-ops.c](ggml/src/ggml-hexagon/htp/argsort-ops.c)
- [ggml/src/ggml-hexagon/htp/binary-ops.c](ggml/src/ggml-hexagon/htp/binary-ops.c)
- [ggml/src/ggml-hexagon/htp/binary-ops.h](ggml/src/ggml-hexagon/htp/binary-ops.h)
- [ggml/src/ggml-hexagon/htp/cmake-toolchain.cmake](ggml/src/ggml-hexagon/htp/cmake-toolchain.cmake)
- [ggml/src/ggml-hexagon/htp/concat-ops.c](ggml/src/ggml-hexagon/htp/concat-ops.c)
- [ggml/src/ggml-hexagon/htp/cpy-ops.c](ggml/src/ggml-hexagon/htp/cpy-ops.c)
- [ggml/src/ggml-hexagon/htp/dma-queue.h](ggml/src/ggml-hexagon/htp/dma-queue.h)
- [ggml/src/ggml-hexagon/htp/flash-attn-ops.c](ggml/src/ggml-hexagon/htp/flash-attn-ops.c)
- [ggml/src/ggml-hexagon/htp/flash-attn-ops.h](ggml/src/ggml-hexagon/htp/flash-attn-ops.h)
- [ggml/src/ggml-hexagon/htp/gated-delta-net-ops.c](ggml/src/ggml-hexagon/htp/gated-delta-net-ops.c)
- [ggml/src/ggml-hexagon/htp/gated-delta-net-ops.h](ggml/src/ggml-hexagon/htp/gated-delta-net-ops.h)
- [ggml/src/ggml-hexagon/htp/get-rows-ops.c](ggml/src/ggml-hexagon/htp/get-rows-ops.c)
- [ggml/src/ggml-hexagon/htp/get-rows-ops.h](ggml/src/ggml-hexagon/htp/get-rows-ops.h)
- [ggml/src/ggml-hexagon/htp/hex-cpy-dma.h](ggml/src/ggml-hexagon/htp/hex-cpy-dma.h)
- [ggml/src/ggml-hexagon/htp/hmx-fa-kernels.h](ggml/src/ggml-hexagon/htp/hmx-fa-kernels.h)
- [ggml/src/ggml-hexagon/htp/hmx-mm-kernels-tiled.h](ggml/src/ggml-hexagon/htp/hmx-mm-kernels-tiled.h)
- [ggml/src/ggml-hexagon/htp/htp-ctx.h](ggml/src/ggml-hexagon/htp/htp-ctx.h)
- [ggml/src/ggml-hexagon/htp/htp-ops.h](ggml/src/ggml-hexagon/htp/htp-ops.h)
- [ggml/src/ggml-hexagon/htp/htp-tensor.c](ggml/src/ggml-hexagon/htp/htp-tensor.c)
- [ggml/src/ggml-hexagon/htp/htp-tensor.h](ggml/src/ggml-hexagon/htp/htp-tensor.h)
- [ggml/src/ggml-hexagon/htp/hvx-arith.h](ggml/src/ggml-hexagon/htp/hvx-arith.h)
- [ggml/src/ggml-hexagon/htp/hvx-base.h](ggml/src/ggml-hexagon/htp/hvx-base.h)
- [ggml/src/ggml-hexagon/htp/hvx-erf.h](ggml/src/ggml-hexagon/htp/hvx-erf.h)
- [ggml/src/ggml-hexagon/htp/hvx-mm-kernels-tiled.h](ggml/src/ggml-hexagon/htp/hvx-mm-kernels-tiled.h)
- [ggml/src/ggml-hexagon/htp/hvx-sigmoid.h](ggml/src/ggml-hexagon/htp/hvx-sigmoid.h)
- [ggml/src/ggml-hexagon/htp/hvx-sin-cos.h](ggml/src/ggml-hexagon/htp/hvx-sin-cos.h)
- [ggml/src/ggml-hexagon/htp/hvx-utils.h](ggml/src/ggml-hexagon/htp/hvx-utils.h)
- [ggml/src/ggml-hexagon/htp/main.c](ggml/src/ggml-hexagon/htp/main.c)
- [ggml/src/ggml-hexagon/htp/matmul-ops.c](ggml/src/ggml-hexagon/htp/matmul-ops.c)
- [ggml/src/ggml-hexagon/htp/matmul-ops.h](ggml/src/ggml-hexagon/htp/matmul-ops.h)
- [ggml/src/ggml-hexagon/htp/rope-ops.c](ggml/src/ggml-hexagon/htp/rope-ops.c)
- [ggml/src/ggml-hexagon/htp/rope-ops.h](ggml/src/ggml-hexagon/htp/rope-ops.h)
- [ggml/src/ggml-hexagon/htp/set-rows-ops.c](ggml/src/ggml-hexagon/htp/set-rows-ops.c)
- [ggml/src/ggml-hexagon/htp/softmax-ops.c](ggml/src/ggml-hexagon/htp/softmax-ops.c)
- [ggml/src/ggml-hexagon/htp/sum-rows-ops.c](ggml/src/ggml-hexagon/htp/sum-rows-ops.c)
- [ggml/src/ggml-hexagon/htp/unary-ops.c](ggml/src/ggml-hexagon/htp/unary-ops.c)
- [ggml/src/ggml-hexagon/htp/unary-ops.h](ggml/src/ggml-hexagon/htp/unary-ops.h)
- [ggml/src/ggml-openvino/ggml-decoder.cpp](ggml/src/ggml-openvino/ggml-decoder.cpp)
- [ggml/src/ggml-openvino/ggml-openvino-extra.cpp](ggml/src/ggml-openvino/ggml-openvino-extra.cpp)
- [ggml/src/ggml-openvino/ggml-openvino.cpp](ggml/src/ggml-openvino/ggml-openvino.cpp)
- [ggml/src/ggml-openvino/openvino/op/get_rows.cpp](ggml/src/ggml-openvino/openvino/op/get_rows.cpp)
- [ggml/src/ggml-openvino/openvino/op/mul_mat_id.cpp](ggml/src/ggml-openvino/openvino/op/mul_mat_id.cpp)
- [ggml/src/ggml-openvino/openvino/op/reshape.cpp](ggml/src/ggml-openvino/openvino/op/reshape.cpp)
- [ggml/src/ggml-openvino/openvino/op/rope.cpp](ggml/src/ggml-openvino/openvino/op/rope.cpp)
- [ggml/src/ggml-openvino/openvino/op_table.cpp](ggml/src/ggml-openvino/openvino/op_table.cpp)
- [ggml/src/ggml-openvino/openvino/op_table.h](ggml/src/ggml-openvino/openvino/op_table.h)
- [ggml/src/ggml-openvino/openvino/translate_session.cpp](ggml/src/ggml-openvino/openvino/translate_session.cpp)
- [ggml/src/ggml-openvino/openvino/utils.cpp](ggml/src/ggml-openvino/openvino/utils.cpp)
- [ggml/src/ggml-openvino/openvino/utils.h](ggml/src/ggml-openvino/openvino/utils.h)
- [ggml/src/ggml-openvino/utils.cpp](ggml/src/ggml-openvino/utils.cpp)
- [ggml/src/ggml-openvino/utils.h](ggml/src/ggml-openvino/utils.h)
- [ggml/src/ggml-zdnn/.gitignore](ggml/src/ggml-zdnn/.gitignore)
- [ggml/src/ggml-zdnn/common.hpp](ggml/src/ggml-zdnn/common.hpp)
- [ggml/src/ggml-zdnn/ggml-zdnn.cpp](ggml/src/ggml-zdnn/ggml-zdnn.cpp)
- [ggml/src/ggml-zdnn/mmf.cpp](ggml/src/ggml-zdnn/mmf.cpp)
- [ggml/src/ggml-zdnn/mmf.hpp](ggml/src/ggml-zdnn/mmf.hpp)
- [ggml/src/ggml-zdnn/utils.cpp](ggml/src/ggml-zdnn/utils.cpp)
- [ggml/src/ggml-zdnn/utils.hpp](ggml/src/ggml-zdnn/utils.hpp)
- [ggml/src/ggml-zendnn/CMakeLists.txt](ggml/src/ggml-zendnn/CMakeLists.txt)
- [ggml/src/ggml-zendnn/ggml-zendnn.cpp](ggml/src/ggml-zendnn/ggml-zendnn.cpp)

</details>



This page documents the hardware acceleration backends designed for niche accelerators and embedded Neural Processing Units (NPUs) within `whisper.cpp` and its underlying tensor library, `ggml`. This includes the Qualcomm Hexagon HTP/HVX/HMX DSP backend, AMD ZenDNN, OpenVINO, Vitis AI, IBM zDNN, and system BLAS backends.

---

## 1. Qualcomm Hexagon Backend (HTP / HVX / HMX)

The Qualcomm Hexagon backend (`ggml-hexagon`) targets Qualcomm Snapdragon Hexagon Digital Signal Processors (DSP) equipped with the Hexagon Tensor Processor (HTP), Hexagon Vector Extensions (HVX), and Hexagon Matrix Extensions (HMX) [ggml/src/ggml-hexagon/ggml-hexagon.cpp:1-120]().

### Architecture and Data Flow

The backend splits execution between the host CPU runtime (`ggml/src/ggml-hexagon/ggml-hexagon.cpp`) and the DSP stub/skeleton running inside the HTP environment (`ggml/src/ggml-hexagon/htp/main.c`). Tensors, memory maps (`mmap`), and operation batches are transmitted over Qualcomm's remote procedure call (RPC) framework using `htp_iface_open` and `htp_iface_profiler`.

```mermaid
graph TD
    HostRuntime["ggml_hexagon_backend (ggml-hexagon.cpp)"] -->|RPC / htp_iface_open| DSPHandle["HTP Handle (main.c)"]
    DSPHandle -->|Initialize htp_context| HTPCtx["struct htp_context (htp-ctx.h)"]
    HTPCtx -->|Dispatch Ops| WorkQueue["Work Queue (work-queue.c)"]
    WorkQueue -->|HVX Compute| HVXKernels["HVX Kernels (unary-ops.c, rope-ops.c)"]
    WorkQueue -->|HMX Compute| HMXKernels["HMX Kernels (matmul-ops.c, flash-attn-ops.c)"]
    
    subgraph Code Entity Space
        HostRuntime
        DSPHandle
        HTPCtx
        WorkQueue
        HVXKernels
        HMXKernels
    end

    style HostRuntime fill:#fff,stroke:#333,stroke-width:2px
    style DSPHandle fill:#fff,stroke:#333,stroke-width:2px
    style HTPCtx fill:#fff,stroke:#333,stroke-width:2px
    style WorkQueue fill:#fff,stroke:#333,stroke-width:2px
    style HVXKernels fill:#fff,stroke:#333,stroke-width:2px
    style HMXKernels fill:#fff,stroke:#333,stroke-width:2px
```
*Sources: `ggml/src/ggml-hexagon/ggml-hexagon.cpp` [1-120](), `ggml/src/ggml-hexagon/htp/main.c` [48-132](), `ggml/src/ggml-hexagon/htp/htp-ctx.h` [85-124]*

### Core Data Structures and Contexts

- **`struct htp_context`**: Main context residing on the HTP DSP (`ggml/src/ggml-hexagon/htp/htp-ctx.h`), managing thread pools (`work_queue`), direct memory access (`dma`), HMX hardware queues (`hmx_queue`), and VTCM allocation (`vtcm_base`) [ggml/src/ggml-hexagon/htp/htp-ctx.h:85-124]().
- **`struct htp_ops_context`**: Active operation tracking structure passed to operator handlers, storing input/output tensor references (`src`, `dst`), parameters (`op_params`), and thread configurations [ggml/src/ggml-hexagon/htp/htp-ctx.h:58-82]().
- **`struct htp_tensor`**: Compressed tensor descriptor layout sent across the RPC layer (`ggml/src/ggml-hexagon/htp/htp-ops.h`), containing dimension arrays (`ne`), strides (`nb`), data types (`type`), and offset pointers (`data`) [ggml/src/ggml-hexagon/htp/htp-ops.h:148-158]().

### DSP Operators and Kernels

The HTP backend implements a broad catalog of quantized and floating-point neural network primitives optimized for vector and matrix units:
- **Matrix Multiplication (`op_matmul`, `op_matmul_id`)**: Dispatched via `matmul-ops.c`, supporting mixed-precision FP16, Q4_0, Q8_0, IQ4_NL, and MXFP4 tiled layouts [ggml/src/ggml-hexagon/htp/matmul-ops.c:69-140]().
- **Flash Attention (`op_flash_attn_ext`)**: Implemented in `flash-attn-ops.c` utilizing HMX/HVX double-buffering for query-key-value transformations [ggml/src/ggml-hexagon/htp/flash-attn-ops.c:42-94]().
- **Unary and Activation Operations**: Vectorized activation and normalization primitives (`RMS_NORM`, `SILU`, `GELU`, `SCALE`, `CLAMP`) defined in `unary-ops.c` [ggml/src/ggml-hexagon/htp/unary-ops.c:58-95]() and `act-ops.c`.
- **Copy and Reshape Operations (`op_cpy`)**: Implemented in `cpy-ops.c`, supporting contiguous DMA memory transfers and strided reshaping [ggml/src/ggml-hexagon/htp/cpy-ops.c:21-50]().

```
Sources: 
- ggml/src/ggml-hexagon/ggml-hexagon.cpp [1-186]
- ggml/src/ggml-hexagon/htp/main.c [48-186]
- ggml/src/ggml-hexagon/htp/htp-ops.h [8-181]
- ggml/src/ggml-hexagon/htp/htp-ctx.h [25-124]
- ggml/src/ggml-hexagon/htp/unary-ops.c [58-95]
- ggml/src/ggml-hexagon/htp/matmul-ops.c [69-140]
- ggml/src/ggml-hexagon/htp/flash-attn-ops.c [42-94]
- ggml/src/ggml-hexagon/htp/cpy-ops.c [21-50]
```

---

## 2. IBM zDNN Backend

The IBM zDNN backend (`ggml-zdnn`) interfaces with the IBM z/Architecture Neural Processing Assist Facility (NPAF) via the `zdnn` library to accelerate deep learning primitives on IBM zSystems mainframes [ggml/src/ggml-zdnn/ggml-zdnn.cpp:1-42]().

### Key Components

- **`ggml_backend_zdnn_context` and `ggml_backend_zdnn_device_context`**: Manage device acquisition, parameter block format installation checks (`NNPA_PARMBLKFORMAT_0`, `NNPA_PARMBLKFORMAT_1`), and maximum index sizing (`zdnn_get_nnpa_max_dim_idx_size`) [ggml/src/ggml-zdnn/ggml-zdnn.cpp:44-156]().
- **`ggml_zdnn_compute_forward`**: Inspects operation nodes in the GGML compute graph, routing matrix multiplications (`GGML_OP_MUL_MAT`) to `ggml_zdnn_compute_forward_mul_mat` [ggml/src/ggml-zdnn/ggml-zdnn.cpp:27-42]().
- **Op Support Filtering (`ggml_zdnn_supports_op`)**: Validates tensor contiguity, dimensions, and supported types (`GGML_TYPE_F32`, `GGML_TYPE_F16`, `GGML_TYPE_BF16`) prior to device offloading [ggml/src/ggml-zdnn/ggml-zdnn.cpp:79-119]().

```mermaid
graph TD
    GGMLGraph["GGML Compute Graph"] -->|ggml_zdnn_graph_compute| OpCheck["ggml_zdnn_supports_op()"]
    OpCheck -->|Supported F32/F16/BF16 Matrix Ops| ForwardCompute["ggml_zdnn_compute_forward()"]
    ForwardCompute -->|GGML_OP_MUL_MAT| MulMat["ggml_zdnn_compute_forward_mul_mat()"]
    MulMat -->|Invoke zDNN API| ZDNNLib["zDNN Runtime (libzdnn.so)"]

    subgraph Code Entity Space
        GGMLGraph
        OpCheck
        ForwardCompute
        MulMat
        ZDNNLib
    end

    style GGMLGraph fill:#fff,stroke:#333,stroke-width:2px
    style OpCheck fill:#fff,stroke:#333,stroke-width:2px
    style ForwardCompute fill:#fff,stroke:#333,stroke-width:2px
    style MulMat fill:#fff,stroke:#333,stroke-width:2px
    style ZDNNLib fill:#fff,stroke:#333,stroke-width:2px
```
*Sources: `ggml/src/ggml-zdnn/ggml-zdnn.cpp` [27-119]*

```
Sources:
- ggml/src/ggml-zdnn/ggml-zdnn.cpp [1-192]
```

---

## 3. AMD ZenDNN Backend

The AMD ZenDNN backend (`ggml-zendnn`) integrates AMD's ZenDNN library (`zendnnl`) to accelerate matrix multiplication and deep learning primitives on AMD EPYC and Ryzen processors using AMX/AVX-512 extensions [ggml/src/ggml-zendnn/ggml-zendnn.cpp:1-186]().

### Key Components

- **`ggml_backend_zendnn_context`**: Manages thread counts and temporary workspace allocation for ZenDNN operations.
- **`ggml_zendnn_matmul`**: Configures `zendnnl::lowoha::matmul::matmul_params` and dispatches direct GEMM computations.
- **Type Dispatching (`ggml_zendnn_gemm`)**: Maps GGML datatypes (`GGML_TYPE_F32`, `GGML_TYPE_BF16`, `GGML_TYPE_Q8_0`) to ZenDNN internal types.

```
Sources:
- ggml/src/ggml-zendnn/ggml-zendnn.cpp [1-186]
```

---

## 4. OpenVINO and Vitis AI Offload Frameworks

`whisper.cpp` and `ggml` incorporate several target-specific plugins and vendor runtimes to offload the Whisper encoder or tensor computations.

### OpenVINO Backend (`whisper.openvino`)
- **Purpose**: Offloads the Whisper audio encoder model to Intel CPUs, integrated GPUs, or OpenVINO-supported NPUs via the OpenVINO C++ Runtime API [src/CMakeLists.txt:47-49]().
- **Implementation**: Built as an object library (`whisper.openvino`), compiling `openvino/whisper-openvino-encoder.cpp` and `openvino/whisper-openvino-encoder.h`, linking against `openvino::runtime` [src/CMakeLists.txt:140-157](). Buffer management leverages `ggml_backend_openvino_buffer_context` wrapping `ov::Tensor` and USM device tensors [ggml/src/ggml-openvino/ggml-openvino.cpp:66-115]().

### Vitis AI Backend (`whisper.vitisai`)
- **Purpose**: Accelerates inference on AMD/Xilinx FPGAs and Versal Adaptive SoCs using the FlexMLRT (`flexmlrt`) runtime library [src/CMakeLists.txt:51-104]().
- **Implementation**: Managed by `vitisai/whisper-vitisai-encoder.cpp` and helper utilities, requiring C++17 compilation features and legacy runtime overrides where applicable [src/CMakeLists.txt:159-184]().

```
Sources:
- src/CMakeLists.txt [47-184]
- ggml/src/ggml-openvino/ggml-openvino.cpp [66-115]
```

---

## 5. BLAS Backend

The BLAS backend (`ggml-blas`) interfaces with system-provided BLAS libraries (OpenBLAS, Apple Accelerate, Intel MKL) to provide accelerated Single Precision General Matrix Multiply (SGEMM) operations for GGML compute graphs.

```
Sources:
- ggml/src/ggml-blas/ggml-blas.cpp [1-150]
```

---

# Page: Parakeet Model Support

# Parakeet Model Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-android.yml](.github/workflows/build-android.yml)
- [include/whisper.h](include/whisper.h)
- [models/convert-silero-vad-to-ggml.py](models/convert-silero-vad-to-ggml.py)
- [models/for-tests-ggml-parakeet-tdt-bad-nfft0.bin](models/for-tests-ggml-parakeet-tdt-bad-nfft0.bin)
- [models/for-tests-silero-v6.2.0-ggml.bin](models/for-tests-silero-v6.2.0-ggml.bin)
- [models/generate-parakeet-test-model.py](models/generate-parakeet-test-model.py)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/aneforge/whisper-aneforge.cpp](src/aneforge/whisper-aneforge.cpp)
- [src/aneforge/whisper-aneforge.h](src/aneforge/whisper-aneforge.h)
- [src/parakeet-arch.h](src/parakeet-arch.h)
- [src/parakeet.cpp](src/parakeet.cpp)
- [src/whisper-arch.h](src/whisper-arch.h)
- [src/whisper.cpp](src/whisper.cpp)
- [tests/CMakeLists.txt](tests/CMakeLists.txt)
- [tests/test-parakeet.cpp](tests/test-parakeet.cpp)
- [tests/test-vad-full.cpp](tests/test-vad-full.cpp)
- [tests/test-vad.cpp](tests/test-vad.cpp)
- [tests/test-whisper-buffer-loader.cpp](tests/test-whisper-buffer-loader.cpp)
- [tests/test-whisper-lang-detect-abort.cpp](tests/test-whisper-lang-detect-abort.cpp)
- [tests/test-whisper-zero-samples.cpp](tests/test-whisper-zero-samples.cpp)

</details>



## Purpose and Scope
This document details the alternative Parakeet TDT (Token-and-Duration Transducer) Automatic Speech Recognition (ASR) model integration within `whisper.cpp`. It covers the C API exposed via `include/parakeet.h`, the internal implementations in `src/parakeet.cpp` and `src/parakeet-arch.h`, CLI/quantization helper utilities, and the testing suite.

Sources: `include/parakeet.h` [include/parakeet.h:1-164](), `src/parakeet.cpp` [src/parakeet.cpp:1-219](), `src/parakeet-arch.h` ()

---

## 1. Architecture and Core Data Structures

The Parakeet implementation provides a distinct model pipeline from OpenAI's Whisper encoder-decoder architecture, utilizing a Transducer-based network design with token and duration prediction heads. 

The primary state and context structures manage model parameters, backend computational contexts (`ggml`), and active inference runs:
- `parakeet_context`: Holds global model weights, architecture constants, vocabulary, and configuration options initialized from GGUF files (`include/parakeet.h:40-41]`).
- `parakeet_state`: Manages per-run inference buffers, intermediate tensors, and log-mel spectrogram features (`include/parakeet.h:41]`).
- `parakeet_token_data`: Encapsulates output token details including subword ID, duration index/value, timestamps (`t0`, `t1`), probability metrics (`p`, `plog`), and word boundary flags (`include/parakeet.h:53-67]`).

```mermaid
graph TD
    A["parakeet_init_from_file_with_params"] --> B["parakeet_context"]
    B --> C["parakeet_init_state"]
    C --> D["parakeet_state"]
    D --> E["parakeet_pcm_to_mel_with_state"]
    E --> F["parakeet_encode_with_state"]

    subgraph Code_Entity_Space ["Code Entity Space"]
        A
        B
        C
        D
        E
        F
    end

    style A stroke:#333,stroke-width:2px
    style B stroke:#333,stroke-width:2px
    style C stroke:#333,stroke-width:2px
    style D stroke:#333,stroke-width:2px
    style E stroke:#333,stroke-width:2px
    style F stroke:#333,stroke-width:2px
```
Sources: `include/parakeet.h` [include/parakeet.h:40-67](), `src/parakeet.cpp` [src/parakeet.cpp:1-219]()

---

## 2. Processing Flow and API Pipeline

The Parakeet ASR pipeline transforms raw audio waveform data into time-aligned text segments through a sequence of discrete steps:

1. **Audio Preprocessing**: Raw PCM samples are converted into a 128-bin log-mel spectrogram via `parakeet_pcm_to_mel()` or populated directly using `parakeet_set_mel()` [include/parakeet.h:103-132]().
2. **Encoder Execution**: The spectrogram frames are processed by the Parakeet encoder network using `parakeet_encode()` [include/parakeet.h:137-147](), which supports local attention windows configured by `PARAKEET_LOCAL_ATTN_THRESHOLD` and `PARAKEET_LOCAL_ATTN_WINDOW` [src/parakeet.cpp:136-142]().
3. **Chunk Decoding and Transduction**: The transducer maps encoder outputs to token sequences using duration predictions.

```mermaid
graph TD
    RawAudio["PCMFloatSamples"] --> MelConv["parakeet_pcm_to_mel"]
    MelConv --> MelSpec["parakeet_mel"]
    MelSpec --> Encoder["parakeet_encode"]
    Encoder --> ChunkExec["parakeet_chunk"]
    ChunkExec --> Tokens["parakeet_token_data"]

    subgraph Pipeline_Mapping ["Code Entity Pipeline"]
        MelConv
        MelSpec
        Encoder
        ChunkExec
        Tokens
    end

    style RawAudio stroke:#333,stroke-width:1px
    style MelConv stroke:#333,stroke-width:1px
    style MelSpec stroke:#333,stroke-width:1px
    style Encoder stroke:#333,stroke-width:1px
    style ChunkExec stroke:#333,stroke-width:1px
    style Tokens stroke:#333,stroke-width:1px
```
Sources: `include/parakeet.h` [include/parakeet.h:103-164](), `src/parakeet.cpp` [src/parakeet.cpp:136-219]()

---

## 3. CLI, Quantization Tools, and Model Conversion

Parakeet integration includes dedicated standalone binaries for inference and weight quantization:

- **`parakeet-cli`**: Located in `examples/parakeet-cli/parakeet-cli.cpp`, it processes command-line audio files using flags such as `-m` (model path), `-t` (threads), `-ng` (disable GPU), and `-ps` (print segments) [examples/parakeet-cli/README.md:18-31]().
- **`parakeet-quantize`**: Located in `examples/parakeet-quantize/parakeet-quantize.cpp`, it applies GGML quantization formats to Parakeet GGUF models.
- **Python Conversion Script**: `models/convert-parakeet-to-ggml.py` converts native Hugging Face checkpoints (e.g., `nvidia/parakeet-tdt-0.6b-v3`) into compatible GGML binary formats [examples/parakeet-cli/README.md:93-104]().

Sources: `examples/parakeet-cli/README.md` [examples/parakeet-cli/README.md:1-106](), `examples/parakeet-cli/parakeet-cli.cpp` (), `examples/parakeet-quantize/parakeet-quantize.cpp` ()

---

## 4. Testing Infrastructure

The test suite validates Parakeet model loading, state management, and negative error conditions (such as invalid model structures) [tests/test-parakeet.cpp:62-126]().

- **`test-parakeet`**: Defined in `tests/test-parakeet.cpp`, this test executes `test_valid_model()` to verify end-to-end chunk processing [tests/test-parakeet.cpp:74-111]() and `test_invalid_model_load()` to confirm failure handling with malformed files (`PARAKEET_BAD_MODEL_PATH`) [tests/test-parakeet.cpp:62-72]().
- **CMake Integration**: Registered in `tests/CMakeLists.txt` using model paths pointing to `for-tests-ggml-parakeet-tdt.bin` and `for-tests-ggml-parakeet-tdt-bad-nfft0.bin` [tests/CMakeLists.txt:140-149]().

Sources: `tests/test-parakeet.cpp` [tests/test-parakeet.cpp:1-126](), `tests/CMakeLists.txt` [tests/CMakeLists.txt:140-149]()

---

# Page: Applications

# Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/bench.wasm/README.md](examples/bench.wasm/README.md)
- [examples/bench/bench.cpp](examples/bench/bench.cpp)
- [examples/cli/cli.cpp](examples/cli/cli.cpp)
- [examples/command.wasm/README.md](examples/command.wasm/README.md)
- [examples/command/README.md](examples/command/README.md)
- [examples/command/command.cpp](examples/command/command.cpp)
- [examples/common.cpp](examples/common.cpp)
- [examples/common.h](examples/common.h)
- [examples/lsp/README.md](examples/lsp/README.md)
- [examples/lsp/lsp.cpp](examples/lsp/lsp.cpp)
- [examples/server/CMakeLists.txt](examples/server/CMakeLists.txt)
- [examples/server/README.md](examples/server/README.md)
- [examples/server/bench.js](examples/server/bench.js)
- [examples/server/httplib.h](examples/server/httplib.h)
- [examples/server/server.cpp](examples/server/server.cpp)
- [examples/stream.wasm/README.md](examples/stream.wasm/README.md)
- [examples/stream/README.md](examples/stream/README.md)
- [examples/stream/stream.cpp](examples/stream/stream.cpp)
- [examples/sycl/README.md](examples/sycl/README.md)
- [examples/talk-llama/README.md](examples/talk-llama/README.md)
- [examples/talk-llama/talk-llama.cpp](examples/talk-llama/talk-llama.cpp)
- [examples/wchess/wchess.cmd/wchess.cmd.cpp](examples/wchess/wchess.cmd/wchess.cmd.cpp)
- [examples/whisper.wasm/README.md](examples/whisper.wasm/README.md)

</details>



## Purpose and Scope

This page documents the application ecosystem built on top of the `whisper.cpp` library. It covers the command-line tools, servers, real-time applications, and specialized integrations that demonstrate practical uses of speech recognition and AI capabilities.

For information about:
- **Mobile platform integration** (iOS/Android), see [Mobile Integration](#3.6)
- **Language bindings** (JavaScript, Python, Go, Ruby, Java), see [Language Bindings](#3.7)
- **Model management and conversion**, see [Model Management](#5)
- **Core transcription pipeline**, see [Core Transcription Pipeline](#2.1)

---

## Application Architecture Overview

The application layer sits atop the core library, utilizing common utility libraries for audio handling, parameter parsing, and output formatting.

Title: Application Dependency Graph
```mermaid
graph TB
    subgraph "User Interfaces"
        CLI["whisper-cli<br/>(examples/cli/cli.cpp)"]
        Bench["whisper-bench<br/>(examples/bench/bench.cpp)"]
        Stream["whisper-stream<br/>(examples/stream/stream.cpp)"]
        Command["whisper-command<br/>(examples/command/command.cpp)"]
        Server["whisper-server<br/>(examples/server/server.cpp)"]
        TalkLlama["talk-llama<br/>(examples/talk-llama/talk-llama.cpp)"]
        LSP["lsp-server<br/>(examples/lsp/lsp.cpp)"]
        WChess["wchess<br/>(examples/wchess)"]
    end
    
    subgraph "Support Libraries"
        Common["common<br/>(examples/common.cpp)"]
        CommonSDL["common-sdl<br/>(examples/common-sdl.cpp)"]
        CommonWhisper["common-whisper<br/>(examples/common-whisper.cpp)"]
        GrammarParser["grammar-parser<br/>(examples/grammar-parser.cpp)"]
    end
    
    subgraph "Core Library"
        WhisperAPI["whisper.h/whisper.cpp<br/>Main API"]
    end
    
    CLI --> Common
    CLI --> CommonWhisper
    CLI --> GrammarParser
    
    Bench --> WhisperAPI
    
    Stream --> Common
    Stream --> CommonSDL
    Stream --> CommonWhisper
    
    Command --> Common
    Command --> CommonSDL
    Command --> GrammarParser
    
    Server --> Common
    Server --> CommonWhisper
    
    TalkLlama --> Common
    TalkLlama --> CommonSDL
    TalkLlama --> CommonWhisper
    
    LSP --> Common
    LSP --> CommonSDL
    
    WChess --> CommonSDL
    
    Common --> WhisperAPI
    CommonWhisper --> WhisperAPI
```

Sources: [examples/cli/cli.cpp:1-10](), [examples/server/server.cpp:1-6](), [examples/stream/stream.cpp:5-8]()

---

## 3.1. Command Line Interface

The primary batch transcription tool (`whisper-cli`) processes audio files and outputs transcriptions in various standard formats such as plain text, WebVTT, SubRip, JSON, CSV, and LRC. It relies on `whisper_params` configuration structures [examples/cli/cli.cpp:35-115]() and helper utilities in `examples/common.cpp` and `examples/common-whisper.h` to parse inputs, manage threads, and invoke `whisper_full()`.

For details, see [Command Line Interface](#3.1).

Sources: [examples/cli/cli.cpp:35-115](), [examples/cli/cli.cpp:132-174]()

---

## 3.2. HTTP Server

The HTTP API server (`whisper-server`) provides endpoints such as `/inference` and `/load` for processing audio files remotely using `httplib.h` and `nlohmann::json` (`json.hpp`) [examples/server/server.cpp:1-70](). It supports concurrent request handling, optional FFmpeg audio conversion, and various response formats including JSON and transcription subtitles.

For details, see [HTTP Server](#3.2).

Sources: [examples/server/server.cpp:1-70](), [examples/server/server.cpp:72-131]()

---

## 3.3. Streaming Applications

Real-time audio transcription tools like `whisper-stream` and `lsp` capture live microphone input utilizing SDL2 audio capture (`common-sdl.h`) [examples/stream/stream.cpp:5-8](). They process audio in sliding windows with configurable step sizes and integrate Voice Activity Detection (VAD) thresholds (`vad_thold`) to trigger transcription dynamically [examples/stream/stream.cpp:18-44]().

For details, see [Streaming Applications](#3.3).

Sources: [examples/stream/stream.cpp:1-44](), [examples/stream/README.md:1-30]()

---

## 3.4. Voice Command Mode

Applications like `whisper-command` and `wchess` provide grammar-constrained voice command recognition. They use GBNF grammar files parsed by `grammar_parser` to restrict decoder outputs to valid command syntax and apply grammar penalties during sampling [examples/command/command.cpp:25-57]().

For details, see [Voice Command Mode](#3.4).

Sources: [examples/command/command.cpp:25-57](), [examples/command/command.cpp:61-100]()

---

## 3.5. Talk-LLaMA Integration

The `talk-llama` application integrates Whisper speech recognition with LLaMA language model generation (`llama.h`) for conversational AI [examples/talk-llama/talk-llama.cpp:4-93](). Voice input is transcribed by Whisper, passed as a prompt to the LLaMA context, and optionally converted back to speech via external text-to-speech helpers.

For details, see [Talk-LLaMA Integration](#3.5).

Sources: [examples/talk-llama/talk-llama.cpp:4-93]()

---

## 3.6. Mobile Integration

`whisper.cpp` provides mobile example applications for iOS (Objective-C and SwiftUI) and Android (Kotlin and Java JNI), leveraging XCFramework builds and platform-specific optimizations to run efficient inference on mobile hardware.

For details, see [Mobile Integration](#3.6).

Sources: [examples/whisper.wasm/README.md:1-15]()

---

## 3.7. Language Bindings

The framework exposes language bindings and addons for JavaScript/WASM, Ruby, Go, Java, and Node.js. These bindings wrap the core C API (`whisper.h`) to allow integration into diverse application runtimes and web browsers.

For details, see [Language Bindings](#3.7).

Sources: [examples/whisper.wasm/README.md:1-25]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmake/DefaultTargetOptions.cmake](cmake/DefaultTargetOptions.cmake)
- [cmake/FindFFmpeg.cmake](cmake/FindFFmpeg.cmake)
- [cmake/whisper-config.cmake.in](cmake/whisper-config.cmake.in)
- [examples/bench/bench.cpp](examples/bench/bench.cpp)
- [examples/cli/cli.cpp](examples/cli/cli.cpp)
- [examples/command/command.cpp](examples/command/command.cpp)
- [examples/common-whisper.cpp](examples/common-whisper.cpp)
- [examples/common-whisper.h](examples/common-whisper.h)
- [examples/common.cpp](examples/common.cpp)
- [examples/common.h](examples/common.h)
- [examples/ffmpeg-transcode.cpp](examples/ffmpeg-transcode.cpp)
- [examples/lsp/lsp.cpp](examples/lsp/lsp.cpp)
- [examples/server/CMakeLists.txt](examples/server/CMakeLists.txt)
- [examples/server/README.md](examples/server/README.md)
- [examples/server/bench.js](examples/server/bench.js)
- [examples/server/httplib.h](examples/server/httplib.h)
- [examples/server/server.cpp](examples/server/server.cpp)
- [examples/stream/stream.cpp](examples/stream/stream.cpp)
- [examples/talk-llama/talk-llama.cpp](examples/talk-llama/talk-llama.cpp)
- [examples/wchess/wchess.cmd/wchess.cmd.cpp](examples/wchess/wchess.cmd/wchess.cmd.cpp)
- [samples/.gitignore](samples/.gitignore)
- [samples/jfk.mp3](samples/jfk.mp3)
- [tests/test-common-utf8.cpp](tests/test-common-utf8.cpp)

</details>



## Purpose and Scope

This section documents the `whisper-cli` tool for batch speech transcription, its configuration parameters, output formats, and the shared helper libraries in `examples/common` and `examples/common-whisper`. It also covers companion applications built on the same architecture, including `whisper-server`, `whisper-stream`, `whisper-command`, `whisper-bench`, and `talk-llama`.

Sources: [examples/cli/cli.cpp:35-115](), [examples/common-whisper.cpp:78-163]()

## CLI Application Architecture & Code Mapping

The whisper.cpp project provides multiple command-line applications, each designed for specific speech recognition scenarios. All CLI tools share a common parameter structure (`whisper_params`) and follow consistent patterns for audio processing and model loading via the underlying C API (`whisper.h`).

Below is a diagram bridging natural language tool concepts to their corresponding code entities:

Title: Natural Language Space to Code Entities: CLI Applications
```mermaid
graph TB
    subgraph "Natural_Language_Space"
        NL_Batch[""Batch Transcription CLI""]
        NL_Server[""HTTP Server API""]
        NL_Stream[""Real-time Stream Capture""]
        NL_Command[""Voice Command GBNF""]
        NL_Bench[""Performance Benchmarking""]
    end

    subgraph "Code_Entity_Space"
        Code_CLI[""examples/cli/cli.cpp: main()""]
        Code_Server[""examples/server/server.cpp: main()""]
        Code_Stream[""examples/stream/stream.cpp: main()""]
        Code_Command[""examples/command/command.cpp: main()""]
        Code_Bench[""examples/bench/bench.cpp: main()""]
        
        Params[""struct whisper_params""]
        Parser[""whisper_params_parse()""]
        API[""whisper.h / whisper_context""]
    end

    NL_Batch --> Code_CLI
    NL_Server --> Code_Server
    NL_Stream --> Code_Stream
    NL_Command --> Code_Command
    NL_Bench --> Code_Bench

    Code_CLI --> Params
    Code_Server --> Params
    Code_Stream --> Params
    Code_Command --> Params
    Code_Bench --> Params

    Params --> Parser
    Code_CLI --> API
    Code_Server --> API
    Code_Stream --> API
    Code_Command --> API
    Code_Bench --> API
```

Sources: [examples/cli/cli.cpp:35-115](), [examples/server/server.cpp:72-131](), [examples/stream/stream.cpp:18-44](), [examples/command/command.cpp:25-57](), [examples/bench/bench.cpp:9-17]()

## Main CLI Application (`whisper-cli`)

The primary command-line tool is `whisper-cli`, implemented in `examples/cli/cli.cpp`. This application processes one or more audio files and produces transcriptions in plain text, VTT, SRT, JSON, CSV, and LRC formats.

### Parameter Structure

The CLI applications use a local `whisper_params` structure to manage configuration flags:

| Parameter Category | Key Options | Description |
|-------------------|-------------|-------------|
| **Threading** | `n_threads`, `n_processors` | CPU parallelization control [examples/cli/cli.cpp:36-37]() |
| **Audio Processing** | `offset_t_ms`, `duration_ms`, `audio_ctx` | Audio segmentation and context windowing [examples/cli/cli.cpp:38-46]() |
| **Decoding** | `best_of`, `beam_size`, `temperature` | Inference strategy parameters [examples/cli/cli.cpp:44-54]() |
| **Output Formats** | `output_txt`, `output_vtt`, `output_srt`, `output_jsn` | File format selection toggles [examples/cli/cli.cpp:63-70]() |
| **Language** | `language`, `translate`, `detect_language` | Language processing options [examples/cli/cli.cpp:57-58](), [examples/cli/cli.cpp:84]() |
| **Hardware** | `use_gpu`, `flash_attn`, `gpu_device` | Hardware backend acceleration settings [examples/cli/cli.cpp:78-80]() |

Sources: [examples/cli/cli.cpp:35-115]()

### CLI Processing Flow

Title: Whisper CLI Execution Pipeline
```mermaid
graph TD
    Start[""main() - examples/cli/cli.cpp""] --> LoadBackends[""ggml_backend_load_all() - whisper.h""]
    LoadBackends --> ParseArgs[""whisper_params_parse() - examples/cli/cli.cpp""]
    ParseArgs --> InitContext[""whisper_init_from_file_with_params() - whisper.h""]
    
    InitContext --> ProcessFiles{""for each fname_inp - examples/cli/cli.cpp""}
    
    ProcessFiles --> ReadAudio[""read_audio_data() - examples/common-whisper.cpp""]
    ReadAudio --> SetupParams[""whisper_full_default_params() - whisper.h""]
    SetupParams --> RunInference[""whisper_full() - whisper.h""]
    RunInference --> OutputResults[""Output Formatting (txt, srt, vtt, jsn)""]
    
    OutputResults --> ProcessFiles
    ProcessFiles --> Cleanup[""whisper_free() - whisper.h""]
```

Sources: [examples/cli/cli.cpp:132-218](), [examples/common-whisper.cpp:78-163]()

### Usage Examples

The main CLI application supports batching audio files and generating various output formats:

```bash
# Basic transcription
./whisper-cli -m models/ggml-base.en.bin -f audio.wav

# Multiple output formats
./whisper-cli -m models/ggml-base.en.bin -f audio.wav --output-txt --output-srt --output-vtt

# Translation to English from French input
./whisper-cli -m models/ggml-base.bin -l fr --translate -f french_audio.wav

# GPU acceleration with custom thread and beam size parameters
./whisper-cli -m models/ggml-base.bin -f audio.wav --flash-attn -t 8 --beam-size 5
```

Sources: [examples/cli/cli.cpp:150-218]()

## Specialized CLI Applications

### Real-time Stream Processing

The `whisper-stream` application (`examples/stream/stream.cpp`) provides real-time audio transcription from microphone input using SDL2 audio capture.

- **Audio Capture**: Utilizes `audio_async` for non-blocking capture [examples/stream/stream.cpp:121]().
- **Sliding Windows**: Configurable step size (`step_ms`) and audio buffer length (`length_ms`) [examples/stream/stream.cpp:20-21]().
- **Context Preservation**: Maintains context across chunks when `--keep-context` (`-kc`) is enabled [examples/stream/stream.cpp:34]().

Sources: [examples/stream/stream.cpp:1-115]()

### Voice Command Recognition

The `whisper-command` application (`examples/command/command.cpp`) recognizes short voice commands constrained by GBNF grammars.

- **High-pass Filtering**: Applies frequency cutoff (`freq_thold`) to suppress background noise [examples/command/command.cpp:34]().
- **Grammar Penalties**: Constrains output tokens using grammar parser states and `grammar_penalty` [examples/command/command.cpp:36]().

Sources: [examples/command/command.cpp:25-57]()

### HTTP Server

The `whisper-server` application (`examples/server/server.cpp`) exposes a REST API via `httplib`.

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/inference` | POST | Transcribe uploaded audio files with multipart form parameters [examples/server/README.md:75-85]() |
| `/load` | POST | Dynamically load a different model file at runtime [examples/server/README.md:87-92]() |
| `/` | GET | Serve the static web frontend from `public_path` [examples/server/server.cpp:60]() |

Sources: [examples/server/server.cpp:57-131](), [examples/server/README.md:73-93]()

### Benchmarking Tool

The `whisper-bench` application (`examples/bench/bench.cpp`) evaluates performance across distinct execution modes (`--what`):
- **Mode 0**: Full Whisper encoder and decoder pipeline [examples/bench/bench.cpp:11]().
- **Mode 1**: Memory copy bandwidth (`memcpy`) [examples/bench/bench.cpp:11]().
- **Mode 2**: Matrix multiplication performance (`ggml_mul_mat`) [examples/bench/bench.cpp:11]().

Sources: [examples/bench/bench.cpp:9-61]()

### Talk-LLaMA Integration

The `talk-llama` application (`examples/talk-llama/talk-llama.cpp`) combines whisper.cpp speech recognition with llama.cpp language model generation and text-to-speech output [examples/talk-llama/talk-llama.cpp:1-93]().

Sources: [examples/talk-llama/talk-llama.cpp:56-142]()

## Shared Helper Library (`examples/common` & `examples/common-whisper`)

The helper libraries provide robust audio loading, decoding, and writing utilities.

Title: Natural Language Space to Code Entities: Audio Pipeline
```mermaid
graph TB
    subgraph "Natural_Language_Space"
        NL_ReadAudio[""Audio File Reading & Demuxing""]
        NL_Miniaudio[""Miniaudio File Decoding""]
        NL_FFmpeg[""FFmpeg Fallback Transcoding""]
        NL_WavWrite[""WAV File Serialization""]
    end

    subgraph "Code_Entity_Space"
        Code_ReadAudio[""read_audio_data() - examples/common-whisper.cpp""]
        Code_Decoder[""ma_decoder - miniaudio.h""]
        Code_FFmpeg[""ffmpeg_decode_audio() - examples/ffmpeg-transcode.cpp""]
        Code_WavWriter[""class wav_writer - examples/common.h""]
    end

    NL_ReadAudio --> Code_ReadAudio
    NL_Miniaudio --> Code_Decoder
    NL_FFmpeg --> Code_FFmpeg
    NL_WavWrite --> Code_WavWriter

    Code_ReadAudio --> Code_Decoder
    Code_ReadAudio --> Code_FFmpeg
```

Sources: [examples/common-whisper.cpp:78-163](), [examples/common.h:138-187](), [examples/ffmpeg-transcode.cpp:45-194]()

### Audio Loading (`read_audio_data`)
The `read_audio_data` function in `examples/common-whisper.cpp` reads audio from files or standard input (`-`), first attempting decoding via `miniaudio` and falling back to FFmpeg if enabled [examples/common-whisper.cpp:78-163]().

### WAV Writer (`wav_writer`)
The `wav_writer` class in `examples/common.h` serializes normalized floating-point PCM audio frames into standard 16-bit PCM WAV files [examples/common.h:138-187]().

Sources: [examples/common-whisper.cpp:78-163](), [examples/common.h:138-187](), [examples/ffmpeg-transcode.cpp:45-194]()

## Voice Activity Detection (VAD) Integration

Real-time and batch CLI applications incorporate Voice Activity Detection to segment audio and trigger transcription only upon speech detection.

| VAD Parameter | Default | Purpose |
|---------------|---------|---------|
| `vad_threshold` | 0.5 | Speech detection sensitivity threshold [examples/cli/cli.cpp:109]() |
| `vad_min_speech_duration_ms` | 250 | Minimum duration (ms) required to qualify as speech [examples/cli/cli.cpp:110]() |
| `vad_min_silence_duration_ms` | 100 | Silence duration (ms) required to split segments [examples/cli/cli.cpp:111]() |
| `vad_samples_overlap` | 0.1 | Overlap duration between consecutive VAD audio windows [examples/cli/cli.cpp:114]() |

Sources: [examples/cli/cli.cpp:107-115](), [examples/server/server.cpp:123-131](), [examples/stream/stream.cpp:28-29]()

---

# Page: HTTP Server

# HTTP Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/bench/bench.cpp](examples/bench/bench.cpp)
- [examples/cli/cli.cpp](examples/cli/cli.cpp)
- [examples/command/command.cpp](examples/command/command.cpp)
- [examples/common.cpp](examples/common.cpp)
- [examples/common.h](examples/common.h)
- [examples/lsp/lsp.cpp](examples/lsp/lsp.cpp)
- [examples/server/CMakeLists.txt](examples/server/CMakeLists.txt)
- [examples/server/README.md](examples/server/README.md)
- [examples/server/bench.js](examples/server/bench.js)
- [examples/server/httplib.h](examples/server/httplib.h)
- [examples/server/server.cpp](examples/server/server.cpp)
- [examples/stream/stream.cpp](examples/stream/stream.cpp)
- [examples/talk-llama/talk-llama.cpp](examples/talk-llama/talk-llama.cpp)
- [examples/wchess/wchess.cmd/wchess.cmd.cpp](examples/wchess/wchess.cmd/wchess.cmd.cpp)

</details>



## Purpose and Scope

The HTTP Server (`whisper-server`) provides a REST API for speech transcription, exposing Whisper functionality through HTTP endpoints. It enables batch processing of audio files via HTTP requests and supports OpenAI-compatible API endpoints for easy integration with existing tools. The implementation is found in [examples/server/server.cpp]().

For real-time streaming transcription, see [Streaming Applications](#3.3). For command-line batch processing, see [Command Line Interface](#3.1).

Sources: [examples/server/server.cpp:1-50](), [examples/server/README.md:1-5](), [examples/server/CMakeLists.txt:1-15]()

---

## Architecture Overview

The server is built on the `httplib` HTTP library included via [examples/server/server.cpp:5]() and implements a single-instance inference model with mutex-based request serialization. It supports audio format conversion via FFmpeg and provides multiple output formats compatible with OpenAI's Whisper API specification.

### Code Entity Mapping

| System Concept | Code Entity / Function | File Path |
|:---|:---|:---|
| HTTP Engine | `httplib::Server` | [examples/server/server.cpp:621-625]() |
| Inference Mutex | `whisper_mutex` | [examples/server/server.cpp:627-628]() |
| Request Parameter Parser | `get_req_parameters()` | [examples/server/server.cpp:483-520]() |
| Core Transcription | `whisper_full()` | [examples/server/server.cpp:924-935]() |
| Audio File Writer | `wav_writer` / `save_wav_to_file()` | [examples/common.h:138-187]() |

### Architecture Diagram (Natural Language to Code Entity Space)

Title: "Whisper Server Architecture and Code Entities"

```mermaid
graph TB
    subgraph "HTTP_Layer"
        HTTPLib["httplib::Server<br/>HTTP Request Handler"]
        Routes["Route Handlers<br/>/inference, /, /load"]
    end
    
    subgraph "Request_Processing"
        Parser["get_req_parameters()<br/>Parse Multipart Request"]
        AudioConv["convert_to_wav()<br/>FFmpeg Audio Conversion"]
        TempFile["generate_temp_filename()<br/>Temporary File Management"]
    end
    
    subgraph "Inference_Layer"
        Mutex["whisper_mutex<br/>std::mutex"]
        WhisperCtx["whisper_context*<br/>Loaded Model"]
        FullParams["whisper_full_params<br/>Inference Configuration"]
    end
    
    subgraph "Output_Generation"
        Formatter["Output Formatters"]
        JSONFormat["json_format<br/>output_json()"]
        TextFormat["text_format<br/>output_str()"]
        SRTFormat["srt_format<br/>output_srt()"]
        VTTFormat["vtt_format<br/>output_vtt()"]
    end
    
    HTTPLib --> Routes
    Routes --> Parser
    Parser --> TempFile
    TempFile --> AudioConv
    AudioConv --> Mutex
    Mutex --> WhisperCtx
    WhisperCtx --> FullParams
    FullParams --> Formatter
    Formatter --> JSONFormat
    Formatter --> TextFormat
    Formatter --> SRTFormat
    Formatter --> VTTFormat
```

Sources: [examples/server/server.cpp:483-628](), [examples/server/server.cpp:920-1030]()

---

## Server Initialization and State

The server manages its state through atomic flags and context initialization. It transitions from a loading state (`SERVER_STATE_LOADING_MODEL`) to a ready state (`SERVER_STATE_READY`) once the model weights are successfully loaded into memory via `whisper_init_from_file_with_params()`.

Title: "Server Initialization State Flow"

```mermaid
graph LR
    subgraph "Startup_Sequence"
        Init["main()<br/>Parse Arguments"]
        LoadModel["whisper_init_from_file_with_params()<br/>Load Model"]
        State["server_state<br/>SERVER_STATE_LOADING_MODEL"]
        Ready["SERVER_STATE_READY"]
        Listen["svr->listen()<br/>Start HTTP Server"]
    end
    
    Init --> LoadModel
    LoadModel --> State
    State --> Ready
    Ready --> Listen
```

The server uses an atomic state enum to track readiness [examples/server/server.cpp:29-32]():

| State | Value | Description |
|:---|:---|:---|
| `SERVER_STATE_LOADING_MODEL` | 0 | Server is starting up, model not fully loaded yet [examples/server/server.cpp:30]() |
| `SERVER_STATE_READY` | 1 | Server is ready and model is loaded [examples/server/server.cpp:31]() |

Sources: [examples/server/server.cpp:29-32](), [examples/server/server.cpp:703-715](), [examples/server/server.cpp:1063-1080]()

---

## Configuration Structures

### Server Parameters

The `server_params` structure [examples/server/server.cpp:57-70]() controls HTTP server behavior:

| Field | Type | Default | Description |
|:---|:---|:---|:---|
| `hostname` | `std::string` | "127.0.0.1" | Server bind address [examples/server/server.cpp:59]() |
| `port` | `int32_t` | 8080 | Server port [examples/server/server.cpp:65]() |
| `public_path` | `std::string` | "examples/server/public" | Static file directory [examples/server/server.cpp:60]() |
| `inference_path` | `std::string` | "/inference" | Inference endpoint path [examples/server/server.cpp:62]() |
| `read_timeout` | `int32_t` | 600 | Read timeout in seconds [examples/server/server.cpp:66]() |
| `write_timeout` | `int32_t` | 600 | Write timeout in seconds [examples/server/server.cpp:67]() |
| `ffmpeg_converter` | `bool` | false | Enable FFmpeg audio conversion [examples/server/server.cpp:69]() |

### Whisper Parameters

The `whisper_params` structure [examples/server/server.cpp:72-131]() configures transcription behavior, including hardware acceleration options like `use_gpu` and `flash_attn` [examples/server/server.cpp:105-106]().

Sources: [examples/server/server.cpp:57-131]()

---

## HTTP Endpoints

### Inference Endpoint (`POST /inference`)

The primary endpoint for transcription. It handles `multipart/form-data` requests containing the audio file and transcription settings [examples/server/README.md:77-85]().

Title: "Inference Request Handling Sequence"

```mermaid
sequenceDiagram
    participant Client
    participant Server as server.cpp
    participant Mutex as whisper_mutex
    participant Whisper as whisper_full()
    participant FFmpeg as convert_to_wav()
    
    Client->>Server: POST /inference<br/>multipart/form-data
    Server->>Server: get_req_parameters()<br/>Extract file and params
    
    alt FFmpeg Enabled
        Server->>FFmpeg: convert_to_wav()<br/>Transcode to 16kHz WAV
    end
    
    Server->>Mutex: lock_guard<whisper_mutex>
    Mutex->>Whisper: whisper_full()<br/>Run Inference
    Whisper->>Server: Transcription Result
    Server->>Mutex: Release Lock
    Server->>Server: Format Output<br/>(json/text/srt/vtt)
    Server->>Client: HTTP Response<br/>Content
```

Sources: [examples/server/server.cpp:805-952](), [examples/server/README.md:73-86]()

### Model Management (`POST /load`)

Allows hot-swapping models without restarting the server. It calls `whisper_free()` on the current context before initializing a new one from the provided path [examples/server/server.cpp:1053-1060]().

Sources: [examples/server/server.cpp:1053-1060](), [examples/server/README.md:87-93]()

---

## Audio Processing Pipeline

### File Upload and Conversion

The server requires 16kHz mono PCM audio. If `--convert` is enabled, it uses FFmpeg to normalize input files [examples/server/README.md:52]().

Title: "Audio Processing Pipeline Data Flow"

```mermaid
graph TB
    Upload["MultipartFormData<br/>audio_file"]
    CheckFFmpeg{"ffmpeg_converter<br/>enabled?"}
    TempFile["generate_temp_filename()<br/>Create .wav file"]
    WriteFile["Write audio_file.content<br/>to temp file"]
    ConvertWAV["convert_to_wav()<br/>ffmpeg -ar 16000 -ac 1"]
    ReadWAV["read_wav()<br/>Load PCM data"]
    Cleanup["remove(temp_filename)"]
    Process["whisper_full()<br/>Process audio"]
    
    Upload --> CheckFFmpeg
    CheckFFmpeg -->|Yes| TempFile
    CheckFFmpeg -->|No| ReadWAV
    TempFile --> WriteFile
    WriteFile --> ConvertWAV
    ConvertWAV --> ReadWAV
    ReadWAV --> Process
    Process --> Cleanup
```

Sources: [examples/server/server.cpp:301-345](), [examples/server/server.cpp:829-867]()

---

## Concurrency and Serialization

The server uses a **mutex-based serialization** approach to handle concurrent requests. While the underlying HTTP server (`httplib::Server`) handles connections in multiple threads, access to the shared `whisper_context` instance is guarded by `whisper_mutex` to prevent data corruption and race conditions during inference [examples/server/server.cpp:627]().

Title: "Request Serialization and Thread Safety"

```mermaid
graph LR
    subgraph "Request_Handling"
        R1["Request 1"]
        R2["Request 2"]
        R3["Request 3"]
    end
    
    subgraph "Mutex_Serialization"
        Mutex["std::mutex<br/>whisper_mutex"]
        Guard["std::lock_guard"]
    end
    
    subgraph "Inference_Engine"
        Ctx["whisper_context*<br/>Single Instance"]
        Full["whisper_full()"]
    end
    
    R1 --> Guard
    R2 --> Guard
    R3 --> Guard
    Guard --> Mutex
    Mutex --> Ctx
    Ctx --> Full
```

Sources: [examples/server/server.cpp:627](), [examples/server/server.cpp:807]()

---

## Output Formats

The server supports multiple output formats specified via the `response_format` request parameter [examples/server/server.cpp:37-41]():

| Format | Description | Implementation Function |
|:---|:---|:---|
| `json` | Simple JSON text object | [examples/server/server.cpp:1006-1013]() |
| `verbose_json` | Detailed segments and tokens | [examples/server/server.cpp:953-1004]() |
| `text` | Raw transcribed text | [examples/server/server.cpp:1015-1018]() |
| `srt` | SubRip subtitle format | [examples/server/server.cpp:1020-1023]() |
| `vtt` | WebVTT subtitle format | [examples/server/server.cpp:1025-1028]() |

Sources: [examples/server/server.cpp:37-41](), [examples/server/server.cpp:953-1028]()

---

## Signal Handling and Shutdown

Graceful shutdown is managed via `signal_handler`. It uses an `std::atomic_flag` (`is_terminating`) to detect repeated interrupt signals (Ctrl+C), allowing a controlled shutdown on the first signal and an immediate force termination `exit(1)` on a second interrupt [examples/server/server.cpp:43-55]().

Sources: [examples/server/server.cpp:43-55](), [examples/server/server.cpp:1086-1100]()

---

# Page: Streaming Applications

# Streaming Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/go/doc.go](bindings/go/doc.go)
- [bindings/java/README.md](bindings/java/README.md)
- [examples/bench/CMakeLists.txt](examples/bench/CMakeLists.txt)
- [examples/bench/README.md](examples/bench/README.md)
- [examples/bench/bench.cpp](examples/bench/bench.cpp)
- [examples/cli/cli.cpp](examples/cli/cli.cpp)
- [examples/command.wasm/CMakeLists.txt](examples/command.wasm/CMakeLists.txt)
- [examples/command.wasm/emscripten.cpp](examples/command.wasm/emscripten.cpp)
- [examples/command/CMakeLists.txt](examples/command/CMakeLists.txt)
- [examples/command/command.cpp](examples/command/command.cpp)
- [examples/common.cpp](examples/common.cpp)
- [examples/common.h](examples/common.h)
- [examples/lsp/CMakeLists.txt](examples/lsp/CMakeLists.txt)
- [examples/lsp/lsp.cpp](examples/lsp/lsp.cpp)
- [examples/quantize/CMakeLists.txt](examples/quantize/CMakeLists.txt)
- [examples/server/CMakeLists.txt](examples/server/CMakeLists.txt)
- [examples/server/README.md](examples/server/README.md)
- [examples/server/bench.js](examples/server/bench.js)
- [examples/server/httplib.h](examples/server/httplib.h)
- [examples/server/server.cpp](examples/server/server.cpp)
- [examples/stream.wasm/CMakeLists.txt](examples/stream.wasm/CMakeLists.txt)
- [examples/stream/CMakeLists.txt](examples/stream/CMakeLists.txt)
- [examples/stream/stream.cpp](examples/stream/stream.cpp)
- [examples/talk-llama/talk-llama.cpp](examples/talk-llama/talk-llama.cpp)
- [examples/vad-speech-segments/CMakeLists.txt](examples/vad-speech-segments/CMakeLists.txt)
- [examples/vad-speech-segments/README.md](examples/vad-speech-segments/README.md)
- [examples/vad-speech-segments/speech.cpp](examples/vad-speech-segments/speech.cpp)
- [examples/wchess/wchess.cmd/wchess.cmd.cpp](examples/wchess/wchess.cmd/wchess.cmd.cpp)
- [examples/whisper.nvim/whisper.nvim](examples/whisper.nvim/whisper.nvim)
- [examples/yt-wsp.sh](examples/yt-wsp.sh)

</details>



## Purpose and Scope

This page documents the real-time streaming applications in whisper.cpp that perform continuous transcription and command recognition from microphone input. These applications capture live audio using SDL2, process it in chunks via sliding windows or Voice Activity Detection (VAD), and interface with inference models (`whisper.cpp`) with minimal latency. The primary focus is on `whisper-stream` (`examples/stream/stream.cpp`) and the LSP-integrated streaming tool (`examples/lsp/lsp.cpp`).

For batch file transcription, see [Command Line Interface](#3.1). For HTTP-based transcription services, see [HTTP Server](#3.2). For voice command recognition with grammar constraints, see [Voice Command Mode](#3.4).

Sources: [examples/stream/stream.cpp:1-115](), [examples/common.h:138-201]()

## Overview

Streaming applications enable continuous speech-to-text conversion and real-time command dispatch from microphone input. The core challenge is balancing latency, accuracy, and computational efficiency while maintaining context across audio chunks. Whisper.cpp provides helper utilities in `common-sdl.h` and `common-whisper.h` to streamline audio capture, ring buffer management, and VAD triggering.

Sources: [examples/stream/stream.cpp:1-16]()

## Architecture

The streaming system consists of three main layers: audio capture via SDL2, buffer/VAD management, and inference processing via `whisper_full()`.

```mermaid
graph TB
    subgraph "Audio Capture Layer [Natural Language to Code]"
        MIC["Microphone Hardware"]
        SDL2["SDL2 Audio System"]
        AudioAsync["audio_async Class<br/>(common-sdl.h)"]
    end
    
    subgraph "Buffer Management [Memory Space]"
        RingBuffer["Ring Buffer<br/>(SDL2 audio queue)"]
        GetMethod["audio_async::get()<br/>Extract samples"]
        PcmNew["pcmf32_new<br/>(new samples vector)"]
        PcmOld["pcmf32_old<br/>(context samples vector)"]
        PcmCombined["pcmf32<br/>(inference input vector)"]
    end
    
    subgraph "Processing Modes [Execution Flow]"
        ModeCheck{"Processing<br/>Mode?"}
        SlidingWindow["Sliding Window Mode<br/>(step_ms > 0)"]
        VADMode["VAD Mode / LSP<br/>(step_ms <= 0)"]
    end
    
    subgraph "Whisper Inference [Code Entity Space]"
        FullParams["whisper_full_params<br/>(whisper.h)"]
        WhisperFull["whisper_full()<br/>(whisper.h)"]
        Segments["Segment Extraction<br/>whisper_full_get_segment_text()"]
    end
    
    MIC --> SDL2
    SDL2 --> AudioAsync
    AudioAsync --> RingBuffer
    RingBuffer --> GetMethod
    GetMethod --> PcmNew
    PcmOld --> PcmCombined
    PcmNew --> PcmCombined
    
    PcmCombined --> ModeCheck
    ModeCheck -->|"step_ms > 0"| SlidingWindow
    ModeCheck -->|"step_ms <= 0"| VADMode
    
    SlidingWindow --> FullParams
    VADMode --> FullParams
    
    FullParams --> WhisperFull
    WhisperFull --> Segments
```

**Figure 1: Streaming Application Architecture (Natural Language to Code Space)**

Sources: [examples/stream/stream.cpp:18-44]()

## Audio Capture System

### SDL2 Integration

The `audio_async` class wraps SDL2 audio capture functionality to provide a thread-safe interface for continuous audio recording at 16kHz mono.

| Component | Description | Key Methods / Structs |
|-----------|-------------|-----------------------|
| `audio_async` | Asynchronous audio capture wrapper | `init()`, `resume()`, `pause()`, `get()`, `clear()` |
| SDL2 audio device | Hardware audio interface | Opened via `SDL_OpenAudioDevice()` |
| Ring buffer | Circular audio queue | Managed internally by SDL2 queue callbacks |

The initialization sequence sets up capture parameters and initializes the asynchronous queue:

```cpp
// 1. Define command-line parameter structures
struct whisper_params params;

// 2. Initialize audio capture object
// audio_async audio(params.length_ms); 
```

Sources: [examples/stream/stream.cpp:18-44]()

### Buffer Management

Audio samples flow through multiple buffers during sliding window or VAD processing:

```mermaid
graph LR
    subgraph "Code Entity Space: Buffer Flow"
        Old1["pcmf32_old<br/>(Previous Audio Buffer)"]
        Capture["audio.get(step_ms)<br/>(New Samples)"]
        Concat["Vector Concatenation<br/>old_tail + new"]
        Combined["pcmf32<br/>(Combined Chunk)"]
        Inference["whisper_full(ctx, wparams, pcm.data(), pcm.size())"]
        Old2["pcmf32_old<br/>(Update Context Window)"]
    end
    
    Old1 --> Concat
    Capture --> Concat
    Concat --> Combined
    Combined --> Inference
    Combined --> Old2
```

**Figure 2: Sliding Window Buffer Flow and Code Mapping**

Sources: [examples/stream/stream.cpp:18-44]()

## Processing Modes

### Sliding Window Mode

Sliding window mode processes audio at fixed intervals regardless of speech activity. This mode is selected when `step_ms > 0`.

**Configuration Parameters (`whisper_params`):**
- `step_ms`: Milliseconds between processing steps (default: `3000`) [examples/stream/stream.cpp:20]()
- `length_ms`: Total audio length to process (default: `10000`) [examples/stream/stream.cpp:21]()
- `keep_ms`: Audio overlap from previous iteration (default: `200`) [examples/stream/stream.cpp:22]()

Sources: [examples/stream/stream.cpp:18-44]()

### VAD (Voice Activity Detection) Mode

VAD mode processes audio only when speech is detected via energy and frequency checks (`vad_simple()`), reducing computational load and avoiding silent segments. This mode activates when `step_ms <= 0`.

Sources: [examples/stream/stream.cpp:18-44]()

## Language Server Protocol (LSP) Integration

The `lsp` streaming application extends real-time audio capture and VAD integration into an interactive JSON-based control loop suitable for editor integrations or voice-driven tooling. 

### Key Functions and Data Flow
- **`wait_for_vad()`**: Inspects incoming audio chunks from `audio_async` using timestamp JSON parameters, waiting for speech activation before extracting audio buffers for inference.
- **`commandset` and `command`**: Structures storing token sequences and plain text representations for matching grammar or command constraints.
- **JSON Output**: Communicates recognized events and state changes using `nlohmann::json` (`json.hpp`).

Sources: [examples/common.h:138-201]()

## Context Retention Mechanisms

### Prompt Token Context

The streaming application maintains transcription context by passing previously generated tokens as an initial prompt to subsequent inference calls, ensuring continuity across audio chunk boundaries.

Sources: [examples/stream/stream.cpp:18-44]()

## Audio Recording and Diarization

- **Audio Recording**: When `--save-audio` is specified, captured PCM data is streamed to disk via `wav_writer` [examples/common.h:138-201]().
- **Speaker Diarization**: When `--tinydiarize` is active, the application invokes speaker turn detection functions to identify speaker switches.

Sources: [examples/stream/stream.cpp:37](), [examples/common.h:138-201]()

## Related Applications

- **whisper-command**: Uses SDL2/VAD logic coupled with `grammar_parser` for command restriction [examples/command/command.cpp:9-12]().
- **talk-llama**: Combines streaming audio capture with LLaMA for bidirectional voice conversation.
- **whisper-server**: Exposes HTTP inference endpoints backed by VAD processing options [examples/server/server.cpp:123-130]().

Sources: [examples/command/command.cpp:9-12](), [examples/server/server.cpp:123-130]()

---

# Page: Voice Command Mode

# Voice Command Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/bench.wasm/CMakeLists.txt](examples/bench.wasm/CMakeLists.txt)
- [examples/bench.wasm/index-tmpl.html](examples/bench.wasm/index-tmpl.html)
- [examples/bench/bench.cpp](examples/bench/bench.cpp)
- [examples/cli/cli.cpp](examples/cli/cli.cpp)
- [examples/command.wasm/index-tmpl.html](examples/command.wasm/index-tmpl.html)
- [examples/command/command.cpp](examples/command/command.cpp)
- [examples/common.cpp](examples/common.cpp)
- [examples/common.h](examples/common.h)
- [examples/helpers.js](examples/helpers.js)
- [examples/lsp/lsp.cpp](examples/lsp/lsp.cpp)
- [examples/server.py](examples/server.py)
- [examples/server/CMakeLists.txt](examples/server/CMakeLists.txt)
- [examples/server/README.md](examples/server/README.md)
- [examples/server/bench.js](examples/server/bench.js)
- [examples/server/httplib.h](examples/server/httplib.h)
- [examples/server/server.cpp](examples/server/server.cpp)
- [examples/stream.wasm/emscripten.cpp](examples/stream.wasm/emscripten.cpp)
- [examples/stream.wasm/index-tmpl.html](examples/stream.wasm/index-tmpl.html)
- [examples/stream/stream.cpp](examples/stream/stream.cpp)
- [examples/talk-llama/talk-llama.cpp](examples/talk-llama/talk-llama.cpp)
- [examples/wchess/README.md](examples/wchess/README.md)
- [examples/wchess/wchess.cmd/wchess.cmd.cpp](examples/wchess/wchess.cmd/wchess.cmd.cpp)
- [examples/wchess/wchess.wasm/CMakeLists.txt](examples/wchess/wchess.wasm/CMakeLists.txt)
- [examples/wchess/wchess.wasm/index-tmpl.html](examples/wchess/wchess.wasm/index-tmpl.html)

</details>



## Purpose and Scope

The `whisper-command` (`examples/command/command.cpp`) and `wchess` (`examples/wchess/wchess.cmd/wchess.cmd.cpp`) applications implement voice command recognition with grammar-based constraints to ensure accurate detection of predefined command vocabularies. The applications use GBNF (GGML BNF) grammar specifications located in the `grammars/` directory to constrain the decoder's output space, enabling reliable command recognition from microphone input or audio streams.

Three core operation modes are supported by `whisper-command`:
1. **Command-List Mode**: Token-level probability analysis for predefined command sets loaded from file.
2. **Always-Prompt Mode**: Validated command entry requiring exact prompt phrase matching.
3. **General-Purpose Mode**: Grammar-constrained transcription with optional activation phrases.

The grammar-based approach scales down logits of non-grammar tokens (controlled by the `grammar_penalty` parameter), effectively biasing the model toward a valid command vocabulary.

Sources: [examples/command/command.cpp:1-7](), [examples/command/command.cpp:36](), [examples/command/command.cpp:89-90]()

## System Architecture

**System Architecture Diagram**

```mermaid
graph TB
    subgraph "Entry Point"
        main["main()<br/>command.cpp"]
    end
    
    subgraph "Initialization"
        backend_load["ggml_backend_load_all()<br/>command.cpp"]
        param_parse["whisper_params_parse()<br/>command.cpp"]
        lang_check["whisper_lang_id()<br/>command.cpp"]
        ctx_init["whisper_init_from_file_with_params()<br/>command.cpp"]
        grammar_parse["grammar_parser::parse()<br/>command.cpp"]
        audio_init["audio_async audio(30*1000)<br/>audio.init()<br/>command.cpp"]
    end
    
    subgraph "Mode Selection Logic"
        mode_check{{"Mode Decision<br/>command.cpp"}}
        has_commands["!params.commands.empty()"]
        has_prompt_no_grammar["!params.prompt.empty() &&<br/>params.grammar.empty()"]
    end
    
    subgraph "Execution Modes"
        cmd_list["process_command_list()<br/>command.cpp"]
        always_prompt["always_prompt_transcription()<br/>command.cpp"]
        general["process_general_transcription()<br/>command.cpp"]
    end
    
    subgraph "Core Functions"
        vad_simple["vad_simple()<br/>common.cpp"]
        audio_get["audio.get(duration_ms)<br/>SDL audio capture"]
        transcribe_fn["transcribe()<br/>command.cpp"]
        whisper_full_api["whisper_full(ctx, wparams)<br/>whisper.h"]
    end
    
    subgraph "Output"
        fprintf_console["fprintf(stdout)"]
        fout_stream["std::ofstream fout<br/>command.cpp"]
    end
    
    main --> backend_load
    backend_load --> param_parse
    param_parse --> lang_check
    lang_check --> ctx_init
    ctx_init --> grammar_parse
    grammar_parse --> audio_init
    audio_init --> mode_check
    
    mode_check -->|"has_commands"| cmd_list
    mode_check -->|"has_prompt_no_grammar"| always_prompt
    mode_check -->|"else"| general
    
    cmd_list --> audio_get
    always_prompt --> audio_get
    general --> audio_get
    
    audio_get --> vad_simple
    vad_simple --> transcribe_fn
    transcribe_fn --> whisper_full_api
    
    whisper_full_api --> fprintf_console
    whisper_full_api --> fout_stream
```

Sources: [examples/command/command.cpp:691-802](), [examples/command/command.cpp:61-100](), [examples/command/command.cpp:134-218](), [examples/command/command.cpp:786-794]()

## Operation Modes

The `whisper-command` application supports three distinct operation modes, each optimized for different voice command recognition scenarios:

| Mode | Trigger Parameter | Primary Use Case | Key Features |
|------|------------------|------------------|--------------|
| Command-List | `--commands <file>` | Predefined command sets | Token-level probability analysis, single-token decoding |
| Always-Prompt | `--prompt <phrase>` (no grammar) | Validated command entry | Requires exact prompt match before commands |
| General-Purpose | Default (or with grammar) | Free-form transcription | Optional activation phrase, continuous listening |

Sources: [examples/command/command.cpp:786-794]()

## Command-List Mode

### Overview

Command-list mode constrains recognition to a predefined set of allowed commands loaded from a text file via `params.commands` [examples/command/command.cpp:50](). This mode uses token-level probability analysis to determine the most likely command from the allowed set.

**Command-List Mode Flow Diagram**

```mermaid
graph LR
    subgraph "Initialization"
        file["Command File<br/>--commands param"]
        read["read_allowed_commands()<br/>command.cpp"]
        tokenize["whisper_tokenize()<br/>Per Command"]
        tokens_store["allowed_tokens vector"]
    end
    
    subgraph "Main Loop"
        wait["Wait for Audio"]
        vad_detect["vad_simple()<br/>Speech Detection"]
        capture["audio.get(2000 ms)"]
    end
    
    subgraph "Processing"
        whisper_decode["whisper_full()<br/>single_segment=true<br/>max_tokens=1"]
        logits["whisper_get_logits()"]
        softmax["Compute Softmax<br/>Probability Distribution"]
        prob_calc["Calculate Command<br/>Probabilities"]
    end
    
    subgraph "Output"
        sort["Sort by Probability"]
        best["Select Best Command"]
        display["Display Results"]
    end
    
    file --> read
    read --> tokenize
    tokenize --> tokens_store
    
    tokens_store --> wait
    wait --> vad_detect
    vad_detect -->|"Speech"| capture
    capture --> whisper_decode
    
    whisper_decode --> logits
    logits --> softmax
    softmax --> prob_calc
    prob_calc --> sort
    sort --> best
    best --> display
    
    display --> wait
```

Sources: [examples/command/command.cpp:256-467](), [examples/command/command.cpp:220-240](), [examples/command/command.cpp:269-323]()

### Token-Level Probability Analysis

#### Tokenization Phase
Commands are tokenized with progressive substring matching to capture valid token prefixes [examples/command/command.cpp:271-289]().
1. **Iterative Tokenization**: Iterates through each character position of the command string.
2. **Whitespace Handling**: Prepends a space to substrings (`std::string ss = std::string(" ") + cmd.substr(0, l + 1)`) because Whisper's first decoded token typically includes a leading space [examples/command/command.cpp:276-278]().
3. **Storage**: Only single-token substrings are stored in `allowed_tokens` [examples/command/command.cpp:285-287]().

#### Probability Computation
After single-token decoding with `max_tokens = 1` [examples/command/command.cpp:366](), probabilities are analyzed [examples/command/command.cpp:383-429]():
1. **Retrieve Logits**: `whisper_get_logits(ctx)` [examples/command/command.cpp:384]().
2. **Softmax**: Logits are converted to a probability distribution over the vocabulary [examples/command/command.cpp:389-404]().
3. **Aggregation**: Token probabilities are averaged across the command's token set to determine the command probability [examples/command/command.cpp:408-416]().

Sources: [examples/command/command.cpp:271-289](), [examples/command/command.cpp:366](), [examples/command/command.cpp:383-429]()

## Always-Prompt Mode

Always-prompt mode requires the user to speak a specific validation phrase before each command. The system matches the prompt using similarity scoring and only processes subsequent audio as a command if the prompt is recognized.

**Always-Prompt Mode Flow Diagram**

```mermaid
graph TB
    subgraph "State Machine"
        ask["ask_prompt = true"]
        wait["Wait for Speech"]
        vad_check["vad_simple()"]
    end
    
    subgraph "Prompt Validation"
        capture_prompt["audio.get(params.prompt_ms)"]
        transcribe_prompt["transcribe()<br/>grammar_rule = ''"]
        similarity_check["similarity(txt, k_prompt)"]
        valid{{"sim > 0.7 &&<br/>command.size() > 0"}}
    end
    
    subgraph "Command Processing"
        capture_cmd["audio.get(params.command_ms)"]
        extract_words["get_words(txt)"]
        split["Split prompt<br/>and command"]
    end
    
    subgraph "Output"
        output_cmd["Output Command"]
        file_write["Write to fout"]
    end
    
    ask --> wait
    wait --> vad_check
    vad_check -->|"Speech Detected"| capture_prompt
    capture_prompt --> transcribe_prompt
    transcribe_prompt --> extract_words
    extract_words --> split
    split --> similarity_check
    similarity_check --> valid
    
    valid -->|"Yes"| output_cmd
    valid -->|"No"| ask
    
    output_cmd --> file_write
    file_write --> wait
```

Sources: [examples/command/command.cpp:471-550](), [examples/command/command.cpp:530-540]()

### Similarity-Based Validation
The mode uses the `similarity()` function to compare transcribed text against the expected prompt [examples/command/command.cpp:530-540](). A similarity threshold of `0.7f` is used to validate the activation phrase.

**Time Window Parameters:**
- `prompt_ms` (`-pms`): Duration to capture prompt audio [examples/command/command.cpp:27]().
- `command_ms` (`-cms`): Duration to capture command audio [examples/command/command.cpp:28]().

Sources: [examples/command/command.cpp:27-28](), [examples/command/command.cpp:530-540]()

## General-Purpose Mode

General-purpose mode provides flexible command recognition with optional activation phrases. It employs a two-phase processing strategy.

### Audio Composition
In Phase 2, the system constructs a composite audio buffer to improve recognition accuracy by prepending 3 seconds of silence and the captured prompt audio before the current command audio [examples/command/command.cpp:635-641]().

### Prompt Extraction Logic
The system performs fuzzy matching to locate the prompt within the transcription by searching within ±20% of the expected prompt length and selecting the best match based on similarity score [examples/command/command.cpp:648-673]().

Sources: [examples/command/command.cpp:635-641](), [examples/command/command.cpp:648-673]()

## Grammar-Based Constraints and the grammars/ Directory

Grammar-based constraints are central to `whisper-command` and applications like `wchess` (`examples/wchess/wchess.cmd/wchess.cmd.cpp`), enabling precise recognition by limiting decoder output to valid structures defined in GBNF format. The repository provides a dedicated `grammars/` directory containing standard grammar files (such as chess moves, JSON, arithmetic, and custom command structures).

**Grammar System Architecture Diagram**

```mermaid
graph TB
    subgraph "Natural Language Space"
        gbnf_file["GBNF Grammar File<br/>grammars/*.gbnf"]
        gbnf_string["Inline GBNF String<br/>params.grammar"]
    end
    
    subgraph "Code Entity Space"
        parser["grammar_parser::parse()<br/>grammar-parser.h"]
        parsed_state["params.grammar_parsed<br/>Type: grammar_parser::parse_state"]
        rules_vec["params.grammar_parsed.rules<br/>std::vector<grammar_rule>"]
        c_rules_method["grammar_parsed.c_rules()<br/>Returns whisper_grammar_element**"]
        wparams_rules["wparams.grammar_rules<br/>= grammar_rules.data()"]
        wparams_penalty["wparams.grammar_penalty<br/>= params.grammar_penalty"]
        whisper_full_call["whisper_full(ctx, wparams, pcmf32)<br/>whisper.cpp"]
    end
    
    gbnf_file --> parser
    gbnf_string --> parser
    parser --> parsed_state
    parsed_state --> rules_vec
    rules_vec --> c_rules_method
    c_rules_method --> wparams_rules
    wparams_rules --> wparams_penalty
    wparams_penalty --> whisper_full_call
```

Sources: [examples/command/command.cpp:755-775](), [examples/command/command.cpp:180-189](), [examples/command/command.cpp:38]()

### Grammar Penalty Mechanism
The `grammar_penalty` parameter (default 100.0) scales down logits of tokens that violate grammar rules [examples/command/command.cpp:36](). This penalty is applied in `whisper_full()` during sampling [examples/command/command.cpp:187]().

Sources: [examples/command/command.cpp:36](), [examples/command/command.cpp:187]()

## Transcription Function

The `transcribe()` helper function encapsulates the core transcription logic used by all modes [examples/command/command.cpp:134-218]().

### Configuration
The function configures `whisper_full_params` with settings optimized for command recognition [examples/command/command.cpp:151-176]():
- **Sampling Strategy**: Uses `WHISPER_SAMPLING_BEAM_SEARCH` with a beam size of 5 [examples/command/command.cpp:151-153]().
- **Temperature**: Set to `0.4f` for deterministic output [examples/command/command.cpp:156]().
- **Segment Control**: `single_segment = true` forces the decoder to output one segment [examples/command/command.cpp:159]().
- **Prompting**: Uses `params.context` as an initial prompt to guide the model [examples/command/command.cpp:173]().

Sources: [examples/command/command.cpp:134-218](), [examples/command/command.cpp:151-176]()

---

# Page: Talk-LLaMA Integration

# Talk-LLaMA Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CMakeLists.txt](CMakeLists.txt)
- [Makefile](Makefile)
- [README.md](README.md)
- [examples/CMakeLists.txt](examples/CMakeLists.txt)
- [examples/bench/bench.cpp](examples/bench/bench.cpp)
- [examples/cli/cli.cpp](examples/cli/cli.cpp)
- [examples/command/command.cpp](examples/command/command.cpp)
- [examples/common.cpp](examples/common.cpp)
- [examples/common.h](examples/common.h)
- [examples/lsp/lsp.cpp](examples/lsp/lsp.cpp)
- [examples/server/CMakeLists.txt](examples/server/CMakeLists.txt)
- [examples/server/README.md](examples/server/README.md)
- [examples/server/bench.js](examples/server/bench.js)
- [examples/server/httplib.h](examples/server/httplib.h)
- [examples/server/server.cpp](examples/server/server.cpp)
- [examples/stream/stream.cpp](examples/stream/stream.cpp)
- [examples/talk-llama/CMakeLists.txt](examples/talk-llama/CMakeLists.txt)
- [examples/talk-llama/talk-llama.cpp](examples/talk-llama/talk-llama.cpp)
- [examples/wchess/wchess.cmd/wchess.cmd.cpp](examples/wchess/wchess.cmd/wchess.cmd.cpp)
- [scripts/sync-llama.sh](scripts/sync-llama.sh)

</details>



## Purpose and Scope

The Talk-LLaMA integration combines Whisper speech recognition with LLaMA language model inference to create a voice-based conversational AI assistant. This implementation leverages high-performance C++ backends for both models, enabling low-latency voice interaction. This document covers the architecture, audio processing pipeline, conversation flow, and the technical integration between the Whisper and LLaMA components as implemented in the `talk-llama` example (`examples/talk-llama/talk-llama.cpp`).

For information about standalone real-time transcription without LLM integration, see [Streaming Applications](#3.3). For grammar-constrained voice commands, see [Voice Command Mode](#3.4).

Sources: `[examples/talk-llama/talk-llama.cpp:1-813]()`

## Architecture Overview

The system architecture bridges the audio capture domain with two distinct inference engines: Whisper for Speech-to-Text (STT) and LLaMA for Text-to-Text generation.

Diagram: System Architecture and Data Flow
```mermaid
graph TB
    subgraph "AudioInputLayer"
        Microphone["MicrophoneDevice"]
        AudioAsync["audio_async"]
        VAD["vad_simple"]
    end
    
    subgraph "SpeechRecognitionLayer"
        WhisperCtx["whisper_context"]
        Transcribe["transcribe"]
        WhisperParams["whisper_full_params"]
    end
    
    subgraph "LanguageModelLayer"
        LlamaModel["llama_model"]
        LlamaCtx["llama_context"]
        LlamaBatch["llama_batch"]
        Sampler["llama_sampler"]
    end
    
    subgraph "SessionAndState"
        SessionTokens["session_tokens"]
        StateFile["path_session"]
    end
    
    subgraph "OutputLayer"
        SpeakCmd["speak_with_file"]
        SpeakFile["speak_file"]
    end
    
    Microphone --> AudioAsync
    AudioAsync --> VAD
    VAD -->|"SpeechDetected"| AudioAsync
    AudioAsync -->|"pcmf32_cur"| Transcribe
    
    WhisperCtx --> Transcribe
    WhisperParams --> Transcribe
    
    Transcribe -->|"text_heard"| LlamaCtx
    
    LlamaModel --> LlamaCtx
    LlamaCtx --> LlamaBatch
    LlamaBatch --> Sampler
    
    Sampler -->|"GeneratedTokens"| LlamaCtx
    LlamaCtx -->|"ResponseText"| SpeakCmd
    SpeakCmd --> SpeakFile
    
    StateFile -.->|"llama_state_load_file"| LlamaCtx
    LlamaCtx -.->|"llama_state_save_file"| StateFile
```

Sources: `[examples/talk-llama/talk-llama.cpp:56-93]()`, `[examples/talk-llama/talk-llama.cpp:568-651]()`

## System Components and Code Entities

The integration relies on a set of core structures and functions that manage the lifecycle of the conversation.

| Component | Code Entity | Role |
|-----------|-------------|------|
| **Audio Buffer** | `audio_async` | Manages SDL2 audio capture and ring buffer |
| **STT Engine** | `whisper_context` | Holds the Whisper model state and weights `[examples/talk-llama/talk-llama.cpp:391]()` |
| **LLM Engine** | `llama_model` | Manages LLaMA weights and architecture |
| **Inference State** | `llama_context` | Manages the KV cache and sequence state for LLaMA |
| **Token Generation** | `llama_sampler` | Controls token selection (Top-K, Top-P, Temp) `[examples/talk-llama/talk-llama.cpp:434-447]()` |
| **Data Batching** | `llama_batch` | Organizes tokens for LLaMA inference `[examples/talk-llama/talk-llama.cpp:665-675]()` |

Sources: `[examples/talk-llama/talk-llama.cpp:56-93]()`, `[examples/talk-llama/talk-llama.cpp:391]()`, `[examples/talk-llama/talk-llama.cpp:434-447]()`

## Audio Capture and VAD Pipeline

The application uses a non-blocking audio capture loop. Voice Activity Detection (VAD) is used to trigger transcription only when meaningful audio is present.

Diagram: Audio Capture and VAD Flow
```mermaid
graph LR
    subgraph "CaptureLogic"
        Start["audio_resume"]
        Get2s["audio_get"]
        VAD["vad_simple"]
    end
    
    subgraph "ProcessingTrigger"
        Transcription["transcribe"]
        Clean["SanitizeText"]
    end
    
    Start --> Get2s
    Get2s --> VAD
    VAD -->|"Trigger"| Transcription
    Transcription --> Clean
```

The `vad_simple` function analyzes energy levels and frequency thresholds to distinguish speech from background noise. Once triggered, the last `voice_ms` of audio is sent to Whisper.

Sources: `[examples/talk-llama/talk-llama.cpp:117-118]()`, `[examples/talk-llama/talk-llama.cpp:568-616]()`

## Speech Recognition with Whisper

The `transcribe()` function handles the Whisper inference lifecycle. It configures `whisper_full_params` for single-segment, greedy sampling to minimize latency.

Diagram: Whisper Transcription Pipeline
```mermaid
graph TB
    Config["whisper_full_params"]
    Prompt["InjectWhisperPrompt"]
    Inference["whisper_full"]
    Result["ExtractTextAndProbability"]
    
    Config --> Prompt
    Prompt --> Inference
    Inference --> Result
```

Sources: `[examples/talk-llama/talk-llama.cpp:196-261]()`, `[examples/talk-llama/talk-llama.cpp:391]()`

## LLaMA Inference and Sampler Chain

The LLaMA component uses a modular sampler chain to generate human-like responses. The `llama_sampler` chain is constructed during initialization.

### Sampler Configuration
The system adds several samplers to the chain in sequence:
1. `llama_sampler_init_top_k` `[examples/talk-llama/talk-llama.cpp:437]()`
2. `llama_sampler_init_top_p` `[examples/talk-llama/talk-llama.cpp:438]()`
3. `llama_sampler_init_temp` `[examples/talk-llama/talk-llama.cpp:440]()`
4. `llama_sampler_init_min_p` `[examples/talk-llama/talk-llama.cpp:439]()`

### Inference Data Flow
When a transcription is received, it is tokenized and added to a `llama_batch`.

Diagram: LLaMA Tokenization and Generation Pipeline
```mermaid
graph TD
    Input["text_heard"]
    Tokenize["llama_tokenize"]
    Batch["llama_batch_add"]
    Decode["llama_decode"]
    Sample["llama_sampler_sample"]
    Piece["llama_token_to_piece"]
    
    Input --> Tokenize
    Tokenize --> Batch
    Batch --> Decode
    Decode --> Sample
    Sample --> Piece
    Piece -->|"Append"| Output["ResponseString"]
```

Sources: `[examples/talk-llama/talk-llama.cpp:20-36]()`, `[examples/talk-llama/talk-llama.cpp:434-447]()`, `[examples/talk-llama/talk-llama.cpp:645-790]()`

## Session Management and Persistence

To allow long-running conversations, the system implements session saving/loading of the `llama_context` state.

- **Loading:** `llama_state_load_file` reads the KV cache and token history from file `[examples/talk-llama/talk-llama.cpp:463]()`.
- **Saving:** `llama_state_save_file` persists the current context to disk `[examples/talk-llama/talk-llama.cpp:525]()`.
- **Matching:** The system validates session state compatibility against the current model and prompt configuration `[examples/talk-llama/talk-llama.cpp:480-500]()`.

Sources: `[examples/talk-llama/talk-llama.cpp:450-531]()`

## Text Processing and TTS

Before LLaMA processes the text and before the TTS system speaks it, sanitization is performed using regex to remove artifacts like Whisper's bracketed descriptions (e.g., `[BLANK_AUDIO]`).

- **Sanitization:** Uses `std::regex_replace` to filter out non-speech artifacts `[examples/talk-llama/talk-llama.cpp:623-643]()`.
- **TTS Execution:** The system calls an external process (defined by `params.speak`) using `std::system()` `[examples/talk-llama/talk-llama.cpp:88-89]()`.

Sources: `[examples/talk-llama/talk-llama.cpp:88-89]()`, `[examples/talk-llama/talk-llama.cpp:623-643]()`

---

# Page: Mobile Integration

# Mobile Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build-xcframework.sh](build-xcframework.sh)
- [examples/whisper.android.java/app/build.gradle](examples/whisper.android.java/app/build.gradle)
- [examples/whisper.android.java/app/src/main/AndroidManifest.xml](examples/whisper.android.java/app/src/main/AndroidManifest.xml)
- [examples/whisper.android.java/app/src/main/java/com/whispercpp/java/whisper/WhisperLib.java](examples/whisper.android.java/app/src/main/java/com/whispercpp/java/whisper/WhisperLib.java)
- [examples/whisper.android.java/app/src/main/jni/whisper/CMakeLists.txt](examples/whisper.android.java/app/src/main/jni/whisper/CMakeLists.txt)
- [examples/whisper.android.java/build.gradle](examples/whisper.android.java/build.gradle)
- [examples/whisper.android.java/gradle/wrapper/gradle-wrapper.properties](examples/whisper.android.java/gradle/wrapper/gradle-wrapper.properties)
- [examples/whisper.android.java/gradlew](examples/whisper.android.java/gradlew)
- [examples/whisper.android/.idea/compiler.xml](examples/whisper.android/.idea/compiler.xml)
- [examples/whisper.android/.idea/gradle.xml](examples/whisper.android/.idea/gradle.xml)
- [examples/whisper.android/.idea/misc.xml](examples/whisper.android/.idea/misc.xml)
- [examples/whisper.android/README.md](examples/whisper.android/README.md)
- [examples/whisper.android/app/build.gradle](examples/whisper.android/app/build.gradle)
- [examples/whisper.android/app/src/main/java/com/whispercppdemo/ui/main/MainScreen.kt](examples/whisper.android/app/src/main/java/com/whispercppdemo/ui/main/MainScreen.kt)
- [examples/whisper.android/app/src/main/java/com/whispercppdemo/ui/main/MainScreenViewModel.kt](examples/whisper.android/app/src/main/java/com/whispercppdemo/ui/main/MainScreenViewModel.kt)
- [examples/whisper.android/app/src/main/java/com/whispercppdemo/ui/theme/Theme.kt](examples/whisper.android/app/src/main/java/com/whispercppdemo/ui/theme/Theme.kt)
- [examples/whisper.android/build.gradle](examples/whisper.android/build.gradle)
- [examples/whisper.android/gradle/wrapper/gradle-wrapper.properties](examples/whisper.android/gradle/wrapper/gradle-wrapper.properties)
- [examples/whisper.android/lib/.gitignore](examples/whisper.android/lib/.gitignore)
- [examples/whisper.android/lib/build.gradle](examples/whisper.android/lib/build.gradle)
- [examples/whisper.android/lib/src/main/AndroidManifest.xml](examples/whisper.android/lib/src/main/AndroidManifest.xml)
- [examples/whisper.android/lib/src/main/java/com/whispercpp/whisper/LibWhisper.kt](examples/whisper.android/lib/src/main/java/com/whispercpp/whisper/LibWhisper.kt)
- [examples/whisper.android/lib/src/main/java/com/whispercpp/whisper/WhisperCpuConfig.kt](examples/whisper.android/lib/src/main/java/com/whispercpp/whisper/WhisperCpuConfig.kt)
- [examples/whisper.android/lib/src/main/jni/whisper/CMakeLists.txt](examples/whisper.android/lib/src/main/jni/whisper/CMakeLists.txt)
- [examples/whisper.android/lib/src/main/jni/whisper/jni.c](examples/whisper.android/lib/src/main/jni/whisper/jni.c)
- [examples/whisper.android/settings.gradle](examples/whisper.android/settings.gradle)
- [examples/whisper.objc/README.md](examples/whisper.objc/README.md)
- [examples/whisper.objc/whisper.objc.xcodeproj/project.pbxproj](examples/whisper.objc/whisper.objc.xcodeproj/project.pbxproj)
- [examples/whisper.objc/whisper.objc/Base.lproj/Main.storyboard](examples/whisper.objc/whisper.objc/Base.lproj/Main.storyboard)
- [examples/whisper.objc/whisper.objc/ViewController.h](examples/whisper.objc/whisper.objc/ViewController.h)
- [examples/whisper.objc/whisper.objc/ViewController.m](examples/whisper.objc/whisper.objc/ViewController.m)
- [examples/whisper.swiftui/README.md](examples/whisper.swiftui/README.md)
- [examples/whisper.swiftui/whisper.cpp.swift/LibWhisper.swift](examples/whisper.swiftui/whisper.cpp.swift/LibWhisper.swift)
- [examples/whisper.swiftui/whisper.swiftui.demo/Models/Model.swift](examples/whisper.swiftui/whisper.swiftui.demo/Models/Model.swift)
- [examples/whisper.swiftui/whisper.swiftui.demo/Models/WhisperState.swift](examples/whisper.swiftui/whisper.swiftui.demo/Models/WhisperState.swift)
- [examples/whisper.swiftui/whisper.swiftui.demo/UI/ContentView.swift](examples/whisper.swiftui/whisper.swiftui.demo/UI/ContentView.swift)
- [examples/whisper.swiftui/whisper.swiftui.demo/UI/DownloadButton.swift](examples/whisper.swiftui/whisper.swiftui.demo/UI/DownloadButton.swift)
- [examples/whisper.swiftui/whisper.swiftui.xcodeproj/project.pbxproj](examples/whisper.swiftui/whisper.swiftui.xcodeproj/project.pbxproj)
- [scripts/apple/validate-apps.sh](scripts/apple/validate-apps.sh)
- [scripts/apple/validate-ios.sh](scripts/apple/validate-ios.sh)
- [scripts/apple/validate-macos.sh](scripts/apple/validate-macos.sh)
- [scripts/apple/validate-tvos.sh](scripts/apple/validate-tvos.sh)

</details>



This page covers whisper.cpp's integration with mobile platforms, including iOS and Android implementations. It documents platform-specific build configurations, example applications, XCFramework creation pipelines, JNI wrappers, and mobile-optimized features that enable high-performance, on-device speech recognition.

## Overview

Whisper.cpp provides native mobile integration through platform-specific build systems and example applications (`examples/whisper.objc/`, `examples/whisper.swiftui/`, and `examples/whisper.android/`). Mobile integration enables on-device speech recognition without network connectivity, leveraging hardware acceleration features such as Apple's Metal framework, Core ML Neural Engine execution, and ARM NEON/FP16 instruction sets.

**Diagram: Mobile Integration Architecture**
```mermaid
graph TB
    subgraph "iOS Implementation"
        whisper_xcframework["whisper.xcframework"]
        whisper_objc["examples/whisper.objc/"]
        whisper_swiftui["examples/whisper.swiftui/"]
        build_xcframework["build-xcframework.sh"]
    end
    
    subgraph "Android Implementation"
        jni_c["jni.c<br/>JNI Bridge"]
        android_cmake["CMakeLists.txt"]
        whisper_v8fp16_va["libwhisper_v8fp16_va.so"]
        whisper_vfpv4["libwhisper_vfpv4.so"]
    end
    
    subgraph "Core API"
        whisper_h["whisper.h"]
        whisper_init_from_file["whisper_init_from_file_with_params()"]
        whisper_full["whisper_full()"]
        whisper_context_params["whisper_context_params"]
    end
    
    subgraph "Mobile Backends"
        ggml_metal["ggml-metal.m<br/>params.use_gpu"]
        ggml_cpu["ggml-cpu<br/>ARM NEON/FP16"]
        whisper_encoder_impl["whisper-encoder-impl.m<br/>Core ML"]
    end
    
    build_xcframework --> whisper_xcframework
    whisper_xcframework --> whisper_objc
    whisper_xcframework --> whisper_swiftui
    
    android_cmake --> jni_c
    android_cmake --> whisper_v8fp16_va
    android_cmake --> whisper_vfpv4
    
    whisper_objc --> whisper_h
    whisper_swiftui --> whisper_h
    jni_c --> whisper_h
    
    whisper_h --> whisper_init_from_file
    whisper_h --> whisper_full
    whisper_h --> whisper_context_params
    
    whisper_objc --> ggml_metal
    whisper_swiftui --> ggml_metal
    whisper_objc --> whisper_encoder_impl
    jni_c --> ggml_cpu
```

Sources: [examples/whisper.objc/README.md:1-42](), [examples/whisper.swiftui/README.md:1-55](), [examples/whisper.android/lib/src/main/jni/whisper/CMakeLists.txt:1-86]()

---

## iOS Integration

### XCFramework Build System

iOS integration uses Apple's XCFramework format to distribute universal binaries supporting multiple target architectures (iOS devices, simulators, macOS, tvOS, and visionOS). The script `build-xcframework.sh` sets up build directories, configures CMake options like `GGML_METAL=ON`, `GGML_METAL_EMBED_LIBRARY=ON`, and `GGML_BLAS_DEFAULT=ON`, and builds static or dynamic library bundles containing required headers (`whisper.h`, `parakeet.h`, `ggml.h`, etc.) and module maps `[build-xcframework.sh:79-147]()`. The resulting `whisper.xcframework` bundle is embedded into Xcode target configurations [examples/whisper.objc/whisper.objc.xcodeproj/project.pbxproj:21-22](), [examples/whisper.swiftui/whisper.swiftui.xcodeproj/project.pbxproj:20-21]().

**Diagram: iOS Build and Integration Pipeline**
```mermaid
graph TB
    subgraph "Build Process"
        build_xcframework_sh["build-xcframework.sh"]
        whisper_xcframework["whisper.xcframework/"]
        
        subgraph "Architecture Targets"
            CMAKE_OSX_ARCHITECTURES["CMAKE_OSX_ARCHITECTURES<br/>arm64;x86_64"]
            arm64_device["arm64<br/>iphoneos"]
            x86_64_sim["x86_64<br/>iphonesimulator"]
            arm64_sim["arm64<br/>iphonesimulator"]
        end
    end
    
    subgraph "Xcode Project Integration"
        whisper_objc_xcodeproj["whisper.objc.xcodeproj"]
        whisper_swiftui_xcodeproj["whisper.swiftui.xcodeproj"]
        
        subgraph "Framework Embedding"
            PBXBuildFile["PBXBuildFile<br/>whisper.xcframework"]
            PBXCopyFilesBuildPhase["Embed Frameworks<br/>CodeSignOnCopy"]
        end
    end
    
    subgraph "CMake Configuration"
        GGML_METAL_USE_BF16["GGML_METAL_USE_BF16=ON"]
        GGML_METAL_EMBED_LIBRARY["GGML_METAL_EMBED_LIBRARY=ON"]
        WHISPER_BUILD_EXAMPLES["WHISPER_BUILD_EXAMPLES=OFF"]
    end
    
    build_xcframework_sh --> CMAKE_OSX_ARCHITECTURES
    CMAKE_OSX_ARCHITECTURES --> arm64_device
    CMAKE_OSX_ARCHITECTURES --> x86_64_sim
    CMAKE_OSX_ARCHITECTURES --> arm64_sim
    
    arm64_device --> whisper_xcframework
    x86_64_sim --> whisper_xcframework
    arm64_sim --> whisper_xcframework
    
    whisper_xcframework --> PBXBuildFile
    PBXBuildFile --> whisper_objc_xcodeproj
    PBXBuildFile --> whisper_swiftui_xcodeproj
    PBXBuildFile --> PBXCopyFilesBuildPhase
    
    build_xcframework_sh --> GGML_METAL_USE_BF16
    build_xcframework_sh --> GGML_METAL_EMBED_LIBRARY
    build_xcframework_sh --> WHISPER_BUILD_EXAMPLES
```

Sources: [examples/whisper.objc/README.md:14-17](), [examples/whisper.swiftui/README.md:7-11](), [examples/whisper.objc/whisper.objc.xcodeproj/project.pbxproj:21-22](), [examples/whisper.swiftui/whisper.swiftui.xcodeproj/project.pbxproj:20-21](), [build-xcframework.sh:4-43](), [build-xcframework.sh:79-147]()

### Core Audio Integration

The Objective-C application example (`examples/whisper.objc`) and SwiftUI example (`examples/whisper.swiftui`) perform real-time audio capture using Core Audio (`AudioQueue` API) configured for linear PCM 16kHz mono audio streams [examples/whisper.objc/whisper.objc/ViewController.m:34-45](), [examples/whisper.objc/whisper.objc/ViewController.m:137-143]().

**Code Entity Mapping:**

| Component | Code Entity | File Location |
|-----------|-------------|---------------|
| Audio Capture Callback | `AudioInputCallback` | [examples/whisper.objc/whisper.objc/ViewController.m:15-20]() |
| Audio Format Setup | `setupAudioFormat:` | [examples/whisper.objc/whisper.objc/ViewController.m:34-45]() |
| Buffer Allocation | `AudioQueueAllocateBuffer` | [examples/whisper.objc/whisper.objc/ViewController.m:147]() |
| Audio Session Configuration | `AVAudioSession` | [examples/whisper.objc/whisper.objc/ViewController.m:89-97]() |
| Capture Toggle | `toggleCapture:` | [examples/whisper.objc/whisper.objc/ViewController.m:123-163]() |

**Diagram: Audio Capture and Processing Flow**
```mermaid
graph TB
    subgraph "Audio Capture Setup"
        setupAudioFormat["setupAudioFormat:<br/>mSampleRate=WHISPER_SAMPLE_RATE<br/>mFormatID=kAudioFormatLinearPCM"]
        AudioQueueNewInput["AudioQueueNewInput(<br/>&stateInp.dataFormat,<br/>AudioInputCallback,<br/>...)"]
        AudioQueueAllocateBuffer["AudioQueueAllocateBuffer(<br/>NUM_BYTES_PER_BUFFER<br/>)"]
    end
    
    subgraph "Real-time Capture Loop"
        AudioInputCallback["AudioInputCallback()"]
        inBuffer_mAudioData["inBuffer->mAudioData<br/>(short*)"]
        audioBufferI16["stateInp->audioBufferI16[<br/>stateInp->n_samples]"]
        AudioQueueEnqueueBuffer["AudioQueueEnqueueBuffer(<br/>inBuffer<br/>)"]
    end
    
    subgraph "Transcription Processing"
        onTranscribe["- (IBAction)onTranscribe:"]
        convert_loop["for i in 0..n_samples:<br/>audioBufferF32[i]=<br/>audioBufferI16[i]/32768.0f"]
        whisper_full_params["whisper_full_params params<br/>n_threads=max_threads<br/>language='en'"]
        whisper_full_call["whisper_full(<br/>ctx, params,<br/>audioBufferF32,<br/>n_samples)"]
    end
    
    setupAudioFormat --> AudioQueueNewInput
    AudioQueueNewInput --> AudioQueueAllocateBuffer
    AudioQueueAllocateBuffer --> AudioInputCallback
    
    AudioInputCallback --> inBuffer_mAudioData
    inBuffer_mAudioData --> audioBufferI16
    audioBufferI16 --> AudioQueueEnqueueBuffer
    
    audioBufferI16 --> onTranscribe
    onTranscribe --> convert_loop
    convert_loop --> whisper_full_params
    whisper_full_params --> whisper_full_call
```

Sources: [examples/whisper.objc/whisper.objc/ViewController.m:15-45](), [examples/whisper.objc/whisper.objc/ViewController.m:123-163](), [examples/whisper.objc/whisper.objc/ViewController.m:189-211]()

### Core ML Acceleration

iOS applications can offload the encoder network to the Apple Neural Engine using Core ML models (`.mlmodelc`) [examples/whisper.objc/README.md:29-42](), [examples/whisper.swiftui/README.md:36-49](). Because Core ML only accelerates the encoder, the standard GGML model file containing the decoder and tokenizer is still required [examples/whisper.objc/README.md:31-32]().

**Code Entities for Core ML Integration:**

| Entity | Type | Purpose |
|--------|------|---------|
| `params.use_gpu` | Context Parameter | Controls Metal GPU / Core ML usage [examples/whisper.objc/whisper.objc/ViewController.m:67]() |
| `params.flash_attn` | Context Parameter | Enables Flash Attention optimization for Metal [examples/whisper.swiftui/whisper.cpp.swift/LibWhisper.swift:143]() |
| `whisper_init_from_file_with_params` | Function | Initializes context from file with parameters [examples/whisper.swiftui/whisper.cpp.swift/LibWhisper.swift:145]() |
| `whisper-encoder.mm` / `whisper-encoder-impl.m` | Implementation | Core ML encoder bindings [examples/whisper.objc/whisper.objc.xcodeproj/project.pbxproj:18-20]() |

Sources: [examples/whisper.objc/README.md:29-42](), [examples/whisper.swiftui/README.md:36-49](), [examples/whisper.swiftui/whisper.cpp.swift/LibWhisper.swift:137-152](), [examples/whisper.objc/whisper.objc/ViewController.m:65-70]()

---

## Android Integration

### JNI Native Library

Android integration connects Java/Kotlin frontends (`com.whispercpp.whisper.WhisperContext`) with the native C++ codebase via JNI (`examples/whisper.android/lib/src/main/jni/whisper/jni.c`) [examples/whisper.android/lib/src/main/jni/whisper/CMakeLists.txt:23-25](). The CMake configuration defines target libraries for different Android ABIs and links against `liblog.so`, Android logging, and `ggml` [examples/whisper.android/lib/src/main/jni/whisper/CMakeLists.txt:32-70]().

**Code Entities in Android Build:**

| Component | Code Entity | File Location |
|-----------|-------------|---------------|
| JNI C Source | `jni.c` | [examples/whisper.android/lib/src/main/jni/whisper/CMakeLists.txt:25]() |
| ARM64 Target | `whisper_v8fp16_va` | [examples/whisper.android/lib/src/main/jni/whisper/CMakeLists.txt:73]() |
| ARMv7 Target | `whisper_vfpv4` | [examples/whisper.android/lib/src/main/jni/whisper/CMakeLists.txt:75]() |
| Default Target | `whisper` | [examples/whisper.android/lib/src/main/jni/whisper/CMakeLists.txt:78]() |
| Kotlin ViewModel | `MainScreenViewModel` | [examples/whisper.android/app/src/main/java/com/whispercppdemo/ui/main/MainScreenViewModel.kt:27]() |

**Diagram: Android Native Library Build Process**
```mermaid
graph TB
    subgraph "CMake Configuration"
        CMakeLists_txt["CMakeLists.txt"]
        WHISPER_LIB_DIR["WHISPER_LIB_DIR=<br/>../../../../../../.."]
        SOURCE_FILES["SOURCE_FILES:<br/>whisper.cpp<br/>jni.c"]
        build_library_function["function(build_library<br/>target_name)"]
    end
    
    subgraph "Architecture Detection"
        ANDROID_ABI["${ANDROID_ABI}"]
        arm64_v8a_check["STREQUAL 'arm64-v8a'"]
        armeabi_v7a_check["STREQUAL 'armeabi-v7a'"]
    end
    
    subgraph "Library Targets"
        whisper_v8fp16_va["libwhisper_v8fp16_va.so<br/>target_compile_options:<br/>-march=armv8.2-a+fp16"]
        whisper_vfpv4["libwhisper_vfpv4.so<br/>target_compile_options:<br/>-mfpu=neon-vfpv4"]
        whisper_default["libwhisper.so<br/>default optimizations"]
    end
    
    subgraph "GGML Integration"
        FetchContent_Declare["FetchContent_Declare(ggml)"]
        FetchContent_MakeAvailable["FetchContent_MakeAvailable(ggml)"]
        target_compile_options_ggml["target_compile_options(ggml<br/>GGML_COMPILE_OPTIONS)"]
        target_link_libraries["target_link_libraries(<br/>target ggml android log)"]
    end
    
    CMakeLists_txt --> WHISPER_LIB_DIR
    CMakeLists_txt --> SOURCE_FILES
    CMakeLists_txt --> build_library_function
    
    build_library_function --> ANDROID_ABI
    ANDROID_ABI --> arm64_v8a_check
    ANDROID_ABI --> armeabi_v7a_check
    
    arm64_v8a_check --> whisper_v8fp16_va
    armeabi_v7a_check --> whisper_vfpv4
    build_library_function --> whisper_default
    
    build_library_function --> FetchContent_Declare
    FetchContent_Declare --> FetchContent_MakeAvailable
    FetchContent_MakeAvailable --> target_compile_options_ggml
    target_compile_options_ggml --> target_link_libraries
```

Sources: [examples/whisper.android/lib/src/main/jni/whisper/CMakeLists.txt:23-78]()

### Architecture-Specific Optimizations

The Android NDK build applies specific compiler options depending on the targeted ABI to enable ARM NEON and half-precision floating point instructions [examples/whisper.android/lib/src/main/jni/whisper/CMakeLists.txt:42-48]().

**Compilation Flag Details:**

| Condition | Flag Category | CMake Command | Effect |
|-----------|---------------|---------------|--------|
| `target == whisper_v8fp16_va` | SIMD | `target_compile_options(... PRIVATE -march=armv8.2-a+fp16)` | Enables ARMv8.2-A FP16 vector instructions |
| `target == whisper_vfpv4` | SIMD | `target_compile_options(... PRIVATE -mfpu=neon-vfpv4)` | Enables NEON VFPv4 instructions for 32-bit ARM |
| Release build | Optimization | `target_compile_options(... PRIVATE -O3)` | Maximum compilation speed/size optimization |
| Release build | Symbol hiding | `target_compile_options(... PRIVATE -fvisibility=hidden)` | Strips unexported symbols to reduce binary size |

Sources: [examples/whisper.android/lib/src/main/jni/whisper/CMakeLists.txt:42-58]()

---

## Performance Optimization

### Memory Management

Mobile environments require strict memory management to avoid out-of-memory terminations. Pre-allocated audio buffers (`audioBufferI16`, `audioBufferF32`) are utilized in iOS view controllers [examples/whisper.objc/whisper.objc/ViewController.m:84-85](), while Kotlin view models ensure proper resource cleanup via `whisperContext?.release()` in `onCleared()` [examples/whisper.android/app/src/main/java/com/whispercppdemo/ui/main/MainScreenViewModel.kt:188-194]().

### Threading Configuration

Adaptive thread selection balances inference speed against system responsiveness and thermal throttling. SwiftUI and Objective-C implementations query processor counts and reserve efficiency cores [examples/whisper.swiftui/whisper.cpp.swift/LibWhisper.swift:21-24](), [examples/whisper.objc/whisper.objc/ViewController.m:209-211]().

**Diagram: Threading Optimization**
```mermaid
graph LR
    subgraph "Thread Optimization"
        DeviceInfo["Device CPU Count<br/>NSProcessInfo/ProcessInfo"]
        ThreadCalc["Thread Calculation<br/>max(1, min(8, count-2))"]
        WhisperParams["whisper_full_params<br/>n_threads assignment"]
    end
    
    DeviceInfo --> ThreadCalc
    ThreadCalc --> WhisperParams
    
    ThreadCalc -.-> "iOS Obj-C: MIN(8, processorCount)"
    ThreadCalc -.-> "SwiftUI: max(1, min(8, cpuCount-2))"
```

Sources: [examples/whisper.objc/whisper.objc/ViewController.m:209-211](), [examples/whisper.swiftui/whisper.cpp.swift/LibWhisper.swift:21-24]()

---

# Page: Language Bindings

# Language Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/CMakeLists.txt](bindings/CMakeLists.txt)
- [bindings/go/.gitignore](bindings/go/.gitignore)
- [bindings/go/LICENSE](bindings/go/LICENSE)
- [bindings/go/Makefile](bindings/go/Makefile)
- [bindings/go/README.md](bindings/go/README.md)
- [bindings/go/examples/go-whisper/flags.go](bindings/go/examples/go-whisper/flags.go)
- [bindings/go/examples/go-whisper/main.go](bindings/go/examples/go-whisper/main.go)
- [bindings/go/examples/go-whisper/process.go](bindings/go/examples/go-whisper/process.go)
- [bindings/go/go.mod](bindings/go/go.mod)
- [bindings/go/params.go](bindings/go/params.go)
- [bindings/go/pkg/whisper/consts.go](bindings/go/pkg/whisper/consts.go)
- [bindings/go/pkg/whisper/context.go](bindings/go/pkg/whisper/context.go)
- [bindings/go/pkg/whisper/context_test.go](bindings/go/pkg/whisper/context_test.go)
- [bindings/go/pkg/whisper/interface.go](bindings/go/pkg/whisper/interface.go)
- [bindings/go/pkg/whisper/model.go](bindings/go/pkg/whisper/model.go)
- [bindings/go/whisper.go](bindings/go/whisper.go)
- [bindings/go/whisper_test.go](bindings/go/whisper_test.go)
- [bindings/javascript/CMakeLists.txt](bindings/javascript/CMakeLists.txt)
- [bindings/javascript/README.md](bindings/javascript/README.md)
- [bindings/javascript/emscripten.cpp](bindings/javascript/emscripten.cpp)
- [bindings/javascript/package-tmpl.json](bindings/javascript/package-tmpl.json)
- [bindings/javascript/whisper.js](bindings/javascript/whisper.js)
- [examples/whisper.wasm/CMakeLists.txt](examples/whisper.wasm/CMakeLists.txt)
- [examples/whisper.wasm/emscripten.cpp](examples/whisper.wasm/emscripten.cpp)
- [examples/whisper.wasm/index-tmpl.html](examples/whisper.wasm/index-tmpl.html)

</details>



## Purpose and Scope

This page provides a high-level overview of the language bindings available in `whisper.cpp`, enabling integration of the core C++ speech recognition engine into non-C/C++ environments. Language bindings wrap the foundational C API defined in `whisper.h` using foreign function interfaces (FFI), native extensions, or WebAssembly.

As a parent page, this document summarizes the binding ecosystem and delegates detailed specifications to its child pages:
- [Ruby Binding](#3.7.1)
- [Go, Java and Node Bindings](#3.7.2)
- [WebAssembly and JavaScript](#3.7.3)

Sources: [bindings/go/README.md:1-12](), [bindings/javascript/README.md:1-13]()

---

## Binding Architecture Overview

Language bindings bridge high-level application languages with the core inference engine by translating native objects into C structures and invoking underlying functions such as `whisper_init_from_file_with_params` and transcription routines [bindings/go/whisper.go:104-116](), [bindings/javascript/emscripten.cpp:20-39]().

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        App["User Application"]
    end
    
    subgraph CodeEntitySpace["Code Entity Space"]
        RubyMod["RubyExtension<br/>bindings/ruby/ext/ruby_whisper.c"]
        GoPkg["GoPackage<br/>bindings/go/pkg/whisper/context.go"]
        NodeAddon["NodeAddon<br/>examples/addon.node/addon.cpp"]
        CAPI["CAPI<br/>whisper.h"]
        Core["WhisperImplementation<br/>whisper.cpp"]
    end
    
    App --> RubyMod
    App --> GoPkg
    App --> NodeAddon
    RubyMod --> CAPI
    GoPkg --> CAPI
    NodeAddon --> CAPI
    CAPI --> Core
    
    style CAPI fill:none
    style Core fill:none
```

Sources: [bindings/go/whisper.go:104-116](), [bindings/javascript/emscripten.cpp:20-39](), [bindings/go/pkg/whisper/context.go:17-36]()

---

## Ruby Binding

The Ruby binding (`whispercpp`) exposes `whisper.cpp` via a native C extension. It provides idiomatic Ruby classes for managing contexts, transcription parameters, and VAD configurations, complete with automated model URI resolution and caching.

For comprehensive documentation on the native extension sources, options generation, model URI handling, RBS signatures, and test suites, see [Ruby Binding](#3.7.1).

Sources: [bindings/ruby/README.md:1-252]()

---

## Go, Java and Node Bindings

Server-side and compiled integrations are provided for Go, Java, and Node.js:
- **Go**: Uses `cgo` to link against `libwhisper` and `libggml`, exposing a structured `Context` interface and parameter builders [bindings/go/whisper.go:10-15](), [bindings/go/pkg/whisper/interface.go:39-95]().
- **Java**: Leverages Java Native Access (JNA) to map C functions directly to Java classes.
- **Node.js**: Implements an asynchronous native addon (`addon.node`) using N-API to execute inference off the main event loop.

```mermaid
graph LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        UserScript["UserScript"]
    end
    
    subgraph CodeEntitySpace["Code Entity Space"]
        ParamsStruct["Params<br/>bindings/go/params.go"]
        GoContext["ContextProcess<br/>bindings/go/pkg/whisper/context.go"]
        CBridge["CBridge<br/>bindings/go/whisper.go"]
    end
    
    UserScript --> ParamsStruct
    ParamsStruct --> GoContext
    GoContext --> CBridge
    
    style CBridge fill:none
    style GoContext fill:none
```

Sources: [bindings/go/whisper.go:10-63](), [bindings/go/params.go:18-24](), [bindings/go/pkg/whisper/context.go:227-245]()

For full details on build flows, package structures, and test suites, see [Go, Java and Node Bindings](#3.7.2).

---

## WebAssembly and JavaScript

For browser and client-side execution, `whisper.cpp` compiles via Emscripten into WebAssembly modules. The JavaScript wrapper manages memory allocation and tensor data exchange within the WASM heap [bindings/javascript/emscripten.cpp:40-92](), and template demo pages provide browser-based transcription interfaces [examples/whisper.wasm/index-tmpl.html:1-57]().

For details on the Emscripten binding layer and the various browser demo interfaces (`whisper.wasm`, `stream.wasm`, `command.wasm`, `bench.wasm`, `wchess.wasm`), see [WebAssembly and JavaScript](#3.7.3).

Sources: [bindings/javascript/emscripten.cpp:40-92](), [examples/whisper.wasm/index-tmpl.html:1-57]()

---

# Page: Ruby Binding

# Ruby Binding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/bindings-go.yml](.github/workflows/bindings-go.yml)
- [.github/workflows/bindings-ruby.yml](.github/workflows/bindings-ruby.yml)
- [bindings/go/go.sum](bindings/go/go.sum)
- [bindings/go/pkg/whisper/model_test.go](bindings/go/pkg/whisper/model_test.go)
- [bindings/go/pkg/whisper/util_test.go](bindings/go/pkg/whisper/util_test.go)
- [bindings/ruby/.document](bindings/ruby/.document)
- [bindings/ruby/.gitignore](bindings/ruby/.gitignore)
- [bindings/ruby/.rdoc_options](bindings/ruby/.rdoc_options)
- [bindings/ruby/README.md](bindings/ruby/README.md)
- [bindings/ruby/Rakefile](bindings/ruby/Rakefile)
- [bindings/ruby/ext/.gitignore](bindings/ruby/ext/.gitignore)
- [bindings/ruby/ext/dependencies.rb](bindings/ruby/ext/dependencies.rb)
- [bindings/ruby/ext/dependencies_for_windows.rb](bindings/ruby/ext/dependencies_for_windows.rb)
- [bindings/ruby/ext/extconf.rb](bindings/ruby/ext/extconf.rb)
- [bindings/ruby/ext/options.rb](bindings/ruby/ext/options.rb)
- [bindings/ruby/ext/options_for_windows.rb](bindings/ruby/ext/options_for_windows.rb)
- [bindings/ruby/ext/ruby_whisper.c](bindings/ruby/ext/ruby_whisper.c)
- [bindings/ruby/ext/ruby_whisper.h](bindings/ruby/ext/ruby_whisper.h)
- [bindings/ruby/ext/ruby_whisper_context.c](bindings/ruby/ext/ruby_whisper_context.c)
- [bindings/ruby/ext/ruby_whisper_context_params.c](bindings/ruby/ext/ruby_whisper_context_params.c)
- [bindings/ruby/ext/ruby_whisper_model.c](bindings/ruby/ext/ruby_whisper_model.c)
- [bindings/ruby/ext/ruby_whisper_params.c](bindings/ruby/ext/ruby_whisper_params.c)
- [bindings/ruby/ext/ruby_whisper_segment.c](bindings/ruby/ext/ruby_whisper_segment.c)
- [bindings/ruby/ext/ruby_whisper_token.c](bindings/ruby/ext/ruby_whisper_token.c)
- [bindings/ruby/ext/ruby_whisper_transcribe.cpp](bindings/ruby/ext/ruby_whisper_transcribe.cpp)
- [bindings/ruby/ext/ruby_whisper_vad_context.c](bindings/ruby/ext/ruby_whisper_vad_context.c)
- [bindings/ruby/ext/ruby_whisper_vad_context_detect.cpp](bindings/ruby/ext/ruby_whisper_vad_context_detect.cpp)
- [bindings/ruby/ext/ruby_whisper_vad_segment.c](bindings/ruby/ext/ruby_whisper_vad_segment.c)
- [bindings/ruby/extsources.rb](bindings/ruby/extsources.rb)
- [bindings/ruby/lib/whisper/model/uri.rb](bindings/ruby/lib/whisper/model/uri.rb)
- [bindings/ruby/sig/whisper.rbs](bindings/ruby/sig/whisper.rbs)
- [bindings/ruby/test/test_context_params.rb](bindings/ruby/test/test_context_params.rb)
- [bindings/ruby/test/test_package.rb](bindings/ruby/test/test_package.rb)
- [bindings/ruby/test/test_segment.rb](bindings/ruby/test/test_segment.rb)
- [bindings/ruby/test/test_token.rb](bindings/ruby/test/test_token.rb)
- [bindings/ruby/test/test_vad_context.rb](bindings/ruby/test/test_vad_context.rb)
- [bindings/ruby/test/test_whisper.rb](bindings/ruby/test/test_whisper.rb)
- [bindings/ruby/whispercpp.gemspec](bindings/ruby/whispercpp.gemspec)

</details>



## Purpose and Scope

The Ruby binding provides a high-performance native extension for interfacing with `whisper.cpp` and Parakeet ASR models from Ruby applications [bindings/ruby/whispercpp.gemspec:1-7](). The gem (`whispercpp`) encapsulates C/C++ core routines, exposes a comprehensive object-oriented Ruby API [bindings/ruby/sig/whisper.rbs:1-183](), handles automatic model downloading and caching [bindings/ruby/lib/whisper/model/uri.rb:1-165](), and maps CMake build flags to Ruby-style installation parameters [bindings/ruby/README.md:155-191]().

Sources: [bindings/ruby/whispercpp.gemspec:1-7](), [bindings/ruby/README.md:155-191](), [bindings/ruby/sig/whisper.rbs:1-183](), [bindings/ruby/lib/whisper/model/uri.rb:1-165]()

---

## Native Extension and Build Architecture

The build system integrates Ruby's `mkmf` extension builder with CMake to compile the underlying C++ libraries (`whisper`, `common`, and `parakeet`) [bindings/ruby/ext/extconf.rb:1-35](). The Rakefile manages local file staging from the repository root into `ext/sources/` using `extsources.rb` definitions [bindings/ruby/Rakefile:1-29]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace["User Build & Task Space"]
    user_task["rake test / bundle install"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
    rake_task["Rakefile: task :build"] --> copy_src["Rakefile: SOURCES staging"]
    copy_src --> extconf["bindings/ruby/ext/extconf.rb"]
    extconf --> opts_class["Options.new / Dependencies.new"]
    opts_class --> makefile["ext/Makefile"]
    makefile --> cmake_exec["cmake -S sources -B build"]
    cmake_exec --> cmake_targets["CMakeLists.txt: whisper, common, parakeet"]
    cmake_targets --> shared_so["ext/whisper.so"]
    end

    user_task --> rake_task
```
*Figure 1: Bridging Rake task and CMake execution space to the compiled C++ extension objects.*

Sources: [bindings/ruby/ext/extconf.rb:1-35](), [bindings/ruby/Rakefile:1-29](), [bindings/ruby/whispercpp.gemspec:1-36]()

---

## Configuration Options and Dependency Generation

The `Options` class (`bindings/ruby/ext/options.rb`) inspects CMake build targets by executing CMake with cache-listing parameters (`-L`), parses available cache definitions, and exposes them as Ruby install configurations [bindings/ruby/ext/options.rb:3-51]() (e.g., translating `-DGGML_CUDA=1` into `--enable-ggml-cuda`) [bindings/ruby/README.md:166-191](). It writes a forced cache configuration to `sources/Options.cmake` during initialization [bindings/ruby/ext/options.rb:104-116]().

Platform-specific properties (such as Apple Accelerate, Metal frameworks, and CoreML linkage) are injected directly into compiler linker flags (`$LDFLAGS`) based on active feature flags [bindings/ruby/ext/options.rb:60-83]().

Sources: [bindings/ruby/ext/options.rb:3-125](), [bindings/ruby/README.md:166-191]()

---

## Model URI Handling and Caching

Model resolution supports local paths, pre-converted model nicknames (e.g., `"base.en"`), and remote HTTP/HTTPS URIs [bindings/ruby/README.md:33-88](). The `Whisper::Model::URI` and `Whisper::Model::ZipURI` classes manage downloading, progress bars, and platform-specific cache directories [bindings/ruby/lib/whisper/model/uri.rb:7-165]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace["User Model Request Space"]
    user_req["Whisper::Context.new('base.en')"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
    user_req --> init_fn["ruby_whisper_initialize (ruby_whisper_context.c)"]
    init_fn --> norm_path["ruby_whisper_normalize_model_path"]
    norm_path --> pre_conv["Whisper::Model.pre_converted_models"]
    pre_conv --> uri_cls["Whisper::Model::URI"]
    pre_conv --> zip_cls["Whisper::Model::ZipURI"]
    uri_cls --> cache_dir["Whisper::Model::URI#base_cache_dir"]
    cache_dir --> net_http["Net::HTTP.start / download"]
    net_http --> cached_file["Cached .bin Model File"]
    zip_cls --> zip_cache["Whisper::Model::ZipURI#cache"]
    zip_cache --> unzip_sys["System unzip execution"]
    unzip_sys --> mlmodelc["Unzipped .mlmodelc Directory"]
    end
```
*Figure 2: Model URI resolution mapping user shorthand strings and remote URIs to local disk caches.*

Cached files are stored in `XDG_CACHE_HOME` on Linux, `~/Library/Caches` on macOS, and `LOCALAPPDATA` on Windows [bindings/ruby/lib/whisper/model/uri.rb:30-40](). CoreML models utilize `ZipURI` to fetch and unpack zipped `.mlmodelc` bundles [bindings/ruby/lib/whisper/model/uri.rb:129-165]().

Sources: [bindings/ruby/lib/whisper/model/uri.rb:7-237](), [bindings/ruby/README.md:33-88](), [bindings/ruby/ext/ruby_whisper_context.c:115-146]()

---

## C Extension Implementation and Concurrency

The native C extension is initialized via `Init_whisper()` in `bindings/ruby/ext/ruby_whisper.c` [bindings/ruby/ext/ruby_whisper.c:122-198](). It registers module constants, logging facilities (`LogSettable`), VAD submodules, and context classes [bindings/ruby/ext/ruby_whisper.c:141-198]().

### Threading and GVL Handling
Long-running transcription routines (`whisper_full` and `whisper_full_parallel`) release the Ruby Global Interpreter Lock (GVL) using Ruby thread helpers. Callbacks triggered during transcription (such as `new_segment_callback`, `progress_callback`, and `encoder_begin_callback`) reacquire the GVL via `rb_thread_call_with_gvl()` to safely invoke Ruby blocks from C threads [bindings/ruby/ext/ruby_whisper_params.c:111-210]().

### Memory Views
Audio sample inputs accept standard arrays, custom objects responding to `:length` and `:each`, or Ruby `MemoryView` exports (32-bit float PCM data) [bindings/ruby/sig/whisper.rbs:140-148]().

Sources: [bindings/ruby/ext/ruby_whisper.c:1-198](), [bindings/ruby/ext/ruby_whisper_params.c:1-210](), [bindings/ruby/ext/ruby_whisper_context.c:1-941]()

---

## RBS Type Signatures

Type definitions for the gem are provided in `bindings/ruby/sig/whisper.rbs` [bindings/ruby/sig/whisper.rbs:1-183](). The type signatures cover:
* Module-level constants (`VERSION`, log levels, aheads presets) [bindings/ruby/sig/whisper.rbs:13-35]().
* Interfaces like `_Samples` and callback function types (`log_callback`, `new_segment_callback`, `progress_callback`, `abort_callback`) [bindings/ruby/sig/whisper.rbs:2-12]().
* Class definitions for `Whisper::Context`, `Whisper::Context::Params`, `Whisper::Segment`, and `Whisper::Model` [bindings/ruby/sig/whisper.rbs:55-183]().

Sources: [bindings/ruby/sig/whisper.rbs:1-183]()

---

## Test Suite and Fixtures

The test suite is defined within the `Rakefile` using `Rake::TestTask` [bindings/ruby/Rakefile:70-71](). Prior to running tests, Rake ensures required test fixtures are present [bindings/ruby/Rakefile:111]():
* `test/fixtures/jfk.wav`: Audio sample sourced from repository samples or downloaded via HTTP [bindings/ruby/Rakefile:72-85]().
* `test/fixtures/for-tests-ggml-parakeet-tdt.bin`: Parakeet model fixture used for validating ASR extensions [bindings/ruby/Rakefile:87-100]().
* `test/jfk_reader/jfk_reader.so`: A compiled test extension verifying `MemoryView` audio streaming [bindings/ruby/Rakefile:102-109]().

Sources: [bindings/ruby/Rakefile:1-111]()

---

# Page: Go, Java and Node Bindings

# Go, Java and Node Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/examples.yml](.github/workflows/examples.yml)
- [bindings/go/.gitignore](bindings/go/.gitignore)
- [bindings/go/LICENSE](bindings/go/LICENSE)
- [bindings/go/Makefile](bindings/go/Makefile)
- [bindings/go/README.md](bindings/go/README.md)
- [bindings/go/examples/go-whisper/flags.go](bindings/go/examples/go-whisper/flags.go)
- [bindings/go/examples/go-whisper/main.go](bindings/go/examples/go-whisper/main.go)
- [bindings/go/examples/go-whisper/process.go](bindings/go/examples/go-whisper/process.go)
- [bindings/go/go.mod](bindings/go/go.mod)
- [bindings/go/params.go](bindings/go/params.go)
- [bindings/go/pkg/whisper/consts.go](bindings/go/pkg/whisper/consts.go)
- [bindings/go/pkg/whisper/context.go](bindings/go/pkg/whisper/context.go)
- [bindings/go/pkg/whisper/context_test.go](bindings/go/pkg/whisper/context_test.go)
- [bindings/go/pkg/whisper/interface.go](bindings/go/pkg/whisper/interface.go)
- [bindings/go/pkg/whisper/model.go](bindings/go/pkg/whisper/model.go)
- [bindings/go/whisper.go](bindings/go/whisper.go)
- [bindings/go/whisper_test.go](bindings/go/whisper_test.go)
- [bindings/java/build.gradle](bindings/java/build.gradle)
- [bindings/java/gradlew](bindings/java/gradlew)
- [bindings/java/src/main/java/io/github/ggerganov/whispercpp/WhisperConstants.java](bindings/java/src/main/java/io/github/ggerganov/whispercpp/WhisperConstants.java)
- [bindings/java/src/main/java/io/github/ggerganov/whispercpp/WhisperContext.java](bindings/java/src/main/java/io/github/ggerganov/whispercpp/WhisperContext.java)
- [bindings/java/src/main/java/io/github/ggerganov/whispercpp/WhisperCpp.java](bindings/java/src/main/java/io/github/ggerganov/whispercpp/WhisperCpp.java)
- [bindings/java/src/main/java/io/github/ggerganov/whispercpp/WhisperCppJnaLibrary.java](bindings/java/src/main/java/io/github/ggerganov/whispercpp/WhisperCppJnaLibrary.java)
- [bindings/java/src/main/java/io/github/ggerganov/whispercpp/callbacks/GgmlAbortCallback.java](bindings/java/src/main/java/io/github/ggerganov/whispercpp/callbacks/GgmlAbortCallback.java)
- [bindings/java/src/main/java/io/github/ggerganov/whispercpp/params/WhisperAhead.java](bindings/java/src/main/java/io/github/ggerganov/whispercpp/params/WhisperAhead.java)
- [bindings/java/src/main/java/io/github/ggerganov/whispercpp/params/WhisperAheads.java](bindings/java/src/main/java/io/github/ggerganov/whispercpp/params/WhisperAheads.java)
- [bindings/java/src/main/java/io/github/ggerganov/whispercpp/params/WhisperContextParams.java](bindings/java/src/main/java/io/github/ggerganov/whispercpp/params/WhisperContextParams.java)
- [bindings/java/src/main/java/io/github/ggerganov/whispercpp/params/WhisperFullParams.java](bindings/java/src/main/java/io/github/ggerganov/whispercpp/params/WhisperFullParams.java)
- [bindings/java/src/test/java/io/github/ggerganov/whispercpp/WhisperCppTest.java](bindings/java/src/test/java/io/github/ggerganov/whispercpp/WhisperCppTest.java)
- [examples/addon.node/.gitignore](examples/addon.node/.gitignore)
- [examples/addon.node/CMakeLists.txt](examples/addon.node/CMakeLists.txt)
- [examples/addon.node/README.md](examples/addon.node/README.md)
- [examples/addon.node/__test__/whisper.spec.js](examples/addon.node/__test__/whisper.spec.js)
- [examples/addon.node/addon.cpp](examples/addon.node/addon.cpp)
- [examples/addon.node/index.js](examples/addon.node/index.js)
- [examples/addon.node/package-lock.json](examples/addon.node/package-lock.json)
- [examples/addon.node/package.json](examples/addon.node/package.json)
- [examples/addon.node/vad-example.js](examples/addon.node/vad-example.js)

</details>



## Purpose and Scope
This page documents the foreign function interface (FFI) bindings provided for `whisper.cpp` in non-C++ languages: the **Go** package (using CGO), the **Java** binding (using JNA), and the **Node.js** addon (using Node-API). It covers their internal implementation architecture, data flows, build configurations, and test suites.

---

## 1. Go Package and CGO Bindings (`bindings/go`)

The Go integration is split into a low-level CGO layer in `bindings/go` and an idiomatic, higher-level wrapper package in `bindings/go/pkg/whisper`. 

### Low-Level CGO Layer (`bindings/go/whisper.go`)
The low-level bindings wrap `include/whisper.h` and handle C-to-Go callback trampolines [bindings/go/whisper.go:1-63](). Because C functions cannot directly invoke Go functions without trampolines, CGO bridge functions like `whisper_new_segment_cb`, `whisper_progress_cb`, and `whisper_encoder_begin_cb` are defined in C blocks to forward events into Go-exported routines (`callNewSegment`, `callProgress`, `callEncoderBegin`) [bindings/go/whisper.go:19-49]().

### High-Level Wrapper (`bindings/go/pkg/whisper/`)
The package provides interfaces (`Model`, `Context`) and structs (`Segment`, `Token`) that manage model lifecycles, parameter configurations, and audio transcription processing [bindings/go/pkg/whisper/interface.go:23-95](). Parameter adjustments are mapped to underlying C configuration structures via `bindings/go/params.go` [bindings/go/params.go:18-185]().

### Build and Test Flow
The Go bindings compile a static library (`libwhisper.a`) via CMake, download testing models, and execute Go unit tests using the root `Makefile` [bindings/go/Makefile:32-45]().

Diagram: Go Binding Architecture and Data Flow

```mermaid
graph TD
    "GoApplication" -->|Calls API| "IdiomaticGoWrapper[bindings/go/pkg/whisper/context.go]"
    "IdiomaticGoWrapper[bindings/go/pkg/whisper/context.go]" -->|Configures Params| "CGOLayer[bindings/go/whisper.go]"
    "CGOLayer[bindings/go/whisper.go]" -->|Trampolines & Invokes| "WhisperCAPI[include/whisper.h]"
    "WhisperCAPI[include/whisper.h]" -->|Executes Graph| "GGMLTensorEngine"

    subgraph "Sources"
        "IdiomaticGoWrapper[bindings/go/pkg/whisper/context.go]"
        "CGOLayer[bindings/go/whisper.go]"
    end
```

**Sources:** [bindings/go/whisper.go:1-63](), [bindings/go/params.go:18-185](), [bindings/go/pkg/whisper/interface.go:23-95](), [bindings/go/Makefile:32-45]()

---

## 2. Java Binding and JNA (`bindings/java`)

The Java binding uses **Java Native Access (JNA)** to load compiled native shared libraries and invoke `whisper.h` entry points without writing custom JNI C++ wrapper code.

### Architecture & Mapping
- `WhisperCppJnaLibrary.java` maps native C functions to Java method definitions using JNA library loading.
- `WhisperCpp.java` provides a higher-level object-oriented service wrapper for model initialization and full transcription passes.
- Parameters and data structures are represented as JNA `Structure` classes (e.g., `WhisperFullParams`, `WhisperContextParams`) [bindings/java/src/test/java/io/github/ggerganov/whispercpp/WhisperCppTest.java:28-34]().

### Testing & Execution Flow
Java tests use JUnit 5 to read raw audio files (e.g., `samples/jfk.wav`), convert PCM bytes to float arrays [bindings/java/src/test/java/io/github/ggerganov/whispercpp/WhisperCppTest.java:75-94](), and invoke `fullTranscribe()` or `fullTranscribeWithTime()` [bindings/java/src/test/java/io/github/ggerganov/whispercpp/WhisperCppTest.java:97-137]().

| Java Class / Interface | Role | Source Pointer |
| :--- | :--- | :--- |
| `WhisperCpp` | High-level transcription API & initialization wrapper | `bindings/java/src/main/java/io/github/ggerganov/whispercpp/WhisperCpp.java` |
| `WhisperCppJnaLibrary` | Low-level JNA mapping of native symbols | `bindings/java/src/main/java/io/github/ggerganov/whispercpp/WhisperCppJnaLibrary.java` |
| `WhisperCppTest` | JUnit validation suite for greedy/beam search & audio parsing | `bindings/java/src/test/java/io/github/ggerganov/whispercpp/WhisperCppTest.java` |

**Sources:** [bindings/java/src/test/java/io/github/ggerganov/whispercpp/WhisperCppTest.java:1-147]()

---

## 3. Node.js Addon (`examples/addon.node`)

The Node.js integration is implemented as a native C++ Node-API addon (`addon.node`) built using `cmake-js`.

### C++ Implementation (`examples/addon.node/addon.cpp`)
The addon defines a `whisper_params` configuration structure [examples/addon.node/addon.cpp:14-65]() and wraps asynchronous execution in a `ProgressWorker` class derived from `Napi::AsyncWorker` [examples/addon.node/addon.cpp:150-176](). 
- **Progress Tracking**: Uses `Napi::ThreadSafeFunction` (`tsfn`) to safely relay execution progress updates from background worker threads back to JavaScript callbacks [examples/addon.node/addon.cpp:155-163](), [examples/addon.node/addon.cpp:204-206]().
- **Async Execution**: `Execute()` invokes the native transcription routine on a background thread, while `OnOK()` constructs JavaScript objects and arrays representing the final transcription segments and detected languages [examples/addon.node/addon.cpp:173-201]().

Diagram: Node.js Addon Execution Flow

```mermaid
graph TD
    "JavaScriptAPI[whisperAsync]" -->|Passes Options Obj| "ProgressWorker[examples/addon.node/addon.cpp]"
    "ProgressWorker[examples/addon.node/addon.cpp]" -->|Spawns Background Thread| "ExecuteTask[Execute -> run_with_progress]"
    "ExecuteTask[Execute -> run_with_progress]" -->|Invokes C++ API| "WhisperCore[whisper.cpp]"
    "ExecuteTask[Execute -> run_with_progress]" -->|ThreadSafeFunction tsfn| "OnProgressCB[OnProgress JS Callback]"
    "ExecuteTask[Execute -> run_with_progress]" -->|Task Complete| "OnOK[OnOK -> Returns Promise Resolution]"

    subgraph "Sources"
        "ProgressWorker[examples/addon.node/addon.cpp]"
    end
```

### Build & Test Flows
- **Compilation**: Compiled via `cmake-js compile -T addon.node -B Release` as configured in GitHub Actions workflows [.github/workflows/examples.yml:43]().
- **Test Suite**: Executed via Jest (`npm run test`) validating parameter parsing, VAD integration, error handling, and language detection [examples/addon.node/__test__/whisper.spec.js:20-132]().

**Sources:** [examples/addon.node/addon.cpp:14-206](), [examples/addon.node/__test__/whisper.spec.js:1-133](), [.github/workflows/examples.yml:15-53]()

---

# Page: WebAssembly and JavaScript

# WebAssembly and JavaScript

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/CMakeLists.txt](bindings/CMakeLists.txt)
- [bindings/javascript/CMakeLists.txt](bindings/javascript/CMakeLists.txt)
- [bindings/javascript/README.md](bindings/javascript/README.md)
- [bindings/javascript/emscripten.cpp](bindings/javascript/emscripten.cpp)
- [bindings/javascript/package-tmpl.json](bindings/javascript/package-tmpl.json)
- [bindings/javascript/whisper.js](bindings/javascript/whisper.js)
- [examples/bench.wasm/CMakeLists.txt](examples/bench.wasm/CMakeLists.txt)
- [examples/bench.wasm/README.md](examples/bench.wasm/README.md)
- [examples/bench.wasm/index-tmpl.html](examples/bench.wasm/index-tmpl.html)
- [examples/command.wasm/README.md](examples/command.wasm/README.md)
- [examples/command.wasm/index-tmpl.html](examples/command.wasm/index-tmpl.html)
- [examples/command/README.md](examples/command/README.md)
- [examples/helpers.js](examples/helpers.js)
- [examples/lsp/README.md](examples/lsp/README.md)
- [examples/server.py](examples/server.py)
- [examples/stream.wasm/README.md](examples/stream.wasm/README.md)
- [examples/stream.wasm/emscripten.cpp](examples/stream.wasm/emscripten.cpp)
- [examples/stream.wasm/index-tmpl.html](examples/stream.wasm/index-tmpl.html)
- [examples/stream/README.md](examples/stream/README.md)
- [examples/sycl/README.md](examples/sycl/README.md)
- [examples/talk-llama/README.md](examples/talk-llama/README.md)
- [examples/wchess/README.md](examples/wchess/README.md)
- [examples/wchess/wchess.wasm/CMakeLists.txt](examples/wchess/wchess.wasm/CMakeLists.txt)
- [examples/wchess/wchess.wasm/index-tmpl.html](examples/wchess/wchess.wasm/index-tmpl.html)
- [examples/whisper.wasm/CMakeLists.txt](examples/whisper.wasm/CMakeLists.txt)
- [examples/whisper.wasm/README.md](examples/whisper.wasm/README.md)
- [examples/whisper.wasm/emscripten.cpp](examples/whisper.wasm/emscripten.cpp)
- [examples/whisper.wasm/index-tmpl.html](examples/whisper.wasm/index-tmpl.html)

</details>



## Purpose and Scope

This page documents the WebAssembly (WASM) and JavaScript integration layer in `whisper.cpp`, enabling the Whisper ASR transformer model to execute entirely client-side inside web browsers. Using [Emscripten](https://emscripten.org/), the C++ core of `whisper.cpp` and `ggml` is compiled into WASM modules utilizing 128-bit WebAssembly SIMD intrinsics `[examples/whisper.wasm/README.md:11-12]`. 

The scope includes the Emscripten binding code (`bindings/javascript/emscripten.cpp`), the browser-facing build configuration (`examples/whisper.wasm/CMakeLists.txt`), threading support via `coi-serviceworker.js`, and the suite of browser demonstration applications: `whisper.wasm`, `stream.wasm`, `command.wasm`, `bench.wasm`, and `wchess.wasm`.

Sources: `examples/whisper.wasm/README.md:1-68()`, `bindings/javascript/emscripten.cpp:1-94()`

---

## Emscripten C++ to JavaScript Bindings

The JavaScript binding bridges browser scripting environments with the native C++ functions exposed by `whisper.h`. The Emscripten bindings are defined using `EMSCRIPTEN_BINDINGS` macros, mapping C++ functions and runtime wrappers to callable JavaScript objects `[bindings/javascript/emscripten.cpp:20-93]`.

### Key Exposed Functions

- `init(path_model)`: Wraps `whisper_init_from_file_with_params` to load a GGUF/GGML model file into global context `g_context` `[bindings/javascript/emscripten.cpp:21-32]`.
- `free()`: Releases the model context via `whisper_free` `[bindings/javascript/emscripten.cpp:34-39]`.
- `full_default(audio, lang, translate)`: Configures a `whisper_full_params` structure with greedy sampling, sets up thread counts based on `std::thread::hardware_concurrency()`, copies audio buffers from JavaScript typed arrays into WebAssembly heap memory, and invokes `whisper_full` `[bindings/javascript/emscripten.cpp:41-92]`.

```mermaid
graph TD
    A["JavaScript Frontend"] -->| "init(path_model)" | B["emscripten::function('init')"]
    B -->| "whisper_init_from_file_with_params" | C["struct whisper_context* g_context"]
    A -->| "full_default(audio, lang, translate)" | D["emscripten::function('full_default')"]
    D -->| "whisper_full_params" | E["whisper_full(...)"]
    E -->| "GGML Tensor Ops" | F["WebAssembly Heap (HEAPU8)"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: Emscripten binding architecture bridging JavaScript invocation to native Whisper C++ execution.*

Sources: `bindings/javascript/emscripten.cpp:1-94()`

---

## Data Flow and Memory Management

Passing audio data from the browser's JavaScript runtime to the WebAssembly heap requires copying floating-point PCM samples into a shared memory layout. 

1. **Audio Acquisition**: Audio is captured via HTML5 file inputs or microphone streams (via `MediaStreamAPI`) at a sample rate of 16kHz (`WHISPER_SAMPLE_RATE`).
2. **Buffer Allocation**: The Emscripten binding extracts the length (`n`) of the incoming JavaScript audio array `[bindings/javascript/emscripten.cpp:58]`.
3. **Memory View Creation**: A vector `pcmf32` is resized to `n`, and a memory view is constructed over Emscripten's exported `HEAPU8` buffer (`emscripten::val::module_property("HEAPU8")`) `[bindings/javascript/emscripten.cpp:60-65]`.
4. **Data Copy**: JavaScript copies audio bytes into the WASM memory view via `.call<void>("set", audio)` `[bindings/javascript/emscripten.cpp:66]`.
5. **Inference Execution**: `whisper_full` processes the PCM buffer in the WebAssembly module, utilizing multi-threading constrained by `INITIAL_MEMORY=512MB` and `MAXIMUM_MEMORY=2000MB` with memory growth enabled `[examples/whisper.wasm/CMakeLists.txt:35-37]`, `[bindings/javascript/emscripten.cpp:87]`.

```mermaid
sequenceDiagram
    participant JS as "JavaScript Runtime"
    participant WASM as "Emscripten HEAPU8"
    participant CPP as "whisper_full"

    JS->>JS: "Capture Audio Float32Array"
    JS->>WASM: "Allocate vector pcmf32.resize(n)"
    JS->>WASM: "memoryView.set(audio)"
    WASM->>CPP: "whisper_full(g_context, params, pcmf32.data(), n)"
    CPP-->>JS: "Print Realtime / Emit Transcripts"
```
*Figure 2: Sequence of data transfer from JavaScript audio arrays to the WebAssembly memory heap.*

Sources: `bindings/javascript/emscripten.cpp:41-93()`, `examples/whisper.wasm/CMakeLists.txt:31-41()`

---

## WASM Demo Applications

`whisper.cpp` provides several specialized WASM demonstration applications located under `examples/`. Each demo targets a specific use case and is compiled using Emscripten via CMake.

| Demo Name | Source Directory | Primary Purpose |
| :--- | :--- | :--- |
| **whisper.wasm** | `examples/whisper.wasm/` | General-purpose file & microphone transcription with model download options (`tiny`, `base`, `small`, and quantized variants) `[examples/whisper.wasm/README.md:1-18]`, `[examples/whisper.wasm/CMakeLists.txt:44-50]`. |
| **stream.wasm** | `examples/stream.wasm/` | Real-time streaming transcription of microphone audio sliced into rolling windows `[examples/stream.wasm/README.md:1-5]`, `[examples/stream.wasm/index-tmpl.html:4-4]`. |
| **command.wasm** | `examples/command.wasm/` | Voice assistant example that classifies recognized speech into restricted command vocabularies `[examples/command.wasm/README.md:1-5]`. |
| **bench.wasm** | `examples/bench.wasm/` | Performance benchmarking suite measuring token throughput and graph processing latency in browser runtimes `[examples/bench.wasm/README.md:1-5]`. |
| **wchess.wasm** | `examples/wchess/` | Voice-controlled chess game integrating speech command recognition with chess move validation `[examples/whisper.wasm/README.md:55]`. |

Sources: `examples/whisper.wasm/README.md:1-68()`, `examples/stream.wasm/README.md:1-46()`, `examples/command.wasm/README.md:1-48()`, `examples/bench.wasm/README.md:1-48()`, `examples/whisper.wasm/CMakeLists.txt:1-51()`

---

## Build System and Multithreading Configuration

Building the WASM targets requires [Emscripten SDK](https://emscripten.org/) and `emcmake`. 

```bash
git clone https://github.com/ggml-org/whisper.cpp
cd whisper.cpp
mkdir build-em && cd build-em
emcmake cmake ..
make -j
```
*Figure 3: Emscripten CMake build sequence.*

### Single File vs. Modular Outputs

By default, the WASM targets are built with `WHISPER_WASM_SINGLE_FILE=ON`, which embeds the compiled WebAssembly binary as a base64 encoded string directly inside the main JavaScript file (`main.js`) `[examples/whisper.wasm/README.md:55-58]`. Passing `-DWHISPER_WASM_SINGLE_FILE=OFF` instructs CMake to generate a discrete `.wasm` binary file (e.g., `libmain.wasm`) `[examples/whisper.wasm/README.md:59-63]`.

### Multithreading and Cross-Origin Isolation (`coi-serviceworker.js`)

Because `whisper.cpp` leverages pthreads (`-s USE_PTHREADS=1`) for parallel matrix operations across CPU cores, browsers require **Cross-Origin Isolation** headers (`Cross-Origin-Opener-Policy: same-origin` and `Cross-Origin-Embedder-Policy: require-corp`) to enable `SharedArrayBuffer`. The demo pages automatically include `coi-serviceworker.js` to register a service worker that injects these isolation headers locally when served via Python or static web servers `[examples/whisper.wasm/index-tmpl.html:27]`, `[examples/whisper.wasm/CMakeLists.txt:33]`.

Sources: `examples/whisper.wasm/README.md:29-68()`, `examples/whisper.wasm/CMakeLists.txt:1-51()`, `examples/whisper.wasm/index-tmpl.html:1-30()`

---

# Page: Building and Deployment

# Building and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CMakeLists.txt](CMakeLists.txt)
- [Makefile](Makefile)
- [README.md](README.md)
- [examples/CMakeLists.txt](examples/CMakeLists.txt)
- [examples/talk-llama/CMakeLists.txt](examples/talk-llama/CMakeLists.txt)
- [ggml/CMakeLists.txt](ggml/CMakeLists.txt)
- [ggml/cmake/common.cmake](ggml/cmake/common.cmake)
- [ggml/include/ggml-opencl.h](ggml/include/ggml-opencl.h)
- [ggml/include/ggml-webgpu.h](ggml/include/ggml-webgpu.h)
- [ggml/src/CMakeLists.txt](ggml/src/CMakeLists.txt)
- [ggml/src/ggml-backend-reg.cpp](ggml/src/ggml-backend-reg.cpp)
- [ggml/src/ggml-cpu/CMakeLists.txt](ggml/src/ggml-cpu/CMakeLists.txt)
- [ggml/src/ggml-cpu/llamafile/sgemm.cpp](ggml/src/ggml-cpu/llamafile/sgemm.cpp)
- [ggml/src/ggml-cpu/llamafile/sgemm.h](ggml/src/ggml-cpu/llamafile/sgemm.h)
- [ggml/src/ggml-cuda/CMakeLists.txt](ggml/src/ggml-cuda/CMakeLists.txt)
- [ggml/src/ggml-hip/CMakeLists.txt](ggml/src/ggml-hip/CMakeLists.txt)
- [ggml/src/ggml-musa/CMakeLists.txt](ggml/src/ggml-musa/CMakeLists.txt)
- [scripts/sync-llama.sh](scripts/sync-llama.sh)

</details>



This page provides a high-level overview of whisper.cpp's build system, cross-platform compilation configurations, continuous integration pipelines, and containerization strategies. whisper.cpp uses CMake as its primary build configuration framework [CMakeLists.txt:1-25](), bridging the core library with the GGML computation backend and diverse hardware acceleration targets [README.md:15-32]().

For detailed technical coverage, refer to the following child pages:
- [Build System](#4.1) — CMake build configurations, Makefile wrappers, backend options, deprecated flag mappings, package configs, and variant generation.
- [Cross-Platform Support](#4.2) — Platform-specific build configurations for Linux, macOS/Apple XCFramework, Windows, iOS, Android, FreeBSD, and WebAssembly.
- [CI/CD Pipeline](#4.3) — GitHub Actions workflows, matrix builds, sanitizers, release artifact generation, and testing scripts.
- [Docker Images](#4.4) — DevOps Dockerfiles for CPU, CUDA, MUSA, Intel, and Vulkan backends, along with publishing workflows.

## Build System Overview

whisper.cpp relies on **CMake** as its core build system, supported by convenience `Makefile` rules [Makefile:5-9]() for rapid local development and model execution. The configuration is organized hierarchically, connecting the root project definitions with `ggml/CMakeLists.txt` and example targets.

```mermaid
graph TB
    subgraph "Configuration Entry Points"
        RootCMake["CMakeLists.txt<br/>Root project configuration"]
        Makefile["Makefile<br/>Convenience wrapper"]
        GGMLCMake["ggml/CMakeLists.txt<br/>GGML & Backend selection"]
    end

    subgraph "Core Components"
        SrcCMake["src/CMakeLists.txt<br/>Whisper library targets"]
        ExamplesCMake["examples/CMakeLists.txt<br/>Applications & Servers"]
    end

    subgraph "Build Outputs"
        LibWhisper["libwhisper.a/so<br/>Core library"]
        LibGGML["libggml.a/so<br/>Tensor engine"]
        Executables["whisper-cli<br/>whisper-server<br/>quantize"]
    end

    RootCMake --> GGMLCMake
    RootCMake --> SrcCMake
    RootCMake --> ExamplesCMake
    Makefile --> RootCMake

    SrcCMake --> LibWhisper
    GGMLCMake --> LibGGML
    ExamplesCMake --> Executables
```
Sources: [CMakeLists.txt:1-50](), [Makefile:5-9](), [ggml/CMakeLists.txt:1-88]()

For comprehensive details on CMake configurations, variant generation, and package configs, see [Build System](#4.1).

## Cross-Platform Support

whisper.cpp is designed for zero-dependency portability across desktop, mobile, embedded, and browser environments. The build system adapts to target architectures via platform checks, enabling hardware-specific instruction sets (such as AVX2, ARM NEON, SME/SVE, and VSX) and platform acceleration libraries (such as Apple Metal and CoreML).

| Platform | Architectures | Primary Build Tools | Key Features |
|----------|---------------|---------------------|--------------|
| **Linux** | x86_64, ARM64, PPC64LE | CMake, Make | Full backend support (CUDA, Vulkan, SYCL, etc.) |
| **macOS** | x86_64, ARM64 | CMake, Xcode | Metal GPU acceleration, Accelerate, CoreML/ANE |
| **Windows** | x86, x64 | CMake, MSVC, MinGW | CUDA, Vulkan, and SYCL backends |
| **iOS** | ARM64 | Xcode, CMake | XCFramework, Metal, CoreML integration |
| **Android** | ARMv7, ARM64, x86 | Gradle, NDK | JNI bindings, mobile CPU micro-kernels |
| **WebAssembly** | wasm32 | Emscripten | Browser-based execution, single-file JS/WASM output |

Sources: [README.md:35-46](), [CMakeLists.txt:52-69](), [ggml/src/ggml-cpu/CMakeLists.txt:100-115]()

For detailed platform-specific toolchains and build guides, see [Cross-Platform Support](#4.2).

## CI/CD Pipeline

To ensure multi-platform stability and regression-free releases, whisper.cpp employs a comprehensive GitHub Actions CI/CD pipeline. The pipeline executes matrix builds across operating systems, compilers, and hardware backends, while incorporating runtime sanitizers (`WHISPER_SANITIZE_THREAD`, `WHISPER_SANITIZE_ADDRESS`, `WHISPER_SANITIZE_UNDEFINED`) [CMakeLists.txt:97-101]() to catch memory and threading defects.

```mermaid
graph LR
    subgraph "CI/CD Pipeline"
        PR["Pull Request / Push"] --> Matrix["Matrix Builds<br/>Linux / macOS / Windows"]
        Matrix --> Sanitizers["Sanitizers<br/>Thread / Address / Undefined"]
        Matrix --> Tests["Test Suites<br/>Unit & Accuracy Tests"]
        Tests --> Artifacts["Release Artifacts<br/>Binaries & Packages"]
    end
```
Sources: [CMakeLists.txt:97-101](), [ggml/src/CMakeLists.txt:11-26]()

For complete documentation on workflow definitions, sanitizer flags, and test harnesses, see [CI/CD Pipeline](#4.3).

## Docker Images and Deployment

For cloud and containerized deployments, the repository provides a `.devops` container ecosystem. These Dockerfiles package whisper.cpp with specific hardware acceleration runtimes—such as NVIDIA CUDA, Moore Threads MUSA, Intel SYCL, and Vulkan—allowing seamless deployment in isolated environments.

Sources: [README.md:45]()

For information on Dockerfile variants and container publishing workflows, see [Docker Images](#4.4).

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-android.yml](.github/workflows/build-android.yml)
- [.gitignore](.gitignore)
- [CMakeLists.txt](CMakeLists.txt)
- [Makefile](Makefile)
- [README.md](README.md)
- [cmake/DefaultTargetOptions.cmake](cmake/DefaultTargetOptions.cmake)
- [cmake/FindFFmpeg.cmake](cmake/FindFFmpeg.cmake)
- [cmake/whisper-config.cmake.in](cmake/whisper-config.cmake.in)
- [examples/CMakeLists.txt](examples/CMakeLists.txt)
- [examples/common-whisper.cpp](examples/common-whisper.cpp)
- [examples/common-whisper.h](examples/common-whisper.h)
- [examples/ffmpeg-transcode.cpp](examples/ffmpeg-transcode.cpp)
- [examples/talk-llama/CMakeLists.txt](examples/talk-llama/CMakeLists.txt)
- [ggml/CMakeLists.txt](ggml/CMakeLists.txt)
- [ggml/cmake/common.cmake](ggml/cmake/common.cmake)
- [ggml/include/ggml-opencl.h](ggml/include/ggml-opencl.h)
- [ggml/include/ggml-webgpu.h](ggml/include/ggml-webgpu.h)
- [ggml/src/CMakeLists.txt](ggml/src/CMakeLists.txt)
- [ggml/src/ggml-backend-reg.cpp](ggml/src/ggml-backend-reg.cpp)
- [ggml/src/ggml-cpu/CMakeLists.txt](ggml/src/ggml-cpu/CMakeLists.txt)
- [ggml/src/ggml-cpu/llamafile/sgemm.cpp](ggml/src/ggml-cpu/llamafile/sgemm.cpp)
- [ggml/src/ggml-cpu/llamafile/sgemm.h](ggml/src/ggml-cpu/llamafile/sgemm.h)
- [ggml/src/ggml-cuda/CMakeLists.txt](ggml/src/ggml-cuda/CMakeLists.txt)
- [ggml/src/ggml-hip/CMakeLists.txt](ggml/src/ggml-hip/CMakeLists.txt)
- [ggml/src/ggml-musa/CMakeLists.txt](ggml/src/ggml-musa/CMakeLists.txt)
- [models/convert-silero-vad-to-ggml.py](models/convert-silero-vad-to-ggml.py)
- [samples/.gitignore](samples/.gitignore)
- [samples/jfk.mp3](samples/jfk.mp3)
- [scripts/sync-llama.sh](scripts/sync-llama.sh)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/aneforge/whisper-aneforge.cpp](src/aneforge/whisper-aneforge.cpp)
- [src/aneforge/whisper-aneforge.h](src/aneforge/whisper-aneforge.h)
- [src/whisper-arch.h](src/whisper-arch.h)
- [tests/test-common-utf8.cpp](tests/test-common-utf8.cpp)

</details>



## Purpose and Scope

This document describes the CMake-based build system used to compile `whisper.cpp` and its dependencies. The system coordinates compilation of the whisper library (`whisper`), the GGML tensor library (`ggml`, `ggml-base`), hardware acceleration backends, and application targets (`whisper-cli`, `whisper-server`). It manages backend selection, CPU instruction set variants, deprecated flag mappings, package configuration files (`pkg-config` and CMake config templates), and platform-specific optimizations like Arm KleidiAI.

See [Backend System](2.3) for runtime backend registration and scheduling. See [Cross-Platform Support](4.2) for platform-specific packaging and deployment.

Sources: [CMakeLists.txt:1-150](), [ggml/CMakeLists.txt:1-189]()

## Build System Architecture

The build system consists of a hierarchical CMake configuration wrapped by a top-level `Makefile`. The root configuration file [CMakeLists.txt:1-50]() initializes the project, configures versioning via [cmake/build-info.cmake](), and includes the GGML subdirectory through `add_subdirectory(ggml)` [CMakeLists.txt:168-168](). GGML's configuration file [ggml/CMakeLists.txt:1-50]() defines global build options, while [ggml/src/CMakeLists.txt:192-232]() manages backend and core library compilation targets.

```mermaid
graph TB
    Makefile["Makefile"]
    
    subgraph "CMake Entities"
        RootCMake["CMakeLists.txt"]
        GGMLRoot["ggml/CMakeLists.txt"]
        GGMLSrc["ggml/src/CMakeLists.txt"]
        CPUCMake["ggml/src/ggml-cpu/CMakeLists.txt"]
        SrcWhisper["src/CMakeLists.txt"]
        ExamplesCMake["examples/CMakeLists.txt"]
    end
    
    subgraph "Generated Code Targets"
        GGMLBase["ggml-base"]
        GGMLLib["ggml"]
        CPUVariants["ggml-cpu-<tag_name>"]
        WhisperLib["whisper"]
        Apps["common / whisper-cli"]
    end
    
    Makefile -->|"invokes cmake"| RootCMake
    RootCMake -->|"add_subdirectory(ggml)"| GGMLRoot
    RootCMake -->|"includes"| SrcWhisper
    RootCMake -->|"includes"| ExamplesCMake
    
    GGMLRoot --> GGMLSrc
    GGMLSrc --> CPUCMake
    
    GGMLSrc --> GGMLBase
    GGMLSrc --> GGMLLib
    CPUCMake --> CPUVariants
    SrcWhisper --> WhisperLib
    ExamplesCMake --> Apps
```

Sources: [CMakeLists.txt:1-168](), [Makefile:1-58](), [ggml/CMakeLists.txt:1-189](), [ggml/src/CMakeLists.txt:1-208](), [ggml/src/ggml-cpu/CMakeLists.txt:1-105]()

## Configuration System and Deprecated Flag Mapping

CMake options control backend selection, CPU instruction sets, and build components. Options are defined in [ggml/CMakeLists.txt:85-189]() and [CMakeLists.txt:59-120](). 

### Deprecated Option Migration
To maintain backwards compatibility while transitioning flags to upstream GGML conventions, the top-level `CMakeLists.txt` implements the `whisper_option_depr()` helper function [CMakeLists.txt:131-136](). This function inspects deprecated `WHISPER_*` flags, emits warnings or fatal errors, and automatically forwards them to their new `GGML_*` equivalents [CMakeLists.txt:138-150]().

| Deprecated Option | Replacement Option | Action / Severity |
|-------------------|--------------------|-------------------|
| `WHISPER_CUBLAS` | `GGML_CUDA` | Fatal Error [CMakeLists.txt:138-138]() |
| `WHISPER_CUDA` | `GGML_CUDA` | Warning [CMakeLists.txt:139-139]() |
| `WHISPER_METAL` | `GGML_METAL` | Warning [CMakeLists.txt:141-141]() |
| `WHISPER_RPC` | `GGML_RPC` | Warning [CMakeLists.txt:145-145]() |
| `WHISPER_SYCL` | `GGML_SYCL` | Warning [CMakeLists.txt:146-146]() |
| `WHISPER_CCACHE` | `GGML_CCACHE` | Warning [CMakeLists.txt:148-148]() |
| `WHISPER_FFMPEG` | `WHISPER_COMMON_FFMPEG` | Warning [CMakeLists.txt:149-149]() |

```mermaid
graph TB
    subgraph "Option Evaluation Space"
        CheckOld["Check WHISPER_* Flag in CMakeLists.txt"]
        IsSet{"Is Option Defined?"}
        EmitMsg["whisper_option_depr()<br/>CMakeLists.txt:131-136"]
        SetNew["Set GGML_* Equivalent ON"]
    end
    
    CheckOld --> IsSet
    IsSet -->|Yes| EmitMsg
    EmitMsg --> SetNew
    IsSet -->|No| End["Proceed with Compilation"]
    SetNew --> End
```

Sources: [CMakeLists.txt:131-150](), [ggml/CMakeLists.txt:85-189]()

## Backend Selection and Registration

Backends are managed via the `ggml-base` and `ggml` targets. The backend registry struct `ggml_backend_registry` located in `ggml/src/ggml-backend-reg.cpp` contains initialization logic to register available backends based on compile-time definitions like `GGML_USE_CUDA` or `GGML_USE_METAL` [ggml/src/ggml-backend-reg.cpp:115-174]().

### Backend Compilation Modes

The `GGML_BACKEND_DL` option determines whether backends are statically linked or dynamically loaded:
- **Static linking** (`GGML_BACKEND_DL=OFF`, default): Backends are compiled and registered directly in the `ggml_backend_registry` constructor [ggml/src/ggml-backend-reg.cpp:115-174]().
- **Dynamic loading** (`GGML_BACKEND_DL=ON`): Backends are compiled as dynamic libraries and loaded at runtime using `load_backend()` [ggml/src/ggml-backend-reg.cpp:220-252](). This mode requires `BUILD_SHARED_LIBS=ON` [ggml/src/CMakeLists.txt:188-190]().

Sources: [ggml/src/ggml-backend-reg.cpp:115-252](), [ggml/src/CMakeLists.txt:188-192]()

## Package Configuration and Pkg-Config Support

To enable external projects to consume `whisper.cpp` and `ggml` via standard dependency mechanisms, the build system generates configuration files and `pkg-config` descriptors during configuration time.

- **CMake Package Configs**: Utilizing template files such as `ggml/cmake/ggml-config.cmake.in` and `cmake/whisper-config.cmake.in`, the build system exports targets (`ggml::ggml`, `ggml::ggml-base`, and individual backend targets) along with their required link libraries and compile features [cmake/whisper-config.cmake.in]().
- **Pkg-Config Files**: The build system generates `.pc` files (such as `cmake/whisper.pc.in` and `cmake/parakeet.pc.in`) allowing projects using GNU Autotools or pkg-config to query include directories (`-I`), library paths (`-L`), and linked libraries (`-lwhisper`).

Sources: [ggml/cmake/ggml-config.cmake.in:1-181](), [cmake/whisper-config.cmake.in](), [cmake/whisper.pc.in](), [cmake/parakeet.pc.in]()

## CPU Backend, KleidiAI, and Variant Generation

The CPU backend implementation is located in `ggml/src/ggml-cpu/`. It supports generating multiple architecture variants using helper functions defined in `ggml/src/ggml-cpu/CMakeLists.txt`.

### Variant Generation Functions
- `ggml_add_cpu_backend_variant_impl(tag_name)`: Creates specific CPU backend variant libraries (e.g., `ggml-cpu-<tag_name>`) with custom architecture flags [ggml/src/ggml-cpu/CMakeLists.txt:20-28]().
- `ggml_add_cpu_backend_features(cpu_name arch)`: Compiles feature-detection code as a separate object target (`${cpu_name}-feats`) without global architecture flags, preventing LTO from prematurely optimizing out runtime instruction checks [ggml/src/ggml-cpu/CMakeLists.txt:1-18]().

### KleidiAI Integration
KleidiAI provides optimized micro-kernels for Arm CPUs, including support for DOTPROD, I8MM, SVE, and SME [ggml/src/ggml-cpu/kleidiai/kleidiai.cpp:61-70](). The build system incorporates these via `ggml_kleidiai_context` when `GGML_CPU_KLEIDIAI` is enabled [ggml/src/ggml-cpu/CMakeLists.txt:153-153]().

| Feature | Kernel Selection | Source File |
|---------|------------------|-------------|
| SME | `sme2_mopa`, `sme2_dot` | [ggml/src/ggml-cpu/kleidiai/kernels.cpp:12-15]() |
| I8MM | `neon_i8mm` | [ggml/src/ggml-cpu/kleidiai/kernels.cpp:11-11]() |
| DOTPROD | `neon_dotprod` | [ggml/src/ggml-cpu/kleidiai/kernels.cpp:8-10]() |
| SVE | `sve_i8mm`, `sve_dotprod` | [ggml/src/ggml-cpu/kleidiai/kernels.cpp:20-21]() |

Sources: [ggml/src/ggml-cpu/CMakeLists.txt:1-80](), [ggml/src/ggml-cpu/kleidiai/kleidiai.cpp:61-82](), [ggml/src/ggml-cpu/kleidiai/kernels.cpp:1-44]()

## Target Generation and Dependencies

The build produces libraries and executables with dependencies managed through CMake's `target_link_libraries()`.

### Core Library Targets

```mermaid
graph TB
    subgraph "GGML Targets"
        GGMLBase["ggml-base"]
        GGMLLib["ggml"]
    end
    
    subgraph "Whisper Targets"
        Whisper["whisper"]
        Whisper -->|PUBLIC| GGMLLib
    end
    
    subgraph "Application Targets"
        Common["common"]
        CLI["whisper-cli"]
        Server["whisper-server"]
        Common -->|PRIVATE| Whisper
        CLI --> Common
        Server --> Common
    end
```

Sources: [ggml/src/CMakeLists.txt:192-232](), [examples/CMakeLists.txt:50-65]()

### Application Dependencies

Applications in `examples/` link against both `whisper` and `common`. Some applications require additional third-party libraries:

| Application | Key Dependencies | Special Libraries |
|-------------|------------------|-------------------|
| `whisper-cli` | `whisper`, `common` | - |
| `whisper-server` | `whisper`, `common`, `json_cpp` | [examples/CMakeLists.txt:107-107]() |
| `whisper-stream` | `whisper`, `common`, `common-sdl` | `SDL2` [examples/CMakeLists.txt:111-111]() |
| `talk-llama` | `whisper`, `common`, `common-sdl` | `SDL2` [examples/CMakeLists.txt:113-113]() |

The `common` target provides shared utility functions like `ffmpeg-transcode.cpp` if `WHISPER_COMMON_FFMPEG` is enabled [examples/CMakeLists.txt:23-47]().

Sources: [ggml/src/CMakeLists.txt:192-232](), [examples/CMakeLists.txt:1-121]()

## Build Workflow and Commands

The build system supports both direct CMake usage and Makefile targets for common operations.

### Primary Build Commands

| Command | Purpose |
|---------|---------|
| `cmake -B build` | Configure the project [README.md:82-82]() |
| `cmake --build build -j --config Release` | Compile the project [README.md:83-83]() |
| `make base.en` | Download `base.en` model and run inference [Makefile:42-58]() |
| `make samples` | Download extra audio samples [Makefile:11-21]() |

### Makefile Automation
The `Makefile` serves as a wrapper for common development tasks, including model downloads via `models/download-ggml-model.sh` and running the `whisper-cli` example on test samples [Makefile:42-58]().

Sources: [README.md:81-87](), [Makefile:1-58]()

---

# Page: Cross-Platform Support

# Cross-Platform Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-clang.yml](.github/workflows/build-clang.yml)
- [.github/workflows/build-coreml.yml](.github/workflows/build-coreml.yml)
- [.github/workflows/build-cpu.yml](.github/workflows/build-cpu.yml)
- [.github/workflows/build-freebsd.yml](.github/workflows/build-freebsd.yml)
- [.github/workflows/build-gcc.yml](.github/workflows/build-gcc.yml)
- [.github/workflows/build-macos.yml](.github/workflows/build-macos.yml)
- [.github/workflows/build-quantize.yml](.github/workflows/build-quantize.yml)
- [.github/workflows/build-sanitize.yml](.github/workflows/build-sanitize.yml)
- [.github/workflows/build-sycl.yml](.github/workflows/build-sycl.yml)
- [.github/workflows/build-vad.yml](.github/workflows/build-vad.yml)
- [.github/workflows/build-wasm.yml](.github/workflows/build-wasm.yml)
- [.github/workflows/build-windows.yml](.github/workflows/build-windows.yml)
- [.github/workflows/deploy-examples-wasm.yml](.github/workflows/deploy-examples-wasm.yml)
- [build-xcframework.sh](build-xcframework.sh)
- [scripts/apple/validate-apps.sh](scripts/apple/validate-apps.sh)
- [scripts/apple/validate-ios.sh](scripts/apple/validate-ios.sh)
- [scripts/apple/validate-macos.sh](scripts/apple/validate-macos.sh)
- [scripts/apple/validate-tvos.sh](scripts/apple/validate-tvos.sh)

</details>



## Purpose and Scope

This document details whisper.cpp's cross-platform build configurations, supported operating systems and architectures, and platform-specific compilation logic. It covers how the build systems for Linux, macOS/Apple XCFramework, Windows, iOS, Android, FreeBSD, and WebAssembly handle target-specific optimizations, dependencies, and toolchains. For hardware acceleration backends (CUDA, Metal, Vulkan), see [Hardware Acceleration](#2.4). For CI/CD execution flows, see [CI/CD Pipeline](#4.3).

---

## 1. Overview

whisper.cpp supports multiple operating systems and CPU architectures through a unified CMake-based build system and conditional preprocessor directives. The codebase maintains a single source tree that adapts to target platforms at build time via platform-specific toolchain files and build options.

**Supported Platforms:**
- **Desktop:** Linux, macOS, Windows, FreeBSD
- **Mobile:** iOS, visionOS, tvOS, Android
- **Web:** WebAssembly (Emscripten / WebGPU)
- **Container:** Docker images for `linux/amd64` and `linux/arm64`

**Supported Architectures:**
- **x86:** `x86_64` (SSE4.2, AVX, AVX2, AVX-512, AMX)
- **ARM:** `ARMv7-a`, `ARMv8-a` (`arm64`), NEON, SVE, SVE2
- **POWER:** `ppc64le` with VSX extensions

Sources: [.github/workflows/build-gcc.yml:44](), [examples/whisper.android/lib/src/main/jni/whisper/CMakeLists.txt:72-76]()

---

## 2. Desktop Operating Systems

### Linux

Linux builds rely on standard GNU toolchains (GCC/Clang) managed via CMake or GNU Make. The build system detects host characteristics automatically or via explicit architecture overrides.

```mermaid
graph TB
    subgraph "LinuxBuildSystem"
        LinuxBase["cmake -B build -DWHISPER_SDL2=ON"]
        
        Arch["Architecture Overrides"]
        Arch --> AMD64["linux/amd64<br/>-DGGML_NATIVE=OFF"]
        Arch --> ARM64["linux/arm64<br/>-DGGML_CPU_ARM_ARCH=armv8-a"]
        Arch --> ARMV7["linux/arm/v7<br/>-DGGML_CPU_ARM_ARCH=armv7-a+fp"]
        Arch --> PPC64["linux/ppc64le<br/>-DGGML_NATIVE=OFF"]
        
        Libs["External Dependencies"]
        Libs --> SDL2["libsdl2-dev"]
        Libs --> BLAS["OpenBLAS"]
        
        LinuxBase --> Arch
        LinuxBase --> Libs
    end
```
*Figure 1: Linux build configuration flow and target options.*

Sources: [.github/workflows/build-gcc.yml:76-80](), [.github/workflows/build-gcc.yml:110-114]()

- **Cross-Compilation:** Non-native architectures (e.g., `ppc64le` or ARM variants on x86 runners) are built inside Docker containers using QEMU emulation [.github/workflows/build-gcc.yml:60-65]().
- **Sanitizers:** Sanitizer builds (Address, Thread, Undefined) utilize GCC flags with `WHISPER_SANITIZE_*` CMake definitions [.github/workflows/build-sanitize.yml:56-80]().

Sources: [.github/workflows/build-gcc.yml:60-83](), [.github/workflows/build-sanitize.yml:56-80]()

### macOS & Apple XCFramework

macOS and Apple mobile platforms use `build-xcframework.sh` to compile and bundle libraries into unified Apple frameworks [build-xcframework.sh:1-150]().

```mermaid
graph LR
    subgraph "AppleXCFrameworkPipeline"
        Script["build-xcframework.sh"] --> CMakeArgs["COMMON_CMAKE_ARGS"]
        CMakeArgs --> Metal["GGML_METAL=ON<br/>GGML_METAL_EMBED_LIBRARY=ON"]
        Metal --> Struct["setup_framework_structure()"]
        Struct --> Headers["Copy whisper.h, ggml.h, parakeet.h"]
        Struct --> ModMap["Generate module.modulemap"]
        ModMap --> XCF["xcodebuild -create-xcframework"]
    end
```
*Figure 2: Apple XCFramework packaging workflow.*

Sources: [build-xcframework.sh:24-43](), [build-xcframework.sh:79-147]()

- **Framework Structure:** macOS utilizes a versioned bundle structure (`Versions/A/Headers`), whereas iOS, visionOS, and tvOS use flat structures [build-xcframework.sh:87-114]().
- **Modules:** The generated `module.modulemap` links core frameworks (`Accelerate`, `Metal`, `Foundation`) alongside public headers [build-xcframework.sh:127-146]().

Sources: [build-xcframework.sh:24-150]()

### Windows

Windows builds target MSVC and MinGW-w64 toolchains via MSYS2 or native Visual Studio generators [.github/workflows/build-windows.yml:34-63]().

- **MinGW Environments:** The CI matrix compiles under `UCRT64` (GCC) and `CLANG64` (Clang) environments with `mingw-w64-SDL2` and `mingw-w64-openblas` dependencies [.github/workflows/build-windows.yml:40-57]().
- **CMake Configurations:** Supports OpenBLAS backend selection via `-DGGML_BLAS=ON -DGGML_BLAS_VENDOR=OpenBLAS` [.github/workflows/build-windows.yml:70-74]().

Sources: [.github/workflows/build-windows.yml:34-74]()

### FreeBSD

FreeBSD builds are supported through standard CMake configurations and verified via dedicated CI pipelines [.github/workflows/build-freebsd.yml:1](). The build system configures standard POSIX threads and target-appropriate compiler flags without reliance on GNU-specific extensions.

Sources: [.github/workflows/build-freebsd.yml:1-30]()

---

## 3. Mobile Platforms

### Android

Android builds integrate native C++ targets with Java/Kotlin via Gradle and CMake [examples/whisper.android/lib/src/main/jni/whisper/CMakeLists.txt:1-26]().

```mermaid
graph TB
    subgraph "AndroidBuildSystem"
        Gradle["app/build.gradle"] --> NDK["ndkVersion 25.2.9519653"]
        NDK --> ABI["abiFilters: arm64-v8a, armeabi-v7a"]
        ABI --> CMake["CMakeLists.txt"]
        
        CMake --> V8["whisper_v8fp16_va<br/>-march=armv8.2-a+fp16"]
        CMake --> V7["whisper_vfpv4<br/>-mfpu=neon-vfpv4"]
        CMake --> Default["whisper (Default)"]
        
        Default --> JNI["jni.c Bridge"]
    end
```
*Figure 3: Android native build targets and ABI segmentation.*

Sources: [examples/whisper.android/lib/src/main/jni/whisper/CMakeLists.txt:32-78](), [examples/whisper.android.java/app/build.gradle:22-24]()

- **ABI Optimization:** 
  - `arm64-v8a` compiles `whisper_v8fp16_va` with `-march=armv8.2-a+fp16` [examples/whisper.android/lib/src/main/jni/whisper/CMakeLists.txt:42-43]().
  - `armeabi-v7a` compiles `whisper_vfpv4` with `-mfpu=neon-vfpv4` [examples/whisper.android/lib/src/main/jni/whisper/CMakeLists.txt:45-46]().
- **Release Optimization:** Non-Debug builds enforce `-O3`, `-fvisibility=hidden`, function section gc (`-Wl,--gc-sections`), and link-time optimization (`-flto`) [examples/whisper.android/lib/src/main/jni/whisper/CMakeLists.txt:50-58]().

Sources: [examples/whisper.android/lib/src/main/jni/whisper/CMakeLists.txt:1-86]()

### iOS, tvOS, and visionOS

Apple mobile targets utilize the XCFramework packaging pipeline [build-xcframework.sh:1-150]() and are validated via integration scripts such as `scripts/apple/validate-ios.sh` and `scripts/apple/validate-tvos.sh` [scripts/apple/validate-ios.sh:1-125](), [scripts/apple/validate-tvos.sh:1-117](). These validation scripts construct test applications using SwiftUI and verify correct linking of `whisper.xcframework` [scripts/apple/validate-ios.sh:130-180](), [scripts/apple/validate-tvos.sh:120-173]().

Sources: [build-xcframework.sh:1-150](), [scripts/apple/validate-ios.sh:1-180](), [scripts/apple/validate-tvos.sh:1-173]()

---

## 4. Web Platform & WebAssembly

WebAssembly builds target browser execution through Emscripten, enabling client-side speech recognition [.github/workflows/build-wasm.yml:31-65]().

- **Emscripten Toolchain:** Configured via `emcmake cmake` with compiler launchers and prefix-map adjustments for the Emscripten SDK [.github/workflows/build-wasm.yml:60-64]().
- **Caching:** Utilizes `ccache` with custom sloppiness flags (`time_macros`, `include_file_mtime`, `include_file_ctime`) to optimize remote CI build times [.github/workflows/build-wasm.yml:48-58]().

Sources: [.github/workflows/build-wasm.yml:1-65]()

---

## 5. Architecture-Specific Compilation & SIMD

The build system inspects target architecture parameters to enable vector instruction sets:

| Architecture | Supported SIMD / Features | Key Configuration Flag |
| :--- | :--- | :--- |
| **ARM64** | NEON, FP16, SVE | `-DGGML_CPU_ARM_ARCH=armv8-a` [.github/workflows/build-gcc.yml:114]() |
| **ARMv7** | NEON, VFPv4 | `-DGGML_CPU_ARM_ARCH=armv7-a+fp` [.github/workflows/build-gcc.yml:163]() |
| **x86_64** | SSE4.2, AVX, AVX2, AVX-512 | `-DGGML_NATIVE=OFF` [.github/workflows/build-gcc.yml:78]() |
| **POWER** | VSX Extensions | `linux/ppc64le` matrix target [.github/workflows/build-gcc.yml:44]() |

Sources: [.github/workflows/build-gcc.yml:44,114,163]()

---

## 6. Natural Language to Code Entity Mappings

To connect high-level operating system deployment targets with their underlying code implementations, the following diagrams map platform concepts directly to source files and functions.

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        OS1["Android Mobile App"]
        OS2["Apple iOS Framework"]
        OS3["WebAssembly Browser Target"]
    end

    subgraph "CodeEntitySpace"
        OS1 --> C1["examples/whisper.android/lib/src/main/jni/whisper/CMakeLists.txt"]
        OS1 --> C2["examples/whisper.android/lib/src/main/jni/whisper/jni.c"]
        OS2 --> C3["build-xcframework.sh"]
        OS3 --> C4[".github/workflows/build-wasm.yml"]
    end
```
*Figure 4: Mapping platform requirements to native build scripts and JNI interfaces.*

Sources: [examples/whisper.android/lib/src/main/jni/whisper/CMakeLists.txt:1-26](), [build-xcframework.sh:1-50](), [.github/workflows/build-wasm.yml:31-65]()

```mermaid
graph LR
    subgraph "HardwareAccelerationSpace"
        HW1["ARMv8.2 FP16 Vectorization"]
        HW2["Apple Metal GPU Shaders"]
        HW3["Windows MinGW / OpenBLAS"]
    end

    subgraph "CodeEntitySpace"
        HW1 --> E1["examples/whisper.android/lib/src/main/jni/whisper/CMakeLists.txt:42"]
        HW2 --> E2["build-xcframework.sh:13"]
        HW3 --> E3[".github/workflows/build-windows.yml:57"]
    end
```
*Figure 5: Mapping hardware acceleration targets to specific configuration lines.*

Sources: [examples/whisper.android/lib/src/main/jni/whisper/CMakeLists.txt:42-48](), [build-xcframework.sh:13-17](), [.github/workflows/build-windows.yml:57-58]()

---

## 7. CI/CD Matrix and Sanitizers

Cross-platform compliance is verified via automated matrix workflows on GitHub Actions:

- **GCC & ARM Emulation:** Compiles across `linux/amd64`, `linux/arm64`, `linux/arm/v7`, and `linux/ppc64le` using Docker and QEMU [.github/workflows/build-gcc.yml:37-45]().
- **Memory Sanitizers:** Validates code safety using Address (`ADDRESS`), Thread (`THREAD`), and Undefined Behavior (`UNDEFINED`) sanitizers [.github/workflows/build-sanitize.yml:35-39]().
- **SYCL & Quantization:** Specialized workflows test Intel oneAPI SYCL bindings [.github/workflows/build-sycl.yml:34-43]() and model quantization pipelines [.github/workflows/build-quantize.yml:27-29]().

Sources: [.github/workflows/build-gcc.yml:37-45](), [.github/workflows/build-sanitize.yml:35-39](), [.github/workflows/build-sycl.yml:34-43](), [.github/workflows/build-quantize.yml:27-29]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-clang.yml](.github/workflows/build-clang.yml)
- [.github/workflows/build-coreml.yml](.github/workflows/build-coreml.yml)
- [.github/workflows/build-cpu.yml](.github/workflows/build-cpu.yml)
- [.github/workflows/build-freebsd.yml](.github/workflows/build-freebsd.yml)
- [.github/workflows/build-gcc.yml](.github/workflows/build-gcc.yml)
- [.github/workflows/build-macos.yml](.github/workflows/build-macos.yml)
- [.github/workflows/build-quantize.yml](.github/workflows/build-quantize.yml)
- [.github/workflows/build-sanitize.yml](.github/workflows/build-sanitize.yml)
- [.github/workflows/build-sycl.yml](.github/workflows/build-sycl.yml)
- [.github/workflows/build-vad.yml](.github/workflows/build-vad.yml)
- [.github/workflows/build-wasm.yml](.github/workflows/build-wasm.yml)
- [.github/workflows/build-windows.yml](.github/workflows/build-windows.yml)
- [.github/workflows/deploy-examples-wasm.yml](.github/workflows/deploy-examples-wasm.yml)
- [.github/workflows/make-release.yml](.github/workflows/make-release.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [ci/README.md](ci/README.md)
- [ci/run.sh](ci/run.sh)
- [cmake/arm64-windows-llvm-cuda.cmake](cmake/arm64-windows-llvm-cuda.cmake)
- [scripts/make-release-desc.sh](scripts/make-release-desc.sh)

</details>



This document describes the Continuous Integration and Continuous Deployment (CI/CD) infrastructure for whisper.cpp. The CI/CD system automates building, testing, and releasing the project across multiple platforms, architectures, and hardware accelerators via GitHub Actions and custom local/containerized runner scripts.

## Overview and Scope

The CI/CD pipeline combines GitHub Actions workflows (such as `.github/workflows/build-gcc.yml` [1-21](), `.github/workflows/build-clang.yml` [1-21](), `.github/workflows/build-wasm.yml` [1-30](), `.github/workflows/build-vad.yml` [1-26](), `.github/workflows/build-sanitize.yml` [1-16](), and `.github/workflows/release.yml` [1-18]()) with the standalone runner script `ci/run.sh` [1-15](). The system orchestrates matrix builds across Linux, macOS, Windows, iOS, Android, and WebAssembly, testing CPU optimizations, memory/thread/undefined sanitizers, and hardware acceleration backends (CUDA, Metal, Vulkan, SYCL, MUSA, ROCm).

Sources: [.github/workflows/build-gcc.yml:1-21](), [.github/workflows/build-clang.yml:1-21](), [.github/workflows/build-wasm.yml:1-30](), [.github/workflows/build-vad.yml:1-26](), [.github/workflows/build-sanitize.yml:1-16](), [.github/workflows/release.yml:1-18](), [ci/run.sh:1-15]()

## Workflow Triggers and Concurrency

Workflows activate on `push`, `pull_request`, and `workflow_dispatch` events [.github/workflows/release.yml:7-18](), [.github/workflows/build-vad.yml:3-21](), [.github/workflows/build-gcc.yml:3-28](), [.github/workflows/build-clang.yml:3-21](), [.github/workflows/build-sanitize.yml:3-18](). Concurrency groups are defined across workflows to cancel redundant in-progress runs [.github/workflows/release.yml:24-26](), [.github/workflows/build-vad.yml:22-24](), [.github/workflows/build-gcc.yml:29-31]().

| Event Type | Trigger Conditions | Purpose |
|-----------|-------------------|---------|
| `push` | Master branch, version tags (`v*`) | Automatic validation and releases [.github/workflows/build-vad.yml:5-7]() |
| `pull_request` | Opened, synchronized, reopened | Pre-merge validation [.github/workflows/build-vad.yml:15-16]() |
| `workflow_dispatch` | Manual trigger | On-demand validation and releases [.github/workflows/release.yml:8-18](), [.github/workflows/build-vad.yml:4]() |

Sources: [.github/workflows/release.yml:7-26](), [.github/workflows/build-vad.yml:3-24](), [.github/workflows/build-gcc.yml:3-31](), [.github/workflows/build-clang.yml:3-31](), [.github/workflows/build-sanitize.yml:3-27]()

## CI/CD Architecture & Code Bridge

The following diagram bridges the natural language conceptual architecture of the CI/CD pipeline to exact code entities (`ci/run.sh` functions, workflow YAML files, and build configurations).

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        Triggers["Workflow Triggers"]
        ScriptRunner["Local/Cloud CI Script Runner"]
        MatrixBuilds["Cross-Platform Matrix Builds"]
        ReleaseGen["Release Artifact Generation"]
    end

    subgraph "CodeEntity`Space"
        GHA_GCC[".github/workflows/build-gcc.yml"]
        GHA_CLANG[".github/workflows/build-clang.yml"]
        GHA_WASM[".github/workflows/build-wasm.yml"]
        GHA_SANITIZE[".github/workflows/build-sanitize.yml"]
        GHA_REL[".github/workflows/release.yml"]
        CI_RUN["ci/run.sh"]
        FN_GG_RUN["gg_run() / gg_run_ctest()"]
        FN_DOWNLOAD["gg_download_model()"]
    end

    Triggers --> GHA_GCC
    Triggers --> GHA_CLANG
    Triggers --> GHA_WASM
    Triggers --> GHA_SANITIZE
    Triggers --> GHA_REL
    
    ScriptRunner --> CI_RUN
    CI_RUN --> FN_GG_RUN
    CI_RUN --> FN_DOWNLOAD
    
    MatrixBuilds --> GHA_GCC
    MatrixBuilds --> GHA_CLANG
    MatrixBuilds --> GHA_WASM
    MatrixBuilds --> GHA_SANITIZE
    
    ReleaseGen --> GHA_REL
```

**Diagram: Mapping CI concepts to workflow and script code entities**

Sources: [.github/workflows/build-gcc.yml:1-30](), [.github/workflows/build-clang.yml:1-35](), [.github/workflows/build-wasm.yml:1-35](), [.github/workflows/build-sanitize.yml:1-28](), [.github/workflows/release.yml:1-40](), [ci/run.sh:1-164]()

## The `ci/run.sh` Orchestrator

The script `ci/run.sh` provides a uniform execution interface for testing whisper.cpp locally or within dedicated cloud instances (`ci/README.md`) [3-11](). 

### Environment Variables for Backend Selection

`ci/run.sh` inspects environment variables to configure CMake flags:

| Environment Variable | Target Acceleration / Feature | CMake Flag Mapping |
|---------------------|--------------------------------|-------------------|
| `GG_BUILD_CUDA` | NVIDIA CUDA GPU [ci/README.md:33]() | `-DGGML_CUDA=ON -DCMAKE_CUDA_ARCHITECTURES=...` [ci/run.sh:61-67]() |
| `GG_BUILD_SYCL` | Intel SYCL / oneAPI [ci/README.md:34]() | `-DGGML_SYCL=1 -DGGML_SYCL_F16=ON` [ci/run.sh:100]() |
| `GG_BUILD_VULKAN` | Vulkan cross-platform [ci/README.md:35]() | `-DGGML_VULKAN=1` [ci/run.sh:104]() |
| `GG_BUILD_METAL` | Apple Metal (Apple Silicon) [ci/README.md:36]() | `-DGGML_METAL=ON` [ci/run.sh:58]() |
| `GG_BUILD_ROCM` | AMD ROCm / HIP [ci/README.md:33]() | `-DGGML_HIP=ON -DAMDGPU_TARGETS=...` [ci/run.sh:79-85]() |
| `GG_BUILD_WEBGPU` | WebGPU / Dawn | `-DGGML_WEBGPU=1` [ci/run.sh:114]() |
| `GG_BUILD_MUSA` | Moore Threads MUSA | `-DGGML_MUSA=ON -DMUSA_ARCHITECTURES=...` [ci/run.sh:120]() |
| `GG_BUILD_TEST_MODELS` | Model selection [ci/README.md:41]() | Comma-separated model filter (`ALL_MODELS`) [ci/run.sh:35-42]() |

Sources: [ci/run.sh:57-126](), [ci/README.md:27-41]()

### Execution Flow and Code Bridge

```mermaid
graph TD
    Start["bash ./ci/run.sh OUT MNT"] --> CheckArgs["Validate Output & Mount Dirs"]
    CheckArgs --> DetectEnv["Inspect GG_BUILD_* Variables"]
    DetectEnv --> CMAKE_CONFIG["Configure CMAKE_EXTRA Flags"]
    CMAKE_CONFIG --> LoopModels["Iterate over MODELS array"]
    LoopModels --> DownloadModel["gg_download_model()"]
    DownloadModel --> RunTests["gg_run() wrapping gg_run_ctest()"]
    RunTests --> Finish["Save Log & Exit Statuses"]
```

**Diagram: Control and data flow within ci/run.sh**

Sources: [ci/run.sh:16-242]()

## GitHub Actions Workflows and Matrix Builds

### GCC & Clang Cross-Architecture Builds (`build-gcc.yml` & `build-clang.yml`)
- **GCC Workflow (`.github/workflows/build-gcc.yml`)**: Builds jobs across multiple architectures (`linux/amd64`, `linux/ppc64le`, `arm64`, and `linux/arm/v7`) using Docker containers with QEMU and `ccache` caching [.github/workflows/build-gcc.yml:37-167]().
- **Clang Workflow (`.github/workflows/build-clang.yml`)**: Compiles with `clang`/`clang++` across `Debug` and `Release` configurations, using containerized emulation and native ARM64 runners [.github/workflows/build-clang.yml:37-128]().

| Workflow File | Runner / Environment | Architectures | Toolchain & Tests |
|---------------|----------------------|---------------|-------------------|
| `build-gcc.yml` | `ubuntu-22.04` [.github/workflows/build-gcc.yml:38]() | `linux/amd64`, `linux/ppc64le` [.github/workflows/build-gcc.yml:44]() | GCC, `ccache`, `ctest -L gh` [.github/workflows/build-gcc.yml:76-82]() |
| `build-gcc.yml` | `ubuntu-22.04-arm` [.github/workflows/build-gcc.yml:85]() | `arm64` [.github/workflows/build-gcc.yml:84]() | Native ARM64, `-DGGML_CPU_ARM_ARCH=armv8-a` [.github/workflows/build-gcc.yml:114]() |
| `build-clang.yml` | `ubuntu-22.04` [.github/workflows/build-clang.yml:38]() | `linux/amd64`, `linux/ppc64le` [.github/workflows/build-clang.yml:47]() | Clang, `ccache`, Docker/QEMU [.github/workflows/build-clang.yml:68-87]() |

Sources: [.github/workflows/build-gcc.yml:37-167](), [.github/workflows/build-clang.yml:37-128]()

### Windows and SYCL Workflows (`build-windows.yml` & `build-sycl.yml`)
- `.github/workflows/build-windows.yml`: Utilizes MSYS2 (`UCRT64` and `CLANG64` environments) to build with GCC/Clang and OpenBLAS support [.github/workflows/build-windows.yml:34-74]().
- `.github/workflows/build-sycl.yml`: Installs oneAPI DPC++ compiler (`icx`/`icpx`) and oneAPI MKL libraries to test Intel SYCL and SYCL FP16 acceleration [.github/workflows/build-sycl.yml:34-150]().

Sources: [.github/workflows/build-windows.yml:1-74](), [.github/workflows/build-sycl.yml:1-150]()

### WebAssembly, VAD, and Quantization Workflows
- **WebAssembly (`.github/workflows/build-wasm.yml`)**: Compiles via Emscripten (`emcmake`) with ccache sloppiness configured [.github/workflows/build-wasm.yml:31-65]().
- **VAD (`.github/workflows/build-vad.yml`)**: Runs `test-vad` using CTest [.github/workflows/build-vad.yml:27-50]().
- **Quantization (`.github/workflows/build-quantize.yml`)**: Downloads models and tests `whisper-quantize` under `q4_0` quantization [.github/workflows/build-quantize.yml:27-48]().

Sources: [.github/workflows/build-wasm.yml:1-65](), [.github/workflows/build-vad.yml:1-50](), [.github/workflows/build-quantize.yml:1-48]()

## Sanitizers Integration (`build-sanitize.yml`)

The workflow `.github/workflows/build-sanitize.yml` runs sanitizer checks on Ubuntu using GCC:
- **Address Sanitizer (`ADDRESS`)**: Built with `RelWithDebInfo` and `-DWHISPER_SANITIZE_ADDRESS=ON` [.github/workflows/build-sanitize.yml:38,68-70]().
- **Thread Sanitizer (`THREAD`)**: Built without OpenMP (`-DGGML_OPENMP=OFF`) and `-DWHISPER_SANITIZE_THREAD=ON` [.github/workflows/build-sanitize.yml:38,76-80]().
- **Undefined Behavior Sanitizer (`UNDEFINED`)**: Built with Debug config and `-DWHISPER_SANITIZE_UNDEFINED=ON` [.github/workflows/build-sanitize.yml:38,59-62]().

Sources: [.github/workflows/build-sanitize.yml:1-85]()

## Release Artifact Generation (`release.yml`)

The release workflow `.github/workflows/release.yml` handles developer release generation via `workflow_dispatch` [8-18]().

1. **Tag Determination (`determine-tag`)**: Counts commits via `git rev-list --count HEAD` and parses commit hashes to form tags (e.g., `b{BUILD_NUMBER}`) [34-84]().
2. **Matrix Builds**: Compiles artifacts on Ubuntu (`ubuntu-cpu`), Windows (`windows`), and macOS with ccache caching [86-201]().
3. **Packaging**: Creates gzipped tarballs and uploads build outputs as GitHub artifacts [126-201]().

Sources: [.github/workflows/release.yml:1-202]()

## Summary
The CI/CD subsystem guarantees cross-platform correctness, performance validation, and reproducible packaging across diverse hardware targets.

Sources: [ci/run.sh:1-390](), [.github/workflows/build-gcc.yml:1-167](), [.github/workflows/build-clang.yml:1-128](), [.github/workflows/build-sanitize.yml:1-85](), [.github/workflows/release.yml:1-202]()

---

# Page: Docker Images

# Docker Images

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devops/cublas.Dockerfile](.devops/cublas.Dockerfile)
- [.devops/main-cuda.Dockerfile](.devops/main-cuda.Dockerfile)
- [.devops/main-intel.Dockerfile](.devops/main-intel.Dockerfile)
- [.devops/main-musa.Dockerfile](.devops/main-musa.Dockerfile)
- [.devops/main-vulkan.Dockerfile](.devops/main-vulkan.Dockerfile)
- [.devops/main.Dockerfile](.devops/main.Dockerfile)
- [.dockerignore](.dockerignore)
- [.github/workflows/docker.yml](.github/workflows/docker.yml)

</details>



## Purpose and Scope
This document details the containerization infrastructure for `whisper.cpp`, located in the `.devops/` directory and managed via GitHub Actions [`.github/workflows/docker.yml:1-74`](). The Docker images provide pre-built, reproducible runtime environments for executing `whisper.cpp` across standard CPUs and specialized hardware accelerators including NVIDIA CUDA, Moore Threads MUSA, Intel oneAPI/SYCL, and cross-platform Vulkan.

---

## 1. Multi-Stage Build Architecture

All primary Dockerfiles in `whisper.cpp` adopt a strict **multi-stage build pattern** to minimize the final production image size. The build stage compiles the project and its dependencies using heavyweight development toolchains, while the runtime stage includes only the compiled binaries, dynamic libraries, and minimal runtime packages (such as `ffmpeg` and `libsdl2`).

```mermaid
graph TD
    subgraph "Build Phase"
        A[".devops/main.Dockerfile"] -->|"FROM ... AS build"| B["Install build-essential, cmake, git"]
        B --> C["COPY source code"]
        C --> D["make base.en (CMake Compilation)"]
    end
    subgraph "Runtime Phase"
        D -->|"COPY --from=build /app /app"| E[".devops/main.Dockerfile AS runtime"]
        E --> F["Install curl, ffmpeg, libsdl2-dev"]
        F --> G["Set PATH=/app/build/bin"]
    end

    classDef default stroke:#000,fill:#fff;
```
*Figure 1: Multi-stage build data flow separating build-time dependencies from lightweight runtime environments.*

**Sources:**
- `.devops/main.Dockerfile:1-21()`

---

## 2. Specialized Hardware Dockerfiles

The repository maintains specialized Dockerfiles tailored to specific hardware backends. Each Dockerfile configures specific environment variables, compiler flags, and GPU driver stubs.

### 2.1 CPU Image (`main.Dockerfile`)
The base CPU image targets standard x86_64 architectures using Ubuntu 22.04 [`.devops/main.Dockerfile:1-21`](). It installs minimal build tools, compiles the target via `make base.en`, and exposes the compiled binaries in `/app/build/bin`.

### 2.2 NVIDIA CUDA Image (`main-cuda.Dockerfile`)
The CUDA image supports NVIDIA GPUs and leverages developer/runtime container base layers [`.devops/main-cuda.Dockerfile:1-51`]().
* **Base Containers**: Configured via `ARG CUDA_VERSION=13.0.0` using `nvidia/cuda:${CUDA_VERSION}-devel` and `runtime` containers [`.devops/main-cuda.Dockerfile:3-7`]().
* **Driver Stubs**: Sets `LD_LIBRARY_PATH` to include the forward-compatibility libcuda stub (`/usr/local/cuda-13.0/compat`) allowing compilation in environments without active GPU drivers [`.devops/main-cuda.Dockerfile:22-26`]().
* **Compilation**: Invokes `make base.en` with `CMAKE_ARGS="-DGGML_CUDA=1 -DCMAKE_CUDA_ARCHITECTURES='75;80;86;90'"` [`.devops/main-cuda.Dockerfile:30`]().

### 2.3 Intel SYCL Image (`main-intel.Dockerfile`)
Targeting Intel GPUs via oneAPI and SYCL, this image uses Intel deep-learning essentials base containers (`intel/deep-learning-essentials`) [`.devops/main-intel.Dockerfile:1-30`]().
* **Compilers**: Explicitly configures `icx` and `icpx` compilers via CMake arguments [`.devops/main-intel.Dockerfile:18`]().
* **Optional F16 Support**: Supports an optional `GGML_SYCL_F16` build argument to toggle half-precision optimizations [`.devops/main-intel.Dockerfile:12-17`]().

### 2.4 Moore Threads MUSA Image (`main-musa.Dockerfile`)
The MUSA container provides support for Moore Threads GPUs using the MUSA SDK [`.devops/main-musa.Dockerfile:1-41`](). It builds with `CMAKE_ARGS="-DGGML_MUSA=1"` to enable muBLAS integration [`.devops/main-musa.Dockerfile:18-19`]().

### 2.5 Vulkan Image (`main-vulkan.Dockerfile`)
The Vulkan image provides cross-platform GPU acceleration using Ubuntu 24.04 [`.devops/main-vulkan.Dockerfile:1-21`]().
* **Dependencies**: Installs `libvulkan-dev`, `spirv-headers`, and `glslc` during build, and `libvulkan1` alongside `mesa-vulkan-drivers` in the runtime stage [`.devops/main-vulkan.Dockerfile:4-28`]().
* **Compilation**: Passes `CMAKE_ARGS="-DGGML_VULKAN=1"` to the build process [`.devops/main-vulkan.Dockerfile:9`]().

```mermaid
graph TD
    subgraph "Dockerfiles Space"
        MA[".devops/main.Dockerfile"]
        MC[".devops/main-cuda.Dockerfile"]
        MI[".devops/main-intel.Dockerfile"]
        MM[".devops/main-musa.Dockerfile"]
        MV[".devops/main-vulkan.Dockerfile"]
    end

    subgraph "Build Configuration Space"
        MA -->|"Default"| CPU["Standard CPU Build"]
        MC -->|"CMAKE_ARGS=-DGGML_CUDA=1"| CUDA["cuBLAS / NVIDIA GPU"]
        MI -->|"CMAKE_ARGS=-DGGML_SYCL=1"| SYCL["oneAPI / Intel GPU"]
        MM -->|"CMAKE_ARGS=-DGGML_MUSA=1"| MUSA["muBLAS / MUSA GPU"]
        MV -->|"CMAKE_ARGS=-DGGML_VULKAN=1"| VULKAN["SPIR-V / Vulkan GPU"]
    end

    classDef default stroke:#000,fill:#fff;
```
*Figure 2: Mapping Dockerfiles to specific hardware backend compilation flags.*

**Sources:**
- `.devops/main.Dockerfile:1-21()`
- `.devops/main-cuda.Dockerfile:1-51()`
- `.devops/main-intel.Dockerfile:1-30()`
- `.devops/main-musa.Dockerfile:1-41()`
- `.devops/main-vulkan.Dockerfile:1-28()`

---

## 3. Automated Docker Publishing Workflow

Container images are automatically built and published to the GitHub Container Registry (`ghcr.io`) via the GitHub Actions workflow defined in `.github/workflows/docker.yml` [`.github/workflows/docker.yml:1-74`]().

### 3.1 Trigger Mechanism
The workflow executes under two conditions:
1. **Scheduled Cron**: Runs daily at `4:12 AM` UTC to capture upstream code and dependency updates [`.github/workflows/docker.yml:5-7`]().
2. **Manual Dispatch**: Allows maintainers to trigger builds manually via `workflow_dispatch` [`.github/workflows/docker.yml:4`]().

### 3.2 Matrix Build Strategy
The `push_to_registry` job runs a parallel matrix strategy spanning multiple runner configurations, platforms, and Dockerfiles [`.github/workflows/docker.yml:18-27`]():

| Tag Suffix | Dockerfile | Target Platform | GitHub Actions Runner |
| :--- | :--- | :--- | :--- |
| `main` | `.devops/main.Dockerfile` | `linux/amd64` | `ubuntu-24.04` [`.devops/main.Dockerfile:1-21()`, `.github/workflows/docker.yml:20`] |
| `main-arm64` | `.devops/main.Dockerfile` | `linux/arm64` | `ubuntu-24.04-arm` [`.github/workflows/docker.yml:21`] |
| `main-musa` | `.devops/main-musa.Dockerfile` | `linux/amd64` | `ubuntu-24.04` [`.devops/main-musa.Dockerfile:1-41()`, `.github/workflows/docker.yml:22`] |
| `main-intel` | `.devops/main-intel.Dockerfile` | `linux/amd64` | `ubuntu-24.04` [`.devops/main-intel.Dockerfile:1-30()`, `.github/workflows/docker.yml:23`] |
| `main-cuda` | `.devops/main-cuda.Dockerfile` | `linux/amd64` | `ubuntu-24.04` [`.devops/main-cuda.Dockerfile:1-51()`, `.github/workflows/docker.yml:24`] |
| `main-vulkan` | `.devops/main-vulkan.Dockerfile` | `linux/amd64` | `ubuntu-24.04` [`.devops/main-vulkan.Dockerfile:1-21()`, `.github/workflows/docker.yml:25`] |
| `main-vulkan-arm64` | `.devops/main-vulkan.Dockerfile` | `linux/arm64` | `ubuntu-24.04-arm` [`.github/workflows/docker.yml:26`] |

### 3.3 Execution Pipeline
The publishing pipeline follows these sequential steps:
1. **Checkout & Buildx**: Checks out the repository [`.github/workflows/docker.yml:29-30`] and sets up Docker Buildx [`.github/workflows/docker.yml:32-33`] with multi-platform capability.
2. **Registry Login**: Authenticates against `ghcr.io` using the `GITHUB_TOKEN` [`.github/workflows/docker.yml:35-40`] (`${{ github.repository_owner }}`).
3. **Disk Space Optimization**: Purges unnecessary packages (such as .NET, LLVM, MySQL) and runs `docker system prune` to free up runner disk space [`.github/workflows/docker.yml:42-55`] for heavy container compiles.
4. **Tag Generation**: Dynamically constructs image tags combining the matrix tag (`main`, `main-cuda`, etc.) and the exact Git `COMMIT_SHA` [`.github/workflows/docker.yml:57-62`] (`ghcr.io/ggml-org/whisper.cpp:<tag>` and `ghcr.io/ggml-org/whisper.cpp:<tag>-<sha>`).
5. **Build and Push**: Executes `docker/build-push-action`, passing optional secrets like HuggingFace tokens (`HF_TOKEN`) required during build targets [`.github/workflows/docker.yml:64-74`] (e.g., downloading gated model assets if needed during `make base.en`).

```mermaid
graph TD
    subgraph "CI Pipeline Space"
        WF[".github/workflows/docker.yml"] -->|Schedule/Manual| Matrix["Matrix Job Config"]
        Matrix --> BX["docker/setup-buildx-action"]
        BX --> Space["Clean Disk Space"]
        Space --> Tags["Generate Tag Names"]
        Tags --> Push["docker/build-push-action"]
    end

    subgraph "Registry Space"
        Push --> GHCR["ghcr.io/ggml-org/whisper.cpp"]
    end

    classDef default stroke:#000,fill:#fff;
```
*Figure 3: CI workflow execution flow leading to image publication on GitHub Container Registry.*

**Sources:**
- `.github/workflows/docker.yml:1-74()`

---

# Page: Model Management

# Model Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/go/examples/go-model-download/context.go](bindings/go/examples/go-model-download/context.go)
- [bindings/go/examples/go-model-download/main.go](bindings/go/examples/go-model-download/main.go)
- [examples/livestream.sh](examples/livestream.sh)
- [examples/twitch.sh](examples/twitch.sh)
- [ggml/include/gguf.h](ggml/include/gguf.h)
- [ggml/src/gguf.cpp](ggml/src/gguf.cpp)
- [models/README.md](models/README.md)
- [models/convert-h5-to-coreml.py](models/convert-h5-to-coreml.py)
- [models/convert-whisper-to-openvino.py](models/convert-whisper-to-openvino.py)
- [models/download-coreml-model.sh](models/download-coreml-model.sh)
- [models/download-ggml-model.cmd](models/download-ggml-model.cmd)
- [models/download-ggml-model.sh](models/download-ggml-model.sh)
- [models/requirements-coreml.txt](models/requirements-coreml.txt)
- [models/requirements-openvino.txt](models/requirements-openvino.txt)
- [scripts/bench-all-gg.txt](scripts/bench-all-gg.txt)
- [scripts/bench-all.sh](scripts/bench-all.sh)
- [tests/run-tests.sh](tests/run-tests.sh)

</details>



## Purpose and Scope

This page provides a high-level overview of model management in `whisper.cpp`, covering model formats, acquisition scripts, conversion tooling, and optimization strategies. It outlines how models transition from upstream OpenAI PyTorch or Hugging Face repositories into runtime-ready binary formats [models/README.md:3-6](). 

For deep technical documentation on download scripts, PyTorch/HF conversion pipelines, and platform-specific formats (CoreML, OpenVINO, Vitis AI), see [Model Download and Conversion](#5.1). For details on quantization schemes (`Q4_0`, `Q5_0`, `Q8_0`, K-quants, IQ, MXFP4) implemented in `ggml-quants` and the `quantize` tooling, see [Quantization](#5.2).

Sources: [models/README.md:3-6]()

---

## Model Acquisition and Conversion Pipeline

Whisper models originate from upstream sources (OpenAI PyTorch checkpoints or Hugging Face transformer models) and must be transformed into the custom binary GGML format (`0x67676d6c`) before they can be loaded by `src/whisper.cpp` [models/README.md:1-6](), [models/convert-h5-to-ggml.py:119](). Acquisition is handled via automated shell/batch scripts [models/download-ggml-model.sh:1-155](), [models/download-ggml-model.cmd:1-114]() or manual conversion utilities [models/convert-pt-to-ggml.py:1-33](), [models/convert-h5-to-ggml.py:1-120]().

Diagram: Model Acquisition and Conversion Pipeline
```mermaid
graph TB
    subgraph "Source Models"
        PyTorch["OpenAI PyTorch<br/>openai/whisper"]
        H5["HuggingFace HF<br/>WhisperForConditionalGeneration"]
    end
    
    subgraph "Conversion Scripts"
        ScriptDL["models/download-ggml-model.sh"]
        ScriptPT["models/convert-pt-to-ggml.py"]
        ScriptH5["models/convert-h5-to-ggml.py"]
    end
    
    subgraph "GGML Binary Format"
        GGMLBin["ggml-{model}.bin<br/>0x67676d6c"]
    end
    
    PyTorch --> ScriptDL
    PyTorch --> ScriptPT
    H5 --> ScriptH5
    
    ScriptDL --> GGMLBin
    ScriptPT --> GGMLBin
    ScriptH5 --> GGMLBin
```

For comprehensive details on executing these scripts, custom format mappings, and fine-tuned model adaptation, see [Model Download and Conversion](#5.1).

Sources: [models/README.md:1-111](), [models/download-ggml-model.sh:1-155](), [models/convert-pt-to-ggml.py:1-33](), [models/convert-h5-to-ggml.py:1-120]()

---

## Model Formats and Quantization

Once in GGML binary format, models can be used directly or optimized via quantization to reduce memory footprint and increase inference speed. Quantization compresses floating-point weights into lower-precision integers [models/README.md:63]().

Diagram: Model Initialization Flow
```mermaid
graph LR
    subgraph "Runtime Entry"
        CLI["whisper-cli<br/>examples/whisper-cli.cpp"]
    end

    subgraph "Core API"
        Init["whisper_init_from_file_with_params()<br/>src/whisper.cpp"]
    end

    subgraph "GGML Parsing"
        Magic["Magic Number<br/>0x67676d6c"]
        Hparams["hparams loader"]
        Weights["tensor weight loader"]
    end

    CLI --> Init
    Init --> Magic
    Magic --> Hparams
    Hparams --> Weights
```

Available core models range from `tiny` (75 MiB) to `large-v3` (2.9 GiB), alongside specialized variants like `tinydiarize` (`-tdrz`) and Distil-Whisper [models/README.md:44-93](). Quantized formats such as `q5_0`, `q5_1`, and `q8_0` provide varying accuracy-to-size ratios [models/download-ggml-model.sh:36-65]().

For detailed specifications on quantization algorithms, quantization types (`Q4_0`, `Q5_0`, `Q8_0`, K-quants, IQ, MXFP4), and benchmarking results, see [Quantization](#5.2).

Sources: [models/README.md:44-93](), [models/download-ggml-model.sh:36-65](), [models/convert-h5-to-ggml.py:119-147]()

---

# Page: Model Download and Conversion

# Model Download and Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/go/examples/go-model-download/context.go](bindings/go/examples/go-model-download/context.go)
- [bindings/go/examples/go-model-download/main.go](bindings/go/examples/go-model-download/main.go)
- [examples/livestream.sh](examples/livestream.sh)
- [examples/twitch.sh](examples/twitch.sh)
- [models/README.md](models/README.md)
- [models/convert-h5-to-coreml.py](models/convert-h5-to-coreml.py)
- [models/convert-h5-to-ggml.py](models/convert-h5-to-ggml.py)
- [models/convert-pt-to-ggml.py](models/convert-pt-to-ggml.py)
- [models/convert-whisper-to-coreml.py](models/convert-whisper-to-coreml.py)
- [models/convert-whisper-to-openvino.py](models/convert-whisper-to-openvino.py)
- [models/download-coreml-model.sh](models/download-coreml-model.sh)
- [models/download-ggml-model.cmd](models/download-ggml-model.cmd)
- [models/download-ggml-model.sh](models/download-ggml-model.sh)
- [models/generate-coreml-interface.sh](models/generate-coreml-interface.sh)
- [models/generate-coreml-model.sh](models/generate-coreml-model.sh)
- [models/requirements-coreml.txt](models/requirements-coreml.txt)
- [models/requirements-openvino.txt](models/requirements-openvino.txt)
- [scripts/bench-all-gg.txt](scripts/bench-all-gg.txt)
- [scripts/bench-all.sh](scripts/bench-all.sh)
- [src/coreml/whisper-compat.h](src/coreml/whisper-compat.h)
- [src/coreml/whisper-compat.m](src/coreml/whisper-compat.m)
- [src/coreml/whisper-decoder-impl.h](src/coreml/whisper-decoder-impl.h)
- [src/coreml/whisper-decoder-impl.m](src/coreml/whisper-decoder-impl.m)
- [src/coreml/whisper-encoder-impl.h](src/coreml/whisper-encoder-impl.h)
- [src/coreml/whisper-encoder-impl.m](src/coreml/whisper-encoder-impl.m)
- [tests/run-tests.sh](tests/run-tests.sh)

</details>



This document covers the tools and processes for acquiring and converting Whisper models for use with `whisper.cpp`. The system provides multiple pathways to obtain models in the required GGML format, including downloading pre-converted models and converting from various source formats like PyTorch, HuggingFace, OpenVINO, and Core ML.

## Overview

The `whisper.cpp` project requires models in a custom GGML binary format to perform inference [models/README.md:1-4](). The model management system provides three primary approaches:

1. **Direct Download**: Pre-converted GGML models from Hugging Face repositories using automated scripts [models/README.md:9-21]().
2. **Manual Download**: Direct access to model repositories for manual acquisition [models/README.md:23-28]().
3. **Format Conversion**: Python tools to convert from PyTorch (`.pt`), HuggingFace, OpenVINO, and Core ML formats into GGML binaries [models/README.md:29-40]().

All models typically follow the naming convention `ggml-{model-name}.bin` and are stored in the `models/` directory by default [models/download-ggml-model.sh:115-118]().

Sources: [models/download-ggml-model.sh:3-118](), [models/README.md:1-40]()

## Model Download Architecture

The download system consists of platform-specific scripts (`models/download-ggml-model.sh` and `models/download-ggml-model.cmd`) that fetch pre-converted models from remote repositories such as `ggerganov/whisper.cpp` or specialized repositories like `akashmjn/tinydiarize-whisper.cpp` when tinydiarize (`tdrz`) features are requested [models/download-ggml-model.sh:9-105]().

### Code Entity Space to Natural Language Space
The following diagram maps the implementation scripts and their internal functions to the conceptual download workflow.

**Model Download System Map**
```mermaid
graph TB
    subgraph "DownloadLogic[Code Space]"
        ShellScript["models/download-ggml-model.sh"]
        BatchScript["models/download-ggml-model.cmd"]
        GoDownloader["bindings/go/examples/go-model-download/main.go"]
        
        ShellScript --> get_script_path["get_script_path()"]
        ShellScript --> list_models_sh["list_models()"]
        BatchScript --> download_model_cmd[":download_model"]
        GoDownloader --> URLForModel["URLForModel()"]
        GoDownloader --> Download_go["Download()"]
    end
    
    subgraph "ExternalResources[Natural Language Space]"
        HF_Main["HuggingFace Main Repo<br/>ggerganov/whisper.cpp"]
        HF_TDRZ["TinyDiarize Repo<br/>akashmjn/tinydiarize-whisper.cpp"]
    end
    
    subgraph "ExecutionTools"
        Wget2["wget2 / wget"]
        Curl["curl"]
        Bits["PowerShell Start-BitsTransfer"]
        HTTP_Go["net/http.Client"]
    end
    
    ShellScript --> Wget2
    ShellScript --> Curl
    BatchScript --> Bits
    GoDownloader --> HTTP_Go
    
    Wget2 --> HF_Main
    Curl --> HF_Main
    Bits --> HF_Main
    HTTP_Go --> HF_Main
    
    ShellScript -- "if model contains tdrz" --> HF_TDRZ
```
Sources: [models/download-ggml-model.sh:9-105](), [models/download-ggml-model.cmd:71-83](), [bindings/go/examples/go-model-download/main.go:21-41]()

## Available Model Variants

The system supports a wide range of models, including standard OpenAI releases, quantized versions, and specialized variants [models/README.md:42-63]().

| Model Class | Available Variants | Description |
| :--- | :--- | :--- |
| **Tiny** | `tiny`, `tiny.en`, `tiny-q5_1`, `tiny-q8_0` | ~75 MiB, fastest inference [models/README.md:46-47]() |
| **Base** | `base`, `base.en`, `base-q5_1`, `base-q8_0` | ~142 MiB, balanced speed/accuracy [models/README.md:48-49]() |
| **Small** | `small`, `small.en`, `small.en-tdrz`, `small-q5_1` | ~466 MiB, good general purpose [models/README.md:50-52]() |
| **Medium** | `medium`, `medium.en`, `medium-q5_0`, `medium-q8_0` | ~1.5 GiB, high accuracy [models/README.md:53-54]() |
| **Large** | `large-v1`, `large-v2`, `large-v3`, `large-v3-turbo` | ~2.9 GiB (Turbo ~1.5 GiB), best accuracy [models/README.md:55-61]() |

Sources: [models/download-ggml-model.sh:36-65](), [models/README.md:44-62]()

## Model Conversion Pipeline

The conversion system transforms models from PyTorch or HuggingFace formats into the GGML binary format [models/convert-pt-to-ggml.py:1-32](), [models/convert-h5-to-ggml.py:1-11](). This involves mapping internal tensor names, serializing hyperparameters, embedding mel filters, writing tokenizer vocabularies, and casting tensors [models/convert-pt-to-ggml.py:17-32]().

### Data Flow: PyTorch/H5 to GGML
The conversion scripts follow a strict serialization order to ensure the C++ loader can parse the resulting binary.

**Conversion Logic Flow**
```mermaid
graph TD
    subgraph "InputParsing"
        PT_Load["torch.load(checkpoint)"]
        H5_Load["WhisperForConditionalGeneration.from_pretrained()"]
    end

    subgraph "MetadataSerialization[models/convert-pt-to-ggml.py / models/convert-h5-to-ggml.py]"
        Magic["Write Magic (0x67676d6c)"]
        HParams["Write Hyperparameters (n_vocab, n_audio_ctx, etc.)"]
        Filters["Write Mel Filters"]
        Tokens["Write Tokenizer Vocab"]
    end

    subgraph "TensorTransformation"
        Mapping["Apply conv_map / name mapping"]
        Reshape["Reshape Conv Biases (e.g. [n] to [n, 1])"]
        Cast["Cast to FP16/FP32"]
    end

    PT_Load --> Magic
    H5_Load --> Magic
    Magic --> HParams
    HParams --> Filters
    Filters --> Tokens
    Tokens --> Mapping
    Mapping --> Reshape
    Reshape --> Cast
    Cast --> GGML_Out["ggml-model.bin"]
```
Sources: [models/convert-pt-to-ggml.py:202-213](), [models/convert-h5-to-ggml.py:117-130](), [models/convert-h5-to-ggml.py:30-51]()

### Conversion Implementation Details

#### PyTorch to GGML (`models/convert-pt-to-ggml.py`)
This script loads official PyTorch checkpoints (`.pt`) and local Whisper repository assets [models/convert-pt-to-ggml.py:202-221](). It writes a header containing the magic number `0x67676d6c`, followed by hyperparameters, mel filters, and the vocabulary [models/convert-pt-to-ggml.py:17-32](). For each tensor, it writes the number of dimensions, name length, dimensions, name, and data [models/convert-pt-to-ggml.py:25-31]().

#### HuggingFace to GGML (`models/convert-h5-to-ggml.py`)
Used for fine-tuned or HuggingFace models [models/convert-h5-to-ggml.py:1-11](). It includes a `conv_map` dictionary to translate HuggingFace's naming convention (e.g., `self_attn.k_proj`) to internal `whisper.cpp` names (e.g., `attn.key`) [models/convert-h5-to-ggml.py:30-51](). It also handles specific tensor reshapes, such as convolutional biases [models/convert-h5-to-ggml.py:180-184]().

Sources: [models/convert-pt-to-ggml.py:1-32](), [models/convert-h5-to-ggml.py:30-51](), [models/convert-h5-to-ggml.py:180-184]()

## Hardware-Specific Conversions

### OpenVINO Conversion
The `models/convert-whisper-to-openvino.py` script targets the encoder for Intel hardware acceleration. It exports the encoder to ONNX format first via `torch.onnx.export()`, and then uses the OpenVINO `FrontEndManager` to convert and serialize it into OpenVINO IR format (`.xml` and `.bin`) [models/convert-whisper-to-openvino.py:23-38]().

### CoreML Conversion
CoreML conversion utilizes `coremltools` to produce Apple Neural Engine (ANE) optimized models [models/convert-whisper-to-coreml.py:4](). Note that the legacy download script for pre-converted CoreML models (`models/download-coreml-model.sh`) is currently unmaintained [models/download-coreml-model.sh:3]().
* **Encoder**: The `AudioEncoderANE` class overrides the forward pass to be compatible with ANE tensor dimensions [models/convert-whisper-to-coreml.py:138-166]().
* **Attention**: Specialized `MultiHeadAttentionANE` and `ResidualAttentionBlockANE` classes replace standard linear layers with `nn.Conv2d` (1x1 kernels) to leverage hardware execution paths [models/convert-whisper-to-coreml.py:60-137]().

Sources: [models/convert-whisper-to-openvino.py:23-38](), [models/convert-whisper-to-coreml.py:60-166](), [models/download-coreml-model.sh:3]()

## Usage Summary

| Task | Command Example |
| :--- | :--- |
| **Download** | `./models/download-ggml-model.sh base.en` [models/download-ggml-model.sh:14-148]() |
| **PT Convert** | `python models/convert-pt-to-ggml.py medium.pt ~/whisper/ ./models/` [models/convert-pt-to-ggml.py:3]() |
| **H5 Convert** | `python3 models/convert-h5-to-ggml.py ./hf-model/ ./whisper .` [models/convert-h5-to-ggml.py:9]() |
| **OpenVINO** | `python models/convert-whisper-to-openvino.py --model base` [models/convert-whisper-to-openvino.py:47]() |
| **CoreML** | `./models/generate-coreml-model.sh base` [models/generate-coreml-model.sh:5]() |

Sources: [models/README.md:1-111](), [models/download-ggml-model.sh:14-148](), [models/convert-pt-to-ggml.py:3](), [models/convert-h5-to-ggml.py:9](), [models/convert-whisper-to-openvino.py:47]()

---

# Page: Quantization

# Quantization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/common-ggml.cpp](examples/common-ggml.cpp)
- [examples/quantize/quantize.cpp](examples/quantize/quantize.cpp)
- [ggml/src/ggml-common.h](ggml/src/ggml-common.h)
- [ggml/src/ggml-cpu/arch/arm/quants.c](ggml/src/ggml-cpu/arch/arm/quants.c)
- [ggml/src/ggml-cpu/arch/x86/quants.c](ggml/src/ggml-cpu/arch/x86/quants.c)
- [ggml/src/ggml-cpu/quants.c](ggml/src/ggml-cpu/quants.c)
- [ggml/src/ggml-cpu/quants.h](ggml/src/ggml-cpu/quants.h)
- [ggml/src/ggml-quants.c](ggml/src/ggml-quants.c)
- [ggml/src/ggml-quants.h](ggml/src/ggml-quants.h)

</details>



## Purpose and Scope

This page documents the quantization system in whisper.cpp and its underlying `ggml` library (`ggml-quants.c`, `ggml-quants.h`), which reduces model memory footprint and bandwidth requirements by representing floating-point model weights with lower-precision integer, ternary, or custom block formats. Quantization enables efficient model execution on memory-constrained CPUs and accelerators while maintaining acceptable accuracy preservation.

Sources: [ggml/src/ggml-quants.c:1-40](), [ggml/src/ggml-quants.h:1-12]()

---

## Quantization Schemes

whisper.cpp supports multiple quantization families implemented across `ggml/src/ggml-quants.c` and CPU/GPU backends:
1. **Basic Symmetric / Offset Quantization**: `Q4_0`, `Q4_1`, `Q5_0`, `Q5_1`, `Q8_0`, `Q8_1`, `Q1_0`, `Q2_0`.
2. **K-Quantization (Super-blocks)**: `Q2_K`, `Q3_K`, `Q4_K`, `Q5_K`, `Q6_K`, `Q8_K`.
3. **Importance-Weighted Quantization (IQ)**: `IQ1_S`, `IQ1_M`, `IQ2_XXS`, `IQ2_XS`, `IQ2_S`, `IQ3_XXS`, `IQ3_S`, `IQ4_NL`, `IQ4_XS`.
4. **Ternary Quantization**: `tq1_0`, `tq2_0` (BitNet b1.58 / TriLMs).
5. **Micro-scaling Formats**: `MXFP4`, `NVFP4`.

### Quantization Type Overview

```mermaid
graph TB
    subgraph "Float Formats"
        F32["F32 [GGML_TYPE_F32]"]
        F16["F16 [GGML_TYPE_F16]"]
        BF16["BF16 [GGML_TYPE_BF16]"]
    end
    
    subgraph "Basic Symmetric Quantization"
        Q4_0["Q4_0 [GGML_TYPE_Q4_0]<br/>quantize_row_q4_0_ref"]
        Q5_0["Q5_0 [GGML_TYPE_Q5_0]<br/>quantize_row_q5_0_ref"]
        Q8_0["Q8_0 [GGML_TYPE_Q8_0]<br/>quantize_row_q8_0"]
    end
    
    subgraph "K-Quantization"
        Q2_K["Q2_K [GGML_TYPE_Q2_K]<br/>quantize_row_q2_K_ref"]
        Q4_K["Q4_K [GGML_TYPE_Q4_K]<br/>quantize_row_q4_K"]
        Q6_K["Q6_K [GGML_TYPE_Q6_K]<br/>quantize_row_q6_K"]
    end

    subgraph "Importance-Weighted & Micro-scaling"
        IQ4["IQ4_NL [GGML_TYPE_IQ4_NL]<br/>quantize_iq4_nl"]
        MXFP4["MXFP4 [GGML_TYPE_MXFP4]<br/>quantize_row_mxfp4"]
    end

    F32 --> Q4_0
    F32 --> Q5_0
    F32 --> Q8_0
    F32 --> Q4_K
    F32 --> MXFP4
```

Sources: [ggml/src/ggml-common.h:180-255](), [ggml/src/ggml-quants.h:17-89](), [examples/common-ggml.cpp:6-17]()

### Quantization Type Characteristics

| Type Enum | Block Size (`QK`) | Struct Name | Implementation Function |
|-----------|-------------------|-------------|------------------------|
| `GGML_TYPE_Q4_0` | 32 | `block_q4_0` | `quantize_row_q4_0_ref` / `quantize_row_q4_0` [ggml/src/ggml-quants.c:113-148](), [ggml/src/ggml-cpu/quants.c:33-35]() |
| `GGML_TYPE_Q5_0` | 32 | `block_q5_0` | `quantize_row_q5_0_ref` [ggml/src/ggml-quants.c:187-229]() |
| `GGML_TYPE_Q8_0` | 32 | `block_q8_0` | `quantize_row_q8_0` [ggml/src/ggml-cpu/arch/arm/quants.c:41-83]() |
| `GGML_TYPE_MXFP4`| 32 | `block_mxfp4` | `quantize_row_mxfp4_ref` [ggml/src/ggml-quants.h:26]() |
| `GGML_TYPE_NVFP4`| 64 | `block_nvfp4` | `quantize_row_nvfp4_ref` [ggml/src/ggml-quants.h:27]() |

Sources: [ggml/src/ggml-common.h:180-255](), [ggml/src/ggml-quants.h:17-89](), [ggml/src/ggml-cpu/quants.c:25-63]()

---

## Block-Based Quantization Structure

GGML organizes quantized weights into fixed-size blocks defined in `ggml-common.h`. Each block encapsulates local scaling factors and packed low-bit integer representations.

### Block Structure Layout (`block_q4_0` and `block_q5_0`)

```mermaid
graph LR
    subgraph "block_q4_0 [ggml-common.h]"
        D0["d (ggml_half)<br/>Scale factor"]
        QS0["qs[16] (uint8_t)<br/>32 4-bit nibbles"]
    end

    subgraph "block_q5_0 [ggml-common.h]"
        D1["d (ggml_half)<br/>Scale factor"]
        QH1["qh[4] (uint8_t)<br/>5th bit of quants"]
        QS1["qs[16] (uint8_t)<br/>32 4-bit nibbles"]
    end
```

Sources: [ggml/src/ggml-common.h:194-235]()

---

## Quantization and Execution Data Flow

When a model is quantized or executed, tensors flow through parsing, chunking, row quantization, and hardware-accelerated dot product kernels.

### Quantization Pipeline (`quantize` tool to `ggml-quants`)

```mermaid
graph TD
    CLI["whisper-quantize<br/>examples/quantize/quantize.cpp"] --> Parse["whisper_model_quantize()<br/>Opens input stream & verifies magic"]
    Parse --> Filter["To-skip check<br/>encoder.conv1.bias, embeddings"]
    Filter --> Chunk["ggml_common_quantize_0()<br/>examples/common-ggml.cpp"]
    Chunk --> QuantRow["quantize_row_q4_0 / q8_0<br/>ggml/src/ggml-quants.c"]
    QuantRow --> WriteOut["Write quantized tensors<br/>to output GGUF/GGML stream"]
```

Sources: [examples/quantize/quantize.cpp:40-169](), [examples/common-ggml.cpp:41-192](), [ggml/src/ggml-quants.c:113-148]()

---

## CPU Implementation and SIMD Acceleration

CPU quantization routines are located in `ggml/src/ggml-quants.c` (reference implementations) and hardware-optimized subdirectories like `ggml/src/ggml-cpu/arch/arm/quants.c` for ARM NEON and `ggml/src/ggml-cpu/arch/x86/quants.c` for x86 AVX/SSE.

### Reference Quantization Logic (`quantize_row_q4_0_ref`)
For `Q4_0`, the reference quantizer computes the absolute maximum value across a block of 32 floats, derives scale factor `d`, and packs rounded indices into 4-bit nibbles:

```c
// [ggml/src/ggml-quants.c:113-148]
void quantize_row_q4_0_ref(const float * GGML_RESTRICT x, block_q4_0 * GGML_RESTRICT y, int64_t k);
```
- Finds absolute maximum `amax` and signed maximum `max`.
- Computes scale `d = max / -8`.
- Packs 32 elements into 16 bytes (`qs[16]`) via offset rounding `(x0 * id + 8.5f)`.

Sources: [ggml/src/ggml-quants.c:113-148]()

### ARM NEON Quantization (`quantize_row_q8_0`)
For ARM CPUs, `ggml/src/ggml-cpu/arch/arm/quants.c` implements vector-accelerated `Q8_0` quantization using NEON intrinsics (`vld1q_f32`, `vmaxq_f32`, `vcvtnq_s32_f32`), calculating maximums across lanes in parallel before normalizing and storing into `block_q8_0`.

Sources: [ggml/src/ggml-cpu/arch/arm/quants.c:41-83]()

### CPU Dot Product Kernels (`ggml_vec_dot`)
Matrix multiplication relies on inner product functions such as `ggml_vec_dot_q1_0_q8_0`, `ggml_vec_dot_q2_0_q8_0`, and `ggml_vec_dot_q4_K_q8_K` defined in `ggml/src/ggml-cpu/quants.c` and architecture-specific files. These compute dot products between quantized weights and quantized activation blocks (`Q8_0` or `Q8_K`) without full intermediate dequantization.

Sources: [ggml/src/ggml-cpu/quants.c:125-175](), [ggml/src/ggml-cpu/quants.h:41-70]()

---

## Quantization Tooling

Model quantization in whisper.cpp is performed via the `quantize` utility (`examples/quantize/quantize.cpp`).

- **`whisper_model_quantize`**: Reads the model header, hyper-parameters (`whisper_hparams`), mel filters, and vocabulary from `fname_inp`, and initializes the output stream `fname_out` with updated file type identifiers [examples/quantize/quantize.cpp:40-114]().
- **`ggml_common_quantize_0`**: Iterates through the tensor dictionary, matches tensor names against inclusion/exclusion regex lists (`to_quant`, `to_skip`), converts 2D F32/F16 weights to the target `ggml_type`, and leaves 1D tensors (biases, layer norms) unquantized [examples/common-ggml.cpp:41-192]().

Sources: [examples/quantize/quantize.cpp:40-169](), [examples/common-ggml.cpp:41-192]()

---

## Summary of Size, Speed, and Quality Tradeoffs

| Scheme | Bits per Weight | Memory Reduction | Speed (CPU/GPU) | Quality Retention |
|--------|-----------------|------------------|-----------------|-------------------|
| **F32** | 32.0 | 1.0x (Baseline) | Slow | Baseline (100%) |
| **F16** | 16.0 | 2.0x | Fast | Lossless |
| **Q8_0** | 8.5 | ~3.8x | Very Fast | Near-Lossless |
| **Q5_0** | 5.5 | ~5.8x | Fast | High |
| **Q4_0** | 4.5 | ~7.1x | Fastest | Good |
| **Q4_K** | 4.5 | ~7.1x | Fast | Very Good |
| **IQ4_NL**| 4.5 | ~7.1x | Moderate | High (Non-linear) |

Sources: [ggml/src/ggml-common.h:180-255](), [ggml/src/ggml-quants.c:1-230]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ggml/cmake/GitVars.cmake](ggml/cmake/GitVars.cmake)
- [ggml/cmake/ggml-config.cmake.in](ggml/cmake/ggml-config.cmake.in)
- [include/whisper.h](include/whisper.h)
- [models/for-tests-ggml-parakeet-tdt-bad-nfft0.bin](models/for-tests-ggml-parakeet-tdt-bad-nfft0.bin)
- [models/for-tests-silero-v6.2.0-ggml.bin](models/for-tests-silero-v6.2.0-ggml.bin)
- [models/generate-parakeet-test-model.py](models/generate-parakeet-test-model.py)
- [scripts/sync-ggml-am.sh](scripts/sync-ggml-am.sh)
- [scripts/sync-ggml.last](scripts/sync-ggml.last)
- [scripts/sync-ggml.sh](scripts/sync-ggml.sh)
- [src/parakeet-arch.h](src/parakeet-arch.h)
- [src/parakeet.cpp](src/parakeet.cpp)
- [src/whisper.cpp](src/whisper.cpp)
- [tests/CMakeLists.txt](tests/CMakeLists.txt)
- [tests/test-parakeet.cpp](tests/test-parakeet.cpp)
- [tests/test-vad-full.cpp](tests/test-vad-full.cpp)
- [tests/test-vad.cpp](tests/test-vad.cpp)
- [tests/test-whisper-buffer-loader.cpp](tests/test-whisper-buffer-loader.cpp)
- [tests/test-whisper-lang-detect-abort.cpp](tests/test-whisper-lang-detect-abort.cpp)
- [tests/test-whisper-zero-samples.cpp](tests/test-whisper-zero-samples.cpp)

</details>



## Purpose and Scope

This document provides a high-level overview of development workflows for `whisper.cpp`, focusing on environment setup, GGML library synchronization, testing strategies, and build configuration management. For deep technical details on upstream patch workflows, see [GGML Synchronization](#6.1). For comprehensive documentation on unit tests, accuracy harnesses, and benchmarking tools, see [Testing and Benchmarking](#6.2).

**Sources:** [scripts/sync-ggml-am.sh:1-15](), [tests/run-tests.sh:1-22]().

## Repository Structure

`whisper.cpp` maintains a structured source tree that separates the core speech recognition engine, the vendored GGML computation library, application examples, and test suites:

### Repository Source Tree Architecture
```mermaid
graph TB
    Root["whisper.cpp/"]
    
    Root --> Src["src/<br/>src/whisper.cpp<br/>src/parakeet.cpp"]
    Root --> GGML["ggml/<br/>ggml/CMakeLists.txt<br/>ggml/include/ggml.h"]
    Root --> Examples["examples/<br/>examples/common.cpp<br/>examples/whisper-cli/"]
    Root --> Scripts["scripts/<br/>scripts/sync-ggml-am.sh<br/>scripts/sync-ggml.last"]
    Root --> Tests["tests/<br/>tests/CMakeLists.txt<br/>tests/test-vad-full.cpp"]
    
    Scripts --> SyncAM["sync-ggml-am.sh<br/>Git patch sync"]
    Scripts --> SyncLast["sync-ggml.last<br/>Commit tracking"]
    
    Tests --> RunTests["run-tests.sh<br/>Audio transcription tests"]
```
**Sources:** [scripts/sync-ggml-am.sh:1-15](), [scripts/sync-ggml.last:1](), [tests/CMakeLists.txt:1-156](), [src/whisper.cpp:1-10](), [src/parakeet.cpp:1-8]().

## GGML Synchronization

`whisper.cpp` vendors a copy of the GGML tensor library in the `ggml/` subdirectory [scripts/sync-ggml-am.sh:16](). Because GGML is developed upstream independently, maintainers periodically synchronize updates using automated patch scripts.

Two primary scripts drive this synchronization process: `scripts/sync-ggml-am.sh` (which applies upstream commits as git patches while preserving history) [scripts/sync-ggml-am.sh:1-152]() and `scripts/sync-ggml.sh` (which performs a direct file copy) [scripts/sync-ggml.sh:1-21](). The tracking state is maintained via `scripts/sync-ggml.last`, which stores the last synchronized upstream commit hash [scripts/sync-ggml.last:1]().

For detailed instructions on running patch workflows, resolving merge conflicts, and handling commit mapping, see [GGML Synchronization](#6.1).

### GGML Upstream Synchronization Workflow
```mermaid
graph LR
    UpstreamGGML["Upstream GGML Repository"]
    SyncLast["scripts/sync-ggml.last"]
    GeneratePatch["scripts/sync-ggml-am.sh"]
    TransformPaths["sed Path Rewriting"]
    ApplyPatch["git am Execution"]
    WhisperRepo["whisper.cpp ggml/"]
    
    SyncLast -->|"Read last hash"| GeneratePatch
    UpstreamGGML -->|"git log --oneline"| GeneratePatch
    GeneratePatch -->|"git format-patch"| TransformPaths
    TransformPaths -->|"Rewritten patch"| ApplyPatch
    ApplyPatch -->|"Update files"| WhisperRepo
    ApplyPatch -->|"Write commit hash"| SyncLast
```
**Sources:** [scripts/sync-ggml-am.sh:1-152](), [scripts/sync-ggml.last:1](), [scripts/sync-ggml.sh:1-21]().

## Testing and Benchmarking

The testing infrastructure validates core speech recognition accuracy, voice activity detection (`VAD`), model loaders, and alternative architectures like Parakeet [tests/CMakeLists.txt:106-150](). Integration harnesses process reference audio samples and compare outputs against expected transcriptions, utilizing target definitions like `tests/test-vad-full.cpp` [tests/test-vad-full.cpp:1-87]() and `tests/test-parakeet.cpp` [tests/test-parakeet.cpp:1-126]().

Additionally, benchmarking utilities measure encoder/decoder latencies and memory throughput across hardware backends. For complete documentation on unit test targets [tests/CMakeLists.txt:91-150](), VAD integration tests [tests/test-vad-full.cpp:1-87](), accuracy harnesses, and benchmarking scripts, see [Testing and Benchmarking](#6.2).

**Sources:** [tests/CMakeLists.txt:91-150](), [tests/test-vad-full.cpp:1-87](), [tests/test-parakeet.cpp:1-126]().

## Build Configuration Management

The build system relies on CMake [tests/CMakeLists.txt:1-2]() and integrates tightly with GGML's configuration templates. Package configuration files like `ggml/cmake/ggml-config.cmake.in` handle backend discovery and dependency resolution for hardware accelerators [ggml/cmake/ggml-config.cmake.in:1-181](). Furthermore, versioning scripts extract git commit hashes and timestamps to embed metadata into compiled binaries.

**Sources:** [tests/CMakeLists.txt:1-2](), [ggml/cmake/ggml-config.cmake.in:1-181]().

---

# Page: GGML Synchronization

# GGML Synchronization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CMakeLists.txt](CMakeLists.txt)
- [Makefile](Makefile)
- [README.md](README.md)
- [examples/CMakeLists.txt](examples/CMakeLists.txt)
- [examples/talk-llama/CMakeLists.txt](examples/talk-llama/CMakeLists.txt)
- [ggml/cmake/GitVars.cmake](ggml/cmake/GitVars.cmake)
- [ggml/cmake/ggml-config.cmake.in](ggml/cmake/ggml-config.cmake.in)
- [scripts/sync-ggml-am.sh](scripts/sync-ggml-am.sh)
- [scripts/sync-ggml.last](scripts/sync-ggml.last)
- [scripts/sync-ggml.sh](scripts/sync-ggml.sh)
- [scripts/sync-llama.sh](scripts/sync-llama.sh)

</details>



This document details the process and infrastructure used to synchronize updates from upstream GGML (`ggerganov/ggml`) and related repositories (such as `llama.cpp`) into the embedded code tree of whisper.cpp. It covers both file-copy mechanisms and advanced patch-based `git am` workflows.

---

## 1. Synchronization Overview

Whisper.cpp maintains an embedded copy of the GGML library under the `ggml/` subdirectory rather than strictly depending on a dynamic external package [README.md:47-48](). To incorporate upstream improvements, bug fixes, and tensor primitives, synchronization scripts maintain parity.

The synchronization framework consists of tracking state files, a direct file-copy script (`scripts/sync-ggml.sh`), and an automated patch generation script (`scripts/sync-ggml-am.sh`).

Title: **Synchronization System Components**

```mermaid
graph TB
    subgraph upstream["Upstream Repository"]
        ggml_repo["ggerganov/ggml"]
    end
    
    subgraph whisper["whisper.cpp Repository"]
        sync_last["scripts/sync-ggml.last"]
        sync_sh["scripts/sync-ggml.sh"]
        sync_am["scripts/sync-ggml-am.sh"]
        sync_llama["scripts/sync-llama.sh"]
        target_dir["ggml/ subdirectory"]
    end
    
    sync_last -.->|"tracks SHA1"| ggml_repo
    sync_sh -->|"cp -rpv"| target_dir
    sync_am -->|"git format-patch & git am"| target_dir
    sync_llama -->|"updates LLAMA_VERSION"| talk_llama["examples/talk-llama/CMakeLists.txt"]
```

Sources: [scripts/sync-ggml.last:1-1](), [scripts/sync-ggml.sh:1-21](), [scripts/sync-ggml-am.sh:1-159](), [scripts/sync-llama.sh:1-20]()

---

## 2. Sync State Tracking

The state of synchronization with upstream GGML is managed via the checkpoint file `scripts/sync-ggml.last` [scripts/sync-ggml.last:1-1]() [scripts/sync-ggml-am.sh:24-25]().

### The `sync-ggml.last` File
This file stores a single 40-character SHA1 commit hash representing the latest upstream GGML commit successfully synchronized into whisper.cpp [scripts/sync-ggml.last:1-1](). When `scripts/sync-ggml-am.sh` executes, it reads this hash via `cat` to establish the lower bound for `git log` traversal [scripts/sync-ggml-am.sh:24-25](). Upon successful application of all patches, the script updates the file with the newest upstream HEAD hash [scripts/sync-ggml-am.sh:154-155]().

Sources: [scripts/sync-ggml.last:1-1](), [scripts/sync-ggml-am.sh:24-25](), [scripts/sync-ggml-am.sh:154-155]()

---

## 3. File-Copy Synchronization

The script `scripts/sync-ggml.sh` copies files directly from a sibling `../ggml/` checkouts into the whisper.cpp tree [scripts/sync-ggml.sh:1-21]().

### File Mapping
The script maps upstream source locations to internal whisper.cpp destinations using recursive copy commands:

| Upstream Source Path (`../ggml/`) | Destination Path (`./`) | Code Pointer |
| :--- | :--- | :--- |
| `CMakeLists.txt` | `ggml/CMakeLists.txt` | [scripts/sync-ggml.sh:3-3]() |
| `src/CMakeLists.txt` | `ggml/src/CMakeLists.txt` | [scripts/sync-ggml.sh:4-4]() |
| `cmake/*` | `ggml/cmake/` | [scripts/sync-ggml.sh:6-6]() |
| `src/ggml-cpu/cmake/*` | `ggml/src/ggml-cpu/cmake/` | [scripts/sync-ggml.sh:7-7]() |
| `src/ggml*` | `ggml/src/` | [scripts/sync-ggml.sh:9-9]() |
| `src/gguf*` | `ggml/src/` | [scripts/sync-ggml.sh:10-10]() |
| `include/ggml*.h` | `ggml/include/` | [scripts/sync-ggml.sh:12-12]() |
| `include/gguf*.h` | `ggml/include/` | [scripts/sync-ggml.sh:13-13]() |
| `examples/common*` | `examples/common*` | [scripts/sync-ggml.sh:15-18]() |
| `LICENSE` | `LICENSE` | [scripts/sync-ggml.sh:20-20]() |
| `scripts/gen-authors.sh` | `scripts/gen-authors.sh` | [scripts/sync-ggml.sh:21-21]() |

Sources: [scripts/sync-ggml.sh:1-21]()

---

## 4. Patch-Based Synchronization (`git-am`)

For preserving commit history, `scripts/sync-ggml-am.sh` generates patches from upstream commits and applies them to whisper.cpp using `git am` [scripts/sync-ggml-am.sh:1-159]().

Title: **Patch Generation and Application Pipeline**

```mermaid
graph TD
    start["scripts/sync-ggml-am.sh"] --> read_last["Read scripts/sync-ggml.last"]
    read_last --> git_log["git log --oneline lc..HEAD"]
    git_log --> filter["Filter out (whisper/...) commits"]
    filter --> format_patch["git format-patch for whitelisted files"]
    format_patch --> sed_transform["Transform paths & PR refs via sed"]
    sed_transform --> git_am["git am ggml-src.patch"]
    git_am --> update_last["Write HEAD to scripts/sync-ggml.last"]
```

Sources: [scripts/sync-ggml-am.sh:24-155]()

### Execution Flow and Transformations
1. **Commit Selection**: Fetches commit identifiers from `lc..HEAD`, ignoring commits tagged with `(whisper/[0-9]*)` to avoid recursive loops [scripts/sync-ggml-am.sh:48-49]().
2. **Patch Extraction**: Uses `git format-patch` scoped strictly to whitelist paths (`src/ggml*`, `include/ggml*.h`, `examples/common*`, etc.) [scripts/sync-ggml-am.sh:69-87]().
3. **Reference Rewriting**: Rewrites upstream pull request references from `(#1234)` to `(ggml/1234)` via `sed` [scripts/sync-ggml-am.sh:100-108]().
4. **Path Prefixes**: Remaps root-level paths to target the `ggml/` subdirectory [scripts/sync-ggml-am.sh:131-146]().
5. **Application**: Executes `git am ggml-src.patch` and updates `scripts/sync-ggml.last` [scripts/sync-ggml-am.sh:148-155]().

Sources: [scripts/sync-ggml-am.sh:24-155]()

---

## 5. Llama.cpp Version Synchronization

In addition to GGML, whisper.cpp integrates with `llama.cpp` for conversational examples such as `talk-llama` [examples/talk-llama/CMakeLists.txt:1-43](). 

The helper script `scripts/sync-llama.sh` extracts version metadata from a sibling `../llama.cpp/` repository and propagates it into whisper.cpp configuration files [scripts/sync-llama.sh:1-20]().

Title: **Llama Version Sync Flow**

```mermaid
graph TD
    script["scripts/sync-llama.sh"] --> read_version["Extract LLAMA_VERSION from ../llama.cpp/CMakeLists.txt"]
    read_version --> update_cmake["Update examples/talk-llama/CMakeLists.txt"]
    update_cmake --> set_tag["Set LLAMA_TAG and find_package version"]
```

Sources: [scripts/sync-llama.sh:1-20](), [examples/talk-llama/CMakeLists.txt:5-23]()

---

## 6. Metadata and Configuration

Build integration is controlled by configuration files synchronized from GGML. 

- **Git Version Extraction**: `ggml/cmake/GitVars.cmake` queries `git describe` and `git log` to assign build-time identifiers (`GIT_SHA1`, `GIT_DATE`, `GIT_COMMIT_SUBJECT`) [ggml/cmake/GitVars.cmake:1-22]().
- **System Options**: CMake options like `WHISPER_USE_SYSTEM_GGML` and `WHISPER_USE_SYSTEM_LLAMA` permit falling back to system-installed shared libraries instead of embedded subdirectories [CMakeLists.txt:89-95]().

Sources: [ggml/cmake/GitVars.cmake:1-22](), [CMakeLists.txt:89-95]()

---

# Page: Testing and Benchmarking

# Testing and Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/go/examples/go-model-download/context.go](bindings/go/examples/go-model-download/context.go)
- [bindings/go/examples/go-model-download/main.go](bindings/go/examples/go-model-download/main.go)
- [ci/README.md](ci/README.md)
- [ci/run.sh](ci/run.sh)
- [examples/livestream.sh](examples/livestream.sh)
- [examples/twitch.sh](examples/twitch.sh)
- [include/whisper.h](include/whisper.h)
- [models/README.md](models/README.md)
- [models/convert-h5-to-coreml.py](models/convert-h5-to-coreml.py)
- [models/convert-whisper-to-openvino.py](models/convert-whisper-to-openvino.py)
- [models/download-coreml-model.sh](models/download-coreml-model.sh)
- [models/download-ggml-model.cmd](models/download-ggml-model.cmd)
- [models/download-ggml-model.sh](models/download-ggml-model.sh)
- [models/for-tests-ggml-parakeet-tdt-bad-nfft0.bin](models/for-tests-ggml-parakeet-tdt-bad-nfft0.bin)
- [models/for-tests-silero-v6.2.0-ggml.bin](models/for-tests-silero-v6.2.0-ggml.bin)
- [models/generate-parakeet-test-model.py](models/generate-parakeet-test-model.py)
- [models/requirements-coreml.txt](models/requirements-coreml.txt)
- [models/requirements-openvino.txt](models/requirements-openvino.txt)
- [scripts/bench-all-gg.txt](scripts/bench-all-gg.txt)
- [scripts/bench-all.sh](scripts/bench-all.sh)
- [src/parakeet-arch.h](src/parakeet-arch.h)
- [src/parakeet.cpp](src/parakeet.cpp)
- [src/whisper.cpp](src/whisper.cpp)
- [tests/CMakeLists.txt](tests/CMakeLists.txt)
- [tests/run-tests.sh](tests/run-tests.sh)
- [tests/test-parakeet.cpp](tests/test-parakeet.cpp)
- [tests/test-vad-full.cpp](tests/test-vad-full.cpp)
- [tests/test-vad.cpp](tests/test-vad.cpp)
- [tests/test-whisper-buffer-loader.cpp](tests/test-whisper-buffer-loader.cpp)
- [tests/test-whisper-lang-detect-abort.cpp](tests/test-whisper-lang-detect-abort.cpp)
- [tests/test-whisper-zero-samples.cpp](tests/test-whisper-zero-samples.cpp)

</details>



This page documents the testing infrastructure and benchmarking tools used to validate correctness, measure performance, and ensure memory safety of `whisper.cpp` across platforms and hardware backends.

## Overview

`whisper.cpp` employs a multi-layered verification strategy:

- **Continuous Integration Testing**: Automated builds and test suites across diverse platform, compiler, and hardware architectures via GitHub Actions.
- **Sanitizer Testing**: Memory safety validation utilizing AddressSanitizer (ASan), ThreadSanitizer (TSan), and UndefinedBehaviorSanitizer (UBSan).
- **Unit and Integration Tests**: CTest-managed suites verifying CLI execution, Voice Activity Detection (VAD) models, and alternative architectures like Parakeet TDT.
- **Accuracy and Benchmark Harnesses**: End-to-end performance tools (`whisper-bench`) and scripts (`bench-all.sh`) tracking encoder/decoder throughput, memory throughput, and GEMM FLOPS.

---

## Testing Infrastructure

### Unit Tests and CTest Suites
The project uses `ctest` to execute unit and regression tests defined in `tests/CMakeLists.txt`. These tests cover basic API usage, UTF-8 parsing, buffer loading, VAD components, and alternative ASR architectures [tests/CMakeLists.txt:1-156]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        CLI_Tests["CLI Integration Tests"]
        VAD_Tests["VAD Isolation & Full Tests"]
        Parakeet_Tests["Parakeet TDT Tests"]
    end

    subgraph "Code Entity Space"
        CLI_Bin["whisper-cli (<a href='https://github.com/ggml-org/whisper.cpp'>examples/cli/cli.cpp</a>)"]
        VAD_Unit["tests/test-vad.cpp & tests/test-vad-full.cpp"]
        Parakeet_Src["tests/test-parakeet.cpp & src/parakeet.cpp"]
    end

    subgraph "Execution Runner"
        CTest["ctest (tests/CMakeLists.txt)"]
        RunTests["run-tests.sh (tests/run-tests.sh)"]
    end

    CLI_Tests --> CTest
    VAD_Tests --> CTest
    Parakeet_Tests --> CTest
    CTest --> CLI_Bin
    CTest --> VAD_Unit
    CTest --> Parakeet_Src
    RunTests --> CTest
```
Sources: [tests/CMakeLists.txt:1-156]()

**Key Test Targets**:
- **CLI Integration**: Validates transcription across model variants (`tiny`, `base`, `small`, `medium`, `large`) against test assets like `samples/jfk.wav` [tests/CMakeLists.txt:18-97]().
- **VAD Tests**: `test-vad` validates the Silero VAD model in isolation using `for-tests-silero-v6.2.0-ggml.bin`, while `test-vad-full` exercises the `whisper_full_parallel` pipeline with VAD parameter configuration [tests/CMakeLists.txt:144-156](), [tests/test-vad-full.cpp:37-47]().
- **Parakeet TDT Tests**: `test-parakeet` loads alternative Parakeet TDT model files to ensure correct parsing and tensor allocation via `parakeet` library targets [tests/CMakeLists.txt:1-156]().

Sources: [tests/CMakeLists.txt:1-156](), [tests/test-vad-full.cpp:1-87]()

### Test Runners and CI Orchestration (`run-tests.sh`)
The `tests/run-tests.sh` script (along with `ci/run.sh`) acts as the orchestrator for local test validation and continuous integration pipelines [ci/run.sh:1-250]()]:
- **Model Preparation**: Automatically downloads or links required model stubs and test assets (`models/for-tests-ggml-tiny.bin`, `samples/jfk.wav`) [tests/CMakeLists.txt:18-22]().
- **Sanitizer Integration**: Executes suites under ASan/TSan configurations to catch buffer overflows and data races in `ggml` backend scheduling or tensor allocation paths.

Sources: [tests/CMakeLists.txt:1-22](), [ci/run.sh:1-250]()

---

## Benchmarking Tools

### whisper-bench (`examples/bench/bench.cpp`)
The `whisper-bench` tool measures raw hardware performance and end-to-end model execution speed. It supports three distinct benchmark modes:
1. **Full Model Inference (`what == 0`)**: Profiles encoder pass time, decode time, batch decode time, and prompt processing time [scripts/bench-all.sh:71-74]().
2. **Memory Bandwidth (`what == 1`)**: Measures system memory throughput (`memcpy`) in GB/s across variable thread counts [scripts/bench-all-gg.txt:5-16]().
3. **Matrix Multiplication (`what == 2`)**: Profiles `ggml_mul_mat` performance across quantization types (`Q4_0`, `Q4_1`, `Q5_0`, `Q5_1`, `Q8_0`, `F16`, `F32`) and matrix dimensions [scripts/bench-all-gg.txt:22-44]().

```mermaid
graph TB
    subgraph "Natural Language Space"
        BenchScript["Automated Benchmarking Scripts"]
    end

    subgraph "Code Entity Space"
        Main["main() in examples/bench/bench.cpp"]
        FullMode["whisper_bench_full()"]
        MemcpyMode["whisper_bench_memcpy()"]
        MulMatMode["whisper_bench_ggml_mul_mat()"]
    end

    subgraph "Execution Output"
        Timing["whisper_print_timings()"]
        GFLOPS["GFLOPS / GB/s Metrics"]
    end

    BenchScript --> Main
    Main --> FullMode
    Main --> MemcpyMode
    Main --> MulMatMode
    FullMode --> Timing
    MemcpyMode --> GFLOPS
    MulMatMode --> GFLOPS
```
Sources: [scripts/bench-all.sh:1-118](), [ci/run.sh:1-250]()

### Automated Benchmark Scripts
- **`scripts/bench-all.sh`**: Iterates over all model sizes and quantization variants, executing `whisper-bench` and emitting a Markdown-compatible summary table containing execution metrics and build configurations [scripts/bench-all.sh:27-118]().
- **Server Load Testing**: HTTP server benchmarking utilizes scripts like `examples/server/bench.js` (designed for [k6](https://k6.io/)) to stress-test concurrent requests against the `/inference` endpoint [examples/server/README.md:94-124]().

Sources: [scripts/bench-all.sh:1-118]()

---

## Performance Profiling and Metrics

The profiling framework records internal execution phases via `whisper_context` counters:

| Metric | Description | Code Pointer |
| :--- | :--- | :--- |
| **Encode Time** | Duration of the audio feature encoder network pass | [scripts/bench-all.sh:71]() |
| **Decode Time** | Duration per token during autoregressive text generation | [scripts/bench-all.sh:72]() |
| **Batch Decode** | Duration for processing multiple tokens in parallel batches | [scripts/bench-all.sh:73]() |
| **Prompt Time** | Time required to process initial context and prompt tokens | [scripts/bench-all.sh:74]() |

Sources: [scripts/bench-all.sh:71-74]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ggml/include/ggml-alloc.h](ggml/include/ggml-alloc.h)
- [ggml/include/ggml-backend.h](ggml/include/ggml-backend.h)
- [ggml/include/ggml-cpu.h](ggml/include/ggml-cpu.h)
- [ggml/include/ggml-rpc.h](ggml/include/ggml-rpc.h)
- [ggml/include/ggml.h](ggml/include/ggml.h)
- [ggml/src/ggml-alloc.c](ggml/src/ggml-alloc.c)
- [ggml/src/ggml-backend-impl.h](ggml/src/ggml-backend-impl.h)
- [ggml/src/ggml-backend-meta.cpp](ggml/src/ggml-backend-meta.cpp)
- [ggml/src/ggml-backend.cpp](ggml/src/ggml-backend.cpp)
- [ggml/src/ggml-cpu/ggml-cpu.c](ggml/src/ggml-cpu/ggml-cpu.c)
- [ggml/src/ggml-cpu/ggml-cpu.cpp](ggml/src/ggml-cpu/ggml-cpu.cpp)
- [ggml/src/ggml-cpu/ops.cpp](ggml/src/ggml-cpu/ops.cpp)
- [ggml/src/ggml-cpu/ops.h](ggml/src/ggml-cpu/ops.h)
- [ggml/src/ggml-impl.h](ggml/src/ggml-impl.h)
- [ggml/src/ggml-rpc/ggml-rpc.cpp](ggml/src/ggml-rpc/ggml-rpc.cpp)
- [ggml/src/ggml.c](ggml/src/ggml.c)
- [include/whisper.h](include/whisper.h)
- [models/for-tests-ggml-parakeet-tdt-bad-nfft0.bin](models/for-tests-ggml-parakeet-tdt-bad-nfft0.bin)
- [models/for-tests-silero-v6.2.0-ggml.bin](models/for-tests-silero-v6.2.0-ggml.bin)
- [models/generate-parakeet-test-model.py](models/generate-parakeet-test-model.py)
- [src/parakeet-arch.h](src/parakeet-arch.h)
- [src/parakeet.cpp](src/parakeet.cpp)
- [src/whisper.cpp](src/whisper.cpp)
- [tests/CMakeLists.txt](tests/CMakeLists.txt)
- [tests/test-parakeet.cpp](tests/test-parakeet.cpp)
- [tests/test-vad-full.cpp](tests/test-vad-full.cpp)
- [tests/test-vad.cpp](tests/test-vad.cpp)
- [tests/test-whisper-buffer-loader.cpp](tests/test-whisper-buffer-loader.cpp)
- [tests/test-whisper-lang-detect-abort.cpp](tests/test-whisper-lang-detect-abort.cpp)
- [tests/test-whisper-zero-samples.cpp](tests/test-whisper-zero-samples.cpp)

</details>



## Purpose and Scope

This page provides definitions for codebase-specific terms, jargon, and abbreviations used throughout `whisper.cpp` and its underlying `ggml` tensor library. It serves as a technical reference for onboarding engineers to understand implementation details, memory management, backend execution, and data flows within the system.

Sources: [ggml/include/ggml.h:1-175](), [src/whisper.cpp:1-221]()

---

## Core Concepts

| Term | Definition | Key Code Pointers |
| :--- | :--- | :--- |
| **GGML** | The core tensor library providing the computational foundation, memory management, and graph execution. | [ggml/include/ggml.h:1-30]() |
| **Computation Graph** | A directed acyclic graph (DAG) where nodes represent tensor operations (`ggml_tensor`) and edges represent data dependencies. | [ggml/include/ggml.h:27-30](), [ggml/src/ggml.c:57-70]() |
| **Context (`ggml_context`)** | A container for managing memory and tensor allocations. It tracks used memory and holds the state for a set of operations. | [ggml/include/ggml.h:35-43](), [ggml/src/ggml.c:1-42]() |
| **Quantization** | The process of reducing the precision of model weights (e.g., from F32 to lower-bit formats) to reduce memory footprint and increase speed. | [ggml/src/ggml-cpu/ggml-cpu.c:215-240]() |

Sources: [ggml/include/ggml.h:1-175](), [ggml/src/ggml.c:57-70](), [ggml/src/ggml-cpu/ggml-cpu.c:215-240]()

---

## Architecture and Data Flow

The following diagram bridges natural language concepts of speech recognition to specific code entities that handle data flow from raw audio buffers to model contexts and graph execution.

### Transcription Pipeline Mapping

```mermaid
graph TD
    subgraph "Natural-Language-Space"
        Audio["Raw-Audio-PCM"]
        Model["Whisper-Model-Weights"]
        Output["Text-Transcription"]
    end

    subgraph "Code-Entity-Space"
        Audio -->|pcm_s16le| W_Ctx["whisper_context"]
        Model -->|GGUF-Load| W_Ctx
        W_Ctx -->|whisper_set_f32| Graph["ggml_cgraph"]
        Graph -->|ggml_backend_graph_compute| Backend["ggml_backend_t"]
        Backend -->|Result-Tensors| Output
    end
```

Sources: [src/whisper.cpp:1-221](), [ggml/include/ggml.h:61-75](), [ggml/include/ggml-backend.h:74-106]()

---

## Hardware Acceleration & Backends

`whisper.cpp` uses a pluggable backend system to abstract hardware execution across CPUs, GPUs, and remote nodes.

### Backend Terms

*   **`ggml_backend`**: An interface that abstracts hardware-specific execution streams and memory buffers [ggml/include/ggml-backend.h:74-113]().
*   **`ggml_backend_sched`**: A scheduler responsible for splitting computation graphs across multiple backends or devices [src/whisper.cpp:194-217]().
*   **RPC Backend**: A distributed backend transport layer allowing graph execution over network sockets [ggml/src/ggml-rpc/ggml-rpc.cpp:38-82]().

### Hardware Backend Mapping

```mermaid
graph LR
    subgraph "Natural-Language-Space"
        InferenceReq["User-Inference-Request"]
        DeviceTarget["Target-Hardware-Device"]
    end

    subgraph "Code-Entity-Space"
        InferenceReq --> Sched["ggml_backend_sched"]
        Sched --> DevCPU["ggml_backend_dev_t-CPU"]
        Sched --> DevRPC["ggml_backend_rpc_device_context"]
        DevCPU --> OpCPU["ggml_compute_forward_dup"]
        DevRPC --> NetMsg["send_msg-or-recv_msg"]
    end
```

Sources: [src/whisper.cpp:194-217](), [ggml/src/ggml-cpu/ops.cpp:15-44](), [ggml/src/ggml-rpc/ggml-rpc.cpp:216-266]()

---

## Quantization Formats

The codebase supports several quantization schemes, defined by block structures and scaling factors.

| Format | Implementation | Description |
| :--- | :--- | :--- |
| **Q1_0** | [ggml/src/ggml-cpu/ggml-cpu.c:228-233]() | 1-bit quantization of weight blocks with absolute mean scaling. |
| **Q2_0** | [ggml/src/ggml-cpu/ggml-cpu.c:234-239]() | 2-bit quantization encoding values into stepped levels across blocks. |
| **Q4_0** | [ggml/src/ggml-cpu/ggml-cpu.c:240-245]() | Standard 4-bit quantization with range scaling. |
| **Q8_0** | [ggml/src/ggml-cpu/ggml-cpu.c:215-221]() | 8-bit quantization used frequently for intermediate activations and compute buffers. |

Sources: [ggml/src/ggml-cpu/ggml-cpu.c:215-245]()

---

## Technical Jargon & Abbreviations

*   **`ne` (Number of Elements)**: Array in `ggml_tensor` representing dimensions (e.g., `ne[0]` is width, `ne[1]` is height) [ggml/include/ggml.h:125-127]().
*   **`nb` (Number of Bytes)**: Array in `ggml_tensor` representing the stride (bytes between elements in each dimension) [ggml/include/ggml.h:125-127]().
*   **`f16` / `f32` / `bf16`**: Half-precision, Single-precision, and Brain Floating Point formats [src/whisper.cpp:66-88]().
*   **`VAD` (Voice Activity Detection)**: Logic to detect if a segment of audio contains speech [tests/test-vad.cpp:1-20]().
*   **`tallocr` (Tensor Allocator)**: Sequential linear buffer allocator for static tensor graphs [ggml/src/ggml-alloc.c:61-92]().
*   **`dyn_tallocr` (Dynamic Tensor Allocator)**: Reusable memory block allocator managing free blocks and chunks for computation graphs [ggml/src/ggml-alloc.c:94-178]().

Sources: [ggml/include/ggml.h:112-146](), [ggml/src/ggml-alloc.c:61-178](), [src/whisper.cpp:66-88]()