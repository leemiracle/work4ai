<!-- source: DeepWiki mcp.deepwiki.com · repo AutoGPTQ/AutoGPTQ · page 8 Testing and Quality Assurance · fetched 2026-11-17 -->

# Testing and Quality Assurance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [auto_gptq/quantization/__init__.py](auto_gptq/quantization/__init__.py)
- [auto_gptq/quantization/config.py](auto_gptq/quantization/config.py)
- [auto_gptq/utils/accelerate_utils.py](auto_gptq/utils/accelerate_utils.py)
- [tests/bench_autoawq_autogptq.py](tests/bench_autoawq_autogptq.py)
- [tests/pytest.ini](tests/pytest.ini)
- [tests/test_awq_compatibility_generation.py](tests/test_awq_compatibility_generation.py)
- [tests/test_q4.py](tests/test_q4.py)
- [tests/test_quantization.py](tests/test_quantization.py)

</details>



This document outlines the testing framework and quality assurance processes used in AutoGPTQ. It covers how the codebase maintains correctness across different quantization backends and model implementations, ensuring consistent results for users.

## Overview of Testing Framework

AutoGPTQ employs a comprehensive testing approach using Python's `unittest` framework with additional pytest configuration for specific test scenarios. Tests are organized to validate:

1. Correctness of quantization implementations
2. Consistent behavior across different backends (CUDA, Exllama, Triton, etc.)
3. Output accuracy compared to reference values
4. Compatibility with other libraries and formats

```mermaid
flowchart TD
    subgraph "AutoGPTQ Testing Framework"
        UnitTests["Unit Tests\n(unittest)"] --> FunctionalTests["Functional Tests"]
        UnitTests --> CompatibilityTests["Compatibility Tests"]
        UnitTests --> RegressionTests["Regression Tests"]
        
        FunctionalTests --> QLTests["Quantized Linear\nImplementation Tests"]
        FunctionalTests --> QuantizationTests["Quantization Process Tests"]
        FunctionalTests --> GenerationTests["Text Generation Tests"]
        
        CompatibilityTests --> AWQTests["AWQ Compatibility"]
        
        RegressionTests --> ReferenceComparison["Reference Output\nComparison"]
    end
    
    subgraph "Test Execution"
        CI["CI/CD Pipeline"] --> TRunner["Test Runner"]
        Manual["Manual Testing"] --> TRunner
        TRunner --> Results["Test Results"]
    end
```

Sources: [tests/pytest.ini](), [tests/test_q4.py](), [tests/test_quantization.py](), [tests/test_awq_compatibility_generation.py]()

## Test Categories

### Functional Tests

Functional tests verify that all components work as expected. These focus on:

1. **Implementation Correctness**: Each backend implementation (CUDA, Exllama, Triton, etc.) is tested against reference outputs
2. **Quantization Process**: Tests ensure models can be properly quantized, saved, and loaded
3. **Text Generation**: Tests validate that quantized models generate expected text

```mermaid
flowchart TD
    subgraph "Quantized Linear Implementation Tests"
        TestI["Test Initialization"] --> TestQP["Test Quantization Parameters"]
        TestQP --> TestFW["Test Forward Pass"]
        TestFW --> CompareRef["Compare with Reference Outputs"]
    end
    
    subgraph "Model Tests"
        LoadPT["Load Pretrained"] --> Quant["Quantize"]
        Quant --> Save["Save Quantized"]
        Save --> Load["Load Quantized"]
        Load --> Generate["Generate Text"]
        Generate --> ValidateOut["Validate Output"]
    end
```

Sources: [tests/test_q4.py:1059-1223](), [tests/test_quantization.py:13-75]()

### Backend-Specific Tests

Tests are implemented for each specific backend to ensure correct behavior:

| Backend | Test Cases | Description |
|---------|------------|-------------|
| CUDA | `TestsQ4CUDA` | Tests CUDA kernel implementations using predefined reference outputs |
| Exllama | `TestsQ4Exllama` | Tests Exllama kernel with buffer size validation and activation order handling |
| Triton | Various tests | Tests Triton implementation compatibility |
| Marlin | Format tests | Tests Marlin checkpoint format compatibility |

