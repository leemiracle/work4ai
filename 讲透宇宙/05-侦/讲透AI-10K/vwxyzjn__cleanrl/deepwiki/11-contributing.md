<!-- source: DeepWiki mcp.deepwiki.com · repo vwxyzjn/cleanrl · page 11 Contributing · fetched 2026-11-19 -->

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/issue_template.md](.github/issue_template.md)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [cleanrl_utils/benchmark.py](cleanrl_utils/benchmark.py)
- [cleanrl_utils/tuner.py](cleanrl_utils/tuner.py)
- [docs/advanced/optuna-dashboard-1.png](docs/advanced/optuna-dashboard-1.png)
- [docs/advanced/optuna-dashboard-2.png](docs/advanced/optuna-dashboard-2.png)
- [docs/advanced/optuna-results.png](docs/advanced/optuna-results.png)
- [docs/blog/.authors.yml](docs/blog/.authors.yml)
- [docs/blog/.meta.yml](docs/blog/.meta.yml)
- [docs/blog/index.md](docs/blog/index.md)
- [docs/cleanrl-supported-papers-projects.md](docs/cleanrl-supported-papers-projects.md)
- [docs/contribution.md](docs/contribution.md)
- [docs/get-started/benchmark-utility.md](docs/get-started/benchmark-utility.md)
- [docs/static/pre-commit.png](docs/static/pre-commit.png)

</details>



This guide explains how to contribute to CleanRL, a library focused on high-quality single-file implementations of reinforcement learning algorithms. It covers the development environment setup, contribution workflow, code standards, testing, benchmarking, and documentation processes required to successfully contribute to the project.

## Development Environment Setup

Before contributing to CleanRL, you'll need to set up your development environment properly.

### Prerequisites

