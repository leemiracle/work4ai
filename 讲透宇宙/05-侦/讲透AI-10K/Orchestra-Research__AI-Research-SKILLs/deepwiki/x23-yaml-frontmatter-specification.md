<!-- source: DeepWiki mcp.deepwiki.com · repo Orchestra-Research/AI-Research-SKILLs · extra page YAML Frontmatter Specification · fetched 2026-11-19 -->

# YAML Frontmatter Specification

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



This document provides the complete technical specification for the YAML frontmatter block that must appear at the beginning of every `SKILL.md` file. The frontmatter contains structured metadata used for skill discovery, classification, distribution, and validation across all distribution channels (Claude Code Plugin Marketplace, npm CLI, Orchestra Marketplace, and direct download).

For guidance on creating skill content, see [6.2.2 Skill Structure Requirements](). For structural requirements of the skill directory, see [6.2.2 Skill Structure Requirements](). For quality standards beyond metadata, see [6.2.3 Quality Standards]().

---

## Overview

Every `SKILL.md` file begins with a YAML frontmatter block delimited by triple dashes (`---`). This block contains seven fields (six required, one optional) that define the skill's identity, purpose, dependencies, and classification. The frontmatter is parsed by:

- **GitHub Actions workflow** ([.github/workflows/sync-skills.yml]()) during automated marketplace sync to extract the `author` field for badge classification
- **npm CLI package** ([docs/npm-package-plan.md]()) for skill discovery and installation
- **Claude Code Plugin** ([CLAUDE.md:60-82]()) for plugin marketplace display
- **Validation scripts** during PR review to enforce quality standards

Sources: [CONTRIBUTING.md:125-196](), [docs/SKILL_CREATION_GUIDE.md:122-228]()

---

## Frontmatter Structure

### Complete Specification

```mermaid
graph TB
    subgraph "SKILL.md File Structure"
        FM["YAML Frontmatter Block<br/>(Lines 1-10)"]
        Content["Markdown Content<br/>(Lines 12+)"]
    end
    
    subgraph "Frontmatter Fields"
        Name["name (required)<br/>kebab-case identifier"]
        Desc["description (required)<br/>1-1024 characters"]
        Version["version (required)<br/>semantic versioning"]
        Author["author (required)<br/>plain text"]
        License["license (required)<br/>SPDX identifier"]
        Tags["tags (required)<br/>array of strings"]
        Deps["dependencies (optional)<br/>array with constraints"]
    end
    
    FM --> Name
    FM --> Desc
    FM --> Version
    FM --> Author
    FM --> License
    FM --> Tags
    FM --> Deps
    
    FM -.delimited by.-> Delim["--- (triple dash)<br/>line 1 and ~line 10"]
    
    style FM fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Name fill:#e1f5ff,stroke:#0066cc
    style Desc fill:#e1f5ff,stroke:#0066cc
    style Version fill:#e1f5ff,stroke:#0066cc
    style Author fill:#fff4e1,stroke:#cc9900
    style License fill:#e1f5ff,stroke:#0066cc
    style Tags fill:#e1f5ff,stroke:#0066cc
    style Deps fill:#e1ffe1,stroke:#00cc00
```
Title: SKILL.md Frontmatter Structure

**Frontmatter Template:**

```yaml
---
name: skill-name-here
description: Clear description of when to use this skill
version: 1.0.0
author: Orchestra Research
license: MIT
tags: [Tag One, Tag Two, Tag Three]
dependencies: [package1>=1.0.0, package2>=2.0.0]
---
```

Sources: [CONTRIBUTING.md:129-139](), [docs/SKILL_TEMPLATE.md:1-9]()

---

## Field Specifications

### Field Summary Table

| Field | Required | Format | Max Length | Notes |
|-------|----------|--------|------------|-------|
| `name` | ✅ Yes | kebab-case | 64 chars | No quotes, lowercase with hyphens |
| `description` | ✅ Yes | Plain text | 1024 chars | No quotes, third person, includes when/what |
| `version` | ✅ Yes | Semantic version | N/A | Format: `MAJOR.MINOR.PATCH` |
| `author` | ✅ Yes | Plain text | N/A | Determines badge in marketplace |
| `license` | ✅ Yes | License ID | N/A | Typically `MIT` |
| `tags` | ✅ Yes | Array | N/A | Title Case, 5-10 tags |
| `dependencies` | ⚠️ Optional | Array | N/A | Version constraints with `>=` |

