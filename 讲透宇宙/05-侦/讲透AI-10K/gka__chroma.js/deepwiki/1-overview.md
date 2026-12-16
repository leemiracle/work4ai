<!-- source: DeepWiki mcp.deepwiki.com · repo gka/chroma.js · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [docs/Makefile](docs/Makefile)
- [docs/index.html](docs/index.html)
- [docs/src/index.md](docs/src/index.md)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [readme.md](readme.md)

</details>



Chroma.js is a lightweight, zero-dependency JavaScript library for advanced color manipulation, conversion, and scale generation. This document introduces the library's core functionality, architecture, and key components.

For detailed API documentation, see [API Reference](#5), and for specific color manipulation utilities, see [Color Functionality](#4).

## Purpose and Scope

Chroma.js provides comprehensive tools for:

- Parsing colors from multiple formats (hex, RGB, named colors, etc.)
- Converting between numerous color spaces (RGB, HSL, Lab, LCH, etc.)
- Manipulating colors (brightening, darkening, saturating, etc.)
- Creating customizable color scales for data visualization
- Analyzing color properties (contrast, luminance, distance)
- Generating color palettes based on color theory

Sources: [readme.md:3-5]()), [docs/index.html:10-20]()

## Core Architecture

```mermaid
flowchart TD
    subgraph "Core System"
        A["chroma function"] --> B["Color class"]
        A --> C["Color Constructor Methods"]
        A --> D["Scale Generation"]
        A --> E["Color Analysis"]
        A --> F["Color Utilities"]
        
        C --> C1["chroma.rgb()"]
        C --> C2["chroma.hsl()"]
        C --> C3["chroma.lab()"]
        C --> C4["chroma.lch()"]
        C --> C5["...other spaces"]
        
        D --> D1["chroma.scale()"]
        D --> D2["chroma.bezier()"]
        D --> D3["chroma.brewer"]
        
        E --> E1["chroma.contrast()"]
        E --> E2["chroma.deltaE()"]
        E --> E3["chroma.distance()"]
        
        F --> F1["chroma.mix()"]
        F --> F2["chroma.average()"]
        F --> F3["chroma.random()"]
    end
    
    B --> G["Internal Color Representation"]
    G --> G1["_rgb array"]
    G --> G2["Color Operations"]
    G --> G3["Format Conversion"]
    
    G2 --> Op1["darken()"]
    G2 --> Op2["saturate()"]
    G2 --> Op3["set()"]
    
    G3 --> Conv1["hex()"]
    G3 --> Conv2["css()"] 
    G3 --> Conv3["rgb()"]
```

Sources: [docs/index.html:47-285](), [docs/index.html:326-520]()

## Color System

Chroma.js uses a flexible color system with RGB as its core internal representation. The library offers a universal constructor `chroma()` that intelligently detects input format, along with specific constructors for each color space.

```mermaid
flowchart TD
    subgraph "Color Creation"
        A["chroma()"] --> B["Format Detection"]
        B --> C1["Named Color"]
        B --> C2["Hex String"]
        B --> C3["RGB Values"]
        B --> C4["CSS String"]
        B --> C5["Color Object"]
        
        D["Specific Constructors"] --> D1["chroma.rgb()"]
        D --> D2["chroma.hsl()"] 
        D --> D3["chroma.lab()"]
        D --> D4["chroma.lch()"]
        D --> D5["chroma.cmyk()"]
        D --> D6["chroma.gl()"]
        D --> D7["chroma.temperature()"]
        D --> D8["chroma.oklab()"]
        D --> D9["chroma.oklch()"]
    end
    
    subgraph "Color Instance"
        E["Color Class"] --> F["Internal _rgb"]
        F --> G["Operations"]
        F --> H["Conversions"]
        
        G --> G1["darken()/brighten()"]
        G --> G2["saturate()/desaturate()"]
        G --> G3["alpha()"]
        G --> G4["set()/get()"]
        G --> G5["mix()"]
        
        H --> H1["Output Formats"]
        H1 --> Out1["hex()"]
        H1 --> Out2["rgb()/rgba()"]
        H1 --> Out3["hsl()/hsv()"]
        H1 --> Out4["css()"]
        H1 --> Out5["lab()/lch()"]
        H1 --> Out6["oklab()/oklch()"]
    end
    
    C1 --> F
    C2 --> F
    C3 --> F
    C4 --> F
    C5 --> F
    D1 --> F
    D2 --> F
    D3 --> F
    D4 --> F
    D5 --> F
    D6 --> F
    D7 --> F
    D8 --> F
    D9 --> F
```

