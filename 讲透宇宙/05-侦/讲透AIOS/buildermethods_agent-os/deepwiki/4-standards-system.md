<!-- source: DeepWiki mcp.deepwiki.com · repo buildermethods/agent-os · page 4 Standards System · fetched 2026-11-16 -->

# Standards System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [commands/agent-os/discover-standards.md](commands/agent-os/discover-standards.md)
- [commands/agent-os/index-standards.md](commands/agent-os/index-standards.md)
- [commands/agent-os/inject-standards.md](commands/agent-os/inject-standards.md)
- [commands/agent-os/plan-product.md](commands/agent-os/plan-product.md)
- [commands/agent-os/shape-spec.md](commands/agent-os/shape-spec.md)

</details>



## Purpose and Scope

The Standards System is the core of Agent OS v3.0, providing a comprehensive workflow for discovering, cataloging, and injecting project-specific patterns and conventions into AI development contexts. This system enables teams to extract tribal knowledge from codebases, maintain it as documented standards, and intelligently inject those standards where needed—whether in conversations, Plan Mode sessions, Claude Skills, or custom prompts.

The Standards System consists of three primary commands that work together:
- `/discover-standards` — Extract patterns from codebases and document them
- `/index-standards` — Catalog standards with descriptions for intelligent matching
- `/inject-standards` — Context-aware injection into any AI tool or prompt

