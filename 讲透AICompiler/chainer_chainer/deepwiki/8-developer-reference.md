<!-- source: DeepWiki mcp.deepwiki.com · repo chainer/chainer · page 8 Developer Reference · fetched 2026-11-17 -->

# Developer Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/conf.py](docs/source/conf.py)

</details>



## Purpose and Scope

This document serves as a reference guide for developers who want to contribute to the Chainer codebase. It covers the development workflow, documentation system, testing framework, and code organization patterns used throughout the project. This guide is intended for technical contributors who wish to understand Chainer's internal architecture or contribute code to the project.

For information about using Chainer as a deep learning framework, refer to [Introduction to Chainer](#1). For details about specific core components, see [Core Components](#2).

## Contribution Workflow

The Chainer project follows a standard GitHub workflow for contributions, with some specific requirements for testing, documentation, and code quality.

### Development Setup

```mermaid
flowchart TD
    A["Fork Repository"] --> B["Clone Repository"]
    B --> C["Create Feature Branch"]
    C --> D["Install Dev Requirements"]
    D --> E["Implement Changes"]
    E --> F["Run Tests"]
    F -- "Tests Pass" --> G["Submit PR"]
    F -- "Tests Fail" --> E
    G --> H["Code Review"]
    H -- "Changes Requested" --> E
    H -- "Approved" --> I["Merge"]
```

Sources: [docs/source/conf.py:45-63]()

### Pull Request Checklist

1. Code follows PEP 8 style guidelines
2. All tests pass (unit tests and integration tests)
3. New features include appropriate tests
4. All functions and classes have docstrings in the specified format
5. Changes are documented in the appropriate section
6. Code supports both Python 2.7 and Python 3.5+

## Documentation System

Chainer uses Sphinx for documentation generation with several extensions to support API documentation, cross-referencing, and math notation.

### Documentation Structure

```mermaid
flowchart LR
    A["Source Code\nDocstrings"] --> B["Sphinx autodoc"]
    C["RST Files"] --> B
    B --> D["HTML/PDF\nDocumentation"]
    E["autosummary_check"] --> D
    F["docstring_check"] --> D
```

Sources: [docs/source/conf.py:53-63](), [docs/source/conf.py:369-380]()

### Docstring Format

Chainer uses Napoleon extension for Google-style docstrings. All docstrings are processed through the `_autodoc_process_docstring` function, which performs formatting and validation checks.

```
def function_name(param1, param2):
    """Short description of function.
    
    Longer description of function if needed.
    
    Args:
        param1 (type): Description of parameter 1.
        param2 (type): Description of parameter 2.
            
    Returns:
        type: Description of return value.
            
    Raises:
        ExceptionType: Description of when this exception is raised.
            
    Note:
        Additional notes and examples.
    """
```

Sources: [docs/source/conf.py:143-145](), [docs/source/conf.py:374-375]()

### API Documentation Linking

The documentation system automatically generates links to source code for all documented functions, classes, and methods. This is handled by the `linkcode_resolve` function which determines the GitHub URL for each documented item.

```mermaid
flowchart TD
    A["Documentation\nReference"] --> B["linkcode_resolve"]
    B --> C["_import_object_from_name"]
    C --> D["_get_sourcefile_and_linenumber"]
    D --> E["_get_source_relative_path"]
    E --> F["GitHub URL\nto Source Code"]
```

Sources: [docs/source/conf.py:452-477](), [docs/source/conf.py:383-399]()

## Testing Framework

Chainer has a comprehensive testing framework to ensure code correctness and prevent regressions.

### Test Structure

The tests in Chainer are organized by module and functionality:

| Test Type | Purpose | Location |
|-----------|---------|----------|
| Unit Tests | Test individual functions and classes | tests/chainer_tests/ |
| Integration Tests | Test interactions between components | tests/chainermn_tests/ |
| ChainerX Tests | Test ChainerX functionality | tests/chainerx_tests/ |
| Backend Tests | Test device-specific functionality | tests/chainer_tests/backends_tests/ |
| Function Tests | Test specific functions | tests/chainer_tests/functions_tests/ |

### Gradient Checking

A critical part of testing in Chainer is gradient checking, which verifies that gradients are correctly computed for all functions. This is crucial for ensuring the correctness of backpropagation.

```mermaid
flowchart TD
    A["Function Implementation"] --> B["Forward Pass"]
    A --> C["Backward Pass"]
    B --> D["Numerical Gradient\nComputation"]
    C --> E["Analytical Gradient\nComputation"]
    D --> F["Compare Gradients"]
    E --> F
    F -- "Match" --> G["Test Passes"]
    F -- "Differ" --> H["Test Fails"]
```

Sources: [docs/source/conf.py:347-363]()

## Code Organization

Chainer is organized into several key modules that implement different parts of the framework.

### Main Module Structure

```mermaid
flowchart TD
    A["chainer"] --> B["backends"]
    A --> C["functions"]
    A --> D["links"]
    A --> E["training"]
    A --> F["optimizers"]
    A --> G["iterators"]
    A --> H["serializers"]
    
    B --> B1["cuda"]
    B --> B2["intel64"]
    B --> B3["chainerx"]
    
    C --> C1["activation"]
    C --> C2["array"]
    C --> C3["connection"]
    C --> C4["loss"]
    C --> C5["math"]
    C --> C6["normalization"]
    C --> C7["pooling"]
    
    D --> D1["connection"]
    D --> D2["normalization"]
    D --> D3["model"]
    
    E --> E1["extensions"]
    E --> E2["triggers"]
    E --> E3["updaters"]
```

Sources: [docs/source/conf.py:347-363]()

### Core Classes and Relationships

The following diagram shows the key classes in Chainer and their relationships:

```mermaid
classDiagram
    Variable --> FunctionNode
    FunctionNode --> Variable
    Link --> Parameter
    Chain --> Link
    ChainList --> Link
    Optimizer --> Link
    Updater --> Optimizer
    Trainer --> Updater
    Trainer --> Extensions
    
    class Variable {
        +data
        +grad
        +creator
        +backward()
    }
    
    class FunctionNode {
        +inputs
        +outputs
        +forward()
        +backward()
    }
    
    class Link {
        +params
        +forward()
    }
    
    class Chain {
        +links
        +forward()
    }
    
    class Optimizer {
        +target
        +update()
    }
    
    class Trainer {
        +updater
        +extensions
        +run()
    }
```

Sources: [docs/source/conf.py:347-363]()

## Development Tools and Utilities

### Continuous Integration

Chainer uses Travis CI and AppVeyor for continuous integration testing. These services automatically run tests on different platforms and Python versions whenever code is pushed to GitHub.

The CI process includes:
1. Linting with flake8
2. Running unit tests
3. Testing documentation builds
4. Testing various configurations (CPU-only, GPU, different Python versions)

### Documentation Checks

Two custom checks are run during documentation builds:

1. `_docstring_check` - Verifies docstring format and completeness
2. `_autosummary_check` - Ensures all public API elements are properly included in documentation

Sources: [docs/source/conf.py:21-23](), [docs/source/conf.py:374-380]()

## Best Practices for Contributing

### Adding New Functions

When adding a new function to Chainer, follow these steps:

1. Implement the forward and backward passes
2. Add comprehensive tests, including gradient checking
3. Document the function with properly formatted docstrings
4. Add the function to the appropriate module's `__init__.py`
5. Consider backward compatibility and performance implications

### Adding New Links

When adding a new Link (neural network layer), follow these steps:

1. Implement the `__init__` and `forward` methods
2. Register all parameters properly
3. Add comprehensive tests
4. Document the Link with properly formatted docstrings
5. Consider serialization behavior

### Code Style

Chainer follows standard Python conventions with some specific requirements:

1. Follow PEP 8 style guidelines
2. Use Google-style docstrings
3. Keep functions and methods focused and single-purpose
4. Use appropriate type annotations where possible
5. Maintain backward compatibility when modifying existing APIs

## ChainerX Development

ChainerX is the accelerated C++ backend of Chainer, designed for performance. Developing for ChainerX involves both Python and C++ code.

### Building ChainerX from Source

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Install Build Dependencies"]
    B --> C["Build C++ Core"]
    C --> D["Build Python Bindings"]
    D --> E["Install in Development Mode"]
```

### ChainerX Python-C++ Interface

ChainerX uses pybind11 to create Python bindings for the C++ implementation. When extending ChainerX, developers need to:

1. Implement the core functionality in C++
2. Create Python bindings for the C++ implementation
3. Add Python wrapper classes as needed
4. Ensure consistent behavior between pure Python and C++ implementations

Sources: [docs/source/conf.py:347-363]()

## Documentation Reference

For detailed information about the documentation system used in Chainer, refer to [Documentation System](#8.1).

---

