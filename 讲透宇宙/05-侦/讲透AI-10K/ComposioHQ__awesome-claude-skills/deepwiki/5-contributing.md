<!-- source: DeepWiki mcp.deepwiki.com · repo ComposioHQ/awesome-claude-skills · page 5 Contributing · fetched 2026-11-19 -->

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This page documents the technical contribution workflow for adding Claude Skills to the awesome-claude-skills repository. The contribution system enforces quality through multi-gate validation, structured file requirements, and automated discoverability updates to both `README.md` and `marketplace.json`.

## System Architecture

The contribution process involves three core files that must remain synchronized:

| File | Purpose | Updated By |
|------|---------|------------|
| `CONTRIBUTING.md` | Defines contribution requirements and workflow | Repository maintainers |
| `README.md` | Human-readable skill catalog, organized by category | Contributors during PR |
| `marketplace.json` | Machine-readable skill registry (29 skills) | Not currently updated by contributors |

The system enforces a real-world-use-case requirement: all skills must be based on actual usage patterns, not hypothetical scenarios. Contributors must search existing skills to prevent duplicates and provide attribution for workflow sources.

Sources: [CONTRIBUTING.md:1-10](), [README.md:1-50]()

## Contribution Quality Gates

The contribution workflow enforces quality through sequential validation:

```mermaid
graph TB
    subgraph "Pre-Submission Validation"
        PreCheck1["Real use case verification<br/>[CONTRIBUTING.md:7]"]
        PreCheck2["Duplicate search<br/>[CONTRIBUTING.md:8]"]
        PreCheck3["Attribution identification<br/>[CONTRIBUTING.md:9]"]
    end
    
    subgraph "Seven Mandatory Requirements [CONTRIBUTING.md:11-21]"
        Req1["1. Solve real problem<br/>Not theoretical"]
        Req2["2. Well-documented<br/>Clear instructions + examples"]
        Req3["3. Accessible<br/>Non-technical language"]
        Req4["4. Include examples<br/>Real-world usage"]
        Req5["5. Tested<br/>Claude.ai + Code + API"]
        Req6["6. Safe<br/>Confirm destructive ops"]
        Req7["7. Portable<br/>Cross-platform compatible"]
    end
    
    subgraph "File Structure Validation"
        FileCheck1["skill-name/ directory exists<br/>[CONTRIBUTING.md:25-30]"]
        FileCheck2["SKILL.md with YAML frontmatter<br/>[CONTRIBUTING.md:32-40]"]
        FileCheck3["README.md category update<br/>[CONTRIBUTING.md:96-111]"]
    end
    
    subgraph "Pull Request Review"
        PRCheck1["PR title format:<br/>'Add [Skill Name] skill'<br/>[CONTRIBUTING.md:127]"]
        PRCheck2["PR description completeness<br/>[CONTRIBUTING.md:128-132]"]
        PRCheck3["Community code review"]
    end
    
    Submit["Contributor Submits"]
    Accept["Merge to main branch"]
    Reject["Request changes"]
    
    Submit --> PreCheck1
    PreCheck1 --> PreCheck2
    PreCheck2 --> PreCheck3
    PreCheck3 --> Req1
    Req1 --> Req2
    Req2 --> Req3
    Req3 --> Req4
    Req4 --> Req5
    Req5 --> Req6
    Req6 --> Req7
    Req7 --> FileCheck1
    FileCheck1 --> FileCheck2
    FileCheck2 --> FileCheck3
    FileCheck3 --> PRCheck1
    PRCheck1 --> PRCheck2
    PRCheck2 --> PRCheck3
    PRCheck3 --> Decision{"All gates pass?"}
    Decision -->|Yes| Accept
    Decision -->|No| Reject
    Reject --> Req2
```

Sources: [CONTRIBUTING.md:5-21](), [CONTRIBUTING.md:123-133]()

## File System Changes During Contribution

The contribution process creates and modifies specific files in the repository:

```mermaid
graph TB
    subgraph "Repository Before Contribution"
        OldREADME["README.md<br/>5 categories, N skills"]
        OldMarketplace["marketplace.json<br/>29 registered skills"]
        OldContrib["CONTRIBUTING.md<br/>Guidelines"]
        ExistingSkills["Existing skill directories:<br/>artifacts-builder/<br/>brand-guidelines/<br/>canvas-design/<br/>..."]
    end
    
    subgraph "Contributor Actions: File Creation"
        NewDir["mkdir skill-name/<br/>[CONTRIBUTING.md:25]"]
        NewSKILL["Create skill-name/SKILL.md<br/>Lines 1-4: YAML frontmatter<br/>Lines 6+: Content sections<br/>[CONTRIBUTING.md:32-94]"]
        OptionalScripts["Optional: skill-name/scripts/<br/>Helper executables"]
        OptionalTemplates["Optional: skill-name/templates/<br/>Document templates"]
        OptionalResources["Optional: skill-name/resources/<br/>Reference files"]
    end
    
    subgraph "Contributor Actions: File Modification"
        UpdateREADME["Modify README.md<br/>Insert alphabetically in category<br/>Format: - [Name](./skill-name/) - Description.<br/>[CONTRIBUTING.md:96-111]"]
    end
    
    subgraph "Repository After Merge"
        NewREADME["README.md<br/>5 categories, N+1 skills"]
        NewMarketplace["marketplace.json<br/>29 skills (unchanged by contributor)"]
        NewSkillDir["skill-name/<br/>SKILL.md + optional dirs"]
    end
    
    OldREADME --> UpdateREADME
    OldContrib -.governs.-> NewDir
    
    NewDir --> NewSKILL
    NewSKILL -.may include.-> OptionalScripts
    NewSKILL -.may include.-> OptionalTemplates
    NewSKILL -.may include.-> OptionalResources
    
    UpdateREADME --> NewREADME
    NewSKILL --> NewSkillDir
    OptionalScripts --> NewSkillDir
    OptionalTemplates --> NewSkillDir
    OptionalResources --> NewSkillDir
    
    ExistingSkills --> NewSkillDir
    OldMarketplace --> NewMarketplace
```

**File Path Naming Convention:**
- Skill directory: lowercase with hyphens (e.g., `content-research-writer/`, `meeting-insights-analyzer/`)
- SKILL.md: uppercase filename, located at `skill-name/SKILL.md`
- Optional directories: `scripts/`, `templates/`, `resources/` (all lowercase)

Sources: [CONTRIBUTING.md:23-30](), [CONTRIBUTING.md:96-111]()

## Git Workflow Commands

The standard contribution workflow follows this command sequence:

```bash
# 1. Fork repository via GitHub UI
# Repository: https://github.com/ComposioHQ/awesome-claude-skills

# 2. Clone your fork
git clone https://github.com/YOUR-USERNAME/awesome-claude-skills.git
cd awesome-claude-skills

# 3. Create feature branch with naming convention from [CONTRIBUTING.md:116]
git checkout -b add-skill-name

# 4. Create skill directory and SKILL.md per [CONTRIBUTING.md:25-30]
mkdir skill-name
touch skill-name/SKILL.md

# 5. Edit SKILL.md with YAML frontmatter [CONTRIBUTING.md:32-40]
# --- 
# name: skill-name
# description: One-sentence description
# ---

# 6. Update README.md in appropriate category [CONTRIBUTING.md:96-111]
# Add entry in alphabetical order within category section

# 7. Stage changes
git add skill-name/
git add README.md

# 8. Commit with format from [CONTRIBUTING.md:119]
git commit -m "Add [Skill Name] skill"

# 9. Push to your fork [CONTRIBUTING.md:120]
git push origin add-skill-name

# 10. Open Pull Request via GitHub UI
# PR Title format: "Add [Skill Name] skill" [CONTRIBUTING.md:127]
# PR Description must include [CONTRIBUTING.md:128-132]:
#   - What problem it solves
#   - Who uses this workflow
#   - Attribution/inspiration source
#   - Example of how it's used
```

Sources: [CONTRIBUTING.md:114-121]()

## YAML Frontmatter Schema

The `SKILL.md` file must begin with YAML frontmatter adhering to this schema:

```yaml
---
name: skill-name              # Must match directory name (lowercase, hyphens)
description: One-sentence description of what this skill does and when to use it.
---
```

**Schema Constraints:**
- `name` field must match parent directory name exactly
- `description` field must be a single sentence
- YAML frontmatter occupies lines 1-4 of `SKILL.md`
- Three hyphens (`---`) delimit the frontmatter block

**Example from repository:**
```yaml
---
name: artifacts-builder
description: Creates complex HTML artifacts with React, TypeScript, and shadcn/ui components for interactive web applications.
---
```

Sources: [CONTRIBUTING.md:37-40]()

## Skill Directory Structure: Code Examples

