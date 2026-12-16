<!-- source: DeepWiki mcp.deepwiki.com · repo RunanywhereAI/runanywhere-sdks · page 13 CLI Tool (rcli) · fetched 2026-11-19 -->

# CLI Tool (rcli)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sdk/runanywhere-cli/CMakeLists.txt](sdk/runanywhere-cli/CMakeLists.txt)
- [sdk/runanywhere-cli/README.md](sdk/runanywhere-cli/README.md)
- [sdk/runanywhere-cli/src/app.cpp](sdk/runanywhere-cli/src/app.cpp)
- [sdk/runanywhere-cli/src/bootstrap.cpp](sdk/runanywhere-cli/src/bootstrap.cpp)
- [sdk/runanywhere-cli/src/bootstrap.h](sdk/runanywhere-cli/src/bootstrap.h)
- [sdk/runanywhere-cli/src/commands/cmd_auth.cpp](sdk/runanywhere-cli/src/commands/cmd_auth.cpp)
- [sdk/runanywhere-cli/src/commands/cmd_bench.cpp](sdk/runanywhere-cli/src/commands/cmd_bench.cpp)
- [sdk/runanywhere-cli/src/commands/cmd_telemetry.cpp](sdk/runanywhere-cli/src/commands/cmd_telemetry.cpp)
- [sdk/runanywhere-cli/src/commands/commands.h](sdk/runanywhere-cli/src/commands/commands.h)
- [sdk/runanywhere-cli/src/net/control_plane.cpp](sdk/runanywhere-cli/src/net/control_plane.cpp)
- [sdk/runanywhere-cli/src/net/control_plane.h](sdk/runanywhere-cli/src/net/control_plane.h)
- [sdk/runanywhere-cli/tests/CMakeLists.txt](sdk/runanywhere-cli/tests/CMakeLists.txt)
- [sdk/runanywhere-cli/tests/test_rcli_telemetry_live.cpp](sdk/runanywhere-cli/tests/test_rcli_telemetry_live.cpp)
- [sdk/runanywhere-commons/VERSION](sdk/runanywhere-commons/VERSION)
- [sdk/runanywhere-commons/VERSIONS](sdk/runanywhere-commons/VERSIONS)
- [sdk/runanywhere-flutter/packages/runanywhere/pubspec.yaml](sdk/runanywhere-flutter/packages/runanywhere/pubspec.yaml)
- [sdk/runanywhere-flutter/packages/runanywhere_llamacpp/pubspec.yaml](sdk/runanywhere-flutter/packages/runanywhere_llamacpp/pubspec.yaml)
- [sdk/runanywhere-flutter/packages/runanywhere_onnx/pubspec.yaml](sdk/runanywhere-flutter/packages/runanywhere_onnx/pubspec.yaml)
- [sdk/runanywhere-react-native/package.json](sdk/runanywhere-react-native/package.json)
- [sdk/runanywhere-react-native/packages/core/package.json](sdk/runanywhere-react-native/packages/core/package.json)
- [sdk/runanywhere-react-native/packages/llamacpp/package.json](sdk/runanywhere-react-native/packages/llamacpp/package.json)
- [sdk/runanywhere-react-native/packages/onnx/package.json](sdk/runanywhere-react-native/packages/onnx/package.json)
- [sdk/runanywhere-web/package.json](sdk/runanywhere-web/package.json)
- [sdk/runanywhere-web/packages/core/package.json](sdk/runanywhere-web/packages/core/package.json)
- [sdk/runanywhere-web/packages/llamacpp/package.json](sdk/runanywhere-web/packages/llamacpp/package.json)
- [sdk/runanywhere-web/packages/onnx/package.json](sdk/runanywhere-web/packages/onnx/package.json)

</details>



The **RunAnywhere CLI Tool**, known as `rcli`, serves as the command-line interface for the RunAnywhere SDK ecosystem. It provides a versatile terminal-based interface for running AI model inference, managing models, and testing backend engines across different platforms. Designed to leverage the shared RACommons C++ core and installed plugins, `rcli` supports operations such as text generation, speech-to-text, text-to-speech, vision processing, benchmarking, authentication, and telemetry from a single command-line executable.

