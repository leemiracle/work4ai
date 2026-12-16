<!-- source: DeepWiki mcp.deepwiki.com · repo xlang-ai/CUA-Gym · page 7 Contributing and Project Governance · fetched 2026-12-07 -->

# Contributing and Project Governance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/commands/create-skill.md](.claude/commands/create-skill.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)

</details>



This page provides the guidelines and technical requirements for contributing to the CUA-Gym project. It covers the development environment setup, coding standards, the process for expanding the dataset via new domain skills, and the governance model for pull requests and quality assurance.

## Development Setup and Code Style

To contribute to the CUA-Gym codebase, you must set up a local development environment that supports the pipeline's dependencies and linting requirements.

### Installation
The project uses an editable installation with development dependencies to ensure all internal modules are correctly resolved during testing and execution.

```bash
git clone https://github.com/cua-gym/cua-gym
cd cua-gym
pip install -e ".[dev]"
pre-commit install
```

### Linting and Formatting
We enforce a strict code style using `ruff`. Pre-commit hooks are configured to run these checks automatically before each commit [CONTRIBUTING.md:14-23]().

| Tool | Command | Purpose |
| :--- | :--- | :--- |
| **Ruff Check** | `ruff check .` | Static analysis and linting |
| **Ruff Format** | `ruff format .` | Automated code formatting |

**Sources:** [CONTRIBUTING.md:5-23]()

---

## Contribution Workflow

CUA-Gym follows a standard fork-and-pull-request model. Contributors should focus on modular changes and provide evidence of quality for pipeline modifications.

### Pull Request Guidelines
- **Focus:** One logical change per PR [CONTRIBUTING.md:36-36]().
- **Evidence:** If modifying the filtering logic or pipeline prompts, you must run the critic benchmark and report the accuracy delta [CONTRIBUTING.md:38-38]().
- **Testing:** New domain skills must include at least one sample task that successfully passes the adversarial loop [CONTRIBUTING.md:37-37]().

### Quality Benchmarking
When changing the `majority_vote_filter.py` or the `critic_prompt.py`, use the following utility to verify that the filter's performance has not degraded:
```bash
python filter/run_critic_benchmark.py
```

**Sources:** [CONTRIBUTING.md:33-39]()

---

## Expanding Domain Skills

The most impactful way to contribute to CUA-Gym is by adding new **Domain Skills**. A skill is a structured markdown file (`SKILL.md`) that acts as a knowledge base for the `setup-gen` and `reward-gen` agents.

### The Skill Lifecycle
The following diagram illustrates how a contributor moves from identifying a target application to integrating it into the CUA-Gym pipeline.

**Domain Skill Integration Flow**
```mermaid
graph TD
    subgraph "Contributor Workspace"
        A["Identify Library (e.g., openpyxl)"] --> B["Run /create-skill command"]
        B --> C["Edit SKILL.md"]
        C --> D["Add 'Bitter Lessons'"]
    end

    subgraph "Code Entity Space"
        D --> E[".claude/skills/domain/SKILL.md"]
        E --> F["setup-gen Agent"]
        E --> G["reward-gen Agent"]
    end

    subgraph "Execution"
        F --> H["initial_setup.py"]
        G --> I["reward.py"]
    end
```

For a detailed step-by-step guide on creating these files, see **[Adding New Domain Skills](#7.1)**.

**Sources:** [.claude/commands/create-skill.md:1-23](), [CONTRIBUTING.md:25-32]()

---

## Project Governance and Licensing

CUA-Gym is maintained as an open-source project with a focus on reproducible AI agent research.

### License Model
The project employs a dual-licensing strategy to balance software freedom with dataset utility:
- **Codebase:** Licensed under **Apache License 2.0** [LICENSE:1-138](). This allows for commercial use, modification, and distribution.
- **Dataset:** Typically distributed under **CC BY 4.0** (Creative Commons Attribution).

### Responsible Use
Contributors and users are expected to adhere to the usage policy, which prohibits using the CUA-Gym pipeline to target live production services or engage in illegal activities.

For the full text of our legal frameworks, see **[License and Usage Policy](#7.2)**.

**Sources:** [LICENSE:1-138]()

---

## Summary of Contribution Areas

| Area | Impact | Primary Files/Directories |
| :--- | :--- | :--- |
| **Domain Skills** | High | `.claude/skills/`, `SKILL.md` |
| **Pipeline Logic** | Medium | `batch_orchestrator.py`, `env.py` |
| **Filtering Quality** | Medium | `filter/`, `critic_prompt.py` |
| **Mock Websites** | High | `cua-gym-hub/` (External Sub-project) |

**Sources:** [CONTRIBUTING.md:25-39](), [.claude/commands/create-skill.md:27-38]()

---

