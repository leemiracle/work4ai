<!-- source: DeepWiki mcp.deepwiki.com · repo NousResearch/atropos · page 6 Development and Contribution · fetched 2026-11-13 -->

# Development and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [environments/community/README.md](environments/community/README.md)
- [environments/community/punchline_vrcli/README.md](environments/community/punchline_vrcli/README.md)
- [environments/community/punchline_vrcli/punchline_env.py](environments/community/punchline_vrcli/punchline_env.py)
- [environments/community/punchline_vrcli/requirements.txt](environments/community/punchline_vrcli/requirements.txt)
- [llms.txt](llms.txt)

</details>



## Purpose and Scope

This page provides an overview of the development and contribution process for Atropos. It covers the general contribution workflow, community environment organization, and code quality standards. For specific implementation details, see:

- For setting up your development environment: [Development Environment Setup](#6.1)
- For step-by-step environment creation: [Contributing Environments](#6.2)
- For testing and debugging strategies: [Testing and Debugging Environments](#6.3)

For core framework concepts and the BaseEnv interface, see [BaseEnv Framework](#2.1).

## Contribution Types and Process

Atropos welcomes multiple types of contributions:

| Contribution Type | Description | Starting Point |
|------------------|-------------|----------------|
| Bug Reports | Issues with existing functionality | [GitHub Issues](https://github.com/NousResearch/atropos/issues) |
| Feature Requests | Proposals for new capabilities | Issue templates |
| Environment Contributions | New RL training environments | `environments/community/` directory |
| Core Framework | Changes to `atroposlib/` | Fork and PR process |
| Documentation | Improvements to guides and examples | Any documentation file |

The project follows GitHub Flow for all contributions, using pull requests as the primary mechanism for proposing changes.

**Sources:** [CONTRIBUTING.md:1-156]()

## Community Environment Organization

Community-contributed environments are organized in a dedicated directory structure that separates them from core environments during initial review and testing.

### Directory Structure

```
atropos/
├── environments/
│   ├── community/           # All community contributions
│   │   ├── README.md        # Contribution guidelines
│   │   ├── lean_proof_env/  # Example: Complex environment
│   │   │   ├── lean_env.py
│   │   │   ├── requirements.txt
│   │   │   └── README.md
│   │   ├── punchline_vrcli/ # Example: Research environment
│   │   │   ├── punchline_env.py
│   │   │   ├── requirements.txt
│   │   │   └── README.md
│   │   └── philosophical_rlaif_env.py  # Example: Single-file
│   ├── gsm8k_server.py      # Core environments
│   ├── math_server.py
│   └── ...
```

The `environments/community/` directory serves as a staging area where:
1. New environments are submitted for initial review
2. Basic code checks and validation occur
3. Environments await full cluster testing
4. Documentation and requirements are verified

**Sources:** [environments/community/README.md:1-43]()

### Environment Integration Lifecycle

```mermaid
flowchart LR
    subgraph "Development"
        Dev["Fork Repository"]
        Create["Create Environment<br/>in community/"]
        Test["Local Testing<br/>process mode"]
    end
    
    subgraph "Submission"
        PR["Open Pull Request"]
        Review["Code Review"]
        Checks["Automated Checks<br/>pre-commit hooks"]
    end
    
    subgraph "Integration"
        ClusterTest["Cluster Testing<br/>Optional"]
        Merge["Merge to Main"]
        Docs["Update Docs"]
    end
    
    subgraph "Community Status"
        Listed["Listed in<br/>community/README.md"]
        Available["Available for Use"]
    end
    
    Dev --> Create
    Create --> Test
    Test --> PR
    PR --> Checks
    Checks --> Review
    Review --> Merge
    Merge --> Listed
    Listed --> Available
    Available -.->|Eventually| ClusterTest
    
    Review -.->|Issues Found| Create
```

**Diagram: Environment Contribution Lifecycle**

Environments in `community/` may not yet have been validated on large compute clusters but have passed initial code review for correctness, safety, and code quality standards.

**Sources:** [environments/community/README.md:1-6]()

## Contribution Workflow

### Fork and Branch Strategy

```mermaid
flowchart TB
    subgraph "Upstream Repository"
        Main["main branch<br/>NousResearch/atropos"]
    end
    
    subgraph "Your Fork"
        ForkMain["main branch<br/>your-username/atropos"]
        FeatureBranch["feature-branch<br/>your new environment"]
    end
    
    subgraph "Local Development"
        Clone["git clone"]
        Branch["git checkout -b feature-branch"]
        Commit["git commit"]
        Push["git push origin feature-branch"]
    end
    
    subgraph "Quality Checks"
        PreCommit["pre-commit hooks<br/>black, flake8, isort"]
        Tests["pytest<br/>unit tests"]
        Manual["Manual testing<br/>process mode"]
    end
    
    subgraph "Pull Request"
        OpenPR["Open PR"]
        Template["Fill PR Template<br/>environment_pull_request_template.md"]
        CI["CI Checks"]
        ReviewProcess["Code Review"]
        Merge["Merge"]
    end
    
    Main -->|fork| ForkMain
    ForkMain --> Clone
    Clone --> Branch
    Branch --> Commit
    
    Commit --> PreCommit
    PreCommit --> Tests
    Tests --> Manual
    Manual --> Push
    
    Push --> OpenPR
    OpenPR --> Template
    Template --> CI
    CI --> ReviewProcess
    ReviewProcess -->|Approved| Merge
    Merge --> Main
    
    ReviewProcess -.->|Changes Requested| Commit
```

**Diagram: Git Workflow for Contributions**

### Required Steps

1. **Fork and Clone**
   ```bash
   git clone https://github.com/your-username/atropos.git
   cd atropos
   ```

2. **Install Development Dependencies**
   ```bash
   pip install -e ".[dev]"
   pre-commit install
   ```

3. **Create Feature Branch**
   ```bash
   git checkout -b your-feature-branch main
   ```

4. **Make Changes and Commit**
   - Automated checks run via pre-commit hooks
   - Tests run via `pytest`
   - Local validation via `process` mode

5. **Push and Open PR**
   - Use appropriate PR template
   - Link relevant issues
   - Provide clear description

**Sources:** [CONTRIBUTING.md:19-110]()

## Environment Contribution Requirements

### Technical Requirements

When contributing an environment to `environments/community/`, the following standards must be met:

| Requirement | Description | Example |
|------------|-------------|---------|
| **BaseEnv Implementation** | Must inherit from `atroposlib.envs.base.BaseEnv` | [punchline_vrcli/punchline_env.py:47]() |
| **Required Methods** | Implement `setup()`, `get_next_item()`, `collect_trajectories()` | See [BaseEnv Framework](#2.1) |
| **Configuration** | Define config class extending `BaseEnvConfig` | [punchline_vrcli/punchline_env.py:34-44]() |
| **Dependencies** | Include `requirements.txt` with all dependencies | [punchline_vrcli/requirements.txt:1-9]() |
| **Documentation** | Provide README with setup instructions and usage | [punchline_vrcli/README.md:1-74]() |
| **Testing** | Test locally using `process` mode before submission | See [Testing and Debugging Environments](#6.3) |

### Import Convention

Community environments should use package-relative imports within their directory:

```python
# Preferred: Treat environment directory as package root
from some_module_in_my_env import SomeClass

# Not: Absolute imports with full path
# from environments.community.my_env.some_module import SomeClass
```

This convention simplifies environment organization and allows the environment directory to be self-contained.

**Sources:** [environments/community/README.md:10-16](), [CONTRIBUTING.md:129-134]()

### Legal and Ethical Guidelines

| Guideline | Requirement |
|-----------|-------------|
| **Legal Compliance** | No illegal activities or content |
| **GitHub ToS** | Must comply with GitHub's Terms of Service |
| **Explicit Content** | Allowed if clearly labeled and legally compliant |
| **Game Environments** | No reverse-engineered commercial games; open-source or permissive licenses preferred |
| **Intellectual Property** | Ensure appropriate rights to all assets used |
| **Ethical Considerations** | Consider implications; harmful behaviors without educational context may be rejected |

When in doubt about appropriateness, open an issue for discussion before investing development effort.

**Sources:** [CONTRIBUTING.md:135-150]()

## Code Quality Standards

### Pre-commit Hooks

Atropos uses `pre-commit` hooks to enforce code quality automatically:

```bash
# Install hooks (required once after cloning)
pre-commit install

# Manual execution on all files
pre-commit run --all-files
```

The hooks enforce:
- **black**: Code formatting (PEP 8 compliant)
- **flake8**: Linting and error detection
- **isort**: Import statement organization

These tools automatically fix many formatting issues but may require manual intervention for linting errors.

**Sources:** [CONTRIBUTING.md:38-41](), [CONTRIBUTING.md:113-121]()

### Testing Requirements

All contributions should include appropriate tests:

```bash
# Run test suite
pytest

# Run specific test file
pytest tests/test_environment.py

# Run with coverage
pytest --cov=atroposlib
```

When adding a new environment:
1. Test locally using `process` mode (see [Testing and Debugging Environments](#6.3))
2. Verify data generation and scoring
3. Check reward function correctness
4. Validate configuration options

**Sources:** [CONTRIBUTING.md:44-51](), [CONTRIBUTING.md:85-91]()

## Example Community Environment Structure

The Punchline VR-CLI environment demonstrates a well-structured community contribution:

```mermaid
graph TB
    subgraph "punchline_vrcli/"
        EnvPy["punchline_env.py<br/>Main environment implementation"]
        ReqTxt["requirements.txt<br/>Dependencies specification"]
        ReadmeMd["README.md<br/>Usage documentation"]
    end
    
    subgraph "Key Components in punchline_env.py"
        Config["PunchEnvConfig<br/>extends BaseEnvConfig"]
        EnvClass["PunchlineEnv<br/>extends BaseEnv"]
        Setup["setup()<br/>Load dataset, model"]
        GetNext["get_next_item()<br/>Return joke item"]
        Collect["collect_trajectories()<br/>Generate & score"]
        Evaluate["evaluate()<br/>Test metrics"]
        ConfigInit["config_init()<br/>Default config"]
    end
    
    subgraph "BaseEnv Interface"
        BaseConfig["BaseEnvConfig"]
        BaseClass["BaseEnv"]
        BaseMethods["Abstract methods:<br/>setup, get_next_item, etc."]
    end
    
    EnvPy --> Config
    EnvPy --> EnvClass
    EnvClass --> Setup
    EnvClass --> GetNext
    EnvClass --> Collect
    EnvClass --> Evaluate
    EnvClass --> ConfigInit
    
    Config -.->|extends| BaseConfig
    EnvClass -.->|extends| BaseClass
    Setup -.->|implements| BaseMethods
    GetNext -.->|implements| BaseMethods
    Collect -.->|implements| BaseMethods
    
    ReqTxt -.->|lists| Dependencies["vllm>=0.8.5<br/>transformers<br/>datasets<br/>wandb<br/>atroposlib"]
    ReadmeMd -.->|documents| Usage["Design<br/>Quickstart<br/>Examples"]
```

**Diagram: Example Community Environment Structure (Punchline VR-CLI)**

### Configuration Pattern

```python
# Define environment-specific config
class PunchEnvConfig(BaseEnvConfig):
    tokenizer_name: str = "Qwen/Qwen3-1.7B"
    group_size: int = 8
    use_wandb: bool = True
    # ... other parameters
```

[punchline_vrcli/punchline_env.py:34-44]()

### Environment Class Pattern

```python
class PunchlineEnv(BaseEnv):
    name = "punchline_vrcli"
    
    @classmethod
    def config_init(cls):
        cfg = PunchEnvConfig()
        servers = [APIServerConfig(...)]
        return cfg, servers
    
    async def setup(self):
        # Load models, datasets
        pass
    
    async def get_next_item(self):
        # Return next training item
        pass
    
    async def collect_trajectories(self, item):
        # Generate responses, compute rewards
        pass
    
    async def evaluate(self):
        # Run evaluation metrics
        pass
```

[punchline_vrcli/punchline_env.py:47-210]()

**Sources:** [punchline_vrcli/punchline_env.py:1-248](), [punchline_vrcli/README.md:1-74]()

## Community Environment Examples

The `environments/community/README.md` catalogs all contributed environments with their features and requirements. As of the latest update, there are 16+ community environments covering diverse domains:

| Category | Examples | Purpose |
|----------|----------|---------|
| **Formal Reasoning** | Lean Proof, Rubik's Cube | Mathematical proofs, spatial reasoning |
| **Creative Tasks** | Punchline VR-CLI, Cat Behavior | Humor generation, roleplay |
| **Web Automation** | Playwright Agent, Accessibility Fixer | Browser control, web improvement |
| **Games** | Pokemon Showdown, Blackjack variants | Strategic decision-making |
| **Education** | ExamCraft, Metric Card Generator | Adaptive teaching, structured generation |
| **Alignment** | Philosophical RLAIF, Conversational DPO | Preference learning, style transfer |

Each environment demonstrates different aspects of the BaseEnv interface and serves as a reference for new contributions.

**Sources:** [environments/community/README.md:47-584]()

## Submission Checklist

Before opening a pull request for a new environment:

- [ ] Environment placed in `environments/community/`
- [ ] Inherits from `BaseEnv` with all required methods implemented
- [ ] Configuration class defined extending `BaseEnvConfig`
- [ ] `config_init()` classmethod provides default configuration
- [ ] `requirements.txt` includes all dependencies
- [ ] README.md with setup instructions and usage examples
- [ ] Tested locally using `process` mode
- [ ] Pre-commit hooks pass (`pre-commit run --all-files`)
- [ ] All imports follow package-relative convention
- [ ] No legal/ethical concerns (see guidelines above)
- [ ] PR uses `environment_pull_request_template.md`
- [ ] Clear description and linked issues in PR

**Sources:** [environments/community/README.md:18-43](), [CONTRIBUTING.md:80-109]()

## Next Steps

For detailed implementation guidance:

- **[Development Environment Setup](#6.1)**: Installing dependencies, configuring tools, preparing for local development
- **[Contributing Environments](#6.2)**: Step-by-step guide to implementing BaseEnv methods, testing, and submission
- **[Testing and Debugging Environments](#6.3)**: Using `process` mode, debugging strategies, validation techniques

For understanding the framework:
- **[BaseEnv Framework](#2.1)**: Detailed documentation of the base class and lifecycle
- **[Configuration System](#2.5)**: Understanding configuration options and inheritance

---

