<!-- source: DeepWiki mcp.deepwiki.com · repo agentskills/agentskills · page 3 Integration Guide · fetched 2026-11-19 -->

# Integration Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/client-implementation/adding-skills-support.mdx](docs/client-implementation/adding-skills-support.mdx)
- [docs/clients.mdx](docs/clients.mdx)
- [docs/docs.json](docs/docs.json)
- [docs/skill-creation/best-practices.mdx](docs/skill-creation/best-practices.mdx)
- [docs/skill-creation/evaluating-skills.mdx](docs/skill-creation/evaluating-skills.mdx)
- [docs/skill-creation/optimizing-descriptions.mdx](docs/skill-creation/optimizing-descriptions.mdx)
- [docs/skill-creation/quickstart.mdx](docs/skill-creation/quickstart.mdx)
- [docs/skill-creation/using-scripts.mdx](docs/skill-creation/using-scripts.mdx)
- [docs/snippets/ClientShowcase.jsx](docs/snippets/ClientShowcase.jsx)
- [docs/specification.mdx](docs/specification.mdx)

</details>



This document provides an overview of integrating Agent Skills support into AI agent systems. It explains the core concepts, integration approaches, and lifecycle phases required to make an agent compatible with the Agent Skills format.

For detailed specifications of the `SKILL.md` format itself, see [SKILL.md Specification](#2.2). For information about the progressive disclosure mechanism, see [Progressive Disclosure Model](#2.3). For practical validation and tooling, see [skills-ref Reference Library](#5).

## Purpose and Scope

Integration enables AI agents to discover, load, and execute skills from the Agent Skills format. This document covers:

- The two primary integration approaches (filesystem-based and tool-based) [docs/client-implementation/adding-skills-support.mdx:9-14]()
- The three-phase integration lifecycle (discovery, activation, execution) [docs/client-implementation/adding-skills-support.mdx:20-31]()
- How skill metadata flows into agent system prompts [docs/client-implementation/adding-skills-support.mdx:116-120]()
- Reference implementation utilities available in `skills-ref` [docs/specification.mdx:239-245]()

Detailed implementation requirements for each approach are covered in child pages: [Integration Requirements](#3.1), [Filesystem-Based Integration](#3.2), [Tool-Based Integration](#3.3), and [System Prompt Injection](#3.4).

---

## Integration Architecture Overview

```mermaid
graph TB
    subgraph "Agent_System"
        AGENT["Agent_Runtime"]
        SYS_PROMPT["System_Prompt<br/>with_available_skills"]
        CONTEXT["Context_Window"]
    end
    
    subgraph "Skill_Discovery_Phase"
        SCAN["Directory_Scanner"]
        YAML_PARSE["YAML_Frontmatter_Parser"]
        META_CACHE["Metadata_Cache<br/>{name,_description,_path}"]
    end
    
    subgraph "Skill_Files_on_Disk"
        SKILL_DIR["skill-name/"]
        SKILL_MD["SKILL.md<br/>frontmatter_+_body"]
        SCRIPTS["scripts/"]
        REFS["references/"]
        ASSETS["assets/"]
    end
    
    subgraph "Integration_Approach"
        FS_ACCESS["Filesystem_Access<br/>(cat,_ls_commands)"]
        TOOL_IMPL["Tool_Implementation<br/>(custom_tools)"]
    end
    
    SKILL_DIR --> SKILL_MD
    SKILL_DIR --> SCRIPTS
    SKILL_DIR --> REFS
    SKILL_DIR --> ASSETS
    
    SCAN --> SKILL_MD
    YAML_PARSE --> META_CACHE
    SKILL_MD --> YAML_PARSE
    
    META_CACHE --> SYS_PROMPT
    SYS_PROMPT --> AGENT
    AGENT --> CONTEXT
    
    AGENT --> FS_ACCESS
    AGENT --> TOOL_IMPL
    
    FS_ACCESS --> SKILL_MD
    TOOL_IMPL --> SKILL_MD
    
    FS_ACCESS --> SCRIPTS
    FS_ACCESS --> REFS
    FS_ACCESS --> ASSETS
    
    TOOL_IMPL --> SCRIPTS
    TOOL_IMPL --> REFS
    TOOL_IMPL --> ASSETS
```

**Integration Architecture: Skills-Compatible Agent System**

The architecture separates skill storage (filesystem), metadata extraction (discovery phase), and skill access (integration approach). The agent system maintains a lightweight metadata cache and injects it into the system prompt, enabling the model to identify relevant skills without loading full instructions.

Sources: [docs/client-implementation/adding-skills-support.mdx:7-31](), [docs/specification.mdx:6-17]()

---

## Integration Approaches

Agent Skills supports two primary integration approaches, determined by the agent's execution environment and capabilities.

| Approach | Environment | Access Method | Complexity | Capabilities |
|----------|-------------|---------------|------------|--------------|
| **Filesystem-based** | Computer environment with bash/unix | Shell commands (`cat`, `ls`, etc.) | Low | Full skill capabilities including script execution |
| **Tool-based** | No dedicated computer environment | Custom tools implemented by agent | Medium | Limited by tool implementation |

### Filesystem-Based Integration

Filesystem-based agents operate within a computer environment where the model can issue shell commands directly. Skills are accessed through standard filesystem operations.

**Characteristics:**
- Skills activated via `cat /path/to/skill/SKILL.md` [docs/client-implementation/adding-skills-support.mdx:12]()
- Scripts executed via direct shell invocation (e.g., `python scripts/extract.py`) [docs/specification.mdx:231-233]()
- Resources accessed through relative paths from skill root [docs/specification.mdx:226-235]()
- Requires agent to have shell command execution capability [docs/client-implementation/adding-skills-support.mdx:127]()

Detailed implementation guidance: [Filesystem-Based Integration](#3.2)

### Tool-Based Integration

Tool-based agents lack direct filesystem access and must implement custom tools that abstract skill operations.

**Characteristics:**
- Agent implements tools like `read_skill`, `execute_skill_script`, `get_skill_resource` [docs/client-implementation/adding-skills-support.mdx:12]()
- Tool signatures and behavior defined by implementer [docs/client-implementation/adding-skills-support.mdx:12]()
- Works in sandboxed or cloud-hosted environments [docs/client-implementation/adding-skills-support.mdx:93-102]()
- Requires explicit tool design and implementation [docs/client-implementation/adding-skills-support.mdx:12]()

Detailed implementation guidance: [Tool-Based Integration](#3.3)

Sources: [docs/client-implementation/adding-skills-support.mdx:9-16](), [docs/specification.mdx:226-235]()

---

## Integration Lifecycle

```mermaid
sequenceDiagram
    participant Agent as "Agent_Runtime"
    participant Scanner as "Skill_Scanner"
    participant FS as "Filesystem<br/>(skill_directories)"
    participant Parser as "YAML_Parser"
    participant Prompt as "System_Prompt"
    participant Model as "LLM"
    
    Note over Agent,Model: Phase 1: Discovery (Startup)
    Agent->>Scanner: scan_skill_directories(["/path/to/skills"])
    Scanner->>FS: list directories
    FS-->>Scanner: ["pdf-processing/", "data-analysis/", ...]
    
    loop For each skill directory
        Scanner->>FS: read "SKILL.md"
        FS-->>Scanner: file contents
        Scanner->>Parser: extract frontmatter
        Parser-->>Scanner: {name, description}
    end
    
    Scanner-->>Agent: skill_metadata[]
    
    Note over Agent,Model: Phase 2: Load Metadata
    Agent->>Prompt: inject available_skills XML
    Prompt-->>Agent: updated system prompt
    
    Note over Agent,Model: Phase 3: Match Task to Skill
    Model->>Agent: "I need to extract data from a PDF"
    Agent->>Model: context includes skill descriptions
    Model->>Model: identify "pdf-processing" skill
    
    Note over Agent,Model: Phase 4: Activate Skill
    Model->>Agent: cat /path/to/pdf-processing/SKILL.md
    Agent->>FS: read full SKILL.md
    FS-->>Agent: complete file (frontmatter + body)
    Agent-->>Model: skill instructions in context
    
    Note over Agent,Model: Phase 5: Execute Resources
    Model->>Agent: python scripts/extract_pdf.py input.pdf
    Agent->>FS: execute script
    FS-->>Agent: script output
    Agent-->>Model: execution results
```

**Integration Lifecycle: Phases from Discovery to Execution**

The lifecycle follows the progressive disclosure pattern: minimal metadata at startup, full instructions on activation, and resources on demand. Each phase minimizes context usage while maximizing capability.

Sources: [docs/client-implementation/adding-skills-support.mdx:20-31](), [docs/specification.mdx:214-223]()

---

## Core Integration Requirements

```mermaid
graph LR
    subgraph "Required_Capabilities"
        DIR_SCAN["Directory_Scanning<br/>Find_SKILL.md_files"]
        YAML_PARSE["YAML_Parsing<br/>Extract_name_+_description"]
        PROMPT_INJ["Prompt_Injection<br/>available_skills_block"]
    end
    
    subgraph "Optional_Capabilities"
        VALIDATE["Validation<br/>skills-ref_validate"]
        PROPS_READ["Property_Reading<br/>skills-ref_read-properties"]
    end
    
    subgraph "Skill_Access_Layer"
        FS_OPS["Filesystem_Operations"]
        TOOL_IMPL["Tool_Implementation"]
    end
    
    DIR_SCAN --> YAML_PARSE
    YAML_PARSE --> PROMPT_INJ
    
    VALIDATE -.->|"optional_helper"| DIR_SCAN
    PROPS_READ -.->|"optional_helper"| YAML_PARSE
    
    PROMPT_INJ --> FS_OPS
    PROMPT_INJ --> TOOL_IMPL
```

**Core vs Optional Integration Capabilities**

A minimally compliant agent must implement directory scanning, YAML parsing, and prompt injection. The `skills-ref` library provides optional utilities but is not required for integration.

### Minimum Required Implementation

1. **Skill Discovery**: Scan configured directories (e.g., `.agents/skills/`) for folders containing `SKILL.md` files [docs/client-implementation/adding-skills-support.mdx:45-54, 62-73]().
2. **Metadata Extraction**: Parse YAML frontmatter from each `SKILL.md` to extract `name` and `description` fields [docs/client-implementation/adding-skills-support.mdx:103-114]().
3. **System Prompt Injection**: Format skill metadata into system prompt (typically as XML `<available_skills>` blocks) [docs/client-implementation/adding-skills-support.mdx:116-120]().
4. **Skill Activation**: Provide mechanism for model to read full `SKILL.md` contents [docs/client-implementation/adding-skills-support.mdx:25]().
5. **Resource Access**: Enable model to access `scripts/`, `references/`, and `assets/` directories [docs/specification.mdx:187-213]().

Detailed requirements specification: [Integration Requirements](#3.1)

### Optional Reference Utilities

The `skills-ref` library provides optional utilities:

| Utility | Purpose | Usage |
|---------|---------|-------|
| `skills-ref validate` | Validate `SKILL.md` format | Development-time checking [docs/specification.mdx:242]() |
| `skills-ref read-properties` | Extract metadata as JSON | Programmatic metadata access [docs/specification.mdx:242]() |

See [skills-ref Reference Library](#5) for complete documentation of these utilities.

Sources: [docs/client-implementation/adding-skills-support.mdx:20-31](), [docs/specification.mdx:239-245]()

---

## SKILL.md File Structure Integration

```mermaid
graph TD
    subgraph "SKILL.md_File"
        FILE["skill-name/SKILL.md"]
        
        subgraph "YAML_Frontmatter"
            NAME["name:_skill-name"]
            DESC["description:_When_to_use..."]
            LICENSE["license:_Apache-2.0"]
            COMPAT["compatibility:_Requirements"]
            META["metadata:_{author,_version}"]
            TOOLS["allowed-tools:_Bash_Read"]
        end
        
        subgraph "Markdown_Body"
            INSTRUCTIONS["#_Instructions<br/>##_When_to_use<br/>##_How_to..."]
        end
    end
    
    subgraph "Discovery_Phase_Extraction"
        PARSE_NAME["Extract:_name"]
        PARSE_DESC["Extract:_description"]
        IGNORE_REST["Ignore:_other_frontmatter"]
        SKIP_BODY["Skip:_markdown_body"]
    end
    
    subgraph "System_Prompt_Format"
        XML_SKILL["skill<br/>name.../name<br/>description.../description<br/>location.../location<br/>/skill"]
    end
    
    FILE --> NAME
    FILE --> DESC
    FILE --> LICENSE
    FILE --> COMPAT
    FILE --> META
    FILE --> TOOLS
    FILE --> INSTRUCTIONS
    
    NAME --> PARSE_NAME
    DESC --> PARSE_DESC
    LICENSE --> IGNORE_REST
    COMPAT --> IGNORE_REST
    META --> IGNORE_REST
    TOOLS --> IGNORE_REST
    INSTRUCTIONS --> SKIP_BODY
    
    PARSE_NAME --> XML_SKILL
    PARSE_DESC --> XML_SKILL
```

**SKILL.md Parsing for Discovery Phase**

During discovery, only `name` and `description` fields are extracted from YAML frontmatter. All other frontmatter fields and the entire markdown body are ignored to minimize initial context usage. The extracted metadata is formatted into the system prompt.

### Frontmatter Field Constraints

| Field | Required | Discovery Phase | Constraints |
|-------|----------|----------------|-------------|
| `name` | Yes | **Extracted** | 1-64 chars, lowercase alphanumeric + hyphens [docs/specification.mdx:27, 58-65]() |
| `description` | Yes | **Extracted** | 1-1024 chars, explains when to use skill [docs/specification.mdx:28, 91-97]() |
| `license` | No | Ignored | License identifier or file reference [docs/specification.mdx:29, 110-115]() |
| `compatibility` | No | Ignored | Max 500 chars, environment requirements [docs/specification.mdx:30, 123-129]() |
| `metadata` | No | Ignored | Arbitrary key-value mapping [docs/specification.mdx:31, 147-152]() |
| `allowed-tools` | No | Ignored | Space-delimited tool list (experimental) [docs/specification.mdx:32, 163-168]() |

The markdown body containing skill instructions is loaded only during the activation phase, not during discovery [docs/client-implementation/adding-skills-support.mdx:25]().

Sources: [docs/specification.mdx:21-32](), [docs/client-implementation/adding-skills-support.mdx:103-114]()

---

## Progressive Disclosure Integration Pattern

The integration follows a state machine where each phase loads progressively more content. Discovery loads minimal metadata (~100 tokens per skill), activation loads full instructions (<5000 tokens), and execution accesses resources on demand.

### Context Usage by Phase

| Tier | What's loaded | When | Token cost |
|------|--------------|------|------------|
| 1. Catalog | Name + description | Session start | ~50-100 tokens per skill [docs/client-implementation/adding-skills-support.mdx:24]() |
| 2. Instructions | Full `SKILL.md` body | When skill is activated | <5000 tokens (recommended) [docs/client-implementation/adding-skills-support.mdx:25]() |
| 3. Resources | Scripts, references, assets | When instructions reference them | Varies [docs/client-implementation/adding-skills-support.mdx:26]() |

This phased approach allows agents to maintain awareness of dozens or hundreds of skills without overwhelming the context window, loading full details only when relevant.

Sources: [docs/client-implementation/adding-skills-support.mdx:20-31](), [docs/specification.mdx:214-223]()

---

## Security Considerations

Script execution and resource access introduce security risks that integrations must address.

**Trust Considerations**: Project-level skills come from the repository being worked on, which may be untrusted. Consider gating project-level skill loading on a trust check to prevent untrusted repositories from silently injecting instructions [docs/client-implementation/adding-skills-support.mdx:89-92]().

**Scanning Bounds**: Set reasonable bounds (e.g., max depth of 4-6 levels, max 2000 directories) to prevent runaway scanning in large directory trees [docs/client-implementation/adding-skills-support.mdx:79]().

Sources: [docs/client-implementation/adding-skills-support.mdx:75-92]()

---

## Integration Checklist

Use this checklist to verify integration completeness:

**Discovery Phase:**
- [ ] Scan configured directories (Project, User, Global) for `SKILL.md` files [docs/client-implementation/adding-skills-support.mdx:38-54]()
- [ ] Parse YAML frontmatter from each file [docs/client-implementation/adding-skills-support.mdx:103-114]()
- [ ] Handle name collisions (Project-level overrides User-level) [docs/client-implementation/adding-skills-support.mdx:81-88]()

**System Prompt Phase:**
- [ ] Format metadata into `<available_skills>` XML [docs/client-implementation/adding-skills-support.mdx:116-120]()
- [ ] Inject XML block into system prompt [docs/client-implementation/adding-skills-support.mdx:12]()

**Activation Phase:**
- [ ] Provide mechanism to read full `SKILL.md` contents [docs/client-implementation/adding-skills-support.mdx:25]()
- [ ] Load complete markdown body into context [docs/client-implementation/adding-skills-support.mdx:25]()

**Execution Phase:**
- [ ] Enable access to `scripts/`, `references/`, and `assets/` directories [docs/specification.mdx:187-213]()
- [ ] Support relative path references from skill root [docs/specification.mdx:226-235]()

Sources: [docs/client-implementation/adding-skills-support.mdx:1-114](), [docs/specification.mdx:187-237]()

---