For information on using standards during feature planning, see [Shaping Specifications](#5.2). For details on the profile inheritance system that organizes standards, see [Profile System and Inheritance](#2.4).

---

## Standards Overview

### What Are Standards

Standards are concise markdown documents that capture project-specific patterns, conventions, and tribal knowledge. They are stored in `.agent-os/standards/` and organized by domain (e.g., `api/`, `database/`, `frontend/`). Each standard documents a single pattern or convention with minimal words—designed to be scannable by AI agents without bloating context windows.

Example standards structure:
```
.agent-os/standards/
├── index.yml                    # Catalog with descriptions for matching
├── api/
│   ├── response-format.md       # API response envelope structure
│   ├── error-handling.md        # Error codes and exception patterns
│   └── authentication.md        # Auth middleware patterns
├── database/
│   ├── migrations.md            # Migration naming and structure
│   └── queries.md               # Query optimization patterns
└── frontend/
    ├── components.md            # React component conventions
    └── state-management.md      # Redux/state patterns
```

Standards differ from traditional documentation because they:
- **Lead with rules** — State what to do first, explain why second
- **Use code examples** — Show, don't tell
- **Stay concise** — Every word costs tokens in AI context
- **Focus on the non-obvious** — Document tribal knowledge, not framework defaults

**Sources:** [commands/agent-os/discover-standards.md:166-197](), [CHANGELOG.md:6-42]()

### The Standards Workflow

The three core commands form a continuous workflow:

```mermaid
graph LR
    subgraph "Discovery Phase"
        Codebase["Existing Codebase"]
        Discover["/discover-standards"]
        Standards["standards/*.md files"]
    end
    
    subgraph "Cataloging Phase"
        Index["/index-standards"]
        IndexYML["standards/index.yml"]
    end
    
    subgraph "Injection Phase"
        Inject["/inject-standards"]
        Context["AI Context<br/>Conversation, Plan, Skill"]
    end
    
    Codebase --> Discover
    Discover --> Standards
    Standards --> Index
    Index --> IndexYML
    IndexYML --> Inject
    Standards --> Inject
    Inject --> Context
    
    style Discover fill:#d4edda
    style Index fill:#fff3cd
    style Inject fill:#cce5ff
```

**Key workflow characteristics:**
- **Iterative** — Discover new patterns as the codebase evolves
- **Self-documenting** — Standards become the source of truth for project conventions
- **Context-aware** — Injection adapts to whether you're in conversation, planning, or building skills
- **Tool-agnostic** — Works with Claude Code, Cursor, or any AI coding tool

**Sources:** [CHANGELOG.md:24-27](), [commands/agent-os/discover-standards.md:1-4]()

### Standards vs. Documentation

| Aspect | Standards | Traditional Documentation |
|--------|-----------|---------------------------|
| **Audience** | AI agents (optimized for context windows) | Human developers |
| **Length** | Minimal—typically under 50 lines | Comprehensive—pages of detail |
| **Format** | Rules + code examples | Explanations + tutorials |
| **Scope** | Single pattern or convention | Complete feature or system |
| **Update frequency** | Continuous as patterns evolve | Periodic with major changes |
| **Discovery method** | AI-assisted pattern analysis | Manual writing |

**Sources:** [commands/agent-os/discover-standards.md:166-197]()

---

## Profile System

### Profile Structure

A profile is a directory containing a complete configuration for a project type. The default profile structure is:

```
profiles/default/
├── profile-config.yml (optional, used for custom profiles)
├── standards/
│   ├── tech-stack.md
│   ├── best-practices.md
│   └── code-style/
│       ├── css-style.md
│       ├── html-style.md
│       └── javascript-style.md
├── roles/
│   ├── implementers.yml
│   └── verifiers.yml
├── workflows/
│   ├── planning/
│   ├── specification/
│   └── implementation/
├── commands/
│   ├── single-agent/
│   └── multi-agent/
└── agents/
    ├── spec-writer.md
    ├── implementer-template.md
    └── verifier-template.md
```

**Sources:** [CHANGELOG.md:143-160]()

### Profile Configuration File

Custom profiles use `profile-config.yml` to define inheritance and exclusions:

```yaml
inherits_from: default
exclude_inherited_files:
  - standards/tech-stack.md
  - workflows/planning/*
  - agents/spec-writer.md
```

| Configuration Key | Type | Purpose |
|------------------|------|---------|
| `inherits_from` | string | Parent profile to inherit from (typically "default") |
| `exclude_inherited_files` | array | File patterns to exclude from parent profile |

**Sources:** [common-functions.sh:536-547]()

### Profile Inheritance Mechanism

```mermaid
graph TB
    subgraph "Profile Chain"
        CustomProfile["profiles/rails/<br/>profile-config.yml"]
        DefaultProfile["profiles/default/<br/>no profile-config.yml"]
    end
    
    subgraph "get_profile_file() Resolution"
        CheckCustom["Check profiles/rails/standards/tech-stack.md"]
        CustomExists{"File exists?"}
        CheckConfig["Load profiles/rails/profile-config.yml"]
        ParseInherits["Parse inherits_from: default"]
        CheckExcluded["Check exclude_inherited_files"]
        IsExcluded{"Pattern matches?"}
        CheckDefault["Check profiles/default/standards/tech-stack.md"]
        DefaultExists{"File exists?"}
        ReturnPath["Return file path"]
        ReturnEmpty["Return empty"]
    end
    
    subgraph "Exclusion Checking"
        ExclusionPatterns["Exclusion patterns:<br/>- standards/tech-stack.md<br/>- workflows/planning/*"]
        MatchPattern["match_pattern() function"]
    end
    
    CustomProfile --> CheckCustom
    CheckCustom --> CustomExists
    CustomExists -->|Yes| ReturnPath
    CustomExists -->|No| CheckConfig
    CheckConfig --> ParseInherits
    ParseInherits --> CheckExcluded
    CheckExcluded --> IsExcluded
    ExclusionPatterns --> MatchPattern
    MatchPattern --> IsExcluded
    IsExcluded -->|Yes| ReturnEmpty
    IsExcluded -->|No| CheckDefault
    CheckDefault --> DefaultExists
    DefaultExists -->|Yes| ReturnPath
    DefaultExists -->|No| ReturnEmpty
    DefaultProfile --> CheckDefault
```

**Sources:** [common-functions.sh:508-565]()

The `get_profile_file()` function implements inheritance resolution:

1. **Check current profile**: Look for the requested file in the current profile directory
2. **Load profile config**: If file not found, load `profile-config.yml` to determine parent profile
3. **Check exclusions**: Verify the file path doesn't match any `exclude_inherited_files` patterns using `match_pattern()`
4. **Recurse to parent**: If not excluded, repeat the process for the parent profile
5. **Circular detection**: Track visited profiles to prevent infinite loops

**Sources:** [common-functions.sh:508-565]()

### Exclusion Pattern Matching

The `match_pattern()` function supports wildcard patterns in exclusion lists:

- `standards/tech-stack.md` - Exact file match
- `workflows/planning/*` - All files in directory (single level)
- `agents/**` - All files in directory tree (recursive)

**Sources:** [common-functions.sh:664-677]()

---

## Creating Custom Profiles

### Profile Creation Process

Custom profiles are created in the base installation's `profiles/` directory. The typical workflow:

1. **Create profile directory**: `~/agent-os/profiles/my-profile/`
2. **Create profile config**: `~/agent-os/profiles/my-profile/profile-config.yml`
3. **Override specific files**: Copy and modify only the files you want to customize
4. **Inherit the rest**: All other files are inherited from the default profile

### Profile Configuration Example

```yaml
inherits_from: default
exclude_inherited_files:
  - standards/tech-stack.md
  - workflows/planning/tech-stack-definition
```

This configuration:
- Inherits all files from the `default` profile
- Excludes the default `tech-stack.md` (to provide a custom one)
- Excludes the tech-stack-definition workflow (project-specific requirements differ)

**Sources:** [common-functions.sh:536-547](), [CHANGELOG.md:149-160]()

### Profile File Collection

```mermaid
graph TB
    subgraph "get_profile_files() Process"
        Input["Input: profile='rails', subdir='standards'"]
        CollectExclusions["Collect exclusion patterns<br/>from entire inheritance chain"]
        BuildProfileList["Build profile list:<br/>rails → default"]
        
        subgraph "Process Each Profile"
            FindFiles["find profiles/PROFILE/standards -type f"]
            CheckExcluded["Check against all exclusion patterns"]
            CheckDuplicate["Check if already in list"]
            AddToList["Add to output list"]
        end
        
        Output["Sorted unique list of files"]
    end
    
    subgraph "Inheritance Chain Example"
        RailsProfile["profiles/rails/<br/>exclude: standards/tech-stack.md"]
        DefaultProfile["profiles/default/<br/>no exclusions"]
    end
    
    Input --> CollectExclusions
    RailsProfile --> CollectExclusions
    DefaultProfile --> CollectExclusions
    CollectExclusions --> BuildProfileList
    BuildProfileList --> FindFiles
    FindFiles --> CheckExcluded
    CheckExcluded --> CheckDuplicate
    CheckDuplicate --> AddToList
    AddToList --> Output
```

**Sources:** [common-functions.sh:567-662]()

The `get_profile_files()` function collects all files from a profile and its ancestors:

1. **Collect exclusions**: Walk the inheritance chain to gather all `exclude_inherited_files` patterns
2. **Build profile list**: Create ordered list from most specific to most general (e.g., `rails → default`)
3. **Process in order**: For each profile, find all matching files
4. **Apply exclusions**: Skip files matching any exclusion pattern
5. **Deduplicate**: Skip files already added (specific profile overrides parent)
6. **Return sorted list**: Output unique, sorted file list

**Sources:** [common-functions.sh:567-662]()

### Custom Profile Usage

To use a custom profile during project installation:

```bash
~/agent-os/scripts/project-install.sh --profile=rails
```

To set a default profile for all new projects, edit the base installation's `config.yml`:

```yaml
profile: rails
```

**Sources:** [CHANGELOG.md:149-160]()

---

## Workflow Templates

### Workflow Template System

Workflow templates are reusable instruction components stored in the `workflows/` directory. They enable modular composition of agent instructions and can be nested recursively.

Workflows are organized by phase:

```
workflows/
├── planning/
│   ├── gather-requirements.md
│   ├── tech-stack-definition.md
│   └── roadmap-creation.md
├── specification/
│   ├── spec-research.md
│   ├── spec-writing.md
│   └── task-list-creation.md
└── implementation/
    ├── tdd-workflow.md
    ├── task-execution.md
    └── verification.md
```

**Sources:** [CHANGELOG.md:274-277]()

### Workflow Reference Syntax

Workflows are referenced in agent and command templates using double-brace syntax:

```markdown
{{workflows/planning/gather-requirements}}
{{workflows/specification/spec-writing}}
{{workflows/implementation/tdd-workflow}}
```

References can be nested - a workflow can include other workflows.

**Sources:** [common-functions.sh:692-769]()

### Workflow Compilation Process

```mermaid
graph TB
    subgraph "Template with Workflow Reference"
        Template["agent or command template:<br/>{{workflows/implementation/tdd-workflow}}"]
    end
    
    subgraph "process_workflows() Execution"
        ParseWorkflows["grep -o '{{workflows/[^}]*}}'<br/>Extract all workflow references"]
        LoopRefs["Loop through each reference"]
        CheckCircular["Check processed_files list<br/>for circular references"]
        GetFile["get_profile_file(profile, 'workflows/PATH.md')"]
        LoadContent["cat workflow_file"]
        RecursiveCall["process_workflows(content, ...)<br/>Process nested workflows"]
        SafeReplace["perl script replacement<br/>Preserve newlines and special chars"]
    end
    
    subgraph "Workflow File Resolution"
        CheckProfile["Check profiles/PROFILE/workflows/"]
        CheckDefault["Check profiles/default/workflows/"]
        FallbackWarning["Insert warning if not found"]
    end
    
    Template --> ParseWorkflows
    ParseWorkflows --> LoopRefs
    LoopRefs --> CheckCircular
    CheckCircular -->|Not circular| GetFile
    CheckCircular -->|Circular| FallbackWarning
    GetFile --> CheckProfile
    CheckProfile --> CheckDefault
    CheckDefault --> LoadContent
    LoadContent --> RecursiveCall
    RecursiveCall --> SafeReplace
```

**Sources:** [common-functions.sh:692-769]()

The `process_workflows()` function handles recursive workflow expansion:

1. **Extract references**: Use `grep` to find all `{{workflows/...}}` patterns
2. **Iterate references**: Process each workflow reference sequentially
3. **Check circular refs**: Maintain `processed_files` list to detect infinite recursion
4. **Resolve file**: Call `get_profile_file()` to locate workflow considering inheritance
5. **Load content**: Read workflow file contents
6. **Recursive processing**: Call `process_workflows()` on the loaded content to handle nested workflows
7. **Safe replacement**: Use `perl` script to replace reference with content, preserving newlines and special characters

**Sources:** [common-functions.sh:692-769]()

### Workflow Template Best Practices

| Practice | Rationale |
|----------|-----------|
| Keep workflows focused | Single responsibility makes them more reusable |
| Use descriptive names | Path should indicate purpose: `workflows/specification/task-list-creation.md` |
| Avoid circular references | The compilation process will skip circular refs but issue warnings |
| Document inputs/outputs | Workflows should specify what context they expect |
| Test with both modes | Ensure workflows work in single-agent and multi-agent modes |

**Sources:** [CHANGELOG.md:274-277](), [common-functions.sh:709-711]()

### Creating Custom Workflows

To create a custom workflow:

1. **Choose location**: Create file in appropriate phase directory: `workflows/planning/`, `workflows/specification/`, or `workflows/implementation/`
2. **Write instructions**: Use markdown format with clear, step-by-step instructions
3. **Reference standards**: Include `{{standards/...}}` references where needed
4. **Compose workflows**: Reference other workflows using `{{workflows/...}}`
5. **Test compilation**: Run project installation or update to verify compilation

Example workflow structure:

```markdown
# Workflow: Custom Feature Planning

## Prerequisites
- Mission document exists
- Tech stack is defined

## Process

1. Review existing codebase structure
2. {{workflows/planning/gather-requirements}}
3. Document feature scope
4. Create technical approach

## Output
- Feature planning document in specs/[feature-name]/planning/
```

**Sources:** [common-functions.sh:692-769]()

---

## Standards and Profile Configuration Reference

### Configuration Hierarchy

Standards and profile selections follow a three-tier hierarchy:

| Level | Location | Priority | Purpose |
|-------|----------|----------|---------|
| Command-line | Script arguments | Highest | Override for specific installation |
| Project config | `agent-os/config.yml` | Medium | Project-specific settings |
| Base config | `~/agent-os/config.yml` | Lowest | System-wide defaults |

**Sources:** [common-functions.sh:1068-1086]()

### Key Configuration Functions

```mermaid
graph LR
    subgraph "Configuration Loading"
        load_base_config["load_base_config()<br/>Reads ~/agent-os/config.yml"]
        load_project_config["load_project_config()<br/>Reads PROJECT/agent-os/config.yml"]
        validate_config["validate_config()<br/>Checks modes and profile existence"]
    end
    
    subgraph "Profile Resolution"
        get_profile_file["get_profile_file(profile, file, base_dir)<br/>Resolves single file with inheritance"]
        get_profile_files["get_profile_files(profile, base_dir, subdir)<br/>Collects all files with inheritance"]
        match_pattern["match_pattern(path, pattern)<br/>Wildcard matching for exclusions"]
    end
    
    subgraph "Standards Processing"
        get_role_standards["get_role_standards(yaml, role_type, role_id)<br/>Extracts standards list from role YAML"]
        process_standards["process_standards(content, base_dir, profile, patterns)<br/>Resolves and generates @agent-os paths"]
    end
    
    subgraph "Template Compilation"
        process_workflows["process_workflows(content, base_dir, profile, processed)<br/>Recursive workflow expansion"]
        compile_agent["compile_agent(source, dest, base_dir, profile, role_data)<br/>Full compilation pipeline"]
        compile_command["compile_command(source, dest, base_dir, profile)<br/>Command compilation wrapper"]
    end
    
    load_base_config --> validate_config
    load_project_config --> validate_config
    validate_config --> get_profile_file
    get_profile_file --> get_role_standards
    get_role_standards --> process_standards
    process_standards --> compile_agent
    process_workflows --> compile_agent
    compile_agent --> compile_command
```

**Sources:** [common-functions.sh:508-565](), [common-functions.sh:567-662](), [common-functions.sh:664-677](), [common-functions.sh:329-422](), [common-functions.sh:772-804](), [common-functions.sh:692-769](), [common-functions.sh:806-947](), [common-functions.sh:949-957]()

### YAML Parsing Functions

Agent OS includes robust YAML parsing that handles various formatting styles:

| Function | Purpose | Key Features |
|----------|---------|--------------|
| `get_yaml_value()` | Extract simple key-value pairs | Handles quotes, variable spacing, tabs |
| `get_yaml_array()` | Extract array items | Variable indentation, nested arrays |
| `parse_role_yaml()` | Extract role data | Multi-level nesting, field-specific extraction |
| `get_role_standards()` | Extract standards list from role | Flat list format, flexible parsing |

**Sources:** [common-functions.sh:96-138](), [common-functions.sh:140-203](), [common-functions.sh:205-327](), [common-functions.sh:329-422]()

---