Sources: [docs/index.html:48-179](), [docs/index.html:327-413](), [docs/index.html:414-520]()

## Color Spaces and Conversions

Chroma.js supports a wide range of color spaces, with RGB serving as the central "hub" for conversions. All color spaces can be converted to and from RGB, allowing for efficient transformation between any two spaces.

```mermaid
flowchart TD
    subgraph "Color Spaces"
        RGB(("Internal RGB"))
        
        RGB <--> HSL(("HSL/HSV"))
        RGB <--> LAB(("CIE LAB"))
        RGB <--> LCH(("LCH/HCL"))
        RGB <--> HEX["Hex String"]
        RGB <--> CSS["CSS String"]
        RGB <--> CMYK(("CMYK"))
        RGB <--> TEMP["Temperature"]
        RGB <--> GL["GL (0-1 RGB)"]
        RGB <--> NUM["Numeric"]
        RGB <--> OKLAB(("OKLAB"))
        RGB <--> OKLCH(("OKLCH"))
        
        LAB <--> LCH
        OKLAB <--> OKLCH
    end
    
    subgraph "Conversions"
        direction TB
        CONVERT["Color Space Conversion"]
        CONVERT --> PARSE["Format Parsers (to RGB)"]
        CONVERT --> EXPORT["Format Exporters (from RGB)"]
        
        PARSE --> P1["css2rgb()"]
        PARSE --> P2["hex2rgb()"]
        PARSE --> P3["hsl2rgb()"]
        PARSE --> P4["lab2rgb()"]
        PARSE --> P5["cmyk2rgb()"]
        PARSE --> P6["...others"]
        
        EXPORT --> E1["rgb2css()"]
        EXPORT --> E2["rgb2hex()"]
        EXPORT --> E3["rgb2hsl()"]
        EXPORT --> E4["rgb2lab()"]
        EXPORT --> E5["...others"]
    end
    
    HSL --> P3
    LAB --> P4
    CMYK --> P5
    HEX --> P2
    CSS --> P1
    
    RGB --> E1
    RGB --> E2
    RGB --> E3
    RGB --> E4
```

Sources: [docs/index.html:129-224](), [docs/index.html:414-520]()

## Color Scales

Color scales are a powerful feature of chroma.js, enabling smooth interpolation between colors for data visualization. The library offers extensive customization options for scales.

```mermaid
flowchart TD
    subgraph "Scale Creation"
        A["chroma.scale()"] --> B["Scale Object"]
        
        C["Input Options"] --> C1["Color Array"]
        C --> C2["ColorBrewer Name"]
        C --> C3["Default (white-black)"]
        
        C1 --> A
        C2 --> A
        C3 --> A
    end
    
    subgraph "Scale Configuration"
        B --> D1["scale.domain()"]
        B --> D2["scale.mode()"]
        B --> D3["scale.correctLightness()"]
        B --> D4["scale.padding()"]
        B --> D5["scale.colors()"]
        B --> D6["scale.classes()"]
        B --> D7["scale.gamma()"]
        
        D2 --> M1["'rgb'"]
        D2 --> M2["'lab'"]
        D2 --> M3["'lch'"]
        D2 --> M4["'hsl'"]
        D2 --> M5["'lrgb'"]
        D2 --> M6["'oklab'"]
        D2 --> M7["'oklch'"]
        
        D1 --> DOM1["Linear"]
        D1 --> DOM2["Custom Domain Points"]
        
        D6 --> CL1["Equidistant"]
        D6 --> CL2["Quantiles"]
        D6 --> CL3["k-means"]
    end
    
    subgraph "Scale Usage"
        B --> U1["scale(value)"]
        U1 --> U2["Color at position"]
    end
```

