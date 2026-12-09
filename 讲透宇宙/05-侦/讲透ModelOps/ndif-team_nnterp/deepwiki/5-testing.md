<!-- source: DeepWiki mcp.deepwiki.com · repo ndif-team/nnterp · page 5 Testing · fetched 2026-11-28 -->

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [docs/developing/eproperty-internals.md](docs/developing/eproperty-internals.md)
- [docs/developing/testing.md](docs/developing/testing.md)
- [docs/usage/attention-interior.md](docs/usage/attention-interior.md)
- [docs/usage/loading.md](docs/usage/loading.md)
- [nnterp/components/eproperty.py](nnterp/components/eproperty.py)
- [site/docs/guide/loading.md](site/docs/guide/loading.md)
- [site/docs/guide/values/attention.md](site/docs/guide/values/attention.md)
- [tests/conftest.py](tests/conftest.py)
- [tests/families/test_llama.py](tests/families/test_llama.py)
- [tests/families/test_ministral3.py](tests/families/test_ministral3.py)
- [tests/families/test_mistral.py](tests/families/test_mistral.py)
- [tests/families/test_qwen2.py](tests/families/test_qwen2.py)
- [tests/test_tensor_parallel.py](tests/test_tensor_parallel.py)
- [tests/tp_worker.py](tests/tp_worker.py)

</details>



The `nnterp` test suite is designed to ensure the correctness and consistency of the standardized interface across various transformer models. It employs a strategy of using tiny, pinned checkpoints, shared test suites for common assertions, and per-family test modules for specific model behaviors. This approach guarantees that every statement made about a standard value in the documentation is verifiable through executable tests.

## Test Suite Strategy

The testing strategy is built around three core principles:

1.  **Tiny Checkpoints**: Each family is tested against a small, pinned checkpoint from Hugging Face Hub. This ensures fast test execution and consistent results, as model weights and configurations remain fixed.
2.  **Shared Test Suites**: Common behaviors and contracts expected from all `StandardizedTransformer` models are defined in shared test suites. This reduces duplication and enforces a consistent API.
3.  **Per-Family Test Modules**: Each model family has its own test module that subclasses the shared suites and provides family-specific configurations and additional tests for unique quirks or features.

This structure allows for comprehensive coverage while maintaining manageability and efficiency.

## Running Tests

Tests can be run using `pytest` from the repository root. It's recommended to set `HF_HUB_OFFLINE=1` to prevent tests from hitting the Hugging Face Hub, as all checkpoints are cached locally after the first run.

```bash
cd nnterp
export HF_HUB_OFFLINE=1
pytest
pytest tests/families/test_gpt2.py -q
pytest tests/test_registry.py -q
pytest "tests/families/test_gpt2.py::TestGPT2::test_contribution_identity" -q -x
```
Sources: [docs/developing/testing.md:20-26]()

The `tests/conftest.py` file ensures that `nnsight` is imported before any `transformers` submodule in every test process, which is crucial to avoid segfaults on the development stack [tests/conftest.py:1-2]().

## Family Test Suites

The core of the family-specific testing resides in `tests/families/suite.py` and `tests/families/vision_suite.py`. These files define base classes, `FamilySuite` and `VisionSuite` respectively, which establish a contract for all family tests.

### `FamilySuite` Contract

`FamilySuite` defines a set of class attributes that each family's test class must set, such as `REPO` (the checkpoint ID), `FAMILY` (the expected family module), and `NATIVE` (a mapping of standard paths to native paths) [docs/developing/testing.md:60-79](). It also includes attributes for expected unavailable values (`EXPECTED_UNAVAILABLE`), specific model behaviors (e.g., `REFUSES_IN_PLACE_QKV`, `ATTENTION_SINK`), and load arguments (`LOAD_KWARGS`).

Each method in `FamilySuite` asserts a specific aspect of the `nnterp` contract, covering:
*   **Names**: Verifying that standard names alias native envoys correctly, and that every layer is renamed [docs/developing/testing.md:89-99]().
*   **Availability**: Checking that `model.support()` accurately reports value availability and reasons for unavailability [docs/developing/testing.md:101-106]().
*   **Boundary Values**: Asserting the correctness of `layer_output`, `attention_output`, `mlp_output`, and other key boundary values [docs/developing/testing.md:108-112]().

