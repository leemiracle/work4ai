<!-- source: DeepWiki mcp.deepwiki.com · repo zou-group/textgrad · page 7 Development & Extension · fetched 2026-11-28 -->

# Development & Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/merge_queue.yml](.github/workflows/merge_queue.yml)
- [tests/test_api.py](tests/test_api.py)
- [tests/test_basics.py](tests/test_basics.py)

</details>



This document covers the development infrastructure, testing framework, and extension guidelines for the TextGrad codebase. It provides essential information for contributors, maintainers, and developers who want to extend TextGrad's capabilities.

For information about advanced TextGrad features and customization, see [Advanced Features](#6). For usage examples and tutorials, see [Usage Examples](#5).

## Testing Infrastructure

TextGrad employs a multi-tiered testing strategy that separates basic functionality tests from API-dependent integration tests. The testing framework is designed to enable rapid development while ensuring code quality through comprehensive validation.

### Test Architecture

```mermaid
graph TB
    subgraph "Test Organization"
        BasicTests[test_basics.py]
        APITests[test_api.py]
    end
    
    subgraph "Test Engine Infrastructure"
        DummyEngine["DummyEngine"]
        DummyMultimodalEngine["DummyMultimodalEngine"]
        IdempotentEngine["IdempotentEngine"]
    end
    
    subgraph "Core Component Testing"
        VariableTests["test_variable_creation<br/>test_variable_object_passing<br/>test_sum_function"]
        EngineTests["test_openai_engine<br/>test_set_backward_engine<br/>test_get_engine"]
        AutogradTests["test_llmcall<br/>test_formattedllmcall<br/>test_multimodal"]
    end
    
    subgraph "Integration Testing"
        APIValidation["test_api<br/>test_bugged"]
        RealEngineTests["OPENAI_API_KEY required<br/>Merge queue only"]
    end
    
    BasicTests --> VariableTests
    BasicTests --> EngineTests
    BasicTests --> AutogradTests
    
    APITests --> APIValidation
    APIValidation --> RealEngineTests
    
    DummyEngine --> VariableTests
    DummyMultimodalEngine --> AutogradTests
    IdempotentEngine --> AutogradTests
```

**Sources:** [tests/test_basics.py:1-250](), [tests/test_api.py:1-205]()

### Test Engine Implementation

The testing framework includes several mock engines that simulate LLM behavior without requiring API calls:

| Engine Class | Purpose | Return Behavior |
|--------------|---------|-----------------|
| `DummyEngine` | Basic functionality testing | Always returns "Hello World" |
| `DummyMultimodalEngine` | Multimodal capability testing | Returns different responses for text vs image inputs |
| `IdempotentEngine` | Input validation testing | Returns the input prompt unchanged |

These engines implement the `EngineLM` interface and provide deterministic responses for reliable testing. The `DummyMultimodalEngine` includes conditional multimodal support to test error handling for non-multimodal engines.

**Sources:** [tests/test_basics.py:14-48]()

### Core Component Validation

The basic test suite validates fundamental TextGrad components:

- **Variable System**: Tests variable creation, attribute handling, and gradient requirements [tests/test_basics.py:145-158]()
- **Engine Management**: Validates engine factory patterns, backward engine configuration, and caching [tests/test_basics.py:88-120]()
- **Autograd Operations**: Tests `LLMCall`, `FormattedLLMCall`, and multimodal operations [tests/test_basics.py:171-235]()
- **Optimization**: Validates `TextualGradientDescent` parameter handling [tests/test_basics.py:51-61]()

## CI/CD Pipeline Architecture

TextGrad uses a sophisticated CI/CD pipeline that separates public pull request validation from secure integration testing through GitHub's merge queue feature.

### Workflow Structure

```mermaid
graph TB
    subgraph "Event Triggers"
        PR["pull_request<br/>branches: main"]
        Push["push<br/>branches: main"]
        MergeGroup["merge_group<br/>checks_requested"]
    end
    
    subgraph "Public Testing (No Secrets)"
        PublicTest["test job<br/>ubuntu-latest<br/>python 3.x"]
        PublicSteps["Install dependencies<br/>Run pytest --ignore=tests/test_api.py"]
    end
    
    subgraph "Secure Testing (With Secrets)"
        SecureTest["merge-queue-only-test<br/>environment: test<br/>OPENAI_API_KEY access"]
        SecureSteps["Install dependencies + ipython<br/>Run pytest tests/test_api.py"]
    end
    
    PR --> PublicTest
    Push --> PublicTest
    MergeGroup --> SecureTest
    
    PublicTest --> PublicSteps
    SecureTest --> SecureSteps
```

**Sources:** [.github/workflows/merge_queue.yml:1-54]()

### Security Model

The CI/CD pipeline implements a two-stage security model:

1. **Public Stage**: All pull requests and pushes trigger basic functionality tests that exclude API-dependent tests [.github/workflows/merge_queue.yml:31]()
2. **Secure Stage**: Only merge queue events have access to the `test` environment with `OPENAI_API_KEY` secrets [.github/workflows/merge_queue.yml:37-39]()

This approach ensures that:
- Contributors can validate basic functionality without API keys
- Integration tests with real LLM services only run on approved changes
- API keys are never exposed to arbitrary pull requests

### Test Execution Strategy

The pipeline separates test execution based on security requirements:

```bash
# Public tests (no API keys required)
pytest --ignore=tests/test_api.py

# Secure tests (API keys required)  
pytest tests/test_api.py
```

The secure tests include comprehensive integration validation with real LLM engines, including code optimization scenarios using the Longest Increasing Subsequence problem as a benchmark.

**Sources:** [.github/workflows/merge_queue.yml:30-31](), [.github/workflows/merge_queue.yml:52-54]()

## Development Workflow

### Local Development Setup

For local development, developers should:

1. Install dependencies from `requirements.txt`
2. Set up API keys for engine testing (optional for basic development)
3. Run the basic test suite to validate functionality
4. Use mock engines for rapid iteration during development

### Engine Integration Pattern

When adding new engines, follow the established pattern demonstrated in the test suite:

```python
# Engine must implement EngineLM interface
class CustomEngine(EngineLM):
    def generate(self, prompt, system_prompt=None, **kwargs):
        # Implementation here
        return response
    
    def __call__(self, prompt, system_prompt=None):
        return self.generate(prompt)
```

The engine factory pattern in `get_engine()` should be extended to include new engines with appropriate validation and caching support.

**Sources:** [tests/test_basics.py:88-120]()

### Testing New Components

When extending TextGrad, ensure comprehensive testing:

1. **Unit Tests**: Use mock engines for isolated component testing
2. **Integration Tests**: Add API-dependent tests for real engine validation
3. **Multimodal Support**: Include tests for both text and image inputs when applicable
4. **Error Handling**: Validate appropriate exceptions for invalid inputs

The test suite provides examples for all these scenarios, including multimodal testing with image data fetched from external URLs.

**Sources:** [tests/test_basics.py:201-250](), [tests/test_api.py:115-205]()

## Extension Points

### Custom Loss Functions

Developers can extend TextGrad by implementing custom loss functions using the `FormattedLLMCall` pattern. The test suite demonstrates this approach with structured evaluation prompts and field-based formatting.

### Engine Implementations

New LLM providers can be integrated by:
1. Implementing the `EngineLM` interface
2. Adding factory support in `get_engine()`
3. Including caching capabilities where appropriate
4. Adding comprehensive tests for the new engine

### Optimization Algorithms

The `TextualGradientDescent` optimizer can be extended or replaced with custom optimization strategies. The testing framework provides scaffolding for validating optimizer behavior with parameter updates and gradient accumulation.

**Sources:** [tests/test_api.py:143-152](), [tests/test_basics.py:51-86]()

---