* Python >=3.8,<3.11 (as specified in `pyproject.toml`)
* [uv](https://github.com/astral-sh/uv) - Fast Python package installer
* Git for version control

Sources:
- [CONTRIBUTING.md:1]()
- [docs/contribution.md:9-13]()

### Installation Steps

1. Clone the repository:

```bash
git clone https://github.com/vwxyzjn/cleanrl.git
cd cleanrl
```

2. Install uv (if not already installed).

3. Create a virtual environment and install dependencies:

```bash
uv venv
uv pip install "."
```

4. For specific environment support, install optional dependencies:

```bash
# For Atari environments
uv pip install ".[atari]"

# For MuJoCo environments
uv pip install ".[mujoco]"

# For JAX implementations
uv pip install ".[jax]"

# For documentation development
uv pip install ".[docs]"
```

5. Set up pre-commit hooks for code quality:

```bash
uv run pre-commit run --all-files
```

Sources:
- [docs/contribution.md:9-13]()
- [docs/contribution.md:41]()
- [.github/issue_template.md:5]()

### Pre-commit Hooks

CleanRL uses pre-commit hooks to ensure code quality. The hooks run automatically on `git commit`, but you can also run them manually.

The pre-commit checks include:
* **pyupgrade**: Upgrades syntax for newer versions of the language.
* **isort**: Sorts imported dependencies.
* **black**: Enforces uniform code style.
* **codespell**: Avoids common incorrect spelling.

Sources:
- [docs/contribution.md:31-42]()
- [.github/pull_request_template.md:15]()

## Contribution Workflow

The following diagram illustrates the contribution workflow for CleanRL:

```mermaid
flowchart TD
    A["Identify Issue/Feature"] --> B["Open GitHub Issue"]
    B --> C["Discuss Implementation Plan"]
    C --> D["Setup Development Environment"]
    D --> E["Implement Changes"]
    E --> F["Run Pre-commit Hooks"]
    F --> G["Write/Update Tests"]
    G --> H["Run Tests Locally"]
    H --> I["Create Pull Request"]
    
    subgraph "Performance-Impacting Changes"
        I --> J["Run Benchmarks"]
        J --> K["Perform RLops Analysis"]
        K --> L["Update Documentation with Results"]
    end
    
    subgraph "Non-Performance-Impacting Changes"
        I --> M["Update Documentation if Needed"]
    end
    
    L --> N["Code Review"]
    M --> N
    N --> O["Address Feedback"]
    O --> P["Merge PR"]
```

Sources:
- [docs/contribution.md:3-5]()
- [docs/contribution.md:50-68]()
- [.github/pull_request_template.md:1-21]()

### Types of Contributions

CleanRL categorizes contributions into two main types:

1. **Non-performance-impacting changes**: Changes that don't affect the algorithm's performance, such as:
   - Documentation fixes.
   - Variable renaming.
   - Removing unused code.

2. **Performance-impacting changes**: Changes that influence the algorithm's performance, such as:
   - Modification to hyperparameters (e.g., `gamma` in PPO).
   - Bug fixes in the training logic.
   - New algorithm implementations.

Sources:
- [docs/contribution.md:60-66]()
- [.github/pull_request_template.md:5-9]()

### Opening Issues

Before making significant contributions, start by opening an issue using the `issue_template.md` to discuss your proposed changes. This ensures alignment with the project's goals.

Sources:
- [docs/contribution.md:53-56]()
- [.github/issue_template.md:1-25]()

## RLops Process for Performance-Impacting Changes

For contributions that impact algorithm performance, CleanRL uses the "RLops" process to ensure quality and prevent regressions.

```mermaid
flowchart TD
    subgraph "RLops Process"
        A["1. Run Benchmark Experiments"] --> B["2. Regression Check"]
        B --> C["3. Update Documentation"]
        C --> D["4. Update Test Cases"]
        D --> E["5. Merge PR"]
    end
    
    A1["Create PR Branch"] --> A
    
    subgraph "Benchmark Execution"
        A --> A2["cleanrl_utils.benchmark"]
        A2 --> A3["Auto-tag with PR number"]
        A3 --> A4["Submit to W&B"]
    end
    
    subgraph "Regression Analysis"
        B --> B1["openrlbenchmark.rlops"]
        B1 --> B2["Check runtime metrics"]
        B2 --> B3["Check episodic return"]
        B3 --> B4["Generate reports"]
    end
```

Sources:
- [docs/contribution.md:69-72]()
- [cleanrl_utils/benchmark.py:13-37]()

### Running Benchmarks

To run benchmark experiments, use the `cleanrl_utils.benchmark` utility. This script automatically invokes an `--autotag` feature to tag experiments with git information and PR numbers.

```bash
xvfb-run -a python -m cleanrl_utils.benchmark \
    --env-ids HalfCheetah-v4 Walker2d-v4 \
    --command "uv run python cleanrl/ddpg_continuous_action.py --track --capture_video" \
    --num-seeds 3 \
    --workers 1
```

Sources:
- [docs/contribution.md:76-90]()
- [cleanrl_utils/benchmark.py:54-87]()
- [docs/get-started/benchmark-utility.md:9-48]()

### Regression Check

Verify performance using the `openrlbenchmark.rlops` CLI:

```bash
python -m openrlbenchmark.rlops \
    --filters '?we=openrlbenchmark&wpn=cleanrl&ceik=env_id&cen=exp_name&metric=charts/episodic_return' \
        'ddpg_continuous_action?tag=pr-299' \
        'ddpg_continuous_action?tag=rlops-pilot' \
    --output-filename compare \
    --scan-history \
    --report
```

Sources:
- [docs/contribution.md:93-104]()
- [.github/pull_request_template.md:26-32]()

## Testing System

CleanRL uses `pytest` for unit and integration testing.

### Running Tests Locally

To run the tests locally, ensure you have all extras installed:

```bash
uv run install --all-extras
uv run pytest tests/.
```

Sources:
- [docs/contribution.md:22-27]()

## Hyperparameter Tuning

CleanRL provides a `Tuner` class in `cleanrl_utils/tuner.py` for automated hyperparameter search using **Optuna**.

| Feature | Description |
| :--- | :--- |
| **Storage** | Defaults to `sqlite:///cleanrl_hpopt.db` [cleanrl_utils/tuner.py:36]() |
| **Aggregation** | Supports `average`, `median`, `max`, `min` [cleanrl_utils/tuner.py:52-61]() |
| **Pruning** | Integrated with Optuna's `trial.should_prune()` [cleanrl_utils/tuner.py:119]() |
| **Logging** | Integrates with W&B for study tracking [cleanrl_utils/tuner.py:75-83]() |

Sources:
- [cleanrl_utils/tuner.py:24-69]()
- [cleanrl_utils/tuner.py:72-128]()

## Documentation

CleanRL uses `mkdocs` for documentation.

### Building Documentation

To build and serve the documentation locally:

```bash
uv pip install ".[docs]"
uv run mkdocs serve
```

Sources:
- [docs/contribution.md:9-19]()

## Pull Request Checklist

When submitting a PR, follow the checklist in the `pull_request_template.md`:

1.  **General**: Summary of changes and type of change (Bug fix, New feature, etc.).
2.  **Quality**: Ensure `pre-commit run --all-files` passes.
3.  **Documentation**: Update `mkdocs` and explain note-worthy implementation details.
4.  **Performance**: If applicable, include W&B learning curves and regression tables.

Sources:
- [.github/pull_request_template.md:1-34]()
- [docs/contribution.md:14-19]()

## License and Attribution

Contributions are licensed under the **MIT License**. If you adapt code from other repositories (e.g., `sfujim/TD3` or `haarnoja/sac`), you must include the appropriate copyright notices in the code and `LICENSE` file.

Sources:
- [LICENSE:1-21]()
- [LICENSE:26-74]()

---

