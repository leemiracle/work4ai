<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/SkillNet · page 3 Python SDK · fetched 2026-11-19 -->

# Python SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skillnet-ai/README.md](skillnet-ai/README.md)
- [skillnet-ai/src/skillnet_ai/__init__.py](skillnet-ai/src/skillnet_ai/__init__.py)
- [skillnet-ai/src/skillnet_ai/analyzer.py](skillnet-ai/src/skillnet_ai/analyzer.py)
- [skillnet-ai/src/skillnet_ai/client.py](skillnet-ai/src/skillnet_ai/client.py)

</details>



This page documents the `skillnet_ai` Python package — specifically the `SkillNetClient` class, its constructor parameters, the five methods it exposes, and the `SkillNetError` exception. It is the reference landing page for SDK usage.

- For CLI usage of the same operations, see [CLI Reference](#4).
- For REST API details, see [REST API Reference](#5).
- For credential setup (`API_KEY`, `BASE_URL`, `GITHUB_TOKEN`), see [Configuration](#2.2).
- For deep internals of each sub-component, see [SDK Internals](#8).

---

## Package Layout

The public surface of the `skillnet_ai` package is defined in [skillnet-ai/src/skillnet_ai/__init__.py:1-22]().

| Exported name | File | Role |
|---|---|---|
| `SkillNetClient` | `client.py` | Facade — the primary entry point |
| `SkillNetError` | `client.py` | Custom exception raised by the client |
| `SkillNetSearcher` | `searcher.py` | HTTP search against the REST API |
| `SkillDownloader` | `downloader.py` | GitHub subdirectory fetch |
| `SkillCreator` | `creator.py` | LLM-driven skill generation |
| `SkillEvaluator` | `evaluator.py` | LLM-driven quality scoring |
| `EvaluatorConfig` | `evaluator.py` | Configuration dataclass for the evaluator |
| `SkillRelationshipAnalyzer` | `analyzer.py` | LLM-driven relationship graph discovery |

Most users interact exclusively with `SkillNetClient`. The sub-components are exported for advanced use but are not required for typical workflows.

Sources: [skillnet-ai/src/skillnet_ai/__init__.py:1-22]()

---

## `SkillNetClient`

`SkillNetClient` is defined in [skillnet-ai/src/skillnet_ai/client.py:15-316](). It is a pure facade — every method instantiates the appropriate sub-component and delegates the call to it.

### Constructor

```python
from skillnet_ai import SkillNetClient

client = SkillNetClient(
    api_key="sk-...",        # Required for create / evaluate / analyze
    base_url="https://...",  # Optional: custom LLM endpoint
    github_token="ghp_..."   # Optional: private repos / higher rate limits
)
```

All three parameters are optional at construction time. When omitted, the client reads from environment variables.

| Parameter | Env var fallback | Required for |
|---|---|---|
| `api_key` | `API_KEY` | `create()`, `evaluate()`, `analyze()` |
| `base_url` | `BASE_URL` | Custom LLM endpoint (defaults to `https://api.openai.com/v1`) |
| `github_token` | `GITHUB_TOKEN` | Private repos; higher GitHub API rate limits |

For `search()` and `download()` against public repositories, all three can be omitted entirely.

Sources: [skillnet-ai/src/skillnet_ai/client.py:22-39]()

---

## Method Overview

**Diagram: `SkillNetClient` method-to-component delegation**

```mermaid
graph TD
    CLIENT["SkillNetClient\nclient.py"]

    SEARCH["search()\nq, mode, category,\nlimit, page, min_stars,\nsort_by, threshold"]
    DOWNLOAD["download()\nurl, target_dir, token"]
    CREATE["create()\ninput_type, trajectory_content,\ngithub_url, office_file,\nprompt, output_dir,\nmodel, max_files"]
    EVALUATE["evaluate()\ntarget, name, category,\ndescription, model,\nmax_workers, cache_dir"]
    ANALYZE["analyze()\nskills_dir, save_to_file, model"]

    SEARCHER["SkillNetSearcher\nsearcher.py"]
    DOWNLOADER["SkillDownloader\ndownloader.py"]
    CREATOR["SkillCreator\ncreator.py"]
    EVALCONFIG["EvaluatorConfig\nevaluator.py"]
    EVALUATOR["SkillEvaluator\nevaluator.py"]
    ANALYZER["SkillRelationshipAnalyzer\nanalyzer.py"]

    CLIENT --> SEARCH
    CLIENT --> DOWNLOAD
    CLIENT --> CREATE
    CLIENT --> EVALUATE
    CLIENT --> ANALYZE

    SEARCH -->|"delegates to"| SEARCHER
    DOWNLOAD -->|"delegates to"| DOWNLOADER
    CREATE -->|"delegates to"| CREATOR
    EVALUATE -->|"constructs"| EVALCONFIG
    EVALCONFIG -->|"passed to"| EVALUATOR
    ANALYZE -->|"delegates to"| ANALYZER
```

Sources: [skillnet-ai/src/skillnet_ai/client.py:42-316]()

---

## Credential and Access Matrix

**Diagram: which methods require credentials**

```mermaid
graph LR
    subgraph "No Credentials Required"
        S["search()"]
        D["download()\npublic repos"]
    end

    subgraph "Requires API_KEY"
        C["create()"]
        E["evaluate()"]
        A["analyze()"]
    end

    AK["api_key / API_KEY"]
    BU["base_url / BASE_URL\n(optional override)"]
    GT["github_token / GITHUB_TOKEN\n(optional)"]

    AK --> C
    AK --> E
    AK --> A
    BU -.->|"overrides LLM endpoint"| C
    BU -.->|"overrides LLM endpoint"| E
    BU -.->|"overrides LLM endpoint"| A
    GT -.->|"enables private repos"| D
    GT -.->|"enables private repos"| C
```

Sources: [skillnet-ai/src/skillnet_ai/client.py:149-151](), [skillnet-ai/src/skillnet_ai/client.py:241-243](), [skillnet-ai/src/skillnet_ai/client.py:300-302]()

---

## Methods

### `search()`

Searches the SkillNet registry. No credentials required.

| Parameter | Type | Default | Notes |
|---|---|---|---|
| `q` | `str` | required | Keyword string or natural language query |
| `mode` | `str` | `"keyword"` | `"keyword"` or `"vector"` |
| `category` | `str` | `None` | Filter by category |
| `limit` | `int` | `20` | Max results per page |
| `page` | `int` | `1` | Keyword mode only |
| `min_stars` | `int` | `0` | Keyword mode only |
| `sort_by` | `str` | `"stars"` | `"stars"` or `"recent"`; keyword mode only |
| `threshold` | `float` | `0.8` | Similarity cutoff 0.0–1.0; vector mode only |

**Returns:** `List[SkillModel]` — each item is a Pydantic model from `models.py` with fields such as `skill_name`, `stars`, and `skill_url`.

Full parameter documentation: [search()](#3.1).

Sources: [skillnet-ai/src/skillnet_ai/client.py:42-83]()

---

### `download()`

Downloads a skill package from a GitHub URL to the local filesystem.

| Parameter | Type | Default | Notes |
|---|---|---|---|
| `url` | `str` | required | Full GitHub URL to a skill subdirectory |
| `target_dir` | `str` | `"."` | Local directory to install into |
| `token` | `str` | `None` | Overrides the instance-level `github_token` |

**Returns:** `str` — absolute path to the installed skill folder.

Full documentation: [download()](#3.2).

Sources: [skillnet-ai/src/skillnet_ai/client.py:85-115]()

---

### `create()`

Generates a skill package from one of four source types. Requires `API_KEY`.

| Parameter | Type | Default | Notes |
|---|---|---|---|
| `input_type` | `str` | `"auto"` | `"auto"`, `"github"`, `"trajectory"`, `"office"`, `"prompt"` |
| `trajectory_content` | `str` | `None` | Conversation log or execution trace text |
| `github_url` | `str` | `None` | Full GitHub repository URL |
| `office_file` | `str` | `None` | Path to PDF, PPT, or Word file |
| `prompt` | `str` | `None` | Natural language description |
| `output_dir` | `str\|Path` | `"./generated_skills"` | Where skill folders are written |
| `model` | `str` | `"gpt-4o"` | LLM model identifier |
| `max_files` | `int` | `20` | Max Python files analyzed in GitHub mode |

When `input_type="auto"`, the method selects the type using this priority order: `github_url` → `trajectory_content` → `office_file` → `prompt`.

**Returns:** `List[str]` — paths to generated skill folders.

Full documentation: [create()](#3.3).

Sources: [skillnet-ai/src/skillnet_ai/client.py:117-215]()

---

### `evaluate()`

Scores a skill on five quality dimensions. Accepts a local path or a GitHub URL. Requires `API_KEY`.

| Parameter | Type | Default | Notes |
|---|---|---|---|
| `target` | `str` | required | Local folder path or `https://` GitHub URL |
| `name` | `str` | `None` | Override the skill name |
| `category` | `str` | `None` | Override the skill category |
| `description` | `str` | `None` | Override the skill description |
| `model` | `str` | `"gpt-4o"` | LLM model identifier |
| `max_workers` | `int` | `5` | Thread pool concurrency limit |
| `cache_dir` | `str\|Path` | `"./evaluate_cache_dir"` | Cache directory for downloads |

**Returns:** `Dict[str, Any]` with five keys:

```
{
  "safety":          {"level": "Good",    "reason": "..."},
  "completeness":    {"level": "Good",    "reason": "..."},
  "executability":   {"level": "Average", "reason": "..."},
  "maintainability": {"level": "Good",    "reason": "..."},
  "cost_awareness":  {"level": "Good",    "reason": "..."}
}
```

Full documentation: [evaluate()](#3.4).

Sources: [skillnet-ai/src/skillnet_ai/client.py:217-278]()

---

### `analyze()`

Scans a local directory of skill folders and infers relationships between them. Requires `API_KEY`.

| Parameter | Type | Default | Notes |
|---|---|---|---|
| `skills_dir` | `str\|Path` | required | Directory containing skill folders |
| `save_to_file` | `bool` | `True` | Writes `relationships.json` into `skills_dir` |
| `model` | `str` | `"gpt-4o"` | LLM model identifier |

**Returns:** `List[Dict[str, Any]]` — a list of edge objects, each with:

| Field | Type | Description |
|---|---|---|
| `source` | `str` | Source skill folder name |
| `target` | `str` | Target skill folder name |
| `type` | `str` | One of `similar_to`, `belong_to`, `compose_with`, `depend_on` |
| `reason` | `str` | LLM-generated justification |

Full documentation: [analyze()](#3.5).

Sources: [skillnet-ai/src/skillnet_ai/client.py:280-316]()

---

## `SkillNetError`

`SkillNetError` is defined at [skillnet-ai/src/skillnet_ai/client.py:11-13](). It is a plain subclass of `Exception` with no additional fields. Every public method on `SkillNetClient` catches lower-level exceptions and re-raises them as `SkillNetError`, so callers only need to handle one exception type.

```python
from skillnet_ai import SkillNetClient, SkillNetError

client = SkillNetClient()
try:
    results = client.search(q="pdf tools")
except SkillNetError as e:
    print(f"SDK error: {e}")
```

Conditions that raise `SkillNetError`:

- `create()`, `evaluate()`, or `analyze()` called without `api_key` set.
- `download()` returns `None` (invalid URL or permissions issue).
- Any sub-component raises an unhandled exception — it is caught and wrapped.

Sources: [skillnet-ai/src/skillnet_ai/client.py:11-13](), [skillnet-ai/src/skillnet_ai/client.py:82-83](), [skillnet-ai/src/skillnet_ai/client.py:111-115]()

---

## Complete Instantiation and Usage Flow

**Diagram: data flow from `SkillNetClient` methods to external services**

```mermaid
sequenceDiagram
    participant User
    participant CLIENT as "SkillNetClient\nclient.py"
    participant SEARCHER as "SkillNetSearcher\nsearcher.py"
    participant DOWNLOADER as "SkillDownloader\ndownloader.py"
    participant CREATOR as "SkillCreator\ncreator.py"
    participant EVALUATOR as "SkillEvaluator\nevaluator.py"
    participant ANALYZER as "SkillRelationshipAnalyzer\nanalyzer.py"
    participant RESTAPI as "api-skillnet.openkg.cn\n/v1/search"
    participant LLM as "LLM Provider\nOpenAI-compatible"
    participant GH as "GitHub API /\nraw.githubusercontent.com"
    participant FS as "Local Filesystem"

    User->>CLIENT: "search(q, mode, ...)"
    CLIENT->>SEARCHER: "search(...)"
    SEARCHER->>RESTAPI: "GET /v1/search"
    RESTAPI-->>SEARCHER: "List[SkillModel]"
    SEARCHER-->>User: "List[SkillModel]"

    User->>CLIENT: "download(url, target_dir)"
    CLIENT->>DOWNLOADER: "download(folder_url, target_dir)"
    DOWNLOADER->>GH: "Trees API + raw file fetch"
    GH-->>DOWNLOADER: "file contents"
    DOWNLOADER->>FS: "write skill package"
    DOWNLOADER-->>User: "absolute path"

    User->>CLIENT: "create(github_url=..., ...)"
    CLIENT->>CREATOR: "create_from_github(...)"
    CREATOR->>GH: "README, file tree, code"
    CREATOR->>LLM: "prompt with repo context"
    LLM-->>CREATOR: "## FILE: blocks"
    CREATOR->>FS: "_save_skill_files()"
    CREATOR-->>User: "List[str] paths"

    User->>CLIENT: "evaluate(target)"
    CLIENT->>EVALUATOR: "evaluate_from_path/url(...)"
    EVALUATOR->>FS: "load SKILL.md + scripts"
    EVALUATOR->>LLM: "SKILL_EVALUATION_PROMPT"
    LLM-->>EVALUATOR: "scored dimensions"
    EVALUATOR-->>User: "Dict per dimension"

    User->>CLIENT: "analyze(skills_dir)"
    CLIENT->>ANALYZER: "analyze_local_skills(...)"
    ANALYZER->>FS: "scan SKILL.md files"
    ANALYZER->>LLM: "RELATIONSHIP_ANALYSIS prompts"
    LLM-->>ANALYZER: "<Skill_Relationships> JSON"
    ANALYZER->>FS: "relationships.json"
    ANALYZER-->>User: "List[Dict] edges"
```

Sources: [skillnet-ai/src/skillnet_ai/client.py:42-316](), [skillnet-ai/README.md:55-162]()

---