Sources: [CONTRIBUTING.md:142-151](), [docs/SKILL_CREATION_GUIDE.md:141-149]()

---

### Field: `name`

**Purpose:** Unique identifier for the skill used in CLI commands, plugin installation, and file paths.

**Validation Rules:**

```mermaid
graph LR
    Input["name field input"]
    
    Input --> Check1{Length <= 64?}
    Check1 -->|No| Fail1["❌ FAIL:<br/>name too long"]
    Check1 -->|Yes| Check2{kebab-case?}
    
    Check2 -->|No| Fail2["❌ FAIL:<br/>use lowercase-with-hyphens"]
    Check2 -->|Yes| Check3{No XML tags?}
    
    Check3 -->|No| Fail3["❌ FAIL:<br/>XML tags not allowed"]
    Check3 -->|Yes| Check4{No reserved words?}
    
    Check4 -->|No| Fail4["❌ FAIL:<br/>anthropic/claude reserved"]
    Check4 -->|Yes| Pass["✅ PASS"]
    
    style Pass fill:#e1ffe1,stroke:#00cc00,stroke-width:2px
    style Fail1 fill:#ffe1e1,stroke:#cc0000,stroke-width:2px
    style Fail2 fill:#ffe1e1,stroke:#cc0000,stroke-width:2px
    style Fail3 fill:#ffe1e1,stroke:#cc0000,stroke-width:2px
    style Fail4 fill:#ffe1e1,stroke:#cc0000,stroke-width:2px
```
Title: `name` Field Validation Flow

**Format Requirements:**
- Maximum 64 characters
- Lowercase letters only (a-z)
- Numbers allowed (0-9)
- Hyphens for word separation (`-`)
- No underscores, spaces, or other characters
- Must not contain XML tags
- Must not contain reserved words: "anthropic", "claude"

**Recommended Pattern:** Use gerund form (verb + -ing) for action-oriented names

**Valid Examples:**
```yaml
name: serving-llms
name: processing-pdfs
name: analyzing-data
name: grpo-rl-training
name: vllm-inference
```

**Invalid Examples:**
```yaml
name: "serving-llms"          # ❌ Quotes not allowed
name: Serving-LLMs             # ❌ Uppercase not allowed
name: serving_llms             # ❌ Underscores not allowed
name: llm server               # ❌ Spaces not allowed
name: this-is-an-extremely-long-name-that-exceeds-the-maximum-length  # ❌ > 64 chars
name: docs-helper              # ❌ Too vague (not descriptive)
name: claude-optimizer         # ❌ Contains reserved word
```

Sources: [docs/SKILL_CREATION_GUIDE.md:151-157](), [CONTRIBUTING.md:145]()

---

### Field: `description`

**Purpose:** Human-readable explanation of what the skill does and when to use it. This appears in marketplace listings, CLI search results, and plugin discovery.

**Validation Rules:**
- Minimum 1 character (non-empty)
- Maximum 1024 characters
- No XML tags allowed
- No surrounding quotes
- Must be third person ("Processes files..." not "I can help you...")
- Should include both **what** it does AND **when** to use it
- Should include key terms for discovery/search

**Structure Pattern:**

```
[Action verb] [object] using [key technology/method]. Use when [scenario 1], [scenario 2], or [scenario 3].
```

**Valid Examples:**

```yaml
description: Serves LLMs with high throughput using vLLM's PagedAttention and continuous batching. Use when deploying production LLM APIs, optimizing inference latency, or serving models with limited GPU memory.

description: Expert guidance for GRPO/RL fine-tuning with TRL for reasoning and task-specific model training. Use when training models with reinforcement learning, implementing RLHF pipelines, or optimizing for structured output.

description: Extracts text and tables from PDF files, fills forms, merges documents. Use when working with PDF files or when the user mentions PDFs, forms, or document extraction.
```

**Invalid Examples:**

