<!-- source: DeepWiki mcp.deepwiki.com · repo agentskills/agentskills · page 5 skills-ref Reference Library · fetched 2026-11-13 -->

# skills-ref Reference Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills-ref/README.md](skills-ref/README.md)
- [skills-ref/src/skills_ref/cli.py](skills-ref/src/skills_ref/cli.py)

</details>



## Purpose and Scope

The `skills-ref` reference library is a Python-based implementation demonstrating how to work with the Agent Skills format. It provides validation, metadata extraction, and prompt generation capabilities for `SKILL.md` files. **This library is intended for demonstration purposes only and is not designed for production use** [skills-ref/README.md:5-6]().

This page provides an architectural overview of the `skills-ref` library, its core capabilities, and how it processes Agent Skills. For detailed information on specific aspects:
- Installation procedures, see [Installation and Setup](#5.1)
- CLI command usage, see [Command-Line Interface](#5.2)
- Python API functions, see [Python API](#5.3)
- Contributing to development, see [Development Guide](#5.4)
- Project dependencies and configuration, see [Dependencies and Configuration](#5.5)

For information on the `SKILL.md` format that this library processes, see [SKILL.md Specification](#2.2).

## Role in the Agent Skills Ecosystem

The `skills-ref` library serves as a reference implementation for two primary audiences:

1. **Skill Authors**: Validates `SKILL.md` files during development to ensure conformance with the specification.
2. **Agent Developers**: Demonstrates how to integrate Agent Skills support, including metadata extraction and prompt generation.

### Ecosystem Position

```mermaid
graph TD
    SkillAuthor["Skill Author"]
    SkillDirectory["Skill Directory<br/>containing SKILL.md"]
    
    subgraph "skills-ref Library"
        Validate["validate()<br/>[src/skills_ref/validator.py]"]
        ReadProps["read_properties()<br/>[src/skills_ref/parser.py]"]
        ToPrompt["to_prompt()<br/>[src/skills_ref/prompt.py]"]
    end
    
    ValidationReport["Validation Problems<br/>List[str]"]
    SkillProps["SkillProperties<br/>Object"]
    XMLPrompt["<available_skills><br/>XML Block"]
    
    AgentDeveloper["Agent Developer"]
    AgentSystem["Agent System<br/>Implementation"]
    SystemPrompt["Agent System Prompt<br/>with Skill Metadata"]
    
    SkillAuthor --> SkillDirectory
    SkillDirectory --> Validate
    Validate --> ValidationReport
    ValidationReport --> SkillAuthor
    
    SkillDirectory --> ReadProps
    ReadProps --> SkillProps
    
    SkillDirectory --> ToPrompt
    ToPrompt --> XMLPrompt
    
    AgentDeveloper --> ToPrompt
    XMLPrompt --> SystemPrompt
    SystemPrompt --> AgentSystem
```

**Sources:** [skills-ref/README.md:1-113](), [skills-ref/src/skills_ref/cli.py:9-12]()

## Core Capabilities

The `skills-ref` library exposes three primary functions through both CLI and Python API interfaces:

| Capability | CLI Command | Python Function | Purpose |
|------------|-------------|-----------------|---------|
| **Validation** | `skills-ref validate` | `validate()` | Checks `SKILL.md` conformance to specification |
| **Property Extraction** | `skills-ref read-properties` | `read_properties()` | Extracts metadata from `SKILL.md` frontmatter |
| **Prompt Generation** | `skills-ref to-prompt` | `to_prompt()` | Generates XML blocks for agent system prompts |

Each capability operates on filesystem paths pointing to skill directories containing `SKILL.md` files. The CLI includes a helper `_is_skill_md_file` to resolve paths if a user points directly to the Markdown file instead of the directory [skills-ref/src/skills_ref/cli.py:15-18]().

## Command and Function Flow

### Validation Flow

The `validate` command checks for proper frontmatter, naming conventions, and required fields.

```mermaid
graph LR
    SkillPath["Path to Skill<br/>Directory"]
    
    subgraph "CLI Interface [src/skills_ref/cli.py]"
        ValidateCLI["validate_cmd()"]
    end
    
    subgraph "Python API [src/skills_ref/validator.py]"
        ValidateFunc["validate()"]
    end
    
    subgraph "Processing Logic"
        LoadSKILL["Load SKILL.md"]
        ParseYAML["Parse YAML Frontmatter"]
        CheckSchema["Check Required Fields"]
    end
    
    Problems["List[str]<br/>Validation Problems"]
    Success["Exit Code 0"]
    
    SkillPath --> ValidateCLI
    SkillPath --> ValidateFunc
    
    ValidateCLI --> ValidateFunc
    ValidateFunc --> LoadSKILL
    LoadSKILL --> ParseYAML
    ParseYAML --> CheckSchema
    
    CheckSchema --> Problems
    CheckSchema --> Success
```

**Sources:** [skills-ref/src/skills_ref/cli.py:27-51](), [skills-ref/src/skills_ref/cli.py:15-18]()

### Property Extraction and Prompt Generation Flow

The `read-properties` command parses YAML frontmatter into a JSON object, while `to-prompt` aggregates multiple skills into an XML block for LLM consumption.

```mermaid
graph TD
    SkillPathA["Path(/skill-a)"]
    SkillPathB["Path(/skill-b)"]
    
    subgraph "read-properties [src/skills_ref/parser.py]"
        ReadPropsCLI["read_properties_cmd()"]
        ReadPropsFunc["read_properties()"]
    end
    
    subgraph "to-prompt [src/skills_ref/prompt.py]"
        ToPromptCLI["to_prompt_cmd()"]
        ToPromptFunc["to_prompt()"]
        AvailableSkills["XML String Output"]
    end
    
    SkillPathA --> ReadPropsCLI
    ReadPropsCLI --> ReadPropsFunc
    
    SkillPathA --> ToPromptCLI
    SkillPathB --> ToPromptCLI
    ToPromptCLI --> ToPromptFunc
    ToPromptFunc --> AvailableSkills
    
    subgraph "XML Structure"
        Skill["<skill>"]
        Name["<name>"]
        Desc["<description>"]
        Loc["<location>"]
    end
    
    AvailableSkills --> Skill
    Skill --> Name
    Skill --> Desc
    Skill --> Loc
```

**Sources:** [skills-ref/src/skills_ref/cli.py:53-101](), [skills-ref/src/skills_ref/cli.py:15-18]()

## Module Architecture

### Entry Points and Interfaces

The library is structured using `click` for the CLI and exposes its core logic through `src/skills_ref/`.

```mermaid
graph TD
    User["User"]
    
    subgraph "Entry Points [src/skills_ref/cli.py]"
        CLIEntry["main()"]
        ValidateCmd["validate_cmd()"]
        ReadPropsCmd["read_properties_cmd()"]
        ToPromptCmd["to_prompt_cmd()"]
    end
    
    subgraph "Core Logic"
        ValidateAPI["validate() [validator.py]"]
        ReadPropsAPI["read_properties() [parser.py]"]
        ToPromptAPI["to_prompt() [prompt.py]"]
    end
    
    subgraph "Data Models & Errors"
        SkillProps["SkillProperties"]
        SkillErr["SkillError [errors.py]"]
    end
    
    User --> CLIEntry
    CLIEntry --> ValidateCmd
    CLIEntry --> ReadPropsCmd
    CLIEntry --> ToPromptCmd
    
    ValidateCmd --> ValidateAPI
    ReadPropsCmd --> ReadPropsAPI
    ToPromptCmd --> ToPromptAPI
    
    ValidateAPI --> SkillErr
    ReadPropsAPI --> SkillProps
    ToPromptAPI --> ReadPropsAPI
```

**Sources:** [skills-ref/src/skills_ref/cli.py:20-101](), [skills-ref/src/skills_ref/cli.py:9-12]()

## Usage Patterns

### CLI Usage Pattern

The CLI provides direct command-line access to all three capabilities, outputting results to `stdout` or errors to `stderr` [skills-ref/src/skills_ref/cli.py:45-48]():

```bash
# Validation: exits with 0 on success, or prints errors on failure
skills-ref validate path/to/skill

# Property extraction: outputs JSON to stdout
skills-ref read-properties path/to/skill

# Prompt generation: outputs XML to stdout
skills-ref to-prompt path/to/skill-a path/to/skill-b
```

**Sources:** [skills-ref/README.md:58-67]()

### Python API Usage Pattern

The Python API allows developers to integrate skill parsing directly into their agentic workflows:

```python
from pathlib import Path
from skills_ref import validate, read_properties, to_prompt

# Validation returns list of problem strings
problems = validate(Path("my-skill"))

# Property extraction returns a SkillProperties object
props = read_properties(Path("my-skill"))

# Prompt generation returns XML string
prompt = to_prompt([Path("skill-a"), Path("skill-b")])
```

**Sources:** [skills-ref/README.md:71-87]()

## Integration with Agent Systems

The `to-prompt` command generates the suggested `<available_skills>` XML block for an agent's system prompt [skills-ref/README.md:91]().

```xml
<available_skills>
<skill>
<name>
my-skill
</name>
<description>
What this skill does and when to use it
</description>
<location>
/path/to/my-skill/SKILL.md
</location>
</skill>
</available_skills>
```

The `<location>` element is critical as it tells the agent where to find the full instructions (the "Activation" phase of progressive disclosure) [skills-ref/README.md:109]().

**Sources:** [skills-ref/README.md:93-107]()

## Design Philosophy

The `skills-ref` library embodies several key design principles:

1. **Demonstration Focus**: Explicitly not production-ready; serves as an educational reference [skills-ref/README.md:5-6]().
2. **Standardization**: Implements the Agent Skills specification to ensure interoperability.
3. **Path-Based Resolution**: Handles both directory paths and direct file paths to `SKILL.md` [skills-ref/src/skills_ref/cli.py:15-18]().
4. **Error Handling**: Uses a custom `SkillError` to provide clear feedback during parsing or prompt generation [skills-ref/src/skills_ref/cli.py:71-73]().

## Installation Overview

The library supports multiple installation methods across platforms, primarily focusing on `pip` and `uv` [skills-ref/README.md:8-52]().

For complete installation procedures, see [Installation and Setup](#5.1).

## License

The `skills-ref` library is released under the Apache License 2.0 [skills-ref/README.md:111-113]().

For detailed licensing information, see [Licensing](#5.6).

---

