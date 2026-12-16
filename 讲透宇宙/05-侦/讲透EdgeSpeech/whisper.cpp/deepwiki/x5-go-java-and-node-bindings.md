<!-- source: DeepWiki mcp.deepwiki.com · repo ggml-org/whisper.cpp · extra page Go, Java and Node Bindings · fetched 2026-11-25 -->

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