```yaml
description: "I can help you process PDF files"  # ❌ First person + quotes
description: Helps with documents                 # ❌ Too vague
description: PDF processing                       # ❌ Doesn't explain when to use
description: <b>Processes PDFs</b>                # ❌ Contains XML tags
```

**Key Terms for Discovery:**

The description should include terms that users might search for or mention in conversation:
- Technology names (vLLM, TRL, PyTorch, etc.)
- Use cases (production deployment, fine-tuning, evaluation)
- Problem keywords (latency, throughput, memory, accuracy)
- File formats (PDF, JSON, CSV)
- Concepts (RLHF, inference, optimization)

Sources: [docs/SKILL_CREATION_GUIDE.md:159-165](), [CONTRIBUTING.md:176-186]()

---

### Field: `version`

**Purpose:** Semantic version identifier for the skill, enabling version tracking and breaking change management.

**Format:** `MAJOR.MINOR.PATCH`

**Semantic Versioning Rules:**
- **MAJOR**: Increment for breaking changes (incompatible API changes, major workflow restructures)
- **MINOR**: Increment for backward-compatible additions (new workflows, additional examples)
- **PATCH**: Increment for backward-compatible fixes (typo corrections, clarifications)

**Valid Examples:**
```yaml
version: 1.0.0      # Initial release
version: 1.2.3      # Minor update with patches
version: 2.0.0      # Breaking changes
```

**Invalid Examples:**
```yaml
version: 1          # ❌ Missing minor/patch
version: 1.0        # ❌ Missing patch
version: v1.0.0     # ❌ No 'v' prefix
version: "1.0.0"    # ❌ No quotes
```

Sources: [CONTRIBUTING.md:133](), [docs/SKILL_CREATION_GUIDE.md:147]()

---

### Field: `author`

**Purpose:** Identifies the skill's author. This field is **critical** for the automated marketplace sync workflow, which uses it to determine badge classification.

**Badge Classification Logic:**

```mermaid
graph LR
    Author["author field"]
    
    Author --> Check{Contains<br/>'Orchestra'?}
    
    Check -->|Yes| Official["source: orchestra<br/>Official Badge<br/>Storage: research-skills/orchestra/"]
    Check -->|No| Community["source: community<br/>Community Badge<br/>Storage: research-skills/community/"]
    
    Official --> OrchestraMarketplace["Orchestra Marketplace<br/>orchestra-research.com"]
    Community --> OrchestraMarketplace
    
    style Official fill:#fff4e1,stroke:#cc9900,stroke-width:2px
    style Community fill:#e1f5ff,stroke:#0066cc,stroke-width:2px
```
Title: Author-Based Skill Classification

**Valid Examples:**
```yaml
author: Orchestra Research        # → Official badge
author: Orchestra Team            # → Official badge
author: John Doe (Orchestra)      # → Official badge
author: Jane Smith                # → Community badge
author: Acme Corp                 # → Community badge
```

**Usage in Automated Sync:**

The GitHub Actions workflow [.github/workflows/sync-skills.yml]() extracts this field to classify skills:

1. Detect changed skills on push to main [.github/workflows/sync-skills.yml:19-63]()
2. Parse YAML frontmatter from each `SKILL.md` [.github/workflows/sync-skills.yml:90-94]()
3. Check if `author` contains "Orchestra" (case-insensitive) [CLAUDE.md:69]()
4. Set `source` parameter for API call accordingly [CLAUDE.md:69]()
5. Upload to appropriate Supabase storage path [CLAUDE.md:69]()

Sources: [CONTRIBUTING.md:134](), [.github/workflows/sync-skills.yml:90-109]()

---

### Field: `license`

**Purpose:** Specifies the license under which the skill is distributed.

**Format:** Use standard SPDX license identifier

**Common Values:**
```yaml
license: MIT              # Most common (permissive)
license: Apache-2.0       # Apache License 2.0
license: BSD-3-Clause     # BSD 3-Clause
license: GPL-3.0          # GNU GPL v3
```

**Requirements:**
- Must be a valid SPDX identifier
- Typically `MIT` for Orchestra Research skills
- No quotes around value

