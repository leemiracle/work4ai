<!-- source: DeepWiki mcp.deepwiki.com · repo BehiSecc/awesome-claude-skills · page 5 Contributing to the Registry · fetched 2026-11-19 -->

# Contributing to the Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document describes the process for contributing to the Awesome Claude Skills registry, including the fork/pull request workflow, issue reporting mechanisms, and the meta-tools that facilitate skill creation. This page focuses on modifying the registry itself (the README.md file); for information about creating new skills to add to external repositories, see [Meta-Tools for Skill Creation](#5.1). For specific formatting and style guidelines, see [Contribution Guidelines](#5.2).

## Purpose and Scope

The contribution system enables community members to:
- Add new skill entries to the registry
- Update existing skill descriptions or links
- Report broken links or outdated information
- Propose new categories or reorganizations
- Improve documentation clarity

All contributions modify a single file: [README.md:1-106](). The registry contains no executable code—only curated metadata linking to external skill repositories.

## Registry Architecture

### Single-File Registry Structure

The entire registry is implemented in [README.md:1-106](), organized into the following sections:

```mermaid
graph TB
    subgraph "README.md Structure"
        header["Header<br/>[README.md:1-1]()"]
        toc["Table of Contents<br/>[README.md:3-13]()"]
        
        subgraph "Category Sections [lines 17-91]"
            cat1["Document Skills<br/>[README.md:17-21]()"]
            cat2["Development & Code Tools<br/>[README.md:25-32]()"]
            cat3["Data & Analysis<br/>[README.md:36-38]()"]
            cat4["Scientific & Research Tools<br/>[README.md:42-46]()"]
            cat5["Writing & Research<br/>[README.md:50-55]()"]
            cat6["Learning & Knowledge<br/>[README.md:58-60]()"]
            cat7["Media & Content<br/>[README.md:64-68]()"]
            cat8["Collaboration & Project Management<br/>[README.md:72-76]()"]
            cat9["Security & Web Testing<br/>[README.md:79-83]()"]
            cat10["Utility & Automation<br/>[README.md:87-91]()"]
        end
        
        contrib["Contribution Section<br/>[README.md:93-101]()"]
        contact["Contact Section<br/>[README.md:103-105]()"]
    end
    
    header --> toc
    toc --> cat1
    toc --> cat2
    toc --> cat3
    toc --> cat4
    toc --> cat5
    toc --> cat6
    toc --> cat7
    toc --> cat8
    toc --> cat9
    toc --> cat10
    
    cat1 --> contrib
    cat2 --> contrib
    cat3 --> contrib
    cat4 --> contrib
    cat5 --> contrib
    cat6 --> contrib
    cat7 --> contrib
    cat8 --> contrib
    cat9 --> contrib
    cat10 --> contrib
    
    contrib --> contact
```

**Sources:** [README.md:1-106]()

### Skill Entry Format

Each skill entry follows a consistent markdown format defined in lines 18-91:

| Component | Syntax | Example |
|-----------|--------|---------|
| List marker | `- ` | `- ` |
| Skill name (hyperlink) | `[name](url)` | `[docx](https://github.com/anthropics/skills/tree/main/document-skills/docx)` |
| Separator | ` - ` | ` - ` |
| Description | Free text ending with period | `Create, edit, analyze Word docs with tracked changes, comments, formatting.` |

Example from [README.md:18]():
```markdown
- [docx](https://github.com/anthropics/skills/tree/main/document-skills/docx) - Create, edit, analyze Word docs with tracked changes, comments, formatting.
```

**Sources:** [README.md:18-91]()

## Contribution Workflows

### Fork/Pull Request Process

The standard contribution workflow is documented in [README.md:93-99]():

