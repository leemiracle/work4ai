<!-- source: DeepWiki mcp.deepwiki.com · repo dynamicslab/hydrogym · page 9 Development and Configuration · fetched 2026-11-13 -->

# Development and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ruff.yml](.github/workflows/ruff.yml)
- [.github/workflows/yapf.yml](.github/workflows/yapf.yml)
- [docs/user_docs/ray.rst](docs/user_docs/ray.rst)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)

</details>



This page provides an overview of the development infrastructure, configuration systems, and tooling that support the HydroGym project. It covers the project structure, dependency management, code quality tools, and development workflows for contributors and advanced users.

For specific installation instructions and dependency details, see [Installation and Dependencies](#9.1). For testing procedures, see [Testing Framework](#9.2). For documentation generation, see [Documentation System](#9.4).

## Project Structure and Configuration

HydroGym uses a modern Python development stack centered around Poetry for dependency management and various automated tools for code quality and continuous integration.

### Dependency Management Architecture

```mermaid
graph TD
    subgraph "Primary Configuration"
        pyproject["pyproject.toml<br/>Poetry Configuration"]
        requirements["requirements.txt<br/>Minimal Dependencies"]
    end
    
    subgraph "Dependency Groups"
        core["Core Dependencies<br/>control, gmsh, gym, torch"]
        dev["Development Tools<br/>ruff, yapf, codespell, pytest"]
        interactive["Interactive Environment<br/>jupyterlab, notebook, seaborn"]
    end
    
    subgraph "External Systems"
        firedrake["Firedrake<br/>Finite Element Library"]
        ray["Ray<br/>Distributed Computing"]
        torch["PyTorch<br/>Machine Learning"]
    end
    
    pyproject --> core
    pyproject --> dev
    pyproject --> interactive
    requirements --> core
    
    core --> firedrake
    core --> ray
    core --> torch
    
    style pyproject fill:#e8f5e8
    style dev fill:#fff3e0
```

The project uses Poetry as the primary dependency manager, with [pyproject.toml:43-49]() defining core dependencies including `control`, `gmsh`, `gym`, and `torch`. Development dependencies are organized into separate groups for development tools [pyproject.toml:51-57]() and interactive environments [pyproject.toml:59-68]().

Sources: [pyproject.toml:1-86](), [requirements.txt:1-7]()

## Code Quality and Development Tools

### Automated Code Quality Pipeline

```mermaid
graph LR
    subgraph "Development Tools"
        ruff["Ruff<br/>Linting & Import Sorting"]
        yapf["YAPF<br/>Code Formatting"]
        codespell["Codespell<br/>Spell Checking"]
        pytest["Pytest<br/>Testing Framework"]
    end
    
    subgraph "Configuration"
        ruff_config["[tool.ruff]<br/>Line length: 120"]
        yapf_config["[tool.yapf]<br/>Based on yapf style"]
        codespell_config["[tool.codespell]<br/>Skip: svg, ipynb"]
    end
    
    subgraph "CI/CD Triggers"
        push["Push Events"]
        pr["Pull Requests"]
    end
    
    ruff --> ruff_config
    yapf --> yapf_config
    codespell --> codespell_config
    
    push --> ruff
    push --> yapf
    pr --> ruff
    pr --> yapf
    
    style ruff fill:#e1f5fe
    style yapf fill:#f3e5f5
```

The project enforces code quality through automated tools configured in [pyproject.toml:70-82](). Ruff handles linting with a 120-character line length [pyproject.toml:74](), while YAPF provides consistent code formatting [pyproject.toml:70-71](). Codespell checks for spelling errors while skipping binary files [pyproject.toml:80-81]().

Sources: [pyproject.toml:70-82](), [.github/workflows/ruff.yml:1-26](), [.github/workflows/yapf.yml:1-23]()

## Continuous Integration Infrastructure

### GitHub Actions Workflow

```mermaid
graph TD
    subgraph "CI Triggers"
        push_event["Push to Repository"]
        pr_event["Pull Request"]
    end
    
    subgraph "Ruff Workflow"
        ruff_setup["Setup Python 3.10<br/>Install ruff, codespell, tomli"]
        ruff_check["ruff check ."]
        spell_check["codespell --toml pyproject.toml"]
    end
    
    subgraph "YAPF Workflow"
        yapf_setup["Setup Python 3.10<br/>Install yapf, toml"]
        yapf_format["yapf --diff --recursive ."]
    end
    
    push_event --> ruff_setup
    pr_event --> ruff_setup
    push_event --> yapf_setup
    pr_event --> yapf_setup
    
    ruff_setup --> ruff_check
    ruff_check --> spell_check
    
    yapf_setup --> yapf_format
    
    style ruff_check fill:#e1f5fe
    style yapf_format fill:#f3e5f5
```

The CI system uses GitHub Actions with workflows for both linting [.github/workflows/ruff.yml:1-26]() and formatting [.github/workflows/yapf.yml:1-23](). Both workflows target Python 3.10 [.github/workflows/ruff.yml:10]() and trigger on push events and pull requests [.github/workflows/ruff.yml:3]().

Sources: [.github/workflows/ruff.yml:1-26](), [.github/workflows/yapf.yml:1-23]()

## Distributed Computing Configuration

### Ray Cluster Setup

```mermaid
graph TB
    subgraph "Ray Cluster Architecture"
        head_node["Head Node<br/>ray start --head"]
        worker_nodes["Worker Nodes<br/>ray start --address=HEAD_IP"]
    end
    
    subgraph "Python Integration"
        ray_init["ray.init(address=HEAD_IP)"]
        hydrogym_env["HydroGym Environment"]
    end
    
    subgraph "Resource Requirements"
        cpu_intensive["CPU-Intensive Workloads"]
        parallel_agents["Parallel RL Agents"]
    end
    
    subgraph "Environment Consistency"
        same_python["Same Python Environment"]
        same_deps["Same Dependencies"]
        same_libs["Same Libraries"]
    end
    
    head_node --> worker_nodes
    worker_nodes --> ray_init
    ray_init --> hydrogym_env
    
    hydrogym_env --> cpu_intensive
    cpu_intensive --> parallel_agents
    
    same_python --> head_node
    same_deps --> head_node
    same_libs --> head_node
    same_python --> worker_nodes
    same_deps --> worker_nodes
    same_libs --> worker_nodes
    
    style head_node fill:#e8f5e8
    style cpu_intensive fill:#fff3e0
```

HydroGym's distributed computing relies on Ray clusters configured for CPU-intensive workloads [docs/user_docs/ray.rst:11-12](). The setup requires environment consistency across all nodes [docs/user_docs/ray.rst:22-23]() and proper network configuration for head-worker communication [docs/user_docs/ray.rst:24-35]().

Sources: [docs/user_docs/ray.rst:1-45]()

## Project Metadata and Distribution

### Package Configuration

| Configuration | Value | Purpose |
|---------------|-------|---------|
| **Name** | `hydrogym` | Package identifier [pyproject.toml:2]() |
| **Version** | `0.1.2.3` | Development version [pyproject.toml:3]() |
| **Python Version** | `^3.10` | Minimum Python requirement [pyproject.toml:48]() |
| **License** | `MIT` | Open source license [pyproject.toml:13]() |
| **Status** | `Pre-Alpha` | Development maturity [pyproject.toml:16]() |

The project is configured as a scientific computing package targeting reinforcement learning and computational fluid dynamics [pyproject.toml:23-26](). The package includes comprehensive metadata for PyPI distribution [pyproject.toml:28-35]() and uses Poetry's modern build system [pyproject.toml:83-85]().

## Development Workflow

### Tool Configuration Summary

```mermaid
graph LR
    subgraph "Code Quality Tools"
        ruff_tool["Ruff<br/>E, F rules<br/>Ignore: F401, E731"]
        yapf_tool["YAPF<br/>yapf base style"]
        codespell_tool["Codespell<br/>Skip: svg, ipynb"]
    end
    
    subgraph "Development Process"
        local_dev["Local Development"]
        commit["Commit Changes"]
        ci_check["CI Validation"]
    end
    
    subgraph "Quality Gates"
        lint_pass["Linting Pass"]
        format_pass["Format Check"]
        spell_pass["Spell Check"]
    end
    
    local_dev --> commit
    commit --> ci_check
    
    ci_check --> lint_pass
    ci_check --> format_pass
    ci_check --> spell_pass
    
    ruff_tool --> lint_pass
    yapf_tool --> format_pass
    codespell_tool --> spell_pass
    
    style ci_check fill:#e1f5fe
    style lint_pass fill:#e8f5e8
```

The development workflow enforces quality through automated tooling configured in [pyproject.toml:73-81](). Ruff linting allows specific error types while ignoring unused imports and lambda assignments [pyproject.toml:76-78](). The CI system validates all changes through comprehensive checks before integration.

Sources: [pyproject.toml:73-81](), [.github/workflows/ruff.yml:22-26](), [.github/workflows/yapf.yml:22-23]()

---

