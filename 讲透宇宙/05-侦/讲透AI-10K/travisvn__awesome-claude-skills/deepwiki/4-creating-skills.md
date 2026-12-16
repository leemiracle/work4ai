<!-- source: DeepWiki mcp.deepwiki.com · repo travisvn/awesome-claude-skills · page 4 Creating Skills · fetched 2026-11-19 -->

# Creating Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides comprehensive documentation for creating Claude Skills, covering both interactive and manual creation methods, testing workflows, and development best practices. Skills are specialized folders containing a `SKILL.md` file with YAML frontmatter, optional executable scripts, and supporting resources that teach Claude repeatable task patterns.

For information about the overall skill architecture and execution model, see [Skill Architecture](#3). For documentation on official and community-created skills, see [Official Skills](#5) and [Community Skills](#6).

**Sources:** [README.md:13-27]()

---

## Creation Methods Overview

Claude Skills can be created through two primary methods: interactive creation using the `skill-creator` skill, or manual development by directly constructing the folder structure and files.

```mermaid
flowchart TB
    Start["Identify Repeatable<br/>Task/Workflow"]
    
    Choice{"Creation<br/>Method"}
    
    Interactive["Interactive Method<br/>(skill-creator)"]
    Manual["Manual Method<br/>(Direct construction)"]
    
    SkillCreatorSkill["skill-creator skill<br/>from anthropics/skills"]
    QA["Interactive Q&A<br/>Session"]
    GenerateStructure["Generated SKILL.md<br/>+ folder structure"]
    
    CreateFolder["Create folder:<br/>skill-name/"]
    WriteSKILL["Write SKILL.md<br/>with frontmatter"]
    AddScripts["Add scripts/<br/>directory (optional)"]
    AddResources["Add resources/<br/>directory (optional)"]
    
    LocalInstall["Install Locally<br/>(Claude Code/Desktop)"]
    Test["Test with<br/>Real Tasks"]
    Iterate["Refine & Iterate"]
    
    Ready["Skill Ready<br/>for Distribution"]
    
    Start --> Choice
    
    Choice -->|"Q&A Based"| Interactive
    Choice -->|"Full Control"| Manual
    
    Interactive --> SkillCreatorSkill
    SkillCreatorSkill --> QA
    QA --> GenerateStructure
    
    Manual --> CreateFolder
    CreateFolder --> WriteSKILL
    WriteSKILL --> AddScripts
    AddScripts --> AddResources
    
    GenerateStructure --> LocalInstall
    AddResources --> LocalInstall
    
    LocalInstall --> Test
    Test --> Iterate
    Iterate --> Test
    Test --> Ready
```

**Sources:** [README.md:88-90](), [README.md:44-46]()

---

## Interactive Creation with skill-creator

The `skill-creator` skill from the official `anthropics/skills` repository provides guided skill creation through a question-and-answer workflow. This method is recommended for users who want to quickly prototype skills without manually constructing file structures.

For details, see [Interactive Creation with skill-creator](#4.1).

### Workflow

1. **Enable skill-creator**: Install from the official skills repository [README.md:90]().
2. **Initiate Creation**: Ask Claude: `"Use the skill-creator to help me build a skill for [your task]"`.
3. **Answer Questions**: Claude asks about workflow, inputs, outputs, and success criteria.
4. **Review Generated Structure**: Claude generates complete `SKILL.md` with frontmatter and instructions.

**Diagram: skill-creator Interaction Flow**

```mermaid
sequenceDiagram
    participant User
    participant Claude
    participant SkillCreator as "skill-creator<br/>(SKILL.md)"
    participant Generated as "Generated Files"
    
    User->>Claude: "Use skill-creator to build<br/>skill for [task]"
    Claude->>SkillCreator: Load skill instructions<br/>from SKILL.md
    SkillCreator->>Claude: Provide Q&A template<br/>and guidelines
    
    loop Interactive Questions
        Claude->>User: "What does this skill do?"
        User->>Claude: Answer
        Claude->>SkillCreator: Validate response
        SkillCreator->>Claude: Next question
    end
    
    Claude->>Generated: Generate SKILL.md<br/>with frontmatter
    Generated->>Claude: skill-name/SKILL.md
    Claude->>User: Present generated skill<br/>structure for review
```

**Sources:** [README.md:88-90]()

---

## Manual Skill Development

Manual creation provides complete control over skill structure and is preferred for complex skills requiring custom scripts, specific formatting, or integration with existing codebases.

For details, see [Manual Skill Development](#4.2).

### Folder Structure Specification

Every skill follows a consistent directory layout:

```
skill-name/
├── SKILL.md          # Required: Frontmatter + instructions
├── scripts/          # Optional: Executable code
└── resources/        # Optional: Supporting files
```

**File Structure Mapping to Code Entities**

```mermaid
graph TB
    subgraph "Skill Directory: skill-name/"
        SKILLMD["SKILL.md<br/>(Required File)"]
        ScriptsDir["scripts/<br/>(Optional Directory)"]
        ResourcesDir["resources/<br/>(Optional Directory)"]
    end
    
    subgraph "SKILL.md Components"
        Frontmatter["YAML Frontmatter<br/>---<br/>name: string<br/>description: string<br/>---"]
        Instructions["Markdown Instructions<br/># Heading<br/>## Usage<br/>## Examples"]
    end
    
    subgraph "scripts/ Contents"
        PythonScript["helper.py<br/>(Python executable)"]
        JSScript["processor.js<br/>(JavaScript executable)"]
    end
    
    SKILLMD --> Frontmatter
    SKILLMD --> Instructions
    
    ScriptsDir --> PythonScript
    ScriptsDir --> JSScript
    
    Instructions -.references.-> PythonScript
```

**Sources:** [README.md:15-17](), [README.md:21-25]()

---

## Testing and Validation Workflow

Testing ensures skills function correctly before distribution. The workflow involves local installation, real-world testing, and iterative refinement.

For details, see [Testing and Iteration](#4.3).

### Local Installation Methods

**Claude Code CLI:**
```bash
/plugin add /absolute/path/to/skill-name
```
[README.md:44-46]()

**Claude Desktop:**
1. Navigate to Settings > Capabilities [README.md:33]().
2. Enable Skills toggle [README.md:34]().
3. Upload skill folder [README.md:35]().

---

## Skill Development Best Practices

Production-ready skills follow consistent patterns that optimize discovery, execution, and maintenance.

For details, see [Skill Development Best Practices](#4.4).

### Description Guidelines

The `description` field in YAML frontmatter determines when Claude loads your skill. Optimize for relevance matching:

**✅ Effective Descriptions:**
```yaml
description: Extract text and tables from PDF files, merge/split documents, and handle PDF forms
```

**Guidelines:**
- State concrete capabilities: "Extract", "Create", "Analyze".
- Target 30-50 tokens for balance between specificity and brevity [README.md:23]().

**Sources:** [README.md:21-27](), [README.md:65-68]()

---

