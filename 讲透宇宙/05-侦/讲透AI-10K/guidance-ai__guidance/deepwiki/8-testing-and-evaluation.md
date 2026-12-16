<!-- source: DeepWiki mcp.deepwiki.com · repo guidance-ai/guidance · page 8 Testing and Evaluation · fetched 2026-11-19 -->

# Testing and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [guidance/metrics/_metrics.py](guidance/metrics/_metrics.py)
- [pyproject.toml](pyproject.toml)
- [tests/conftest.py](tests/conftest.py)
- [tests/model_integration/library/test_gen.py](tests/model_integration/library/test_gen.py)
- [tests/model_integration/test_model.py](tests/model_integration/test_model.py)
- [tests/model_specific/llama_cpp_tests/test_llama_cpp.py](tests/model_specific/llama_cpp_tests/test_llama_cpp.py)
- [tests/model_specific/test_transformers.py](tests/model_specific/test_transformers.py)
- [tests/utils.py](tests/utils.py)

</details>



This page documents the testing and evaluation infrastructure for the Guidance framework. It covers the utilities and methods for testing Guidance programs, evaluating language models, and ensuring code quality. For information about the development infrastructure and contribution guidelines, see page 9.

## Overview of Testing in Guidance

The Guidance framework includes a comprehensive testing infrastructure designed to validate grammar behavior, model interactions, and output quality. Testing in Guidance involves several key components:

1. **Testing utilities** - Helper functions in `tests/utils.py` for testing models and grammars
2. **Model selection fixtures** - Pytest fixtures in `tests/conftest.py` for easily using different models in tests
3. **Mock models** - `models.Mock` class for deterministic testing
4. **Grammar validation** - Tools for testing grammar correctness using `check_match_success_with_guards()` and related functions
5. **Model evaluation** - Methods for comparing and evaluating model outputs using `guidance.metrics`

### Testing Architecture

```mermaid
graph TD
    subgraph "Core Testing Infrastructure"
        conftest["tests/conftest.py<br/>pytest_addoption()<br/>selected_model fixture"]
        utils["tests/utils.py<br/>get_model()<br/>check_match_success_with_guards()<br/>generate_and_check()"]
        mockmodels["models.Mock<br/>deterministic testing"]
        grammarvalidation["Grammar Validation<br/>check_match_failure()<br/>ByteParserException"]
    end
    
    subgraph "Model-Specific Tests"
        llamacpp_tests["tests/model_specific/llama_cpp_tests/<br/>test_llama_cpp.py"]
        transformers_tests["tests/model_specific/test_transformers.py<br/>phi3_model fixture<br/>llama3_model fixture"]
        integration_tests["tests/model_integration/<br/>test_model.py<br/>test_gen.py"]
    end
    
    subgraph "Evaluation Framework"
        metrics["guidance.metrics._metrics.py<br/>Monitor class<br/>GuidanceEngineMetrics"]
        evaluation["Model Output Evaluation<br/>engine.metrics properties"]
    end
    
    conftest --> llamacpp_tests
    conftest --> transformers_tests
    conftest --> integration_tests
    utils --> grammarvalidation
    utils --> mockmodels
    metrics --> evaluation
    integration_tests --> metrics
```

Sources: [tests/conftest.py:1-218](), [tests/utils.py:1-218](), [guidance/metrics/_metrics.py:1-291]()

## Testing Utilities

Guidance provides various utilities for testing, primarily located in `tests/utils.py`. These utilities help with model selection, grammar testing, and output validation.

### Model Testing Utilities

The core model testing utilities include:

- `get_model(model_name, caching=False, **kwargs)` - Gets a model by name prefix (openai, transformers, llama_cpp)
- `get_openai_model(model_name, caching=False, **kwargs)` - Gets an OpenAI model with caching for efficient test execution
- `get_transformers_model(model_name, caching=False, **kwargs)` - Gets a Transformers model with caching
- `get_llama_cpp_model(model_name, caching=False, **kwargs)` - Gets a LlamaCpp model with caching

