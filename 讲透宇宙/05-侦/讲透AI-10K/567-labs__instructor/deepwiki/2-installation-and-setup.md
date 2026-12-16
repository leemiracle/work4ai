<!-- source: DeepWiki mcp.deepwiki.com · repo 567-labs/instructor · page 2 Installation and Setup · fetched 2026-11-19 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/examples/document_segmentation.md](docs/examples/document_segmentation.md)
- [docs/examples/index.md](docs/examples/index.md)
- [docs/examples/tracing_with_langfuse.md](docs/examples/tracing_with_langfuse.md)
- [docs/index.md](docs/index.md)
- [docs/integrations/cohere.md](docs/integrations/cohere.md)
- [docs/learning/getting_started/client_setup.md](docs/learning/getting_started/client_setup.md)
- [examples/cohere/cohere.py](examples/cohere/cohere.py)
- [instructor/auto_client.py](instructor/auto_client.py)
- [instructor/models.py](instructor/models.py)
- [mkdocs.yml](mkdocs.yml)
- [pyproject.toml](pyproject.toml)
- [requirements-examples.txt](requirements-examples.txt)
- [requirements.txt](requirements.txt)
- [tests/llm/test_new_client.py](tests/llm/test_new_client.py)
- [tests/test_auto_client.py](tests/test_auto_client.py)
- [uv.lock](uv.lock)

</details>



This document covers the installation process, dependency management, and initial configuration of the instructor library. It includes system requirements, installation methods, environment setup, and verification procedures.