Sources: [CONTRIBUTING.md:135](), [docs/SKILL_CREATION_GUIDE.md:148]()

---

### Field: `tags`

**Purpose:** Array of searchable keywords for skill discovery in marketplaces and CLI search.

**Format Requirements:**
- YAML array syntax: `[Tag One, Tag Two, Tag Three]`
- 5-10 tags recommended
- No quotes around individual tags
- Title Case for all tags (capitalize first letter of each word)
- Acronyms in UPPERCASE (GRPO, TRL, RLHF, DPO, PPO, MLOps, RAG, API, PDF)

**Tag Categories:**

```mermaid
graph TB
    Tags["tags array"]
    
    Tags --> Tech["Technology Names<br/>vLLM, PyTorch, TRL, DeepSpeed"]
    Tags --> Concept["ML Concepts<br/>Reinforcement Learning, Fine-Tuning,<br/>Post-Training, Inference"]
    Tags --> UseCase["Use Cases<br/>Production Deployment, Evaluation,<br/>Optimization, Benchmarking"]
    Tags --> Domain["Domain Areas<br/>NLP, Computer Vision,<br/>Multimodal, Safety"]
    Tags --> Method["Methods/Algorithms<br/>GRPO, DPO, PPO, RLHF,<br/>PagedAttention, Flash Attention"]
    
    style Tags fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Tech fill:#e1f5ff,stroke:#0066cc
    style Concept fill:#e1ffe1,stroke:#00cc00
    style UseCase fill:#fff4e1,stroke:#cc9900
    style Domain fill:#ffe9e1,stroke:#cc6600
    style Method fill:#e9e1ff,stroke:#6600cc
```
Title: Recommended Tag Categories

**Valid Examples:**

```yaml
# Post-training skill
tags: [Reinforcement Learning, GRPO, TRL, Post-Training, RLHF, Reward Modeling, Reasoning, DPO, PPO, Structured Output]

# Inference skill
tags: [Inference, Serving, vLLM, PagedAttention, Production Deployment, High Throughput, GPU Optimization]

# Distributed training skill
tags: [Distributed Training, DeepSpeed, ZeRO Optimization, FSDP, Multi-GPU, Large Scale Training]
```

**Invalid Examples:**

```yaml
tags: ["Tag One", "Tag Two"]     # ❌ No quotes around tags
tags: [tag-one, tag-two]          # ❌ Use Title Case, not kebab-case
tags: [grpo, trl, rlhf]           # ❌ Acronyms should be UPPERCASE
tags: [vLLM]                      # ❌ Too few tags (need 5-10)
```

Sources: [CONTRIBUTING.md:153-163](), [docs/SKILL_CREATION_GUIDE.md:167-173]()

---

### Field: `dependencies`

**Purpose:** Lists Python packages (or other dependencies) required to use the skill. Optional field.

**Format Requirements:**
- YAML array syntax: `[package1>=1.0.0, package2>=2.0.0]`
- Include version constraints using `>=` operator
- No quotes around package names
- List core packages first, optional packages last
- Only include **direct dependencies** (packages users need to install)

**Version Constraint Syntax:**
- `>=` : Minimum version (recommended)
- `==` : Exact version (use sparingly)
- No operator: Any version (not recommended)

**Valid Examples:**

```yaml
# GRPO/RL training skill
dependencies: [transformers>=4.47.0, trl>=0.14.0, datasets>=3.2.0, peft>=0.14.0, torch]

# vLLM inference skill
dependencies: [vllm>=0.2.0, torch>=2.0.0, transformers>=4.35.0]

# PDF processing skill
dependencies: [pdfplumber>=0.9.0, PyPDF2>=3.0.0]

# No dependencies
dependencies: []
```

**Invalid Examples:**

```yaml
dependencies: ["transformers>=4.47.0"]   # ❌ No quotes
dependencies: [torch, numpy, pandas, scipy, sklearn, matplotlib, seaborn, ...]  # ❌ Too many (only direct deps)
dependencies: [transformers]  # ❌ Missing version constraint
```

**Omit When:**
- Skill requires no installation (pure guidance)
- Only uses Python standard library
- Dependencies are obvious from context

