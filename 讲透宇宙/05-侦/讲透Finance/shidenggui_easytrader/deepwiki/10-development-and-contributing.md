<!-- source: DeepWiki mcp.deepwiki.com · repo shidenggui/easytrader · page 10 Development and Contributing · fetched 2026-11-12 -->

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bumpversion.cfg](.bumpversion.cfg)
- [.gitignore](.gitignore)
- [mkdocs.yml](mkdocs.yml)
- [setup.py](setup.py)

</details>



This page provides technical guidance for developers who want to contribute to the easytrader project. It covers development environment setup, project structure, coding standards, and contribution workflows. For information about using easytrader as an end user, please refer to the [Overview](#1) and [Installation and Setup](#2) pages instead.

## Development Environment Setup

To set up a development environment for easytrader, follow these steps:

1. Clone the repository:
   ```bash
   git clone https://github.com/shidenggui/easytrader.git
   cd easytrader
   ```

2. Create a virtual environment (optional but recommended):
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install dependencies in development mode:
   ```bash
   pip install -e .
   ```

4. Install optional dependencies if needed:
   ```bash
   pip install -e ".[miniqmt]"
   ```

### Dependencies

easytrader has the following dependencies:

| Category | Packages |
|----------|----------|
| Core | requests, six, easyutils, flask, pywinauto, pillow, pandas |
| Optional | xtquant (for miniqmt interface) |
| Development | pytest (testing), bump2version (versioning) |

Sources: [setup.py:16-27]()

## Project Structure

The easytrader project is organized into the following main components:

```mermaid
graph TD
    subgraph "easytrader Package"
        API["api.py (Main entry point)"]
        ClientTraders["client.py (Desktop client automation)"]
        WebTraders["webtrader.py (Web platform access)"]
        Followers["follower.py (Strategy following)"]
        Utils["utils/ (Helper modules)"]
        Config["config/ (JSON configurations)"]
    end
    
    API --> ClientTraders
    API --> WebTraders
    API --> Followers
    ClientTraders --> Config
    WebTraders --> Config
    ClientTraders --> Utils
    WebTraders --> Utils
    Followers --> Utils
```

Sources: [setup.py:33-38]()

### Module Relationship and Contribution Areas

```mermaid
graph TD
    subgraph "Development Areas"
        Core["Core Libraries"]
        BrokerIntegration["Broker Integrations"]
        WebInterface["Web Interfaces"]
        StrategyFollowing["Strategy Following"]
        Testing["Testing & Quality"]
        Documentation["Documentation"]
    end
    
    Core --> |"client.py, webtrader.py, api.py"| CoreFiles
    BrokerIntegration --> |"yh.py, ht.py, etc."| BrokerFiles
    WebInterface --> |"xq_client.py"| WebFiles
    StrategyFollowing --> |"follower.py, jq_follower.py"| FollowerFiles
    Testing --> |"test_*.py"| TestFiles
    Documentation --> |"docs/, README.md"| DocFiles
    
    subgraph "File Organization"
        CoreFiles["Core Implementation Files"]
        BrokerFiles["Broker-specific Files"]
        WebFiles["Web Platform Files"]
        FollowerFiles["Strategy Follower Files"]
        TestFiles["Test Files"]
        DocFiles["Documentation Files"]
    end
```

Sources: [setup.py:33-38]()

## Contribution Workflow

### Getting Started

1. Fork the repository on GitHub
2. Clone your fork locally
3. Create a feature branch
4. Make your changes
5. Run tests
6. Submit a pull request

### Contribution Areas

Here are the main areas where contributions are welcome:

1. **Broker support**: Adding or updating support for additional broker platforms
2. **Web platform integration**: Enhancing existing web platform support
3. **Feature improvements**: Adding new features or improving existing ones
4. **Bug fixes**: Addressing issues in the existing codebase
5. **Documentation**: Improving or translating documentation
6. **Tests**: Adding or enhancing test coverage

## Coding Standards

easytrader follows Python best practices:

1. Follow PEP 8 style guidelines
2. Use docstrings for functions and classes
3. Maintain backward compatibility when possible
4. Add tests for new functionality
5. Keep the code structure aligned with the existing architecture

### Class Extension Guidelines

When adding support for a new broker, follow this inheritance pattern:

```mermaid
classDiagram
    class IClientTrader {
        <<interface>>
        +basic interface methods
    }
    
    class ClientTrader {
        +common implementation
    }
    
    class BaseLoginClientTrader {
        +login mechanisms
    }
    
    class NewBrokerTrader {
        +broker_type: "new_broker"
        +broker-specific overrides
    }
    
    IClientTrader <|.. ClientTrader
    ClientTrader <|-- BaseLoginClientTrader
    BaseLoginClientTrader <|-- NewBrokerTrader
```

Sources: System architecture diagrams provided

## Testing

The project uses pytest for testing. To run tests:

```bash
pytest
```

When contributing new code, ensure:
1. Your changes don't break existing functionality
2. New features have appropriate test coverage
3. Edge cases are properly handled and tested

## Documentation

The project uses MkDocs for documentation:

```bash
# Install MkDocs if needed
pip install mkdocs

# Build documentation
mkdocs build

# Serve documentation locally
mkdocs serve
```

Documentation files are in the `docs/` directory. The documentation structure is defined in `mkdocs.yml`.

Sources: [mkdocs.yml:1-15]()

## Version Management and Release Process

The project uses bump2version to manage version numbers:

```bash
# For a patch release (0.23.6 → 0.23.7)
bump2version patch

# For a minor release (0.23.6 → 0.24.0)
bump2version minor

# For a major release (0.23.6 → 1.0.0)
bump2version major
```

When bumping the version, the tool automatically:
1. Updates version in `easytrader/__init__.py` and `setup.py`
2. Commits the changes
3. Creates a git tag with the new version number

Sources: [.bumpversion.cfg:1-7]()

### Release Checklist

Before releasing a new version:
1. Ensure all tests pass
2. Update documentation if needed
3. Update the CHANGELOG (if applicable)
4. Bump the version using bump2version
5. Push the changes and tags to GitHub
6. Build and upload to PyPI

```bash
# Build distribution packages
python setup.py sdist bdist_wheel

# Upload to PyPI
twine upload dist/*
```

## Best Practices for Contributions

1. **Focus on one feature/fix per pull request**: This makes code review easier and more efficient.
2. **Provide detailed descriptions**: When submitting pull requests, provide clear descriptions of what your changes do and why they are needed.
3. **Be responsive to feedback**: Be open to suggestions and feedback during code review.
4. **Follow existing patterns**: Look at existing code to understand the design patterns and coding style used in the project.
5. **Test thoroughly**: Make sure your changes work as expected in various scenarios.