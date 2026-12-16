<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/SkillNet · page 2 Getting Started · fetched 2026-11-19 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [images/science.gif](images/science.gif)
- [reports/SkillNet_report.pdf](reports/SkillNet_report.pdf)
- [skillnet-ai/README.md](skillnet-ai/README.md)
- [skillnet-ai/pyproject.toml](skillnet-ai/pyproject.toml)
- [skills/skillnet/scripts/install_skillnet.sh](skills/skillnet/scripts/install_skillnet.sh)

</details>



This page covers the minimum steps to install SkillNet and run your first query. It covers two install methods, verification, and the two access patterns (CLI and Python SDK). For detailed parameter references and advanced usage, see the [Python SDK](#3) and [CLI Reference](#4) pages. For credential setup required by AI-powered operations (`create`, `evaluate`, `analyze`), see [Configuration](#2.2).

---

## Prerequisites

| Requirement | Minimum |
|---|---|
| Python | 3.9+ |
| pip or pipx | any recent version |
| API key | not needed for `search` and `download` |

The Python version requirement is declared in [skillnet-ai/pyproject.toml:17]().

---

## Installation

The package is published to PyPI as `skillnet-ai`. Installing it makes both the `skillnet_ai` Python module and the `skillnet` CLI command available.

### Option A — pip (standard)

```bash
pip install skillnet-ai
```

This installs into your active Python environment (system, venv, or conda).

### Option B — pipx (isolated environment)

```bash
pipx install skillnet-ai
```

`pipx` places the `skillnet` CLI on your `PATH` while keeping its dependencies isolated from your project environments. This is the preferred approach if you only need the CLI and want to avoid dependency conflicts.

> If your system Python raises a PEP 668 error ("externally managed environment"), use pipx or a virtual environment. See [skillnet-ai/pyproject.toml:18-29]() for the full dependency list.

**Full dependency set installed by either method:**

| Package | Version pinned |
|---|---|
| `requests` | 2.32.5 |
| `openai` | 1.109.1 |
| `pydantic` | 2.12.5 |
| `tqdm` | 4.67.1 |
| `typer` | 0.21.1 |
| `rich` | 13.9.4 |
| `PyPDF2` | 3.0.1 |
| `python-docx` | 1.2.0 |
| `python-pptx` | 1.0.2 |

Sources: [skillnet-ai/pyproject.toml:18-29](), [skills/skillnet/scripts/install_skillnet.sh:1-66]()

---

## Verify the Install

**CLI:**

```bash
skillnet --help
```

If `skillnet` is not on `PATH` after a `pip` install (common in some Linux distros), run it as a module:

```bash
python -m skillnet_ai.cli --help
```

**Python:**

```python
from skillnet_ai import SkillNetClient
print("OK")
```

The `skillnet` CLI entry point is registered in [skillnet-ai/pyproject.toml:36]():

```
skillnet = "skillnet_ai.cli:app"
```

This means the `skillnet` command resolves to the `app` object inside `skillnet_ai/cli.py`.

**Install-to-CLI resolution diagram:**

```mermaid
flowchart LR
    PIP["pip install skillnet-ai"]
    PIPX["pipx install skillnet-ai"]
    PKG["skillnet_ai package\n(src/skillnet_ai/)"]
    EP["Entry point\nskillnet_ai.cli:app"]
    CLI["skillnet CLI\non PATH"]

    PIP --> PKG
    PIPX --> PKG
    PKG --> EP
    EP --> CLI
```

Sources: [skillnet-ai/pyproject.toml:35-38](), [README.md:64-79]()

---

## Your First Search

`search` and `download` require no API key or credentials.

### CLI

```bash
skillnet search "pdf"
```

Keyword search by default. Returns a rich-formatted table of matching skills.

### Python SDK

```python
from skillnet_ai import SkillNetClient

client = SkillNetClient()  # no credentials needed for search/download

results = client.search(q="pdf", limit=5)
print(results[0].skill_name, results[0].stars)
```

`SkillNetClient` is defined in `src/skillnet_ai/client.py`. It is the single entry point for all SDK operations. The `search()` call delegates to `SkillNetSearcher` (in `searcher.py`), which makes an HTTP GET request to the public REST API at `api-skillnet.openkg.cn/v1/search`.

**Search call chain diagram:**

```mermaid
flowchart LR
    USER["User code\nclient.search(q=\"pdf\")"]
    CLIENT["SkillNetClient\nclient.py"]
    SEARCHER["SkillNetSearcher\nsearcher.py"]
    API["REST API\napi-skillnet.openkg.cn/v1/search"]
    MODEL["List[SkillModel]\nmodels.py"]

    USER -->|"search()"| CLIENT
    CLIENT -->|"delegates"| SEARCHER
    SEARCHER -->|"GET /v1/search?q=pdf"| API
    API -->|"JSON response"| SEARCHER
    SEARCHER -->|"parses into"| MODEL
    MODEL -->|"returned to"| USER
```

Sources: [README.md:62-79](), [skillnet-ai/README.md:23-37]()

---

## Download a Skill

Once you have a result, download it to disk with no credentials:

```python
local_path = client.download(
    url=results[0].skill_url,
    target_dir="./my_skills"
)
print(f"Installed at: {local_path}")
```

CLI equivalent:

```bash
skillnet download <url> -d ./my_skills
```

This writes a skill package directory (containing `SKILL.md` and optional `scripts/`, `references/`, `assets/` subdirectories) to `target_dir`. See [Skill Package Format](#6) for the directory layout specification.

---

## Two-Tier Access Model

Understanding which operations require credentials avoids confusing errors.

| Operation | CLI command | Credential required |
|---|---|---|
| Search skills | `skillnet search` | None |
| Download a skill | `skillnet download` | None (public repos) |
| Create a skill | `skillnet create` | `API_KEY` |
| Evaluate a skill | `skillnet evaluate` | `API_KEY` |
| Analyze relationships | `skillnet analyze` | `API_KEY` |

`API_KEY` must be an OpenAI-compatible key. See [Configuration](#2.2) for how to set it via environment variable or the `SkillNetClient` constructor.

---

## Next Steps

| Goal | Page |
|---|---|
| Detailed installation options | [Installation](#2.1) |
| Configure API keys and custom LLM endpoints | [Configuration](#2.2) |
| Full Python SDK reference | [Python SDK](#3) |
| CLI flags and options | [CLI Reference](#4) |
| Understand the skill package format on disk | [Skill Package Format](#6) |
| Common agent workflow patterns | [Workflow Patterns](#7) |

Sources: [README.md:62-96](), [skillnet-ai/README.md:17-38](), [skillnet-ai/pyproject.toml:1-39]()

---

