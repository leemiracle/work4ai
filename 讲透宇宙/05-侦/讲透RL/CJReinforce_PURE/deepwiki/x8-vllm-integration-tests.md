<!-- source: DeepWiki mcp.deepwiki.com · repo CJReinforce/PURE · extra page vLLM Integration Tests · fetched 2026-12-07 -->

# vLLM Integration Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/vllm.yml](.github/workflows/vllm.yml)

</details>



## Purpose and Scope

This document covers the vLLM integration test suite, which validates the integration between the VERL framework and the vLLM inference engine. The tests verify HuggingFace model loading, SPMD (Single Program Multiple Data) functionality, and generation capabilities across multiple GPUs. These tests are executed as part of the CI/CD pipeline to ensure compatibility between VERL and both specific (v0.5.4) and latest versions of vLLM.

For E2E training workflows that use vLLM as part of the actor rollout phase, see [End-to-End Training Tests](#4.2). For model compatibility tests that check flash_attn and transformers versions, see [Model Compatibility Tests](#4.3.2).

## Workflow Architecture

The vLLM integration tests are defined in the `vllm` workflow, which runs on self-hosted L20 GPU infrastructure. The workflow executes three distinct test categories in sequence: HuggingFace loader validation, SPMD functionality testing, and generation testing.

```mermaid
graph TD
    Trigger["Workflow Trigger<br/>Push/PR to main or v0.2.x<br/>Python file changes"]
    Setup["Environment Setup<br/>verlai/verl container<br/>8 L20 GPUs<br/>10GB shared memory"]
    Install["Dependency Installation<br/>hf_transfer<br/>verl[test]<br/>vllm==0.5.4"]
    
    HF_Test["HF Loader Tests<br/>test_vllm_hf_loader.py<br/>8 GPUs"]
    Upgrade["vLLM Upgrade<br/>pip3 install --upgrade vllm"]
    SPMD_Test["SPMD Tests<br/>test_vllm_spmd.py<br/>4 GPUs"]
    Gen_Test["Generation Test<br/>run_gen_qwen05.sh<br/>QWen 0.5B on 4 GPUs"]
    
    Trigger --> Setup
    Setup --> Install
    Install --> HF_Test
    HF_Test --> Upgrade
    Upgrade --> SPMD_Test
    SPMD_Test --> Gen_Test
```

**Workflow Execution Sequence**

| Step | Description | GPUs | vLLM Version |
|------|-------------|------|--------------|
| 1 | HF Loader Tests | 8 | 0.5.4 |
| 2 | SPMD Tests | 4 | Latest |
| 3 | Generation Tests | 4 | Latest |

Sources: [.github/workflows/vllm.yml:1-60]()

## Test Components

### HuggingFace Loader Tests

The HuggingFace loader tests validate that vLLM can correctly load models using the HuggingFace model loader mechanism. These tests run on 8 L20 GPUs using `torchrun` with tensor parallelism.

```mermaid
graph LR
    subgraph "HF Loader Test Execution"
        TorchRun["torchrun<br/>--standalone<br/>--nnodes=1<br/>--nproc_per_node=8"]
        Pytest["pytest -s<br/>test_vllm_hf_loader.py"]
        TestFile["tests/rollout/<br/>test_vllm_hf_loader.py"]
    end
    
    subgraph "Test Environment"
        vLLM054["vLLM 0.5.4"]
        GPUs["8 L20 GPUs"]
        Container["verlai/verl container<br/>CUDA 12.4<br/>PyTorch 2.4.0"]
    end
    
    TorchRun --> Pytest
    Pytest --> TestFile
    vLLM054 -.version.-> TestFile
    GPUs -.hardware.-> TorchRun
    Container -.environment.-> TorchRun
```

The test execution command:
```bash
torchrun --standalone --nnodes=1 --nproc_per_node=8 $(which pytest) -s test_vllm_hf_loader.py
```

This test validates:
- Multi-GPU model loading from HuggingFace Hub
- Tensor parallelism across 8 GPUs
- Model initialization and weight distribution
- Inference compatibility with VERL's actor rollout system

Sources: [.github/workflows/vllm.yml:46-49]()

### SPMD Functionality Tests

SPMD (Single Program Multiple Data) tests validate vLLM's distributed inference capabilities with the latest vLLM version. These tests use 4 GPUs and verify that the same program can be executed across multiple data-parallel processes.

```mermaid
graph TD
    UpgradeStep["pip3 install --upgrade vllm<br/>Install Latest Version"]
    
    subgraph "SPMD Test Execution"
        TorchRun4["torchrun<br/>--standalone<br/>--nnodes=1<br/>--nproc_per_node=4"]
        PytestSPMD["pytest -s<br/>test_vllm_spmd.py"]
        SPMDFile["tests/rollout/<br/>test_vllm_spmd.py"]
    end
    
    subgraph "Test Validation"
        ParallelInf["Parallel Inference<br/>Across 4 GPUs"]
        DataSync["Data Synchronization<br/>Verification"]
        OutputConsist["Output Consistency<br/>Checks"]
    end
    
    UpgradeStep --> TorchRun4
    TorchRun4 --> PytestSPMD
    PytestSPMD --> SPMDFile
    SPMDFile --> ParallelInf
    SPMDFile --> DataSync
    SPMDFile --> OutputConsist
```

The SPMD test is executed after upgrading to the latest vLLM version to ensure compatibility with cutting-edge vLLM features:

```bash
pip3 install --upgrade vllm
torchrun --standalone --nnodes=1 --nproc_per_node=4 $(which pytest) -s test_vllm_spmd.py
```

This test validates:
- Distributed inference coordination across 4 GPUs
- SPMD execution model compatibility
- Communication and synchronization between processes
- Forward compatibility with latest vLLM releases

Sources: [.github/workflows/vllm.yml:50-54]()

### Generation Tests

The generation test validates end-to-end text generation using the QWen 0.5B model. This test produces actual generation output and saves it to a parquet file, which is then cleaned up after validation.

```mermaid
graph LR
    subgraph "Generation Test Flow"
        GenScript["run_gen_qwen05.sh<br/>Generation Script"]
        NumGPU["Argument: 4<br/>Number of GPUs"]
        Output["Output File<br/>~/data/gen/<br/>qwen_05_gen_test.parquet"]
    end
    
    subgraph "Test Execution"
        QWen["QWen 0.5B Model<br/>Text Generation"]
        Validate["Output Validation<br/>Parquet Format"]
        Cleanup["Cleanup<br/>rm output file"]
    end
    
    GenScript --> NumGPU
    GenScript --> QWen
    QWen --> Output
    Output --> Validate
    Validate --> Cleanup
```

The generation test command:
```bash
bash ./run_gen_qwen05.sh 4 $HOME/data/gen/qwen_05_gen_test.parquet
rm -rf $HOME/data/gen/qwen_05_gen_test.parquet
```

This test validates:
- Full generation pipeline with QWen 0.5B model
- Multi-GPU generation on 4 GPUs
- Parquet output format compatibility
- Generation quality and format correctness

**Generation Script Parameters**

| Parameter | Value | Description |
|-----------|-------|-------------|
| GPU Count | 4 | Number of GPUs for distributed generation |
| Output Path | `~/data/gen/qwen_05_gen_test.parquet` | Parquet file for generated text |

Sources: [.github/workflows/vllm.yml:55-59]()

## Execution Environment

The vLLM tests execute in a specialized container environment with comprehensive ML stack integration and GPU access.

```mermaid
graph TB
    subgraph "Hardware Layer"
        Runner["Self-Hosted Runner<br/>l20-0"]
        GPUs["8x L20 GPUs<br/>--gpus all"]
        SHM["Shared Memory<br/>10GB<br/>--shm-size=10g"]
    end
    
    subgraph "Container Environment"
        Image["verlai/verl:vemlp-th2.4.0-cu124-<br/>vllm0.6.3-ray2.10-te1.7-v0.0.3"]
        PyTorch["PyTorch 2.4.0"]
        CUDA["CUDA 12.4"]
        vLLMBase["vLLM 0.6.3<br/>Base Version"]
        Ray["Ray 2.10"]
        TE["Transformer Engine 1.7"]
    end
    
    subgraph "Network Configuration"
        Proxy["Corporate Proxy<br/>HTTP_PROXY<br/>HTTPS_PROXY"]
        NoProxy["NO_PROXY<br/>localhost,127.0.0.1"]
        HFTransfer["HF_HUB_ENABLE_HF_TRANSFER=1<br/>Fast Model Downloads"]
    end
    
    subgraph "Test Dependencies"
        HFT["hf_transfer<br/>pip3 install"]
        VERLTest["verl[test]<br/>pip3 install -e ."]
        vLLM054["vLLM 0.5.4<br/>pip3 install"]
        vLLMLatest["Latest vLLM<br/>pip3 install --upgrade"]
    end
    
    Runner --> GPUs
    Runner --> SHM
    Runner --> Image
    Image --> PyTorch
    Image --> CUDA
    Image --> vLLMBase
    Image --> Ray
    Image --> TE
    
    Proxy -.configures.-> Runner
    NoProxy -.configures.-> Runner
    HFTransfer -.enables.-> Runner
    
    HFT --> VERLTest
    VERLTest --> vLLM054
    vLLM054 --> vLLMLatest
```

**Environment Variables**

| Variable | Value | Purpose |
|----------|-------|---------|
| `HTTP_PROXY` | `${{ secrets.PROXY_HTTP }}` | Corporate HTTP proxy |
| `HTTPS_PROXY` | `${{ secrets.PROXY_HTTPS }}` | Corporate HTTPS proxy |
| `NO_PROXY` | `localhost,127.0.0.1` | Proxy exclusion list |
| `HF_HUB_ENABLE_HF_TRANSFER` | `1` | Enable fast HuggingFace downloads |

**Container Specifications**

| Component | Version/Value |
|-----------|---------------|
| Base Image | `verlai/verl:vemlp-th2.4.0-cu124-vllm0.6.3-ray2.10-te1.7-v0.0.3` |
| GPU Access | All GPUs (`--gpus all`) |
| Shared Memory | 10GB (`--shm-size=10g`) |
| PyTorch | 2.4.0 |
| CUDA | 12.4 |
| vLLM (Base) | 0.6.3 |
| Ray | 2.10 |
| Transformer Engine | 1.7 |

Sources: [.github/workflows/vllm.yml:28-36]()

## Version Testing Strategy

The vLLM test workflow implements a dual-version testing strategy to ensure both stability and forward compatibility with vLLM development.

```mermaid
graph TD
    subgraph "Phase 1: Stable Version Testing"
        Install054["Install vLLM 0.5.4<br/>pip3 install vllm==0.5.4"]
        HFLoader["HF Loader Tests<br/>8 GPUs<br/>test_vllm_hf_loader.py"]
    end
    
    subgraph "Phase 2: Latest Version Testing"
        Upgrade["Upgrade to Latest<br/>pip3 install --upgrade vllm"]
        SPMDTest["SPMD Tests<br/>4 GPUs<br/>test_vllm_spmd.py"]
        GenTest["Generation Tests<br/>4 GPUs<br/>run_gen_qwen05.sh"]
    end
    
    subgraph "Testing Rationale"
        Stable["Stable Version<br/>Known compatibility<br/>Regression detection"]
        Latest["Latest Version<br/>Forward compatibility<br/>New feature validation"]
    end
    
    Install054 --> HFLoader
    HFLoader --> Upgrade
    Upgrade --> SPMDTest
    SPMDTest --> GenTest
    
    Install054 -.validates.-> Stable
    Upgrade -.validates.-> Latest
```

**Version Testing Matrix**

| Test Phase | vLLM Version | Tests Executed | GPU Count | Purpose |
|------------|--------------|----------------|-----------|---------|
| Phase 1 | 0.5.4 (Stable) | `test_vllm_hf_loader.py` | 8 | Validate stable HF loader functionality |
| Phase 2 | Latest (Rolling) | `test_vllm_spmd.py` | 4 | Validate SPMD with latest features |
| Phase 2 | Latest (Rolling) | `run_gen_qwen05.sh` | 4 | Validate generation with latest version |

**Testing Philosophy**

The dual-version approach provides:

1. **Regression Detection**: Testing against vLLM 0.5.4 ensures that known-good functionality remains stable
2. **Forward Compatibility**: Testing against the latest vLLM version catches breaking changes early
3. **Feature Validation**: Latest version testing validates new vLLM features that may benefit VERL
4. **Incremental Risk**: HF loader tests run on stable version first before upgrading, reducing risk of cascading failures

Sources: [.github/workflows/vllm.yml:41-54]()

## Trigger Conditions

The vLLM test workflow is triggered automatically under specific conditions to balance test coverage with resource utilization.

```mermaid
graph TD
    subgraph "Trigger Events"
        PushMain["Push to main"]
        PushV02["Push to v0.2.x"]
        PRMain["Pull Request to main"]
        PRV02["Pull Request to v0.2.x"]
    end
    
    subgraph "Path Filters"
        PythonFiles["**/*.py<br/>Any Python file change"]
        WorkflowFile["vllm.yml<br/>Workflow definition change"]
        ConfigYAML["verl/trainer/config/*.yaml<br/>Configuration changes<br/>(PR only)"]
    end
    
    subgraph "Execution Decision"
        Match["Path Match?"]
        RunTests["Execute vLLM Tests"]
        Skip["Skip Tests"]
    end
    
    PushMain --> Match
    PushV02 --> Match
    PRMain --> Match
    PRV02 --> Match
    
    PythonFiles -.filters.-> Match
    WorkflowFile -.filters.-> Match
    ConfigYAML -.filters PR only.-> Match
    
    Match -->|Yes| RunTests
    Match -->|No| Skip
```

**Trigger Configuration**

| Event Type | Branches | Path Filters |
|------------|----------|--------------|
| Push | `main`, `v0.2.x` | `**/*.py`, `.github/workflows/vllm.yml` |
| Pull Request | `main`, `v0.2.x` | `**/*.py`, `verl/trainer/config/*.yaml`, `.github/workflows/vllm.yml` |

The path-based filtering ensures that vLLM tests only run when relevant code changes occur, conserving GPU resources while maintaining comprehensive coverage for vLLM-related modifications.

Sources: [.github/workflows/vllm.yml:3-20]()

## Test File Locations

The vLLM integration tests are organized in the repository's test directory structure:

| Test Type | File Path | Description |
|-----------|-----------|-------------|
| HF Loader | `tests/rollout/test_vllm_hf_loader.py` | HuggingFace model loader validation |
| SPMD | `tests/rollout/test_vllm_spmd.py` | SPMD distributed inference tests |
| Generation Script | `tests/generation/run_gen_qwen05.sh` | QWen 0.5B generation test script |

All test files use `pytest` as the test framework with `torchrun` for distributed execution. The `-s` flag enables output capture during test execution for debugging purposes.

Sources: [.github/workflows/vllm.yml:48-58]()

---