Sources: [CONTRIBUTING.md:165-174](), [docs/SKILL_CREATION_GUIDE.md:174-179]()

---

## Validation and Parsing

### Validation Workflow

```mermaid
graph TB
    PR["Pull Request Created"]
    
    PR --> Parse["Parse YAML Frontmatter<br/>Extract fields from SKILL.md"]
    
    Parse --> V1{All required<br/>fields present?}
    V1 -->|No| Fail1["❌ FAIL: Missing required field"]
    V1 -->|Yes| V2{name field<br/>valid?}
    
    V2 -->|No| Fail2["❌ FAIL: Invalid name format"]
    V2 -->|Yes| V3{description<br/>valid?}
    
    V3 -->|No| Fail3["❌ FAIL: Description too long/short/<br/>first person/contains XML"]
    V3 -->|Yes| V4{version<br/>valid?}
    
    V4 -->|No| Fail4["❌ FAIL: Invalid semantic version"]
    V4 -->|Yes| V5{tags<br/>present?}
    
    V5 -->|No| Fail5["❌ FAIL: Tags array required"]
    V5 -->|Yes| V6{YAML<br/>parseable?}
    
    V6 -->|No| Fail6["❌ FAIL: YAML syntax error"]
    V6 -->|Yes| Pass["✅ PASS: Valid frontmatter"]
    
    Pass --> Review["Manual Review"]
    
    Fail1 --> Fix["Contributor Fixes"]
    Fail2 --> Fix
    Fail3 --> Fix
    Fail4 --> Fix
    Fail5 --> Fix
    Fail6 --> Fix
    Fix --> PR
    
    style Pass fill:#e1ffe1,stroke:#00cc00,stroke-width:3px
    style Fail1 fill:#ffe1e1,stroke:#cc0000,stroke-width:2px
    style Fail2 fill:#ffe1e1,stroke:#cc0000,stroke-width:2px
    style Fail3 fill:#ffe1e1,stroke:#cc0000,stroke-width:2px
    style Fail4 fill:#ffe1e1,stroke:#cc0000,stroke-width:2px
    style Fail5 fill:#ffe1e1,stroke:#cc0000,stroke-width:2px
    style Fail6 fill:#ffe1e1,stroke:#cc0000,stroke-width:2px
```
Title: Frontmatter Validation Workflow

Sources: [CONTRIBUTING.md:442-458]()

---

### Manual Validation Command

Contributors can validate frontmatter locally before submitting:

```bash
# Test YAML parsing (Python)
python -c "import yaml; yaml.safe_load(open('SKILL.md').read().split('---')[1])"

# If successful: no output (returns silently)
# If failed: shows syntax error
```

This command:
1. Opens `SKILL.md`
2. Splits on `---` delimiters
3. Extracts the middle section (frontmatter)
4. Attempts to parse as YAML

Sources: [CONTRIBUTING.md:195]()

---

### Validation Checklist

Before submitting a PR, verify:

- [ ] YAML frontmatter is present at the very beginning of `SKILL.md`
- [ ] Frontmatter starts and ends with `---` on separate lines
- [ ] All six required fields are included (`name`, `description`, `version`, `author`, `license`, `tags`)
- [ ] No quotes around field values (except within arrays)
- [ ] `name` is kebab-case, <= 64 chars, no reserved words
- [ ] `description` is third person, includes what AND when, <= 1024 chars
- [ ] `version` follows semantic versioning (MAJOR.MINOR.PATCH)
- [ ] `tags` array has 5-10 tags in Title Case, acronyms UPPERCASE
- [ ] `dependencies` (if present) includes version constraints
- [ ] YAML is valid (test with Python command above)

Sources: [CONTRIBUTING.md:189-195]()

---

## Frontmatter Usage in Distribution System

### Distribution Flow

