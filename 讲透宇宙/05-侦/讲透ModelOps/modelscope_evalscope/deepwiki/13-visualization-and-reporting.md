<!-- source: DeepWiki mcp.deepwiki.com · repo modelscope/evalscope · page 13 Visualization and Reporting · fetched 2026-11-28 -->

# Visualization and Reporting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/user_guides/service.md](docs/en/user_guides/service.md)
- [docs/zh/user_guides/service.md](docs/zh/user_guides/service.md)
- [evalscope/report/generator.py](evalscope/report/generator.py)
- [evalscope/report/renderer.py](evalscope/report/renderer.py)
- [evalscope/report/template/partials/footer.html](evalscope/report/template/partials/footer.html)
- [evalscope/report/template/partials/header_eval.html](evalscope/report/template/partials/header_eval.html)
- [evalscope/report/template/partials/header_perf.html](evalscope/report/template/partials/header_perf.html)
- [evalscope/service/app.py](evalscope/service/app.py)
- [evalscope/service/blueprints/eval.py](evalscope/service/blueprints/eval.py)
- [evalscope/service/blueprints/perf.py](evalscope/service/blueprints/perf.py)
- [evalscope/service/utils/log.py](evalscope/service/utils/log.py)
- [evalscope/service/utils/process.py](evalscope/service/utils/process.py)
- [tests/cli/test_collection.py](tests/cli/test_collection.py)

</details>



This document covers EvalScope's visualization and reporting capabilities, including structured report generation, interactive web dashboards (the `evalscope service`), and specialized visualization outputs. The system transforms raw evaluation results into human-readable reports and provides both programmatic and interactive ways to analyze model performance.