```mermaid
graph TB
    original["BehiSecc/awesome-claude-skills<br/>Original Repository"]
    
    fork["Fork Repository<br/>(GitHub UI)"]
    clone["Clone Fork to Local<br/>git clone"]
    
    subgraph "Local Development"
        checkout["Create Feature Branch<br/>git checkout -b"]
        
        subgraph "Modify README.md"
            add_toc["Update Table of Contents<br/>[README.md:3-13]()"]
            add_category["Add/Modify Category Section<br/>[README.md:17-91]()"]
            format_entry["Format Skill Entry<br/>Markdown: - [name](url) - description"]
        end
        
        commit["Stage and Commit<br/>git add README.md<br/>git commit -m"]
        push["Push to Fork<br/>git push origin branch-name"]
    end
    
    pr["Create Pull Request<br/>(GitHub UI)"]
    review["Maintainer Review"]
    merge["Merge to Main"]
    
    original --> fork
    fork --> clone
    clone --> checkout
    checkout --> add_toc
    checkout --> add_category
    checkout --> format_entry
    
    add_toc --> commit
    add_category --> commit
    format_entry --> commit
    
    commit --> push
    push --> pr
    pr --> review
    review --> merge
    merge --> original
```

**Sources:** [README.md:93-99]()

### Step-by-Step Fork/PR Instructions

#### 1. Fork the Repository
Navigate to `https://github.com/BehiSecc/awesome-claude-skills` and click "Fork" in the GitHub UI.

#### 2. Clone Your Fork
```bash
git clone https://github.com/YOUR_USERNAME/awesome-claude-skills.git
cd awesome-claude-skills
```

#### 3. Create a Feature Branch
```bash
git checkout -b add-skill-name
```

#### 4. Modify README.md
Edit [README.md:1-106]() following these patterns:

**Adding a new skill to an existing category:**
- Locate the appropriate category section ([README.md:17-91]())
- Add a new line in the same format as surrounding entries
- Maintain alphabetical ordering within the category (optional but preferred)

Example addition to Development & Code Tools [README.md:25-32]():
```markdown
- [new-skill-name](https://github.com/username/skill-repo) - Brief description of capabilities.
```

**Adding a new category:**
- Add category link to Table of Contents [README.md:3-13]()
- Create new category section with appropriate emoji and header
- Add skill entries in standard format

#### 5. Commit Changes
```bash
git add README.md
git commit -m "Add [skill-name] to [category] category"
```

#### 6. Push to Your Fork
```bash
git push origin add-skill-name
```

#### 7. Create Pull Request
Navigate to your fork on GitHub and click "Compare & pull request". Provide:
- Clear title describing the change
- Description of the skill being added (if applicable)
- Verification that links work and descriptions are accurate

**Sources:** [README.md:93-99]()

### Issue Reporting Workflow

Alternative contribution path for users who do not wish to submit code changes directly, documented in [README.md:101]():

```mermaid
graph LR
    subgraph "Issue Types"
        broken["Broken Link"]
        outdated["Outdated Information"]
        suggestion["New Skill Suggestion"]
        improvement["Documentation Improvement"]
    end
    
    issue["Open GitHub Issue<br/>(BehiSecc/awesome-claude-skills)"]
    
    maintainer["Maintainer Triages"]
    
    subgraph "Resolution Paths"
        fix_direct["Maintainer Fixes Directly"]
        request_pr["Maintainer Requests PR from Reporter"]
        discussion["Discussion/Refinement"]
    end
    
    broken --> issue
    outdated --> issue
    suggestion --> issue
    improvement --> issue
    
    issue --> maintainer
    
    maintainer --> fix_direct
    maintainer --> request_pr
    maintainer --> discussion
    
    fix_direct --> close["Close Issue"]
    request_pr --> close
    discussion --> close
```

**Issue Reporting Guidelines:**

| Issue Type | Template |
|-----------|----------|
| **Broken Link** | Title: `[Broken Link] skill-name`<br/>Body: Link URL, observed behavior, suggested fix |
| **Outdated Info** | Title: `[Update] skill-name description`<br/>Body: Current text, proposed correction, source |
| **New Skill** | Title: `[New Skill] skill-name for category`<br/>Body: Repository URL, capabilities description, category justification |
| **Documentation** | Title: `[Docs] Improve section-name`<br/>Body: Current issue, proposed improvement |

