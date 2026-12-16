<!-- source: DeepWiki mcp.deepwiki.com · repo explosion/spacy-llm · page 8 Development and Testing · fetched 2026-11-19 -->

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/explosionbot.yml](.github/workflows/explosionbot.yml)
- [.github/workflows/test_external.yml](.github/workflows/test_external.yml)
- [.github/workflows/test_gpu.yml](.github/workflows/test_gpu.yml)
- [spacy_llm/tests/models/test_cohere.py](spacy_llm/tests/models/test_cohere.py)
- [spacy_llm/tests/test_combinations.py](spacy_llm/tests/test_combinations.py)
- [usage_examples/multitask_openai/fewshot.cfg](usage_examples/multitask_openai/fewshot.cfg)
- [usage_examples/multitask_openai/zeroshot.cfg](usage_examples/multitask_openai/zeroshot.cfg)

</details>



This document covers the development and testing infrastructure for spacy-llm, including test organization, CI/CD workflows, and development practices. This information is intended for contributors and developers working on the spacy-llm codebase.

For information about using spacy-llm in production, see [Advanced Features](#7). For configuration and setup, see [Configuration System](#6).

## Testing Infrastructure Overview

The spacy-llm project maintains a comprehensive testing infrastructure that handles multiple categories of tests, from unit tests that can run offline to integration tests that require external API access. The testing system is designed to support the complex requirements of LLM integration testing while maintaining fast feedback loops for development.

## Test Categories and Organization

### Test Classification System

The testing infrastructure is organized into several distinct categories, each serving different purposes in the development lifecycle:

```mermaid
graph TB
    subgraph "Test Categories"
        A["Unit Tests"]
        B["Integration Tests"]
        C["External API Tests"]
        D["GPU Tests"]
        E["Usage Example Tests"]
    end
    
    subgraph "Test Execution Context"
        F["Local Development"]
        G["CI/CD Pipeline"]
        H["Scheduled Runs"]
        I["Manual Triggers"]
    end
    
    subgraph "Test Infrastructure Components"
        J["pytest Framework"]
        K["NoOp Test Models"]
        L["Mock Components"]
        M["Test Fixtures"]
        N["API Key Management"]
    end
    
    A --> F
    A --> G
    
    B --> F
    B --> G
    
    C --> G
    C --> H
    C --> I
    
    D --> H
    D --> I
    
    E --> G
    E --> H
    
    J --> A
    J --> B
    J --> C
    J --> D
    J --> E
    
    K --> A
    K --> B
    
    L --> A
    L --> B
    
    M --> A
    M --> B
    M --> C
    
    N --> C
```

**Sources:** [.github/workflows/test_external.yml:1-75](), [spacy_llm/tests/test_combinations.py:1-64](), [spacy_llm/tests/models/test_cohere.py:1-98]()

### External API Testing

External API tests verify integration with third-party LLM providers and require live API access. These tests are marked with the `@pytest.mark.external` decorator and are conditionally executed based on available API keys and environment configuration.

The test system includes specific handling for different model providers:

| Provider | Environment Variable | Test Coverage |
|----------|---------------------|---------------|
| OpenAI | `OPENAI_API_KEY` | GPT-3.5, GPT-4 variants |
| Anthropic | `ANTHROPIC_API_KEY` | Claude models |
| Cohere | `CO_API_KEY` | Command models |

**Sources:** [.github/workflows/test_external.yml:10-16](), [spacy_llm/tests/models/test_cohere.py:9-11]()

### Combination Testing

The test suite includes comprehensive combination testing that validates different permutations of tasks and models to ensure compatibility across the ecosystem:

```mermaid
graph LR
    subgraph "Models Under Test"
        A["langchain.OpenAIChat.v1"]
        B["spacy.GPT-3-5.v3"]
        C["spacy.GPT-4.v3"]
    end
    
    subgraph "Tasks Under Test"
        D["spacy.NER.v1"]
        E["spacy.NER.v3"]
        F["spacy.TextCat.v1"]
    end
    
    subgraph "Processing Modes"
        G["n_process=1"]
        H["n_process=2"]
    end
    
    subgraph "Test Execution"
        I["test_combinations()"]
    end
    
    A --> I
    B --> I
    C --> I
    
    D --> I
    E --> I
    F --> I
    
    G --> I
    H --> I
```

**Sources:** [spacy_llm/tests/test_combinations.py:13-23](), [spacy_llm/tests/test_combinations.py:24-63]()

## CI/CD Workflows

### External Testing Workflow

The external testing workflow is designed to validate integrations with live APIs while managing resource constraints and API costs:

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant GitHub as "GitHub Actions"
    participant Runner as "CI Runner"
    participant APIs as "External APIs"
    
    Note over Dev,APIs: External Test Trigger Conditions
    Dev->>GitHub: "Push with 'Test external' label"
    Dev->>GitHub: "Manual workflow_dispatch"
    GitHub->>GitHub: "Daily scheduled run (cron)"
    
    Note over GitHub,Runner: Test Execution Flow
    GitHub->>Runner: "Trigger external tests"
    Runner->>Runner: "Build sdist package"
    Runner->>Runner: "Install from sdist"
    Runner->>Runner: "Install test dependencies"
    
    Note over Runner,APIs: API Integration Testing
    Runner->>APIs: "Execute pytest with external markers"
    APIs-->>Runner: "API responses"
    Runner->>Runner: "Run usage example tests"
    
    Runner-->>GitHub: "Test results"
```

**Sources:** [.github/workflows/test_external.yml:3-9](), [.github/workflows/test_external.yml:20-21](), [.github/workflows/test_external.yml:57-63]()

### GPU Testing Infrastructure

GPU testing is handled through integration with Buildkite infrastructure, allowing for specialized hardware testing:

```mermaid
graph TB
    subgraph "GitHub Triggers"
        A["Pull Request with 'Test GPU' label"]
        B["Manual workflow_dispatch"]
        C["Issue Comment Trigger"]
    end
    
    subgraph "GitHub Actions"
        D["GPU Test Workflow"]
    end
    
    subgraph "Buildkite Infrastructure"
        E["explosion-ai/spacy-llm-gpu-tests"]
        F["GPU-enabled Runners"]
        G["Test Execution"]
    end
    
    A --> D
    B --> D
    C --> D
    
    D --> E
    E --> F
    F --> G
```

**Sources:** [.github/workflows/test_gpu.yml:9-11](), [.github/workflows/test_gpu.yml:19-25]()

## Development Workflow Integration

### Automation and Bot Integration

The development workflow includes automated assistance through the explosionbot system:

```mermaid
graph LR
    subgraph "Developer Actions"
        A["Issue Comment Creation"]
        B["Comment Editing"]
    end
    
    subgraph "Bot Processing"
        C["explosionbot Trigger"]
        D["Command Recognition"]
        E["Action Execution"]
    end
    
    subgraph "Available Commands"
        F["test_gpu"]
        G["test_llm_external"]
    end
    
    subgraph "Execution Context"
        H["Buildkite Integration"]
        I["GitHub Actions"]
    end
    
    A --> C
    B --> C
    
    C --> D
    D --> E
    
    D --> F
    D --> G
    
    F --> H
    G --> I
    
    E --> H
    E --> I
```

**Sources:** [.github/workflows/explosionbot.yml:4-8](), [.github/workflows/explosionbot.yml:27-28]()

### Test Configuration Management

The testing system handles complex configuration scenarios through parametrized tests and conditional logic:

```python
# Example test configuration from test_combinations.py
@pytest.mark.parametrize("model", ["langchain.OpenAIChat.v1", "spacy.GPT-3-5.v3"])
@pytest.mark.parametrize("task", ["spacy.NER.v1", "spacy.TextCat.v1"])
@pytest.mark.parametrize("n_process", [1, 2])
```

The test system dynamically configures components based on the test parameters, handling provider-specific settings and task requirements.

**Sources:** [spacy_llm/tests/test_combinations.py:30-45]()

## Error Handling and Validation

### API Error Testing

The test suite includes comprehensive error handling validation for external API integrations:

```mermaid
graph TB
    subgraph "Error Test Categories"
        A["Invalid Model Names"]
        B["Configuration Errors"]
        C["API Rate Limiting"]
        D["Authentication Failures"]
    end
    
    subgraph "Test Implementation"
        E["pytest.raises() Assertions"]
        F["Exception Message Validation"]
        G["Graceful Degradation Tests"]
    end
    
    subgraph "Provider-Specific Tests"
        H["Cohere Error Handling"]
        I["OpenAI Error Handling"]
        J["Anthropic Error Handling"]
    end
    
    A --> E
    B --> E
    C --> E
    D --> E
    
    E --> F
    E --> G
    
    H --> A
    H --> B
    I --> A
    I --> B
    J --> A
    J --> B
```

**Sources:** [spacy_llm/tests/models/test_cohere.py:64-80](), [spacy_llm/tests/models/test_cohere.py:82-98]()

### Usage Example Validation

The testing infrastructure includes validation of usage examples to ensure documentation accuracy:

```mermaid
graph LR
    subgraph "Usage Examples"
        A["multitask_openai/fewshot.cfg"]
        B["multitask_openai/zeroshot.cfg"]
        C["Other Example Configs"]
    end
    
    subgraph "Validation Process"
        D["Configuration Parsing"]
        E["Component Instantiation"]
        F["Pipeline Execution"]
    end
    
    subgraph "Test Execution Context"
        G["usage_examples Test Suite"]
        H["External Test Workflow"]
    end
    
    A --> D
    B --> D
    C --> D
    
    D --> E
    E --> F
    
    F --> G
    G --> H
```

**Sources:** [usage_examples/multitask_openai/fewshot.cfg:1-42](), [usage_examples/multitask_openai/zeroshot.cfg:1-30](), [.github/workflows/test_external.yml:61-63]()

## Quality Assurance Process

The development workflow enforces quality standards through multiple checkpoints:

1. **Local Development**: Unit tests and integration tests can run without external dependencies
2. **Pull Request Validation**: Automated testing on code changes
3. **External API Validation**: Comprehensive integration testing with live services
4. **Scheduled Testing**: Daily validation of external integrations
5. **Manual Testing**: On-demand testing for specific scenarios

The testing infrastructure supports both development velocity and production reliability by providing multiple test execution contexts and comprehensive coverage of the complex LLM integration scenarios.

**Sources:** [.github/workflows/test_external.yml:1-75](), [spacy_llm/tests/test_combinations.py:1-64](), [.github/workflows/test_gpu.yml:1-26]()

---