The following examples show actual skill directory structures from the repository:

**Minimal Structure (brand-guidelines):**
```
brand-guidelines/
└── SKILL.md
```

**With Scripts (artifacts-builder):**
```
artifacts-builder/
├── SKILL.md
├── scripts/
│   ├── init-artifact.sh          # Project scaffolder
│   ├── bundle-artifact.sh        # Single-file bundler
│   └── shadcn-components.tar.gz  # 40+ UI components
└── LICENSE.txt
```

**With Resources (canvas-design):**
```
canvas-design/
├── SKILL.md
├── canvas-fonts/
│   ├── Geist-Bold.otf
│   ├── Geist-Medium.otf
│   ├── GeistMono-Regular.otf
│   ├── Inter-Regular.ttf
│   ├── Merriweather-Regular.ttf
│   └── SourceSansPro-Regular.ttf
└── canvas-fonts-licenses/
    ├── GEIST_LICENSE.txt
    ├── INTER_LICENSE.txt
    ├── MERRIWEATHER_LICENSE.txt
    └── SOURCE_SANS_PRO_LICENSE.txt
```

**Directory Naming Rules [CONTRIBUTING.md:25]:**
- Use lowercase letters only
- Separate words with hyphens (kebab-case)
- Examples: `skill-creator`, `meeting-insights-analyzer`, `competitive-ads-extractor`

Sources: [CONTRIBUTING.md:23-30](), [artifacts-builder/SKILL.md:1](), [canvas-design/SKILL.md:1]()

## SKILL.md Content Structure

The `SKILL.md` template defines eight mandatory sections following the YAML frontmatter:

```mermaid
graph TB
    Frontmatter["Lines 1-4: YAML Frontmatter<br/>--- name / description ---"]
    
    subgraph "Required Sections [CONTRIBUTING.md:42-93]"
        Title["Line 6: # Skill Name<br/>H1 heading"]
        Desc["Line 8+: Detailed Description<br/>Paragraph explaining skill purpose"]
        When["## When to Use This Skill<br/>Bullet list of use cases"]
        What["## What This Skill Does<br/>Numbered list of capabilities"]
        How["## How to Use<br/>### Basic Usage + ### Advanced Usage<br/>Code blocks with example prompts"]
        Example["## Example<br/>**User**: prompt<br/>**Output**: result"]
        Tips["## Tips<br/>Bullet list of best practices"]
        UseCases["## Common Use Cases<br/>Bullet list of scenarios"]
    end
    
    Optional["Optional: **Inspired by:** [Source]<br/>Attribution line"]
    
    Frontmatter --> Title
    Title --> Desc
    Desc --> When
    When --> What
    What --> How
    How --> Example
    Example -.may include.-> Optional
    Example --> Tips
    Tips --> UseCases
```

**Section-by-Section Requirements:**

| Section | Format | Example |
|---------|--------|---------|
| `# Skill Name` | H1 heading | `# Content Research Writer` |
| Description | Paragraph | "This skill assists in writing high-quality..." |
| `## When to Use This Skill` | Bullet list | `- When writing blog posts or articles` |
| `## What This Skill Does` | Numbered list | `1. **Research**: Conducts research...` |
| `## How to Use` | Code blocks | ` ```\nWrite an article about...\n``` ` |
| `## Example` | User/Output format | `**User**: "Analyze this meeting transcript"`|
| `## Tips` | Bullet list | `- Be specific about the topic` |
| `## Common Use Cases` | Bullet list | `- Writing technical documentation` |

Sources: [CONTRIBUTING.md:32-94]()

## README.md Category Mapping

Skills must be inserted into one of five category sections in `README.md`. Each category corresponds to specific line ranges in the file:

| Category | README.md Line Range | Skill Count | Category Description [CONTRIBUTING.md:165-180] |
|----------|---------------------|-------------|------------------------------------------|
| **Business & Marketing** | Lines 88-95 (approx) | 5 skills | Lead generation, competitive research, branding, business development |
| **Communication & Writing** | Lines 97-102 (approx) | 3 skills | Improving communication, analyzing conversations, creating content |
| **Creative & Media** | Lines 104-112 (approx) | 6 skills | Working with images, videos, audio, creative content |
| **Development** | Lines 114-123 (approx) | 7 skills | Software development, documentation, technical workflows |
| **Productivity & Organization** | Lines 125-135 (approx) | 8 skills | Organizing files, managing tasks, personal productivity |