For a detailed breakdown of `FamilySuite` and its methods, see [Family Test Suites](#5.1).

### Per-Family Test Modules

Each family (e.g., Llama, GPT-2, Mistral) has a dedicated test file (e.g., `tests/families/test_llama.py`, `tests/families/test_gpt2.py`) that subclasses `FamilySuite` (or `VisionSuite` for vision models). These modules configure the class attributes and can add specific tests for unique family behaviors.

For example, `tests/families/test_llama.py` defines `TestLlama` and `TestLlavaVision` classes, each setting its `REPO`, `FAMILY`, and `NATIVE` attributes [tests/families/test_llama.py:14-17](). Vision-language models like Llava also have specific tests for their vision tower and projector components [tests/families/test_llama.py:37-55]().

## vLLM and Specialized Tests

Beyond the core family tests, `nnterp` includes specialized test suites for `vLLM` integration, tensor parallelism, and core library components.

### vLLM Tests

The `vLLM` integration has its own runner and suite to ensure that `StandardizedVLLM` behaves as expected, particularly concerning prefill and decode phases, and the availability of values in a vLLM context.

### Tensor-Parallel Tests

Tensor parallelism is tested to ensure that values split across multiple devices (e.g., attention heads, MLP neurons) are correctly gathered on read and split back on write. The `tests/test_tensor_parallel.py` module launches worker processes (`tests/tp_worker.py`) to compare results between single-process and tensor-parallel runs [tests/test_tensor_parallel.py:1-8](). This verifies that `EProperty.piece_axis` correctly handles distributed values [nnterp/components/eproperty.py:7-9]().

### Registry, Order, and Base Tests

Tests for the `nnterp` registry (`tests/test_registry.py`), forward order tracking (`nnterp/order.py`), and base `EProperty` functionality (`tests/test_base.py`) ensure the foundational elements of the library are robust. These tests cover aspects like family resolution, `EProperty` descriptor behavior, and the correct tracking of module execution order.

### Encyclopedia Build Test

A dedicated test verifies the integrity and functionality of the model encyclopedia build process, ensuring that entries are correctly generated and the static site is consistent.

For more details on `vLLM` and other specialized tests, see [vLLM and Specialized Tests](#5.2).

## Test Suite Overview

The following diagram illustrates the high-level structure of the `nnterp` test suite.

```mermaid
graph TD
    A["pytest (Test Runner)"] --> B["tests/conftest.py (Global Setup)"]
    B --> C["Family Test Suites"]
    B --> D["Specialized Tests"]

    C --> C1["tests/families/suite.py (FamilySuite)"]
    C --> C2["tests/families/vision_suite.py (VisionSuite)"]
    C --> C3["Per-Family Test Modules"]

    C3 --> C3a["tests/families/test_llama.py"]
    C3 --> C3b["tests/families/test_gpt2.py"]
    C3 --> C3c["... (other families)"]

    D --> D1["tests/vllm_families/ (vLLM Tests)"]
    D --> D2["tests/test_tensor_parallel.py (Tensor-Parallel)"]
    D --> D3["tests/test_registry.py (Registry)"]
    D --> D4["tests/test_base.py (EProperty/Base)"]
    D --> D5["tests/test_order.py (Forward Order)"]
    D --> D6["tests/test_encyclopedia_build.py (Encyclopedia)"]

    C1 -- "Subclasses" --> C3a
    C1 -- "Subclasses" --> C3b
    C2 -- "Subclasses" --> C3a
```
**Diagram: nnterp Test Suite Structure**
Sources: [docs/developing/testing.md:52-58](), [tests/families/test_llama.py:14-17](), [tests/test_tensor_parallel.py:1-8]()

This diagram shows how `pytest` orchestrates the tests, with `conftest.py` providing global setup. The main branches are "Family Test Suites" and "Specialized Tests". Family tests are built upon `FamilySuite` and `VisionSuite`, which are then subclassed by individual family test modules. Specialized tests cover specific functionalities like vLLM, tensor parallelism, and core library components.

---

