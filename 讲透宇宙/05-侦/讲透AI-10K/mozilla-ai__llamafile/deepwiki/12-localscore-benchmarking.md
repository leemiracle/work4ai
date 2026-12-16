<!-- source: DeepWiki mcp.deepwiki.com · repo mozilla-ai/llamafile · page 12 LocalScore Benchmarking · fetched 2026-11-19 -->

# LocalScore Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [localscore/README.md](localscore/README.md)
- [localscore/ascii_digits.h](localscore/ascii_digits.h)
- [localscore/cmd.cpp](localscore/cmd.cpp)
- [localscore/cmd.h](localscore/cmd.h)
- [localscore/localscore.cpp](localscore/localscore.cpp)
- [localscore/system.cpp](localscore/system.cpp)
- [localscore/utils.h](localscore/utils.h)

</details>



LocalScore is an open-source benchmarking tool integrated into the llamafile ecosystem, designed to measure the performance of Large Language Models (LLMs) on specific hardware configurations [localscore/README.md:1-3](). It provides standardized metrics for prompt processing and text generation, enabling users to evaluate their hardware's efficiency and optionally contribute to a global public database at [localscore.ai](https://localscore.ai) [localscore/README.md:5-6]().

### Overview of Capabilities

LocalScore automates the process of loading a model, performing a warmup run to stabilize hardware states, and executing multiple iterations of inference to gather statistically significant performance data [localscore/localscore.cpp:134-174]().

*   **Standardized Metrics**: Measures Prompt Processing (TPS), Generation Speed (TPS), and Time to First Token (TTFT) [localscore/README.md:26-30]().
*   **Hardware Detection**: Automatically identifies CPU architectures, GPU models, RAM capacity, and OS kernel details [localscore/system.cpp:178-205]().
*   **Multi-Backend Support**: Leverages llamafile's compute backends, supporting CPU, NVIDIA (CUDA), AMD (ROCm), and Apple Silicon (Metal) [localscore/README.md:20-21]().
*   **Result Submission**: Provides an optional pipeline to submit JSON-formatted benchmark results to a central leaderboard [localscore/localscore.cpp:176-220]().

### High-Level Architecture

The benchmarking system is built as a specialized CLI wrapper around the `llama.cpp` and `llamafile` core libraries. It uses a `cmd_params` structure to manage benchmark-specific configurations like repetition counts and output formats [localscore/cmd.h:10-38]().

#### System Entity Mapping
The following diagram illustrates how LocalScore components map to specific code entities and how they interact with the underlying llamafile infrastructure.

**LocalScore System Components**
```mermaid
graph TD
    subgraph "LocalScore_CLI_Space"
        A["main()_localscore.cpp"] --> B["parse_cmd_params()_cmd.cpp"]
        B --> C["cmd_params_cmd.h"]
        A --> D["get_sys_info()_system.cpp"]
        A --> E["warmup_run()_localscore.cpp"]
        A --> F["benchmark_run()_benchmark.cpp"]
    end

    subgraph "Core_Inference_Space"
        F --> G["llama_decode()_llama.h"]
        F --> H["llama_kv_cache_clear()_llama.h"]
        E --> G
    end

    subgraph "Reporting_Space"
        F --> I["printer_printer.h"]
        I --> J["console_printer_printer.h"]
        I --> K["json_printer_printer.h"]
        A --> L["submitBenchmarkResults()_localscore.cpp"]
    end
    
    C -- "to_llama_mparams()" --> M["llama_model_params"]
    C -- "to_llama_cparams()" --> N["llama_context_params"]
```
Sources: [localscore/localscore.cpp:134-174](), [localscore/cmd.cpp:34-68](), [localscore/system.cpp:178-195](), [localscore/cmd.h:10-38]()

### Benchmark Metrics and Scoring

LocalScore evaluates hardware using a composite "LocalScore" value. This score is calculated as the geometric mean of three primary metrics: Prompt Tokens Per Second (TPS), Generation TPS, and the inverse of Time to First Token (TTFT) [localscore/README.md:32-34]().

The tool supports various execution modes to ensure reliability:
*   **Standard**: Single run for quick checks [localscore/cmd.cpp:27]().
*   **Extended**: 4 repetitions (`--extended`) [localscore/cmd.cpp:136-137]().
*   **Long**: 16 repetitions (`--long`) [localscore/cmd.cpp:138-139]().

The utility functions in `utils.h` provide the mathematical foundation for these calculations, including `utils::avg` for mean performance and `utils::stdev` for measuring variance across repetitions [localscore/utils.h:61-79]().

For detailed information on the scoring formula, statistical methods, and output formats (CSV, JSON, Markdown), see **[Benchmark Metrics and Scoring](#12.1)**.

Sources: [localscore/README.md:32-34](), [localscore/utils.h:61-79](), [localscore/cmd.cpp:136-144]()

### Hardware Detection and Result Submission

Before running tests, LocalScore performs deep inspection of the host system. It uses `cpuid` on x86_64 systems to identify CPU manufacturers and models [localscore/system.cpp:21-56]() and queries system-specific APIs (like `sysctlbyname` on macOS or `/proc/cpuinfo` on Linux) to determine core counts and architecture features [localscore/system.cpp:74-124]().

**Hardware Data Flow**
```mermaid
graph LR
    subgraph "Detection_Logic"
        CPUID["cpuid()_system.cpp"]
        SYS["sysinfo()_system.cpp"]
        GPU["get_gpu_info()_localscore.cpp"]
    end

    subgraph "Data_Structure"
        SI["SystemInfo_struct_system.h"]
    end

    subgraph "External_Integration"
        JS["jt::Json_json.h"]
        WEB["localscore.ai/api/results"]
    end

    CPUID --> SI
    SYS --> SI
    GPU --> SI
    SI --> JS
    JS -- "POST_request" --> WEB
```
Sources: [localscore/system.cpp:21-56](), [localscore/system.cpp:169-177](), [localscore/localscore.cpp:204-208]()

Users can choose to submit these results to the public database. The submission process includes a privacy-conscious sanitization step using `utils::sanitize_string` that ensures only non-personally identifiable information (CPU/GPU specs, RAM, and performance) is uploaded [localscore/localscore.cpp:176-186](), [localscore/README.md:149-157](), [localscore/utils.h:168-175]().

For details on GPU backend selection, power sampling, and the submission API, see **[Hardware Detection and Result Submission](#12.2)**.

### Execution Modes
LocalScore can be executed in several ways depending on the user's environment:
1.  **Standalone**: Running the `localscore` binary with a GGUF model path via `-m` or `--model` [localscore/README.md:61-62]().
2.  **Llamafile Integration**: Using the `--bench` flag on any llamafile (v0.9.2+) [localscore/README.md:71-83]().
3.  **Direct Build**: Building from source within the llamafile repository using the standard build instructions [localscore/README.md:45]().

The tool also provides visual feedback using ASCII art for scores and logos [localscore/ascii_digits.h:18-60]() and supports terminal colorization based on environment variables [localscore/utils.h:189-202]().

Sources: [localscore/README.md:47-107](), [localscore/localscore.cpp:130-132](), [localscore/cmd.cpp:70-155](), [localscore/ascii_digits.h:54-60]()

---