This page offers a high-level overview of the `rcli` tool, its role in the RunAnywhere SDK ecosystem, and how it relates to other components and SDKs. Detailed usage instructions and build/distribution specifics are covered in dedicated child pages.

---

## Overview

`rcli` acts as a unified terminal entry point to RunAnywhere's on-device AI capabilities. It can execute various command groups that interact with underlying models and backends, providing flexible options for specifying models, inference engines, and input data sources. By exposing functionality such as model pulling, listing, detailed status, authentication, and usage telemetry reporting, it enables users and developers to efficiently operate and integrate RunAnywhere AI workloads from scripting environments or CI workflows. 

The core of `rcli` is implemented in C++ with the RACommons SDK core, enabling native performance and consistent behavior across platforms. Backend capabilities are modular and loaded conditionally depending on compile-time options (e.g., LlamaCpp, ONNX, Sherpa-ONNX, MLX, NeuRT). Backend plugin registration is done at startup to enable management and invocation of multiple inference engines seamlessly. 

`rcli` also sets up essential SDK metadata such as environment configuration, locale, timezone, and device identity to initialize the SDK state appropriately. The command-line tool initializes logging and telemetry for diagnostics and usage monitoring, balancing verbosity for user interaction versus internal SDK logging.

```
flowchart TD
  subgraph NaturalLanguageSpace["Natural Language Space"]
    A["RunAnywhere User"] -->|Interacts via CLI| B["rcli CLI Tool"]
    B -->|Runs Commands| C["Commands: run, stt, tts, voice, image, pull, list, show, bench, auth, telemetry"]
  end

  subgraph CodeEntitySpace["Code Entity Space"]
    D["rcli main (bootstrap.cpp)"] -->|Registers| E["Backends: LlamaCpp, ONNX, Sherpa, MLX, NeuRT"]
    D -->|Initializes| F["rac_sdk_init and rac_platform_adapter"]
    E -->|Provides inference| G["Inference Engines and Model Handlers"]
    F -->|Maintains state| H["Telemetry Manager and SDK State"]
  end

  B --- D
  C --- G
  H -->|Reports & Telemetry| B
```

**Diagram Explanation:** The above Mermaid flowchart maps the natural language user actions (using the `rcli` command line with various commands) to underlying code entities. The core bootstrap module initializes platform adapter and SDK state, registers backend plugins, and channels user commands to backend inference engines and telemetry components.

---

## `rcli` Commands at a Glance

The tool supports a broad set of command groups, each serving different purposes in managing models, running inference, or interacting with the platform and telemetry systems. Common commands include:

- **run** — Launch general-purpose inference using selected backends.
- **stt** — Speech-to-text transcription commands.
- **tts** — Text-to-speech synthesis commands.
- **voice** — Voice assistant pipelines integrating STT, LLM, TTS, VAD.
- **image** — Vision language model and image inference commands.
- **pull** — Download and install models from the catalog.
- **list** — List available or installed models.
- **show** — Show model details or statuses.
- **bench** — Perform benchmarks on inference backends.
- **auth** — Manage API keys and authentication credentials.
- **telemetry** — Configure and report usage telemetry.

These commands offer numerous options for selecting models, specifying inference engines, adjusting logging verbosity, and configuring network endpoints or environments (development, production). The commands unify access to the platform-neutral SDK modules exposed by RACommons, enabling both quick experimentation and scripted deployments.

---

## Backend Plugin Architecture

At startup, `rcli` conditionally registers backend plugins depending on compile-time flags:

- **LlamaCpp** for on-device Large Language Models (LLM) and Vision Language Models (VLM).
- **ONNX Runtime** for Speech-to-Text (STT), Text-to-Speech (TTS), and Voice Activity Detection (VAD) using Sherpa-ONNX.
- **Sherpa** backend plugins for speech and other ML tasks.
- **MLX** backend for experimental models.
- **NeuRT** leveraging Apple Neural Engine and CoreML diffusion (Apple platforms only).

This modular registration is performed in the bootstrap process during initialization to enable seamless multi-backend support within the same CLI process. This enables `rcli` to dynamically route commands to appropriate backend engines and leverage heterogeneous hardware.

---

## Environment and Platform Initialization

