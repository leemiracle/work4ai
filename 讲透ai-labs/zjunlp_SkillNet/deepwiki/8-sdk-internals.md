<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/SkillNet · page 8 SDK Internals · fetched 2026-11-19 -->

# SDK Internals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skillnet-ai/.gitignore](skillnet-ai/.gitignore)
- [skillnet-ai/LICENSE](skillnet-ai/LICENSE)
- [skillnet-ai/pyproject.toml](skillnet-ai/pyproject.toml)
- [skillnet-ai/src/skillnet_ai/__init__.py](skillnet-ai/src/skillnet_ai/__init__.py)
- [skillnet-ai/src/skillnet_ai/analyzer.py](skillnet-ai/src/skillnet_ai/analyzer.py)
- [skillnet-ai/src/skillnet_ai/client.py](skillnet-ai/src/skillnet_ai/client.py)

</details>



This page describes the internal structure of the `skillnet_ai` Python package for contributors and integrators who need to understand how the SDK is assembled, how responsibilities are divided, and how cross-cutting concerns like credentials and error handling are managed.

For documentation on the *public API surface* (method signatures, parameters, return types), see the Python SDK reference at [page 3](#3). For deep-dives into each sub-component, see pages [8.1](#8.1) through [8.5](#8.5).

---

## Package Layout

The installable package lives entirely under `skillnet-ai/src/skillnet_ai/`. The `src/` layout prevents the package from being accidentally importable from the project root without installation.

```
skillnet-ai/
├── pyproject.toml          ← build config, dependencies, entry points
└── src/
    └── skillnet_ai/
        ├── __init__.py     ← public re-exports
        ├── client.py       ← SkillNetClient (facade) + SkillNetError
        ├── searcher.py     ← SkillNetSearcher
        ├── downloader.py   ← SkillDownloader
        ├── creator.py      ← SkillCreator
        ├── evaluator.py    ← SkillEvaluator + EvaluatorConfig
        ├── analyzer.py     ← SkillRelationshipAnalyzer
        ├── models.py       ← SkillModel / MetaModel / SearchResponse (Pydantic)
        └── prompts.py      ← 7 LLM prompt template constants
```

Sources: [skillnet-ai/src/skillnet_ai/__init__.py:1-16](), [skillnet-ai/pyproject.toml:1-39]()

---

## Module Responsibilities

Each module has a single well-defined responsibility. The table below maps module to primary class and outbound dependency.

| Module | Primary Class | Outbound Calls |
|---|---|---|
| `client.py` | `SkillNetClient`, `SkillNetError` | All sub-components |
| `searcher.py` | `SkillNetSearcher` | SkillNet REST API |
| `downloader.py` | `SkillDownloader` | GitHub API + raw.githubusercontent.com |
| `creator.py` | `SkillCreator` | LLM API, GitHub API, local filesystem |
| `evaluator.py` | `SkillEvaluator`, `EvaluatorConfig` | LLM API, local filesystem |
| `analyzer.py` | `SkillRelationshipAnalyzer` | LLM API, local filesystem |
| `models.py` | `SkillModel`, `MetaModel`, `SearchResponse` | *(data only, no I/O)* |
| `prompts.py` | *(constants)* | *(data only, no I/O)* |

Sources: [skillnet-ai/src/skillnet_ai/__init__.py:1-16](), [skillnet-ai/src/skillnet_ai/client.py:1-10]()

---

## Facade Pattern: `SkillNetClient`

`SkillNetClient` in `client.py` is a pure facade. It holds no business logic of its own. Every public method instantiates the relevant sub-component, passes the credentials to it, delegates the call, and wraps any exception in a `SkillNetError`.

**Facade: SkillNetClient method-to-class delegation**

```mermaid
graph TD
    CLIENT["SkillNetClient\nclient.py"]

    SEARCH["search()\n→ SkillNetSearcher"]
    DOWNLOAD["download()\n→ SkillDownloader"]
    CREATE["create()\n→ SkillCreator"]
    EVALUATE["evaluate()\n→ EvaluatorConfig → SkillEvaluator"]
    ANALYZE["analyze()\n→ SkillRelationshipAnalyzer"]
    ERROR["SkillNetError\nwraps all sub-component exceptions"]

    CLIENT --> SEARCH
    CLIENT --> DOWNLOAD
    CLIENT --> CREATE
    CLIENT --> EVALUATE
    CLIENT --> ANALYZE
    CLIENT -.->|"raises on failure"| ERROR
```

Sources: [skillnet-ai/src/skillnet_ai/client.py:42-316]()

Each method follows the same internal pattern:

1. Guard check for required credentials (raises `SkillNetError` if missing)
2. Instantiate sub-component with `self.api_key`, `self.base_url`, `self.github_token`
3. Call the sub-component method
4. Wrap any `Exception` in `SkillNetError` using `raise ... from e`

See [skillnet-ai/src/skillnet_ai/client.py:68-83]() for the `search()` example, and [skillnet-ai/src/skillnet_ai/client.py:149-215]() for the more complex `create()` example.

---

## `SkillNetError`

`SkillNetError` is defined at [skillnet-ai/src/skillnet_ai/client.py:11-13]() as a bare subclass of `Exception`. It is the only exception type callers need to catch from any `SkillNetClient` method. All sub-component exceptions are re-raised as `SkillNetError` with the original exception chained via `from e`, preserving the full traceback.

---

## Credential Propagation

`SkillNetClient.__init__` resolves all three credential parameters at construction time and stores them as instance attributes. Sub-components are instantiated on each method call (not cached), and credentials are passed explicitly at that point.

**Credential resolution: constructor to sub-component**

```mermaid
flowchart LR
    subgraph "Constructor (client.py:22-39)"
        AK["api_key param\n→ os.getenv(API_KEY)"]
        BU["base_url param\n→ os.getenv(BASE_URL)"]
        GT["github_token param\n→ os.getenv(GITHUB_TOKEN)"]
    end

    subgraph "Instance attributes"
        SAK["self.api_key"]
        SBU["self.base_url"]
        SGT["self.github_token"]
    end

    subgraph "Sub-components (instantiated per call)"
        SEARCHER["SkillNetSearcher\n(no credentials needed)"]
        DOWNLOADER["SkillDownloader(api_token=)"]
        CREATOR["SkillCreator(api_key=, base_url=, model=)"]
        ECONFIG["EvaluatorConfig(api_key=, base_url=, github_token=)"]
        ANALYZER["SkillRelationshipAnalyzer(api_key=, base_url=, model=)"]
    end

    AK --> SAK
    BU --> SBU
    GT --> SGT

    SAK --> CREATOR
    SAK --> ECONFIG
    SAK --> ANALYZER
    SBU --> CREATOR
    SBU --> ECONFIG
    SBU --> ANALYZER
    SGT --> DOWNLOADER
    SGT --> ECONFIG
```

Sources: [skillnet-ai/src/skillnet_ai/client.py:22-39](), [skillnet-ai/src/skillnet_ai/client.py:68-316]()

`SkillNetSearcher` is the only sub-component that receives no credentials because it calls the public SkillNet REST API ([page 5](#5)). `SkillDownloader` accepts `api_token` for private GitHub repositories. `SkillCreator`, `SkillEvaluator`, and `SkillRelationshipAnalyzer` all require `api_key` to call the LLM provider; `SkillNetClient` guards these methods with an explicit check before instantiation (e.g. [skillnet-ai/src/skillnet_ai/client.py:149-151]()).

`base_url` defaults to `None` when not set. Sub-components handle the fallback to `https://api.openai.com/v1` independently. For `SkillRelationshipAnalyzer`, this fallback is explicit at [skillnet-ai/src/skillnet_ai/analyzer.py:28]().

---

## `__init__.py` Public Surface

[skillnet-ai/src/skillnet_ai/__init__.py:1-16]() re-exports the seven symbols that constitute the package's public API:

| Symbol | Source Module |
|---|---|
| `SkillNetClient` | `client.py` |
| `SkillCreator` | `creator.py` |
| `SkillDownloader` | `downloader.py` |
| `SkillEvaluator` | `evaluator.py` |
| `EvaluatorConfig` | `evaluator.py` |
| `SkillNetSearcher` | `searcher.py` |
| `SkillRelationshipAnalyzer` | `analyzer.py` |

`SkillNetError`, `SkillModel`, `MetaModel`, `SearchResponse`, and all prompt constants are *not* in `__all__`. They are importable directly from their modules but are considered internal.

---

## Package Entry Points

`pyproject.toml` registers one console script entry point:

```
[project.scripts]
skillnet = "skillnet_ai.cli:app"
```

Source: [skillnet-ai/pyproject.toml:35-36]()

This maps the `skillnet` command to the `app` object in `skillnet_ai.cli`, which is a `typer.Typer` instance. The CLI delegates all operations to `SkillNetClient` — it adds no logic of its own (see [page 4](#4) for CLI details).

---

## Build Configuration

| Property | Value |
|---|---|
| Package name | `skillnet-ai` |
| Version | `0.0.9` |
| Python requirement | `>=3.9` |
| Build backend | `setuptools.build_meta` |
| Package discovery root | `src/` |
| License | MIT |

Key runtime dependencies declared in `pyproject.toml`:

| Dependency | Role |
|---|---|
| `requests==2.32.5` | HTTP calls to SkillNet REST API (searcher) and GitHub API (downloader) |
| `openai==1.109.1` | LLM client for creator, evaluator, analyzer |
| `pydantic==2.12.5` | Response model validation in models.py |
| `tqdm==4.67.1` | Progress bars in downloader |
| `typer==0.21.1` | CLI framework |
| `rich==13.9.4` | CLI output formatting |
| `PyPDF2==3.0.1` | PDF extraction in creator |
| `python-docx==1.2.0` | DOCX extraction in creator |
| `python-pptx==1.0.2` | PPTX extraction in creator |
| `pycryptodome==3.23.0` | Cryptographic support (PyPDF2 dependency) |

Sources: [skillnet-ai/pyproject.toml:1-39]()

---

## Sub-component Instantiation Lifecycle

Sub-components are **not** stored on the `SkillNetClient` instance. A new object is created on each method call. This means:

- There is no connection pooling at the `SkillNetClient` level.
- `SkillNetSearcher` creates a `requests.Session` internally on each `search()` call.
- The `openai.OpenAI` client inside `SkillRelationshipAnalyzer`, `SkillCreator`, and `SkillEvaluator` is also created fresh per call.

This keeps `SkillNetClient` stateless beyond its three credential attributes, which simplifies testing and makes the facade safe to use across threads without sharing state between concurrent calls.

For the detailed internals of each sub-component, see:

- [SkillCreator](#8.1) — four `create_from_*` methods, `_GitHubFetcher`, `_PythonCodeAnalyzer`, `_OfficeReader`
- [SkillEvaluator](#8.2) — `ScriptRunner`, `SkillLoader`, `evaluate_batch` with `ThreadPoolExecutor`
- [SkillRelationshipAnalyzer](#8.3) — directory scan, SKILL.md parsing, edge validation
- [SkillDownloader and SkillNetSearcher](#8.4) — GitHub Trees API, Pydantic response validation
- [Prompt Templates](#8.5) — all seven constants in `prompts.py`

---

