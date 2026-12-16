<!-- source: DeepWiki mcp.deepwiki.com · repo ComposioHQ/awesome-claude-skills · extra page Font Library · fetched 2026-11-19 -->

# Font Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [canvas-design/SKILL.md](canvas-design/SKILL.md)
- [canvas-design/canvas-fonts/ArsenalSC-OFL.txt](canvas-design/canvas-fonts/ArsenalSC-OFL.txt)
- [canvas-design/canvas-fonts/BigShoulders-OFL.txt](canvas-design/canvas-fonts/BigShoulders-OFL.txt)
- [canvas-design/canvas-fonts/BricolageGrotesque-OFL.txt](canvas-design/canvas-fonts/BricolageGrotesque-OFL.txt)

</details>



This page documents the font assets available in the `canvas-design` skill's font library, located in the [`canvas-design/canvas-fonts/`]() directory. These fonts are used during the canvas creation process to enable sophisticated typographic design integrated with visual art. For information about the overall canvas design workflow, see [Design Philosophy and Process](#4.3.1).

## Purpose and Scope

The font library provides a curated collection of professionally-designed typefaces that support the canvas-design skill's goal of creating museum-quality visual art. All fonts are licensed under the SIL Open Font License (OFL) Version 1.1, allowing free use, modification, and redistribution in artwork.

Sources: [canvas-design/SKILL.md:108](), [canvas-design/canvas-fonts/ArsenalSC-OFL.txt:1-94]()

## Font Library Architecture

```mermaid
graph TB
    subgraph "canvas-design/"
        SKILL["SKILL.md<br/>Canvas Creation Instructions"]
        
        subgraph "canvas-fonts/"
            ArsenalSC["ArsenalSC-Regular.ttf<br/>ArsenalSC-OFL.txt"]
            BigShoulders["BigShoulders-Bold.ttf<br/>BigShoulders-Regular.ttf<br/>BigShoulders-OFL.txt"]
            Boldonse["Boldonse-Regular.ttf<br/>Boldonse-OFL.txt"]
            Bricolage["BricolageGrotesque-Bold.ttf<br/>BricolageGrotesque-Regular.ttf<br/>BricolageGrotesque-OFL.txt"]
            Crimson["CrimsonPro-Bold.ttf<br/>CrimsonPro-Italic.ttf<br/>CrimsonPro-OFL.txt"]
            DMMono["DM Mono variants<br/>(referenced)"]
            EricaOne["Erica One variants<br/>(referenced)"]
        end
    end
    
    SKILL -->|"Search ./canvas-fonts"| ArsenalSC
    SKILL -->|"Search ./canvas-fonts"| BigShoulders
    SKILL -->|"Search ./canvas-fonts"| Boldonse
    SKILL -->|"Search ./canvas-fonts"| Bricolage
    SKILL -->|"Search ./canvas-fonts"| Crimson
    SKILL -->|"Search ./canvas-fonts"| DMMono
    SKILL -->|"Search ./canvas-fonts"| EricaOne
```

**Directory Structure: Font Library Organization**

The font library follows a flat directory structure where each font family has its TTF files and corresponding OFL license text file co-located in the `canvas-fonts/` directory.

Sources: [canvas-design/SKILL.md:108](), [canvas-design/canvas-fonts/]()

## Integration with Canvas Creation Workflow

```mermaid
graph LR
    subgraph "Design Philosophy Phase"
        Philosophy["Visual Philosophy<br/>(markdown file)"]
    end
    
    subgraph "Canvas Creation Phase"
        SKILL_Instructions["SKILL.md<br/>Canvas Creation Instructions"]
        Font_Search["'Search ./canvas-fonts'<br/>Line 108"]
        Font_Selection["Font Selection<br/>Based on Design Context"]
        Font_Download["Download Chosen Fonts"]
        Typography_Integration["Typography as Art Element"]
        
        SKILL_Instructions --> Font_Search
        Font_Search --> Font_Selection
        Font_Selection --> Font_Download
        Font_Download --> Typography_Integration
    end
    
    subgraph "canvas-fonts/ Directory"
        Arsenal["ArsenalSC"]
        BigS["BigShoulders"]
        Bold["Boldonse"]
        Brico["BricolageGrotesque"]
        Crim["CrimsonPro"]
        DM["DM Mono"]
        Erica["Erica One"]
    end
    
    Philosophy --> SKILL_Instructions
    Font_Selection -.-> Arsenal
    Font_Selection -.-> BigS
    Font_Selection -.-> Bold
    Font_Selection -.-> Brico
    Font_Selection -.-> Crim
    Font_Selection -.-> DM
    Font_Selection -.-> Erica
    
    Typography_Integration --> Output["PDF or PNG Output"]
```

