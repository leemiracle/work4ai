<!-- source: DeepWiki mcp.deepwiki.com · repo google/adk-recipes · page 3 Repo Skills (.agents/skills) · fetched 2026-11-13 -->

# Repo Skills (.agents/skills)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/recipe-checklist.md](docs/recipe-checklist.md)
- [docs/recipe-handbook/README.md](docs/recipe-handbook/README.md)
- [docs/recipe-handbook/anatomy.md](docs/recipe-handbook/anatomy.md)
- [docs/recipe-handbook/manifest.md](docs/recipe-handbook/manifest.md)
- [docs/recipe-handbook/skills-catalog.md](docs/recipe-handbook/skills-catalog.md)
- [docs/recipe-handbook/troubleshooting.md](docs/recipe-handbook/troubleshooting.md)

</details>



Overview of assistant-driven repository skills located in `.agents/skills/` that scaffold, align, validate, and harden recipes. These skills automate internal workflows and developer onboarding [.agents/skills/prepare-python-recipe/SKILL.md:1-35](). 

Repo skills must be strictly distinguished from **plugin skills** shipped to users under `plugins/` [docs/recipe-handbook/skills-catalog.md:10-15](). Repo skills build and maintain this repository, whereas plugin skills are business solutions built *with* the framework.

Title: "Repo Skills Architecture"
```mermaid
graph TD
    NLS["Natural Language Space: User Prompts"] -->|Invokes| RS["Repo Skills (.agents/skills/)"]
    RS -->|Orchestrates| CES["Code Entity Space: Python Scripts & Validators"]
    
    CES --> P1[".agents/skills/prepare-python-recipe/SKILL.md"]
    CES --> P2[".agents/skills/align-recipe-pyproject/scripts/align_pyproject.py"]
    CES --> P3[".agents/skills/extract-python-environment-variables/scripts/extract_env_vars.py"]
    CES --> P4[".agents/skills/generate-python-runnability-test/scripts/generate_runnability_test.py"]
```
Sources: `.agents/skills/prepare-python-recipe/SKILL.md:1-35`, `docs/recipe-handbook/skills-catalog.md:10-15`.

---

## 3.1. Python Recipe Preparation Skills

Python recipe preparation relies on a master orchestration skill, `prepare-python-recipe`, which sequences manifest generation, environment variable extraction, `pyproject.toml` alignment, linting, lock file updating, and runnability testing [.agents/skills/prepare-python-recipe/SKILL.md:1-35](). Sub-skills handle focused tasks: `scaffold-python-recipe` provisions directory skeletons [docs/recipe-handbook/skills-catalog.md:98-111](), `align-recipe-pyproject` standardizes dependency floors and TOML configuration [.agents/skills/align-recipe-pyproject/SKILL.md:1-24](), `extract-python-environment-variables` populates `.env.example` [.agents/skills/extract-python-environment-variables/SKILL.md:1-32](), and `generate-python-runnability-test` creates smoke tests [.agents/skills/generate-python-runnability-test/SKILL.md:1-24]().

For detailed workflows, scripts, templates, and tests, see [Python Recipe Preparation Skills](#3.1).

Sources: `.agents/skills/prepare-python-recipe/SKILL.md:1-35`, `docs/recipe-handbook/skills-catalog.md:98-111]`, `.agents/skills/align-recipe-pyproject/SKILL.md:1-24]`, `.agents/skills/extract-python-environment-variables/SKILL.md:1-32]`, `.agents/skills/generate-python-runnability-test/SKILL.md:1-24]`.

---

## 3.2. make-python-recipe-deployable Skill

The opt-in `make-python-recipe-deployable` skill converts a standard recipe into a containerized, deployable service [docs/recipe-handbook/skills-catalog.md:155-165](). It generates missing serving infrastructure—including `Dockerfile`, `fast_api_app.py`, and `app_utils/` bindings—while ensuring compliance with ADK serving requirements [docs/recipe-handbook/skills-catalog.md:155-178](). Crucially, it is excluded from `prepare-python-recipe` because most recipes do not require server packaging [.agents/skills/prepare-python-recipe/SKILL.md:85-86]().

Title: "Deployable Skill Execution Bridge"
```mermaid
graph TD
    NLS2["Natural Language Space: User Prompt"] -->|Triggers| Skill["make-python-recipe-deployable"]
    Skill -->|Executes| CES2["Code Entity Space: make_deployable.py"]
    CES2 --> Gen["fast_api_app.py"]
    Gen --> DOCKER["Dockerfile"]
    DOCKER -->|Container Build & Probe| VER["Container Verification"]
```
Sources: `.agents/skills/prepare-python-recipe/SKILL.md:85-86`, `docs/recipe-handbook/skills-catalog.md:155-178`.

For a deep dive into detection, gates, generated files, container verification, and outcome taxonomy, see [make-python-recipe-deployable Skill](#3.2).

Sources: `.agents/skills/prepare-python-recipe/SKILL.md:85-86`, `docs/recipe-handbook/skills-catalog.md:155-178`.

---

## 3.3. Review and Oracle Skills

Repository intelligence is supported by automated review rules and a read-only query engine. The `github-pr-review` skill and underlying rules (`.github/review-rules.md`, `.github/review-voice.md`) enforce maintainer tone and programmatic restrictions across pull requests [.github/review-rules.md:1-23](). Concurrently, the `repo-oracle` skill serves as an interactive reference guide, answering architectural and policy queries by reading repository structures without modifying code [docs/recipe-handbook/skills-catalog.md:32-53]().

For details on the review pipeline, style guides, runbooks, question corpuses, and drift checks, see [Review and Oracle Skills](#3.3).

Sources: `.github/review-rules.md:1-23`, `.github/review-voice.md:1-17`, `docs/recipe-handbook/skills-catalog.md:32-53`.

---

