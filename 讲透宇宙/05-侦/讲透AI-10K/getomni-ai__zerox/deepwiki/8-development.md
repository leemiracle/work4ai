<!-- source: DeepWiki mcp.deepwiki.com · repo getomni-ai/zerox · page 8 Development · fetched 2026-11-19 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [.gitignore](.gitignore)
- [.npmignore](.npmignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [commitlint.config.js](commitlint.config.js)
- [node-zerox/tests/index.ts](node-zerox/tests/index.ts)
- [node-zerox/tests/performance.test.ts](node-zerox/tests/performance.test.ts)
- [node-zerox/tests/utils.ts](node-zerox/tests/utils.ts)
- [shared/inputs/0001.png](shared/inputs/0001.png)
- [shared/inputs/0002.pdf](shared/inputs/0002.pdf)
- [shared/outputs/0001.md](shared/outputs/0001.md)
- [shared/outputs/0002.md](shared/outputs/0002.md)

</details>



This page provides guidelines for contributing to the zerox project, covering development environment setup, coding conventions, testing procedures, and contribution workflows. For information about using the zerox APIs, refer to [Node.js SDK](#3) and [Python SDK](#4).

## Setting Up Your Development Environment

To contribute to zerox, you'll need to set up development environments for both the Node.js and Python components of the project.

### Prerequisites

- Node.js (14.x or later recommended)
- Python 3.8 or later
- Git

### Clone and Setup

1. Clone the repository:
   ```bash
   git clone https://github.com/getomni-ai/zerox.git
   cd zerox
   ```

2. Install Node.js dependencies:
   ```bash
   cd node-zerox
   npm install
   ```

3. Install Python dependencies:
   ```bash
   cd ../py_zerox
   pip install -e .
   ```

4. Install pre-commit hooks:
   ```bash
   pip install pre-commit
   pre-commit install
   ```

Sources: [.gitignore](), [.npmignore]()

## Project Structure

The zerox repository is organized into several key components:

```mermaid
flowchart TD
    subgraph "Repository Structure"
        root["zerox/"]
        node["node-zerox/"]
        py["py_zerox/"]
        shared["shared/"]
        assets["assets/"]
        
        root --> node
        root --> py
        root --> shared
        root --> assets
        
        node --> node_src["src/: Source code"]
        node --> node_dist["dist/: Compiled output"]
        node --> node_tests["tests/: Test files"]
        
        py --> py_src["pyzerox/: Source code"]
        py --> py_tests["tests/: Test files"]
        
        shared --> inputs["inputs/: Test documents"]
        shared --> outputs["outputs/: Reference outputs"]
    end
```

### Key Components

- **node-zerox/**: Main Node.js implementation
  - **src/**: TypeScript source files
  - **dist/**: Compiled JavaScript output
  - **tests/**: Test files and testing utilities

- **py_zerox/**: Python implementation
  - **pyzerox/**: Source code
  - **tests/**: Test files

- **shared/**: Shared resources between Node.js and Python implementations
  - **inputs/**: Test document files
  - **outputs/**: Reference output files

Sources: [.gitignore](), [.npmignore]()

## Development Workflow

### Code Integration Flow

```mermaid
flowchart LR
    subgraph "Development Workflow"
        clone["Clone Repository"]
        branch["Create Branch"]
        dev["Make Changes"]
        test["Run Tests"]
        lint["Run Linters"]
        commit["Commit Changes"]
        pr["Submit Pull Request"]
        review["Code Review"]
        merge["Merge"]
        
        clone --> branch
        branch --> dev
        dev --> test
        test --> lint
        lint --> commit
        commit --> pr
        pr --> review
        review --> merge
    end
```

### Branch Strategy

- Use feature branches for new features
- Use fix branches for bug fixes
- Branch names should be descriptive and follow the pattern: `type/description`
  - Examples: `feature/azure-support`, `fix/pdf-conversion-error`

Sources: [commitlint.config.js]()

## Coding Conventions

### General Guidelines

Code styling is enforced via EditorConfig settings and pre-commit hooks.

```mermaid
flowchart TD
    subgraph "Coding Standards Enforcement"
        code["Write Code"]
        precommit["Pre-commit Hooks"]
        lint["Code Linting"]
        format["Code Formatting"]
        commit["Commit"]
        
        code --> precommit
        precommit --> lint
        precommit --> format
        lint --> commit
        format --> commit
    end
```

### File Formatting

| File Type | Indent Style | Indent Size | Line Endings | Trailing Whitespace |
|-----------|--------------|-------------|--------------|---------------------|
| Python    | Space        | 4           | LF           | Trim                |
| JS/TS     | Space        | 2           | LF           | Trim                |
| YAML/YML  | Space        | 2           | LF           | Trim                |
| JSON      | Space        | 2           | LF           | Trim                |
| Markdown  | Space        | 2           | LF           | Trim                |

Sources: [.editorconfig]()

### Python-Specific Guidelines

- Code is formatted using Black with a line length of 100
- Linting is performed using Ruff

Sources: [.pre-commit-config.yaml]()

### Commit Message Guidelines

The project uses conventional commits format with commitlint for enforcement:

```
<type>(<scope>): <description>

[optional body]

[optional footer]
```

Types include:
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style changes (formatting, etc.)
- `refactor`: Code changes that neither fix bugs nor add features
- `test`: Adding or updating tests
- `chore`: Changes to the build process or auxiliary tools

Examples:
- `feat(nodejs): add support for Azure OpenAI`
- `fix(python): resolve PDF conversion issue`

Sources: [commitlint.config.js]()

## Testing

Testing is crucial for ensuring code quality and preventing regressions. Both the Node.js and Python implementations have dedicated testing frameworks.

### Testing Structure

```mermaid
flowchart TD
    subgraph "Testing Architecture"
        test_input["Test Input Documents"]
        test_framework["Test Framework"]
        test_run["Test Runner"]
        test_results["Test Results"]
        
        test_input --> test_framework
        test_framework --> test_run
        test_run --> test_results
        
        subgraph "Unit Tests"
            unit_utils["Utility Functions"]
            unit_parsing["Document Parsing"]
            unit_models["Model Integration"]
        end
        
        subgraph "Integration Tests"
            int_e2e["End-to-End Flow"]
            int_apis["API Integration"]
        end
        
        subgraph "Performance Tests"
            perf_concurrency["Concurrency Tests"]
            perf_large_docs["Large Document Tests"]
        end
        
        test_framework --> unit_utils
        test_framework --> unit_parsing
        test_framework --> unit_models
        test_framework --> int_e2e
        test_framework --> int_apis
        test_framework --> perf_concurrency
        test_framework --> perf_large_docs
    end
```

### Running Tests

#### Node.js Tests

```bash
cd node-zerox
npm test
```

For performance tests specifically:

```bash
npm run test:performance
```

#### Python Tests

```bash
cd py_zerox
pytest
```

### Writing Tests

Tests should be added for:
- New features
- Bug fixes
- Edge cases

When writing tests, use the existing test utilities and fixtures where possible.

Sources: [node-zerox/tests/performance.test.ts](), [node-zerox/tests/index.ts](), [node-zerox/tests/utils.ts]()

## Performance Testing

The project includes specific performance testing capabilities to evaluate throughput and scaling characteristics of the OCR and extraction functionality.

### Performance Testing Framework

The Node.js implementation includes a performance testing framework that:
- Measures processing time per page
- Tests varying concurrency settings
- Compares performance across different batch sizes

The performance test framework can operate with real LLM API calls or with mocked responses for faster development cycles.

### Running Performance Tests

Performance tests can be run with:

```bash
cd node-zerox
npm run test:performance
```

Sample output from performance tests shows processing times and efficiency improvements with increased concurrency:

| Pages | Time (concurrency=20) (s) | Time (concurrency=50) (s) | Improvement |
|-------|---------------------------|---------------------------|-------------|
| 1     | 0.05                      | 0.03                      | 40.0%       |
| 10    | 0.25                      | 0.15                      | 40.0%       |
| 20    | 0.42                      | 0.26                      | 38.1%       |
| 50    | 1.05                      | 0.65                      | 38.1%       |
| 100   | 2.10                      | 1.30                      | 38.1%       |

Sources: [node-zerox/tests/performance.test.ts:76-89](), [node-zerox/tests/performance.test.ts:110-137]()

## Code Structure and Organization

### Node.js SDK Architecture

```mermaid
flowchart TD
    subgraph "Node.js SDK Structure"
        index["index.ts: Main entry point"]
        types["types.ts: Type definitions"]
        
        subgraph "Models"
            model_interface["modelInterface.ts"]
            create_model["createModel.ts: Factory"]
            openai["openAI.ts"]
            azure["azure.ts"]
            bedrock["bedrock.ts"]
            google["google.ts"]
        end
        
        subgraph "Utils"
            file_utils["fileUtils.ts"]
            image_utils["imageUtils.ts"]
            pdf_utils["pdfUtils.ts"]
            extraction["extraction.ts"]
        end
        
        index --> model_interface
        index --> file_utils
        index --> image_utils
        index --> extraction
        
        create_model --> openai
        create_model --> azure
        create_model --> bedrock
        create_model --> google
        
        model_interface --> create_model
    end
```

### Python SDK Architecture

```mermaid
flowchart TD
    subgraph "Python SDK Structure"
        py_zerox["zerox.py: Main entry point"]
        py_types["types.py: Type definitions"]
        
        subgraph "Core"
            pdf_processor["pdf_processor.py"]
            image_processor["image_processor.py"]
            extraction["extraction.py"]
        end
        
        subgraph "Models"
            litellm["litellm_integration.py"]
            model_manager["model_manager.py"]
        end
        
        py_zerox --> pdf_processor
        py_zerox --> image_processor
        py_zerox --> extraction
        py_zerox --> litellm
        
        litellm --> model_manager
    end
```

Sources: [node-zerox/tests/performance.test.ts](), [node-zerox/tests/index.ts]()

## Pre-commit Hooks

The project uses pre-commit hooks to enforce code quality and consistency. The hooks perform various checks before allowing commits:

### Configured Hooks

- **General Checks**:
  - Checking for large files
  - Preventing direct commits to protected branches
  - Validating TOML, YAML, JSON, and XML files
  - Fixing end-of-file issues
  - Removing trailing whitespace
  - Normalizing line endings

- **Python-Specific Checks**:
  - Running Black code formatter (line length: 100)
  - Running Ruff linter with auto-fix capability

### Installing Pre-commit Hooks

```bash
pip install pre-commit
pre-commit install
```

### Running Hooks Manually

```bash
pre-commit run --all-files
```

Sources: [.pre-commit-config.yaml]()

## Continuous Integration

The project uses continuous integration to automatically test changes:

```mermaid
flowchart LR
    subgraph "CI Pipeline"
        pr["Pull Request"]
        lint["Lint Code"]
        test["Run Tests"]
        build["Build Packages"]
        deploy["Deploy Packages"]
        
        pr --> lint
        lint --> test
        test --> build
        build --> deploy
    end
```

## Contributing Guidelines

### How to Contribute

1. Fork the repository
2. Create a new branch for your feature or fix
3. Make your changes
4. Run the tests to ensure they pass
5. Submit a pull request

### Pull Request Process

1. Ensure your code follows the project's coding conventions
2. Update any relevant documentation
3. Include tests for your changes
4. Link to any related issues
5. Wait for code review and address feedback

### Issue Reporting

When reporting issues:
- Provide a clear description of the problem
- Include steps to reproduce
- Mention your environment (OS, Node.js version, Python version)
- Include relevant logs or screenshots

Sources: [.gitignore](), [.npmignore](), [.pre-commit-config.yaml](), [commitlint.config.js]()