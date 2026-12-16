<!-- source: DeepWiki mcp.deepwiki.com · repo svnscha/mcp-windbg · page 5 Development · fetched 2026-11-16 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [pyproject.toml](pyproject.toml)

</details>



This page provides information for developers who want to contribute to or extend the MCP server for WinDBG. It covers development environment setup, testing procedures, and working with large crash dump files. For an overview of the system, see [Overview](#1), and for usage information, see [Usage Guide](#3).

## Development Environment Setup

Setting up a development environment for `mcp-windbg` requires a Windows system with Python 3.10 or later and access to WinDBG/CDB tools.

### Prerequisites

- Windows operating system
- Python 3.10+
- Git with LFS support
- WinDBG/CDB installation (Windows SDK or standalone)

### Setup Process

1. Clone the repository:
   ```bash
   git clone https://github.com/svnscha/mcp-windbg.git
   cd mcp-windbg
   ```

2. Create and activate a virtual environment:
   ```bash
   python -m venv venv
   venv\Scripts\activate
   ```

3. Install the package in development mode with test dependencies:
   ```bash
   pip install -e ".[test]"
   ```

### Project Structure

```mermaid
graph TD
    subgraph "Repository Structure"
        Root["mcp-windbg/"] --> SRC["src/"]
        Root --> Tests["src/mcp_server_windbg/tests/"]
        Root --> Docs["docs/"]
        Root --> Config["pyproject.toml"]
        
        SRC --> Main["mcp_server_windbg/"]
        Main --> Core["__init__.py\nserver.py"]
        Main --> CDBMod["cdb_session.py"]
        Main --> Tools["tools.py"]
        Main --> Models["models.py"]
        Main --> Utils["utils.py"]
        
        Tests --> UnitTests["unit/"]
        Tests --> IntegTests["integration/"]
        Tests --> TestData["data/"]
    end
```

Sources: [pyproject.toml:1-33]()

### Key Development Components

The development workflow centers around these main components:

| Component | Purpose | Key Files |
|-----------|---------|-----------|
| MCP Server | Core server implementation | server.py |
| CDB Session | WinDBG/CDB interaction | cdb_session.py |
| Tools | Tool definitions for MCP | tools.py |
| Data Models | Pydantic models for requests/responses | models.py |
| Utilities | Helper functions | utils.py |
| Tests | Test suite | tests/ directory |

### Development Workflow

```mermaid
flowchart TD
    Dev["Developer"] -->|"1. Make code changes"| Code["Code Editor"]
    Code -->|"2. Run local tests"| Tests["pytest"]
    Tests -->|"3. Fix issues"| Code
    Tests -->|"4. All tests pass"| PR["Create Pull Request"]
    PR -->|"5. Code review"| Review["Review Process"]
    Review -->|"6. Changes requested"| Code
    Review -->|"7. Approved"| Merge["Merge to main"]
```

Sources: [pyproject.toml:29-31]()

## Testing

The project uses pytest as its testing framework. Tests are organized in the `src/mcp_server_windbg/tests` directory as specified in the `pyproject.toml` file.

### Running Tests

To run the test suite:

```bash
pytest
```

For more verbose output:

```bash
pytest -v
```

To run specific test files or directories:

```bash
pytest src/mcp_server_windbg/tests/unit/test_cdb_session.py
```

### Test Architecture

```mermaid
graph TD
    subgraph "Test Architecture"
        TestRunner["pytest Runner"] --> UnitTests["Unit Tests"]
        TestRunner --> IntegrationTests["Integration Tests"]
        
        UnitTests --> CDBSessionTests["CDBSession Tests"]
        UnitTests --> ToolTests["MCP Tool Tests"]
        UnitTests --> ModelTests["Data Model Tests"]
        
        IntegrationTests --> E2ETests["End-to-End Tests"]
        
        CDBSessionTests -->|"Mocks"| CDBProcess["CDB.exe Process"]
        ToolTests -->|"Mocks"| MCPServer["MCP Server Interface"]
        E2ETests -->|"Uses"| RealCDB["Actual CDB.exe"]
    end
```

Sources: [pyproject.toml:29-31]()

### Writing Tests

Tests follow the standard pytest convention:

1. Test files should be named `test_*.py`
2. Test functions should be prefixed with `test_`
3. Use pytest fixtures for common setup and teardown
4. Mock external dependencies where appropriate

### Mocking CDB Process

For unit testing the `CDBSession` class without requiring an actual CDB process:

```mermaid
classDiagram
    class MockCDBProcess {
        +communicate() tuple
        +poll() int
        +wait() int
        +stdout pipe
        +stdin pipe
    }
    
    class CDBSessionTest {
        +test_send_command()
        +test_shutdown()
        +test_timeout_handling()
    }
    
    CDBSessionTest --> MockCDBProcess : uses
```

## Working with Large Files

Crash dump files are typically large binary files. The repository uses Git Large File Storage (LFS) to manage these files efficiently.

### Setting Up Git LFS

1. Install Git LFS:
   ```bash
   git lfs install
   ```

2. The repository should already have LFS configured for `.dmp` files as indicated by patterns in `.gitattributes`

### File Management Workflow

```mermaid
flowchart TD
    Dev["Developer"] -->|"1. Add dump file"| GitAdd["git add file.dmp"]
    GitAdd -->|"2. Git LFS processes file"| LFS["Git LFS"]
    LFS -->|"3. Stores pointer in repo"| Repo["Repository"]
    LFS -->|"4. Stores actual file in LFS"| Storage["LFS Storage"]
    
    Dev -->|"5. Clone/Pull"| GitClone["git clone/pull"]
    GitClone -->|"6. Downloads LFS pointers"| Pointers["LFS Pointers"]
    Pointers -->|"7. Downloads actual files when needed"| Files["Actual Dump Files"]
```

Sources: [.gitignore:1-175]()

### Best Practices for Large Files

1. **Add test data selectively**: Only add the minimal dump files needed for testing
2. **Use small synthetic dumps**: When possible, create small test dumps rather than using large real-world ones
3. **Git LFS awareness**: Be aware that `.dmp` files are stored in LFS when working with the repository
4. **Clean up**: Remove unused large files promptly to keep the repository size manageable

## Contributing Guidelines

When contributing to the repository:

1. **Follow coding standards**: Use a consistent style with the existing codebase
2. **Document your code**: Add docstrings and comments where appropriate
3. **Write tests**: Ensure your code is covered by tests
4. **Keep the scope narrow**: Pull requests should address a single concern
5. **Update documentation**: Ensure documentation reflects your changes

### Licensing

All contributions should comply with the MIT License as specified in the [LICENSE]() file.

```mermaid
graph TD
    subgraph "Development to Contribution Flow"
        Fork["Fork Repository"] --> Clone["Clone Locally"]
        Clone --> Branch["Create Feature Branch"]
        Branch --> Develop["Implement Changes"]
        Develop --> Test["Run Tests"]
        Test -->|"Tests Pass"| PR["Create Pull Request"]
        Test -->|"Tests Fail"| Develop
        PR --> Review["Code Review"]
        Review -->|"Changes Requested"| Develop
        Review -->|"Approved"| Merge["Merge to main"]
    end
```

Sources: [LICENSE:1-22](), [pyproject.toml:1-33]()

---

