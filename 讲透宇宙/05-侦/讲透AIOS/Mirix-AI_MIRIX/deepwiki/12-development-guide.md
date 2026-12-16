<!-- source: DeepWiki mcp.deepwiki.com · repo Mirix-AI/MIRIX · page 12 Development Guide · fetched 2026-11-16 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mirix/queue/__init__.py](mirix/queue/__init__.py)
- [mirix/queue/config.py](mirix/queue/config.py)
- [mirix/queue/kafka_queue.py](mirix/queue/kafka_queue.py)
- [mirix/queue/manager.py](mirix/queue/manager.py)
- [mirix/queue/memory_queue.py](mirix/queue/memory_queue.py)
- [mirix/security/__init__.py](mirix/security/__init__.py)
- [mirix/settings.py](mirix/settings.py)
- [scripts/packaging/build_packages.sh](scripts/packaging/build_packages.sh)
- [scripts/packaging/setup_client.py](scripts/packaging/setup_client.py)
- [scripts/packaging/setup_server.py](scripts/packaging/setup_server.py)

</details>



This document provides comprehensive guidance for developers working with or extending the MIRIX system. It covers development environment setup, SDK usage, configuration management, testing procedures, code quality standards, and contribution guidelines.

**Related Pages:**
- See page **8.1** for detailed Python SDK usage and API reference
- See page **8.2** for comprehensive configuration options and constants
- See page **8.3** for code standards and contributing guidelines
- See page **8.4** for build and deployment procedures

## Development Environment Setup

MIRIX is a multi-agent personal assistant system with sophisticated memory capabilities. The development environment requires Python 3.10+ and supports multiple package managers.

### System Requirements

| Requirement | Version | Purpose |
|-------------|---------|---------|
| Python | ≥ 3.10, < 4.0 | Core runtime |
| pip/poetry/uv | Latest | Package management |
| PostgreSQL | Latest (optional) | Production database |
| SQLite | Built-in | Local/development database |

Sources: [pyproject.toml:33]()

### Installation Methods

**Option 1: pip (Recommended for Users)**
```bash
pip install mirix
```

**Option 2: Development Installation**
```bash
git clone https://github.com/Mirix-AI/MIRIX
cd MIRIX
pip install -e .
```

**Option 3: poetry (Recommended for Contributors)**
```bash
git clone https://github.com/Mirix-AI/MIRIX
cd MIRIX
poetry config virtualenvs.in-project true
poetry install
```

Sources: [pyproject.toml:1-169](), [CONTRIBUTING.md:46-68]()

### Development Tools

MIRIX uses modern Python development tools for code quality:

| Tool | Purpose | Configuration |
|------|---------|---------------|
| **Ruff** | Linting and formatting | [pyproject.toml] |
| **Pyright** | Static type checking | [pyproject.toml] |
| **Pytest** | Testing framework | [pyproject.toml:163-168]() |

All tools are included in project dependencies and can be run via the Makefile:

```bash
make format    # Format code with Ruff
make lint      # Run Ruff and Pyright checks
make test      # Run pytest
make check     # Format, lint, and test
```

Sources: [Makefile:1-32](), [pyproject.toml:82-85](), [CODE_STANDARDS.md:1-19]()

### Core Development Interfaces

The system provides multiple interfaces for development and integration:

**Development Interface Hierarchy**

