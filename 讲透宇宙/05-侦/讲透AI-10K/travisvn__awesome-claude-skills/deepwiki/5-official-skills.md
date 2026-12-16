<!-- source: DeepWiki mcp.deepwiki.com · repo travisvn/awesome-claude-skills · page 5 Official Skills · fetched 2026-11-19 -->

# Official Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page catalogs and documents the official Claude Skills maintained by Anthropic in the [anthropics/skills](https://github.com/anthropics/skills) repository. These skills represent the canonical reference implementations for common workflows and demonstrate best practices for skill construction.

Official skills employ a **progressive disclosure architecture** [README.md:21-27]() where metadata is loaded first (~100 tokens) to identify relevance before the full instructions (<5k tokens) and bundled resources are loaded into the context window.

For information about community-maintained skills and collections, see [Community Skills](#6). For guidance on creating your own skills, see [Creating Skills](#4). For the skill structure and internal architecture, see [Skill Architecture](#3).

---

## Official Skills Taxonomy

The official skills repository organizes capabilities into functional categories, each targeting specific use cases and workflow patterns:

```mermaid
graph TB
    subgraph "anthropics/skills Repository"
        Root["anthropics/skills<br/>GitHub Repository"]
        
        DocCategory["Document Skills"]
        DesignCategory["Design & Creative"]
        DevCategory["Development"]
        CommCategory["Communication"]
        CreationCategory["Skill Creation"]
    end
    
    subgraph "Document Skills"
        DocxSkill["docx/"]
        PdfSkill["pdf/"]
        PptxSkill["pptx/"]
        XlsxSkill["xlsx/"]
    end
    
    subgraph "Design Skills"
        AlgoArt["algorithmic-art/"]
        CanvasDesign["canvas-design/"]
        SlackGif["slack-gif-creator/"]
    end
    
    subgraph "Development Skills"
        FrontEnd["frontend-design/"]
        ArtifactsBuilder["web-artifacts-builder/"]
        McpBuilder["mcp-builder/"]
        WebappTesting["webapp-testing/"]
    end
    
    subgraph "Communication Skills"
        BrandGuidelines["brand-guidelines/"]
        InternalComms["internal-comms/"]
    end
    
    subgraph "Skill Creation Tools"
        SkillCreator["skill-creator/"]
    end
    
    Root --> DocCategory
    Root --> DesignCategory
    Root --> DevCategory
    Root --> CommCategory
    Root --> CreationCategory
    
    DocCategory --> DocxSkill
    DocCategory --> PdfSkill
    DocCategory --> PptxSkill
    DocCategory --> XlsxSkill
    
    DesignCategory --> AlgoArt
    DesignCategory --> CanvasDesign
    DesignCategory --> SlackGif
    
    DevCategory --> FrontEnd
    DevCategory --> ArtifactsBuilder
    DevCategory --> McpBuilder
    DevCategory --> WebappTesting
    
    CommCategory --> BrandGuidelines
    CommCategory --> InternalComms
    
    CreationCategory --> SkillCreator
```

**Sources:** [README.md:61-90]()

---

## Skill Installation Matrix

Official skills are available across all primary Claude interfaces.

| Skill Name | Primary Use Case | Reference |
|------------|------------------|-----------|
| `docx` | Word document manipulation with tracked changes | [README.md:65]() |
| `pdf` | PDF extraction, creation, and merging | [README.md:66]() |
| `pptx` | PowerPoint slide generation and editing | [README.md:67]() |
| `xlsx` | Excel spreadsheet formulas and data analysis | [README.md:68]() |
| `algorithmic-art` | Generative art with p5.js | [README.md:72]() |
| `canvas-design` | Visual design artifacts in PNG/PDF | [README.md:73]() |
| `slack-gif-creator` | Animated GIFs optimized for Slack | [README.md:74]() |
| `frontend-design` | Avoiding "AI slop" with bold UI decisions | [README.md:78]() |
| `web-artifacts-builder` | React + Tailwind + shadcn/ui artifacts | [README.md:79]() |
| `mcp-builder` | MCP server creation guidance | [README.md:80]() |
| `webapp-testing` | Playwright-based UI testing | [README.md:81]() |
| `brand-guidelines` | Anthropic brand standards application | [README.md:85]() |
| `internal-comms` | Internal communications writing | [README.md:86]() |
| `skill-creator` | Interactive skill generation | [README.md:90]() |

**Installation Commands:**

- **Claude Code CLI:** `/plugin marketplace add anthropics/skills` [README.md:42]()
- **Claude.ai Web:** Settings > Capabilities > Enable Skills [README.md:33-35]()
- **Claude API:** `/v1/skills` endpoint [README.md:50]()

**Sources:** [README.md:31-57](), [README.md:61-90]()

---

## Document Skills

Document skills focus on programmatic manipulation of complex file formats, often wrapping specialized libraries to ensure formatting preservation and data integrity.

For details, see [Document Skills](#5.1).

**Key Skills:**
- **docx**: Handles Microsoft Word files, including tracked changes and comments [README.md:65]().
- **pdf**: Comprehensive toolkit for extraction, merging, and form handling [README.md:66]().
- **pptx**: Automates PowerPoint slide generation using layouts and templates [README.md:67]().
- **xlsx**: Provides Excel data analysis and visualization capabilities [README.md:68]().

**Sources:** [README.md:61-68]()

---

## Design and Creative Skills

These skills provide Claude with the ability to generate visual assets and apply aesthetic principles to creative workflows.

For details, see [Design and Creative Skills](#5.2).

**Key Skills:**
- **algorithmic-art**: Uses p5.js for generative flow fields and particle systems [README.md:72]().
- **canvas-design**: Applies design philosophies to create PNG/PDF visual art [README.md:73]().
- **slack-gif-creator**: Generates animated GIFs within Slack's size constraints [README.md:74]().

**Sources:** [README.md:70-74]()

---

## Development Skills

Development skills streamline the software engineering process, from UI design to integration and testing.

For details, see [Development Skills](#5.3).

**Key Skills:**
- **frontend-design**: Instructs Claude to make bold design decisions and avoid generic "AI slop" aesthetics [README.md:78]().
- **web-artifacts-builder**: The primary tool for building React/Tailwind/shadcn/ui artifacts on Claude.ai [README.md:79]().
- **mcp-builder**: Guides the creation of Model Context Protocol (MCP) servers [README.md:80]().
- **webapp-testing**: Automates UI verification and debugging using Playwright [README.md:81]().

**Sources:** [README.md:76-81]()

---

## Communication Skills

These skills standardize professional writing and brand alignment across various communication channels.

For details, see [Communication Skills](#5.4).

**Key Skills:**
- **brand-guidelines**: Applies official Anthropic colors and typography to generated artifacts [README.md:85]().
- **internal-comms**: Templates for status reports, newsletters, and FAQs [README.md:86]().

**Sources:** [README.md:83-86]()

---

## Skill Creation Tools

The `skill-creator` skill represents a meta-capability within the ecosystem—a skill designed specifically to build other skills.

For details, see [Skill Creation Tools](#5.5).

**Capabilities:**
- Interactive Q&A to define skill requirements [README.md:90]().
- Automated generation of `SKILL.md` files with proper frontmatter.
- Guidance on structuring `scripts/` and `resources/` directories.

**Sources:** [README.md:88-90]()

---

## Skill Composition and Execution Model

Official skills demonstrate the composability architecture, where multiple skills can be loaded and coordinated automatically based on the user's request.

```mermaid
graph TB
    subgraph "Claude Runtime Context"
        TaskInput["User: Create a branded report<br/>from this Excel data"]
        
        Discovery["Discovery Phase<br/>Scan metadata (~100 tokens)"]
        
        Relevance["Relevance Check<br/>Match task to Skill descriptions"]
        
        MultiLoad["Multi-Skill Loading<br/>Load full instructions"]
        
        Execution["Execution Phase<br/>Coordinate scripts & instructions"]
    end
    
    subgraph "Skill Discovery (Frontmatter)"
        XlsxMeta["xlsx: Create, edit, and analyze Excel..."]
        BrandMeta["brand-guidelines: Apply official brand colors..."]
        PdfMeta["pdf: Comprehensive PDF manipulation..."]
    end
    
    subgraph "Loaded Skill Content"
        XlsxFull["xlsx/SKILL.md<br/>xlsx/scripts/"]
        BrandFull["brand-guidelines/SKILL.md<br/>brand-guidelines/resources/"]
    end
    
    TaskInput --> Discovery
    Discovery --> XlsxMeta
    Discovery --> BrandMeta
    Discovery --> PdfMeta
    
    XlsxMeta --> Relevance
    BrandMeta --> Relevance
    
    Relevance --> MultiLoad
    
    MultiLoad --> XlsxFull
    MultiLoad --> BrandFull
    
    XlsxFull --> Execution
    BrandFull --> Execution
    
    Execution --> FinalOutput["Branded PDF Report"]
```

**Key Execution Concepts:**
1. **Metadata Loading**: Claude identifies relevant skills via frontmatter scanning [README.md:23]().
2. **Lazy Loading**: Full instructions and resources load only when the skill is determined to be applicable [README.md:24-25]().
3. **Composability**: Multiple skills can remain available without overwhelming the context window [README.md:27]().

**Sources:** [README.md:19-27](), [README.md:68](), [README.md:85]()

---

