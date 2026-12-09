<!-- source: DeepWiki mcp.deepwiki.com · repo locuslab/open-unlearning · page 7 Contributing · fetched 2026-11-28 -->

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [community/benchmarks/template/README.md](community/benchmarks/template/README.md)
- [community/methods/template/README.md](community/methods/template/README.md)
- [docs/components.md](docs/components.md)
- [docs/contributing.md](docs/contributing.md)
- [setup.py](setup.py)

</details>



This guide provides comprehensive instructions for contributing to the OpenUnlearning framework. It covers development setup, implementing new components, maintaining code quality, and the pull request process.

For information about running existing experiments, see [Running Experiments](#5). For details about the component architecture, see [Core Components](#3).

## Development Setup

The OpenUnlearning framework uses a structured development environment with specific tooling for code quality and testing.

### Environment Configuration

Install the framework in development mode to access additional tools:

```bash
pip install .[dev]
```

This installs development dependencies including `pre-commit` and `ruff` for code formatting and linting as defined in [setup.py:19-29]().

### Code Quality Tools

The framework uses `ruff` for consistent code formatting and linting across the codebase. Quality checks are enforced through pre-commit hooks and CI/CD pipelines.

**Development Workflow Tooling**
```mermaid
flowchart TD
    DEV["Development Environment"]
    PRECOMMIT["pre-commit hooks<br/>.pre-commit-config.yaml"]
    RUFF["ruff linter/formatter"]
    CI["GitHub Actions CI<br/>.github/workflows/tests.yml"]
    QUALITY["make quality"]
    STYLE["make style"]
    
    DEV --> PRECOMMIT
    DEV --> QUALITY
    DEV --> STYLE
    PRECOMMIT --> RUFF
    QUALITY --> RUFF
    STYLE --> RUFF
    CI --> RUFF
    
    RUFF --> |"check --fix"| LINT["Linting"]
    RUFF --> |"format --check"| FORMAT["Formatting"]
```

Sources: [.pre-commit-config.yaml:1-9](), [.github/workflows/tests.yml:46-51](), [setup.py:23-26]()

## Adding New Components

The framework's extensibility is built around registries that map component names to their implementations. Each component type follows a three-step integration pattern.

### Component Integration Architecture

**Component Registration System**
```mermaid
flowchart TD
    HANDLER["Python Class/Function<br/>Implementation"]
    REGISTRY["Component Registry<br/>TRAINER_REGISTRY<br/>DATASET_REGISTRY<br/>MODEL_REGISTRY<br/>METRICS_REGISTRY"]
    CONFIG["Hydra Config File<br/>configs/trainer/<br/>configs/data/<br/>configs/model/"]
    RUNTIME["Runtime Resolution<br/>src/train.py<br/>src/eval.py"]
    
    HANDLER --> |"_register_*"| REGISTRY
    REGISTRY --> |"resolved by key"| CONFIG
    CONFIG --> |"hydra composition"| RUNTIME
    
    subgraph "Registration Functions"
        REG_TRAINER["_register_trainer()"]
        REG_DATA["_register_data()"]
        REG_MODEL["_register_model()"]
        REG_METRIC["_register_metric()"]
    end
    
    HANDLER --> REG_TRAINER
    HANDLER --> REG_DATA
    HANDLER --> REG_MODEL
    HANDLER --> REG_METRIC
```

Sources: [docs/components.md:5-8](), [docs/components.md:46-54]()

### Contributing New Unlearning Methods

New unlearning methods require implementing a trainer class and providing reproducible execution scripts.

#### 1. Trainer Implementation

Extend the `UnlearnTrainer` base class to implement your method's training logic:

```python
class YourMethodTrainer(UnlearnTrainer):
    def __init__(self, gamma, alpha, ...):
        super().__init__(...)
        
    def compute_loss(self, model, inputs, return_outputs=False):
        # Your custom loss computation
        pass
```

Register the trainer in [src/trainer/__init__.py]():
```python
from trainer.unlearn.your_method import YourMethodTrainer
_register_trainer(YourMethodTrainer)
```

Create a configuration file in [configs/trainer/YourMethod.yaml]() specifying hyperparameters and method-specific arguments.

#### 2. Method Documentation Structure

Create a directory structure following the template:

```
community/methods/your_method/
├── README.md          # Method description, setup, results
├── run.sh            # Reproduction script
└── configs/          # Method-specific configurations (if needed)
```

The `README.md` should follow the template structure in [community/methods/template/README.md:1-39]() including:
- Method summary and contributions
- Experimental setup with hyperparameters
- Computational requirements
- Results and model links

#### 3. Method Integration Workflow

**Method Contribution Pipeline**
```mermaid
flowchart TD
    IMPL["Implement Trainer<br/>src/trainer/unlearn/"]
    REG["Register Handler<br/>src/trainer/__init__.py"]
    CONFIG["Create Config<br/>configs/trainer/"]
    TEST["Test Implementation<br/>Local Experiments"]
    TUNE["Hyperparameter Tuning<br/>Benchmark Evaluation"]
    DOC["Document Method<br/>community/methods/"]
    UPLOAD["Upload Models<br/>HuggingFace Hub"]
    LEADER["Update Leaderboard<br/>community/leaderboard.md"]
    
    IMPL --> REG
    REG --> CONFIG
    CONFIG --> TEST
    TEST --> TUNE
    TUNE --> DOC
    DOC --> UPLOAD
    UPLOAD --> LEADER
    
    subgraph "Required Deliverables"
        SCRIPT["run.sh script"]
        MODEL["Unlearned models"]
        RESULTS["Benchmark results"]
    end
    
    DOC --> SCRIPT
    DOC --> MODEL
    DOC --> RESULTS
```

Sources: [docs/contributing.md:70-89](), [community/methods/template/README.md:19-21]()

### Contributing New Benchmarks

Benchmarks combine datasets, models, and evaluation metrics into comprehensive evaluation suites.

#### 1. Benchmark Structure

Implement a benchmark evaluator class that aggregates multiple metrics:

```python
class YourBenchmarkEvaluator:
    def __init__(self, ...):
        pass
        
    def evaluate(self, model, datasets):
        # Aggregate multiple evaluation metrics
        return results
```

#### 2. Benchmark Integration Components

**Benchmark Component Architecture**
```mermaid
flowchart TD
    DATASETS["Prepare Datasets<br/>HuggingFace Hub"]
    MODELS["Train Target Models<br/>Fine-tuned/Retain Models"]
    EVALUATOR["Implement Evaluator<br/>src/evals/"]
    METRICS["Define Metrics<br/>src/evals/metrics/"]
    CONFIGS["Create Configs<br/>configs/eval/"]
    BASELINES["Run Baseline Methods"]
    
    DATASETS --> MODELS
    MODELS --> EVALUATOR
    EVALUATOR --> METRICS
    METRICS --> CONFIGS
    CONFIGS --> BASELINES
    
    subgraph "Benchmark Deliverables"
        DATA_LINKS["Dataset HF Links"]
        MODEL_LINKS["Model HF Links"]
        REPRODUCTION["run.sh Scripts"]
        RESULTS_DOC["Results Documentation"]
    end
    
    BASELINES --> DATA_LINKS
    BASELINES --> MODEL_LINKS
    BASELINES --> REPRODUCTION
    BASELINES --> RESULTS_DOC
```

Sources: [docs/contributing.md:116-122](), [community/benchmarks/template/README.md:7-32]()

#### 3. Benchmark Documentation

Create comprehensive documentation in `community/benchmarks/your_benchmark/` following the template structure in [community/benchmarks/template/README.md:1-51]().

### Other Component Types

The framework supports additional component types through similar registration patterns:

| Component Type | Implementation Location | Registry | Config Location |
|----------------|------------------------|----------|----------------|
| Dataset | [src/data/]() | `DATASET_REGISTRY` | [configs/data/datasets/]() |
| Model | [src/model/]() | `MODEL_REGISTRY` | [configs/model/]() |
| Evaluation Metric | [src/evals/metrics/]() | `METRICS_REGISTRY` | [configs/eval/]() |
| Data Collator | [src/collators/]() | `COLLATOR_REGISTRY` | [configs/collator/]() |

Detailed implementation guides for each component type are available in [docs/components.md:12-244]().

Sources: [docs/components.md:78-132](), [docs/components.md:144-195]()

## Code Quality Standards

The framework enforces consistent code quality through automated tooling and CI/CD pipelines.

### Linting and Formatting

All code must pass `ruff` quality checks before merging. Use the following commands during development:

```bash
# Check code quality
make quality

# Apply formatting fixes
make style
```

The CI pipeline in [.github/workflows/tests.yml:50-51]() automatically runs quality checks on all Python files and requirements.

### Pre-commit Hooks

The [.pre-commit-config.yaml:1-9]() configuration automatically runs `ruff` checks and formatting on commits, ensuring consistent code style across the repository.

## Pull Request Process

### Development Workflow

1. **Fork and Clone**: Create a fork and clone the repository locally
2. **Branch Creation**: Create a descriptive branch for your changes
3. **Development**: Implement changes following the component integration patterns
4. **Quality Checks**: Ensure all `ruff` checks pass
5. **Documentation**: Update relevant documentation and examples
6. **Pull Request**: Submit PR with comprehensive description

### Pull Request Requirements

**Pull Request Checklist**
```mermaid
flowchart TD
    TITLE["Descriptive PR Title"]
    ISSUE["Link Related Issues"]
    WIP["Mark WIP if Incomplete"]
    TESTS["Pass Existing Tests"]
    DOCS["Update Documentation"]
    QUALITY["Pass Quality Checks"]
    REVIEW["Maintainer Review"]
    MERGE["Merge to Main"]
    
    TITLE --> ISSUE
    ISSUE --> WIP
    WIP --> TESTS
    TESTS --> DOCS
    DOCS --> QUALITY
    QUALITY --> REVIEW
    REVIEW --> MERGE
    
    subgraph "Required Elements"
        SUMMARY["Summary of Changes"]
        EXAMPLES["Usage Examples"]
        REPRO["Reproduction Scripts"]
    end
    
    DOCS --> SUMMARY
    DOCS --> EXAMPLES
    DOCS --> REPRO
```

Sources: [docs/contributing.md:203-209](), [docs/contributing.md:131-202]()

## Community Structure

The framework includes community-driven directories for sharing methods and benchmarks:

- **Methods**: [community/methods/]() - Community-contributed unlearning methods
- **Benchmarks**: [community/benchmarks/]() - Community-contributed evaluation benchmarks
- **Leaderboard**: [community/leaderboard.md]() - Performance comparisons across methods

Each contribution should include reproducible scripts, comprehensive documentation, and links to trained models for broader accessibility.

Sources: [community/methods/template/README.md:1-39](), [community/benchmarks/template/README.md:1-51]()

---