**Diagram: Font Integration in Canvas Workflow**

The SKILL.md instructs users to "Search the `./canvas-fonts` directory" when selecting fonts for typography, emphasizing that fonts should be used creatively as part of the art itself, not just for typesetting.

Sources: [canvas-design/SKILL.md:108-110]()

## Available Fonts

### Arsenal SC

| Property | Value |
|----------|-------|
| **Files** | `ArsenalSC-Regular.ttf`, `ArsenalSC-OFL.txt` |
| **Variants** | Regular |
| **License** | SIL OFL 1.1 |
| **Copyright** | 2012 The Arsenal Project Authors (andrij.design@gmail.com) |
| **Version** | 2.001 (ttfautohint v1.8.4.7-5d5b) |
| **Format** | TrueType |

Arsenal SC is a small caps variant of the Arsenal typeface family, designed for display use.

Sources: [canvas-design/canvas-fonts/ArsenalSC-Regular.ttf:1-5](), [canvas-design/canvas-fonts/ArsenalSC-OFL.txt:1]()

### Big Shoulders

| Property | Value |
|----------|-------|
| **Files** | `BigShoulders-Bold.ttf`, `BigShoulders-Regular.ttf`, `BigShoulders-OFL.txt` |
| **Variants** | Bold, Regular |
| **License** | SIL OFL 1.1 |
| **Copyright** | 2019 The Big Shoulders Project Authors |
| **Variable Axes** | Optical size (opsz), Weight (wght) |
| **Format** | Variable TrueType |

Big Shoulders is a variable font family with optical size and weight axes. The available static instances include Regular and Bold weights. The font features open loops for "a", "y", "g" and an R leg design variant.

Sources: [canvas-design/canvas-fonts/BigShoulders-Bold.ttf:1-7](), [canvas-design/canvas-fonts/BigShoulders-Regular.ttf:1-7](), [canvas-design/canvas-fonts/BigShoulders-OFL.txt:1]()

### Boldonse

| Property | Value |
|----------|-------|
| **Files** | `Boldonse-Regular.ttf`, `Boldonse-OFL.txt` |
| **Variants** | Regular |
| **License** | SIL OFL 1.1 |
| **Copyright** | 2024 The Boldonse Project Authors |
| **Version** | 1.000 |
| **Foundry** | Universitype Foundry |
| **Format** | TrueType |

Boldonse is a contemporary typeface from Universitype Foundry, added to the collection in 2024.

Sources: [canvas-design/canvas-fonts/Boldonse-Regular.ttf:1-5](), [canvas-design/canvas-fonts/Boldonse-OFL.txt:1]()

### Bricolage Grotesque

| Property | Value |
|----------|-------|
| **Files** | `BricolageGrotesque-Bold.ttf`, `BricolageGrotesque-Regular.ttf`, `BricolageGrotesque-OFL.txt` |
| **Variants** | Bold, Regular |
| **License** | SIL OFL 1.1 |
| **Copyright** | 2022 The Bricolage Grotesque Project Authors |
| **Variable Axes** | Optical size (opsz), Width (wdth), Weight (wght) |
| **Format** | Variable TrueType |

Bricolage Grotesque is a variable font family with three axes: optical size, width, and weight. The static instances provided are Regular and Bold weights. It's a grotesque sans-serif suitable for both display and text use.

Sources: [canvas-design/canvas-fonts/BricolageGrotesque-Bold.ttf:1-8](), [canvas-design/canvas-fonts/BricolageGrotesque-Regular.ttf:1-8](), [canvas-design/canvas-fonts/BricolageGrotesque-OFL.txt:1]()

### Crimson Pro

| Property | Value |
|----------|-------|
| **Files** | `CrimsonPro-Bold.ttf`, `CrimsonPro-Italic.ttf`, `CrimsonPro-OFL.txt` (inferred) |
| **Variants** | Bold, Italic |
| **License** | SIL OFL 1.1 |
| **Format** | TrueType |

Crimson Pro is a serif typeface family. The library includes Bold and Italic variants, suitable for text-based designs requiring a traditional, readable typeface.

Sources: [canvas-design/canvas-fonts/CrimsonPro-Bold.ttf:1-2](), [canvas-design/canvas-fonts/CrimsonPro-Italic.ttf:1-2]()

