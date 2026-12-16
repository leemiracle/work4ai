<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/robotics_transformer · page 5 Development and Contribution · fetched 2026-11-24 -->

# Development and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pylintrc](.pylintrc)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This page provides comprehensive information for developers who want to contribute to the Robotics Transformer (RT-1) project. It covers the contribution process, code style requirements, licensing, and best practices for development. For information about using pre-trained models, see [Model Usage](#4).

## Contribution Process

Contributing to RT-1 involves several steps, from setting up your development environment to submitting your changes for review. The project follows standard GitHub workflows for open source contributions.

```mermaid
flowchart TD
    A["Fork Repository"] --> B["Clone Locally"]
    B --> C["Create Branch"]
    C --> D["Make Changes"]
    D --> E["Run Tests"]
    E --> F["Commit Changes"]
    F --> G["Push to Fork"]
    G --> H["Create Pull Request"]
    H --> I["Code Review"]
    I --> J["Address Feedback"]
    J --> K["Changes Merged"]

    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
    style F fill:white,stroke:black
    style G fill:white,stroke:black
    style H fill:white,stroke:black
    style I fill:white,stroke:black
    style J fill:white,stroke:black
    style K fill:white,stroke:black
```

Sources: [CONTRIBUTING.md:20-24]()

### Setting Up Development Environment

Before contributing, set up your development environment:

1. Fork the repository on GitHub
2. Clone your fork locally
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Set up pre-commit hooks (if applicable)

## Code Style Guidelines

RT-1 follows the Google Python Style Guide. The project uses pylint for code style enforcement with a custom configuration.

### Pylint Configuration

The project includes a comprehensive `.pylintrc` configuration file that enforces code quality and style consistency.

Key style requirements:

| Style Rule | Configuration |
|------------|---------------|
| Line Length | 80 characters maximum |
| Indentation | 2 spaces |
| Naming Convention | snake_case for functions and variables |
| | CamelCase for classes |
| Import Order | Standard library, then third-party, then project imports |
| Docstrings | Required for public functions and classes |
| Quote Consistency | Enforced within modules |

```mermaid
flowchart LR
    A["Development"] --> B["Linting Check"]
    B --> C{"Passes?"}
    C -->|"Yes"| D["Commit"]
    C -->|"No"| E["Fix Issues"]
    E --> B
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
```

Sources: [.pylintrc:1-7](), [.pylintrc:270-286]()

### Function and Class Naming

The project enforces specific naming patterns for different code elements:

| Code Element | Pattern | Example |
|--------------|---------|---------|
| Functions | snake_case | `process_image()` |
| Classes | CamelCase | `TransformerNetwork` |
| Methods | snake_case or camelCase | `get_token()` or `getToken()` |
| Constants | UPPER_CASE | `MAX_TOKENS` |
| Variables | snake_case | `image_tokens` |

Sources: [.pylintrc:205-232]()

## Contributor License Agreement

All contributions to RT-1 must be accompanied by a Contributor License Agreement (CLA).

```mermaid
flowchart TD
    A["Start Contributing"] --> B{"CLA Signed?"}
    B -->|"Yes"| C["Proceed with Contribution"]
    B -->|"No"| D["Sign CLA"]
    D --> E["https://cla.developers.google.com/"]
    E --> C
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
```

Important CLA notes:
- You retain copyright to your contribution
- The CLA gives permission to use and redistribute your contributions
- Generally only needs to be submitted once, even across different Google projects

Sources: [CONTRIBUTING.md:6-17]()

## Code Review Process

All submissions to RT-1, including those from project maintainers, require code review through GitHub pull requests.

### Code Review Workflow

```mermaid
sequenceDiagram
    participant C as "Contributor"
    participant R as "Reviewer"
    participant M as "Maintainer"
    
    C->>R: Submit Pull Request
    R->>C: Provide Feedback
    C->>R: Address Feedback
    R->>M: Approve Changes
    M->>C: Merge Contribution
    
    Note over C,M: Multiple review cycles may be needed
```

Sources: [CONTRIBUTING.md:20-24]()

## Community Guidelines

The RT-1 project follows [Google's Open Source Community Guidelines](https://opensource.google/conduct/). Contributors are expected to adhere to these guidelines in all interactions related to the project.

Sources: [CONTRIBUTING.md:26-29]()

## Testing Guidelines

When contributing to RT-1, ensure your changes include appropriate tests:

1. Run existing tests to verify your changes don't break functionality:
   ```bash
   bazel test //...
   ```
2. Add new tests for any new functionality
3. Ensure tests pass before submitting a pull request

## Code Organization

Understanding the RT-1 codebase structure is essential for effective contribution:

```mermaid
graph TD
    A["robotics_transformer/"] --> B["data/"]
    A --> C["models/"]
    C --> D["transformer_network.py<br>Core transformer architecture"]
    C --> E["film_efficientnet.py<br>Image tokenizer backbone"]
    C --> F["token_learner.py<br>Token compression"]
    A --> G["train/"]
    G --> H["train_lib.py<br>Training utilities"]
    A --> I["config/"]
    I --> J["rt1_model_config.py<br>Model configuration"]
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
    style F fill:white,stroke:black
    style G fill:white,stroke:black
    style H fill:white,stroke:black
    style I fill:white,stroke:black
    style J fill:white,stroke:black
```

When contributing, ensure your changes align with the existing code organization pattern.

## Best Practices for RT-1 Development

When developing for RT-1, follow these best practices:

1. **Modular Design**: Keep components modular and focused on a single responsibility
2. **Comprehensive Documentation**: Add docstrings to all public functions and classes
3. **Type Annotations**: Use Python type annotations for better code clarity
4. **Backward Compatibility**: Maintain compatibility with existing checkpoints when possible
5. **Performance Considerations**: Consider performance implications, especially for inference path
6. **Error Handling**: Implement proper error handling and logging

## Conclusion

Contributing to the RT-1 project involves adhering to specific code style guidelines, following the contribution workflow, and participating in the code review process. By following these guidelines, you can help improve the Robotics Transformer project while maintaining high code quality standards.

For more detailed information about the technical implementation, please refer to the [Technical Reference](#6) section.

---