```mermaid
graph TB
    subgraph "High-Level Interfaces"
        SDK["Mirix<br/>mirix.sdk.Mirix"]
        CLI["CLI<br/>mirix.__main__.main"]
    end
    
    subgraph "Core Agent Layer"
        AW["AgentWrapper<br/>mirix.agent.AgentWrapper"]
        LC["LocalClient<br/>mirix.client.client.LocalClient"]
    end
    
    subgraph "Service Layer"
        AM["AgentManager<br/>services.agent_manager"]
        UM["UserManager<br/>services.user_manager"]
        TM["ToolManager<br/>services.tool_manager"]
    end
    
    subgraph "Memory Layer"
        EMM["EpisodicMemoryManager"]
        SMM["SemanticMemoryManager"]
        PMM["ProceduralMemoryManager"]
        RMM["ResourceMemoryManager"]
        KVM["KnowledgeVaultManager"]
        CMM["CoreMemoryManager"]
    end
    
    subgraph "Storage Layer"
        PG["PostgreSQL<br/>pg8000 + pgvector"]
        SQ["SQLite<br/>sqlalchemy"]
    end
    
    SDK --> AW
    CLI --> AW
    AW --> LC
    LC --> AM
    LC --> UM
    LC --> TM
    
    AM --> EMM
    AM --> SMM
    AM --> PMM
    AM --> RMM
    AM --> KVM
    AM --> CMM
    
    EMM --> PG
    SMM --> PG
    PMM --> PG
    RMM --> PG
    KVM --> PG
    CMM --> PG
    
    EMM -.-> SQ
    SMM -.-> SQ
```

Sources: [mirix/sdk.py:16-29](), [mirix/__init__.py:1-30](), [pyproject.toml:111-112]()

### Package Structure and Imports

MIRIX exports key classes and functions through [mirix/__init__.py:1-30]():

**Core Imports**
- `Mirix` - High-level SDK interface
- `LocalClient`, `create_client` - Client management
- `AgentState`, `Block`, `Tool`, `User` - Core schemas
- `Memory`, `ChatMemory`, `BasicBlockMemory` - Memory schemas
- `LLMConfig`, `EmbeddingConfig` - Configuration schemas

**Development Entry Points**

```python
# High-level SDK (recommended for most use cases)
from mirix import Mirix
agent = Mirix(api_key="...")

# Direct client access (for advanced use cases)
from mirix import LocalClient, create_client
client = create_client()

# Schema and type definitions
from mirix import AgentState, Block, Tool, Memory
```

Sources: [mirix/__init__.py:1-30]()

## SDK Development Interface

The `Mirix` class in [mirix/sdk.py:16-29]() provides the primary development interface. This is the recommended entry point for most developers.

### Core SDK Methods

| Method | Purpose | Key Parameters | Returns |
|--------|---------|----------------|---------|
| `add()` | Store information in memory | `content: str`, `**kwargs` | `Dict[str, Any]` |
| `chat()` | Query the agent | `message: str`, `**kwargs` | `str` |
| `create_user()` | Create new user | `user_name: str` | `Dict[str, Any]` |
| `list_users()` | List all users | None | `Dict[str, Any]` |
| `save()` | Backup agent state | `path: Optional[str]` | `Dict[str, Any]` |
| `load()` | Restore from backup | `path: str` | `Dict[str, Any]` |
| `clear_conversation_history()` | Clear chat history | `user_id: Optional[str]` | `Dict[str, Any]` |
| `insert_tool()` | Add custom tool | `name, source_code, description, ...` | `Dict[str, Any]` |
| `visualize_memories()` | Get all memories | `user_id: Optional[str]` | `Dict[str, Any]` |
| `update_core_memory()` | Update core memory block | `label: str, text: str, user_id: Optional[str]` | `Dict[str, Any]` |

Sources: [mirix/sdk.py:125-950]()

### SDK Initialization Patterns

The `Mirix` constructor supports multiple initialization patterns:

**Basic Initialization**
```python
from mirix import Mirix

# Simplest form - uses default Google Gemini
agent = Mirix(api_key="your-gemini-api-key")
```

**Custom Model Provider**
```python
# OpenAI
agent = Mirix(
    api_key="sk-...",
    model_provider="openai",
    model="gpt-4o"
)

# Anthropic Claude
agent = Mirix(
    api_key="sk-ant-...",
    model_provider="anthropic",
    model="claude-3-5-sonnet-20241022"
)

# Azure OpenAI
agent = Mirix(
    api_key="azure-key",
    model_provider="azure_openai",
    model="gpt-4o",
    config_path="./mirix_azure_config.yaml"
)
```

**Custom Configuration**
```python
# Load from custom config file
agent = Mirix(
    api_key="your-api-key",
    config_path="./custom_config.yaml"
)

# Restore from backup
agent = Mirix(
    api_key="your-api-key",
    load_from="./mirix_backup_20240115_143022"
)
```

