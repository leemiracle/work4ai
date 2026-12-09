<!-- source: DeepWiki mcp.deepwiki.com · repo protectai/rebuff · page 7 Development Guide · fetched 2026-11-28 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-python-sdk.yml](.github/workflows/build-python-sdk.yml)
- [.github/workflows/javascript-tests.yaml](.github/workflows/javascript-tests.yaml)
- [.github/workflows/publish-python-sdk.yml](.github/workflows/publish-python-sdk.yml)
- [.github/workflows/python-tests.yaml](.github/workflows/python-tests.yaml)
- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [javascript-sdk/.mocharc.json](javascript-sdk/.mocharc.json)
- [javascript-sdk/tests/helpers.ts](javascript-sdk/tests/helpers.ts)
- [javascript-sdk/tsconfig.json](javascript-sdk/tsconfig.json)
- [python-sdk/Makefile](python-sdk/Makefile)
- [python-sdk/poetry.lock](python-sdk/poetry.lock)

</details>



This guide provides comprehensive instructions for developers who want to contribute to or extend Rebuff, focusing on development environment setup, workflows, and best practices. For information about the core architecture, refer to [Core Architecture](#2), and for deployment instructions, see [Deployment & Self-Hosting](#6).

## Project Structure Overview

Rebuff is organized into three primary components:

```mermaid
graph TD
    subgraph "Project Components"
        PythonSDK["Python SDK<br>(python-sdk/)"]
        JSSDK["JavaScript SDK<br>(javascript-sdk/)"]
        Server["Server/Playground<br>(server/)"]
    end
    
    subgraph "Build System"
        PyMakefile["python-sdk/Makefile"]
        TSConfig["javascript-sdk/tsconfig.json"]
        RootMakefile["Makefile"]
    end
    
    subgraph "CI/CD Workflows"
        PyTests[".github/workflows/python-tests.yaml"]
        JSTests[".github/workflows/javascript-tests.yaml"]
        BuildPy[".github/workflows/build-python-sdk.yml"]
        PublishPy[".github/workflows/publish-python-sdk.yml"]
    end
    
    PythonSDK --> PyMakefile
    JSSDK --> TSConfig
    RootMakefile --> PythonSDK
    RootMakefile --> JSSDK
    RootMakefile --> Server
    
    PythonSDK --> PyTests
    PythonSDK --> BuildPy
    PythonSDK --> PublishPy
    JSSDK --> JSTests
```

Sources: [Makefile:1-15](), [python-sdk/Makefile:1-36](), [javascript-sdk/tsconfig.json:1-22]()

## Setting Up Development Environment

### Prerequisites

- Python 3.11+
- Node.js and npm
- Poetry (for Python dependency management)
- Git

### Component Setup

#### Python SDK

```bash
cd python-sdk
make install-dev
```

This installs the Python SDK with development dependencies using Poetry.

#### JavaScript SDK

```bash
cd javascript-sdk
npm install
```

#### Server/Playground

```bash
cd server
npm install
```

#### One-Step Setup

You can initialize all components with a single command:

```bash
make init
```

Sources: [Makefile:1-15](), [python-sdk/Makefile:1-10]()

## Development Workflow

### Testing

#### Python SDK Testing

Run tests with:

```bash
# From python-sdk directory
make test

# OR from root directory
make test
```

Tests are implemented using pytest.

#### JavaScript SDK Testing

```bash
cd javascript-sdk
npm test
```

Tests use Mocha with TypeScript support configured in `.mocharc.json`.

Sources: [Makefile:3-4](), [python-sdk/Makefile:12-13](), [javascript-sdk/.mocharc.json:1-6]()

### Code Quality Tools

#### Python SDK

```bash
# Linting
cd python-sdk
make lint  # Runs both bandit and mypy

# Formatting
cd python-sdk
make format  # Runs black
```

#### JavaScript SDK

The JavaScript SDK uses TypeScript with strict configuration defined in `tsconfig.json`:

- Target: ES2017
- Module: ESNext
- Strict type checking
- Declaration files and source maps generation

Sources: [python-sdk/Makefile:25-35](), [javascript-sdk/tsconfig.json:1-22]()

## Versioning System

```mermaid
flowchart TD
    GitTag["Git Tag (v*)"] --> Dunamai["dunamai Tool"]
    Dunamai --> VersionFile["rebuff/_version.py"]
    Dunamai --> PoetryVersion["Poetry Version"]
    VersionFile --> BuildPackage["Build Package"]
    PoetryVersion --> BuildPackage
    BuildPackage --> PyPI["PyPI Publication"]
```

### Python SDK Versioning

The Python SDK uses semantic versioning with information derived from git tags:

```bash
VERSION ?= $(shell dunamai from git --style pep440 --format "{base}.dev{distance}+{commit}")
```

The version is set with:

```bash
make version
```

This updates both `rebuff/_version.py` and the Poetry configuration.

Sources: [python-sdk/Makefile:1-23](), [.github/workflows/publish-python-sdk.yml:1-47]()

## Continuous Integration & Deployment

Rebuff uses GitHub Actions for automated testing and deployment:

```mermaid
flowchart TD
    PR["Pull Request"] --> TestLabels["Check for<br>'okay-to-test'<br>Label"]
    PR -->|By Member| RunTests["Run Tests"]
    TestLabels -->|Has Label| RunTests
    MainPush["Push to main"] --> RunTests
    
    subgraph "Test Workflows"
        RunTests --> PythonTests["Python Tests<br>(python-tests.yaml)"]
        RunTests --> JSTests["JavaScript Tests<br>(javascript-tests.yaml)"]
    end
    
    TagPush["Tag Push (v*)"] --> PublishPy["Publish Python SDK<br>(publish-python-sdk.yml)"]
    PublishPy --> PyPIPub["PyPI Publication"]
```

### Workflow Descriptions

1. **Python Tests** (`.github/workflows/python-tests.yaml`):
   - Triggers on PR or push to main
   - Initializes server with `make init-server`
   - Runs tests with `make test`

2. **JavaScript Tests** (`.github/workflows/javascript-tests.yaml`):
   - Triggers on PR or push to main
   - Runs tests with `npm test`

3. **Build Python SDK** (`.github/workflows/build-python-sdk.yml`):
   - Builds the package on PRs and pushes to main
   - Performs a PyPI publish dry run

4. **Publish Python SDK** (`.github/workflows/publish-python-sdk.yml`):
   - Triggers when a tag with format `v*` is pushed
   - Publishes the package to PyPI

Sources: [.github/workflows/python-tests.yaml:1-59](), [.github/workflows/javascript-tests.yaml:1-50](), [.github/workflows/build-python-sdk.yml:1-50](), [.github/workflows/publish-python-sdk.yml:1-47]()

## Environment Variables

Many development and testing operations require specific environment variables:

| Variable | Description | Used By |
|----------|-------------|---------|
| `OPENAI_API_KEY` | OpenAI API key for model access | Python/JS SDKs |
| `PINECONE_API_KEY` | Pinecone API key | Vector DB integration |
| `PINECONE_ENVIRONMENT` | Pinecone environment | Vector DB integration |
| `PINECONE_INDEX_NAME` | Pinecone index name | Vector DB integration |
| `CHROMA_URL` | ChromaDB URL | JS SDK tests |
| `CHROMA_COLLECTION_NAME` | ChromaDB collection | JS SDK tests |
| `NEXT_PUBLIC_SUPABASE_URL` | Supabase URL | Server |
| `NEXT_PUBLIC_SUPABASE_ANON_KEY` | Supabase anon key | Server |
| `SUPABASE_SERVICE_KEY` | Supabase service key | Server |

For a complete list, refer to the workflow files in `.github/workflows/`.

Sources: [.github/workflows/python-tests.yaml:46-56](), [.github/workflows/javascript-tests.yaml:36-42](), [javascript-sdk/tests/helpers.ts:1-8]()

## Contributing Guidelines

### Pull Request Process

1. Create a branch for your changes
2. Make your changes, including tests and documentation
3. Submit a pull request
4. For external contributors, get the `okay-to-test` label from a maintainer
5. Wait for CI checks to pass
6. Address review comments

### Files to Ignore

The `.gitignore` file lists files that should not be committed:
- Environment files (`.env`, `.env.local`)
- Build directories (`dist/`, `build/`)
- Cache files (`.pytest_cache/`, `.mypy_cache/`, `__pycache__/`)
- Dependency directories (`node_modules/`)
- System files (`.DS_Store`)

Sources: [.gitignore:1-20](), [.github/workflows/python-tests.yaml:15-24](), [.github/workflows/javascript-tests.yaml:15-25]()

## Building for Production

### Python SDK

To build a production version of the Python SDK:

```bash
cd python-sdk
make build-prod
```

This sets the version based on git tags and builds the package with Poetry.

### Release Process

To release a new version:

1. Push a tag with version format `v*` (e.g., `v1.0.0`)
2. The GitHub Action will automatically:
   - Set the version from the tag
   - Build the package
   - Publish to PyPI

Sources: [python-sdk/Makefile:15-23](), [.github/workflows/publish-python-sdk.yml:31-46]()

---

