<!-- source: DeepWiki mcp.deepwiki.com · repo google-labs-code/stitch-skills · page 6 Media Skills · fetched 2026-12-01 -->

# Media Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [skills/remotion/README.md](skills/remotion/README.md)

</details>



## Purpose and Scope

This section documents skills that generate media assets (videos, images, animations) from Stitch projects. Media skills transform static design screens into dynamic presentations suitable for demonstrations, documentation, and marketing materials.

Currently, this category contains the [remotion skill](#6.1), which generates walkthrough videos using the Remotion programmatic video library. For information about converting Stitch designs to interactive code components, see [react-components](#4.1). For design system documentation, see [design-md](#3.2).

**Sources:** [README.md:1-82](), [skills/remotion/README.md:1-106]()

## Category Overview

Media skills operate at the intersection of design retrieval and content generation. Unlike component generation skills that produce executable code, media skills produce consumable media files (MP4 videos, animated GIFs, etc.) that showcase Stitch projects without requiring a runtime environment.

### Key Characteristics

| Characteristic | Description |
|---------------|-------------|
| **Input Source** | Stitch MCP Server (screen metadata and screenshots) |
| **Output Format** | Media files (video, image sequences, animations) |
| **Primary Use Cases** | Product demos, onboarding walkthroughs, design presentations |
| **Automation Level** | Fully automated from project ID to rendered media |
| **Dependency Pattern** | External rendering libraries (Remotion, FFmpeg, Canvas) |

**Sources:** [README.md:47-52](), [skills/remotion/README.md:6-12]()

## Media Generation Workflow

```mermaid
graph TB
    subgraph "Input Layer"
        StitchProject["Stitch Project ID"]
        UserRequest["User Request<br/>'Create walkthrough video'"]
    end
    
    subgraph "Discovery Phase"
        StitchMCP["stitch-mcp server<br/>list_projects, list_screens"]
        ProjectMeta["Project Metadata<br/>designTheme, guidelines"]
        ScreenList["Screen List<br/>screen IDs + metadata"]
    end
    
    subgraph "Asset Retrieval"
        ScreenAPI["get_screen API<br/>per screen"]
        Screenshots["screenshot.downloadUrl<br/>PNG assets"]
        HTMLCode["htmlCode.downloadUrl<br/>optional"]
        Dimensions["width, height, deviceType"]
    end
    
    subgraph "Media Skills Processing"
        remotionSkill["remotion skill<br/>video generation"]
        FutureSkills["Future Skills<br/>GIF, slideshow, etc."]
    end
    
    subgraph "Rendering Pipeline"
        AssetOrg["Asset Organization<br/>public/assets/screens/"]
        Composition["Media Composition<br/>React components + config"]
        RenderEngine["Rendering Engine<br/>Remotion CLI/MCP"]
    end
    
    subgraph "Output Layer"
        VideoFile["output.mp4<br/>final media file"]
        Metadata["screens.json<br/>manifest"]
    end
    
    UserRequest --> StitchMCP
    StitchProject --> StitchMCP
    StitchMCP --> ProjectMeta
    StitchMCP --> ScreenList
    
    ScreenList --> ScreenAPI
    ScreenAPI --> Screenshots
    ScreenAPI --> HTMLCode
    ScreenAPI --> Dimensions
    
    Screenshots --> remotionSkill
    Dimensions --> remotionSkill
    ProjectMeta --> remotionSkill
    
    remotionSkill --> AssetOrg
    AssetOrg --> Composition
    Composition --> RenderEngine
    RenderEngine --> VideoFile
    RenderEngine --> Metadata
    
    FutureSkills -.->|"future"| AssetOrg
```

**Diagram: Media Generation Workflow from Stitch to Rendered Output**

This workflow illustrates the three-phase process: (1) Discovery Phase queries the Stitch MCP Server for project and screen metadata, (2) Asset Retrieval downloads screenshots and dimensions for each screen, (3) Rendering Pipeline organizes assets and produces final media files. The `remotion` skill currently implements this pattern for video generation.

**Sources:** [skills/remotion/README.md:66-75](), [README.md:47-52]()

## remotion Skill

The `remotion` skill generates professional walkthrough videos from Stitch projects by bridging the Stitch MCP Server with the Remotion programmatic video library. It automates the entire pipeline from screen retrieval to MP4 rendering.

### Core Capabilities

The skill provides automated video generation with the following features:

- **Screen retrieval**: Uses `stitch-mcp` tools (`list_projects`, `get_screen`) to fetch all screens from a specified project
- **Asset management**: Downloads `screenshot.downloadUrl` images to `public/assets/screens/` directory
- **Composition generation**: Creates TypeScript React components (`WalkthroughComposition.tsx`, `ScreenSlide.tsx`) for Remotion
- **Transition effects**: Implements cross-fades, slides, and zoom animations using spring physics
- **Text overlays**: Adds screen titles, descriptions, and feature callouts
- **Professional rendering**: Outputs MP4 video with quality optimization

**Sources:** [skills/remotion/README.md:7-18](), [skills/remotion/README.md:32-39]()

### Installation

```bash
npx skills add google-labs-code/stitch-skills --skill remotion --global
```

Note: The command in the README shows `npx add-skill` ([README.md:51]()), but the standard pattern is `npx skills add` ([README.md:10-14]()).

**Sources:** [README.md:47-52](), [skills/remotion/README.md:42-47]()

### Generated File Structure

When the `remotion` skill executes, it creates the following directory structure:

```
project/
├── video/                      # Remotion project root
│   ├── src/
│   │   ├── WalkthroughComposition.tsx  # Main composition
│   │   ├── ScreenSlide.tsx             # Per-screen component
│   │   └── components/                  # Reusable animation components
│   ├── public/assets/screens/          # Downloaded Stitch screenshots
│   └── remotion.config.ts              # Remotion configuration
├── screens.json                         # Screen manifest with metadata
└── output.mp4                          # Final rendered video
```

**Sources:** [skills/remotion/README.md:49-64]()

### Integration Architecture

```mermaid
graph TB
    subgraph "External Systems"
        StitchMCP["stitch-mcp server<br/>MCP protocol"]
        RemotionMCP["remotion-mcp server<br/>or Remotion CLI"]
    end
    
    subgraph "remotion Skill Components"
        SKILLMD["SKILL.md<br/>agent instructions"]
        
        subgraph "scripts/"
            ValidationScript["validation scripts<br/>check Remotion setup"]
            NetworkScript["network scripts<br/>download assets via curl"]
        end
        
        subgraph "resources/"
            Checklist["quality-checklist.md<br/>video requirements"]
            StyleGuide["style-guide.md<br/>animation patterns"]
        end
        
        subgraph "examples/"
            GoldStandard["reference-composition.tsx<br/>example Remotion code"]
        end
    end
    
    subgraph "Generated Artifacts"
        TSXFiles["WalkthroughComposition.tsx<br/>ScreenSlide.tsx"]
        ConfigFile["remotion.config.ts"]
        AssetDir["public/assets/screens/<br/>PNG screenshots"]
        ManifestFile["screens.json<br/>metadata"]
    end
    
    subgraph "Rendering Output"
        MP4["output.mp4<br/>rendered video"]
    end
    
    StitchMCP -->|"list_projects<br/>list_screens<br/>get_screen"| SKILLMD
    SKILLMD -->|"follows pattern"| GoldStandard
    SKILLMD -->|"validates"| Checklist
    
    NetworkScript -->|"curl downloads"| AssetDir
    
    GoldStandard -->|"generates"| TSXFiles
    GoldStandard -->|"generates"| ConfigFile
    
    StitchMCP -->|"screen metadata"| ManifestFile
    
    TSXFiles --> RemotionMCP
    ConfigFile --> RemotionMCP
    AssetDir --> RemotionMCP
    RemotionMCP -->|"renders"| MP4
```

**Diagram: remotion Skill Technical Architecture**

This diagram shows the skill's internal structure following the Agent Skills open standard. The `SKILL.md` file provides agent instructions, `scripts/` contains validation and networking logic, `resources/` holds checklists and style guides, and `examples/` provides gold standard reference code. The skill integrates with two external MCP servers: `stitch-mcp` for design retrieval and `remotion-mcp` (or Remotion CLI) for video rendering.

**Sources:** [skills/remotion/README.md:66-86](), [README.md:62-71]()

### Prerequisites and Dependencies

The `remotion` skill requires:

1. **Stitch MCP Server**: Active connection to retrieve project screens
2. **Node.js**: Runtime environment for Remotion
3. **Remotion**: Either Remotion MCP Server or Remotion CLI for rendering

**Sources:** [skills/remotion/README.md:14-18]()

### Example Execution Flow

**User Request:**
> "Look up the screens in my Stitch project 'Calculator App' and build a remotion video that shows a walkthrough of the screens."

**Execution Steps:**
1. Agent reads `SKILL.md` for instructions
2. Calls `stitch-mcp.list_projects` to find "Calculator App"
3. Calls `stitch-mcp.list_screens` with project ID
4. For each screen, calls `stitch-mcp.get_screen` to retrieve metadata
5. Downloads screenshots using `curl` (via networking scripts)
6. Generates `WalkthroughComposition.tsx` based on gold standard examples
7. Creates `ScreenSlide.tsx` components with transition logic
8. Writes `remotion.config.ts` with composition settings
9. Saves screen manifest to `screens.json`
10. Invokes Remotion renderer (MCP or CLI)
11. Outputs `output.mp4` video file

**Sources:** [skills/remotion/README.md:20-30](), [skills/remotion/README.md:66-75]()

## Media Skills Comparison

| Skill | Output Format | Rendering Engine | Primary Use Case | Interactivity |
|-------|---------------|------------------|------------------|---------------|
| `remotion` | MP4 video | Remotion (React) | Product walkthroughs, demos | Non-interactive |
| *(Future)* GIF generator | Animated GIF | Canvas API / FFmpeg | Social media, documentation | Non-interactive |
| *(Future)* Interactive demo | HTML/JS | Browser runtime | Embedded demos | Interactive |

**Sources:** [skills/remotion/README.md:7-18]()

## Integration with Other Skills

Media skills complement other skill categories in the Stitch ecosystem:

### With design-md
The `design-md` skill extracts design systems from Stitch projects ([design-md](#3.2)). This metadata can inform video generation by:
- Using consistent color schemes in text overlays
- Applying design tokens (spacing, typography) to annotations
- Ensuring brand consistency in video presentation

**Sources:** [skills/remotion/README.md:96-97]()

### With react-components
The `react-components` skill converts Stitch screens to React code ([react-components](#4.1)). Teams can choose between:
- **Static media**: Use `remotion` to generate walkthrough videos
- **Interactive demos**: Use `react-components` to build live prototypes

**Sources:** [skills/remotion/README.md:97-98]()

### With enhance-prompt and stitch-loop
Media skills operate downstream in the pipeline:
1. `enhance-prompt` optimizes design prompts ([enhance-prompt](#3.1))
2. `stitch-loop` generates multi-page websites ([stitch-loop](#3.3))
3. `remotion` creates walkthrough videos from generated screens

**Sources:** [README.md:40-52]()

## Advanced Capabilities

The `remotion` skill supports advanced video generation patterns:

### Dynamic Text Extraction
Parse Stitch HTML code (`htmlCode.downloadUrl`) to automatically generate annotations and callouts based on actual screen content.

### Interactive Hotspots
Highlight clickable elements (buttons, links, form fields) with animated circles or overlays to guide viewer attention.

### Voiceover Integration
Sync narration audio tracks with screen transitions using Remotion's audio composition features.

### Multiple Video Patterns
- **Slide show**: Sequential screen display with fixed timing
- **Feature highlight**: Zoom into specific UI elements
- **User flow**: Follow interaction paths across screens

**Sources:** [skills/remotion/README.md:87-93]()

## Future Media Skills

The media skills category is designed to accommodate additional media generation capabilities:

### Potential Additions

- **Animated GIF Generator**: Convert Stitch screens to lightweight GIFs for documentation
- **Interactive Slideshow**: Generate HTML-based slideshows with keyboard navigation
- **PDF Documentation**: Compile screen gallery PDFs with annotations
- **3D Mockups**: Generate device mockups (phone, tablet, desktop) with Stitch screens
- **A/B Comparison Videos**: Side-by-side comparison of design iterations

All future skills would follow the same integration pattern: retrieve assets from Stitch MCP Server, process using specialized rendering libraries, output media files.

**Sources:** [README.md:76-80]()

## Related Documentation

- For detailed `remotion` skill instructions, see [remotion Skill](#6.1)
- For external system integration details, see [External System Integration](#7.2)
- For design system extraction, see [design-md Skill](#3.2)
- For React component generation, see [react-components Skill](#4.1)

**Sources:** [README.md:1-82]()

---