**API Key Environment Variables**

The SDK automatically sets environment variables based on `model_provider`:

| Provider | Environment Variable |
|----------|---------------------|
| `google_ai`, `google`, `gemini` | `GEMINI_API_KEY` |
| `openai`, `gpt` | `OPENAI_API_KEY` |
| `anthropic`, `claude` | `ANTHROPIC_API_KEY` |

Sources: [mirix/sdk.py:28-123]()

### Advanced SDK Methods

**User Management**
```python
# Create a new user
user = agent.create_user("Alice")

# List all users
users = agent.list_users()

# Get user by name
user = agent.get_user_by_name("Alice")
```

**Memory Operations**
```python
# Add information to memory
result = agent.add("John likes pizza")

# Visualize all memories
memories = agent.visualize_memories(user_id="user_123")
print(f"Episodic: {len(memories['memories']['episodic'])}")
print(f"Semantic: {len(memories['memories']['semantic'])}")

# Update core memory
agent.update_core_memory(
    label="user_preferences",
    text="User prefers concise technical responses"
)
```

**Custom Tool Insertion**
```python
# Define a custom tool
result = agent.insert_tool(
    name="calculate_sum",
    source_code="def calculate_sum(a: int, b: int) -> int:\n    return a + b",
    description="Calculate the sum of two numbers",
    args_info={"a": "First number", "b": "Second number"},
    returns_info="The sum of a and b",
    tags=["math", "utility"],
    apply_to_agents="all"
)
```

Sources: [mirix/sdk.py:432-583](), [mirix/sdk.py:632-891](), [mirix/sdk.py:893-950]()

## Configuration Management

MIRIX configuration is managed through YAML files and environment variables. The system supports multiple LLM providers and database backends.

### Configuration File Structure

Configuration files are located in `mirix/configs/` and follow this structure:

**Required Fields**
- `agent_name`: Name of the agent
- `model_name`: LLM model identifier
- `model_provider`: Provider type (openai, google_ai, anthropic, azure_openai)

**Provider-Specific Fields**

| Provider | Additional Fields | Example |
|----------|------------------|---------|
| `azure_openai` | `model_endpoint`, `api_version`, `azure_deployment` | See below |
| `openai` | None (uses default endpoint) | - |
| `google_ai` | None (uses default endpoint) | - |
| `anthropic` | None (uses default endpoint) | - |

**Azure OpenAI Example Configuration**

```yaml
agent_name: mirix
model_name: gpt-4.1-mini
model_provider: azure_openai
model_endpoint: https://your-resource.openai.azure.com/
api_version: 2025-01-01-preview
azure_deployment: gpt-4.1-mini
```

Sources: [mirix/configs/mirix_azure_example.yaml:1-8]() (referenced from context)

### Environment Variables

**LLM Provider Authentication**

| Variable | Purpose | Required For |
|----------|---------|--------------|
| `OPENAI_API_KEY` | OpenAI authentication | OpenAI models |
| `GEMINI_API_KEY` | Google AI authentication | Gemini models |
| `ANTHROPIC_API_KEY` | Anthropic authentication | Claude models |
| `AZURE_OPENAI_API_KEY` | Azure OpenAI authentication | Azure OpenAI |
| `AZURE_OPENAI_ENDPOINT` | Azure service endpoint | Azure OpenAI |
| `AZURE_OPENAI_API_VERSION` | Azure API version | Azure OpenAI |

**Database Configuration**

The system automatically detects and uses available databases:
1. PostgreSQL (if configured) - recommended for production
2. SQLite (fallback) - automatic for development

Sources: [mirix/sdk.py:50-59]()

### Model Provider Support

The `LLMClient` factory creates provider-specific clients. Supported providers:

| Provider | Client Class | Models |
|----------|-------------|--------|
| `openai` | `OpenAIClient` | GPT-4, GPT-4o, GPT-3.5 |
| `google_ai` | `GoogleAIClient` | Gemini 2.0 Flash, Gemini 1.5 Pro |
| `anthropic` | `AnthropicClient` | Claude 3.5 Sonnet, Claude 3 Opus |
| `azure_openai` | `AzureOpenAIClient` | Azure-hosted OpenAI models |

