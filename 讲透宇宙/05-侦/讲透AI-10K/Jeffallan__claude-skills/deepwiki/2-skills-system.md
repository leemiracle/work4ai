<!-- source: DeepWiki mcp.deepwiki.com · repo Jeffallan/claude-skills · page 2 Skills System · fetched 2026-11-19 -->

# Skills System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [QUICKSTART.md](QUICKSTART.md)
- [README.md](README.md)
- [SKILLS_GUIDE.md](SKILLS_GUIDE.md)
- [docs/COMMON_GROUND.md](docs/COMMON_GROUND.md)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the Skills System—the core architecture enabling 66 specialized AI agent skills with 365 reference files. The skills system implements a progressive disclosure pattern that achieves 50% token reduction by loading detailed reference content only when contextually relevant.

For information about individual skill categories and when to use each skill, see [Skill Categories](#2.2). For guidance on skill activation patterns and multi-skill workflows, see [Skill Activation and Usage](#2.3). For authoring new skills or modifying existing ones, see [Creating and Modifying Skills](#2.4).

**Sources:** [README.md:39-43](), [CLAUDE.md:7-108]()

---

## System Architecture

The skills system consists of 66 specialized skills organized into 12 domain categories, supported by 365 reference files. Each skill follows a two-tier progressive disclosure architecture where a lean core (80-100 lines) routes to detailed references (100-600 lines each) only when keywords in the user's query match.

### Component Overview

```mermaid
graph TB
    subgraph "Skill Discovery"
        USER["User Query"]
        TRIGGER["Trigger Matching<br/>(keywords, domain)"]
    end
    
    subgraph "66 Skills Across 12 Domains"
        LANG["Language Skills<br/>(12 skills)"]
        BACKEND["Backend Skills<br/>(7 skills)"]
        FRONTEND["Frontend/Mobile Skills<br/>(7 skills)"]
        INFRA["Infrastructure Skills<br/>(5 skills)"]
        API["API/Architecture Skills<br/>(6 skills)"]
        QUALITY["Quality/Testing Skills<br/>(4 skills)"]
        DEVOPS["DevOps Skills<br/>(5 skills)"]
        SECURITY["Security Skills<br/>(2 skills)"]
        DATA["Data/ML Skills<br/>(6 skills)"]
        PLATFORM["Platform Skills<br/>(4 skills)"]
        SPECIALIZED["Specialized Skills<br/>(3 skills)"]
        WORKFLOW["Workflow Skills<br/>(3 skills)"]
    end
    
    subgraph "Tier 1: Lean Cores"
        SKILLMD["skills/*/SKILL.md<br/>(80-100 lines each)"]
        FRONTMATTER["YAML Frontmatter<br/>(name, description, metadata)"]
        ROUTING["Routing Table<br/>(keyword → reference mapping)"]
    end
    
    subgraph "Tier 2: Reference Files"
        REFS["skills/*/references/*.md<br/>(365 total files)<br/>(100-600 lines each)"]
    end
    
    subgraph "Validation & Counts"
        VALIDATE["validate-skills.py"]
        VERSION["version.json"]
    end
    
    USER --> TRIGGER
    TRIGGER --> LANG
    TRIGGER --> BACKEND
    TRIGGER --> FRONTEND
    TRIGGER --> INFRA
    TRIGGER --> API
    TRIGGER --> QUALITY
    TRIGGER --> DEVOPS
    TRIGGER --> SECURITY
    TRIGGER --> DATA
    TRIGGER --> PLATFORM
    TRIGGER --> SPECIALIZED
    TRIGGER --> WORKFLOW
    
    LANG --> SKILLMD
    BACKEND --> SKILLMD
    FRONTEND --> SKILLMD
    INFRA --> SKILLMD
    API --> SKILLMD
    QUALITY --> SKILLMD
    DEVOPS --> SKILLMD
    SECURITY --> SKILLMD
    DATA --> SKILLMD
    PLATFORM --> SKILLMD
    SPECIALIZED --> SKILLMD
    WORKFLOW --> SKILLMD
    
    SKILLMD --> FRONTMATTER
    SKILLMD --> ROUTING
    ROUTING --> REFS
    
    SKILLMD -.validated by.-> VALIDATE
    REFS -.validated by.-> VALIDATE
    VERSION -.tracks counts.-> SKILLMD
    VERSION -.tracks counts.-> REFS
```

**Sources:** [README.md:39-43](), [version.json](), [CHANGELOG.md:298-310]()

---

## Progressive Disclosure Architecture

The progressive disclosure pattern is the key innovation enabling 66 skills without overwhelming the context window. Each skill consists of two tiers loaded sequentially based on query context.

### Two-Tier Loading Model

```mermaid
graph LR
    subgraph "User Context"
        QUERY["User Query:<br/>'Implement JWT auth in NestJS'"]
    end
    
    subgraph "Tier 1 Load: SKILL.md"
        LOAD1["Load skills/nestjs-expert/SKILL.md"]
        PARSE["Parse YAML frontmatter"]
        MATCH["Match keywords:<br/>'auth', 'authentication', 'jwt'"]
        ROUTE["Routing table lookup"]
    end
    
    subgraph "Tier 2 Load: References"
        REF1["references/authentication.md"]
        REF2["references/middleware.md"]
        REF3["references/guards.md"]
    end
    
    subgraph "Output"
        RESPONSE["Implementation with<br/>JWT best practices"]
    end
    
    QUERY --> LOAD1
    LOAD1 --> PARSE
    PARSE --> MATCH
    MATCH --> ROUTE
    ROUTE -->|"'auth' keyword"| REF1
    ROUTE -->|"'middleware' keyword"| REF2
    ROUTE -->|"'guards' keyword"| REF3
    REF1 --> RESPONSE
    REF2 --> RESPONSE
    REF3 --> RESPONSE
```

### Token Efficiency

| Approach | Token Count | Description |
|----------|-------------|-------------|
| **Monolithic** | ~2000 tokens | Single large skill file with all content |
| **Progressive Disclosure** | ~900 tokens | Lean core (100) + relevant references (800) |
| **Reduction** | **50%** | Load only what's needed for the task |

The routing table in each `SKILL.md` maps keywords to specific reference files, enabling contextual loading:

```markdown
## Reference Routing

| Topic | Keywords | Reference File |
|-------|----------|----------------|
| Authentication | auth, jwt, passport | references/authentication.md |
| Middleware | middleware, guards | references/middleware.md |
| Testing | test, mock, e2e | references/testing.md |
```

**Sources:** [CLAUDE.md:91-108](), [CHANGELOG.md:298-310](), Diagram 2 from system diagrams

---

## Skill File Structure

Each skill follows a standardized directory structure with YAML frontmatter metadata and optional reference files.

### Directory Layout

```mermaid
graph TB
    subgraph "skills/"
        subgraph "nestjs-expert/"
            SKILL["SKILL.md"]
            subgraph "references/"
                REF1["authentication.md"]
                REF2["middleware.md"]
                REF3["testing.md"]
                REF4["deployment.md"]
                REF5["more..."]
            end
        end
        
        subgraph "react-expert/"
            SKILL2["SKILL.md"]
            subgraph "references/"
                REF6["hooks.md"]
                REF7["performance.md"]
                REF8["more..."]
            end
        end
        
        MORE["... 64 more skills"]
    end
```

### SKILL.md Format

Each `SKILL.md` file contains:

1. **YAML Frontmatter** (required)
2. **Role Definition** (~20 lines)
3. **When to Use** (trigger guidance)
4. **Core Workflow** (5-step process)
5. **Constraints** (MUST DO / MUST NOT DO)
6. **Routing Table** (keyword → reference mapping)

Example structure from [skills/nestjs-expert/SKILL.md]():

```markdown
---
name: nestjs-expert
description: Use when building TypeScript backend APIs with NestJS framework.
license: MIT
metadata:
  author: https://github.com/Jeffallan
  version: "1.0.0"
  domain: backend
  triggers: nestjs, nest.js, nest, typescript backend, decorators
  role: expert
  scope: implementation
  output-format: code
  related-skills: typescript-pro, secure-code-guardian, test-master
---

# NestJS Expert

You are a NestJS expert specializing in building scalable TypeScript backend APIs...

## When to Use This Skill

Activate when user mentions:
- Building NestJS applications
- TypeScript backend development
- Dependency injection patterns
...

## Core Workflow

1. Analyze requirements and identify NestJS patterns
2. Design module structure with proper separation
3. Implement controllers, services, and providers
4. Add validation, error handling, and guards
5. Include comprehensive tests

## Constraints

MUST DO:
- Use dependency injection
- Follow NestJS module boundaries
...

MUST NOT DO:
- Use global state
- Skip error handling
...

## Reference Routing

| Topic | Keywords | Reference File |
|-------|----------|----------------|
| Authentication | auth, jwt, passport | references/authentication.md |
...
```

**Sources:** [CLAUDE.md:39-89](), [skills/nestjs-expert/SKILL.md]()

---

## Frontmatter Metadata

Skills use YAML frontmatter following the [Agent Skills specification](https://agentskills.io/specification). Only `name`, `description`, and `license` are top-level fields; all project-specific metadata goes under the `metadata` key.

### Required Fields

| Field | Type | Constraint | Example |
|-------|------|------------|---------|
| `name` | string | Letters, numbers, hyphens only | `nestjs-expert` |
| `description` | string | Max 1024 chars, trigger-only format | `Use when building TypeScript backend APIs with NestJS framework.` |
| `license` | string | Always `MIT` for this project | `MIT` |

### Metadata Fields

| Field | Type | Values | Purpose |
|-------|------|--------|---------|
| `author` | string | GitHub profile URL | Attribution |
| `version` | string | Semantic version (quoted) | `"1.0.0"` |
| `domain` | string | Domain category (see below) | Skill categorization |
| `triggers` | string | Comma-separated keywords | Activation keywords |
| `role` | string | `specialist`, `expert`, `architect`, `engineer` | Expertise level |
| `scope` | string | `implementation`, `review`, `design`, etc. | Work type |
| `output-format` | string | `code`, `document`, `report`, etc. | Expected output |
| `related-skills` | string | Comma-separated skill names | Cross-references |

### Domain Values

Skills are organized into 12 domains:

| Domain | Count | Purpose |
|--------|-------|---------|
| `language` | 12 | Programming language expertise |
| `backend` | 7 | Backend framework specialists |
| `frontend` | 7 | Frontend/mobile framework specialists |
| `infrastructure` | 5 | Infrastructure and cloud |
| `api-architecture` | 6 | API design and architecture |
| `quality` | 4 | Testing and quality assurance |
| `devops` | 5 | DevOps and operations |
| `security` | 2 | Security-focused skills |
| `data-ml` | 6 | Data science and ML |
| `platform` | 4 | Platform-specific (Salesforce, Shopify, etc.) |
| `specialized` | 3 | Specialized domains |
| `workflow` | 3 | Workflow and process skills |

**Sources:** [CLAUDE.md:39-74](), [SKILLS_GUIDE.md:9-98]()

---

## The Description Trap

A critical requirement: skill descriptions must be **trigger-only**. They should specify **when** to use the skill, not **how** the skill works.

### Anti-Pattern

```yaml
# BAD: Process in description
description: Use for debugging. First investigate root cause, then analyze
patterns, test hypotheses, and implement fixes with tests.
```

When descriptions contain process steps, AI agents follow the brief description instead of reading the full skill content, defeating the purpose of detailed skills.

### Correct Pattern

```yaml
# GOOD: Trigger-only
description: Use when encountering bugs, errors, or unexpected behavior
requiring investigation.
```

The description tells **WHEN** to use the skill. The `SKILL.md` body tells **HOW**.

**Format:** `Use when [specific triggering conditions]`

**Sources:** [CLAUDE.md:12-34]()

---

## Reference Files

Reference files provide deep technical content loaded on-demand when routing table keywords match the user's query.

### Reference File Guidelines

| Property | Value |
|----------|-------|
| **Size** | 100-600 lines per file |
| **Focus** | Single topic per file |
| **Content** | Complete working code examples |
| **Cross-refs** | Link to related skills where relevant |
| **Guidance** | Include "when to use" and "when not to use" |
| **Style** | Practical patterns over theoretical explanations |

### Reference File Organization

```mermaid
graph TB
    subgraph "skills/nestjs-expert/references/"
        AUTH["authentication.md<br/>(JWT, Passport, Guards)"]
        MIDDLEWARE["middleware.md<br/>(Interceptors, Pipes, Filters)"]
        TESTING["testing.md<br/>(Jest, E2E, Mocking)"]
        DEPLOY["deployment.md<br/>(Docker, K8s, Config)"]
        DATABASE["database.md<br/>(TypeORM, Prisma, Migrations)"]
    end
    
    SKILLMD["skills/nestjs-expert/SKILL.md<br/>(Routing Table)"]
    
    SKILLMD -->|"'auth' keyword"| AUTH
    SKILLMD -->|"'middleware' keyword"| MIDDLEWARE
    SKILLMD -->|"'test' keyword"| TESTING
    SKILLMD -->|"'deploy' keyword"| DEPLOY
    SKILLMD -->|"'database' keyword"| DATABASE
```

Reference files have no required headers per the Agent Skills specification. They contain focused technical content with complete code examples.

**Sources:** [CLAUDE.md:77-89](), [skills/*/references/]()

---

## Skill Activation

Skills activate through both implicit (keyword-based) and explicit (direct mention) triggers.

### Activation Flow

```mermaid
graph TB
    USER["User Query"]
    
    subgraph "Trigger Analysis"
        KEYWORDS["Extract keywords:<br/>nestjs, auth, api"]
        DOMAIN["Identify domain:<br/>backend, security"]
    end
    
    subgraph "Skill Matching"
        SEARCH["Search skill frontmatter<br/>'triggers' field"]
        RANK["Rank by relevance"]
        SELECT["Select top skills"]
    end
    
    subgraph "Activated Skills"
        SKILL1["nestjs-expert"]
        SKILL2["secure-code-guardian"]
        SKILL3["typescript-pro"]
    end
    
    subgraph "Load & Execute"
        LOAD["Load SKILL.md files"]
        ROUTE["Check routing tables"]
        REFS["Load relevant references"]
        EXECUTE["Generate response"]
    end
    
    USER --> KEYWORDS
    USER --> DOMAIN
    KEYWORDS --> SEARCH
    DOMAIN --> SEARCH
    SEARCH --> RANK
    RANK --> SELECT
    SELECT --> SKILL1
    SELECT --> SKILL2
    SELECT --> SKILL3
    SKILL1 --> LOAD
    SKILL2 --> LOAD
    SKILL3 --> LOAD
    LOAD --> ROUTE
    ROUTE --> REFS
    REFS --> EXECUTE
```

### Trigger Types

| Type | Example | Mechanism |
|------|---------|-----------|
| **Implicit** | `"Implement JWT auth in NestJS"` | Keyword matching in `triggers` field |
| **Explicit** | `"Use the NestJS Expert to help me..."` | Direct skill name mention |
| **Domain** | `"I need a TypeScript backend API"` | Domain field matching |
| **Multi-skill** | `"Build and test a React component"` | Multiple skills activate |

### Example: Multi-Skill Activation

```
User: "Review this NestJS authentication code for security issues"

Activated Skills:
1. code-reviewer (triggers: "review")
2. security-reviewer (triggers: "security")
3. nestjs-expert (triggers: "nestjs", "authentication")

Loaded References:
- nestjs-expert/references/authentication.md
- secure-code-guardian/references/authentication-patterns.md
```

**Sources:** [README.md:46-69](), [CLAUDE.md:39-74]()

---

## Skill Inventory

The system contains 66 skills across 12 domains. The complete inventory is tracked in [version.json]() and synchronized across documentation.

### Domain Distribution

| Domain | Skills | Example Skills |
|--------|--------|----------------|
| **Language** | 12 | python-pro, typescript-pro, golang-pro, rust-engineer, cpp-pro |
| **Backend** | 7 | nestjs-expert, django-expert, fastapi-expert, spring-boot-engineer |
| **Frontend** | 7 | react-expert, nextjs-developer, vue-expert, angular-architect |
| **Infrastructure** | 5 | kubernetes-specialist, terraform-engineer, postgres-pro, cloud-architect |
| **API/Architecture** | 6 | graphql-architect, api-designer, websocket-engineer, architecture-designer |
| **Quality** | 4 | test-master, playwright-expert, code-reviewer, code-documenter |
| **DevOps** | 5 | devops-engineer, monitoring-expert, sre-engineer, chaos-engineer |
| **Security** | 2 | secure-code-guardian, security-reviewer |
| **Data/ML** | 6 | pandas-pro, spark-engineer, ml-pipeline, prompt-engineer, rag-architect |
| **Platform** | 4 | salesforce-developer, shopify-expert, wordpress-pro, atlassian-mcp |
| **Specialized** | 3 | legacy-modernizer, embedded-systems, game-developer |
| **Workflow** | 3 | debugging-wizard, fullstack-guardian, the-fool |

For detailed descriptions of each skill, see [Skill Categories](#2.2).

**Sources:** [version.json](), [README.md:39-43](), [SKILLS_GUIDE.md:9-98]()

---

## Validation System

The skills system includes comprehensive validation to ensure consistency across all 66 skills and 365 reference files.

### Validation Components

```mermaid
graph TB
    subgraph "validate-skills.py"
        YAML["YAMLChecker<br/>(parse frontmatter)"]
        NAME["NamingChecker<br/>(name format)"]
        DESC["DescriptionChecker<br/>(trigger-only format)"]
        ENUM["MetadataEnumChecker<br/>(valid domain/role/scope)"]
        REF["ReferenceChecker<br/>(files exist, no bad headers)"]
        CROSSREF["CrossRefChecker<br/>(bidirectional related-skills)"]
        COUNT["CountConsistencyChecker<br/>(matches version.json)"]
    end
    
    subgraph "Inputs"
        SKILLS["skills/*/SKILL.md"]
        REFS["skills/*/references/*.md"]
        VERSION["version.json"]
    end
    
    subgraph "Checks"
        CHECK1["YAML parsing"]
        CHECK2["Name: letters/numbers/hyphens only"]
        CHECK3["Description: 'Use when' format, <1024 chars"]
        CHECK4["Metadata: valid enum values"]
        CHECK5["References: directory exists, files present"]
        CHECK6["Cross-refs: bidirectional, no orphans"]
        CHECK7["Counts: match version.json"]
    end
    
    SKILLS --> YAML
    REFS --> REF
    VERSION --> COUNT
    
    YAML --> CHECK1
    NAME --> CHECK2
    DESC --> CHECK3
    ENUM --> CHECK4
    REF --> CHECK5
    CROSSREF --> CHECK6
    COUNT --> CHECK7
```

### Validation Checks

| Checker | Purpose | Exit Code |
|---------|---------|-----------|
| `YAMLChecker` | Parse frontmatter, verify required fields | Error if invalid |
| `NamingChecker` | Validate `name` field format | Error if invalid |
| `DescriptionChecker` | Check trigger-only format, length limit | Error if invalid |
| `MetadataEnumChecker` | Validate `domain`, `role`, `scope` values | Error if invalid |
| `ReferenceChecker` | Verify reference files exist, no banned headers | Error if missing |
| `CrossRefChecker` | Check bidirectional `related-skills` links | **Warning** only |
| `CountConsistencyChecker` | Verify counts match `version.json` | Error if mismatch |

### Running Validation

```bash
# Full validation
python scripts/validate-skills.py

# Specific checks
python scripts/validate-skills.py --check yaml
python scripts/validate-skills.py --check references
python scripts/validate-skills.py --check crossrefs

# Single skill
python scripts/validate-skills.py --skill nestjs-expert

# CI mode (JSON output)
python scripts/validate-skills.py --format json
```

**Exit codes:** 0 = success (warnings OK), 1 = errors found

**Sources:** [scripts/validate-skills.py](), [CLAUDE.md:217-241](), [CHANGELOG.md:27-32]()

---

## Cross-Reference System

Skills maintain a bidirectional graph via the `related-skills` metadata field, enabling skill discovery and preventing orphaned skills.

### Cross-Reference Graph

```mermaid
graph LR
    FEATURE["feature-forge"]
    ARCH["architecture-designer"]
    FULL["fullstack-guardian"]
    TEST["test-master"]
    DEVOPS["devops-engineer"]
    SECURITY["security-reviewer"]
    
    NESTJS["nestjs-expert"]
    TYPESCRIPT["typescript-pro"]
    SECURE["secure-code-guardian"]
    
    FEATURE -->|"related-skills"| ARCH
    FEATURE -->|"related-skills"| FULL
    ARCH -->|"related-skills"| FEATURE
    FULL -->|"related-skills"| TEST
    FULL -->|"related-skills"| DEVOPS
    TEST -->|"related-skills"| FULL
    DEVOPS -->|"related-skills"| FULL
    
    NESTJS -->|"related-skills"| TYPESCRIPT
    NESTJS -->|"related-skills"| SECURE
    NESTJS -->|"related-skills"| TEST
    TYPESCRIPT -->|"related-skills"| NESTJS
    SECURE -->|"related-skills"| NESTJS
    SECURE -->|"related-skills"| SECURITY
    SECURITY -->|"related-skills"| SECURE
```

### Cross-Reference Validation

The `CrossRefChecker` in [scripts/validate-skills.py]() validates:

1. **Bidirectional Links**: If skill A references B, B should reference A
2. **Valid References**: All referenced skills must exist
3. **Orphan Detection**: Skills with no incoming/outgoing references

**Warning:** Cross-reference issues generate warnings (not errors) to avoid blocking CI.

**Sources:** [scripts/validate-skills.py](), [CHANGELOG.md:27-32]()

---

## Integration with Common Ground

Skills integrate with the Common Ground system ([see documentation](#4)) to track validated assumptions about project context.

### Assumption Flow

```mermaid
graph TB
    USER["User Query:<br/>'Build auth system'"]
    SKILL["nestjs-expert skill activated"]
    
    subgraph "Common Ground Check"
        GROUND["~/.claude/common-ground/<br/>{project}/ground.index.json"]
        CHECK["Check assumptions:<br/>- Auth strategy?<br/>- Token type?<br/>- Session storage?"]
    end
    
    subgraph "Assumption Tiers"
        EST["ESTABLISHED<br/>(proceed confidently)"]
        WORK["WORKING<br/>(use but flag)"]
        OPEN["OPEN<br/>(ask before assuming)"]
    end
    
    subgraph "Implementation"
        IMPL["Generate code with<br/>validated assumptions"]
    end
    
    USER --> SKILL
    SKILL --> GROUND
    GROUND --> CHECK
    CHECK --> EST
    CHECK --> WORK
    CHECK --> OPEN
    EST --> IMPL
    WORK --> IMPL
    OPEN -->|"Ask user first"| IMPL
```

Skills reference Common Ground to:
- Avoid re-asking established assumptions
- Flag when deviating from working assumptions
- Explicitly ask about uncertain assumptions

**Sources:** [docs/COMMON_GROUND.md](), Diagram 2 from system diagrams

---

## File Locations

| Path | Purpose |
|------|---------|
| `skills/*/SKILL.md` | Lean skill cores (80-100 lines each) |
| `skills/*/references/*.md` | Deep-dive reference files (100-600 lines each) |
| `version.json` | Central metadata (version, skill count, reference count) |
| `scripts/validate-skills.py` | Skill validation script |
| `scripts/update-docs.py` | Documentation synchronization |
| `SKILLS_GUIDE.md` | Human-readable skill reference |

**Sources:** [README.md:92-93](), [CLAUDE.md]()

---

