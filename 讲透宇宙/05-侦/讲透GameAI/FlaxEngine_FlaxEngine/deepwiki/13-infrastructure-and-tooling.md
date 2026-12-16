<!-- source: DeepWiki mcp.deepwiki.com · repo FlaxEngine/FlaxEngine · page 13 Infrastructure and Tooling · fetched 2026-11-12 -->

# Infrastructure and Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/actions/vulkan/action.yml
- [.github/data/Build Settings.json](.github/data/Build Settings.json)
- .github/data/Cook.ps1
- .github/data/ExitOnEsc.cs
- .github/workflows/build_android.yml
- .github/workflows/build_ios.yml
- .github/workflows/build_linux.yml
- .github/workflows/build_mac.yml
- .github/workflows/build_windows.yml
- .github/workflows/cd.yml
- .github/workflows/cooking.yml
- .github/workflows/tests.yml
- Source/Tools/Flax.Build/global.json
- global.json

</details>



The **Infrastructure and Tooling** layer of the Flax Engine encompasses the systems required to build, test, profile, and extend the engine. This includes the automated CI/CD pipelines, the internal job system for multi-threading, performance analysis tools, and the scripting infrastructure that allows developers to customize the Editor.

## CI/CD and Testing
Flax utilizes a comprehensive suite of GitHub Actions workflows to automate building and testing across all supported platforms. The CI pipeline ensures that the `FlaxEditor` and `FlaxGame` targets remain functional on Windows, Linux, macOS, Android, and iOS.

*   **Build Workflows**: Dedicated workflows handle platform-specific builds, such as `build_windows.yml` [.github/workflows/build_windows.yml:1-65](), `build_linux.yml` [.github/workflows/build_linux.yml:1-66](), `build_mac.yml` [.github/workflows/build_mac.yml:1-58](), `build_android.yml` [.github/workflows/build_android.yml:1-40](), and `build_ios.yml` [.github/workflows/build_ios.yml:1-36](), using the build tool to compile the engine targets.
*   **Testing**: Automated tests are executed via `tests.yml` [.github/workflows/tests.yml:1-87](). This includes running the `FlaxTests` executable in `-headless` mode [.github/workflows/tests.yml:43-43]() and executing C# unit tests using `dotnet test` [.github/workflows/tests.yml:44-48]().
*   **Continuous Deployment**: The `cd.yml` [.github/workflows/cd.yml:1-206]() workflow automates the packaging of Editor and Game binaries into distributable zip artifacts for Windows, Linux, and Mac.
*   **Cooking**: The `cooking.yml` workflow validates the asset pipeline by cooking sample projects for target platforms like iOS [.github/workflows/cooking.yml:46-48]().

