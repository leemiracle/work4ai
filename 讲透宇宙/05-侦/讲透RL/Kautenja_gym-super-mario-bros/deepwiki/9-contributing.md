<!-- source: DeepWiki mcp.deepwiki.com · repo Kautenja/gym-super-mario-bros · page 9 Contributing · fetched 2026-12-07 -->

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.gitignore](.gitignore)

</details>



This document provides guidelines for contributing to the gym-super-mario-bros project. Whether you're reporting bugs, suggesting features, or submitting code changes, this guide will help you navigate the contribution process effectively.

## Overview of Contribution Process

The gym-super-mario-bros project welcomes contributions from the community. Before contributing, it's important to understand the overall process and the repository structure.

```mermaid
flowchart TD
    A["Identify Contribution Type"] --> B["Bug Report"]
    A --> C["Feature Request"]
    A --> D["Code Contribution"]
    
    B --> E["Create Issue using Bug Template"]
    C --> F["Create Issue using Feature Template"]
    D --> G["Fork Repository"]
    
    E --> H["Issue Discussion"]
    F --> H
    G --> I["Create Branch"]
    
    H --> J["Fix Approved"]
    I --> K["Implement Changes"]
    
    J --> L["Implement Fix"]
    K --> M["Run Tests"]
    L --> M
    
    M --> N["Create Pull Request"]
    N --> O["Code Review"]
    O --> P["Merge"]
```

The diagram above illustrates the typical contribution workflow, from identifying the type of contribution to the final merge of approved changes.

Sources: `.github/ISSUE_TEMPLATE/bug_report.md`, `.github/ISSUE_TEMPLATE/feature_request.md`

## Setting Up Development Environment

To contribute code to the project, you'll need to set up a local development environment.

```mermaid
flowchart LR
    A["Fork Repository"] --> B["Clone Repository"]
    B --> C["Setup Virtual Environment"]
    C --> D["Install Dependencies"]
    D --> E["Install Package in Development Mode"]
    E --> F["Ready to Contribute"]
```

### Installation Steps

1. Fork the repository on GitHub
2. Clone your fork locally:
   ```bash
   git clone https://github.com/YOUR_USERNAME/gym-super-mario-bros.git
   cd gym-super-mario-bros
   ```
3. Create a virtual environment (optional but recommended):
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```
4. Install dependencies and the package in development mode:
   ```bash
   pip install -e .
   pip install -e ".[test]"  # Installs test dependencies
   ```

## Reporting Issues

The project uses GitHub Issues for tracking bugs and feature requests. When reporting issues, please use the appropriate issue template.

### Bug Reports

When reporting a bug, follow these guidelines to help maintainers reproduce and fix the issue:

1. Use the Bug Report template
2. Provide a clear description of the bug
3. Include a reproduction script with environment details
4. Describe the expected behavior
5. Add screenshots if applicable

Here's the recommended structure for a bug report script:

```python
import sys
import pkg_resources
import platform
print(platform.platform())
print(sys.version_info)
print(pkg_resources.get_distribution("nes-py").version)
print(pkg_resources.get_distribution("gym-super-mario-bros").version)
# Your reproduction code here
```

### Feature Requests

For suggesting new features:

1. Use the Feature Request template
2. Clearly describe the problem your feature would solve
3. Explain your proposed solution
4. List any alternative solutions you've considered
5. Add any context that might help (code snippets, diagrams)

Sources: `.github/ISSUE_TEMPLATE/bug_report.md`, `.github/ISSUE_TEMPLATE/feature_request.md`

## Pull Request Process

```mermaid
flowchart TD
    A["Fork Repository"] --> B["Create Branch"]
    B --> C["Implement Changes"]
    C --> D["Run Tests"]
    D -->|"Tests Pass"| E["Submit Pull Request"]
    D -->|"Tests Fail"| C
    E --> F["Code Review"]
    F -->|"Changes Requested"| C
    F -->|"Approved"| G["Merge"]
```

### Pull Request Guidelines

1. **Create a Branch**: Create a branch with a descriptive name related to the issue or feature you're working on.

2. **Write Quality Code**:
   - Follow the project's coding style
   - Add appropriate documentation
   - Include tests for new functionality
   - Ensure all tests pass

3. **Submit a Pull Request**:
   - Provide a clear description of the changes
   - Reference any related issues
   - Explain how to test your changes
   - Highlight any notable implementation details

4. **Code Review Process**:
   - Address any feedback from reviewers
   - Make requested changes
   - Ensure tests continue to pass

5. **Merge**: Once approved, your changes will be merged into the main codebase.

## Code Style Guidelines

The gym-super-mario-bros project follows standard Python conventions:

| Aspect | Guideline |
|--------|-----------|
| Style | Follow PEP 8 |
| Docstrings | Use Google-style docstrings |
| Import Order | Standard library, third-party, local modules |
| Line Length | Limit to 79 characters |
| Naming | Snake case for functions and variables, CamelCase for classes |

Example of proper docstring format:

```python
def function_name(param1, param2):
    """Short description of function.
    
    Longer description explaining details if necessary.
    
    Args:
        param1: Description of first parameter
        param2: Description of second parameter
        
    Returns:
        Description of return value
        
    Raises:
        ExceptionType: When and why this exception is raised
    """
    # Function implementation
```

## Testing Guidelines

The project uses pytest for testing. When contributing code:

1. **Run Existing Tests**: Ensure your changes don't break existing functionality
   ```bash
   pytest
   ```

2. **Add New Tests**: Write tests for any new functionality

3. **Test Different Configurations**: If applicable, test with different ROM modes, action spaces, etc.

## Repository Structure

Understanding the repository structure will help you contribute more effectively:

```mermaid
graph TB
    A["gym_super_mario_bros/"] --> B["__init__.py"]
    A --> C["actions.py"]
    A --> D["envs/"]
    A --> E["roms/"]
    A --> F["wrappers/"]
    
    D --> G["smb_env.py"]
    D --> H["smb_random_stages_env.py"]
    
    F --> I["joypad_space.py"]
    
    J[".github/"] --> K["ISSUE_TEMPLATE/"]
    K --> L["bug_report.md"]
    K --> M["feature_request.md"]
    
    N["tests/"] --> O["Test Modules"]
```

This diagram shows the main components of the repository, helping you locate relevant files for your contribution.

## Contribution Types to Environment Registration System

```mermaid
graph LR
    A["Contribution Types"] --> B["New Environment Type"]
    A --> C["ROM Mode Extension"]
    A --> D["Action Space Modification"]
    A --> E["Reward Structure Enhancement"]
    
    B --> F["_register_mario_env()"]
    C --> G["ROM Class Implementation"]
    D --> H["JoypadSpace Class"]
    E --> I["_get_reward() Method"]
```

This diagram maps contribution types to specific code components, helping you understand where different types of changes should be made.

Sources: `.github/ISSUE_TEMPLATE/bug_report.md`, `.github/ISSUE_TEMPLATE/feature_request.md`

## Additional Resources

For more information about the gym-super-mario-bros project, refer to these wiki pages:

- For testing details, see [Testing](#8)
- For environment architecture, see [Core Environment Architecture](#3)
- For action spaces, see [Action Spaces](#4)

## Conclusion

Contributions to gym-super-mario-bros are greatly appreciated. By following these guidelines, you help maintain the quality and consistency of the project. If you have any questions about contributing that aren't addressed here, please open an issue for clarification.