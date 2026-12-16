<!-- source: DeepWiki mcp.deepwiki.com · repo ggml-org/whisper.cpp · page 3 Applications · fetched 2026-11-25 -->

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