For information about specific provider integrations after installation, see [Provider Integration](#4). For CLI tool usage, see [CLI Tools](#7).

## System Requirements

Instructor requires Python 3.9 or higher (up to but not including Python 4.0). The library is cross-platform and works on Linux, macOS, and Windows.

**Minimum Requirements:**
- Python: `>=3.9, <4.0`
- Operating System: Linux, macOS, or Windows
- Package Manager: pip, uv, or poetry

**Core Dependencies (automatically installed):**

| Package | Version | Purpose |
|---------|---------|---------|
| `openai` | `>=1.70.0, <2.0.0` | OpenAI SDK integration |
| `pydantic` | `>=2.8.0, <3.0.0` | Schema validation and parsing |
| `tenacity` | `>=8.2.3, <10.0.0` | Retry logic with exponential backoff |
| `aiohttp` | `>=3.9.1, <4.0.0` | Async HTTP client support |
| `typer` | `>=0.9.0, <1.0.0` | CLI framework |
| `rich` | `>=13.7.0, <15.0.0` | Terminal formatting |
| `jiter` | `>=0.6.1, <0.11` | Fast JSON parsing for streaming |
| `diskcache` | `>=5.6.3` | Response caching |

Sources: [pyproject.toml:4-19]()

## Installation Methods

### Basic Installation

Install instructor using pip:

```bash
pip install instructor
```

Or with alternative package managers:

```bash
# Using uv (faster installer)
uv add instructor

# Using poetry
poetry add instructor
```

This installs the core library with OpenAI support by default.

### Quick Start Verification

After installation, test with a minimal example:

```python
import instructor
from pydantic import BaseModel

class User(BaseModel):
    name: str
    age: int

# Create client using universal provider API
client = instructor.from_provider("openai/gpt-4o-mini")

user = client.chat.completions.create(
    response_model=User,
    messages=[{"role": "user", "content": "John is 25 years old"}],
)

print(user)  # User(name='John', age=25)
```

### Development Installation

To install from source for development:

```bash
git clone https://github.com/567-labs/instructor
cd instructor
pip install -e .
```

For development with all dependencies:

```bash
pip install -e ".[dev,docs]"
```

Sources: [README.md:106-113](), [pyproject.toml:20-21](), [pyproject.toml:59-82]()

## Provider-Specific Installation

Instructor supports 15+ LLM providers through optional dependencies. Install only the providers you need.

### Installation by Provider

| Provider | Installation Command | SDK Package | Version |
|----------|---------------------|-------------|---------|
| **OpenAI** | `pip install instructor` | `openai` | `>=1.70.0, <2.0.0` |
| **Anthropic** | `pip install "instructor[anthropic]"` | `anthropic` | `0.53.0` |
| **Google Gemini** | `pip install "instructor[google-genai]"` | `google-genai` | `>=1.5.0` |
| **Vertex AI** | `pip install "instructor[vertexai]"` | `google-cloud-aiplatform` | `>=1.53.0` |
| **Groq** | `pip install "instructor[groq]"` | `groq` | `>=0.4.2, <0.27.0` |
| **Cohere** | `pip install "instructor[cohere]"` | `cohere` | `>=5.1.8, <6.0.0` |
| **Mistral** | `pip install "instructor[mistral]"` | `mistralai` | `>=1.5.1, <2.0.0` |
| **AWS Bedrock** | `pip install "instructor[bedrock]"` | `boto3` | `>=1.34.0, <2.0.0` |
| **Cerebras** | `pip install "instructor[cerebras_cloud_sdk]"` | `cerebras-cloud-sdk` | `>=1.5.0, <2.0.0` |
| **Fireworks** | `pip install "instructor[fireworks-ai]"` | `fireworks-ai` | `>=0.15.4, <1.0.0` |
| **LiteLLM** | `pip install "instructor[litellm]"` | `litellm` | `>=1.35.31, <2.0.0` |
| **xAI** | `pip install "instructor[xai]"` | `xai-sdk` | `>=0.2.0` |
| **Writer** | `pip install "instructor[writer]"` | `writer-sdk` | `>=2.2.0, <3.0.0` |
| **Perplexity** | `pip install "instructor[perplexity]"` | `openai` | `>=1.52.0` |

### Multiple Providers

Install multiple providers at once:

```bash
pip install "instructor[anthropic,groq,cohere]"
```

### Additional Feature Packages

| Feature | Installation Command | Purpose |
|---------|---------------------|---------|
| Phone number validation | `pip install "instructor[phonenumbers]"` | Parse and validate phone numbers |
| Graph visualization | `pip install "instructor[graphviz]"` | Render knowledge graphs |
| SQLModel integration | `pip install "instructor[sqlmodel]"` | ORM for structured outputs |
| Web scraping | `pip install "instructor[trafilatura]"` | Extract clean text from HTML |
| Audio processing | `pip install "instructor[pydub]"` | Audio file manipulation |
| Datasets | `pip install "instructor[datasets]"` | HuggingFace datasets integration |

Sources: [pyproject.toml:93-111]()

## Environment Configuration

### API Keys Setup

Instructor supports two methods for providing API keys: environment variables or direct arguments.

**Method 1: Environment Variables (Recommended)**

```bash
# Set environment variables
export OPENAI_API_KEY="sk-..."
export ANTHROPIC_API_KEY="sk-ant-..."
export GROQ_API_KEY="gsk_..."
export COHERE_API_KEY="..."
export GOOGLE_API_KEY="..."
```

For persistent configuration, create a `.env` file:

```bash
# .env file in project root
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-ant-...
GROQ_API_KEY=gsk_...
```

Then load it in your code:

```python
from dotenv import load_dotenv
load_dotenv()

import instructor

# API keys loaded from environment
client = instructor.from_provider("openai/gpt-4o-mini")
```

**Method 2: Direct API Key Arguments**

Pass API keys directly when creating the client:

```python
import instructor

# No environment variables needed
client = instructor.from_provider(
    "openai/gpt-4o-mini",
    api_key="sk-..."
)

# Or with specific provider
client = instructor.from_provider(
    "anthropic/claude-3-5-sonnet",
    api_key="sk-ant-..."
)
```

### Provider-Specific Environment Variables

Each provider expects specific environment variable names:

| Provider | Environment Variable |
|----------|---------------------|
| OpenAI | `OPENAI_API_KEY` |
| Anthropic | `ANTHROPIC_API_KEY` |
| Google (Gemini/Vertex) | `GOOGLE_API_KEY` or `GOOGLE_APPLICATION_CREDENTIALS` |
| Groq | `GROQ_API_KEY` |
| Cohere | `COHERE_API_KEY` |
| Mistral | `MISTRAL_API_KEY` |
| xAI | `XAI_API_KEY` |

Sources: [README.md:132-141](), [docs/index.md:98-101]()

## Exception Handling Setup

The instructor library provides a comprehensive exception hierarchy for error handling. All exceptions inherit from `InstructorError` for consistent error management.

```mermaid
graph TB
    subgraph "Exception Hierarchy"
        A["InstructorError"] --> B["IncompleteOutputException"]
        A --> C["InstructorRetryException"]
        A --> D["ValidationError"]
        A --> E["ProviderError"]
        A --> F["ConfigurationError"]
        A --> G["ModeError"]
        A --> H["ClientError"]
    end
    
    subgraph "Import Locations"
        I["instructor.exceptions"] --> A
        J["instructor.exceptions"] --> B
        J --> C
        J --> D
        J --> E
        J --> F
        J --> G
        J --> H
    end
```

**Exception System Architecture**

### Exception Import and Usage

```python
from instructor.exceptions import (
    InstructorError,
    IncompleteOutputException,
    InstructorRetryException,
    ValidationError,
    ProviderError,
    ConfigurationError,
    ModeError,
    ClientError,
)

# Catch all instructor exceptions
try:
    # instructor operations
    pass
except InstructorError as e:
    print(f"Instructor error: {e}")

# Catch specific exceptions
try:
    # instructor operations
    pass
except ValidationError as e:
    print(f"Validation failed: {e}")
except ProviderError as e:
    print(f"Provider {e.provider} error: {e}")
```

Sources: [tests/test_exceptions.py:4-13](), [tests/test_exceptions.py:16-27]()

## CLI Tool Setup

Instructor includes a command-line interface that's automatically installed with the package. The CLI provides utilities for fine-tuning, usage tracking, and documentation access.

### Available Commands

```bash
# Display help
instructor --help

# Access documentation
instructor docs

# Search documentation
instructor docs "streaming"

# Track OpenAI API usage
instructor usage

# Create fine-tuning jobs
instructor jobs create-from-file training.jsonl

# Manage batch jobs
instructor batch
```

### CLI Entry Point

The CLI is registered via the `[project.scripts]` entry point and implemented in [instructor/cli/cli.py:1-50]().

```mermaid
graph TB
    subgraph "CLI Entry Point"
        InstallPkg["pip install instructor"] --> ScriptEntry["[project.scripts]<br/>instructor=instructor.cli.cli:app"]
        ScriptEntry --> CLIApp["instructor.cli.cli.app<br/>(Typer application)"]
    end
    
    subgraph "CLI Commands"
        CLIApp --> DocsCmd["docs command"]
        CLIApp --> UsageCmd["usage command"]
        CLIApp --> JobsCmd["jobs command"]
        CLIApp --> BatchCmd["batch command"]
    end
    
    subgraph "Implementation Files"
        DocsCmd --> DocsImpl["Opens docs in browser"]
        UsageCmd --> UsageImpl["instructor/cli/usage.py"]
        JobsCmd --> JobsImpl["instructor/cli/finetune.py"]
        BatchCmd --> BatchImpl["instructor/cli/batch.py"]
    end
```

**CLI Command Structure**

Sources: [pyproject.toml:113-114](), [mkdocs.yml:334-338]()

## Installation Verification

### Basic Functionality Test

Verify your installation with this minimal example:

```python
import instructor
from pydantic import BaseModel

class User(BaseModel):
    name: str
    age: int

# Test with universal provider API
client = instructor.from_provider("openai/gpt-4o-mini")

user = client.chat.completions.create(
    response_model=User,
    messages=[{"role": "user", "content": "John is 25 years old"}],
)

assert user.name == "John"
assert user.age == 25
print("✓ Installation verified successfully!")
```

### Provider-Specific Verification

Test a specific provider installation:

```python
import instructor

# Test Anthropic
try:
    client = instructor.from_provider("anthropic/claude-3-5-sonnet")
    print("✓ Anthropic provider available")
except ImportError as e:
    print(f"✗ Anthropic not installed: {e}")
    print("  Install with: pip install 'instructor[anthropic]'")

# Test Google Gemini
try:
    client = instructor.from_provider("google/gemini-pro")
    print("✓ Google Gemini provider available")
except ImportError as e:
    print(f"✗ Google Gemini not installed: {e}")
    print("  Install with: pip install 'instructor[google-genai]'")
```

### Verify Core Dependencies

Check that core dependencies are properly installed:

```python
# Test imports
try:
    import openai
    import pydantic
    import tenacity
    import instructor
    print("✓ All core dependencies installed")
except ImportError as e:
    print(f"✗ Missing dependency: {e}")
```

### Test Async Support

Verify async functionality:

```python
import instructor
import asyncio
from pydantic import BaseModel

class User(BaseModel):
    name: str
    age: int

async def test_async():
    client = instructor.from_provider("openai/gpt-4o-mini")
    
    user = await client.chat.completions.create(
        response_model=User,
        messages=[{"role": "user", "content": "Alice is 30"}],
    )
    
    assert user.name == "Alice"
    assert user.age == 30
    print("✓ Async support working")

asyncio.run(test_async())
```

Sources: [README.md:5-24](), [docs/index.md:53-74]()

## Dependency Management

### Dependency Structure

Instructor uses a layered dependency approach for flexibility and minimal installation size.

```mermaid
graph TB
    subgraph "Core Dependencies (Always Installed)"
        Core["pip install instructor"]
        Core --> OpenAI["openai>=1.70.0"]
        Core --> Pydantic["pydantic>=2.8.0"]
        Core --> Tenacity["tenacity>=8.2.3"]
        Core --> Aiohttp["aiohttp>=3.9.1"]
        Core --> Typer["typer>=0.9.0"]
        Core --> Rich["rich>=13.7.0"]
        Core --> Jiter["jiter>=0.6.1"]
        Core --> Diskcache["diskcache>=5.6.3"]
    end
    
    subgraph "Optional Provider Dependencies"
        ProvInstall["pip install instructor[provider]"]
        ProvInstall --> Anthropic["anthropic==0.53.0"]
        ProvInstall --> GoogleGenAI["google-genai>=1.5.0"]
        ProvInstall --> VertexAI["google-cloud-aiplatform>=1.53.0"]
        ProvInstall --> Groq["groq>=0.4.2"]
        ProvInstall --> Cohere["cohere>=5.1.8"]
    end
    
    subgraph "Development Dependencies"
        DevInstall["pip install instructor[dev]"]
        DevInstall --> Pytest["pytest>=8.3.3"]
        DevInstall --> Pyright["pyright<2.0.0"]
        DevInstall --> Coverage["coverage>=7.3.2"]
    end
```

**Dependency Layer Architecture**

### Version Constraints Strategy

Instructor uses semantic versioning constraints to balance compatibility and features:

| Constraint Type | Example | Purpose |
|----------------|---------|---------|
| **Lower bound** | `>=1.70.0` | Requires minimum feature set |
| **Upper bound** | `<2.0.0` | Prevents breaking changes |
| **Exact version** | `==0.53.0` | Critical compatibility requirement |
| **Range** | `>=1.5.0, <2.0.0` | Flexible within major version |

### Dependency Files

The project uses multiple dependency tracking files:

- **[pyproject.toml:5-19]()**: Source of truth for package dependencies
- **[requirements.txt:1-227]()**: Complete locked dependencies for reproducibility
- **[uv.lock:1-10]()**: Fast installer lock file

### Managing Dependency Conflicts

If you encounter dependency conflicts:

```bash
# Check installed versions
pip list | grep instructor

# Force reinstall
pip install --force-reinstall instructor

# Install without dependencies, then manually resolve
pip install --no-deps instructor
pip install openai pydantic tenacity  # etc.
```

For uv users (faster resolution):

```bash
uv pip install instructor
```

Sources: [pyproject.toml:5-19](), [pyproject.toml:59-69](), [requirements.txt:1-20]()

## Troubleshooting Common Issues

### Python Version Compatibility

If you encounter Python version issues:

```bash
python --version  # Check current Python version
pip install --upgrade pip  # Ensure pip is up to date
```

### Dependency Conflicts

For dependency conflicts:

```bash
pip install --force-reinstall instructor
# or
pip install --no-deps instructor  # Install without dependencies
pip install -r requirements.txt   # Install dependencies separately
```

### Provider-Specific Issues

If a provider fails to load:

1. Verify the optional dependency is installed
2. Check API key configuration
3. Verify network connectivity
4. Check provider-specific documentation

Sources: [pyproject.toml:4-5](), [requirements.txt:1-227]()

This installation and setup guide provides the foundation for using the instructor library. Once installed, you can proceed to explore the core concepts and provider integrations covered in subsequent documentation sections.

---

