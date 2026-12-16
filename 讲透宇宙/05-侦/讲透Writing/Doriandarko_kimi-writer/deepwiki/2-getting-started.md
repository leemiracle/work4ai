<!-- source: DeepWiki mcp.deepwiki.com · repo Doriandarko/kimi-writer · page 2 Getting Started · fetched 2026-11-12 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- env.example
- requirements.txt

</details>



This document guides you through the initial setup of the Kimi Writing Agent, from installing dependencies to running your first autonomous writing task. It covers the essential steps to get the system operational on your machine.

For detailed information about specific setup steps, see:
- Installation details: [Installation and Dependencies](#2.1)
- Environment configuration: [Environment Configuration](#2.2)
- Execution options: [Running the Agent](#2.3)

For understanding how the system works internally, see [Core Concepts](#3).

**Sources:** README.md:15-85

---

## Prerequisites

Before installing the Kimi Writing Agent, ensure you have:

| Requirement | Version | Purpose |
|------------|---------|---------|
| Python | 3.8+ | Runtime environment |
| API Key | - | Moonshot AI API key from https://platform.moonshot.cn/ |
| Internet Connection | - | API calls to `api.moonshot.ai` |

**Recommended:** Install [uv](https://github.com/astral-sh/uv) for faster package management:
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

**Sources:** README.md:17-24

---

## Quick Setup Overview

The setup process involves three configuration files and one initialization step:

### Setup Flow Diagram

```mermaid
graph LR
    subgraph "Repository Files"
        REQ["requirements.txt<br/>3 dependencies"]
        ENV_EX["env.example<br/>Template"]
    end
    
    subgraph "User Creates"
        VENV["Virtual Environment<br/>(optional)"]
        ENV[".env file<br/>MOONSHOT_API_KEY"]
    end
    
    subgraph "Installation Commands"
        UV["uv pip install -r requirements.txt"]
        PIP["pip install -r requirements.txt"]
    end
    
    subgraph "Runtime Dependencies"
        OPENAI["openai >= 1.0.0"]
        HTTPX["httpx >= 0.24.0"]
        DOTENV["python-dotenv >= 1.0.0"]
    end
    
    subgraph "Verification"
        CHECK["python kimi-writer.py<br/>(should prompt for input)"]
    end
    
    REQ --> UV
    REQ --> PIP
    
    UV --> OPENAI
    UV --> HTTPX
    UV --> DOTENV
    
    PIP --> OPENAI
    PIP --> HTTPX
    PIP --> DOTENV
    
    ENV_EX -.->|"copy template"| ENV
    
    ENV --> CHECK
    OPENAI --> CHECK
    HTTPX --> CHECK
    DOTENV --> CHECK
```

**Sources:** README.md:15-57, requirements.txt:1-4, env.example:1-10

### Setup Steps Summary

1. **Install Dependencies** (see [Installation and Dependencies](#2.1))
   ```bash
   uv pip install -r requirements.txt
   # or: pip install -r requirements.txt
   ```

2. **Configure API Key** (see [Environment Configuration](#2.2))
   ```bash
   cp env.example .env
   # Edit .env and add: MOONSHOT_API_KEY=your-api-key-here
   ```

3. **Run the Agent** (see [Running the Agent](#2.3))
   ```bash
   python kimi-writer.py "Your writing prompt here"
   ```

**Sources:** README.md:26-57

---

## First Run Walkthrough

After completing setup, verify the installation with a simple test:

```bash
# Interactive mode (will prompt for input)
python kimi-writer.py

# The agent will display:
# Enter your prompt: _
```

Enter a simple prompt to test:
```
Enter your prompt: Write a short poem about artificial intelligence
```

### Expected Output

You should see streaming output organized into sections:

```
=== Iteration 1/300 ===
Current tokens: 1,234/200,000 (0.6%)

[Reasoning]
I'll create a project for this poem and write it to a file...

[Content]
In circuits deep where logic flows...

[Tools] Calling: create_project
[Tools] Result: Project folder created: output/ai_poem_20250107_143022

[Tools] Calling: write_file
[Tools] Result: File created: ai_poem.md (245 bytes)
```

The agent will continue iterations until it completes the task (no more tool calls needed).

**Sources:** README.md:60-77, kimi-writer.py:177-232

---

## Execution Modes

The `kimi-writer.py` script supports three distinct execution modes, each triggering different initialization logic:

### Execution Modes Diagram

```mermaid
graph TB
    subgraph "Command Line Arguments"
        CMD1["python kimi-writer.py 'prompt'"]
        CMD2["python kimi-writer.py"]
        CMD3["python kimi-writer.py --recover file.md"]
    end
    
    subgraph "Argument Parsing"
        PARSER["argparse.ArgumentParser"]
        PROMPT_ARG["args.prompt<br/>(positional)"]
        RECOVER_ARG["args.recover<br/>(--recover flag)"]
    end
    
    subgraph "Mode Selection Logic"
        CHECK_RECOVER{"args.recover<br/>is set?"}
        CHECK_PROMPT{"args.prompt<br/>is set?"}
        INPUT_PROMPT["input()<br/>Interactive prompt"]
    end
    
    subgraph "Initial Message Construction"
        FRESH["User message:<br/>args.prompt text"]
        INTERACTIVE["User message:<br/>input() text"]
        RECOVERY["Load from file:<br/>context_summary"]
    end
    
    subgraph "Message History Initialization"
        SYSPROMPT["System prompt<br/>from get_system_prompt()"]
        HISTORY["messages = []"]
    end
    
    CMD1 --> PARSER
    CMD2 --> PARSER
    CMD3 --> PARSER
    
    PARSER --> PROMPT_ARG
    PARSER --> RECOVER_ARG
    
    PROMPT_ARG --> CHECK_RECOVER
    RECOVER_ARG --> CHECK_RECOVER
    
    CHECK_RECOVER -->|"Yes"| RECOVERY
    CHECK_RECOVER -->|"No"| CHECK_PROMPT
    
    CHECK_PROMPT -->|"Yes"| FRESH
    CHECK_PROMPT -->|"No"| INPUT_PROMPT
    INPUT_PROMPT --> INTERACTIVE
    
    SYSPROMPT --> HISTORY
    FRESH --> HISTORY
    INTERACTIVE --> HISTORY
    RECOVERY --> HISTORY
```

**Sources:** kimi-writer.py:69-117

### Mode Details

| Mode | Command Syntax | Code Reference | Use Case |
|------|----------------|----------------|----------|
| **Inline Prompt** | `python kimi-writer.py "prompt text"` | [kimi-writer.py:69-72]() | Quick tasks, automation scripts |
| **Interactive** | `python kimi-writer.py` | [kimi-writer.py:73-77]() | Manual operation, experimental prompts |
| **Recovery** | `python kimi-writer.py --recover path/to/file.md` | [kimi-writer.py:78-117]() | Resume interrupted work |

**Sources:** README.md:60-84, kimi-writer.py:69-117

---

## Configuration Files Reference

The system relies on specific files for configuration and dependencies:

| File | Purpose | Required | Format |
|------|---------|----------|--------|
| `requirements.txt` | Python dependencies | Yes | pip format |
| `.env` | API credentials | Yes | KEY=value pairs |
| `env.example` | Configuration template | No | Template for `.env` |

### Dependency Loading Flow

```mermaid
graph LR
    subgraph "Configuration Files"
        ENV[".env<br/>MOONSHOT_API_KEY<br/>MOONSHOT_BASE_URL"]
        REQ["requirements.txt<br/>openai<br/>httpx<br/>python-dotenv"]
    end
    
    subgraph "Runtime Loading"
        DOTENV["load_dotenv()"]
        GETENV["os.getenv()"]
    end
    
    subgraph "kimi-writer.py Initialization"
        CLIENT_INIT["OpenAI() constructor"]
        API_KEY["api_key parameter"]
        BASE_URL["base_url parameter"]
    end
    
    subgraph "API Configuration"
        CLIENT["OpenAI client instance"]
        MODEL["model='kimi-k2-thinking'"]
    end
    
    REQ -.->|"pip install"| DOTENV
    ENV --> DOTENV
    DOTENV --> GETENV
    
    GETENV -->|"MOONSHOT_API_KEY"| API_KEY
    GETENV -->|"MOONSHOT_BASE_URL"| BASE_URL
    
    API_KEY --> CLIENT_INIT
    BASE_URL --> CLIENT_INIT
    
    CLIENT_INIT --> CLIENT
    CLIENT --> MODEL
```

**Sources:** kimi-writer.py:46-67, requirements.txt:1-4, env.example:1-10

---

## Verification Checklist

After setup, verify each component:

### 1. Dependencies Installed
```bash
python -c "import openai, httpx, dotenv; print('✓ All dependencies installed')"
```

### 2. Environment Variables Loaded
```bash
python -c "from dotenv import load_dotenv; import os; load_dotenv(); print('✓ API key found' if os.getenv('MOONSHOT_API_KEY') else '✗ API key missing')"
```

### 3. Agent Executable
```bash
python kimi-writer.py --help
# Should display usage information
```

### 4. API Connection
Run a minimal task to verify API connectivity:
```bash
python kimi-writer.py "Write a haiku"
```

Expected: The agent creates a project folder and writes content without authentication errors.

**Sources:** README.md:187-208

---

## Output Directory Structure

On first successful run, the agent creates the following structure:

```
kimi-writer/
├── output/                          # Created on first project
│   └── [project_name]/              # Created by create_project tool
│       ├── [content_files].md       # Written by write_file tool
│       └── .context_summary_*.md    # Auto-saved every 50 iterations
```

The `output/` directory is automatically created when the agent calls the `create_project` tool for the first time.

**Sources:** README.md:114-138, tools/project.py

---

## Troubleshooting Common Setup Issues

### "MOONSHOT_API_KEY environment variable not set"

**Cause:** The `.env` file is missing or not in the project root directory.

**Solution:**
```bash
# Verify .env exists in project root
ls -la .env

# If missing, create from template
cp env.example .env

# Edit and add your key
# .env should contain: MOONSHOT_API_KEY=your-actual-key
```

**Code Reference:** [kimi-writer.py:48-51]() - environment variable loading

**Sources:** README.md:189-199

### "ModuleNotFoundError: No module named 'openai'"

**Cause:** Dependencies not installed or wrong Python environment active.

**Solution:**
```bash
# Reinstall dependencies
pip install -r requirements.txt

# Or with uv
uv pip install -r requirements.txt

# Verify installation
pip list | grep -E "openai|httpx|python-dotenv"
```

**Sources:** requirements.txt:1-4, README.md:26-38

### "401 Unauthorized" API Errors

**Cause:** Invalid or incorrectly formatted API key.

**Solution:**
1. Verify API key at https://platform.moonshot.cn/
2. Check for extra spaces or quotes in `.env`:
   ```bash
   # Correct format (no quotes, no spaces)
   MOONSHOT_API_KEY=sk-abcd1234...
   
   # Incorrect formats
   MOONSHOT_API_KEY="sk-abcd1234..."  # No quotes
   MOONSHOT_API_KEY = sk-abcd1234...   # No spaces around =
   ```

**Sources:** README.md:195-199

---

## Next Steps

After successful setup:

1. **Understand the System**: Read [Core Concepts](#3) to learn how the agentic loop, tools, and context management work
2. **Explore Tools**: See [Tools System](#3.2) for details on available capabilities
3. **Learn Recovery**: Review [Recovery and Persistence](#3.4) for handling long-running tasks
4. **Advanced Usage**: Check [Advanced Usage](#8) for monitoring, debugging, and best practices

**Sources:** README.md:1-233

---