```mermaid
graph TB
    SKILL["SKILL.md with<br/>YAML Frontmatter"]
    
    SKILL --> Sync["GitHub Actions<br/>sync-skills.yml"]
    SKILL --> CLI["npm CLI Package<br/>packages/ai-research-skills/"]
    SKILL --> Plugin["Claude Plugin<br/>.claude-plugin/marketplace.json"]
    
    Sync --> Extract1["Extract author field"]
    Extract1 --> Badge{Contains<br/>'Orchestra'?}
    Badge -->|Yes| Official["source: orchestra"]
    Badge -->|No| Community["source: community"]
    Official --> API["POST /api/admin/sync-github-skill"]
    Community --> API
    API --> Supabase["Supabase Storage<br/>+ Database"]
    
    CLI --> Extract2["Extract all fields<br/>for skill discovery"]
    Extract2 --> Search["CLI search functionality<br/>npx ai-research-skills list"]
    Extract2 --> Install["CLI install workflow"]
    
    Plugin --> Extract3["Extract name + description"]
    Extract3 --> Marketplace["Claude Code Marketplace<br/>/plugin install <category>"]
    
    style SKILL fill:#f9f9f9,stroke:#333,stroke-width:3px
    style Sync fill:#e1ffe1,stroke:#00cc00,stroke-width:2px
    style CLI fill:#e1f5ff,stroke:#0066cc,stroke-width:2px
    style Plugin fill:#fff4e1,stroke:#cc9900,stroke-width:2px
```
Title: Frontmatter Integration in Distribution System

Sources: [docs/npm-package-plan.md](), [CLAUDE.md:60-82](), [.github/workflows/sync-skills.yml]()

---

### Automated Sync Pipeline

The GitHub Actions workflow [.github/workflows/sync-skills.yml]() uses frontmatter during automated distribution:

**Workflow Steps:**
1. **Detect Changes**: `git diff HEAD^..HEAD` identifies modified skills [.github/workflows/sync-skills.yml:23-63]()
2. **Extract Metadata**: Parse YAML frontmatter from each changed `SKILL.md` [.github/workflows/sync-skills.yml:90-94]()
3. **Author-Based Classification**: Check if `author` field contains "Orchestra" [CLAUDE.md:69]()
4. **Create Archive**: ZIP `SKILL.md` + `references/` directory [.github/workflows/sync-skills.yml:127-132]()
5. **API Upload**: POST to Orchestra API with metadata [CLAUDE.md:69]()
6. **Storage**: Save to `research-skills/orchestra/` or `research-skills/community/` [CLAUDE.md:69]()
7. **Database Update**: Insert/update record in `research_skills` table [CLAUDE.md:69]()

**Frontmatter Fields Used:**
- `name`: Skill identifier for database primary key [CLAUDE.md:69]()
- `description`: Displayed in marketplace listings [CLAUDE.md:69]()
- `author`: Determines badge classification (Official vs Community) [CLAUDE.md:69]()
- `version`: Version tracking for updates [CLAUDE.md:69]()
- `tags`: Enables tag-based filtering in marketplace [CLAUDE.md:69]()

Sources: [.github/workflows/sync-skills.yml]()

---

### CLI Package Usage

The npm CLI package ([docs/npm-package-plan.md]()) uses frontmatter for:

**Discovery:**
```bash
# List all skills with metadata
npx @orchestra-research/ai-research-skills list

# Search by tag
npx @orchestra-research/ai-research-skills search --tag "RLHF"

# Show skill info
npx @orchestra-research/ai-research-skills info vllm-inference
```

**Frontmatter Fields Used:**
- `name`: Primary identifier for commands [docs/npm-package-plan.md:106]()
- `description`: Displayed in skill listings [docs/npm-package-plan.md:106]()
- `tags`: Enables tag-based search/filtering [docs/npm-package-plan.md:90]()
- `dependencies`: Shown in info display, informs installation requirements [docs/npm-package-plan.md:126]()
- `version`: Displayed for version tracking [docs/npm-package-plan.md:188]()

Sources: [docs/npm-package-plan.md]()

---

### Claude Plugin Marketplace

The `.claude-plugin/marketplace.json` file registers skills for Claude Code's native marketplace. Each entry includes:

```json
{
  "name": "serving-llms-vllm",
  "source": "./10-inference-serving/vllm",
  "description": "Serves LLMs with high throughput using vLLM's PagedAttention and continuous batching. Use when deploying production LLM APIs or optimizing inference latency/throughput."
}
```