Sources: [docs/index.html:532-663](), [docs/index.html:309-325]()

## Usage Examples

Chroma.js offers a simple, chainable API for common color tasks:

| Operation | Example Code | Description |
|-----------|--------------|-------------|
| Color Creation | `chroma('hotpink')` | Create from named color |
| | `chroma('#ff3399')` | Create from hex string |
| | `chroma(255, 51, 153)` | Create from RGB values |
| | `chroma.hsl(330, 1, 0.6)` | Create using specific color space |
| Color Manipulation | `chroma('pink').darken().saturate(2)` | Chain multiple operations |
| | `chroma('red').alpha(0.5)` | Set transparency |
| Format Conversion | `color.hex()` | Output as hex string |
| | `color.rgb()` | Output as RGB array |
| | `color.css()` | Output as CSS string |
| Color Scales | `chroma.scale(['yellow', 'navy'])` | Create a scale between colors |
| | `scale.mode('lab')` | Set interpolation mode |
| | `scale(0.5)` | Get color at position |

Sources: [docs/index.html:13-29](), [readme.md:24-53]()

## Project Structure

The chroma.js codebase is organized into modules that correspond to the functional areas described above:

```mermaid
flowchart TD
    subgraph "Source Structure"
        A["index.js"] --> B["src/"]
        B --> B1["src/io/"]
        B --> B2["src/ops/"]
        B --> B3["src/generator/"]
        B --> B4["src/utils/"]
        B --> B5["src/Color.js"]
        B --> B6["src/chroma.js"]
        
        B1 --> C1["Color Input/Output"]
        C1 --> C1a["RGB Converters"]
        C1 --> C1b["HSL Converters"]
        C1 --> C1c["LAB Converters"]
        C1 --> C1d["Other Space Converters"]
        
        B2 --> C2["Color Operations"]
        C2 --> C2a["darken.js"]
        C2 --> C2b["saturate.js"]
        C2 --> C2c["mix.js"]
        
        B3 --> C3["Scale Generators"]
        C3 --> C3a["scale.js"]
        C3 --> C3b["bezier.js"]
        C3 --> C3c["brewer.js"]
        
        B4 --> C4["Utility Functions"]
        C4 --> C4a["contrast.js"]
        C4 --> C4b["deltaE.js"]
    end
    
    subgraph "Build Outputs"
        D["rollup.config.js"] --> E["Bundled Files"]
        E --> E1["chroma.js"]
        E --> E2["chroma.min.js"]
        E --> E3["chroma-light.js"]
        E --> E4["chroma-light.min.js"]
    end
```

Sources: [pnpm-lock.yaml:1-4](), [readme.md:69-89]()

## Library Evolution

Chroma.js has evolved significantly since its creation, with major improvements outlined in the CHANGELOG:

| Version | Key Additions |
|---------|--------------|
| 3.x | Modern CSS color spaces (lab, lch, oklab, oklch), CIE Lab white reference point control |
| 2.x | ES6 modules, shade/tint functions, OKLab/OKLch color spaces, bezier improvements |
| 1.x | LRG interpolation, color difference metrics (deltaE), RGB float precision, cached color scales |

Sources: [CHANGELOG.md:3-112]()

## Summary

Chroma.js provides a comprehensive toolkit for color manipulation, suitable for data visualization, design tools, and any application requiring sophisticated color operations. Its core design centers around a flexible color representation with RGB as the internal format, coupled with powerful conversion utilities to move between color spaces. The library combines simple, intuitive APIs with advanced color science capabilities, making it accessible yet powerful.

Sources: [readme.md:3-53](), [docs/index.html:10-68]()

---