For details on the web-based interface, see [Web Dashboard and Service API](#13.1). For details on the report data model and aggregation logic, see [Report Generation](#13.2).

## System Overview

The visualization system acts as the final stage of the evaluation pipeline, processing outputs from the core evaluation engine into structured formats. The `evalscope service` orchestrates these components via a Flask backend.

### Natural Language to Code Entity Mapping

The following diagram bridges high-level reporting concepts to the specific code entities responsible for their execution, showing how requests flow from the API to the underlying report generation logic.

```mermaid
graph TD
    subgraph "Request Handling Space"
        API["REST API Endpoints"]
        BP_EVAL["bp_eval (Blueprint)"]
        BP_PERF["bp_perf (Blueprint)"]
        BP_REPORTS["bp_reports (Blueprint)"]
    end

    subgraph "Logic & Execution Space"
        SubProc["run_in_subprocess"]
        EvalWrap["run_eval_wrapper"]
        PerfWrap["run_perf_wrapper"]
        RepGen["ReportGenerator"]
    end

    subgraph "Data & Output Space"
        ReportModel["Report (BaseModel)"]
        HTMLRen["gen_html_report_file"]
        LogUtil["get_log_content"]
    end

    API --> BP_EVAL
    API --> BP_PERF
    API --> BP_REPORTS
    BP_EVAL -->|invokes| SubProc
    BP_PERF -->|invokes| SubProc
    SubProc -->|calls| EvalWrap
    SubProc -->|calls| PerfWrap
    EvalWrap -->|produces| ReportModel
    RepGen -->|builds| ReportModel
    ReportModel -->|rendered by| HTMLRen
    LogUtil -->|reads| API
    
    Sources: [evalscope/service/blueprints/eval.py:145-169](), [evalscope/service/blueprints/perf.py:58-109](), [evalscope/service/utils/process.py:98-167](), [evalscope/service/app.py:47-49]()
```

## Report Generation System

EvalScope uses a centralized report generation system that converts evaluation results into structured formats. The `ReportGenerator` class serves as the main entry point for creating reports from evaluation scores. It supports generating reports for standard datasets and complex `DataCollection` indices.

The report generation follows a hierarchical structure where evaluation results are organized by metrics, categories, and subsets. Each `DataAdapter` can customize its report generation through the `generate_report()` method, which maps raw scores to the `Metric` and `Category` models.

Sources: [evalscope/report/generator.py:13-131](), [evalscope/report/report.py:66-172](), [evalscope/report/generator.py:16-31]()

## Core Report Data Models

Reports in EvalScope follow a structured data model defined in `evalscope/report/report.py` that organizes evaluation results hierarchically using Pydantic `BaseModel`.

| Level | Class | Role |
| :--- | :--- | :--- |
| **Report** | `Report` | Root object containing model name, dataset metadata, and metrics. [evalscope/report/report.py:139-150]() |
| **Metric** | `Metric` | Groups categories by a specific metric name (e.g., "AverageAccuracy"). [evalscope/report/report.py:109-114]() |
| **Category** | `Category` | Groups subsets by capability or domain. [evalscope/report/report.py:81-86]() |
| **Subset** | `Subset` | The leaf node containing the raw score and sample count. [evalscope/report/report.py:66-70]() |

### Score Aggregation Logic
- **Micro-average**: `Category` and `Metric` compute scores weighted by sample count using `micro_mean`. [evalscope/report/report.py:104](), [evalscope/report/report.py:122]()
- **Macro-average**: Unweighted average across groups using `macro_mean`. [evalscope/report/report.py:105](), [evalscope/report/report.py:123]()

Sources: [evalscope/report/report.py:66-124](), [evalscope/report/generator.py:112-121]()

## Web Dashboard and Service API

EvalScope provides a modern web-based visualization tool launched via `evalscope service`. The backend is a Flask application defined in `evalscope/service/app.py` that serves a React SPA from the `web/dist` directory.

### REST Service API
The service provides several RESTful endpoints for task management and data retrieval:
- `POST /api/v1/eval/invoke`: Starts an evaluation task in a spawned subprocess. [evalscope/service/blueprints/eval.py:171-185]()
- `POST /api/v1/perf/invoke`: Starts a performance benchmark. [evalscope/service/blueprints/perf.py:58-109]()
- `GET /api/v1/eval/progress`: Polls real-time task progress from `progress.json`. [evalscope/service/blueprints/eval.py:228-249]()
- `GET /api/v1/eval/log`: Streams log content with pagination using `get_log_content`. [evalscope/service/blueprints/eval.py:209-226]()
- `GET /api/v1/reports/list`: Provides filterable, paginated report listings. [evalscope/service/app.py:102]()

Sources: [evalscope/service/app.py:16-110](), [evalscope/service/utils/log.py:36-90](), [docs/en/user_guides/service.md:64-190]()

## Static HTML Reports

For offline viewing, EvalScope generates self-contained interactive HTML reports using Jinja2 templates and Plotly for visualization.

```mermaid
graph LR
    subgraph "Template Components"
        H_EVAL["header_eval.html"]
        H_PERF["header_perf.html"]
        FOOT["footer.html"]
    end

    subgraph "Rendering Logic"
        REN["renderer.py"]
        PLOT["visualization.py"]
    end

    REN -->|includes| H_EVAL
    REN -->|includes| H_PERF
    REN -->|includes| FOOT
    PLOT -->|generates| PLOTLY["Plotly Charts"]
    PLOTLY -->|inlined into| REN
    REN -->|output| HTML["report.html"]

    Sources: [evalscope/report/renderer.py:170-195](), [evalscope/report/template/partials/header_eval.html:1-33](), [evalscope/report/template/partials/footer.html:1-8]()
```

The `gen_html_report_file` function in `evalscope/report/renderer.py` handles the creation of these files, including inlined CSS and interactive charts (bar charts, sunburst charts) rendered via the Plotly CDN.

Sources: [evalscope/report/renderer.py:113-162](), [evalscope/report/renderer.py:170-195](), [evalscope/report/template/partials/header_eval.html:1-33]()

## Performance and Stress Test Reporting

Performance results are analyzed differently than capability benchmarks. The system uses specialized analyzers to process metrics and generate tabular summaries.

- **LLMResultAnalyzer**: For text generation models, tracking TTFT (Time to First Token), TPOT (Time Per Output Token), RPS, and TPS. [evalscope/service/blueprints/perf.py:8](), [evalscope/service/blueprints/perf.py:45-48]()
- **EmbeddingResultAnalyzer**: For embedding/rerank models, tracking Latency, P99, and Input TPS. [evalscope/service/blueprints/perf.py:8](), [evalscope/service/blueprints/perf.py:42-43]()

The `_build_perf_table` function formats these metrics into Markdown tables for the dashboard using Chinese headers for localized reporting.

Sources: [evalscope/service/blueprints/perf.py:31-52](), [evalscope/service/blueprints/perf.py:130-151]()

---

### Child Pages
- [Web Dashboard and Service API](#13.1) — Detailed guide on the Flask-based service, React dashboard, and REST endpoints.
- [Report Generation](#13.2) — Technical deep-dive into the Report data model, Metric/Category/Subset hierarchy, and aggregation algorithms.

---

