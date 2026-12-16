<!-- source: DeepWiki mcp.deepwiki.com · repo CJReinforce/PURE · extra page Sandbox Tests · fetched 2026-12-07 -->

# Sandbox Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/sandbox.yml](.github/workflows/sandbox.yml)

</details>



## Purpose and Scope

The Sandbox Tests provide an isolated testing environment for experimental features and development validation within the PURE repository. Unlike the structured E2E tests that validate specific training configurations (see [GSM8K E2E Tests](#4.2.1) and [SFT & LoRA E2E Tests](#4.2.2)), sandbox tests offer a flexible testing space for:

- Experimental features under development
- Rapid prototyping validation
- Integration tests that don't fit into other test categories
- Development-stage code validation before formal E2E integration

These tests run on the same infrastructure as other component tests (see [Component & Unit Tests](#4.3)) but with a more flexible test discovery mechanism that automatically executes all test files in the `tests/sandbox/` directory.

Sources: [.github/workflows/sandbox.yml:1-49]()

## Workflow Architecture

The sandbox testing system is implemented as a GitHub Actions workflow that executes on self-hosted hardware with GPU access.

```mermaid
graph TB
    subgraph "Trigger Events"
        Push["Push to main/v0.2.x<br/>(Python file changes)"]
        PR["Pull Request to main/v0.2.x<br/>(Python file changes)"]
    end
    
    subgraph "Workflow Execution"
        Runner["Self-Hosted Runner<br/>l20-0<br/>(8x L20 GPUs)"]
        Container["verlai/verl Container<br/>vemlp-th2.4.0-cu124-vllm0.6.3-ray2.10-te1.7-v0.0.3"]
    end
    
    subgraph "Environment Setup"
        Proxy["HTTP/HTTPS Proxy<br/>NO_PROXY config"]
        HFTransfer["HF_HUB_ENABLE_HF_TRANSFER=1"]
        GPUAccess["--gpus all<br/>--shm-size=10g"]
    end
    
    subgraph "Installation Steps"
        Checkout["Checkout Repository<br/>actions/checkout@v4.2.2<br/>fetch-depth: 0"]
        InstallDeps["Install Dependencies<br/>hf_transfer<br/>.[test,prime]<br/>vllm==0.5.4"]
    end
    
    subgraph "Test Execution"
        PyTest["pytest -s -x .<br/>in tests/sandbox/"]
        TestDiscovery["Automatic Test Discovery<br/>(all test_*.py files)"]
    end
    
    Push --> Runner
    PR --> Runner
    Runner --> Container
    Container --> Proxy
    Container --> HFTransfer
    Container --> GPUAccess
    
    GPUAccess --> Checkout
    Checkout --> InstallDeps
    InstallDeps --> PyTest
    PyTest --> TestDiscovery
```

**Workflow Execution Flow**: The sandbox workflow triggers on Python file changes to main or v0.2.x branches, executes on the l20-0 self-hosted runner with 8 L20 GPUs, uses the verlai/verl container image, and runs pytest with automatic test discovery in the sandbox directory.

Sources: [.github/workflows/sandbox.yml:1-49]()

## Trigger Conditions

The sandbox workflow activates based on specific file changes and branch targets:

| Trigger Type | Branch | Path Filters |
|-------------|--------|--------------|
| `push` | `main`, `v0.2.x` | `**/*.py`, `.github/workflows/sandbox.yml` |
| `pull_request` | `main`, `v0.2.x` | `**/*.py`, `.github/workflows/sandbox.yml` |

**Key Characteristics:**
- **File Pattern**: Monitors all Python files throughout the repository (`**/*.py`)
- **Workflow Self-Monitoring**: Triggers when the workflow file itself changes
- **Branch Restriction**: Only main development branches, not feature branches
- **Permissions**: Read-only content access (`contents: read`)

This configuration ensures sandbox tests run frequently during active development while maintaining security boundaries.

Sources: [.github/workflows/sandbox.yml:3-23]()

## Execution Environment

The sandbox tests execute in a controlled environment with specific configurations for reproducibility and GPU access.

```mermaid
graph LR
    subgraph "Container Image"
        BaseImage["verlai/verl:vemlp-th2.4.0-cu124-vllm0.6.3-ray2.10-te1.7-v0.0.3"]
    end
    
    subgraph "Container Options"
        GPUs["--gpus all<br/>(8x L20 GPU access)"]
        SHM["--shm-size=10g<br/>(Shared memory)"]
    end
    
    subgraph "Environment Variables"
        HTTPProxy["HTTP_PROXY<br/>(from secrets.PROXY_HTTP)"]
        HTTPSProxy["HTTPS_PROXY<br/>(from secrets.PROXY_HTTPS)"]
        NoProxy["NO_PROXY<br/>localhost,127.0.0.1"]
        HFTransfer["HF_HUB_ENABLE_HF_TRANSFER<br/>1"]
    end
    
    subgraph "Runner Infrastructure"
        RunnerLabel["self-hosted, l20-0"]
        Hardware["8x NVIDIA L20 GPUs"]
    end
    
    RunnerLabel --> Hardware
    Hardware --> BaseImage
    BaseImage --> GPUs
    BaseImage --> SHM
    
    HTTPProxy --> BaseImage
    HTTPSProxy --> BaseImage
    NoProxy --> BaseImage
    HFTransfer --> BaseImage
```

**Environment Specifications Table:**

| Component | Configuration | Purpose |
|-----------|--------------|---------|
| **Runner** | `self-hosted, l20-0` | Dedicated GPU hardware pool |
| **GPUs** | 8x NVIDIA L20 | Full GPU access for testing |
| **Container Image** | `verlai/verl:vemlp-th2.4.0-cu124-vllm0.6.3-ray2.10-te1.7-v0.0.3` | PyTorch 2.4.0, CUDA 12.4, vLLM 0.6.3, Ray 2.10, TE 1.7 |
| **Shared Memory** | 10GB | Enables multi-process GPU operations |
| **Proxy Config** | HTTP/HTTPS via secrets | Corporate network traversal |
| **HF Transfer** | Enabled (`HF_HUB_ENABLE_HF_TRANSFER=1`) | Optimized Hugging Face downloads |
| **Local Access** | `NO_PROXY: localhost,127.0.0.1` | Bypass proxy for local connections |

Sources: [.github/workflows/sandbox.yml:27-35]()

## Installation and Dependency Management

The sandbox environment requires specific dependencies beyond the base container image:

```mermaid
graph TD
    subgraph "Checkout Phase"
        CheckoutAction["actions/checkout@11bd71901bbe5b1630ceea73d27597364c9af683"]
        FetchDepth["fetch-depth: 0<br/>(complete git history)"]
    end
    
    subgraph "Installation Phase"
        HFTransferPkg["pip3 install hf_transfer"]
        PureRepo["pip3 install -e .[test,prime]"]
        VLLMOverride["pip3 install vllm==0.5.4"]
    end
    
    subgraph "Installed Components"
        TestDeps["Test Dependencies<br/>(pytest, etc.)"]
        PrimeDeps["Prime Dependencies<br/>(experimental features)"]
        HFTransferLib["hf_transfer library"]
        VLLMVersion["vLLM 0.5.4<br/>(downgrade from 0.6.3)"]
    end
    
    CheckoutAction --> FetchDepth
    FetchDepth --> HFTransferPkg
    HFTransferPkg --> HFTransferLib
    HFTransferPkg --> PureRepo
    
    PureRepo --> TestDeps
    PureRepo --> PrimeDeps
    PureRepo --> VLLMOverride
    VLLMOverride --> VLLMVersion
```

**Installation Steps:**

1. **Repository Checkout** [.github/workflows/sandbox.yml:37-39]()
   - Uses `actions/checkout@v4.2.2` with SHA pinning for security
   - Fetches complete git history (`fetch-depth: 0`) for version detection

2. **Dependency Installation** [.github/workflows/sandbox.yml:40-44]()
   - **`hf_transfer`**: Optimized Hugging Face Hub transfer library (matches `HF_HUB_ENABLE_HF_TRANSFER=1`)
   - **`-e .[test,prime]`**: Editable install with `test` and `prime` extras for experimental features
   - **`vllm==0.5.4`**: Specific vLLM version override (downgrades from container's 0.6.3)

**vLLM Version Note**: The explicit installation of `vllm==0.5.4` overrides the container's vLLM 0.6.3, suggesting compatibility requirements or specific feature testing needs for sandbox environments.

Sources: [.github/workflows/sandbox.yml:40-44]()

## Test Execution

The sandbox tests use pytest for automatic test discovery and execution:

```mermaid
graph LR
    subgraph "Test Directory"
        SandboxDir["tests/sandbox/"]
        TestFiles["test_*.py files<br/>(pytest discovery)"]
    end
    
    subgraph "PyTest Execution"
        PyTestCmd["pytest -s -x ."]
        FlagS["-s<br/>No capture output<br/>(show prints)"]
        FlagX["-x<br/>Stop on first failure"]
        Discovery[".<br/>(current directory)"]
    end
    
    subgraph "Execution Behavior"
        NoCapture["stdout/stderr visible<br/>in real-time"]
        FailFast["Immediate failure<br/>on first error"]
        AllTests["Run all discovered<br/>test_*.py files"]
    end
    
    SandboxDir --> TestFiles
    TestFiles --> PyTestCmd
    PyTestCmd --> FlagS
    PyTestCmd --> FlagX
    PyTestCmd --> Discovery
    
    FlagS --> NoCapture
    FlagX --> FailFast
    Discovery --> AllTests
```

**Test Execution Command:**

```bash
cd tests/sandbox
pytest -s -x .
```

**PyTest Flag Meanings:**

| Flag | Meaning | Purpose |
|------|---------|---------|
| `-s` | `--capture=no` | Disables output capturing; prints appear in real-time for debugging |
| `-x` | `--exitfirst` | Stops execution on first test failure for faster feedback |
| `.` | Current directory | Discovers all `test_*.py` files in `tests/sandbox/` |

**Test Discovery Pattern**: PyTest automatically discovers and executes all files matching the pattern `test_*.py` in the sandbox directory, enabling flexible addition of experimental tests without workflow modifications.

Sources: [.github/workflows/sandbox.yml:45-48]()

## Sandbox Tests vs. Other Test Types

The following table clarifies how sandbox tests differ from other testing workflows in the PURE repository:

| Test Type | Hardware | Purpose | Configuration | Workflow File |
|-----------|----------|---------|---------------|---------------|
| **Sandbox Tests** | 8x L20 GPUs (l20-0) | Experimental features, flexible testing | Automatic discovery in `tests/sandbox/` | `sandbox.yml` |
| **GSM8K E2E** | 8x L20 GPUs (l20-0/l20-1) | Validate 9 training configurations | Specific config files for each test | `e2e_gsm8k.yml` |
| **SFT E2E** | 8x L20 GPUs (l20-0) | Supervised fine-tuning pipeline | Fixed SFT configurations | `e2e_sft.yml` |
| **LoRA E2E** | 8x L20 GPUs (l20-0) | Parameter-efficient training | PEFT/LoRA specific configs | `e2e_lora.yml` |
| **vLLM Tests** | 8x L20 GPUs (l20-0) | Inference engine validation | HF loader, SPMD tests | `vllm.yml` |
| **Model Tests** | 8x L20 GPUs (l20-0) | Compatibility across versions | Multiple transformers/flash_attn versions | `model.yml` |

**Key Distinctions:**
- **Flexibility**: Sandbox tests use automatic test discovery, while E2E tests have explicit configurations
- **Scope**: Sandbox validates experimental code; E2E tests validate production training pipelines
- **vLLM Version**: Sandbox uses vLLM 0.5.4 (downgraded), while other tests use container's 0.6.3
- **Fail-Fast**: Sandbox stops on first failure (`-x`), optimizing for rapid development feedback

For comprehensive E2E validation, see [End-to-End Training Tests](#4.2). For component-specific testing, see [Component & Unit Tests](#4.3).

Sources: [.github/workflows/sandbox.yml:1-49]()

## Integration with CI/CD Pipeline

```mermaid
graph TB
    subgraph "Pre-Commit Checks"
        Format["Code Formatting<br/>yapf_format.yml"]
        Sanity["Sanity Tests<br/>sanity.yml"]
    end
    
    subgraph "Component Tests"
        Dataset["Dataset Tests<br/>dataset.yml"]
        Ray["Ray Tests<br/>ray_test.yml"]
        Model["Model Tests<br/>model.yml"]
        VLLM["vLLM Tests<br/>vllm.yml"]
        Sandbox["Sandbox Tests<br/>sandbox.yml"]
    end
    
    subgraph "E2E Tests"
        GSM8K["GSM8K E2E<br/>e2e_gsm8k.yml"]
        SFT["SFT E2E<br/>e2e_sft.yml"]
        LoRA["LoRA E2E<br/>e2e_lora.yml"]
    end
    
    Format --> Sanity
    Sanity --> Dataset
    Dataset --> Ray
    Ray --> Model
    Model --> VLLM
    VLLM --> Sandbox
    
    Sandbox -.experimental.-> GSM8K
    Sandbox -.experimental.-> SFT
    Sandbox -.experimental.-> LoRA
```

**Pipeline Position**: Sandbox tests execute after core component tests (Dataset, Ray, Model, vLLM) but conceptually represent a parallel experimental track. Features validated in sandbox may later integrate into formal E2E test suites.

**Development Workflow:**
1. Develop experimental feature
2. Add test to `tests/sandbox/test_feature.py`
3. Sandbox workflow automatically discovers and runs test on PR
4. Upon stabilization, migrate test to appropriate E2E workflow

This architecture enables rapid iteration on new features while maintaining comprehensive validation coverage.

Sources: [.github/workflows/sandbox.yml:1-49]()

---