### Model Utility Implementation Details

```mermaid
graph TD
    subgraph "tests/utils.py Model Functions"
        get_model["get_model(model_name, caching, **kwargs)<br/>Line 47-56"]
        get_openai_model["get_openai_model(model_name, caching, **kwargs)<br/>Line 59-71<br/>opanai_model_cache dict"]
        get_transformers_model["get_transformers_model(model_name, caching, **kwargs)<br/>Line 77-88<br/>transformers_model_cache dict"]
        get_llama_cpp_model["get_llama_cpp_model(model_name, caching, **kwargs)<br/>Line 95-118<br/>llama_cpp_model_cache dict"]
    end
    
    subgraph "Model Backends"
        guidance_models_OpenAI["guidance.models.OpenAI"]
        guidance_models_Transformers["guidance.models.Transformers"]
        guidance_models_LlamaCpp["guidance.models.LlamaCpp"]
    end
    
    get_model -->|"'openai:' prefix"| get_openai_model
    get_model -->|"'transformers:' prefix"| get_transformers_model
    get_model -->|"'llama_cpp:' prefix"| get_llama_cpp_model
    
    get_openai_model --> guidance_models_OpenAI
    get_transformers_model --> guidance_models_Transformers
    get_llama_cpp_model --> guidance_models_LlamaCpp
```

Other useful model testing utilities:

- `slowdown()` - Adds a random delay (10-30 seconds) to limit test execution rate for API-calling tests
- `env_or_fail(var_name)` - Gets an environment variable or fails the test with assertion
- `env_or_skip(var_name)` - Gets an environment variable or skips the test using `pytest.skip()`
- `check_run_with_temperature(lm, desired_temperature)` - Verifies model temperature settings by checking `lm.engine.called_temperatures`
- `remote_image_url()` - Returns a test image URL for multimodal testing

Sources: [tests/utils.py:47-56](), [tests/utils.py:59-118](), [tests/utils.py:16-44](), [tests/utils.py:200-218]()

### Grammar Testing Utilities

Guidance provides powerful utilities for testing grammar behavior:

- `check_match_success_with_guards(grammar, test_string)` - Tests if a grammar successfully matches a string with prefix/suffix guards
- `check_match_failure(bad_string, grammar, **kwargs)` - Tests if a grammar correctly fails to match a string and validates the `ByteParserException`
- `generate_and_check(grammar_callable, test_string, capture_key="my_capture", eos_token="<s>")` - Tests generation with a grammar using `models.Mock` and checks the result

### Grammar Testing Implementation

```mermaid
graph TD
    subgraph "Grammar Testing Functions"
        check_match_success_with_guards["check_match_success_with_guards(grammar, test_string)<br/>Line 121-130<br/>Uses PREFIX/SUFFIX guards"]
        check_match_failure["check_match_failure(bad_string, grammar, **kwargs)<br/>Line 132-154<br/>Validates ByteParserException"]
        generate_and_check["generate_and_check(grammar_callable, test_string)<br/>Line 165-197<br/>Uses models.Mock"]
    end
    
    subgraph "Core Grammar Components"
        GrammarNode["guidance._ast.GrammarNode<br/>match() method"]
        ByteParserException["guidance._parser.ByteParserException<br/>consumed_bytes<br/>current_byte<br/>allowed_bytes"]
        models_Mock["guidance.models.Mock<br/>Deterministic testing"]
    end
    
    check_match_success_with_guards --> GrammarNode
    check_match_failure --> ByteParserException
    generate_and_check --> models_Mock
    generate_and_check --> GrammarNode
```

Example usage of the grammar testing utilities:

| Function | Purpose | Key Parameters |
|----------|---------|----------------|
| `check_match_success_with_guards()` | Verify grammar accepts valid input | `grammar`, `test_string` |
| `check_match_failure()` | Verify grammar rejects invalid input | `bad_string`, `grammar`, `good_bytes`, `failure_byte`, `allowed_bytes` |
| `generate_and_check()` | Test grammar generation with mock model | `grammar_callable`, `test_string`, `capture_key`, `eos_token` |

