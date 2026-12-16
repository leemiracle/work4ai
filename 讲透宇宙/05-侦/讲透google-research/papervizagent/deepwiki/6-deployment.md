<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/papervizagent · page 6 Deployment · fetched 2026-11-24 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [scripts/run_demo.sh](scripts/run_demo.sh)
- [scripts/run_main.sh](scripts/run_main.sh)

</details>



This page covers the two mechanisms for deploying and running PaperVizAgent: a **Docker container** for reproducible, portable deployment, and **shell scripts** (`run_demo.sh`, `run_main.sh`) for lightweight local use. Both ultimately run the same underlying application described in pages [4.1](#4.1) and [4.2](#4.2); deployment only concerns environment setup and process launch.

For information about configuring API keys and model settings consumed by the running application, see [Configuration](#1.2). For information about the CLI arguments accepted by `main.py`, see [CLI](#4.1). For the Streamlit interface, see [Interactive Demo](#4.2).

---

## Deployment Options

There are two ways to launch PaperVizAgent:

| Method | Entry Point | Port | Suitable For |
|---|---|---|---|
| Docker container | `Dockerfile` → `demo.py` | 8080 | Cloud / reproducible deployment |
| Shell script: demo | `scripts/run_demo.sh` | 8501 | Local interactive use |
| Shell script: CLI | `scripts/run_main.sh` | N/A | Local batch evaluation |

---

## Docker Deployment

The `Dockerfile` packages PaperVizAgent as a self-contained image running the Streamlit demo on port **8080**.

**Dockerfile: Build Steps**

```mermaid
flowchart TD
    BASE["FROM python:3.12-slim"]
    WORKDIR["WORKDIR /app\nENV PYTHONUNBUFFERED=1"]
    COPY_REQ["COPY requirements.txt ."]
    INSTALL["RUN pip install --no-cache-dir -r requirements.txt"]
    COPY_APP["COPY . ."]
    MKDIR["RUN mkdir -p data/PaperBananaBench/diagram\ndata/PaperBananaBench/plot\nchmod -R 777 data"]
    EXPOSE["EXPOSE 8080"]
    CMD["CMD streamlit run demo.py\n--server.port 8080\n--server.address 0.0.0.0"]

    BASE --> WORKDIR --> COPY_REQ --> INSTALL --> COPY_APP --> MKDIR --> EXPOSE --> CMD
```

Sources: [Dockerfile:1-22]()

### Build and Run

```bash
# Build the image
docker build -t papervizagent .

# Run the container, passing API keys as environment variables
docker run -p 8080:8080 \
  -e GOOGLE_API_KEY="..." \
  -e OPENAI_API_KEY="..." \
  -e ANTHROPIC_API_KEY="..." \
  papervizagent
```

The Streamlit interface is then available at `http://localhost:8080`.

### Data Directory Provisioning

The `Dockerfile` creates the dataset directory tree at image build time [Dockerfile:15]():

```
data/
└── PaperBananaBench/
    ├── diagram/
    └── plot/
```

This ensures the application starts without errors even when the PaperBananaBench dataset is not mounted. Agents that require dataset files (`RetrieverAgent`, `PlannerAgent`) will operate in a degraded mode without reference examples. To provide the full dataset, mount it at runtime:

```bash
docker run -p 8080:8080 \
  -v /path/to/PaperBananaBench:/app/data/PaperBananaBench \
  -e GOOGLE_API_KEY="..." \
  papervizagent
```

### Environment Variables in the Container

API keys are not baked into the image. They must be supplied at runtime via environment variables. The application reads them in `demo.py` and `utils/config.py`. See [Configuration](#1.2) for the full list of recognized variables.

---

## Shell Scripts

The `scripts/` directory provides two bash scripts that automate environment setup and process launch for local use. Both scripts share a common setup sequence before diverging at the final command.

**Shell Script Execution Flow**

```mermaid
flowchart TD
    subgraph "scripts/run_demo.sh"
        D1["Resolve PROJECT_ROOT\nfrom BASH_SOURCE"]
        D2["Check for .venv\n(create with uv venv if missing)"]
        D3["source .venv/bin/activate"]
        D4["uv pip install -r requirements.txt"]
        D5["mkdir -p data/PaperBananaBench/diagram\nmkdir -p data/PaperBananaBench/plot"]
        D6["Initialize empty ref.json files\nif missing"]
        D7["streamlit run demo.py\n--server.port 8501\n--server.address 0.0.0.0"]
        D1 --> D2 --> D3 --> D4 --> D5 --> D6 --> D7
    end

    subgraph "scripts/run_main.sh"
        M1["Check for .venv\n(create with uv venv if missing)"]
        M2["source .venv/bin/activate"]
        M3["uv pip install -r requirements.txt"]
        M4["mkdir -p data/PaperBananaBench/diagram\nmkdir -p data/PaperBananaBench/plot"]
        M5["Initialize empty ref.json files\nif missing"]
        M6["python main.py\n--exp_mode dev_full\n--split_name test-xs\n--task_name diagram\n--retrieval_setting auto\n--max_critic_rounds 1"]
        M1 --> M2 --> M3 --> M4 --> M5 --> M6
    end
```

Sources: [scripts/run_demo.sh:1-48](), [scripts/run_main.sh:1-43]()

### `run_demo.sh` — Interactive Demo

[scripts/run_demo.sh:1-48]()

Launches the Streamlit interface locally on port **8501**. Key behaviors:

- Resolves the project root relative to the script's own location, so it can be invoked from any working directory.
- Creates `.venv` using `uv` if absent.
- Idempotently installs `requirements.txt` on every run.
- Creates `data/PaperBananaBench/diagram/` and `data/PaperBananaBench/plot/` with empty `ref.json` stubs if those files do not exist, preventing startup errors in the retriever.

### `run_main.sh` — Batch CLI

[scripts/run_main.sh:1-43]()

Activates the environment and invokes `main.py` with a pre-configured set of arguments. The hardcoded defaults are:

| Argument | Value |
|---|---|
| `--exp_mode` | `dev_full` |
| `--split_name` | `test-xs` |
| `--task_name` | `diagram` |
| `--retrieval_setting` | `auto` |
| `--max_critic_rounds` | `1` |

These defaults are a starting point. Edit [scripts/run_main.sh:42]() to change the arguments before running. For the full argument reference, see [CLI](#4.1).

---

## Port Summary

| Deployment Method | Bound Address | Port |
|---|---|---|
| `Dockerfile` / `docker run` | `0.0.0.0` | **8080** |
| `scripts/run_demo.sh` | `0.0.0.0` | **8501** |
| `streamlit run demo.py` (manual) | Streamlit default | **8501** |
| `python main.py` | N/A (no HTTP server) | — |

---

## Deployment Entry-Point Map

The diagram below maps deployment mechanisms to the code they ultimately invoke.

```mermaid
flowchart LR
    subgraph "Deployment Mechanisms"
        DOCKER["Dockerfile\nCMD: streamlit run demo.py\nport 8080"]
        SH_DEMO["scripts/run_demo.sh\nstreamlit run demo.py\nport 8501"]
        SH_MAIN["scripts/run_main.sh\npython main.py"]
    end

    subgraph "Application Entry Points"
        DEMO_PY["demo.py\n(Streamlit UI)"]
        MAIN_PY["main.py\n(CLI)"]
    end

    subgraph "Core"
        EXPCFG["ExpConfig\nutils/config.py"]
        PROC["PaperVizProcessor\nutils/paperviz_processor.py"]
    end

    DOCKER --> DEMO_PY
    SH_DEMO --> DEMO_PY
    SH_MAIN --> MAIN_PY

    DEMO_PY --> EXPCFG
    MAIN_PY --> EXPCFG
    EXPCFG --> PROC
```

Sources: [Dockerfile:21-22](), [scripts/run_demo.sh:47-48](), [scripts/run_main.sh:42]()