**Frontmatter Mapping:**
- `name` field → marketplace entry name (with category prefix) [CLAUDE.md:69]()
- `description` field → copied to marketplace entry [CLAUDE.md:69]()
- `source` → skill directory path [CLAUDE.md:69]()

**Installation:**
```bash
# Claude Code command
/plugin install 10-inference-serving@ai-research-skills
```

Sources: [CLAUDE.md:60-82]()

---

## Complete Examples

### Example 1: Post-Training Skill

```yaml
---
name: grpo-rl-training
description: Expert guidance for GRPO/RL fine-tuning with TRL for reasoning and task-specific model training. Use when training models with reinforcement learning, implementing RLHF pipelines, or optimizing for structured output.
version: 1.0.0
author: Orchestra Research
license: MIT
tags: [Reinforcement Learning, GRPO, TRL, Post-Training, RLHF, Reward Modeling, Reasoning, DPO, PPO, Structured Output]
dependencies: [transformers>=4.47.0, trl>=0.14.0, datasets>=3.2.0, peft>=0.14.0, torch]
---
```

**Key Features:**
- Gerund name: `grpo-rl-training`
- Description includes what (GRPO/RL fine-tuning) and when (RLHF pipelines, structured output)
- Multiple acronyms in UPPERCASE (GRPO, TRL, RLHF, DPO, PPO)
- Version constraints for all dependencies
- 10 tags covering technology, concepts, and use cases

Sources: [CONTRIBUTING.md:177-186]()

---

### Example 2: Inference Skill

```yaml
---
name: serving-llms
description: Serves LLMs with high throughput using vLLM's PagedAttention and continuous batching. Use when deploying production LLM APIs, optimizing inference latency, or serving models with limited GPU memory.
version: 1.0.0
author: Orchestra Research
license: MIT
tags: [Inference, Serving, vLLM, PagedAttention, Production Deployment, High Throughput, GPU Optimization]
dependencies: [vllm>=0.2.0, torch>=2.0.0, transformers>=4.35.0]
---
```

**Key Features:**
- Action-oriented name: `serving-llms`
- Clear use cases in description (production APIs, latency optimization)
- Technology-specific tags (vLLM, PagedAttention)
- Minimum version constraints for stability

Sources: [docs/SKILL_CREATION_GUIDE.md:183-193]()

---

### Example 3: Data Processing Skill

```yaml
---
name: processing-pdfs
description: Extracts text and tables from PDF files, fills forms, merges documents. Use when working with PDF files or when the user mentions PDFs, forms, or document extraction.
version: 1.0.0
author: Orchestra Research
license: MIT
tags: [PDF Processing, Text Extraction, Document Processing, Forms, Data Extraction]
dependencies: [pdfplumber>=0.9.0, PyPDF2>=3.0.0]
---
```

**Key Features:**
- Multiple use cases in single sentence
- Conversational trigger hint ("when the user mentions")
- Domain-specific tags (PDF Processing, Forms)
- Two complementary dependencies

Sources: [docs/SKILL_CREATION_GUIDE.md:196-206]()

---

### Example 4: Community Contribution

```yaml
---
name: custom-tokenizer
description: Implements custom tokenization algorithms for domain-specific text processing. Use when standard tokenizers fail on specialized vocabulary, code, or structured data.
version: 1.0.0
author: Jane Doe
license: Apache-2.0
tags: [Tokenization, NLP, Text Processing, Custom Algorithm, Domain-Specific]
dependencies: [tokenizers>=0.13.0, regex>=2023.0.0]
---
```

**Key Features:**
- Community author (no "Orchestra" → Community badge)
- Apache-2.0 license (alternative to MIT)
- Domain-specific focus in description
- Regex dependency for pattern matching

Sources: [CLAUDE.md:69](), [CONTRIBUTING.md:148]()

---

## Common Errors and Fixes

### Error: YAML Parsing Failure

**Symptom:**
```
yaml.scanner.ScannerError: while scanning for the next token
found character '\t' that cannot start any token
```

**Cause:** Tab characters in YAML (use spaces only)

**Fix:**
```yaml
# ❌ WRONG (tabs)
tags:	[Tag One, Tag Two]

# ✅ CORRECT (spaces)
tags: [Tag One, Tag Two]
```