Sources: [tests/utils.py:121-130](), [tests/utils.py:132-154](), [tests/utils.py:165-197](), [tests/utils.py:156-163]()

## Model Selection for Testing

Guidance provides a flexible way to select models for testing through pytest fixtures defined in `tests/conftest.py`.

### The `selected_model` Fixture

The `selected_model` fixture is the main entry point for test cases that need a model:

```python
@pytest.fixture(scope="session")
def selected_model(selected_model_name: str) -> models.Model:
    """Get a concrete model for tests
    
    This fixture is for tests which are supposed
    to run against any LLM supported by guidance.
    Rather than loading a model themselves, each test
    can just use this fixture, and get a 'live'
    model.
    """
```

The fixture uses a naming convention: `<loader>_<model>_<host>` where loader is `transformers` or `llamacpp`, model contains relevant information, and host is `cpu` or `gpu`.

### Model Selection Architecture

```mermaid
graph TD
    subgraph "tests/conftest.py Fixtures"
        pytest_addoption["pytest_addoption(parser)<br/>Line 7-16<br/>GUIDANCE_SELECTED_MODEL env var"]
        selected_model_name["selected_model_name fixture<br/>Line 19-21<br/>pytestconfig.getoption()"]
        selected_model["selected_model fixture<br/>Line 24-199<br/>Session scope"]
        llamacpp_model["llamacpp_model fixture<br/>Line 202-208<br/>isinstance(models.LlamaCpp)"]
        transformers_model["transformers_model fixture<br/>Line 211-217<br/>isinstance(models.Transformers)"]
    end
    
    subgraph "Model Backends"
        models_LlamaCpp["models.LlamaCpp<br/>hf_hub_download integration"]
        models_Transformers["models.Transformers<br/>BitsAndBytesConfig integration"]
    end
    
    pytest_addoption --> selected_model_name
    selected_model_name --> selected_model
    selected_model --> llamacpp_model
    selected_model --> transformers_model
    selected_model --> models_LlamaCpp
    selected_model --> models_Transformers
```

### Command Line Integration

The model selection system integrates with pytest's command line interface:

- `--selected_model` CLI argument to specify which model to use
- `GUIDANCE_SELECTED_MODEL` environment variable as default
- Default value: `"transformers_gpt2_cpu"`

Sources: [tests/conftest.py:7-16](), [tests/conftest.py:19-21](), [tests/conftest.py:24-199](), [tests/conftest.py:202-217]()

### Available Test Models

The `selected_model` fixture supports a variety of models with specific configurations:

| Model Family | CPU Variants | GPU Variants | Special Features |
|--------------|--------------|--------------|------------------|
| **GPT-2** | `transformers_gpt2_cpu` (default) | `transformers_gpt2_gpu` | Fast testing |
| **Gemma 2** | `transformers_gemma2_9b_cpu`, `llamacpp_gemma2_9b_cpu` | `transformers_gemma2_9b_gpu` | Requires `HF_TOKEN` |
| **Llama 2** | `llamacpp_llama2_7b_cpu` | `llamacpp_llama2_7b_gpu` | Uses `TheBloke/Llama-2-7B-GGUF` |
| **Llama 3** | `transformers_llama3_8b_cpu`, `llamacpp_llama3.2_3b_cpu` | `transformers_llama3_8b_gpu` | Requires `HF_TOKEN` |
| **Phi Models** | `transformers_phi2_cpu`, `transformers_phi3_mini_4k_instruct_cpu`, `transformers_phi4_mini_cpu` | `transformers_phi2_gpu`, `transformers_phi3_small_8k_instruct_gpu`, `transformers_phi4_mini_gpu` | Various context lengths |
| **Mistral** | `transformers_mistral_7b_cpu`, `llamacpp_mistral_7b_cpu` | - | 7B parameter model |
| **Qwen 2.5** | `transformers_qwen2dot5_0dot5b_cpu`, `transformers_qwen2dot5_0dot5b_instruct_cpu` | `transformers_qwen2dot5_0dot5b_gpu`, `transformers_qwen2dot5_0dot5b_instruct_gpu` | Small 0.5B model |