**Sources:** [README.md:101]()

## Modification Patterns

### Adding Skills to Existing Categories

Current category distribution from [README.md:17-91]():

| Category | Line Range | Current Count | Pattern |
|----------|-----------|---------------|---------|
| Document Skills | 17-21 | 4 | Official Anthropic skills |
| Development & Code Tools | 25-32 | 7 | Mix of official and community |
| Data & Analysis | 36-38 | 2 | Community-focused |
| Scientific & Research Tools | 42-46 | 4 | Specialized collection (K-Dense-AI) |
| Writing & Research | 50-55 | 5 | Mixed sources |
| Learning & Knowledge | 58-60 | 2 | Single-source (tapestry-skills) |
| Media & Content | 64-68 | 4 | Community tools |
| Collaboration & Project Management | 72-76 | 4 | Engineering workflow focus |
| Security & Web Testing | 79-83 | 4 | Mixed official and community |
| Utility & Automation | 87-91 | 4 | Includes meta-tools |

When adding a skill:
1. Identify target category based on primary function
2. Follow existing entry format: `- [name](url) - description.`
3. Ensure description is concise (one sentence preferred)
4. Verify external link is accessible and points to skill documentation
5. Update Table of Contents [README.md:3-13]() if adding new category

**Sources:** [README.md:17-91]()

### Table of Contents Synchronization

The Table of Contents [README.md:3-13]() uses markdown anchor links to category headers:

```markdown
- [Category Name](#-category-name)
```

Pattern for category headers [README.md:17-91]():
```markdown
## 📄 Document Skills
## 🛠 Development & Code Tools
```

**Anchor generation rules:**
- Convert to lowercase
- Replace spaces with hyphens
- Remove special characters except emoji
- Keep emoji prefix in header but omit from anchor

Example:
- Header: `## 🔬 Scientific & Research Tools` [README.md:42]()
- Anchor: `#-scientific--research-tools` [README.md:7]()

**Sources:** [README.md:3-13](), [README.md:17-91]()

## Meta-Tools Integration

### Self-Referential Skill Creation System

The registry includes two meta-tools in the Utility & Automation category [README.md:87-91]() that facilitate creating new skills:

```mermaid
graph TB
    subgraph "Registry [README.md]"
        skill_creator["skill-creator<br/>[README.md:90]()<br/>Template/helper for building skills"]
        template_skill["template-skill<br/>[README.md:91]()<br/>Minimal skeleton structure"]
    end
    
    subgraph "External Repositories"
        creator_repo["anthropics/skills/skill-creator<br/>Provides guidance and templates"]
        template_repo["anthropics/skills/template-skill<br/>Project structure skeleton"]
    end
    
    developer["Skill Developer"]
    
    subgraph "New Skill Development"
        use_creator["Use skill-creator for guidance"]
        clone_template["Clone template-skill structure"]
        implement["Implement skill logic"]
        document["Write skill documentation"]
        publish["Publish to GitHub"]
    end
    
    subgraph "Registry Contribution"
        test_skill["Test skill implementation"]
        add_entry["Add entry to README.md"]
        submit_pr["Submit PR to registry"]
    end
    
    skill_creator --> creator_repo
    template_skill --> template_repo
    
    developer --> use_creator
    developer --> clone_template
    
    creator_repo --> use_creator
    template_repo --> clone_template
    
    use_creator --> implement
    clone_template --> implement
    implement --> document
    document --> publish
    
    publish --> test_skill
    test_skill --> add_entry
    add_entry --> submit_pr
    
    submit_pr --> skill_creator
    submit_pr --> template_skill
```

This creates a self-extending feedback loop where:
1. Registry documents meta-tools [README.md:90-91]()
2. Developers use meta-tools to create new skills
3. New skills are added back to registry via PR
4. Registry grows and documents more tools

**Sources:** [README.md:90-91]()

### Using Meta-Tools for Contribution

**skill-creator** [README.md:90]():
- Provides templates and helpers for building Claude skills
- Located at: `https://github.com/anthropics/skills/tree/main/skill-creator`
- Use when designing a new skill from scratch

