<!-- source: DeepWiki mcp.deepwiki.com · repo evidentlyai/evidently · page 7 Command Line Interface · fetched 2026-11-28 -->

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/evidently/cli/__init__.py](src/evidently/cli/__init__.py)
- [src/evidently/cli/legacy_ui.py](src/evidently/cli/legacy_ui.py)
- [src/evidently/cli/main.py](src/evidently/cli/main.py)
- [src/evidently/cli/report.py](src/evidently/cli/report.py)
- [src/evidently/cli/ui.py](src/evidently/cli/ui.py)
- [src/evidently/cli/utils.py](src/evidently/cli/utils.py)
- [src/evidently/core/_utils.py](src/evidently/core/_utils.py)
- [src/evidently/legacy/calculations/utils.py](src/evidently/legacy/calculations/utils.py)
- [src/evidently/legacy/metrics/data_quality/dataset_correlations_metric.py](src/evidently/legacy/metrics/data_quality/dataset_correlations_metric.py)
- [src/evidently/legacy/metrics/recsys/precision_recall_k.py](src/evidently/legacy/metrics/recsys/precision_recall_k.py)
- [src/evidently/legacy/metrics/regression_performance/error_normality.py](src/evidently/legacy/metrics/regression_performance/error_normality.py)
- [src/evidently/tests/descriptors.py](src/evidently/tests/descriptors.py)
- [tests/cli/__init__.py](tests/cli/__init__.py)
- [tests/cli/test_ui.py](tests/cli/test_ui.py)
- [tests/future/descriptors/test_conditions.py](tests/future/descriptors/test_conditions.py)
- [tests/ui/__init__.py](tests/ui/__init__.py)
- [tests/ui/test_demo_project.py](tests/ui/test_demo_project.py)

</details>



The Command Line Interface (CLI) provides technical users with direct access to Evidently's core functionality, including report generation, monitoring UI management, and workspace operations. Built on the `typer` framework, the CLI serves as a bridge between the terminal environment and the underlying Python evaluation engine.

## CLI Architecture and Entry Points

The CLI entry point is defined in `src/evidently/cli/__init__.py`, which aggregates commands from specialized modules. The application is initialized as a `Typer` instance in `src/evidently/cli/main.py`.

```mermaid
graph TD
    subgraph "CLI Command Registry [src/evidently/cli/main.py]"
        Main["app = Typer()"]
    end

    subgraph "Command Implementations"
        UI["ui() [cli/ui.py]"]
        Report["run_report() [cli/report.py]"]
        Demo["generate_demo_project() [cli/demo_project.py]"]
        Migrate["migrate() [cli/migrate.py]"]
    end

    Main -->|"@app.command('ui')"| UI
    Main -->|"@app.command('report')"| Report
    Main -->|"@app.command('demo_project')"| Demo
    Main -->|"@app.command('migrate')"| Migrate

    subgraph "Execution Context"
        UI -->|"invokes"| RunUI["evidently.ui.service.app.run()"]
        Report -->|"invokes"| ReportRun["evidently.Report.run()"]
    end
```

Sources: [src/evidently/cli/__init__.py:4-10](), [src/evidently/cli/main.py:3-16]()

## UI Service Management

The `evidently ui` command launches the monitoring service. It supports both local workspace management and background initialization of demo projects.

### Command Options
| Option | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `--host` | `str` | `127.0.0.1` | Service host address |
| `--port` | `int` | `8000` | Service port |
| `--workspace` | `str` | `workspace` | Path to the local workspace directory |
| `--demo-projects` | `str` | `""` | Comma-separated list of demo projects to initialize |
| `--secret` | `str` | `None` | Secret key for authenticated write operations |
| `--conf-path` | `str` | `None` | Path to a configuration file |

### Demo Project Initialization
When `--demo-projects` is provided, the CLI spawns a daemon thread `_create_demo_projects_task` that polls the service's `/api/version` endpoint. Once the server is healthy, it uses `RemoteWorkspace` to inject demo snapshots.

```mermaid
sequenceDiagram
    participant CLI as cli.ui.ui()
    participant Thread as _create_demo_projects_task
    participant Server as UI Service (Litestar)
    participant WS as RemoteWorkspace

    CLI->>Server: Start Service (run)
    CLI->>Thread: Start Daemon Thread
    loop Polling
        Thread->>Server: GET /api/version
    end
    Server-->>Thread: 200 OK
    Thread->>WS: init(base_url, secret)
    Thread->>WS: list_projects()
    alt Project Missing
        Thread->>WS: demo_project.create(ws)
    end
```
Sources: [src/evidently/cli/ui.py:40-85](), [src/evidently/cli/ui.py:88-133]()

## Report Generation via CLI

The `evidently report` command allows users to execute `Report` objects using configuration files (JSON or Python) without writing a full script.

### Data Flow and Configuration
The CLI uses `load_config` to resolve a `ReportConfig` object, which inherits from `evidently.cli.utils._Config`. This config defines the metrics, descriptors, and metadata for the run.

```mermaid
graph LR
    subgraph "Input Resolution [src/evidently/cli/utils.py]"
        URI["_URI Class"]
        URI -->|"load_dataset()"| DS["Dataset"]
        URI -->|"upload_snapshot()"| Target["Local File / Remote WS"]
    end

    subgraph "Report Lifecycle [src/evidently/cli/report.py]"
        Config["ReportConfig"] -->|"to_report()"| R["Report Object"]
        DS -->|"run(input, reference)"| R
        R -->|"produces"| S["Snapshot"]
    end

    S --> Target
```

### CLI Arguments for Reports
- `config_path`: Path to a JSON or `.py` file defining the `ReportConfig`.
- `input`: URI for the current dataset (local path, `http://`, or `cloud://`).
- `output`: URI for the resulting snapshot.
- `--reference-path`: Optional URI for the reference dataset.
- `--test-summary`: If enabled, prints a colored summary of test results to the terminal using `TestStatus` levels.

Sources: [src/evidently/cli/report.py:26-48](), [src/evidently/cli/report.py:79-97](), [src/evidently/cli/utils.py:22-86]()

## Configuration Loading Logic

The CLI supports flexible configuration via the `load_config` utility in `src/evidently/cli/utils.py`. It can load Pydantic-based configurations from:
1.  **JSON Files**: Standard `BaseModel.parse_obj` logic.
2.  **Python Modules**: Uses `importlib.util.spec_from_file_location` to dynamically load a script and extract an object matching the expected type (e.g., `ReportConfig`).

If a colon `:` is present in the path (e.g., `config.py:my_config`), the CLI specifically extracts that attribute from the module.

Sources: [src/evidently/cli/utils.py:102-137]()

## Terminal Feedback and Status

For commands that involve testing (like `report --test-summary`), the CLI provides visual feedback using `typer.secho` based on the `TestStatus` enum:

| Status | Color | Impact |
| :--- | :--- | :--- |
| `SUCCESS` | Green | No action |
| `WARNING` | Yellow | Terminal warning |
| `FAIL` / `ERROR` | Red | CLI exits with `code=1` |
| `SKIPPED` | White | Informational |

Sources: [src/evidently/cli/report.py:106-126]()

---

