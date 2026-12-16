<!-- source: DeepWiki mcp.deepwiki.com · repo llmware-ai/llmware · page 9 Development · fetched 2026-11-13 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [devcontainer/README](devcontainer/README)
- [devcontainer/devcontainer.json](devcontainer/devcontainer.json)
- [devcontainer/devcontainer.json-single.bk](devcontainer/devcontainer.json-single.bk)
- [devcontainer/docker-compose.yaml](devcontainer/docker-compose.yaml)
- [tests/README.md](tests/README.md)
- [tests/configs/test_account_overrides.py](tests/configs/test_account_overrides.py)
- [tests/configs/test_path_overrides.py](tests/configs/test_path_overrides.py)
- [tests/library/test_library.py](tests/library/test_library.py)

</details>



This page covers development environment setup, testing procedures, and contribution guidelines for the llmware codebase. It provides instructions for setting up containerized development environments, running the test suite, and following best practices for code contributions.

For information about specific deployment patterns and production configurations, see [Deployment Patterns](#7.3). For details about installation procedures for end users, see [Installation](#6.1).

## Development Environment Setup

The llmware project provides a containerized development environment using VS Code dev containers and Docker Compose. This setup includes all necessary dependencies and supporting services for development and testing.

### Container Architecture

```mermaid
graph TB
    subgraph "Development Container Environment"
        VSCode["VS Code Dev Container<br/>provocoai/llmware:dev-01"]
        DevContainer["devcontainer.json<br/>Configuration"]
        DockerCompose["docker-compose.yaml<br/>Service Orchestration"]
    end
    
    subgraph "Supporting Services"
        MongoDB["mongodb<br/>mongo:5.0.10<br/>Port 27017"]
        Milvus["milvus<br/>milvusdb/milvus:v2.3.0<br/>Port 19530"]
        Etcd["milvus-etcd<br/>quay.io/coreos/etcd:v3.5.5<br/>Port 2379"]
        Minio["milvus-minio<br/>minio/minio<br/>Port 9000/9001"]
        Neo4j["dev-neo4j<br/>neo4j:5.15.0-community<br/>Port 7474/7687"]
    end
    
    subgraph "Volume Mounts"
        CodeMount["Host Code Directory<br/>/code in container"]
        DataVolumes["Persistent Data<br/>llmware-mongodb<br/>llmware-milvus<br/>llmware-etcd<br/>llmware-minio"]
    end
    
    VSCode --> DockerCompose
    DevContainer --> VSCode
    DockerCompose --> MongoDB
    DockerCompose --> Milvus
    DockerCompose --> Neo4j
    Milvus --> Etcd
    Milvus --> Minio
    
    VSCode --> CodeMount
    MongoDB --> DataVolumes
    Milvus --> DataVolumes
    Etcd --> DataVolumes
    Minio --> DataVolumes
```

The development environment consists of a primary `llmware` container based on the `provocoai/llmware:dev-01` image, along with supporting database services. The configuration supports both Docker and Podman container runtimes.

Sources: [devcontainer/devcontainer.json:1-49](), [devcontainer/docker-compose.yaml:1-109]()

### VS Code Integration

The dev container configuration includes several key features for VS Code development:

| Feature | Configuration | Purpose |
|---------|---------------|---------|
| Base Image | `provocoai/llmware:dev-01` | Pre-configured Python environment with llmware dependencies |
| Workspace Folder | `/llmware` | Mount point for the llmware codebase |
| Extensions | `ms-python.python`, `ms-python.vscode-pylance`, `esbenp.prettier-vscode` | Python development and code formatting |
| GitHub CLI | `ghcr.io/devcontainers/features/github-cli:1` | Git operations within the container |
| User Namespace | `--userns=keep-id` | Consistent file permissions between host and container |

The container automatically mounts the host code directory to `/code` for access to the full development workspace. The `shutdownAction: stopCompose` ensures clean teardown of all services when the dev container is closed.

Sources: [devcontainer/devcontainer.json:12-48]()

## Testing Framework

The llmware test suite uses `pytest` as the primary testing framework with additional utilities for tabular output and environment management.

### Test Organization Structure

```mermaid
graph TB
    subgraph "Test Execution"
        RunTests["run-tests.py<br/>Main Test Runner"]
        Pytest["pytest<br/>Test Framework"]
        Tabulate["tabulate<br/>Output Formatting"]
    end
    
    subgraph "Test Categories"
        LibraryTests["tests/library/<br/>Library and LibraryCatalog tests"]
        ConfigTests["tests/configs/<br/>LLMWareConfig tests"]
        ModelTests["tests/models/<br/>Generative model tests"]
        ComponentTests["tests/[other]/<br/>Component-specific tests"]
    end
    
    subgraph "Test Configuration"
        LLMWareConfig["LLMWareConfig<br/>Database selection"]
        SetEnv["~/set-env.sh<br/>API key environment"]
        TestData["Setup.load_sample_files()<br/>Test data loading"]
    end
    
    subgraph "Database Dependencies"
        SQLite["SQLite<br/>Default/No-install"]
        MongoDB["MongoDB<br/>Production testing"]
        Postgres["PostgreSQL<br/>Alternative backend"]
        VectorDBs["Vector Databases<br/>Milvus, ChromaDB, etc."]
    end
    
    RunTests --> Pytest
    RunTests --> LibraryTests
    RunTests --> ConfigTests
    RunTests --> ModelTests
    RunTests --> ComponentTests
    
    LibraryTests --> LLMWareConfig
    ConfigTests --> LLMWareConfig
    ModelTests --> SetEnv
    
    LLMWareConfig --> SQLite
    LLMWareConfig --> MongoDB
    LLMWareConfig --> Postgres
    
    LibraryTests --> TestData
    ConfigTests --> TestData
```

The test suite is organized into focused categories with each test module targeting specific components. Tests can be configured to use different database backends through `LLMWareConfig` settings.

Sources: [tests/README.md:1-64](), [tests/configs/test_path_overrides.py:1-65](), [tests/library/test_library.py:1-57]()

### Test Execution Patterns

The test runner supports multiple execution modes:

**Full Test Suite (Not Recommended for Regular Development)**
```bash
python3 ./run-tests.py
```

This command performs comprehensive environment cleanup including:
- Uninstalling local llmware modules
- Reinstalling from the current repository
- Removing `$HOME/llmware_data`
- Resetting MongoDB and Milvus collections
- Downloading model files (multiple GBs)

**Targeted Test Execution (Recommended)**
```bash
python3 ./run-tests.py library
python3 ./run-tests.py models/test_all_generative_models.py
python3 ./run-tests.py library -s  # Include printed output
```

Individual test modules can be executed for focused development and debugging. The `-s` flag enables printed output during test execution for better visibility into test progress.

Sources: [tests/README.md:21-63]()

### Test Configuration and Dependencies

Tests use `LLMWareConfig` for database selection and environment setup:

```python
# Switch to SQLite for no-install testing
LLMWareConfig().set_active_db("sqlite")

# Custom path configuration
LLMWareConfig.set_home(custom_path)
LLMWareConfig.set_llmware_path_name("custom_data")
```

Test data is managed through the `Setup` class for consistent sample file loading across test modules. API-dependent tests require environment variables to be configured through `~/set-env.sh`.

Sources: [tests/configs/test_path_overrides.py:5-6](), [tests/configs/test_path_overrides.py:37-40](), [tests/README.md:13-19]()

## Test Development Patterns

### Core Component Testing

```mermaid
graph LR
    subgraph "Library Testing Pattern"
        CreateLib["Library().create_new_library()"]
        AddFiles["library.add_files()"]
        Query["Query(library).text_query()"]
        Cleanup["library.delete_library()"]
    end
    
    subgraph "Configuration Testing Pattern"
        SetConfig["LLMWareConfig.set_*()"]
        ValidatePath["Assert path configurations"]
        TestOperations["Execute library operations"]
        VerifyBehavior["Assert expected behavior"]
    end
    
    subgraph "Test Utilities"
        SampleFiles["Setup().load_sample_files()"]
        TempDir["tempfile.gettempdir()"]
        LibraryCatalog["LibraryCatalog().all_library_cards()"]
    end
    
    CreateLib --> AddFiles
    AddFiles --> Query
    Query --> Cleanup
    
    SetConfig --> ValidatePath
    ValidatePath --> TestOperations
    TestOperations --> VerifyBehavior
    
    AddFiles --> SampleFiles
    TestOperations --> SampleFiles
    Cleanup --> TempDir
    CreateLib --> LibraryCatalog
```

Test modules follow consistent patterns for setup, execution, and teardown. Library tests create temporary libraries with sample data, execute operations, and clean up resources. Configuration tests validate path overrides and custom account setups.

Sources: [tests/library/test_library.py:16-55](), [tests/configs/test_path_overrides.py:17-63](), [tests/configs/test_account_overrides.py:17-40]()

### Prerequisites and Environment

The testing environment requires:

| Dependency | Purpose | Installation |
|------------|---------|--------------|
| `pytest` | Test framework execution | `pip install pytest tabulate` |
| `tabulate` | Formatted test output | Included with pytest install |
| Database Services | Backend testing | Docker Compose services |
| API Keys | Cloud model testing | Environment variables in `~/set-env.sh` |
| Sample Data | Test content | `Setup().load_sample_files()` |

Tests are designed to work with multiple database backends, but specific database services must be running for comprehensive testing. The test suite automatically manages sample data loading and temporary file cleanup.

Sources: [tests/README.md:3-19]()

## Contributing Guidelines

The llmware project follows established patterns for development workflow and code organization. Contributors should use the provided development environment and testing framework to ensure consistency and compatibility.

### Development Workflow

1. **Environment Setup**: Use the dev container configuration for consistent development environment
2. **Targeted Testing**: Run specific test modules during development rather than the full suite
3. **Database Configuration**: Use `LLMWareConfig().set_active_db("sqlite")` for no-install development
4. **Code Standards**: Follow existing patterns in test modules and component implementations
5. **Documentation**: Update relevant documentation when adding new features or changing APIs

The development environment is optimized for rapid iteration with minimal setup overhead. The test automation coverage is continuously being improved, and community contributions to testing infrastructure are welcome.

Sources: [tests/README.md:43-47](), [devcontainer/README:1-5]()

---