Sources: Referenced from system architecture diagrams

## Testing Framework

MIRIX uses **pytest** as its testing framework with comprehensive test coverage.

### Running Tests

**Using Makefile (Recommended)**
```bash
make test          # Run all tests
make check         # Format, lint, and test
```

**Using pytest Directly**
```bash
pytest                    # Run all tests
pytest -v                 # Verbose output
pytest tests/test_memory.py  # Run specific test file
pytest -k "test_search"   # Run tests matching pattern
```

Sources: [Makefile:28-29](), [pyproject.toml:163-168]()

### Test Configuration

Test configuration is defined in [pyproject.toml:163-168]():

```toml
[tool.pytest.ini_options]
testpaths = ["tests"]
python_files = ["test_*.py", "*_test.py"]
python_classes = ["Test*"]
python_functions = ["test_*"]
addopts = "-v --tb=short"
```

**Test Discovery Patterns:**
- Files: `test_*.py`, `*_test.py`
- Classes: `Test*`
- Functions: `test_*`

Sources: [pyproject.toml:163-168]()

### Writing Tests

**Example SDK Test**
```python
from mirix import Mirix

def test_memory_addition():
    """Test adding information to memory"""
    agent = Mirix(api_key="test-key")
    
    # Add information
    result = agent.add("John likes pizza")
    assert result is not None
    
    # Query information
    response = agent.chat("What does John like?")
    assert "pizza" in response.lower()
```

**Example Integration Test**
```python
def test_user_management():
    """Test user creation and listing"""
    agent = Mirix(api_key="test-key")
    
    # Create user
    user = agent.create_user("TestUser")
    assert user["name"] == "TestUser"
    
    # List users
    users = agent.list_users()
    assert len(users["users"]) > 0
```

Sources: Referenced from pytest configuration

## Code Quality Standards

MIRIX follows **PEP 8** style guidelines and uses modern Python tooling for code quality enforcement.

### Code Formatting and Linting

**Ruff** is used for both linting and code formatting:

```bash
make format    # Auto-format code
make lint      # Check code quality
```

**Ruff Configuration**

Ruff is configured in `pyproject.toml` and handles:
- Import sorting (replaces isort)
- Code formatting (replaces black)
- Linting (replaces flake8)

Sources: [Makefile:18-25](), [CODE_STANDARDS.md:1-19]()

### Type Checking

**Pyright** provides static type analysis:

```bash
make lint      # Includes Pyright checks
pyright .      # Direct invocation
```

All code should include type hints for function parameters and return values:

```python
def process_memory(content: str, user_id: Optional[str] = None) -> Dict[str, Any]:
    """Process memory with type hints"""
    ...
```

Sources: [pyproject.toml:84](), [CODE_STANDARDS.md:1-19]()

### Code Style Guidelines

**Key PEP 8 Standards:**

| Aspect | Standard | Example |
|--------|----------|---------|
| Indentation | 4 spaces | `def function():` |
| Line length | Max 120 characters | Configured in tools |
| Naming - Variables | `snake_case` | `user_id`, `model_name` |
| Naming - Classes | `CamelCase` | `AgentWrapper`, `Mirix` |
| Naming - Constants | `UPPER_SNAKE_CASE` | `DEFAULT_MODEL` |
| Imports | Top of file, grouped | stdlib, third-party, local |

**Docstring Format:**
```python
def function_name(param: str) -> Dict[str, Any]:
    """
    Brief description.
    
    Args:
        param: Parameter description
        
    Returns:
        Return value description
    """
```

Sources: [CODE_STANDARDS.md:1-19]()

### Development Workflow

**Standard Development Cycle:**

1. **Create Feature Branch**
   ```bash
   git checkout -b feature/your-feature
   ```

2. **Make Changes**
   - Write code following PEP 8 guidelines
   - Add type hints
   - Write/update tests

