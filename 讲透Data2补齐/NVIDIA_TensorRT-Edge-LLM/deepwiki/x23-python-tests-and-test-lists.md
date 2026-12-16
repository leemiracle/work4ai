<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/TensorRT-Edge-LLM · extra page Python Tests and Test Lists · fetched 2026-11-22 -->

# Python Tests and Test Lists

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)

</details>



## Purpose and Scope

This page documents the Python testing infrastructure for TensorRT-Edge-LLM located under the `tests/` directory. It covers Python unit tests (`python-unittests`), integration test definitions (`defs/`), `test_cases` and `test_lists` configuration frameworks used to drive test matrices across different models and hardware targets, and the accuracy evaluation harnesses used to validate inference fidelity against reference frameworks.

[.github/CODEOWNERS:4-6]()

---

## Python Unit Tests (`tests/`)

The Python unit testing suite is built on top of `pytest` and targets the Python bindings, export pipelines, quantization scripts, and experimental frontend components (`tensorrt_edgellm`). These tests execute core validation routines without requiring full engine builds where possible, mocking or utilizing pre-exported artifacts to check configuration parsing, model loading, and CLI correctness.

```
+-------------------------------------------------+
|            "pytest" Test Runner                 |
+-------------------------------------------------+
                         |
                         v
+-------------------------------------------------+
| "tests/python_unittests" Execution Pipeline     |
+-------------------------------------------------+
                         |
         +---------------+---------------+
         |                               |
         v                               v
+-----------------------+       +-----------------------+
| "tensorrt_edgellm"    |       | "llm_loader"          |
| Quantization & Export |       | AutoModel & Registry  |
+-----------------------+       +-----------------------+
```

*Figure 1: Python unit test execution flow linking pytest to tensorrt_edgellm bindings.*

Sources: [.github/CODEOWNERS:4-6]()

---

## Integration Test Definitions (`defs/`)

Integration tests are defined under the `defs/` subdirectory within the test suite. These definitions use structured configuration files and Python scripts to specify end-to-end scenarios, combining model export, engine building via `LLMBuilder` or ONNX-less pathways, and execution through `llm_inference`.

Each definition in `defs/` outlines:
- Target model checkpoints and architectures (e.g., Llama, Qwen, Gemma).
- Precision formats (FP16, FP8, NVFP4, INT4).
- Execution parameters (batch size, sequence length, KV cache settings, and context reuse options).

```
+-------------------------------------------------+
| "defs/" Integration Test Definitions            |
+-------------------------------------------------+
                         |
                         v
+-------------------------------------------------+
| "test_cases" Parameter Matrix Generator         |
+-------------------------------------------------+
                         |
                         v
+-------------------------------------------------+
| "EngineExecutor" & "llm_inference" Execution    |
+-------------------------------------------------+
```

*Figure 2: Integration test definition architecture mapping defs configurations to runtime execution.*

Sources: [.github/CODEOWNERS:1-18]()

---

## Test Cases and Test Lists Configuration

The framework utilizes `test_cases` and `test_lists` configuration files to manage test suites across diverse continuous integration pipelines and development environments. 

- **Test Cases (`test_cases`)**: Define atomic test units specifying a single model configuration, hardware requirement, and expected output criteria.
- **Test Lists (`test_lists`)**: Group multiple `test_cases` into logical suites (e.g., smoke tests, nightly accuracy suites, multi-device tensor parallelism checks) that can be selectively executed by CI workflows.

Sources: [.github/CODEOWNERS:1-18]()

---

## Accuracy Evaluation Harnesses

Accuracy evaluation harnesses compare TensorRT engine outputs against reference implementations (such as HuggingFace Transformers models) to ensure numerical stability and correctness across precision modes (FP8, NVFP4, INT4). 

Key features of the evaluation harnesses include:
- Automated comparison of intermediate activation tensors via listener agents.
- Generation of metrics such as perplexity, BLEU, and ROUGE on standard evaluation datasets.
- Integration with debugging tools like `compare_hf_trt_tensors.py` to isolate divergence points between PyTorch and TensorRT execution paths.

Sources: [.github/CODEOWNERS:4-6]()

---