`rcli` initializes important platform-specific metadata such as:

- **Device Identity:** Persistent unique device ID used in SDK state.
- **Locale and Timezone:** Detected at runtime from environment variables or system files.
- **Environment Configuration:** Development vs. Production endpoint selection.
- **Logging Level:** Set using command flags (quiet, verbose).
- **Telemetry:** Manages telemetry service for usage analytics submission.

This initialization happens early in the bootstrap step, before any command execution, to establish a coherent SDK state. The environment detection uses conventions such as `LC_ALL`, `LANG`, and `/etc/localtime` symlinks for timezone discovery. Errors during device ID or state initialization are logged as warnings but do not block CLI execution.

---

## Build, Distribution, and Platform Integration

`rcli` is built using CMake with dependency versions centrally managed in the `VERSIONS` file, ensuring all native dependencies (e.g., ONNX Runtime, Sherpa-ONNX) are aligned. Additional build steps include sanitizing Mach-O binary paths on macOS, packaging relocatable binaries, and codesigning for Apple platforms with Developer ID and notarization.

For convenience in macOS environments, a Homebrew formula is generated to allow easy installation and upgrade.

The CLI tool is part of the same monorepo and core development cycle, sharing versioning and build infrastructure with the platform SDKs like Swift, Kotlin, Flutter, React Native, Python, Web, and Electron.

```
flowchart LR
  subgraph NaturalLanguageSpace
    A["User: Build & Run CLI Tool"] --> B["Run Build Scripts (CMake)"]
  end

  subgraph CodeEntitySpace
    B --> C["CMakeLists.txt in sdk/runanywhere-cli"]
    C --> D["Load Versions (sdk/runanywhere-commons/VERSIONS)"]
    D --> E["Compile rcli with backend flags"]
    E --> F["Generate Homebrew formula & perform Apple code signing"]
    F --> G["Relocatable binary layout & distribution"]
  end

  B -.->|Coincides with| H["SDK platform builds (Swift, Kotlin, Flutter, etc.)"]
```

**Diagram Explanation:** This flow diagram links user actions at the natural language level (building and running the `rcli` tool) with the underlying build system and distribution artifacts handled by CMake and associated scripts conforming to the `VERSIONS` dependency specifications.

---

## Relation to Other SDKs and Components

`rcli` leverages the same RACommons core that all platform SDKs use, including:

- Model registry and lifecycle management subsystems.
- HTTP transport and platform adapter abstractions.
- Event-driven architecture for SDK events.
- Backend modules for inference engines.

Thus, using `rcli` provides a way to exercise and debug the core AI capabilities independently of platform UI layers. It is also used for benchmarking and telemetry data gathering that inform the cross-platform SDKs.

Developers working with React Native, Flutter, Swift, Kotlin, Web, Python, or Electron SDKs can utilize `rcli` for initial validation and model management before embedding capabilities into their applications.

---

## Further Reading and Child Pages

This page serves as a high-level introduction to the RunAnywhere CLI tool. For more in-depth material, consult these child pages:

- **[Commands and Usage](#13.1)**  
  Detailed documentation of all supported `rcli` commands, their flags, model catalog references, and backend engine selection mechanisms.

- **[Build and Distribution](#13.2)**  
  Comprehensive guide to the `rcli` build system using CMake including dependency version management, Mach-O binary sanitization, Apple Developer ID signing and notarization, Homebrew packaging, and relocatable binary layout.

---

### Summary Table: `rcli` Primary Responsibilities

| Responsibility                | Description                                                   |
|-------------------------------|---------------------------------------------------------------|
| Running inference              | Execute model inferences for text, voice, and vision         |
| Model management              | Download, list, and show detailed info about AI models        |
| Backend engine testing        | Benchmark backends and validate engine functionality           |
| Authentication and telemetry | Manage API keys and collect usage telemetry                    |
| Environment initialization   | Setup locale, timezone, device identity, and network endpoints |

---

**Sources:**  
- `sdk/runanywhere-cli/src/bootstrap.cpp:1-199`  
- `sdk/runanywhere-commons/VERSIONS:1-180`  
- `sdk/runanywhere-cli/CMakeLists.txt`  
- `sdk/runanywhere-cli/README.md`

---

