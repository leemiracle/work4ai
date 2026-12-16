<!-- source: DeepWiki mcp.deepwiki.com · repo Orchestra-Research/AI-Research-SKILLs · extra page Skill Structure Requirements · fetched 2026-11-19 -->

# Skill Structure Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/check-inventory.yml](.github/workflows/check-inventory.yml)
- [.github/workflows/sync-skills.yml](.github/workflows/sync-skills.yml)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [WELCOME.md](WELCOME.md)
- [demos/README.md](demos/README.md)
- [docs/ROADMAP.md](docs/ROADMAP.md)
- [docs/SKILL_CREATION_GUIDE.md](docs/SKILL_CREATION_GUIDE.md)
- [docs/SKILL_TEMPLATE.md](docs/SKILL_TEMPLATE.md)
- [docs/npm-package-plan.md](docs/npm-package-plan.md)
- [scripts/check-inventory.sh](scripts/check-inventory.sh)

</details>



This document defines the mandatory directory structure, file organization, and layout requirements for AI research skills. These requirements ensure skills are properly formatted for consumption by AI agents, maintain consistent quality, and follow the progressive disclosure pattern that optimizes context window usage.

For content quality requirements (conciseness, workflows, feedback loops), see [Quality Standards](#6.2.3). For YAML frontmatter field specifications, see [YAML Frontmatter Specification](#6.2.4).

---

## Mandatory Directory Structure

Every skill must follow this base directory structure:

```
skill-name/
├── SKILL.md                    # Required: Main guidance file
├── references/                 # Optional: Detailed documentation
│   ├── README.md
│   ├── api.md
│   └── ...
├── scripts/                    # Optional: Helper scripts
├── templates/                  # Optional: Code templates
└── assets/                     # Optional: Example implementations, data
```

The **only required file** is `SKILL.md`. All other directories and files are optional but follow strict conventions when present.

**Sources:** [CLAUDE.md:43-56](), [CONTRIBUTING.md:285-310](), [docs/SKILL_CREATION_GUIDE.md:232-262]()

---

## Directory Structure Patterns

### Pattern 1: Simple Skill (SKILL.md Only)

For straightforward tools or focused use cases:

```mermaid
graph TD
    Root["skill-name/"]
    SKILL["SKILL.md<br/>(200-500 lines)<br/>Contains all information"]
    
    Root --> SKILL
    
    Note["Use when:<br/>- Single clear use case<br/>- Limited API surface<br/>- No advanced features"]
    
    style Root fill:#f9f9f9
    style SKILL fill:#e1f5e1
```

**When to use:** Tool has limited scope, documentation fits comfortably under 500 lines, no advanced topics require separation.

**Sources:** [docs/SKILL_CREATION_GUIDE.md:234-238]()

### Pattern 2: Complex Skill (With References and Optional Files)

For comprehensive tools with multiple domains or advanced features, this pattern leverages the optional `references/`, `scripts/`, `templates/`, and `assets/` directories.

```mermaid
graph TD
    Root["skill-name/"]
    SKILL["SKILL.md<br/>(200-300 lines)<br/>Overview + navigation"]
    RefsDir["references/"]
    ScriptsDir["scripts/<br/>(optional)"]
    TemplatesDir["templates/<br/>(optional)"]
    AssetsDir["assets/<br/>(optional)"]
    
    Ref1["server-deployment.md<br/>Deployment guide"]
    Ref2["offline-inference.md<br/>Offline usage"]
    Ref3["optimization.md<br/>Performance tuning"]
    Ref4["troubleshooting.md<br/>Common issues"]
    
    Script1["validate.py<br/>Configuration validator"]
    Script2["setup.sh<br/>Environment setup"]
    
    Template1["config_template.yaml<br/>Configuration template"]
    Template2["model_arch.py<br/>Code template"]

    Asset1["example_workflow.py<br/>Complete example"]
    Asset2["sample_data.json<br/>Input data"]
    
    Root --> SKILL
    Root --> RefsDir
    Root --> ScriptsDir
    Root --> TemplatesDir
    Root --> AssetsDir
    
    RefsDir --> Ref1
    RefsDir --> Ref2
    RefsDir --> Ref3
    RefsDir --> Ref4
    
    ScriptsDir --> Script1
    ScriptsDir --> Script2
    
    TemplatesDir --> Template1
    TemplatesDir --> Template2

    AssetsDir --> Asset1
    AssetsDir --> Asset2
    
    SKILL -.links to.-> Ref1
    SKILL -.links to.-> Ref2
    SKILL -.links to.-> Ref3
    SKILL -.links to.-> Ref4
    
    style Root fill:#f9f9f9
    style SKILL fill:#e1f5e1
    style RefsDir fill:#e1e8f5
    style ScriptsDir fill:#fff4e1
    style TemplatesDir fill:#e0f2f7
    style AssetsDir fill:#ffe9f5
```

**When to use:** Tool has multiple use cases, advanced features, or requires >500 lines to document properly. The `scripts/`, `templates/`, and `assets/` directories provide executable code, reusable structures, and example data, respectively.

**Sources:** [CLAUDE.md:43-56](), [CONTRIBUTING.md:288-309](), [docs/SKILL_CREATION_GUIDE.md:240-251]()

### Pattern 3: Domain-Specific Organization

For skills covering multiple business domains or knowledge areas:

```mermaid
graph TD
    Root["bigquery-skill/"]
    SKILL["SKILL.md<br/>Overview + domain index"]
    RefsDir["references/"]
    
    Finance["finance.md<br/>Revenue, billing metrics"]
    Sales["sales.md<br/>Opportunities, pipeline"]
    Product["product.md<br/>API usage, features"]
    Marketing["marketing.md<br/>Campaigns, attribution"]
    
    Root --> SKILL
    Root --> RefsDir
    
    RefsDir --> Finance
    RefsDir --> Sales
    RefsDir --> Product
    RefsDir --> Marketing
    
    SKILL -.Finance queries.-> Finance
    SKILL -.Sales analytics.-> Sales
    SKILL -.Product metrics.-> Product
    SKILL -.Marketing ROI.-> Marketing
    
    style Root fill:#f9f9f9
    style SKILL fill:#e1f5e1
    style RefsDir fill:#e1e8f5
```

**When to use:** Single tool serves multiple business functions, each requiring domain-specific knowledge (SQL schemas, business logic, metrics definitions).

**Sources:** [docs/SKILL_CREATION_GUIDE.md:254-262]()

---

## SKILL.md Requirements

The `SKILL.md` file serves as the **primary entry point** and **navigation hub** for the skill.

### Size Constraints

| Constraint | Value | Reason |
|-----------|-------|--------|
| **Maximum body lines** | 500 | Context window optimization |
| **Recommended body lines** | 200-300 | Optimal agent performance |
| **YAML frontmatter** | Not counted | Metadata overhead excluded |
| **Minimum lines** | ~50 | Must provide meaningful content |

**Enforcement:** The `sync-skills.yml` GitHub Action includes a check for the number of files in the zipped skill package, which indirectly guards against excessively large `SKILL.md` files if they contain many embedded assets or code. More directly, the `CONTRIBUTING.md` and `docs/SKILL_CREATION_GUIDE.md` explicitly state the line limits, which are enforced during review.

**Sources:** [CONTRIBUTING.md:86-87](), [docs/SKILL_CREATION_GUIDE.md:49-52](), [.github/workflows/sync-skills.yml:140-150]()

### Progressive Disclosure Architecture

The SKILL.md body implements **progressive disclosure** - providing overview information with links to detailed references:

```mermaid
graph LR
    subgraph "SKILL.md (250 lines)"
        Overview["Overview<br/>(50 lines)"]
        QuickStart["Quick Start<br/>(30 lines)"]
        CommonWorkflows["Common Workflows<br/>(100 lines)"]
        WhenToUse["When to Use<br/>(30 lines)"]
        CommonIssues["Common Issues<br/>(30 lines)"]
        AdvancedTopics["Advanced Topics<br/>(10 lines)<br/>Just links"]
    end
    
    subgraph "references/ (Loaded as needed)"
        APIRef["api-reference.md<br/>(Full API docs)"]
        Optimization["optimization.md<br/>(Performance tuning)"]
        Deployment["server-deployment.md<br/>(Production setup)"]
    end
    
    AdvancedTopics -.link.-> APIRef
    AdvancedTopics -.link.-> Optimization
    AdvancedTopics -.link.-> Deployment
    
    User["AI Agent"] --> Overview
    User --> QuickStart
    User --> CommonWorkflows
    
    User -.when needed.-> APIRef
    User -.when needed.-> Optimization
    User -.when needed.-> Deployment
    
    style Overview fill:#e1f5e1
    style QuickStart fill:#e1f5e1
    style CommonWorkflows fill:#e1f5e1
    style WhenToUse fill:#e1f5e1
    style CommonIssues fill:#e1f5e1
    style AdvancedTopics fill:#fff4e1
```

**Key principle:** SKILL.md contains information needed for 80% of use cases. Advanced topics link to separate files loaded only when needed.

**Sources:** [CONTRIBUTING.md:88](), [docs/SKILL_CREATION_GUIDE.md:45-63]()

### Required Sections

Every SKILL.md must contain these sections (section names flexible, content required):

| Section | Purpose | Typical Length |
|---------|---------|---------------|
| **YAML Frontmatter** | Metadata for discovery | 7-10 lines |
| **Quick Start** | Minimal working example | 20-40 lines |
| **Common Workflows** | Step-by-step checklists | 80-120 lines |
| **When to Use** | Guidance on alternatives | 20-40 lines |
| **Common Issues** | Troubleshooting | 30-50 lines |
| **Advanced Topics** | Links to references | 5-15 lines |

**Sources:** [docs/SKILL_TEMPLATE.md:1-106](), [CONTRIBUTING.md:82-100]()

---

## References Directory Organization

### Purpose and Structure

The `references/` directory contains **detailed documentation** that doesn't fit the SKILL.md size constraints. This includes:

- Complete API references
- Advanced feature guides
- Performance optimization details
- Deployment configurations
- Scraped documentation from official sources

```
references/
├── README.md              # Often from GitHub repository root
├── api.md                 # Complete API documentation
├── tutorials.md           # Step-by-step guides
├── issues.md              # Real GitHub issues with solutions
├── releases.md            # Version history, breaking changes
├── file_structure.md      # Codebase navigation (for GitHub scraped skills)
└── [topic].md             # Topic-specific deep dives
```

**Sources:** [CLAUDE.md:47-52](), [CONTRIBUTING.md:299-305]()

### One-Level-Deep Requirement

**Critical rule:** All reference files must link **directly** from SKILL.md. No nested reference chains are allowed.

#### Correct Structure (One Level Deep)

```mermaid
graph TD
    SKILL["SKILL.md"]
    
    Ref1["server-deployment.md"]
    Ref2["offline-inference.md"]
    Ref3["api-reference.md"]
    Ref4["optimization.md"]
    
    SKILL -->|"direct link"| Ref1
    SKILL -->|"direct link"| Ref2
    SKILL -->|"direct link"| Ref3
    SKILL -->|"direct link"| Ref4
    
    User["AI Agent reads SKILL.md"] --> SKILL
    User -.follows link.-> Ref1
    User -.follows link.-> Ref3
    
    style SKILL fill:#e1f5e1
    style Ref1 fill:#e1e8f5
    style Ref2 fill:#e1e8f5
    style Ref3 fill:#e1e8f5
    style Ref4 fill:#e1e8f5
```

#### Incorrect Structure (Nested References - Rejected)

```mermaid
graph TD
    SKILL["SKILL.md"]
    
    Advanced["advanced.md"]
    Details["details.md"]
    ActualInfo["actual-info.md"]
    
    SKILL -->|"link"| Advanced
    Advanced -->|"link"| Details
    Details -->|"link"| ActualInfo
    
    User["AI Agent reads SKILL.md"] --> SKILL
    User -.follows link.-> Advanced
    User -.follows link.-> Details
    User -.follows link.-> ActualInfo
    
    Problem["❌ PROBLEM:<br/>Too many hops<br/>to reach information"]
    
    style SKILL fill:#e1f5e1
    style Advanced fill:#ffe9e1
    style Details fill:#ffe9e1
    style ActualInfo fill:#ffe9e1
    style Problem fill:#ffcccc
```

**Rationale:** Multiple reference hops create "documentation labyrinths" that waste context window tokens and confuse agents about information location.

**Sources:** [CONTRIBUTING.md:108](), [docs/SKILL_CREATION_GUIDE.md:266-287]()

### Table of Contents in Reference Files

Reference files exceeding 100 lines should include a table of contents at the top:

```markdown
# API Reference

## Contents
- Authentication and setup
- Core methods (create, read, update, delete)
- Advanced features (batch operations, webhooks)
- Error handling patterns
- Code examples

## Authentication and setup
...
```

**Purpose:** Helps agents quickly locate specific sections within large reference files without reading entire document.

**Sources:** [docs/SKILL_CREATION_GUIDE.md:289-303]()

---

## Optional Directories

### `scripts/` Directory

Contains executable utility scripts that **solve problems** rather than provide instructions.

**Valid script purposes:**
- Configuration validators (check YAML/JSON validity)
- Environment setup automation
- Code generators for boilerplate
- Test data generators

```
scripts/
├── validate.py        # Validates configuration files
├── setup.sh          # Sets up development environment
└── helper.py         # Common utility functions
```

**Anti-pattern:** Scripts that just tell Claude what to do instead of doing it. Example of bad script:

```python
# ❌ BAD: Punts work back to Claude
def process_data():
    print("Please process the data using pandas")
    print("Make sure to handle null values")
```

**Sources:** [CLAUDE.md:53](), [CONTRIBUTING.md:307-308]()

### `templates/` Directory

Contains reusable code templates or configuration templates.

**Valid template types:**
- Boilerplate code for common tasks
- Configuration files with placeholders
- Project structure templates

```
templates/
├── config_template.yaml    # Template with documented fields
├── ppo_training_script.py  # Boilerplate for PPO training
└── project_structure/      # Directory for a new project
    ├── main.py
    └── requirements.txt
```

**Sources:** [CLAUDE.md:54]()

### `assets/` Directory

Contains example implementations, sample data, or other non-executable resources.

**Valid asset types:**
- Complete workflow examples (`example_workflow.py`)
- Sample data files (`sample_input.json`)
- Diagram images (referenced from markdown)
- Pre-trained model weights (if small and relevant)

```
assets/
├── example_workflow.py    # Complete example of skill usage
├── sample_data.json       # Example input format
└── diagram.png            # Image for SKILL.md or references
```

**Sources:** [CLAUDE.md:55](), [CONTRIBUTING.md:308]()

---

## File Naming Conventions

### Path Requirements

| Requirement | Valid | Invalid | Reason |
|------------|-------|---------|--------|
| **Path separators** | `references/guide.md` | `references\guide.md` | Cross-platform compatibility |
| **Case** | `server-deployment.md` | `Server-Deployment.md` | Consistent searchability |
| **Spaces** | `api-reference.md` | `api reference.md` | Avoid URL encoding |
| **Special chars** | `cpp-guide.md` | `c++_guide.md` | Markdown link safety |

**Sources:** [docs/SKILL_CREATION_GUIDE.md:473-478]()

### Reference File Naming

Reference filenames should be:
- **Descriptive:** `server-deployment.md` not `guide.md`
- **Consistent:** Use same terminology as SKILL.md
- **Topic-focused:** One clear topic per file

**Examples:**
- ✅ `offline-inference.md` (clear topic)
- ✅ `optimization-strategies.md` (descriptive)
- ❌ `misc.md` (vague)
- ❌ `notes.md` (generic)

**Sources:** [docs/SKILL_CREATION_GUIDE.md:264-276]()

---

## Structure Validation

The contribution workflow validates skill structure at multiple points:

### Automated Checks (Pre-Merge)

```mermaid
graph TD
    PR["Pull Request Submitted"]
    
    Check1["Check 1:<br/>SKILL.md exists"]
    Check2["Check 2:<br/>SKILL.md line count ≤ 500"]
    Check3["Check 3:<br/>references/ one level deep"]
    Check4["Check 4:<br/>No Windows paths"]
    Check5["Check 5:<br/>YAML frontmatter valid"]
    Check6["Check 6:<br/>Zip file size/count guardrails"]
    
    Pass["✅ Automated Checks Pass"]
    Fail["❌ Rejected: Fix Issues"]
    
    PR --> Check1
    Check1 --> Check2
    Check2 --> Check3
    Check3 --> Check4
    Check4 --> Check5
    Check5 --> Check6
    
    Check6 -->|all pass| Pass
    Check1 -->|fail| Fail
    Check2 -->|fail| Fail
    Check3 -->|fail| Fail
    Check4 -->|fail| Fail
    Check5 -->|fail| Fail
    Check6 -->|fail| Fail
```

**Validation script location:** The `check-inventory.sh` script verifies documented skill/category counts [scripts/check-inventory.sh:1-66](). The `sync-skills.yml` workflow performs checks like `SKILL.md` existence, YAML frontmatter parsing, and zip file size/file count limits [.github/workflows/sync-skills.yml:84-150]().

**Sources:** [CONTRIBUTING.md:442-446](), [.github/workflows/sync-skills.yml:84-150](), [scripts/check-inventory.sh:1-66]()

### Manual Review Checklist

Maintainers verify structure during PR review:

```
Structure Review:
- [ ] SKILL.md body is 200-500 lines (not including frontmatter)
- [ ] Progressive disclosure pattern followed
- [ ] References are one level deep from SKILL.md
- [ ] No nested reference chains
- [ ] File paths use forward slashes
- [ ] Reference files have descriptive names
- [ ] Optional directories (scripts/, templates/, assets/) serve clear purposes
- [ ] No duplicate information between SKILL.md and references/
```

**Sources:** [CONTRIBUTING.md:448-458]()

---

## Directory Size Targets

The structure should achieve these documentation size targets:

| Component | Minimum | Target | Gold Standard |
|-----------|---------|--------|---------------|
| **SKILL.md body** | 50 lines | 200-300 lines | 250 lines |
| **references/ total** | 100KB | 300KB | 500KB+ |
| **Individual reference** | 2KB | 20-50KB | 100KB |
| **scripts/** | 0 (optional) | 1-3 scripts | 5+ scripts |
| **templates/** | 0 (optional) | 2-5 files | 10+ files |
| **assets/** | 0 (optional) | 2-5 files | 10+ files |

**Rationale for 300KB+ references target:** Provides comprehensive documentation including official docs, GitHub issues with solutions, release notes, and real-world examples. This enables agents to handle edge cases and advanced scenarios without external lookups.

**Sources:** [CONTRIBUTING.md:336-339]()

---

## Complete Structure Example

Here's how the vLLM inference serving skill implements the structure:

```
10-inference-serving/vllm/
├── SKILL.md                           # 245 lines
│   ├── YAML frontmatter               # 8 lines
│   ├── Quick start                    # 25 lines
│   ├── Common workflows               # 110 lines
│   │   ├── Workflow 1: Basic server
│   │   ├── Workflow 2: Multi-GPU
│   │   └── Workflow 3: Quantized models
│   ├── When to use                    # 35 lines
│   ├── Common issues                  # 45 lines
│   └── Advanced topics (links only)   # 12 lines
│
├── references/                        # Total: 387KB
│   ├── README.md                      # 45KB (official repo)
│   ├── api.md                         # 67KB (API docs)
│   ├── tutorials.md                   # 89KB (guides)
│   ├── issues.md                      # 134KB (solved issues)
│   ├── releases.md                    # 42KB (changelog)
│   └── file_structure.md              # 10KB (codebase nav)
│
├── scripts/
│   ├── validate_config.py             # Checks vLLM config validity
│   └── benchmark.sh                   # Performance benchmarking
│
├── templates/
│   └── vllm_config.yaml               # Example vLLM configuration
│
└── assets/
    ├── multi_gpu_example.py           # Complete example
    └── sample_requests.json           # Sample API request data
```

**Key observations:**
- SKILL.md stays under 250 lines by moving API details to `references/api.md`
- All reference files link directly from SKILL.md "Advanced topics" section
- Scripts solve specific problems (validation, benchmarking)
- Templates provide reusable configuration or code structures
- Assets provide ready-to-use examples and data

**Sources:** [CONTRIBUTING.md:388-406]()

---

## Sources Summary

Primary documentation sources for this page:
- [CLAUDE.md:43-56]() - Skill file structure overview.
- [CONTRIBUTING.md:82-458]() - Core structure requirements, examples, and validation.
- [docs/SKILL_CREATION_GUIDE.md:45-262]() - Structure best practices and patterns.
- [docs/SKILL_TEMPLATE.md:1-106]() - Template showing required sections.
- [.github/workflows/sync-skills.yml:84-150]() - Automated checks for skill structure and size.
- [scripts/check-inventory.sh:1-66]() - Script for verifying documented skill counts.

---