### DM Mono

| Property | Value |
|----------|-------|
| **Status** | Referenced in SKILL.md, files not provided in snapshot |
| **License** | Assumed SIL OFL 1.1 |

DM Mono is referenced as one of the available fonts but its TTF files were not present in the provided file list.

Sources: [canvas-design/SKILL.md:1-5]()

### Erica One

| Property | Value |
|----------|-------|
| **Status** | Referenced in SKILL.md, files not provided in snapshot |
| **License** | Assumed SIL OFL 1.1 |

Erica One is referenced as one of the available fonts but its TTF files were not present in the provided file list.

Sources: [canvas-design/SKILL.md:1-5]()

## Font Variant Summary

```mermaid
graph TB
    subgraph "Serif Fonts"
        CrimsonBold["CrimsonPro-Bold.ttf"]
        CrimsonItalic["CrimsonPro-Italic.ttf"]
    end
    
    subgraph "Sans-Serif Fonts"
        BigSBold["BigShoulders-Bold.ttf<br/>(Variable)"]
        BigSReg["BigShoulders-Regular.ttf<br/>(Variable)"]
        BricoB["BricolageGrotesque-Bold.ttf<br/>(Variable)"]
        BricoR["BricolageGrotesque-Regular.ttf<br/>(Variable)"]
    end
    
    subgraph "Display Fonts"
        ArsenalSC["ArsenalSC-Regular.ttf<br/>(Small Caps)"]
        Boldonse["Boldonse-Regular.ttf"]
        EricaRef["Erica One<br/>(Referenced)"]
    end
    
    subgraph "Monospace Fonts"
        DMRef["DM Mono<br/>(Referenced)"]
    end
```

**Diagram: Font Classification by Category**

Sources: [canvas-design/canvas-fonts/]()

## Licensing Information

All fonts in the library are licensed under the **SIL Open Font License (OFL) Version 1.1**. Each font family has an accompanying `*-OFL.txt` file containing the full license text.

### Key License Terms

| Permission | Details |
|------------|---------|
| **Use** | Free to use, study, copy, merge, embed, modify |
| **Redistribution** | Freely redistributable as long as not sold by itself |
| **Modification** | Can create derivative works under same license |
| **Bundling** | Can be bundled/sold with any software |
| **Reserved Names** | Cannot use reserved font names for modified versions without permission |

### License Text Location Pattern

Each font family follows the naming convention:
- Font files: `[FontName]-[Variant].ttf`
- License file: `[FontName]-OFL.txt`

For example:
- `BigShoulders-Bold.ttf` → `BigShoulders-OFL.txt`
- `ArsenalSC-Regular.ttf` → `ArsenalSC-OFL.txt`

Sources: [canvas-design/canvas-fonts/ArsenalSC-OFL.txt:1-94](), [canvas-design/canvas-fonts/BigShoulders-OFL.txt:1-94](), [canvas-design/canvas-fonts/Boldonse-OFL.txt:1-94](), [canvas-design/canvas-fonts/BricolageGrotesque-OFL.txt:1-94]()

## Typography Guidelines from SKILL.md

The SKILL.md provides specific guidance on how fonts should be used in canvas creation:

### Text as Visual Element

> "Text as a contextual element: Text is always minimal and visual-first, but let context guide whether that means whisper-quiet labels or bold typographic gestures. A punk venue poster might have larger, more aggressive type than a minimalist ceramics studio identity. Most of the time, font should be thin."

Key principles:
1. **Context-driven scale**: Typography scale varies based on design context
2. **Default to thin weights**: Most designs use thin font weights
3. **Visual-first approach**: Text functions as a design element, not just content

Sources: [canvas-design/SKILL.md:108-109]()

### Font Selection Process

> "Download and use whatever fonts are needed to make this a reality. Get creative by making the typography actually part of the art itself -- if the art is abstract, bring the font onto the canvas, not typeset digitally."

The workflow involves:
1. **Search**: "Search the `./canvas-fonts` directory"
2. **Download**: Download necessary fonts from the directory
3. **Integrate**: Make typography part of the art composition itself
4. **Vary**: Use different fonts when writing text

Sources: [canvas-design/SKILL.md:108-110]()

### Design-Forward Typography

Typography must be "design-forward and prioritize visual communication" with emphasis on:
- Sophistication regardless of approach
- No overlap or elements falling off canvas edges
- Proper margins and breathing room
- Typography as integrated art element, not digital typesetting

