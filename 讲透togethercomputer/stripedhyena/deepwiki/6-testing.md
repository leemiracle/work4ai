<!-- source: DeepWiki mcp.deepwiki.com · repo togethercomputer/stripedhyena · page 6 Testing · fetched 2026-12-02 -->

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/test_forward.py](test/test_forward.py)
- [test/test_prefill.py](test/test_prefill.py)

</details>



This document provides an overview of the testing framework and methodology used in the StripedHyena project. It covers the types of tests implemented, their purposes, and how they ensure the correctness and reliability of the model's core functionalities.

## Testing Framework Overview

The StripedHyena project implements a comprehensive testing approach primarily using the pytest framework. The tests focus on verifying the correctness of core model components, ensuring consistent behavior across different execution modes, and validating the numerical stability of optimized implementations.

**Test Types and Their Purposes**

| Test Type | Purpose | Key Test Files |
|-----------|---------|----------------|
| Forward Pass Tests | Verify model produces correct outputs during inference | test_forward.py |
| Backward Pass Tests | Ensure gradients flow correctly for training | test_backward.py |
| Prefill Tests | Validate different prefill mechanisms work correctly | test_prefill.py |
| Numerics Tests | Ensure numerical stability across implementations | test_numerics.py |

The testing architecture is organized to test both individual components (unit tests) and integrated functionality (integration tests):

```mermaid
graph TD
    A["Testing Framework"] --> B["Forward Pass Tests"]
    A --> C["Backward Pass Tests"]
    A --> D["Prefill Tests"]
    A --> E["Numerics Tests"]
    
    B --> F["test_batched_forward"]
    B --> G["test_custom_fftconv_siso"]
    B --> H["test_custom_fftconv_causality"]
    
    D --> I["test_long_prefill"]
    D --> J["test_recurrent_prefill"]
    
    K["Common Test Utilities"] --> L["Config Loading"]
    K --> M["Device Setup"]
    K --> N["Model Initialization"]
    
    F --> N
    G --> N
    H --> N
    I --> N
    J --> N
```

Sources: [test/test_forward.py:1-26](), [test/test_prefill.py:1-11]()

## Common Testing Patterns

Most tests in the StripedHyena project follow a common pattern that includes these key steps:

1. **Configuration loading**: Tests load model configurations from YAML files
2. **Model initialization**: The StripedHyena model is instantiated with the loaded configuration
3. **Precision setting**: Model is converted to the appropriate precision (often bfloat16)
4. **Device placement**: Model is moved to the appropriate device (CPU/GPU)
5. **Test execution**: The specific test functionality is executed
6. **Results verification**: Outputs are compared against expected results or reference implementations

This standard testing flow can be visualized as:

```mermaid
sequenceDiagram
    participant Test as "Test Function"
    participant Config as "Configuration"
    participant Model as "StripedHyena"
    participant Assert as "Verification"
    
    Test->>Config: Load config from YAML
    Config-->>Test: Return config as dotdict
    Test->>Model: Initialize model
    Test->>Model: Set precision (e.g., bfloat16)
    Test->>Model: Move to device (GPU/CPU)
    Test->>Model: Set to eval mode
    Test->>Test: Prepare test inputs
    Test->>Model: Execute forward pass
    Model-->>Test: Return outputs
    Test->>Assert: Verify results with assertions
```

Sources: [test/test_forward.py:27-54](), [test/test_prefill.py:12-87]()

## Forward Pass Testing

The forward pass tests focus on ensuring the model produces correct and consistent outputs during inference. These tests verify:

1. **Batched execution**: Outputs for batched inputs match single-example outputs
2. **Custom kernel correctness**: Optimized implementations match reference implementations
3. **Causal behavior**: Ensuring the model maintains proper causality in sequence processing

### Batched Forward Testing

The `test_batched_forward` function verifies that the model produces identical outputs for the same input, whether processed individually or as part of a batch:

```mermaid
flowchart TD
    A["test_batched_forward"] --> B["Load configuration"]
    B --> C["Initialize model"]
    C --> D["Generate random input_ids"]
    D --> E["Create single example (input_ids_1)"]
    D --> F["Create batch of examples (input_ids_4)"]
    E --> G["Run model on single example"]
    F --> H["Run model on batched examples"]
    G --> I["Compare outputs"]
    H --> I
    I --> J["Assert outputs match exactly"]
```

