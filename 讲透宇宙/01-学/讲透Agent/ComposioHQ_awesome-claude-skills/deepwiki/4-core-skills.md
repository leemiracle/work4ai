<!-- source: DeepWiki mcp.deepwiki.com · repo ComposioHQ/awesome-claude-skills · page 4 Core Skills · fetched 2026-11-13 -->

# Core Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [README.md](README.md)

</details>



## Purpose and Scope

This page introduces the three major, complex skills in the awesome-claude-skills repository that demonstrate advanced capabilities and serve as reference implementations for skill development. These **Core Skills** are distinguished by their comprehensive architectures, sophisticated workflows, and production-ready implementations.

For detailed documentation of individual skills and their components:
- artifacts-builder skill: see [artifacts-builder](#4.1)
- brand-guidelines skill: see [brand-guidelines](#4.2)  
- canvas-design skill: see [canvas-design](#4.3)

For information about creating new skills, see [Contributing](#5).

## What Defines a Core Skill

Core Skills represent the most sophisticated implementations in the marketplace, characterized by:

| Characteristic | Description |
|---------------|-------------|
| **Multi-file Architecture** | Complex directory structures with scripts, templates, and resources |
| **External Dependencies** | Integration with npm packages, fonts, or external tools |
| **Build Processes** | Scripts that generate, bundle, or transform artifacts |
| **Reference Quality** | Production-ready code that demonstrates best practices |
| **Platform Portability** | Tested and functional across Claude.ai, Claude Code, and API |

Sources: [.claude-plugin/marketplace.json:1-174](), [README.md:1-277]()

## The Three Core Skills

```mermaid
graph TB
    subgraph Marketplace["awesome-claude-skills Marketplace"]
        CoreSkills["Core Skills (3)"]
        OtherSkills["Standard Skills (24)"]
    end
    
    subgraph CoreSkillsDetail["Core Skills Architecture"]
        AB["artifacts-builder<br/>React/Vite Builder"]
        BG["brand-guidelines<br/>Brand Identity System"]
        CD["canvas-design<br/>Visual Art Generator"]
    end
    
    subgraph ABComponents["artifacts-builder Components"]
        ABInit["init-artifact.sh"]
        ABBundle["bundle-artifact.sh"]
        ABComponents_tar["shadcn-components.tar.gz"]
    end
    
    subgraph BGComponents["brand-guidelines Components"]
        BGColors["Color System"]
        BGTypography["Typography System"]
    end
    
    subgraph CDComponents["canvas-design Components"]
        CDFonts["canvas-fonts/"]
        CDProcess["Two-Phase Workflow"]
    end
    
    CoreSkills --> AB
    CoreSkills --> BG
    CoreSkills --> CD
    
    AB --> ABInit
    AB --> ABBundle
    AB --> ABComponents_tar
    
    BG --> BGColors
    BG --> BGTypography
    
    CD --> CDFonts
    CD --> CDProcess
    
    style CoreSkills fill:#f9f9f9
    style AB fill:#f9f9f9
    style BG fill:#f9f9f9
    style CD fill:#f9f9f9
```

**Diagram: Core Skills Hierarchy in the Marketplace**

Sources: [.claude-plugin/marketplace.json:10-173](), [README.md:48-112]()

### artifacts-builder

The `artifacts-builder` skill enables creation of sophisticated, multi-component HTML artifacts using modern frontend technologies. It provides a complete development pipeline from project initialization through bundling.

**Key capabilities:**
- React 18 with TypeScript support
- Vite build system with hot module replacement
- Tailwind CSS with automatic compilation
- shadcn/ui component library (40+ pre-configured components)
- Single-file artifact bundling via Parcel

**Directory structure:**
```
artifacts-builder/
├── SKILL.md
├── init-artifact.sh          # Project initialization script
├── bundle-artifact.sh        # Artifact bundling script
├── shadcn-components.tar.gz  # Component library archive
└── LICENSE.txt
```

Sources: [.claude-plugin/marketplace.json:90-93](), [README.md:64]()

### brand-guidelines

The `brand-guidelines` skill applies Anthropic's official brand identity to artifacts, ensuring consistent visual design across all generated content.

**Key capabilities:**
- Official Anthropic color palette (main and accent colors)
- Typography system (Poppins for headers, Lora for body text)
- Smart font application with fallback hierarchies
- Automatic color contrast validation
- Integration with artifacts-builder output

**Components:**
- Color system specification
- Typography guidelines with web-safe fallbacks
- Application instructions for various artifact types

Sources: [.claude-plugin/marketplace.json:12-15](), [README.md:89]()

### canvas-design

The `canvas-design` skill creates museum-quality visual art through a structured two-phase design process that emphasizes aesthetic philosophy before execution.

**Key capabilities:**
- Two-phase workflow: Visual Philosophy → Canvas Creation
- 10+ custom font assets (Arsenal SC, Big Shoulders, Boldonse, Bricolage Grotesque, Crimson Pro, DM Mono, Erica One, etc.)
- PNG and PDF output formats
- Mandatory refinement loop for quality assurance
- Expert craftsmanship standards

**Directory structure:**
```
canvas-design/
├── SKILL.md
├── canvas-fonts/
│   ├── ArsenalSC-Regular.ttf
│   ├── BigShouldersDisplay-Bold.ttf
│   ├── BoldonseRegular.otf
│   ├── BricolageGrotesque-Regular.ttf
│   ├── CrimsonPro-Regular.ttf
│   ├── DMMonoRegular.ttf
│   └── EricaOne-Regular.ttf
└── LICENSE.txt
```

Sources: [.claude-plugin/marketplace.json:54-57](), [README.md:106]()

## Feature Comparison

| Feature | artifacts-builder | brand-guidelines | canvas-design |
|---------|------------------|------------------|---------------|
| **Category** | Development | Business & Marketing | Creative & Media |
| **Output Format** | HTML (bundle.html) | Applied to artifacts | PNG, PDF |
| **External Dependencies** | Node.js, npm packages | None | Font files (.ttf, .otf) |
| **Build Process** | init → develop → bundle | Applied during creation | philosophy → create → refine |
| **Scripts** | 2 bash scripts | None | None |
| **Resource Files** | 1 tarball (components) | None | 10+ font files |
| **License** | Apache 2.0 | Apache 2.0 | Apache 2.0 + OFL |
| **Complexity** | High | Medium | Medium-High |
| **Integration Capability** | Can receive brand-guidelines | Can style artifacts-builder | Standalone |

Sources: [.claude-plugin/marketplace.json:12-93]()

## Integration Patterns

Core Skills can work together to create enhanced outputs. The following diagram shows interaction patterns:

```mermaid
graph LR
    User["User Request"]
    
    subgraph ArtifactsFlow["Artifacts Builder Flow"]
        ABRequest["Complex UI Request"]
        ABInit["Execute init-artifact.sh"]
        ABDevelop["Develop Components"]
        ABBundle["Execute bundle-artifact.sh"]
        ABOutput["bundle.html"]
    end
    
    subgraph BrandFlow["Brand Guidelines Flow"]
        BGRequest["Branding Request"]
        BGApply["Apply Color System"]
        BGTypography["Apply Typography"]
        BGOutput["Branded Artifact"]
    end
    
    subgraph CanvasFlow["Canvas Design Flow"]
        CDRequest["Visual Art Request"]
        CDPhilosophy["Define Visual Philosophy"]
        CDCreate["Create Canvas"]
        CDOutput["PNG/PDF Output"]
    end
    
    User --> ABRequest
    User --> BGRequest
    User --> CDRequest
    
    ABRequest --> ABInit
    ABInit --> ABDevelop
    ABDevelop --> ABBundle
    ABBundle --> ABOutput
    
    BGRequest --> BGApply
    BGApply --> BGTypography
    BGTypography --> BGOutput
    
    CDRequest --> CDPhilosophy
    CDPhilosophy --> CDCreate
    CDCreate --> CDOutput
    
    ABOutput -.->|"Can apply branding"| BGApply
    ABDevelop -.->|"Can apply branding"| BGApply
    
    style ABOutput fill:#f9f9f9
    style BGOutput fill:#f9f9f9
    style CDOutput fill:#f9f9f9
```

**Diagram: Core Skills Integration Patterns**

### Combined Usage Examples

**artifacts-builder + brand-guidelines:**
1. Initialize React project with `init-artifact.sh`
2. Apply brand-guidelines color system during development
3. Use Poppins/Lora typography in components
4. Bundle final artifact with `bundle-artifact.sh`

**Standalone usage:**
- **artifacts-builder**: Complex interactive dashboards, data visualizations, single-page applications
- **brand-guidelines**: Any artifact requiring Anthropic brand consistency
- **canvas-design**: Posters, album covers, art prints, design mockups

Sources: [.claude-plugin/marketplace.json:12-93]()

## Architecture Patterns

Core Skills demonstrate common architectural patterns that can be applied when creating new skills:

### Script-Based Workflows

Both `artifacts-builder` scripts (`init-artifact.sh` and `bundle-artifact.sh`) demonstrate the pattern of using shell scripts to automate complex multi-step processes:

```
artifacts-builder/
├── init-artifact.sh      # Dependencies: Node.js detection, npm install, config setup
└── bundle-artifact.sh    # Dependencies: Parcel, html-inline plugin
```

**Pattern characteristics:**
- Dependency validation before execution
- Environment detection (Node.js version)
- Error handling and user feedback
- Idempotent operations where possible
- Clean separation between initialization and processing

Sources: [.claude-plugin/marketplace.json:90-93]()

### Resource Bundling

`artifacts-builder` demonstrates efficient resource distribution through `shadcn-components.tar.gz`:

**Benefits of resource bundling:**
- Single-file distribution of 40+ UI components
- Reduced skill download size
- Automatic extraction during initialization
- Version control of component library

Sources: [.claude-plugin/marketplace.json:90-93]()

### External Asset Management

`canvas-design` demonstrates font asset management pattern:

```
canvas-design/
└── canvas-fonts/
    ├── ArsenalSC-Regular.ttf
    ├── BigShouldersDisplay-Bold.ttf
    ├── BoldonseRegular.otf
    ├── BricolageGrotesque-Regular.ttf
    ├── CrimsonPro-Regular.ttf
    ├── DMMonoRegular.ttf
    └── EricaOne-Regular.ttf
```

**Pattern characteristics:**
- Organized directory structure for assets
- Multiple format support (.ttf, .otf)
- License compliance (SIL Open Font License)
- Asset availability for all artifact types

Sources: [.claude-plugin/marketplace.json:54-57]()

### Knowledge System Pattern

`brand-guidelines` demonstrates the knowledge system pattern where the skill contains no executable code but provides structured expertise:

**Pattern characteristics:**
- Declarative specification (colors, fonts)
- Application instructions for various contexts
- Integration guidance for other skills
- Validation rules (contrast ratios, accessibility)

Sources: [.claude-plugin/marketplace.json:12-15]()

## File Organization Comparison

```mermaid
graph TB
    subgraph AB["artifacts-builder/<br/>(Scripts + Archive)"]
        AB_SKILL["SKILL.md<br/>(Instructions)"]
        AB_Init["init-artifact.sh<br/>(Initialization)"]
        AB_Bundle["bundle-artifact.sh<br/>(Bundling)"]
        AB_Components["shadcn-components.tar.gz<br/>(40+ Components)"]
        AB_License["LICENSE.txt<br/>(Apache 2.0)"]
    end
    
    subgraph BG["brand-guidelines/<br/>(Knowledge Only)"]
        BG_SKILL["SKILL.md<br/>(Brand Specs)"]
        BG_License["LICENSE.txt<br/>(Apache 2.0)"]
    end
    
    subgraph CD["canvas-design/<br/>(Fonts + Process)"]
        CD_SKILL["SKILL.md<br/>(2-Phase Workflow)"]
        CD_Fonts["canvas-fonts/<br/>(10+ Font Files)"]
        CD_License["LICENSE.txt<br/>(Apache 2.0 + OFL)"]
    end
    
    style AB_SKILL fill:#f9f9f9
    style BG_SKILL fill:#f9f9f9
    style CD_SKILL fill:#f9f9f9
```

**Diagram: Core Skills File Structure**

| Component Type | artifacts-builder | brand-guidelines | canvas-design |
|----------------|------------------|------------------|---------------|
| **SKILL.md** | ✓ Instructions + Examples | ✓ Color/Typography Specs | ✓ 2-Phase Process |
| **Scripts** | ✓ init + bundle (.sh) | ✗ None | ✗ None |
| **Resources** | ✓ Components (.tar.gz) | ✗ None | ✓ Fonts (.ttf/.otf) |
| **Templates** | ✗ None | ✗ None | ✗ None |
| **License** | ✓ Apache 2.0 | ✓ Apache 2.0 | ✓ Apache 2.0 + OFL |

Sources: [.claude-plugin/marketplace.json:10-173]()

## Role as Reference Implementations

Core Skills serve as reference implementations demonstrating best practices for skill development:

### artifacts-builder demonstrates:
- Complex multi-step automation workflows
- Integration with external build tools (npm, Vite, Parcel)
- Version compatibility handling (Node.js detection)
- Component library distribution strategies
- Single-file artifact generation

### brand-guidelines demonstrates:
- Knowledge-based skill architecture
- Integration patterns with other skills
- Brand consistency enforcement
- Declarative specification approach

### canvas-design demonstrates:
- Multi-phase creative workflows
- Font asset management
- Quality assurance through mandatory refinement
- Design philosophy before execution approach
- Multiple output format support

Sources: [.claude-plugin/marketplace.json:10-173](), [README.md:64-112]()

## Usage Across Platforms

All three Core Skills are tested and functional across Claude's three platforms:

| Platform | artifacts-builder | brand-guidelines | canvas-design |
|----------|------------------|------------------|---------------|
| **Claude.ai** | ✓ Full support | ✓ Full support | ✓ Full support |
| **Claude Code** | ✓ CLI execution of scripts | ✓ Applied to artifacts | ✓ Font access in projects |
| **Claude API** | ✓ Programmatic bundling | ✓ Programmatic styling | ✓ Programmatic art generation |

**Platform-specific considerations:**

**Claude.ai:**
- Scripts execute in browser environment
- Font files accessible for canvas rendering
- Component extraction handled automatically

**Claude Code:**
- Scripts execute in local shell environment
- Direct filesystem access for resources
- Full Node.js ecosystem available

**Claude API:**
- Skills loaded via `skills` parameter
- Programmatic access to all capabilities
- Integration with custom workflows

Sources: [README.md:134-178]()

## Next Steps

For detailed documentation of each Core Skill's implementation:
- **artifacts-builder technical details**: [artifacts-builder](#4.1)
- **brand-guidelines implementation**: [brand-guidelines](#4.2)
- **canvas-design workflow and fonts**: [canvas-design](#4.3)

For guidance on creating skills inspired by these patterns:
- **Skill creation guide**: [Contributing](#5)
- **Skill structure requirements**: [Skill Structure](#5.2)

Sources: [README.md:180-230]()

---