Sources: [canvas-design/SKILL.md:108-109]()

## Technical Font Details

### Variable Font Axes

Several fonts in the library are variable fonts with the following axes:

| Font | Optical Size (opsz) | Width (wdth) | Weight (wght) |
|------|---------------------|--------------|---------------|
| **Big Shoulders** | ✓ | — | ✓ |
| **Bricolage Grotesque** | ✓ | ✓ | ✓ |

Variable fonts allow dynamic adjustment of these parameters without requiring separate font files for each weight/width combination.

Sources: [canvas-design/canvas-fonts/BigShoulders-Bold.ttf:1-7](), [canvas-design/canvas-fonts/BricolageGrotesque-Bold.ttf:1-8]()

### Font Metadata Examples

The TTF files contain extensive metadata. For example, `ArsenalSC-Regular.ttf` includes:

```
Version 2.001; ttfautohint (v1.8.4.7-5d5b)
Copyright 2012 The Arsenal Project Authors (andrij.design@gmail.com)
```

Sources: [canvas-design/canvas-fonts/ArsenalSC-Regular.ttf:1-5]()

`BigShoulders-Regular.ttf` includes:

```
Version 2.002;HoP;BigShoulders-Regular
Features: a y g open loops, R leg
Variable axes: Optical size, Weight
```

Sources: [canvas-design/canvas-fonts/BigShoulders-Regular.ttf:1-7]()

## File Naming Conventions

```mermaid
graph LR
    FontFamily["Font Family Name"]
    Variant["Variant Name"]
    Extension["File Extension"]
    
    FontFamily --> Hyphen1["-"]
    Hyphen1 --> Variant
    Variant --> Dot["."]
    Dot --> Extension
    
    Example1["ArsenalSC-Regular.ttf"]
    Example2["BigShoulders-Bold.ttf"]
    Example3["BricolageGrotesque-Regular.ttf"]
    Example4["CrimsonPro-Italic.ttf"]
    
    FontFamily -.->|"ArsenalSC"| Example1
    FontFamily -.->|"BigShoulders"| Example2
    FontFamily -.->|"BricolageGrotesque"| Example3
    FontFamily -.->|"CrimsonPro"| Example4
```

**Diagram: Font File Naming Pattern**

All font files follow the pattern: `[FontFamilyName]-[Variant].ttf`

Variants include:
- `Regular` - Standard weight
- `Bold` - Heavy weight
- `Italic` - Slanted style

Sources: [canvas-design/canvas-fonts/]()

## Usage in Canvas Creation

The font library supports the two-phase canvas creation process described in SKILL.md:

### Phase 1: Design Philosophy Creation

During this phase, font choices are not yet made. The design philosophy document describes the aesthetic approach but does not specify fonts.

Sources: [canvas-design/SKILL.md:10-85]()

### Phase 2: Canvas Creation

During canvas creation (line 100-127 of SKILL.md), fonts are selected and integrated:

1. **Context Evaluation**: Determine appropriate typographic scale based on design philosophy
2. **Font Search**: Search the `./canvas-fonts` directory
3. **Font Download**: Download selected fonts
4. **Typography Integration**: Apply fonts as part of visual composition
5. **Refinement**: Ensure no overlaps, proper spacing, and expert-level execution

The SKILL.md emphasizes: "Use different fonts if writing text" to encourage typographic variety.

Sources: [canvas-design/SKILL.md:100-127]()

## Copyright and Attribution

Each font has specific copyright holders and attribution requirements as documented in their OFL files:

| Font | Copyright Holder | Project URL |
|------|------------------|-------------|
| **Arsenal SC** | The Arsenal Project Authors | andrij.design@gmail.com |
| **Big Shoulders** | The Big Shoulders Project Authors | github.com/xotypeco/big_shoulders |
| **Boldonse** | The Boldonse Project Authors | github.com/googlefonts/boldonse |
| **Bricolage Grotesque** | The Bricolage Grotesque Project Authors | github.com/ateliertriay/bricolage |

The OFL license requires that copyright notices be included when redistributing fonts, but does not require attribution in documents created using the fonts.

Sources: [canvas-design/canvas-fonts/ArsenalSC-OFL.txt:1](), [canvas-design/canvas-fonts/BigShoulders-OFL.txt:1](), [canvas-design/canvas-fonts/Boldonse-OFL.txt:1](), [canvas-design/canvas-fonts/BricolageGrotesque-OFL.txt:1]()

---