Sources: [test/test_forward.py:27-54]()

### Custom FFT Convolution Testing

The project includes specialized tests for the custom FFT convolution implementation, which is a critical performance optimization:

1. **SISO Testing**: `test_custom_fftconv_siso` compares the custom FlashFFTConv implementation against a reference implementation for single-input single-output scenarios.

2. **Causality Testing**: `test_custom_fftconv_causality` verifies that the convolution implementation maintains proper causality by ensuring that future inputs don't affect current outputs.

Sources: [test/test_forward.py:57-89]()

## Prefill Testing

Prefill testing is crucial for validating the model's ability to efficiently process long sequences and maintain consistency across different prefill mechanisms.

### Long Sequence Prefill

The `test_long_prefill` function tests the model's ability to handle long sequences (2000 tokens in the test) correctly:

```mermaid
flowchart TD
    A["test_long_prefill"] --> B["Set random seed"]
    B --> C["Load configuration (7b-sh-32k-v1.yml)"]
    C --> D["Set sequence length to 2000"]
    D --> E["Initialize model"]
    E --> F["Convert to bfloat16 precision"]
    F --> G["Move model to device"]
    G --> H["Set model to eval mode"]
    H --> I["Initialize inference params"]
    I --> J["Run forward pass with long sequence"]
    J --> K["Examine outputs"]
```

Sources: [test/test_prefill.py:12-87]()

### FFT vs Recurrence-based Prefill

The `test_recurrent_prefill` function compares two different prefill mechanisms:

1. **FFT-based prefill**: The default approach using FFT for convolution operations
2. **Recurrence-based prefill**: An alternative that uses recurrent computation

The test verifies that both methods produce numerically equivalent results within a specified tolerance:

```mermaid
flowchart TD
    A["test_recurrent_prefill"] --> B["Set random seed"]
    B --> C["Load test configuration"]
    C --> D["Initialize model"]
    D --> E["Run model with FFT-based prefill"]
    E --> F["Save FFT state and logits"]
    F --> G["Switch model to recurrence-based prefill"]
    G --> H["Run model with recurrence-based prefill"]
    H --> I["Save recurrence state and logits"]
    I --> J["Compare states (torch.allclose)"]
    J --> K["Compare logits (torch.allclose)"]
    K --> L["Assert results match within tolerance"]
```

Sources: [test/test_prefill.py:90-234]()

## Testing Coverage

The testing framework covers key components of the StripedHyena model:

```mermaid
graph TD
    subgraph "Testing Framework"
        A["Forward Pass Tests"]
        B["Prefill Tests"]
    end
    
    subgraph "StripedHyena Model"
        C["Embedding Layer"]
        D["AttentionBlock"]
        E["ParallelGatedConvBlock"]
        F["RMSNorm"]
        G["StripedHyena.forward()"]
    end
    
    subgraph "Core Components"
        H["FlashFFTConv"]
        I["Recurrent Prefill"]
        J["FFT-based Prefill"]
    end
    
    A --> G
    A --> H
    B --> I
    B --> J
    
    G --> C
    G --> D
    G --> E
    G --> F
    
    E --> H
    I --> E
    J --> E
```

Sources: [test/test_forward.py:1-118](), [test/test_prefill.py:1-234]()

## Running Tests

Tests can be run using the pytest framework. The verbosity level can be adjusted to display more detailed information during test execution.

Example of running a specific test with verbose output:
```
pytest test/test_prefill.py::test_recurrent_prefill -v
```

The tests include various assertion checks to verify:
- Numerical equivalence (using `torch.allclose` with appropriate tolerances)
- Exact matching (using direct equality comparisons)
- Causality properties (by examining gradients)

Sources: [test/test_prefill.py:135-140](), [test/test_forward.py:53-73]()

## Limitations and Future Improvements

While the current testing framework is comprehensive, potential areas for improvement include:

1. **Parametrized testing**: As noted by the TODO comment in `test_forward.py`, more parametrized tests could be added to improve coverage
2. **Performance testing**: Adding tests specifically for benchmarking performance
3. **Edge cases**: Expanding tests to cover more edge cases and failure modes

Sources: [test/test_forward.py:56-57]()

---

