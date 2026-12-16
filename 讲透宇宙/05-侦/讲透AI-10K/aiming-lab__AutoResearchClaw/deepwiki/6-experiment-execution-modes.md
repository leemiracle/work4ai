<!-- source: DeepWiki mcp.deepwiki.com · repo aiming-lab/AutoResearchClaw · page 6 Experiment Execution Modes · fetched 2026-11-19 -->

# Experiment Execution Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [researchclaw/config.py](researchclaw/config.py)
- [researchclaw/experiment/colab_sandbox.py](researchclaw/experiment/colab_sandbox.py)
- [researchclaw/experiment/docker_sandbox.py](researchclaw/experiment/docker_sandbox.py)
- [researchclaw/experiment/factory.py](researchclaw/experiment/factory.py)
- [researchclaw/experiment/runner.py](researchclaw/experiment/runner.py)
- [researchclaw/experiment/ssh_sandbox.py](researchclaw/experiment/ssh_sandbox.py)
- [sentinel.sh](sentinel.sh)
- [tests/test_ssh_and_colab_sandbox.py](tests/test_ssh_and_colab_sandbox.py)

</details>



## Purpose and Scope

This page provides an overview of the experiment execution modes supported by AutoResearchClaw and guidance on selecting the appropriate mode for your research needs. The execution engine is designed around an iterative "edit → run → eval → keep/discard" loop [[researchclaw/experiment/runner.py:1-1]]() that allows the system to autonomously improve experimental code through the `ExperimentRunner` [[researchclaw/experiment/runner.py:104-127]]().

