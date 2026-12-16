<!-- source: DeepWiki mcp.deepwiki.com · repo JustVugg/colibri · page 2 CLI and User Interface · fetched 2026-11-19 -->

# CLI and User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [c/autotune.py](c/autotune.py)
- [c/coli](c/coli)
- [c/tests/test_autotune.py](c/tests/test_autotune.py)
- [docs/SETTINGS.md](docs/SETTINGS.md)
- [docs/quickstart.md](docs/quickstart.md)

</details>



The `coli` utility is the primary Python-based entry point for interacting with the **colibrì** engine. It provides a unified command-line interface for model execution, conversion, diagnostics, and build management. The CLI treats VRAM, RAM, and storage as one managed memory hierarchy [README.md:32-37](), abstracting the complexities of the underlying C engines (`colibri.c`, `inkling.c`, `kimi_k3.c`, `olmoe.c`, `deepseek_v4.c`) while providing a rich Terminal User Interface (TUI) and a React-based web dashboard.

## CLI Subcommands

The `coli` script uses a subcommand architecture to handle different stages of the model lifecycle. It automatically detects the appropriate engine binary based on the model architecture found in `config.json` [c/coli:140-155]().

| Command | Purpose |
| :--- | :--- |
| `chat` | Launches an interactive REPL session with persistent model loading [c/coli:6](). |
| `serve` | Starts the OpenAI-compatible HTTP API server (`openai_server.py`) [c/coli:7](). |
| `run` | Executes a single one-shot generation for a provided prompt [c/coli:8](). |
| `info` | Displays system status, RAM availability, and model configuration [c/coli:9](). |
| `plan` | Shows the computed Disk / RAM / VRAM resource placement plan [c/coli:10](). |
| `doctor` | Runs installation and execution-plan health diagnostics [c/coli:12](). |
| `tune` | Measures and saves the fastest quality-preserving execution profile for the machine [c/coli:25](). |
| `bench` | Executes quality benchmarks like MMLU or HellaSwag [c/coli:13](). |
| `convert` | Orchestrates the FP8 to INT4 streaming conversion pipeline [c/coli:14](). |

Sources: [c/coli:6-15](), [c/coli:140-155](), [docs/SETTINGS.md:19-30]()

## User Interface and Rendering

The interface is designed for high-readability streaming on consumer hardware. It includes a custom TUI, a web-based dashboard, and a native desktop shell.

### Terminal UI and MDStream
The CLI features a custom markdown-aware state machine to render model responses in real-time.
*   **Sprite Art:** Displays a pixel-art colibrì banner using ANSI colors [c/coli:110-138]().
*   **MDStream Renderer:** Handles real-time formatting of markdown elements like code fences, bold text, and headers to ensure the terminal remains readable during 744B model streaming.
*   **Subprocess Protocol:** Python communicates with the C engine using `READY` and `END` byte sequences (`\x01\x01READY\x01\x01\n`) to synchronize the UI state with the inference loop [c/coli:94-95]().

### Web Dashboard and Desktop App
Running `coli serve` or `coli web` launches a React-based dashboard that provides visual telemetry.
*   **Brain Canvas:** A live visualization of all 19,456 experts, showing storage tiers and routing heat [README.md:57-61]().
*   **Expert Atlas:** A 3-D galaxy view of expert topic affinities (e.g., poetry, law, SQL) [README.md:64-68]().
*   **Hardware Panel:** Real-time monitoring of VRAM/RAM/Disk tiers and token metrics [README.md:50-54]().
*   **Tauri Shell:** The web UI is also packaged as a native desktop application using Tauri v2.

## System Integration

The CLI bridges high-level user intent to low-level engine execution and hardware orchestration.

**Figure 1: Command Execution and Engine Selection**
```mermaid
graph TD
    "User_Input" --> "coli_Python"
    "coli_Python"["c/coli"] --> "Subcommand_Logic"
    
    "Subcommand_Logic" -- "chat/run/serve" --> "Resource_Planner"
    "Resource_Planner" --> "resource_plan_py"["resource_plan.py"]
    "resource_plan_py" --> "Env_Vars"
    
    "Env_Vars" --> "Engine_Launcher"
    "Engine_Launcher" -- "GLM-5.2" --> "colibri_C"["colibri.c"]
    "Engine_Launcher" -- "Inkling" --> "inkling_C"["inkling.c"]
    "Engine_Launcher" -- "Kimi_K3" --> "kimi_k3_C"["kimi_k3.c"]
    "Engine_Launcher" -- "DeepSeek_V4" --> "deepseek_v4_C"["deepseek_v4.c"]
    
    "colibri_C" --> "READY_END_Protocol"
    "READY_END_Protocol"["READY/END sentinels"] --> "MDStream_Renderer"
```
Sources: [c/coli:140-155](), [c/coli:94-95](), [README.md:21-23]()

**Figure 2: User Interface to Engine Mapping**
```mermaid
graph LR
    subgraph "Frontend_Space"
        "Web_Dashboard" -- "HTTP/JSON" --> "openai_server_py"["openai_server.py"]
        "coli_chat"["coli chat"] -- "Subprocess_Pipe" --> "C_Engine"
    end
    
    subgraph "Logic_Entities"
        "openai_server_py" -- "GenerationScheduler" --> "C_Engine"
        "C_Engine"["colibri.c / main"] -- "STAT_Lines" --> "Telemetry"
    end
    
    subgraph "Hardware_Tiers"
        "Telemetry" --> "VRAM_Resident"
        "Telemetry" --> "RAM_Cache"
        "Telemetry" --> "Disk_Stream"
    end
```
Sources: [c/coli:6-8](), [docs/SETTINGS.md:91-93](), [README.md:32-37]()

## Execution Tuning
The `coli tune` command uses `autotune.py` to measure and save optimal execution parameters. It performs a coordinate-descent sweep of scheduling knobs like `OMP_NUM_THREADS`, `COLI_NUMA`, and `COLI_CUDA_PIPE` [c/autotune.py:31-34](). This generates a machine-specific fingerprint to ensure that the profile matches the hardware and model architecture [c/autotune.py:47-48]().

Sources: [c/autotune.py:31-34](), [c/autotune.py:47-48]()

## Child Pages

For detailed technical specifications, refer to the following sub-pages:

*   **[coli Command Reference](#2.1)**: Detailed documentation of all subcommands, flags, and environment variables (e.g., `COLI_MODEL`, `THINK`, `RAM_GB`, `AUTOPIN`) [docs/SETTINGS.md:32-50]().
*   **[Terminal UI Internals](#2.2)**: Deep dive into the `MDStream` renderer, the `User Box` multi-line input handler, and the `READY/END` sentinel protocol [c/coli:94-95]().
*   **[Operational Scripts](#2.3)**: Documentation for `run.sh`, `supervisor.sh`, and `warmup.ps1` used for automation and stability.
*   **[Web Dashboard and Desktop App](#2.4)**: Details on the React frontend, the Expert Brain/Atlas visualizations, and the Tauri native wrapper [README.md:50-68]().

Sources: [c/coli:1-26](), [docs/SETTINGS.md:9-31]()

---