**template-skill** [README.md:91]():
- Minimal skeleton for skill project structure
- Located at: `https://github.com/anthropics/skills/tree/main/template-skill`
- Use as starting point for skill implementation

**Workflow integration:**
1. Use `skill-creator` to plan skill capabilities and structure
2. Clone `template-skill` for basic project scaffolding
3. Implement skill functionality in external repository
4. Test skill with Claude
5. Add entry to registry [README.md:87-91]() following standard format
6. Submit PR per workflow documented in [README.md:93-99]()

**Sources:** [README.md:87-91](), [README.md:93-99]()

## Quality Guidelines

### Description Best Practices

Analysis of existing descriptions [README.md:18-91]() shows consistent patterns:

**Good description characteristics:**
- Single sentence format
- Action-oriented verbs (Create, Extract, Analyze, etc.)
- Specific capabilities mentioned
- No marketing language or subjectives

**Examples from registry:**

| Good | Poor (hypothetical) |
|------|---------------------|
| `Extract text, tables, metadata, merge & annotate PDFs.` [README.md:19]() | `Amazing PDF tool that will revolutionize your workflow!` |
| `Access to 26 scientific databases including PubMed, PubChem, UniProt, ChEMBL, and AlphaFold DB.` [README.md:43]() | `Comprehensive scientific database access solution.` |
| `Transform rough ideas into fully-formed designs through structured questioning and alternative exploration.` [README.md:54]() | `Great brainstorming tool for ideation.` |

**Description formula:**
```
[Primary Action] [Object Type] [Key Features/Methods] [Additional Capabilities]
```

**Sources:** [README.md:18-91]()

### Link Verification

All skill links must:
1. Point to a public GitHub repository or subdirectory
2. Lead to documentation (README.md or similar)
3. Be accessible without authentication
4. Contain actual skill implementation or instructions

**Common link patterns in registry:**

| Repository Type | Example from [README.md]() |
|----------------|--------------------------|
| Anthropic official | `https://github.com/anthropics/skills/tree/main/skill-name` [README.md:18-21, 26, 82, 90-91]() |
| Community collection | `https://github.com/obra/superpowers/tree/main/skills/skill-name` [README.md:27-29, 37, 54, 81, 83]() |
| Individual repository | `https://github.com/username/skill-repo` [README.md:30-32, 38, etc.]() |
| Specialized organization | `https://github.com/K-Dense-AI/claude-scientific-skills/tree/main/skill-name` [README.md:43-46]() |

**Sources:** [README.md:18-91]()

## Maintenance Responsibilities

### Contributor Responsibilities

When submitting a PR:
- Verify all links are functional
- Test skill description accuracy
- Follow existing formatting patterns [README.md:18-91]()
- Update Table of Contents if adding category [README.md:3-13]()
- Respond to maintainer feedback promptly

### Maintainer Responsibilities

Repository maintainer (contact at [README.md:103-105]()):
- Review PRs for formatting consistency
- Verify external repository links
- Ensure skills fit category taxonomy
- Merge approved contributions
- Triage and respond to issues [README.md:101]()
- Maintain documentation clarity

**Sources:** [README.md:93-101](), [README.md:103-105]()

## Contribution Impact

### Registry Growth Metrics

Current state from [README.md:1-106]():
- **Total categories:** 10
- **Total skills:** ~40
- **External repositories referenced:** 15+ distinct GitHub organizations
- **Single file size:** 106 lines

Growth is constrained by:
- Quality threshold (skills must provide clear value)
- Category taxonomy (must fit existing organization)
- External repository requirement (registry links to implementations, doesn't host them)

### Contribution Value Proposition

Contributing to this registry provides:
1. **Discoverability:** Skills gain visibility in curated directory
2. **Ecosystem integration:** Skills become part of connected workflow (see [Cross-Cutting Workflows](#4))
3. **Community validation:** Inclusion signals quality and utility
4. **Network effects:** More skills attract more users and contributors

**Sources:** [README.md:1-106]()

---