These tests ensure consistent behavior across different hardware and software configurations.

Sources: [tests/test_q4.py:59-1226](), [tests/test_quantization.py:15-74]()

### Reference-Based Testing

A key aspect of AutoGPTQ's testing is the use of reference outputs to ensure consistent behavior. This approach:

1. Compares output tensors against known reference values
2. Ensures numeric stability across versions
3. Protects against regressions when implementing optimizations

For example, the CUDA implementation test compares outputs against reference tensors stored directly in the test file:

```python
# Check if output matches reference with appropriate tolerance
self.assertTrue(
    torch.allclose(res, reference, rtol=3e-5, atol=2e-2),
    get_diff(res, reference),
)
```

The `get_diff` utility provides detailed information on discrepancies:

```python
def get_diff(a, ref):
    eps = 1e-6
    return f"Maxdiff: {(a - ref).abs().max()}, Mean relative diff: {((a - ref).abs() / (ref.abs() + eps)).mean()}"
```

Sources: [tests/test_q4.py:24-26](), [tests/test_q4.py:1118-1122]()

### Text Generation Testing

Tests verify that quantized models generate expected text outputs:

```mermaid
flowchart LR
    subgraph "Text Generation Test Flow"
        Prompt["Input Prompt"] --> Tokenize["Tokenize"]
        Tokenize --> Model["Quantized Model"] 
        Model --> Generate["Generate Tokens"]
        Generate --> Decode["Decode Text"]
        Decode --> Compare["Compare with\nReference Output"]
    end
```

The test flow includes:
1. Loading a quantized model
2. Processing a test prompt
3. Generating text
4. Comparing the output with a reference

Sources: [tests/test_q4.py:1165-1190](), [tests/test_q4.py:1192-1222]()

## Compatibility Testing

### AWQ Compatibility

AutoGPTQ includes tests to ensure compatibility with the AWQ library, verifying that models quantized with AutoGPTQ produce equivalent results to those from AWQ:

```python
# Compare outputs from AutoGPTQ and AWQ
autogptq_output = model_autogptq.model.generate(**inp, num_beams=1, min_new_tokens=30, max_new_tokens=30)
autogptq_output = tokenizer.decode(autogptq_output[0])

awq_output = model_awq.generate(**inp, num_beams=1, min_new_tokens=30, max_new_tokens=30)
awq_output = tokenizer.decode(awq_output[0])

self.assertTrue(awq_output == autogptq_output)
```

These tests run across multiple backends, including:
- CUDA old (fp16 and fp32)
- Exllama
- Exllama v2

Each implementation is tested with the same model and prompt to ensure consistent results.

Sources: [tests/test_awq_compatibility_generation.py:20-253]()

## Quantization Configuration Testing

The quantization configuration system has extensive validation to ensure proper parameters are used:

```mermaid
flowchart TD
    subgraph "Quantization Config Validation"
        Create["Create BaseQuantizeConfig"] --> ValidBits["Validate bits\n(2,3,4,8)"]
        ValidBits --> ValidGroup["Validate group_size\n(>0 or -1)"]
        ValidGroup --> ValidDamp["Validate damp_percent\n(0<x<1)"]
        ValidDamp --> ValidFormat["Validate checkpoint format\ncompatibility with method"]
    end
```

The `BaseQuantizeConfig` class performs validation in its `__post_init__` method, ensuring that:
1. Bit width is valid (2, 3, 4, or 8 bits)
2. Group size is valid (either -1 or positive)
3. Damp percent is between 0 and 1
4. Quantization method and checkpoint format are compatible

It also handles backward compatibility with older configuration formats.

Sources: [auto_gptq/quantization/config.py:57-162]()

## Test Implementation Architecture

The test implementation follows a hierarchical structure:

```mermaid
classDiagram
    class unittest.TestCase {
        +setUp()
        +tearDown()
        +assertTrue()
        +assertEqual()
    }
    
    class TestsQ4Exllama {
        +test_exllama()
        +test_exllama_buffer_size()
        +test_generation_no_act_order()
        +test_generation_with_act_order()
        +test_multigpu()
    }
    
    class TestsQ4CUDA {
        +REFERENCE_OLD_HALF
        +REFERENCE_OLD_NO_HALF
        +test_*()
    }
    
    class TestQuantization {
        +test_quantize()
    }
    
    class TestAwqCompatibility {
        +test_generation_cuda_old_fp32_pytorch()
        +test_generation_cuda_old_cuda_256()
        +test_generation_cuda_old_cuda_64()
        +test_generation_exllama()
        +test_generation_exllamav2()
    }
    
    unittest.TestCase <|-- TestsQ4Exllama
    unittest.TestCase <|-- TestsQ4CUDA
    unittest.TestCase <|-- TestQuantization
    unittest.TestCase <|-- TestAwqCompatibility
```

This structure enables:
1. Isolated testing of specific components
2. Clear organization by component type
3. Shared test utilities and assertions

Sources: [tests/test_q4.py:1059-1226](), [tests/test_q4.py:1229-5027](), [tests/test_quantization.py:13-74](), [tests/test_awq_compatibility_generation.py:20-253]()

## Testing Strategies

### Parameterized Testing

Tests use parameterization to check multiple configurations with minimal code duplication:

```python
@parameterized.expand([(False,), (True,)])
def test_quantize(self, use_marlin: bool):
    # Test with and without marlin format
    ...
```

This approach enables testing variations such as:
- Different quantization formats (GPTQ, Marlin)
- Different backends (CUDA, Exllama, Triton)
- Different precision levels (fp16, fp32)

Sources: [tests/test_quantization.py:14-15](), [tests/test_awq_compatibility_generation.py:128-167]()

### Edge Case Testing

Tests include validation of edge cases, such as:
- Buffer size limitations in Exllama
- Very long input sequences
- Maximum input length handling

For example, the Exllama buffer size test specifically checks behavior when input exceeds buffer capacity:

```python
def test_exllama_buffer_size(self):
    prompt = "I am in Paris and" * 450  # Create a long prompt
    
    # Test fails with default buffer size
    with self.assertRaises(RuntimeError) as cm:
        _ = model_q.generate(**inp, num_beams=1, min_new_tokens=3, max_new_tokens=3)
    self.assertTrue("temp_state buffer is too small" in str(cm.exception))
    
    # Test passes with increased buffer size
    model_q = exllama_set_max_input_length(model_q, 4096)
    _ = model_q.generate(**inp, num_beams=1, min_new_tokens=3, max_new_tokens=3)
```

Sources: [tests/test_q4.py:1124-1163]()

## Performance Testing

The repository includes benchmarking code that compares performance between different implementations:

```python
# Excerpt from benchmark code
latencies = []
torch.cuda.synchronize()
for _ in range(num_runs):
    start_event = torch.cuda.Event(enable_timing=True)
    end_event = torch.cuda.Event(enable_timing=True)
    torch.cuda.synchronize()
    start_event.record()

    res = linear_gptq(inp)

    end_event.record()
    torch.cuda.synchronize()

    latency_ms = start_event.elapsed_time(end_event)
    latencies.append(latency_ms)
```

The benchmarking code measures:
1. Mean latency
2. 10th percentile latency (best case)
3. 90th percentile latency (worst case)
4. Relative speedup between implementations

This data helps identify the most efficient implementation for different use cases and sequence lengths.

Sources: [tests/bench_autoawq_autogptq.py:83-105](), [tests/bench_autoawq_autogptq.py:135-153]()

## Adding New Tests

When adding a new component to AutoGPTQ, tests should be created to verify:

1. **Correctness**: Output matches expected values
2. **Compatibility**: Works with existing components
3. **Edge Cases**: Handles extreme inputs appropriately
4. **Performance**: Maintains or improves efficiency

For quantized linear implementations, tests should:
1. Verify numeric accuracy against reference outputs
2. Test with different shapes and sizes
3. Check both inference and quantization paths

For model implementations, tests should:
1. Verify text generation produces expected results
2. Test model saving and loading
3. Validate proper configuration handling

## Conclusion

The testing framework in AutoGPTQ is crucial for ensuring reliable and consistent quantization across different backends and model architectures. The combination of unit tests, reference-based validation, and compatibility testing provides confidence that quantized models will perform as expected in production environments.

---