---

### Error: Missing Required Fields

**Symptom:**
```
Validation failed: Missing required field 'author'
```

**Cause:** One of the six required fields is missing

**Fix:** Add all required fields:
```yaml
---
name: skill-name
description: Description here
version: 1.0.0
author: Orchestra Research
license: MIT
tags: [Tag One, Tag Two]
---
```

---

### Error: Invalid Name Format

**Symptom:**
```
Validation failed: name must be kebab-case (lowercase with hyphens)
```

**Cause:** Name contains uppercase, underscores, or spaces

**Fix:**
```yaml
# ❌ WRONG
name: Serving_LLMs

# ✅ CORRECT
name: serving-llms
```

---

### Error: Description Too Long

**Symptom:**
```
Validation failed: description exceeds 1024 characters
```

**Cause:** Description is too verbose

**Fix:** Condense to essential information:
```yaml
# ❌ WRONG (verbose)
description: This skill provides comprehensive guidance for serving Large Language Models (LLMs) using the vLLM inference engine, which is a high-performance system that implements PagedAttention memory management and continuous batching for optimal throughput. You should use this skill when you need to deploy LLMs in production environments, when you're concerned about inference latency and want to optimize it, or when you're working with limited GPU memory and need efficient serving... [continues]

# ✅ CORRECT (concise)
description: Serves LLMs with high throughput using vLLM's PagedAttention and continuous batching. Use when deploying production LLM APIs, optimizing inference latency, or serving models with limited GPU memory.
```

---

### Error: First-Person Description

**Symptom:**
```
Validation failed: description should be third person
```

**Cause:** Description uses first person ("I can help...")

**Fix:**
```yaml
# ❌ WRONG
description: I can help you process PDF files and extract text

# ✅ CORRECT
description: Extracts text and tables from PDF files
```

Sources: [docs/SKILL_CREATION_GUIDE.md:208-215]()

---

## Validation Implementation

### Python Validation Script Example

```python
import yaml
import re

def validate_frontmatter(skill_md_path):
    """Validate YAML frontmatter in SKILL.md file."""
    with open(skill_md_path, 'r') as f:
        content = f.read()
    
    # Extract frontmatter
    parts = content.split('---')
    if len(parts) < 3:
        return False, "No YAML frontmatter found"
    
    frontmatter = parts[1]
    
    try:
        data = yaml.safe_load(frontmatter)
    except yaml.YAMLError as e:
        return False, f"YAML parsing error: {e}"
    
    # Check required fields
    required = ['name', 'description', 'version', 'author', 'license', 'tags']
    for field in required:
        if field not in data:
            return False, f"Missing required field: {field}"
    
    # Validate name (kebab-case, max 64 chars)
    name = data['name']
    if not re.match(r'^[a-z0-9-]+$', name):
        return False, "name must be kebab-case (lowercase with hyphens)"
    if len(name) > 64:
        return False, "name must be <= 64 characters"
    if 'anthropic' in name or 'claude' in name:
        return False, "name cannot contain reserved words"
    
    # Validate description (1-1024 chars, no XML)
    desc = data['description']
    if len(desc) < 1 or len(desc) > 1024:
        return False, "description must be 1-1024 characters"
    if '<' in desc or '>' in desc:
        return False, "description cannot contain XML tags"
    if desc.lower().startswith('i can'):
        return False, "description should be third person"
    
    # Validate version (semantic versioning)
    version = data['version']
    if not re.match(r'^\d+\.\d+\.\d+$', version):
        return False, "version must be semantic (MAJOR.MINOR.PATCH)"
    
    # Validate tags (array)
    if not isinstance(data['tags'], list):
        return False, "tags must be an array"
    if len(data['tags']) < 1:
        return False, "tags array cannot be empty"
    
    return True, "Valid frontmatter"

# Usage
valid, message = validate_frontmatter('06-post-training/grpo-rl-training/SKILL.md')
print(message)
```

This validation script checks all core requirements and can be integrated into CI/CD pipelines.

Sources: [CONTRIBUTING.md:195](), [docs/SKILL_CREATION_GUIDE.md:151-179]()

---

