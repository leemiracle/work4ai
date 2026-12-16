<!-- source: DeepWiki mcp.deepwiki.com · repo AntonOsika/gpt-engineer · page 3 User Guide · fetched 2026-11-19 -->

# User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yaml](.github/workflows/ci.yaml)
- [MANIFEST.in](MANIFEST.in)
- [README.md](README.md)
- [gpt_engineer/applications/cli/cli_agent.py](gpt_engineer/applications/cli/cli_agent.py)
- [gpt_engineer/applications/cli/collect.py](gpt_engineer/applications/cli/collect.py)
- [gpt_engineer/applications/cli/file_selector.py](gpt_engineer/applications/cli/file_selector.py)
- [gpt_engineer/applications/cli/learning.py](gpt_engineer/applications/cli/learning.py)
- [gpt_engineer/applications/cli/main.py](gpt_engineer/applications/cli/main.py)
- [gpt_engineer/core/default/steps.py](gpt_engineer/core/default/steps.py)
- [gpt_engineer/core/git.py](gpt_engineer/core/git.py)
- [gpt_engineer/core/linting.py](gpt_engineer/core/linting.py)
- [gpt_engineer/core/prompt.py](gpt_engineer/core/prompt.py)
- [gpt_engineer/preprompts/entrypoint](gpt_engineer/preprompts/entrypoint)
- [gpt_engineer/tools/custom_steps.py](gpt_engineer/tools/custom_steps.py)
- [projects/example/prompt](projects/example/prompt)
- [tests/applications/cli/test_cli_agent.py](tests/applications/cli/test_cli_agent.py)
- [tests/core/default/test_steps.py](tests/core/default/test_steps.py)
- [tests/core/test_git.py](tests/core/test_git.py)
- [tox.ini](tox.ini)

</details>