### Model Configuration Details

The fixture handles specific model configurations:
- **Quantization**: Uses `BitsAndBytesConfig` for memory-efficient loading
- **Device mapping**: Automatically configures `device_map` for GPU variants
- **Context windows**: Sets appropriate `n_ctx` values for LlamaCpp models
- **Trust remote code**: Enables for models requiring it (Phi, etc.)

Example usage in a test:

```python
def test_simple_generation(selected_model):
    lm = selected_model
    lm += "2 + 2 = " + gen("answer", max_tokens=5)
    assert len(lm["answer"]) > 0
```

Sources: [tests/conftest.py:44-196](), [tests/conftest.py:197-199]()

## Writing Tests for Guidance Programs

This section covers how to write effective tests for Guidance programs, including testing grammars, models, and generation properties.

### Testing Grammars

Grammar testing verifies that the grammar parsers and generators work correctly. Guidance provides utilities for testing both grammar matches and failures. The key functions are in `tests/utils.py`:

```python
def test_email_grammar():
    from guidance import gen
    from tests.utils import check_match_success_with_guards, check_match_failure
    
    # Create a grammar that matches email addresses
    email_grammar = gen(regex=r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}")
    
    # Test successful matches
    check_match_success_with_guards(email_grammar, "test@example.com")
    
    # Test failures - this will raise ByteParserException
    check_match_failure(
        bad_string="not_an_email",
        grammar=email_grammar
    )
```

### Testing with Mock Models

The `models.Mock` class is useful for deterministic testing. It returns predetermined byte sequences, allowing for reproducible tests:

```python
from guidance import models, gen

def test_with_mock():
    # Create a mock model that returns "World" when prompted
    lm = models.Mock("World".encode())
    
    # Run the model with a grammar
    lm += "Hello " + gen('name', max_tokens=5)
    
    # Assert the result
    assert lm["name"] == "World"
```

The `generate_and_check` utility uses a `models.Mock` internally with EOS token guards:

```python
def test_number_generation():
    from tests.utils import generate_and_check
    from guidance import gen
    
    # This function will create a Mock model and test the round trip
    model = generate_and_check(
        lambda name: gen(regex="[0-9]+", name=name),
        "42"
    )
    assert model["my_capture"] == "42"
```

### Model-Specific Testing Patterns

Real-world tests often need to handle model-specific behaviors. The test suite includes patterns for handling these cases:

#### LlamaCpp-Specific Testing
```python
def test_llama_cpp_batch_handling(llamacpp_model):
    # Test batch size handling
    batch_size = llamacpp_model.engine.model_obj.n_batch
    long_str = llamacpp_model.engine.tokenizer.bos_token.decode("utf-8") * batch_size
    llamacpp_model += text_to_grammar(llamacpp_model.engine.tokenizer, long_str)
    llamacpp_model += gen(max_tokens=10, regex=r".+")
```

#### Transformers-Specific Testing
```python
def test_transformers_chat_format(transformers_model):
    # Test chat template integration
    if transformers_model.engine.tokenizer._orig_tokenizer.chat_template:
        with user():
            transformers_model += "Hello!"
        with assistant():
            transformers_model += "Hi there!"
```

Sources: [tests/utils.py:121-154](), [tests/utils.py:165-197](), [tests/model_specific/llama_cpp_tests/test_llama_cpp.py:150-196](), [tests/model_specific/test_transformers.py:204-252]()

## Model Evaluation and Metrics

Guidance provides a comprehensive metrics system for evaluating and monitoring language model performance. The evaluation infrastructure is built around the `guidance.metrics` module and engine-level metrics collection.

### Metrics Architecture

The metrics system consists of several key components:

```mermaid
graph TD
    subgraph "guidance.metrics._metrics.py"
        Monitor["Monitor class<br/>Line 154-291<br/>Collects system metrics"]
        GuidanceEngineMetrics["GuidanceEngineMetrics schema<br/>Token counting"]
        MonitoringMetric["MonitoringMetric enum<br/>Line 125-137<br/>CPU_USAGE, GPU_USAGE, etc."]
        PeriodicMetricsGenerator["PeriodicMetricsGenerator<br/>Line 20-98<br/>Background monitoring"]
    end
    
    subgraph "Engine Integration"
        engine_metrics["engine.metrics property<br/>engine_input_tokens<br/>engine_output_tokens<br/>engine_backtrack_tokens"]
        model_token_count["model.token_count<br/>Total token count"]
        engine_called_temperatures["engine.called_temperatures<br/>Temperature tracking"]
    end
    
    subgraph "Evaluation Methods"
        metrics_smoke_test["Smoke tests<br/>test_metrics_smoke()<br/>test_metrics_select()"]
        temperature_verification["Temperature verification<br/>check_run_with_temperature()"]
        token_reduction["Token reduction calculation<br/>1 - (output_tokens / total_tokens)"]
    end
    
    Monitor --> engine_metrics
    GuidanceEngineMetrics --> engine_metrics
    engine_metrics --> metrics_smoke_test
    engine_called_temperatures --> temperature_verification
    engine_metrics --> token_reduction
```

### Core Metrics Types

The `MonitoringMetric` enum defines the available metrics:

| Metric Type | Purpose | Source |
|-------------|---------|--------|
| `CPU_USAGE` | System CPU utilization | `psutil.cpu_percent()` |
| `MEM_USAGE` | System memory usage | `psutil.virtual_memory()` |
| `GPU_USAGE` | GPU utilization | `gpustat` library |
| `GPU_USED_MEM` | GPU memory usage | `gpustat` library |
| `INPUT_TOKENS` | Tokens sent to model | `engine.metrics.engine_input_tokens` |
| `OUTPUT_TOKENS` | Tokens generated by model | `engine.metrics.engine_output_tokens` |
| `BACKTRACK_TOKENS` | Tokens backtracked during generation | `engine.metrics.engine_backtrack_tokens` |
| `TOKEN_COUNT` | Total tokens in model state | `model.token_count` |
| `TOKEN_REDUCTION` | Efficiency metric | `1 - (output_tokens / total_tokens)` |
| `AVG_LATENCY` | Average generation latency | Calculated from timing data |

### Practical Evaluation Examples

#### Basic Metrics Collection
```python
def test_metrics_smoke(selected_model):
    lm = selected_model
    lm.engine.reset_metrics()  # Reset counters
    
    lm += "Generate the next letter: a b c d "
    lm += gen("first", max_tokens=1)
    
    # Check metrics are populated
    assert lm.engine.metrics.engine_output_tokens >= 1
    assert lm.engine.metrics.engine_input_tokens >= 1
```

#### Temperature Verification
```python
def test_temperature_usage(selected_model):
    from tests.utils import check_run_with_temperature
    
    lm = selected_model
    lm += "Count: 1, 2, 3, " + gen("next", temperature=0.8, max_tokens=1)
    
    # Verify the temperature was actually used
    check_run_with_temperature(lm, 0.8)
```

#### Generation Efficiency Analysis
```python
def test_generation_efficiency(selected_model):
    lm = selected_model
    lm.engine.reset_metrics()
    
    # Test with constrained generation
    lm += "I will " + select([
        "ride a bicycle down the road",
        "row in a boat along the river", 
        "go for a swim in the ocean"
    ])
    
    # Verify efficient generation (few output tokens needed)
    input_tokens = lm.engine.metrics.engine_input_tokens
    output_tokens = lm.engine.metrics.engine_output_tokens
    assert input_tokens > output_tokens  # Guidance should be efficient
```

