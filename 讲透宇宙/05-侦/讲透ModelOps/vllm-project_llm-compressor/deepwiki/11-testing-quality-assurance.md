<!-- source: DeepWiki mcp.deepwiki.com · repo vllm-project/llm-compressor · page 11 Testing & Quality Assurance · fetched 2026-11-28 -->

# Testing & Quality Assurance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/e2e/e2e_utils.py](tests/e2e/e2e_utils.py)
- [tests/e2e/moe_configs/fp8_dynamic_moe.yaml](tests/e2e/moe_configs/fp8_dynamic_moe.yaml)
- [tests/e2e/test_vllm.py](tests/e2e/test_vllm.py)
- [tests/lmeval/run_lmeval.py](tests/lmeval/run_lmeval.py)
- [tests/lmeval/test_lmeval.py](tests/lmeval/test_lmeval.py)
- [tests/testing_utils.py](tests/testing_utils.py)

</details>



## Purpose and Scope

This page documents the testing infrastructure and quality assurance practices used in `llm-compressor`, including test organization, pytest markers, CI/CD workflows, end-to-end validation, and performance recovery guarantees. The testing suite validates compression algorithms across diverse hardware platforms, ensuring that post-training quantization and sparsity maintain model accuracy and seamless vLLM integration.

For detailed information, refer to the child pages:
- [Test Structure & Markers](#11.1)
- [End-to-End Testing](#11.2)
- [CI/CD Workflows](#11.3)

---

## Test Organization & Markers

The testing infrastructure relies on `pytest` and custom decorators defined in `tests/testing_utils.py` to gate test execution based on hardware availability and testing cadences. Tests are structured around unit validations, integration tests, and end-to-end evaluation harnesses [tests/testing_utils.py:29-158]().

The `BaseTestConfig` and `TestConfig` classes (defined in `tests/testing_utils.py` and `tests/lmeval/test_lmeval.py`) manage metadata such as model identifiers, quantization schemes, recipes, and test cadences (`commit`, `nightly`, `weekly`, `release`) [tests/testing_utils.py:29-44](), [tests/lmeval/test_lmeval.py:48-63]().

**Natural Language to Code: Test Gating Logic (`BaseTestConfig`, `TestLMEval`, `requires_gpu`)**
```mermaid
graph TB
    TestExec["Test Execution Request"]
    CheckGPU["requires_gpu decorator tests/testing_utils.py"]
    GPUAvail{"torch.accelerator.device_count() >= n?"}
    CheckCadence["Cadence Check TestLMEval.set_up()"]
    CadenceMatch{"CADENCE env == config.cadence?"}
    RunTest["Run Test Body"]
    SkipTest["pytest.skip()"]
    
    TestExec --> CheckGPU
    CheckGPU --> GPUAvail
    GPUAvail -->|Yes| CheckCadence
    GPUAvail -->|No| SkipTest
    
    CheckCadence --> CadenceMatch
    CadenceMatch -->|Yes| RunTest
    CadenceMatch -->|No| SkipTest
```

For details, see [Test Structure & Markers](#11.1).

Sources: [tests/testing_utils.py:29-158](), [tests/lmeval/test_lmeval.py:48-63]()

---

## End-to-End Testing

End-to-end tests validate the complete workflow from raw uncompressed models to compressed checkpoints and serving execution. The `TestvLLM` class (`tests/e2e/test_vllm.py`) exercises the `oneshot`, `model_free_ptq`, and `convert_checkpoint` pathways, validating output via sanity prompts and uploading verified artifacts to the Hugging Face Hub [tests/e2e/test_vllm.py:62-145]().

Concurrently, the `TestLMEval` class (`tests/lmeval/test_lmeval.py`) performs recovery testing using `lm-evaluation-harness`. It compares compressed model accuracy against base model metrics cached via `LMEVAL_CACHE_FILE` to ensure accuracy retention thresholds are met [tests/testing_utils.py:20-27](), [tests/lmeval/test_lmeval.py:77-101]().

**Natural Language to Code: Recovery Validation Flow (`TestLMEval`, `run_oneshot_for_e2e_testing`, `LMEVAL_CACHE_FILE`)**
```mermaid
sequenceDiagram
    participant T as TestLMEval tests/lmeval/test_lmeval.py
    participant C as LMEVAL_CACHE_FILE tests/testing_utils.py
    participant L as lm_eval_subprocess tests/lmeval/run_lmeval.py
    participant O as oneshot tests/e2e/e2e_utils.py

    T->>C: Check for cached base results
    alt Cache Miss
        T->>L: Evaluate Base Model
        L-->>T: Base Metrics
        T->>C: Store Base Metrics
    else Cache Hit
        C-->>T: Load Base Metrics
    end
    T->>O: Apply Compression run_oneshot_for_e2e_testing
    O-->>T: Compressed Model
    T->>L: Evaluate Compressed Model
    L-->>T: Compressed Metrics
    T->>T: Validate Recovery recovery_threshold
```

For details, see [End-to-End Testing](#11.2).

Sources: [tests/e2e/test_vllm.py:62-145](), [tests/lmeval/test_lmeval.py:77-101](), [tests/testing_utils.py:20-27]()

---

## CI/CD Workflows

Automated testing runs through GitHub Actions and Buildkite pipelines. These pipelines orchestrate execution across high-performance GPU nodes (such as H100 and L4) and Intel XPU runners, gating runs using PR labels, change detection filters, and cadence configurations.

For details, see [CI/CD Workflows](#11.3).

Sources: [.buildkite/pipeline.yml:1-30]()

---