**README.md Entry Format [CONTRIBUTING.md:107-109]:**
```markdown
- [Skill Name](./skill-name/) - One-sentence description. Inspired by [Person/Source].
```

**Format Constraints:**
- No emojis in skill entries [CONTRIBUTING.md:111]
- Alphabetical order within category [CONTRIBUTING.md:105]
- Period at end of description [CONTRIBUTING.md:111]
- Relative path using `./skill-name/` format [CONTRIBUTING.md:107]
- Attribution when applicable [CONTRIBUTING.md:109]

**Example Entry from README.md:**
```markdown
- [Artifacts Builder](./artifacts-builder/) - Creates complex HTML artifacts with React, TypeScript, and shadcn/ui components for interactive web applications.
```

Sources: [CONTRIBUTING.md:96-111](), [README.md:88-135]()

## Pull Request Specification

Pull requests must conform to the following structure:

**PR Title Format [CONTRIBUTING.md:127]:**
```
Add [Skill Name] skill
```
Example: `Add Content Research Writer skill`

**PR Description Requirements [CONTRIBUTING.md:128-132]:**

| Required Component | Description | Example |
|-------------------|-------------|---------|
| **Problem Statement** | What problem it solves | "Solves the challenge of writing well-researched articles with proper citations" |
| **User Identification** | Who uses this workflow | "Content writers, bloggers, technical documentation teams" |
| **Attribution** | Inspiration source | "Inspired by Teresa Torres's content research process" |
| **Usage Example** | How it's used | "User asks: 'Write an article about Rust memory safety' and receives researched content with citations" |

**Changed Files in PR:**
```
skill-name/SKILL.md              # New file: skill definition
README.md                        # Modified: add entry to category section
```

**Review Checklist [CONTRIBUTING.md:11-21]:**
- ☐ Skill solves real problem (not theoretical)
- ☐ SKILL.md contains all required sections
- ☐ README.md entry in correct category, alphabetically sorted
- ☐ Examples demonstrate practical usage
- ☐ Attribution included if based on existing workflow
- ☐ Tested on at least one Claude platform
- ☐ Safe operations (confirmation prompts for destructive actions)

Sources: [CONTRIBUTING.md:123-133]()

## Attribution Format Specifications

The repository supports multiple attribution formats in the `SKILL.md` file:

**Individual Attribution [CONTRIBUTING.md:151]:**
```markdown
**Inspired by:** [Person Name]'s workflow
```

**Company/Team Attribution [CONTRIBUTING.md:155-156]:**
```markdown
**Credit:** Based on [Company/Team]'s process
```

**Attribution Examples from Repository [CONTRIBUTING.md:160-163]:**

| Attribution Type | Format |
|-----------------|--------|
| Individual workflow | `**Inspired by:** Dan Shipper's meeting analysis workflow` |
| Individual process | `**Inspired by:** Teresa Torres's content research process` |
| Company process | `**Credit:** Based on Notion's documentation workflow` |

**Placement in SKILL.md:**
- Appears in the `## Example` section
- Located after the output example, before `## Tips`
- Only included when skill is based on existing workflow

**README.md Attribution Format [CONTRIBUTING.md:109]:**
```markdown
- [Skill Name](./skill-name/) - Description. Inspired by [Person/Source].
```

Sources: [CONTRIBUTING.md:146-164]()

## Code of Conduct

The contribution guidelines enforce these principles [CONTRIBUTING.md:134-140]:

| Principle | Enforcement Mechanism |
|-----------|----------------------|
| **Respectful & Constructive** | Community review rejects negative/unhelpful feedback |
| **Credit Original Sources** | Attribution required in SKILL.md and README.md |
| **Focus on Practicality** | Requirement #1: "Solve a real problem" [CONTRIBUTING.md:15] |
| **Clear Documentation** | Requirement #2: "Be well-documented" [CONTRIBUTING.md:16] |
| **Test Before Submit** | Requirement #5: "Be tested" [CONTRIBUTING.md:19] |

Sources: [CONTRIBUTING.md:134-140]()

## Platform Testing Requirements

Requirement #5 mandates cross-platform testing [CONTRIBUTING.md:19]. Skills must be verified on applicable platforms:

| Platform | Testing Method | File Location |
|----------|----------------|---------------|
| **Claude.ai** | 1. Click 🧩 icon in chat<br/>2. Add skill from marketplace<br/>3. Test activation on relevant prompts | Web interface |
| **Claude Code** | 1. Copy skill to `~/.config/claude-code/skills/`<br/>2. Verify auto-load on startup<br/>3. Test activation in CLI | `~/.config/claude-code/skills/skill-name/` |
| **Claude API** | 1. Pass skill-id in `skills` parameter<br/>2. Execute programmatically<br/>3. Verify response format | API client code |

**Testing Checklist:**
- ☐ Skill activates when relevant to user prompt
- ☐ Instructions are clear and executable
- ☐ Examples produce expected output
- ☐ Safety prompts appear for destructive operations
- ☐ Attribution displays correctly
- ☐ No platform-specific bugs or incompatibilities

Sources: [CONTRIBUTING.md:19](), [README.md:183-193]()

## Contribution Error Prevention

Common mistakes and how to avoid them:

| Common Error | Prevention | Validation |
|--------------|-----------|------------|
| **Duplicate skill** | Search README.md for similar functionality [CONTRIBUTING.md:8] | Check all 5 category sections |
| **Incorrect directory name** | Use lowercase + hyphens [CONTRIBUTING.md:25] | Example: `meeting-insights`, not `Meeting_Insights` |
| **Missing YAML frontmatter** | Include lines 1-4 with `---` delimiters [CONTRIBUTING.md:37-40] | Must have `name:` and `description:` fields |
| **Wrong category** | Review category descriptions [CONTRIBUTING.md:165-180] | Business/Communication/Creative/Development/Productivity |
| **Non-alphabetical README** | Sort entries alphabetically within category [CONTRIBUTING.md:105] | Compare with existing entries |
| **Missing attribution** | Include if based on existing workflow [CONTRIBUTING.md:9] | Format: `**Inspired by:** [Source]` |
| **Theoretical use case** | Base on real-world usage [CONTRIBUTING.md:7] | Requirement #1: "Solve a real problem" |
| **Untested skill** | Test on at least one platform [CONTRIBUTING.md:19] | Claude.ai, Claude Code, or API |

Sources: [CONTRIBUTING.md:5-21](), [CONTRIBUTING.md:96-111]()

## Pre-Submission Checklist

Validate all requirements before submitting a pull request:

**File Structure Validation:**
```
☐ skill-name/ directory exists (lowercase, hyphens) [CONTRIBUTING.md:25]
☐ skill-name/SKILL.md exists [CONTRIBUTING.md:29]
☐ SKILL.md lines 1-4: YAML frontmatter with name + description [CONTRIBUTING.md:37-40]
☐ SKILL.md contains all 8 required sections [CONTRIBUTING.md:42-93]
☐ Optional directories use correct names: scripts/, templates/, resources/
```

**README.md Validation:**
```
☐ Entry added to correct category section [CONTRIBUTING.md:98-103]
☐ Entry is alphabetically sorted within category [CONTRIBUTING.md:105]
☐ Format: - [Name](./skill-name/) - Description. [CONTRIBUTING.md:107]
☐ No emojis in entry [CONTRIBUTING.md:111]
☐ Period at end of description [CONTRIBUTING.md:111]
☐ Attribution included if applicable [CONTRIBUTING.md:109]
```

**Seven Mandatory Requirements [CONTRIBUTING.md:13-21]:**
```
☐ 1. Solves real problem (not theoretical)
☐ 2. Well-documented (clear instructions + examples)
☐ 3. Accessible (non-technical language)
☐ 4. Includes examples (real-world usage)
☐ 5. Tested (Claude.ai, Claude Code, and/or API)
☐ 6. Safe (confirmation prompts for destructive operations)
☐ 7. Portable (cross-platform compatible)
```

**Git Operations:**
```
☐ Branch name: add-skill-name [CONTRIBUTING.md:116]
☐ Commit message: "Add [Skill Name] skill" [CONTRIBUTING.md:119]
☐ PR title: "Add [Skill Name] skill" [CONTRIBUTING.md:127]
☐ PR description includes: problem, users, attribution, example [CONTRIBUTING.md:128-132]
```

Sources: [CONTRIBUTING.md:1-144]()

## Getting Help

Contributors can get assistance through the following channels:

- **Open an Issue**: For questions about contributing or structuring skills
- **GitHub Discussions**: Community discussion at https://community.anthropic.com
- **Review Existing Skills**: Study well-documented skills like `artifacts-builder`, `brand-guidelines`, or `canvas-design` as examples

Sources: [CONTRIBUTING.md:142-144](), [README.md:258-262]()

---