For detailed implementation documentation of individual modes, see:
- **[Sandbox Mode](#6.1)** — Local subprocess execution with AST validation and import whitelisting.
- **[Docker Mode](#6.2)** — Containerized execution with a three-phase lifecycle (pip, setup, run) and network policies.
- **[Docker Image and Environment](#6.3)** — Specifications for the `researchclaw/experiment` image including pre-installed ML stacks.
- **[SSH Remote and Colab Execution](#6.4)** — Remote GPU execution via SSH and asynchronous Google Colab integration.
- **[Domain-Specific Agent Sandboxes](#6.5)** — Specialized sandboxes for non-ML domains like Biology (COBRApy), Physics (MadGraph5), and Statistics.

Sources: [[researchclaw/experiment/runner.py:1-15]](), [[researchclaw/config.py:98-108]]()

---

## The Execution Modes

AutoResearchClaw supports several distinct modes for executing experiments, configured via the `experiment.mode` field in `config.yaml` [[researchclaw/config.py:98-108]](). The `create_sandbox` factory initializes the appropriate backend based on this configuration [[researchclaw/experiment/factory.py:18-23]]().

### Mode Comparison Matrix

| Mode | Class / Entity | Execution Environment | Primary Use Case |
|------|----------------|-----------------------|------------------|
| `simulated` | N/A | No execution (LLM mock) | Prototyping pipeline flow |
| `sandbox` | `ExperimentSandbox` | Local Subprocess | Light CPU/GPU experiments |
| `docker` | `DockerSandbox` | Local Container | Isolated, reproducible DL |
| `ssh_remote` | `SshRemoteSandbox` | Remote Server (SSH) | Heavy GPU workloads |
| `colab_drive`| `ColabDriveSandbox`| Google Colab (Async) | Free cloud GPU access |
| `collider_agent` | `ColliderAgentSandbox` | Specialized Physics Env | HEP/MadGraph5 simulations |
| `biology_agent` | `BiologyAgentSandbox` | Specialized Biology Env | FBA/metabolic modeling |
| `stat_agent` | `StatAgentSandbox` | Specialized Stat Env | Statistical simulation studies |

### Code Entity Mapping

The following diagram bridges the configuration space to the internal class hierarchy that manages execution.

```mermaid
graph TD
    "ExperimentConfig"["ExperimentConfig (config.py)"]
    "create_sandbox"["create_sandbox (factory.py)"]
    "ExperimentRunner"["ExperimentRunner (runner.py)"]
    
    subgraph "Execution Backends"
        "ExperimentSandbox"["ExperimentSandbox (sandbox.py)"]
        "DockerSandbox"["DockerSandbox (docker_sandbox.py)"]
        "SshRemoteSandbox"["SshRemoteSandbox (ssh_sandbox.py)"]
        "ColabDriveSandbox"["ColabDriveSandbox (colab_sandbox.py)"]
        "DomainAgents"["DomainAgentSandboxes (biology_agent_sandbox.py, etc)"]
    end

    "ExperimentConfig" -->|"mode string"| "create_sandbox"
    "create_sandbox" -->|"returns"| "ExperimentSandbox"
    "create_sandbox" -->|"returns"| "DockerSandbox"
    "create_sandbox" -->|"returns"| "SshRemoteSandbox"
    "create_sandbox" -->|"returns"| "ColabDriveSandbox"
    "create_sandbox" -->|"returns"| "DomainAgents"
    
    "ExperimentRunner" -->|"calls .run()"| "ExperimentSandbox"
    "ExperimentRunner" -->|"calls .run()"| "DockerSandbox"
    "ExperimentRunner" -->|"calls .run()"| "SshRemoteSandbox"
```

**Diagram: Configuration to Code Entity Mapping**  
Sources: [[researchclaw/experiment/factory.py:18-108]](), [[researchclaw/experiment/runner.py:115-117]](), [[researchclaw/config.py:98-108]]()

---

## Mode Descriptions

### Sandbox Mode
The `ExperimentSandbox` executes Python code in a local subprocess [[researchclaw/experiment/factory.py:108-108]](). It uses a `SandboxConfig` that defines `allowed_imports` (e.g., `torch`, `numpy`, `sklearn`) [[researchclaw/config.py:216-227]](). Before execution, code is passed through `CodeValidation` which checks for `DANGEROUS_CALLS` (like `os.system`) and `BANNED_MODULES` (like `subprocess` or `socket`) using AST analysis [[researchclaw/experiment/validator.py:67-117]]().

### Docker Mode
The `DockerSandbox` provides high isolation using a three-phase model: Phase 0 (pip), Phase 1 (setup/datasets), and Phase 2 (experiment) [[researchclaw/experiment/docker_sandbox.py:3-11]](). It supports a `network_policy` (none, setup_only, pip_only, full) to prevent data leakage after the setup phase is complete [[researchclaw/config.py:29-44]](). The `DockerSandbox` class manages GPU passthrough if `gpu_enabled` is set in the configuration [[researchclaw/experiment/factory.py:42-43]]().

### SSH Remote Mode
The `SshRemoteSandbox` connects to a remote host to execute code [[researchclaw/experiment/factory.py:47-61]](). It manages file transfers via `scp` and executes commands via `ssh` [[researchclaw/experiment/ssh_sandbox.py:3-6]](). It can optionally wrap the remote execution inside a Docker container on the target machine if `use_docker` is enabled in `SshRemoteConfig` [[researchclaw/config.py:232-245]]().

### Colab Drive Mode
The `ColabDriveSandbox` enables asynchronous execution on Google Colab by using Google Drive as a communication bridge [[researchclaw/experiment/colab_sandbox.py:3-7]](). It writes tasks to a `pending/` directory and polls a `done/` directory for results [[researchclaw/experiment/colab_sandbox.py:120-136]](). This mode is particularly useful for leveraging free cloud GPUs without maintaining a persistent SSH tunnel [[researchclaw/experiment/colab_sandbox.py:9-12]]().

### Domain-Specific Agent Sandboxes
For specialized scientific fields, ResearchClaw provides dedicated sandboxes that interface with domain-specific tools [[researchclaw/experiment/factory.py:85-101]]():
- **`BiologyAgentSandbox`**: Optimized for metabolic modeling using COBRApy and BIGG database access [[researchclaw/config.py:106-106]]().
- **`ColliderAgentSandbox`**: Tailored for High Energy Physics using MadGraph5 and Magnus [[researchclaw/config.py:105-105]]().
- **`StatAgentSandbox`**: Designed for statistical research, focusing on simulation studies and CI coverage [[researchclaw/config.py:107-107]]().

---

## Execution Lifecycle

The `ExperimentRunner` manages the lifecycle of an experiment, including the iterative refinement loop and result persistence.

```mermaid
graph TD
    "run_loop"["ExperimentRunner.run_loop()"]
    "run_experiment"["ExperimentRunner.run_experiment()"]
    "SandboxProtocol"["SandboxProtocol.run()"]
    "ExperimentResult"["ExperimentResult (dataclass)"]
    "ExperimentHistory"["ExperimentHistory (dataclass)"]
    
    "run_loop" --> "run_experiment"
    "run_experiment" -->|"executes code"| "SandboxProtocol"
    "SandboxProtocol" -->|"returns metrics/logs"| "ExperimentResult"
    "ExperimentResult" -->|"stored in"| "ExperimentHistory"
    
    "ExperimentResult" -->|"improved=True?"| "Keep"["Keep & Update Best"]
    "ExperimentResult" -->|"improved=False?"| "Discard"["Discard/Refine"]
    
    "Keep" --> "Loop"{"More Iterations?"}
    "Discard" --> "Loop"
    "Loop" -->|"Yes"| "run_experiment"
```

**Diagram: Experiment Runner Lifecycle**  
Sources: [[researchclaw/experiment/runner.py:128-183]](), [[researchclaw/experiment/runner.py:19-50]](), [[researchclaw/experiment/runner.py:116-116]]()

### Iteration and Metrics
The runner tracks an `ExperimentHistory` which maintains the `best_result` and `baseline_metric` [[researchclaw/experiment/runner.py:35-50]](). For each run, it calculates if the `primary_metric` has improved compared to the current best [[researchclaw/experiment/runner.py:144-151]]().

- **Time Budget:** Enforced via `time_budget_sec` passed to the sandbox backend [[researchclaw/experiment/runner.py:131-131]]().
- **Git Integration:** If a `git_repo_dir` is provided, the `ExperimentGitManager` creates unique branches for experiments and commits successful iterations [[researchclaw/experiment/runner.py:119-126]](), [[researchclaw/experiment/runner.py:185-200]]().
- **Heartbeat and Sentinel:** The pipeline's health is monitored by `sentinel.sh`, which checks the `heartbeat.json` file and automatically restarts the process if it detects a crash [[sentinel.sh:2-16]]().

Sources: [[researchclaw/experiment/runner.py:19-50]](), [[researchclaw/experiment/runner.py:128-179]](), [[sentinel.sh:57-81]]()

---

## Configuration Reference

The following table maps configuration classes to their respective execution modes.

| Config Class | Mode | Key Fields |
|--------------|------|------------|
| `SandboxConfig` | `sandbox` | `python_path`, `allowed_imports`, `max_memory_mb` |
| `DockerSandboxConfig` | `docker` | `image`, `network_policy`, `gpu_enabled` |
| `SshRemoteConfig` | `ssh_remote` | `host`, `user`, `remote_workdir`, `use_docker` |
| `ColabDriveConfig` | `colab_drive` | `drive_root`, `poll_interval_sec` |

Sources: [[researchclaw/config.py:216-267]]()

---