Sources: [guidance/metrics/_metrics.py:125-137](), [guidance/metrics/_metrics.py:154-291](), [tests/model_integration/library/test_gen.py:50-99](), [tests/utils.py:200-218]()

## CI/CD and Test Configuration

Guidance uses pytest with specific configuration for continuous integration and testing. The testing infrastructure is configured through `pyproject.toml` and organized into several test categories.

### Pytest Configuration

The test configuration is defined in `pyproject.toml`:

```toml
[tool.pytest.ini_options]
addopts = "--strict-markers"
markers = [
    "resource_intensive: Tests which readily exceed resources such as memory",
    "asyncio: Make async tests to run"
]
```

### Test Structure and Organization

Tests are organized in a structured hierarchy:

```mermaid
graph TD
    subgraph "Test Directory Structure"
        tests_root["tests/"]
        conftest["tests/conftest.py<br/>Global fixtures"]
        utils["tests/utils.py<br/>Testing utilities"]
        
        subgraph "Model-Specific Tests"
            model_specific["tests/model_specific/"]
            llama_cpp_tests["tests/model_specific/llama_cpp_tests/<br/>test_llama_cpp.py"]
            transformers_tests["tests/model_specific/test_transformers.py"]
        end
        
        subgraph "Integration Tests"
            model_integration["tests/model_integration/"]
            test_model["tests/model_integration/test_model.py<br/>Cross-model behavior"]
            test_gen["tests/model_integration/library/test_gen.py<br/>Generation functions"]
        end
        
        subgraph "Specialized Tests"
            unit_tests["Unit tests for components"]
            notebook_tests["Notebook validation tests"]
            resource_intensive["Tests with @pytest.mark.resource_intensive"]
        end
    end
    
    tests_root --> conftest
    tests_root --> utils
    tests_root --> model_specific
    tests_root --> model_integration
    tests_root --> unit_tests
    llama_cpp_tests --> conftest
    transformers_tests --> conftest
    test_model --> conftest
    test_gen --> conftest
```

### Test Markers and Categories

The framework uses pytest markers to categorize tests:

- `@pytest.mark.resource_intensive` - Tests that consume significant memory or compute resources
- `@pytest.mark.asyncio` - Tests that require async execution
- `@pytest.mark.parametrize` - Tests that run with multiple parameter combinations
- `@pytest.mark.skip` or `@pytest.mark.xfail` - Tests that are conditionally skipped

### Platform and Model Compatibility Testing

The test suite handles platform-specific and model-specific behavior:

#### Conditional Test Execution
```python
def test_repeat_calls(llamacpp_model, selected_model_name):
    # Platform-specific failure handling
    fail_combinations = [
        # ("llamacpp_llama2_7b_cpu", "3.9", "Windows", "AMD64"),
        # ... more combinations
    ]
    
    expect_failure = False
    python_maj_min = f"{sys.version_info[0]}.{sys.version_info[1]}"
    for f_c in fail_combinations:
        if (selected_model_name == f_c[0] and 
            python_maj_min == f_c[1] and 
            platform.system() == f_c[2]):
            expect_failure = True
```

#### Model-Specific Fixtures
```python
@pytest.fixture(scope="module")
def phi3_model(selected_model, selected_model_name):
    if selected_model_name in ["transformers_phi3_mini_4k_instruct_cpu"]:
        return selected_model
    else:
        pytest.skip("Requires Phi3 model")
```

Sources: [pyproject.toml:9-14](), [tests/model_specific/llama_cpp_tests/test_llama_cpp.py:51-135](), [tests/model_specific/test_transformers.py:9-23]()

## Summary

The Guidance testing and evaluation infrastructure provides a comprehensive set of tools for validating grammar behavior, model interactions, and output quality. The key components include:

1. Model testing utilities for selecting and configuring models
2. Grammar testing utilities for validating grammar behavior
3. The `selected_model` fixture for flexible model selection
4. Mock models for deterministic testing
5. Evaluation methods for comparing model outputs

These tools allow developers to write effective tests for Guidance programs and evaluate language models on various tasks.

---