3. **Quality Checks**
   ```bash
   make format    # Auto-format
   make lint      # Check for issues
   make test      # Run tests
   # Or run all at once:
   make check
   ```

4. **Commit and Push**
   ```bash
   git add .
   git commit -m "Descriptive commit message"
   git push origin feature/your-feature
   ```

5. **Submit Pull Request**
   - Clear title and description
   - Reference related issues
   - Ensure CI passes

Sources: [CONTRIBUTING.md:69-101](), [Makefile:1-32]()

## Contributing to MIRIX

MIRIX is an open-source project that welcomes contributions from developers of all skill levels.

### Contribution Pathways

| Method | Description | Difficulty |
|--------|-------------|-----------|
| **Help with Issues** | Work on tagged "good first issue" or "help wanted" | Beginner-Friendly |
| **Create Tickets** | Report bugs or request features | All Levels |
| **Share Use Cases** | Add examples to `samples/` folder | All Levels |
| **Help on Discord** | Answer questions in community | All Levels |

Sources: [CONTRIBUTING.md:6-33]()

### Contribution Process

**1. Setup Development Environment**
```bash
git clone https://github.com/Mirix-AI/MIRIX
cd MIRIX
poetry install  # or pip install -e .
```

**2. Create Feature Branch**
```bash
git checkout -b feature/your-feature-name
```

**3. Make Changes**
- Follow code standards (PEP 8, type hints)
- Write or update tests
- Update documentation

**4. Run Quality Checks**
```bash
make check  # Format, lint, and test
```

**5. Submit Pull Request**
- Provide clear title and description
- Reference related issues
- Ensure tests pass

Sources: [CONTRIBUTING.md:39-101]()

### Pull Request Guidelines

**Before Submitting:**
- ✅ All tests pass (`make test`)
- ✅ Code is formatted (`make format`)
- ✅ No linting errors (`make lint`)
- ✅ Documentation updated if needed
- ✅ Type hints added for new functions

**PR Description Should Include:**
- Clear explanation of changes
- Related issue numbers
- Breaking changes (if any)
- Testing performed

**Large Changes (>500 LOC):**
Create a GitHub issue (RFC) to discuss technical design before submitting PR.

Sources: [CONTRIBUTING.md:103-124]()

### Community Standards

MIRIX follows the **Contributor Covenant Code of Conduct**. Key principles:

- Demonstrate empathy and kindness
- Respect differing opinions and experiences
- Give and accept constructive feedback
- Focus on what's best for the community

**Reporting Issues:**
Contact community leaders at founders@mirix.io for Code of Conduct violations.

Sources: [CODE_OF_CONDUCT.md:1-84]()

### Getting Help

**Discord Community:** [https://discord.gg/5HWyxJrh](https://discord.gg/5HWyxJrh)
- Ask questions
- Share ideas
- Get implementation help
- Connect with maintainers

Sources: [CONTRIBUTING.md:188-191]()

## API Key and Authentication Management

The system supports multiple authentication methods through the `AzureOpenAIClient` implementation in [mirix/llm_api/azure_openai_client.py:24-58]():

### Authentication Priority Order

1. Custom API key in `LLMConfig`
2. Database-stored override key via `ProviderManager`
3. Environment variables (`AZURE_OPENAI_API_KEY`)
4. Settings configuration (`model_settings.azure_api_key`)

### Environment Variable Configuration

Key environment variables for development:

| Variable | Purpose | Example |
|----------|---------|---------|
| `AZURE_OPENAI_API_KEY` | Azure OpenAI authentication | `sk-...` |
| `AZURE_OPENAI_ENDPOINT` | Azure service endpoint | `https://resource.openai.azure.com/` |
| `AZURE_OPENAI_API_VERSION` | API version | `2024-10-01-preview` |
| `OPENAI_API_KEY` | OpenAI authentication | `sk-...` |
| `ANTHROPIC_API_KEY` | Anthropic authentication | `sk-ant-...` |
| `GEMINI_API_KEY` | Google AI authentication | `AIza...` |

Sources: [mirix/llm_api/azure_openai_client.py:30-49](), [mirix/sdk.py:46-58]()

---