This guide explains how to use gpt-engineer to generate and improve code through natural language prompts. It covers the basic workflow, command-line options, and advanced features. For information about installation, see [Installation Guide](#2). For technical details about the system architecture, see [System Architecture](#1.1).

## Overview

GPT Engineer is a tool that allows you to:
- Specify software requirements in natural language
- Generate complete, working code projects based on your specifications
- Improve existing codebases with AI assistance
- Work with different language models and configurations

```mermaid
flowchart LR
    subgraph User["User Workflow"]
        A["Write Prompt"] --> B["Run GPT Engineer"]
        B --> C["Review Generated Code"]
        C --> D["Execute Code"]
        D --> E["Improve Code"]
        E --> B
    end
    
    subgraph System["System Processing"]
        B1["CLI Tool"] --> B2["AI Processing"]
        B2 --> B3["Code Generation"]
        B3 --> B4["File Creation"]
        B4 --> B5["Execution Environment"]
    end
    
    B --- B1
    C --- B4
    D --- B5
    E --- B1
```

Sources: [README.md:17-21](README.md:17-21)(), [gpt_engineer/applications/cli/main.py:280-381](gpt_engineer/applications/cli/main.py:280-381)()

## Basic Usage

### Creating a New Project

To generate a new code project:

1. Create an empty folder for your project
2. Create a file called `prompt` (no extension) in this folder
3. Fill the prompt file with your requirements
4. Run the `gpte` command with your project directory:

```bash
gpte projects/my-new-project
```

The system will:
1. Process your prompt
2. Generate code files
3. Create an entrypoint script (`run.sh`)
4. Ask if you want to execute the code

```mermaid
sequenceDiagram
    participant User
    participant CLI as "gpte Command"
    participant Agent as "CliAgent"
    participant AI as "AI Interface"
    participant Memory as "DiskMemory"
    participant Files as "Project Files"
    
    User->>CLI: gpte projects/my-project
    CLI->>Memory: Load prompt
    CLI->>Agent: init(prompt)
    Agent->>AI: code_gen_fn(prompt)
    AI->>Agent: Return generated code
    Agent->>AI: gen_entrypoint()
    AI->>Agent: Return entrypoint script
    Agent->>Files: Write files
    Agent->>User: Ask to execute code
    User->>Agent: Confirm execution
    Agent->>Files: Execute entrypoint
    CLI->>User: Display results
```

Sources: [README.md:56-61](README.md:56-61)(), [gpt_engineer/applications/cli/main.py:445-485](gpt_engineer/applications/cli/main.py:445-485)(), [gpt_engineer/applications/cli/cli_agent.py:152-183](gpt_engineer/applications/cli/cli_agent.py:152-183)(), [gpt_engineer/core/default/steps.py:121-150](gpt_engineer/core/default/steps.py:121-150)()

### Writing Effective Prompts

Your prompt is the blueprint for code generation. Effective prompts are:
- Clear and specific about requirements
- Focused on what, not how (unless you have specific implementation preferences)
- Self-contained (include all necessary information)

Example prompt:
```
We are writing snake in python. MVC components split in separate files. Keyboard control.
```

Sources: [projects/example/prompt](projects/example/prompt)(), [README.md:57-59](README.md:57-59)()

### Executing Generated Code

After code generation, GPT Engineer will:
1. Present the generated code
2. Ask if you want to execute it
3. Run the entrypoint script if you confirm

The execution request looks like this:
```
Do you want to execute this code? (Y/n)

<entrypoint script contents>
```

You can press `Y` or Enter to execute, or `n` to skip execution.

Sources: [gpt_engineer/core/default/steps.py:205-267](gpt_engineer/core/default/steps.py:205-267)()

## Improving Existing Code

### Setting Up Improvement Mode

To improve an existing codebase:

1. Navigate to your existing project directory
2. Create a `prompt` file with instructions for improvements
3. Run GPT Engineer with the `-i` flag:

```bash
gpte projects/my-existing-project -i
```

Sources: [README.md:62-66](README.md:62-66)(), [gpt_engineer/applications/cli/main.py:292-297](gpt_engineer/applications/cli/main.py:292-297)()

### File Selection Process

When running in improvement mode, GPT Engineer will:

1. Present a file selection interface via a TOML file
2. Open this file in your default text editor
3. Allow you to select which files to include by uncommenting them
4. Use only the selected files for context

The file selection interface looks like this:

```toml
# Remove '#' to select a file or turn off linting.

# Linting with BLACK (Python) enhances code suggestions from LLMs. To disable linting, uncomment the relevant option in the linting settings.

# gpt-engineer can only read selected files. Including irrelevant files will degrade performance, cost additional tokens and potentially overflow token limit.

[linting]
# "linting" = "off"

[files]
# "main.py" = "selected"
# "utils.py" = "selected"
# "models/user.py" = "selected"
```

Uncomment the files you want to include by removing the `#` at the beginning of the line.

Sources: [gpt_engineer/applications/cli/file_selector.py:35-62](gpt_engineer/applications/cli/file_selector.py:35-62)(), [gpt_engineer/applications/cli/file_selector.py:79-121](gpt_engineer/applications/cli/file_selector.py:79-121)()

### Reviewing and Applying Changes

After analyzing your code and prompt, GPT Engineer will:

1. Generate proposed changes as diffs
2. Display these changes for your review
3. Ask for confirmation before applying them
4. Apply the changes to your codebase if confirmed

```mermaid
flowchart TD
    A["Run GPT Engineer in Improve Mode"] --> B["Select Files via TOML"]
    B --> C["AI Analyzes Code"]
    C --> D["AI Proposes Changes as Diffs"]
    D --> E["Review Diff"]
    E --> F{"Apply Changes?"}
    F -->|"Yes"| G["Changes Applied"]
    F -->|"No"| H["Keep Original Files"]
    
    style A fill:#f5f5f5,stroke:#333
    style B fill:#f5f5f5,stroke:#333
    style C fill:#f5f5f5,stroke:#333
    style D fill:#f5f5f5,stroke:#333
    style E fill:#f5f5f5,stroke:#333
    style F fill:#f5f5f5,stroke:#333
    style G fill:#f5f5f5,stroke:#333
    style H fill:#f5f5f5,stroke:#333
```

Sources: [gpt_engineer/applications/cli/main.py:514-541](gpt_engineer/applications/cli/main.py:514-541)(), [gpt_engineer/core/default/steps.py:271-312](gpt_engineer/core/default/steps.py:271-312)(), [gpt_engineer/applications/cli/cli_agent.py:185-232](gpt_engineer/applications/cli/cli_agent.py:185-232)()

## Working with Different LLM Models

### Setting Up API Keys

Before using GPT Engineer, you need to set up API keys:

1. **Environment Variables** (recommended):
   ```bash
   export OPENAI_API_KEY=your_api_key
   ```

2. **.env File**:
   Create a copy of `.env.template` named `.env` and add your API key:
   ```
   OPENAI_API_KEY=your_api_key
   ```

3. **For Anthropic Models**:
   ```bash
   export ANTHROPIC_API_KEY=your_anthropic_key
   ```

Sources: [README.md:38-47](README.md:38-47)(), [gpt_engineer/applications/cli/main.py:71-91](gpt_engineer/applications/cli/main.py:71-91)()

### Specifying Models

You can specify which model to use with the `--model` flag:

```bash
gpte projects/my-project --model gpt-4o
```

GPT Engineer supports:
- OpenAI models (default: gpt-4o)
- Azure OpenAI models
- Anthropic models (Claude)
- Open source/local models

For Azure OpenAI, use:
```bash
gpte projects/my-project --model deployment-name --azure https://your-endpoint.openai.azure.com
```

Sources: [README.md:104-107](README.md:104-107)(), [gpt_engineer/applications/cli/main.py:283-285](gpt_engineer/applications/cli/main.py:283-285)(), [gpt_engineer/applications/cli/main.py:316-323](gpt_engineer/applications/cli/main.py:316-323)()

### Vision Capabilities

For models with vision capabilities, you can include images:

```bash
gpte projects/example-vision gpt-4-vision-preview --prompt_file prompt/text --image_directory prompt/images
```

This is useful for providing UI mockups, architecture diagrams, or other visual information.

Sources: [README.md:97-101](README.md:97-101)(), [gpt_engineer/applications/cli/main.py:350-354](gpt_engineer/applications/cli/main.py:350-354)(), [gpt_engineer/core/prompt.py:1-45](gpt_engineer/core/prompt.py:1-45)()

## Advanced Features

### Generation Modes

GPT Engineer offers several specialized modes:

1. **Standard Mode**: Full generation with roadmap and planning
   ```bash
   gpte projects/my-project
   ```

2. **Lite Mode**: Simplified generation using only the main prompt
   ```bash
   gpte projects/my-project --lite
   ```

3. **Clarify Mode**: Interactive discussion about requirements before implementation
   ```bash
   gpte projects/my-project --clarify
   ```

4. **Self-Heal Mode**: Automatically fix code that fails to run
   ```bash
   gpte projects/my-project --self-heal
   ```

```mermaid
flowchart TD
    A["User Prompt"] --> B["Mode Selection"]
    
    B --> C["Standard Mode"]
    B --> D["Lite Mode"]
    B --> E["Clarify Mode"]
    B --> F["Self-Heal Mode"]
    
    C --> G["gen_code()"]
    D --> H["lite_gen()"]
    E --> I["clarified_gen()"]
    
    G --> J["gen_entrypoint()"]
    H --> J
    I --> J
    
    J --> K["execute_entrypoint()"]
    J --> L["self_heal()"]
    
    F --> L
    K --> M["Final Code"]
    L --> M
```

Sources: [gpt_engineer/applications/cli/main.py:298-315](gpt_engineer/applications/cli/main.py:298-315)(), [gpt_engineer/tools/custom_steps.py:40-233](gpt_engineer/tools/custom_steps.py:40-233)(), [gpt_engineer/core/default/steps.py:121-150](gpt_engineer/core/default/steps.py:121-150)()

### Custom Pre-prompts

You can customize the system prompts that guide the AI's behavior:

```bash
gpte projects/my-project --use-custom-preprompts
```

This copies the default prompts to a `preprompts` directory in your project, where you can edit them to customize the AI's approach.

Sources: [README.md:92-96](README.md:92-96)(), [gpt_engineer/applications/cli/main.py:323-328](gpt_engineer/applications/cli/main.py:323-328)(), [gpt_engineer/applications/cli/main.py:173-200](gpt_engineer/applications/cli/main.py:173-200)()

### Git Integration

GPT Engineer integrates with Git to:
1. Detect if your project directory is a Git repository
2. Initialize a Git repository if none exists
3. Stage uncommitted changes before applying modifications

This helps preserve your changes and track the evolution of your codebase.

Sources: [gpt_engineer/core/git.py:10-86](gpt_engineer/core/git.py:10-86)(), [gpt_engineer/applications/cli/main.py:548](gpt_engineer/applications/cli/main.py:548)()

### Linting

GPT Engineer can automatically lint Python code using Black:

1. In improvement mode, linting is enabled by default
2. You can disable linting by uncommenting the line in the TOML file:
   ```toml
   [linting]
   "linting" = "off"
   ```

Sources: [gpt_engineer/applications/cli/file_selector.py:63-64](gpt_engineer/applications/cli/file_selector.py:63-64)(), [gpt_engineer/core/linting.py:1-64](gpt_engineer/core/linting.py:1-64)()

## Command Line Reference

### Main Options

| Option | Description | Example |
|--------|-------------|---------|
| `project_path` | Path to project directory | `gpte projects/my-project` |
| `--model`, `-m` | Specify model to use | `gpte projects/my-project -m gpt-4o` |
| `--temperature`, `-t` | Control randomness (0.0-1.0) | `gpte projects/my-project -t 0.2` |
| `--improve`, `-i` | Improve existing code | `gpte projects/my-project -i` |
| `--lite`, `-l` | Use lite mode | `gpte projects/my-project -l` |
| `--clarify`, `-c` | Use clarify mode | `gpte projects/my-project -c` |
| `--self-heal`, `-sh` | Use self-heal mode | `gpte projects/my-project -sh` |
| `--azure`, `-a` | Use Azure OpenAI | `gpte projects/my-project -a https://x.openai.azure.com` |
| `--use-custom-preprompts` | Use custom prompts | `gpte projects/my-project --use-custom-preprompts` |
| `--skip-file-selection`, `-s` | Skip file selection | `gpte projects/my-project -i -s` |
| `--no_execution` | Don't execute code | `gpte projects/my-project --no_execution` |

### File and Input Options

| Option | Description | Example |
|--------|-------------|---------|
| `--prompt_file` | Path to prompt file | `gpte projects/my-project --prompt_file custom_prompt.txt` |
| `--entrypoint_prompt` | Specify entrypoint requirements | `gpte projects/my-project --entrypoint_prompt entrypoint_reqs.txt` |
| `--image_directory` | Directory with images | `gpte projects/my-project --image_directory images/` |
| `--use_cache` | Cache LLM responses | `gpte projects/my-project --use_cache` |

Sources: [gpt_engineer/applications/cli/main.py:271-380](gpt_engineer/applications/cli/main.py:271-380)()

## Troubleshooting

### Common Issues and Solutions

| Issue | Possible Cause | Solution |
|-------|---------------|----------|
| API Key Error | Missing or incorrect API key | Set `OPENAI_API_KEY` in your environment or .env file |
| Token Limit Exceeded | Too many files or complex prompt | Select fewer files or simplify prompt |
| File Selection Error | No files selected | Ensure at least one file is selected in TOML file |
| Execution Errors | Issues in generated code | Try self-heal mode or manually fix errors |
| Model Not Available | Incorrect model name | Check for typos or use a different model |

### Getting Help

If you encounter issues:
1. Check the debug logs in your project's `.gpteng/logs/` directory
2. Visit the GitHub repository: https://github.com/gpt-engineer-org/gpt-engineer
3. Join the Discord community: https://discord.gg/8tcDQ89Ej2

Sources: [README.md:115-117](README.md:115-117)(), [gpt_engineer/applications/cli/main.py:529-531](gpt_engineer/applications/cli/main.py:529-531)()

---

