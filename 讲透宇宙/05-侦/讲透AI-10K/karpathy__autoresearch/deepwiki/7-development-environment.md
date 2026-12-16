<!-- source: DeepWiki mcp.deepwiki.com · repo karpathy/autoresearch · page 7 Development Environment · fetched 2026-11-19 -->

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



The autoresearch development environment is designed for reproducibility and simplicity. It uses `uv` for dependency management, enforces Python 3.10+, and maintains a clear separation between tracked source code and generated artifacts. The environment ensures that all experiments run in identical conditions, making results comparable across machines and over time.

This page provides an overview of the development setup. For detailed dependency information, see [Python and Dependencies](#7.1). For file organization and version control patterns, see [Version Control and Artifacts](#7.2).

## Core Environment Components

The development environment consists of three key components that work together to ensure reproducible experiments:

**Component Overview**

```mermaid
graph TB
    subgraph "Source Control"
        Git["Git Repository<br/>(autoresearch/)"]
        Tracked["Tracked Files<br/>train.py, prepare.py<br/>pyproject.toml, program.md"]
        Ignored["Generated Files<br/>__pycache__/, .venv/<br/>results.tsv, dev/"]
    end
    
    subgraph "Package Management"
        PyProject["pyproject.toml"]
        UV["uv package manager"]
        Venv[".venv/<br/>Virtual Environment"]
        Deps["Dependencies<br/>torch, numpy, rustbpe..."]
    end
    
    subgraph "Runtime Artifacts"
        Cache["~/.cache/autoresearch/"]
        DataShards["data/<br/>6543 parquet shards"]
        Tokenizer["tokenizer/<br/>tokenizer.pkl, token_bytes.pt"]
    end
    
    Git --> Tracked
    Git --> Ignored
    PyProject --> UV
    UV --> Venv
    UV --> Deps
    Venv --> Deps
    
    Tracked -.->|"Defines"| PyProject
    UV -.->|"Reads"| PyProject
    
    Venv -.->|"Accesses"| Cache
    Cache --> DataShards
    Cache --> Tokenizer
```

**Sources**: [pyproject.toml:1-28](), [.gitignore:1-24]()

### Python Version and uv

The system requires **Python 3.10 or higher** ([pyproject.toml:6](), [uv.lock:3]()) and uses **`uv`** as the package manager. `uv` provides:
- Fast dependency resolution via `uv.lock` ([uv.lock:1-19]())
- Isolated virtual environments in `.venv/` ([.gitignore:10]())
- Custom PyPI index support for PyTorch CUDA 12.8 ([pyproject.toml:19-27]())
- Automatic environment activation via `uv run`

**Sources**: [pyproject.toml:6](), [uv.lock:3](), [.gitignore:10](), [pyproject.toml:19-27]()

## Dependency Management

The system maintains a minimal dependency set defined in [pyproject.toml:7-17](). Key dependency categories:

| Category | Packages | Used By |
|----------|----------|---------|
| **Computation** | `torch==2.9.1`, `numpy>=2.2.6`, `kernels>=0.11.7` | `train.py` training loop |
| **Data** | `pyarrow>=21.0.0`, `pandas>=2.3.3`, `requests>=2.32.0` | `prepare.py` data pipeline |
| **Tokenization** | `rustbpe>=0.1.0`, `tiktoken>=0.11.0` | `prepare.py` tokenizer training |
| **Analysis** | `matplotlib>=3.10.8` | `analysis.ipynb` visualization |

The critical dependency is **PyTorch 2.9.1 with CUDA 12.8**, installed via a custom index defined in [pyproject.toml:19-27](). This ensures GPU acceleration is available rather than CPU-only PyTorch. The `uv.lock` file ensures exact versions (e.g., `torch==2.9.1`) are pinned across all development environments ([uv.lock:72]()).

For complete dependency details, see [Python and Dependencies](#7.1).

**Sources**: [pyproject.toml:7-17](), [pyproject.toml:19-27](), [uv.lock:72]()

## File Organization

The system maintains three categories of files with distinct lifecycles:

**File Categories and Locations**

```mermaid
graph TB
    subgraph "Git Repository (autoresearch/)"
        TrackedFiles["Tracked Files"]
        TrainPy["train.py"]
        PreparePy["prepare.py"]
        PyProject["pyproject.toml"]
        ProgramMd["program.md"]
        
        GeneratedFiles["Generated (Ignored)"]
        Pycache["__pycache__/"]
        Venv[".venv/"]
        Dev["dev/"]
        ResultsTsv["results.tsv"]
        ClaudeMd["CLAUDE.md / AGENTS.md"]
    end
    
    subgraph "User Home (~/.cache/autoresearch/)"
        CacheDir["Cache Directory"]
        DataDir["data/<br/>6543 parquet shards"]
        TokenizerDir["tokenizer/<br/>tokenizer.pkl<br/>token_bytes.pt"]
    end
    
    TrackedFiles --> TrainPy
    TrackedFiles --> PreparePy
    TrackedFiles --> PyProject
    TrackedFiles --> ProgramMd
    
    GeneratedFiles --> Pycache
    GeneratedFiles --> Venv
    GeneratedFiles --> Dev
    GeneratedFiles --> ResultsTsv
    GeneratedFiles --> ClaudeMd
    
    CacheDir --> DataDir
    CacheDir --> TokenizerDir
    
    PreparePy -.->|"Creates once"| DataDir
    PreparePy -.->|"Creates once"| TokenizerDir
    TrainPy -.->|"Reads"| DataDir
    TrainPy -.->|"Reads"| TokenizerDir
```

**Sources**: [.gitignore:1-24]()

### Tracked vs. Generated Files

| Category | Files | Lifecycle |
|----------|-------|-----------|
| **Tracked** | `train.py`, `prepare.py`, `pyproject.toml`, `program.md` | Modified by human/agent, committed to Git |
| **Generated** | `__pycache__/`, `.venv/`, `dev/`, `results.tsv`, `CLAUDE.md` | Created during execution, ignored by Git ([.gitignore:1-24]()) |
| **Cached** | `~/.cache/autoresearch/data/`, `~/.cache/autoresearch/tokenizer/` | Created once by `prepare.py`, persists across branches |

The `.gitignore` patterns ([.gitignore:1-24]()) ensure that only source code and configuration are tracked, while build artifacts, agent session files like `CLAUDE.md` ([.gitignore:16]()), and experiment outputs like `results.tsv` ([.gitignore:23]()) are ignored. This prevents repository bloat and ensures clean Git history showing only intentional code changes.

For detailed version control patterns, see [Version Control and Artifacts](#7.2).

**Sources**: [.gitignore:1-24]()

## Setup Workflow

The complete environment setup follows a one-time initialization process, after which experiments can be run repeatedly:

**Initial Setup Sequence**

```mermaid
sequenceDiagram
    participant User
    participant uv
    participant Venv as ".venv/"
    participant prepare as "prepare.py"
    participant Cache as "~/.cache/autoresearch/"
    
    User->>uv: uv sync
    uv->>Venv: Create virtual environment
    uv->>Venv: Install dependencies from pyproject.toml
    Note over uv,Venv: torch, numpy, rustbpe, etc.
    
    User->>uv: uv run prepare.py
    uv->>Venv: Activate environment
    uv->>prepare: Execute
    prepare->>Cache: Download 6543 parquet shards
    prepare->>Cache: Train BPE tokenizer (vocab_size=8192)
    prepare->>Cache: Save tokenizer.pkl, token_bytes.pt
    prepare-->>User: Setup complete
    
    Note over User,Cache: Setup complete - ready for experiments
```

**Sources**: [pyproject.toml:1-28]()

**Commands**

| Command | Purpose | Frequency |
|---------|---------|-----------|
| `uv sync` | Install dependencies into `.venv/` | Once per clone (or after updating `pyproject.toml`) |
| `uv run prepare.py` | Download data, train tokenizer | Once per machine (or to reset cache) |
| `uv run train.py` | Execute training experiment | Each experiment (hundreds of times) |

After initial setup, the `.venv/` and `~/.cache/autoresearch/` directories persist. All subsequent experiments reuse these artifacts, ensuring consistent evaluation conditions. All commands automatically activate the virtual environment, so manual activation is not required.

**Sources**: [pyproject.toml:1-28]()

---