For details, see [CI/CD and Testing](#13.1).

## Profiling and Debugging Tools
The engine provides a robust profiling suite to analyze CPU, GPU, Memory, and Network performance.

*   **CPU Profiling**: Tracks execution time and memory allocations per thread. The system supports detailed performance tracking, integrated with the engine's threading model.
*   **Memory Profiling**: Managed by systems that categorize allocations and support external tool integration, such as Tracy.
*   **Debug Drawing**: Provides immediate-mode rendering for lines, shapes, and text to visualize physics, navigation, and AI states during development.

For details, see [Profiling and Debugging Tools](#13.2).

### Profiler and Debug System Mapping
This diagram maps high-level profiling concepts to the underlying engine systems and external integrations.

```mermaid
graph TD
    subgraph "Editor Interface"
        PW["ProfilerWindow"]
        CPU_UI["CPU_Profiler_Tab"]
        GPU_UI["GPU_Profiler_Tab"]
    end

    subgraph "Native Collection"
        P_CPU["ProfilerCPU"]
        P_MEM["ProfilerMemory"]
        TRACY["Tracy_Integration"]
    end

    subgraph "Debug Tools"
        DD["DebugDraw"]
        DC["DebugCommands"]
    end

    PW --- CPU_UI
    PW --- GPU_UI
    CPU_UI --> P_CPU
    GPU_UI --> P_MEM
    P_MEM --> TRACY
    DD -->|Visualizes| P_CPU
```
Sources: [.github/workflows/tests.yml:38-38]()

## Threading and Job System
Flax is designed for high-performance multi-threading, utilizing a `JobSystem` to distribute work across available CPU cores.

*   **Job System**: Implements a fixed-size ring buffer of `JobContext` structures [Source/Engine/Threading/JobSystem.cpp:35-53]() to track active jobs. It spawns worker threads based on `LogicalProcessorCount` [Source/Engine/Threading/JobSystem.cpp:108-117]().
*   **Thread Affinity**: Worker threads are pinned to physical cores using `Platform::SetThreadAffinityMask` [Source/Engine/Threading/JobSystem.cpp:152-152]() to minimize cache misses.
*   **Task Management**: The engine uses a `TaskGraph` and `ThreadPool` to handle asynchronous operations like asset loading and physics simulation.
*   **Thread Local Storage**: The `ThreadLocal<T>` template provides per-thread storage using atomic operations and thread ID hashing [Source/Engine/Threading/ThreadLocal.h:15-17]().

For details, see [Threading and Job System](#13.3).

## Editor Scripting and Tooling
The Flax Editor is highly extensible, allowing developers to create custom tools and integrate with external code editors.

*   **ScriptsBuilder**: Handles the compilation of C# scripts within the editor environment, enabling hot-reloading of game logic.
*   **IDE Integration**: Supports major IDEs including Visual Studio, Rider, and VS Code. Project file generation is handled by `Flax.Build` via scripts like `GenerateProjectFiles.bat` [.github/workflows/build_windows.yml:37-37]().
*   **Build Tooling**: `Flax.Build` is the core utility for managing dependencies, modules, and platform-specific toolchains [.github/workflows/cd.yml:41-41]().

For details, see [Editor Scripting and Code Editors](#13.4).

### Tooling Infrastructure
This diagram maps the high-level infrastructure concepts to the specific scripts and tools used in the Flax workflow.

```mermaid
graph LR
    subgraph "Build & Project"
        GPF["GenerateProjectFiles.sh/bat"]
        FB["Flax.Build.csproj"]
        BT["CallBuildTool.sh/bat"]
    end

    subgraph "Automation"
        W_TEST["tests.yml"]
        W_BUILD_LINUX["build_linux.yml"]
        W_BUILD_WINDOWS["build_windows.yml"]
        W_BUILD_MAC["build_mac.yml"]
        W_BUILD_ANDROID["build_android.yml"]
        W_BUILD_IOS["build_ios.yml"]
        W_CD["cd.yml"]
        W_COOK["cooking.yml"]
    end

    subgraph "Runtime Support"
        JS["JobSystem.cpp"]
        TL["ThreadLocal.h"]
    end

    W_TEST -->|Invokes| GPF
    GPF -->|Builds| FB
    W_BUILD_LINUX -->|Executes| BT
    W_BUILD_WINDOWS -->|Executes| BT
    W_BUILD_MAC -->|Executes| BT
    W_BUILD_ANDROID -->|Executes| BT
    W_BUILD_IOS -->|Executes| BT
    W_CD -->|Executes| BT
    W_COOK -->|Executes| BT
    BT -->|Compiles| JS
    JS -->|Uses| TL
```
Sources: [.github/workflows/tests.yml:37-39](), [.github/workflows/build_linux.yml:37-37](), [.github/workflows/build_windows.yml:37-37](), [.github/workflows/build_mac.yml:32-34](), [.github/workflows/build_android.yml:36-40](), [.github/workflows/build_ios.yml:35-36](), [.github/workflows/cd.yml:41-41](), [.github/workflows/cooking.yml:46-48](), [Source/Engine/Threading/JobSystem.cpp:108-113](), [Source/Engine/Threading/ThreadLocal.h:110-110]()

Sources:
- [.github/workflows/tests.yml:1-87]()
- [.github/workflows/cd.yml:1-206]()
- [.github/workflows/build_windows.yml:1-65]()
- [.github/workflows/build_linux.yml:1-66]()
- [.github/workflows/build_android.yml:1-40]()
- [.github/workflows/build_mac.yml:1-58]()
- [.github/workflows/build_ios.yml:1-36]()
- [.github/workflows/cooking.yml:1-48]()
- [Source/Engine/Threading/JobSystem.cpp:1-152]()
- [Source/Engine/Threading/ThreadLocal.h:1-158]()

---

