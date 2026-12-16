<!-- source: DeepWiki mcp.deepwiki.com · repo simonw/llm · page 8 Development and Contributing · fetched 2026-11-19 -->

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test.yml](.github/workflows/test.yml)
- [AGENTS.md](AGENTS.md)
- [Justfile](Justfile)
- [docs/contributing.md](docs/contributing.md)

</details>



Overview of the development workflow: repository layout, `Justfile` automation commands, linting/typing configuration, and the release process. 

For detailed information on specific workflows, refer to the child pages:
- Testing Infrastructure: see [Testing Infrastructure](#8.1)
- CI/CD and Documentation Build: see [CI/CD and Documentation Build](#8.2)

---

## 1. Development Workflow and Setup

To set up a local development environment, clone the repository and install the package with its development dependencies using `pip` or `uv` [docs/contributing.md:4-8](), [AGENTS.md:7-10]().

```bash
pip install -e '.[test]'
# or using uv
uv run pytest
```

You can run your local development copy of `llm` via `uv run llm --help` [docs/contributing.md:9-12]().

Sources: [docs/contributing.md:4-12](), [AGENTS.md:5-15]()

---

## 2. Justfile Automation Commands

The repository uses a `Justfile` to standardize common development tasks, including running tests, executing linters, managing documentation previews, and formatting code [Justfile:1-46]().

```mermaid
graph TD
    A["Justfile Commands"] --> B["just default"]
    A --> C["just test"]
    A --> D["just lint"]
    A --> E["just cog"]
    A --> F["just docs"]
    A --> G["just fix"]
    
    B --> B1["Runs test & lint"]
    C --> C1["Runs uv run pytest"]
    D --> D1["Runs black, cog, mypy, ruff"]
    E --> E1["Regenerates doc snippets via cog"]
    F --> F1["Serves Sphinx livehtml on localhost:8000"]
    G --> G1["Runs ruff --fix and black"]

    classDef default stroke:#000,fill:#fff;
```
*Figure 8.1: "Justfile Command Hierarchy" mapping Justfile tasks to development workflows.*

| Command | Action Performed | Source |
| :--- | :--- | :--- |
| `just` or `just default` | Runs both `test` and `lint` tasks | [Justfile:2-2]() |
| `just test` | Executes `uv run pytest` with optional arguments | [Justfile:5-6]() |
| `just lint` | Runs `black --check`, `cog --check`, `mypy llm`, and `ruff check .` | [Justfile:9-20]() |
| `just cog` | Rebuilds documentation snippets in-place using Cog | [Justfile:26-28]() |
| `just docs` | Starts a live Sphinx autobuild server on localhost | [Justfile:30-33]() |
| `just fix` | Automatically fixes formatting/lint errors using Ruff and Black | [Justfile:40-42]() |

Sources: [Justfile:1-46]()

---

## 3. Linting and Typing Configuration

The project enforces strict code quality, typing, and formatting standards using several tools checked during CI and via `Justfile` lint tasks [.github/workflows/test.yml:35-46](), [Justfile:9-20]():

- **Black**: Enforces code formatting [.github/workflows/test.yml:35-38](), [Justfile:11-12]().
- **Mypy**: Performs static type checking across the `llm` codebase [.github/workflows/test.yml:39-42](), [Justfile:17-18]().
- **Ruff**: Lints code for errors, style violations, and complexity [.github/workflows/test.yml:43-46](), [Justfile:19-20]().
- **Cog**: Manages auto-generated CLI help outputs and fragments in Markdown files [.github/workflows/test.yml:29-34](), [Justfile:13-16]().

Sources: [.github/workflows/test.yml:35-46](), [Justfile:9-20]()

---

## 4. Release Process

Releasing a new version of `llm` follows a structured sequence of version bumps, documentation updates, and publishing workflows [docs/contributing.md:57-66]():

1. Update `docs/changelog.md` with descriptions of changes [docs/contributing.md:61]().
2. Update the version number in `pyproject.toml` [docs/contributing.md:62]().
3. Run `just cog` to update generated documentation files such as `docs/fragments.md` with the new version [docs/contributing.md:63]().
4. Create a GitHub Release for the tagged version [docs/contributing.md:64]().
5. Wait for automated publishing to PyPI [docs/contributing.md:65]().
6. Trigger the Homebrew tap regeneration workflow in `simonw/homebrew-llm` [docs/contributing.md:66]().

Sources: [docs/contributing.md:57-66]()

---

