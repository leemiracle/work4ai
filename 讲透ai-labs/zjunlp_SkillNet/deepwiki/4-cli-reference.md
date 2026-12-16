<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/SkillNet · page 4 CLI Reference · fetched 2026-11-19 -->

# CLI Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [images/science.gif](images/science.gif)
- [reports/SkillNet_report.pdf](reports/SkillNet_report.pdf)
- [skillnet-ai/README.md](skillnet-ai/README.md)
- [skillnet-ai/src/skillnet_ai/cli.py](skillnet-ai/src/skillnet_ai/cli.py)
- [skills/skillnet/references/api-reference.md](skills/skillnet/references/api-reference.md)

</details>



The `skillnet` CLI provides terminal access to all five core platform operations: searching the registry, downloading skill packages, creating skills from various sources, evaluating skill quality, and analyzing relationships between skills. Every command is a thin wrapper that delegates to the same sub-components used by the Python SDK.

For Python API equivalents of every command here, see the Python SDK reference (page [3](#3)). For environment variable configuration, see Configuration (page [2.2](#2.2)). For the REST API that `search` calls internally, see REST API Reference (page [5](#5)).

---

## Implementation Overview

The CLI is implemented in [skillnet-ai/src/skillnet_ai/cli.py]() using [Typer](https://typer.tiangolo.com/) for argument parsing and [Rich](https://rich.readthedocs.io/) for formatted terminal output. A single `typer.Typer` application named `app` registers all five subcommands.

**Command-to-class mapping:**

```mermaid
graph LR
    subgraph "cli.py (app = typer.Typer)"
        S["search()"]
        D["download()"]
        C["create()"]
        E["evaluate()"]
        A["analyze()"]
    end

    subgraph "skillnet_ai package"
        SR["SkillNetSearcher\nsearcher.py"]
        SD["SkillDownloader\ndownloader.py"]
        SC["SkillCreator\ncreator.py"]
        SE["SkillEvaluator\nevaluator.py"]
        SA["SkillRelationshipAnalyzer\nanalyzer.py"]
        EC["EvaluatorConfig\nevaluator.py"]
    end

    S --> SR
    D --> SD
    C --> SC
    E --> EC
    EC --> SE
    A --> SA
```

Sources: [skillnet-ai/src/skillnet_ai/cli.py:1-18]()

---

## Credential Handling

The CLI reads two environment variables at module load time:

```python
API_KEY = os.getenv("API_KEY")
BASE_URL = os.getenv("BASE_URL") or "https://api.openai.com/v1"
```

`GITHUB_TOKEN` is read per-command via Typer's `envvar` parameter on the `--token` option in `download`, and via `os.getenv("GITHUB_TOKEN")` inside `_create_from_github`.

| Variable | Commands that require it | Default |
|---|---|---|
| `API_KEY` | `create`, `evaluate`, `analyze` | — (error if absent) |
| `BASE_URL` | `create`, `evaluate`, `analyze` | `https://api.openai.com/v1` |
| `GITHUB_TOKEN` | `download` (optional), `create --github` (optional) | — |

`search` and `download` (public repos) work without any credentials.

Sources: [skillnet-ai/src/skillnet_ai/cli.py:17-18](), [skillnet-ai/src/skillnet_ai/cli.py:122-124](), [skillnet-ai/src/skillnet_ai/cli.py:288-290]()

---

## `skillnet search`

Searches the SkillNet registry using keyword or semantic vector mode. No credentials required.

### Synopsis

```
skillnet search QUERY [OPTIONS]
```

### Arguments and Options

| Flag | Type | Default | Description |
|---|---|---|---|
| `QUERY` | str | **required** | Keywords or natural language description |
| `--mode` | str | `keyword` | `keyword` (fuzzy) or `vector` (semantic) |
| `--category` | str | — | Filter by category (e.g., `Development`) |
| `--limit` | int | `20` | Maximum results to return |
| `--page` | int | `1` | Page number _(keyword mode only)_ |
| `--min-stars` | int | `0` | Minimum star count _(keyword mode only)_ |
| `--sort-by` | str | `stars` | `stars` or `recent` _(keyword mode only)_ |
| `--threshold` | float | `0.8` | Similarity cutoff 0.0–1.0 _(vector mode only)_ |

### Examples

```bash
skillnet search "pdf"
skillnet search "analyze financial reports" --mode vector --threshold 0.85
skillnet search "visualization" --category "Development" --sort-by stars --limit 10
```

### Output

Results are rendered as a Rich `Table` with columns: **Name**, **Category**, **Stars**, **Description**, **Evaluation**, **URL**. Long descriptions are truncated at 100 characters. Evaluation levels (Good/Average/Poor) are displayed per dimension if present in the API response.

### Internal Delegation

```mermaid
sequenceDiagram
    participant "CLI search()" as CLI
    participant "SkillNetSearcher" as SN
    participant "api-skillnet.openkg.cn/v1/search" as API

    CLI ->> SN: "searcher.search(q, mode, category, ...)"
    SN ->> API: "GET /v1/search?q=...&mode=..."
    API -->> SN: "JSON: {data: [...], meta: {...}}"
    SN -->> CLI: "List[SkillModel]"
    CLI ->> CLI: "Render Rich Table"
```

Sources: [skillnet-ai/src/skillnet_ai/cli.py:20-117]()

---

## `skillnet download`

Downloads a skill from a GitHub subdirectory to a local directory. No credentials required for public repositories.

### Synopsis

```
skillnet download URL [OPTIONS]
```

### Arguments and Options

| Flag | Short | Type | Default | Description |
|---|---|---|---|---|
| `URL` | — | str | **required** | GitHub URL to a specific skill folder |
| `--target-dir` | `-d` | str | `.` | Local directory to install into |
| `--token` | `-t` | str | `$GITHUB_TOKEN` | GitHub Personal Access Token |

The `--token` option also reads from the `GITHUB_TOKEN` environment variable automatically via Typer's `envvar` parameter.

### Examples

```bash
skillnet download https://github.com/anthropics/skills/tree/main/skills/algorithmic-art
skillnet download <url> -d ./my_agent/skills
skillnet download <private_url> --token ghp_your_token
```

### URL Format

The URL must point to a specific **subdirectory** inside a GitHub repository, not the repository root. Format:

```
https://github.com/<owner>/<repo>/tree/<branch>/<path/to/skill>
```

### Output

On success, prints the skill name and absolute local path. On failure, prints diagnostic guidance covering network issues, URL format errors, private repos, and rate limits.

Sources: [skillnet-ai/src/skillnet_ai/cli.py:119-162]()

---

## `skillnet create`

Creates a skill package from one of four input sources using an LLM. **Requires `API_KEY`.**

### Synopsis

```
skillnet create [TRAJECTORY_FILE] [OPTIONS]
```

Exactly one input source must be specified. Specifying zero or more than one causes the command to exit with an error.

### Arguments and Options

| Flag | Short | Type | Default | Description |
|---|---|---|---|---|
| `TRAJECTORY_FILE` | — | `Path` | — | Path to a trajectory/log file (positional) |
| `--github` | `-g` | str | — | GitHub repository URL |
| `--office` | `-o` | `Path` | — | Path to PDF, PPT, or Word document |
| `--prompt` | `-p` | str | — | Natural language skill description |
| `--output-dir` | `-d` | `Path` | `./generated_skills` | Directory to save generated skill packages |
| `--model` | `-m` | str | `gpt-4o` | LLM model identifier |
| `--max-files` | — | int | `20` | Max Python files to analyze (`--github` only) |

### Input Mode Routing

```mermaid
flowchart TD
    CLI["create() in cli.py"]
    CHECK["Validate: exactly one input source"]
    ERR["typer.Exit(code=1)"]

    CLI --> CHECK
    CHECK -- "0 or 2+ sources" --> ERR

    CHECK -- "trajectory_file set" --> T["_create_from_trajectory()\n→ SkillCreator.create_from_trajectory()"]
    CHECK -- "github set" --> G["_create_from_github()\n→ SkillCreator.create_from_github()"]
    CHECK -- "office set" --> O["_create_from_office()\n→ SkillCreator.create_from_office()"]
    CHECK -- "prompt set" --> P["_create_from_prompt()\n→ SkillCreator.create_from_prompt()"]

    T --> OUT["List[str]: skill package paths"]
    G --> OUT
    O --> OUT
    P --> OUT
```

### Examples

```bash
# From trajectory/log file
skillnet create ./logs/trajectory.txt -d ./generated_skills

# From a GitHub repository
skillnet create --github https://github.com/owner/repo

# From an office document (PDF, PPT, Word)
skillnet create --office ./docs/guide.pdf

# From a prompt
skillnet create --prompt "A skill for extracting tables from images"

# Specify model explicitly
skillnet create --office report.pdf --model gpt-4o
```

### Output

Prints a table of generated skill names and their local paths. Suggests running `skillnet evaluate <skill_path>` as a next step.

If `--office` mode fails due to missing libraries, the error message lists the required packages:

```
pip install PyPDF2 pycryptodome python-docx python-pptx
```

### Internal Delegation

Each of the four private functions (`_create_from_trajectory`, `_create_from_github`, `_create_from_office`, `_create_from_prompt`) instantiates `SkillCreator` with `api_key=API_KEY`, `base_url=BASE_URL`, and `model=model`, then calls the corresponding `create_from_*` method.

Sources: [skillnet-ai/src/skillnet_ai/cli.py:164-402]()

---

## `skillnet evaluate`

Evaluates a skill on five quality dimensions using an LLM. Accepts a local directory path or a GitHub URL. **Requires `API_KEY`.**

### Synopsis

```
skillnet evaluate TARGET [OPTIONS]
```

### Arguments and Options

| Flag | Short | Type | Default | Description |
|---|---|---|---|---|
| `TARGET` | — | str | **required** | Local skill path or GitHub URL |
| `--name` | — | str | — | Override auto-detected skill name |
| `--category` | — | str | — | Override auto-detected category |
| `--description` | — | str | — | Override auto-detected description |
| `--model` | `-m` | str | `gpt-4o` | LLM model identifier |
| `--max-workers` | — | int | `5` | Thread pool size (for batch; unused in single eval) |

### Examples

```bash
skillnet evaluate ./my_skills/web_search
skillnet evaluate https://github.com/anthropics/skills/tree/main/skills/algorithmic-art
skillnet evaluate ./my_skill --category "Development" --model gpt-4o
```

### Mode Detection

The command detects whether `TARGET` is remote by checking `target.startswith("http://")` or `target.startswith("https://")`. This routes to either `evaluator.evaluate_from_url()` or `evaluator.evaluate_from_path()`.

### Output

Results are rendered as a grid of Rich `Panel` objects, one per dimension. Color coding (informational only):

| Level | Indicator |
|---|---|
| Excellent | green |
| Good | blue |
| Fair | yellow |
| Poor | red |

Dimensions displayed: `safety`, `completeness`, `executability`, `maintainability`, `cost_awareness`.

If an `overall_score` or `summary` key is present in the result dict, those are rendered below the panel grid.

### Internal Delegation

```mermaid
sequenceDiagram
    participant "CLI evaluate()" as CLI
    participant "EvaluatorConfig" as CFG
    participant "SkillEvaluator" as EV

    CLI ->> CFG: "EvaluatorConfig(api_key, base_url, model, max_workers)"
    CLI ->> EV: "SkillEvaluator(config)"
    CLI ->> EV: "evaluate_from_url(url, name, category, description)\nor evaluate_from_path(path, ...)"
    EV -->> CLI: "Dict[str, Any] with dimension keys"
    CLI ->> CLI: "_display_evaluation_report(target, result)"
```

Sources: [skillnet-ai/src/skillnet_ai/cli.py:405-503]()

---

## `skillnet analyze`

Scans a local directory of skill folders, then uses an LLM to discover relationships between all skills. **Requires `API_KEY`.**

### Synopsis

```
skillnet analyze SKILLS_DIR [OPTIONS]
```

### Arguments and Options

| Flag | Short | Type | Default | Description |
|---|---|---|---|---|
| `SKILLS_DIR` | — | `Path` | **required** | Directory containing skill subdirectories |
| `--save` / `--no-save` | — | bool | `True` | Write result to `relationships.json` |
| `--model` | `-m` | str | `gpt-4o` | LLM model identifier |

### Examples

```bash
skillnet analyze ./my_agent_skills
skillnet analyze ./my_agent_skills --no-save    # print only, don't write file
skillnet analyze ./my_agent_skills --model gpt-4o
```

### Output

When relationships are found, results are rendered as a Rich `Table` with columns: **Source Skill**, **Relationship**, **Target Skill**, **Reasoning**.

Relationship types and their display labels:

| `type` value | Display label |
|---|---|
| `depend_on` | `DEPEND ON` |
| `belong_to` | `BELONG TO` |
| `compose_with` | `COMPOSE WITH` |
| `similar_to` | `SIMILAR TO` |

When `--save` is active (default), the output path is printed:

```
Relationship data saved to: ./my_agent_skills/relationships.json
```

If no relationships are detected, the CLI prints a diagnostic note that skill folders must contain valid `SKILL.md` or `README.md` files.

### Internal Delegation

```mermaid
sequenceDiagram
    participant "CLI analyze()" as CLI
    participant "SkillRelationshipAnalyzer" as AZ

    CLI ->> AZ: "SkillRelationshipAnalyzer(api_key, base_url, model)"
    CLI ->> AZ: "analyze_local_skills(skills_dir, save_to_file)"
    AZ -->> CLI: "List[Dict]: [{source, target, type, reason}, ...]"
    CLI ->> CLI: "Render Rich Table"
```

Sources: [skillnet-ai/src/skillnet_ai/cli.py:505-591]()

---

## Command Summary

| Command | Credentials Required | Positional Arg | Key Options |
|---|---|---|---|
| `search` | None | `QUERY` | `--mode`, `--threshold`, `--category`, `--limit` |
| `download` | `GITHUB_TOKEN` (optional) | `URL` | `-d`, `--token` |
| `create` | `API_KEY` | `TRAJECTORY_FILE` (optional) | `--github`, `--office`, `--prompt`, `-d`, `--model` |
| `evaluate` | `API_KEY` | `TARGET` | `--name`, `--category`, `--model` |
| `analyze` | `API_KEY` | `SKILLS_DIR` | `--no-save`, `--model` |

---

## Getting Help

Every command accepts `--help` to print its full option list:

```bash
skillnet --help
skillnet search --help
skillnet create --help
```

Sources: [skillnet-ai/src/skillnet_ai/cli.py:14-15](), [README.md:241](), [skillnet-ai/README.md:167-168]()

---

