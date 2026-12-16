# Page: Overview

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

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [dist/chroma-light.cjs](dist/chroma-light.cjs)
- [dist/chroma-light.min.cjs](dist/chroma-light.min.cjs)
- [dist/chroma.cjs](dist/chroma.cjs)
- [dist/chroma.min.cjs](dist/chroma.min.cjs)
- [docs/index.html](docs/index.html)
- [docs/src/index.md](docs/src/index.md)
- [index.js](index.js)
- [src/Color.js](src/Color.js)
- [src/chroma.js](src/chroma.js)
- [src/io/input.js](src/io/input.js)
- [src/version.js](src/version.js)
- [test/manipulate.test.js](test/manipulate.test.js)

</details>



This document provides a comprehensive overview of the chroma.js system architecture, explaining the key components, their relationships, and the design principles that guide the library. Chroma.js is a compact JavaScript color manipulation library that handles color parsing, conversion, manipulation, and generation of color scales.

For information about specific color functionality, see [Color Functionality](#4), and for details on the build system, see [Build System](#3).

## Core Architecture Overview

Chroma.js is built around a central function that creates color objects, which are then manipulated through various operations. The library follows a modular design with clear separation between color representation, color space conversions, and color manipulation functions.

```mermaid
graph TD
    subgraph "Core Library Components"
        chroma["chroma() function"] --> Color["Color class"]
        Color --> rgb["_rgb internal representation"]
        
        chroma --> input["Input system"]
        input --> parsers["Format parsers"]
        input --> autodetect["format.autodetect"]
        
        Color --> methods["Color prototype methods"]
        methods --> outputMethods["Output methods<br>(hex, rgb, css, etc.)"]
        methods --> manipulationMethods["Manipulation methods<br>(darken, saturate, etc.)"]
        
        chroma --> generators["Generator functions"]
        generators --> scale["scale()"]
        generators --> mix["mix()"]
        generators --> bezier["bezier()"]
        generators --> random["random()"]
    end
```

Sources: [src/chroma.js](), [src/Color.js](), [index.js](), [src/io/input.js]()

The foundation of the architecture consists of:

1. **chroma function**: The main entry point that constructs new Color instances
2. **Color class**: The core class that represents a color and provides manipulation methods
3. **Internal representation**: Colors are internally stored as RGB arrays with alpha
4. **Format parsers**: Convert various input formats into the internal RGB representation
5. **Output methods**: Convert internal RGB to various output formats
6. **Manipulation methods**: Functions to modify colors (darken, brighten, mix, etc.)
7. **Generator functions**: Create new colors or color scales

### Entry Point and Color Class

The main `chroma()` function serves as the entry point to the library. This function creates instances of the `Color` class, which encapsulates all color-related functionality.

```mermaid
graph LR
    subgraph "Color Creation Flow"
        chroma["chroma(...args)"] --> Detector["format detection"]
        Detector -->|"mode identified"| FormatFn["input.format[mode]"]
        FormatFn -->|"RGB values"| ColorObj["new Color object<br>with _rgb property"]
    end
```

Sources: [src/chroma.js](), [src/Color.js]()

The `Color` constructor automatically detects the input format and converts it to the internal RGB representation. The constructor supports a wide variety of input formats including hex strings, RGB arrays, HSL values, named colors, and more.

### Color Formats and Parsing

Chroma.js uses a robust system for handling different color formats, with all input ultimately converted to internal RGB representation.

```mermaid
graph TD
    subgraph "Color Input System"
        input["input object<br>(src/io/input.js)"] --> format["format object"]
        input --> autodetect["autodetect array"]
        
        autodetect -->|"priority-sorted"| test["test methods"]
        test -->|"detects format"| mode["color mode"]
        mode --> formatFn["format[mode] parser"]
        formatFn -->|"returns"| rgb["RGB array"]
    end
```

Sources: [src/io/input.js](), [index.js:5-7](), [src/Color.js:17-31]()

The input system includes:
- A registry of format parsers (`input.format`)
- An auto-detection system (`input.autodetect`)
- Priority-based format detection
- Conversion to internal RGB representation

## Color Space System

A key feature of chroma.js is its support for multiple color spaces and the conversion between them. All conversions go through the internal RGB representation.

```mermaid
graph TD
    subgraph "Color Space Conversion System"
        rgb["Internal _rgb array<br>[r,g,b,a]"] -->|"rgb2hsl"| hsl["HSL"]
        rgb -->|"rgb2hsv"| hsv["HSV"]
        rgb -->|"rgb2lab"| lab["CIE Lab"]
        rgb -->|"rgb2lch"| lch["LCH"]
        rgb -->|"rgb2cmyk"| cmyk["CMYK"]
        rgb -->|"rgb2hex"| hex["Hex String"]
        rgb -->|"rgb2css"| css["CSS String"]
        rgb -->|"rgb2num"| num["Numeric"]
        rgb -->|"rgb2oklab"| oklab["OKLab"]
        rgb -->|"rgb2oklch"| oklch["OKLCH"]
        
        hsl -->|"hsl2rgb"| rgb
        hsv -->|"hsv2rgb"| rgb
        lab -->|"lab2rgb"| rgb
        lch -->|"lch2rgb"| rgb
        cmyk -->|"cmyk2rgb"| rgb
        hex -->|"hex2rgb"| rgb
        css -->|"css2rgb"| rgb
        num -->|"num2rgb"| rgb
        oklab -->|"oklab2rgb"| rgb
        oklch -->|"oklch2rgb"| rgb
    end
```

Sources: [index.js:108-122](), [src/io/cmyk/index.js](), [src/io/lab/index.js](), [src/io/lch/index.js](), [src/io/oklab/index.js](), [src/io/oklch/index.js]()

Each color space has:
- Functions to convert from RGB to that space
- Functions to convert from that space to RGB
- Constructor functions (e.g., `chroma.lab()`, `chroma.lch()`)
- Output methods on the Color class (e.g., `color.lab()`, `color.lch()`)

## Color Scale System

Chroma.js offers a powerful color scale system for generating color gradients and palettes.

```mermaid
graph TD
    subgraph "Color Scale System"
        scale["chroma.scale([colors])"] --> scaleObj["Scale Function Object"]
        
        scaleObj --> domainMethod["scale.domain()"]
        scaleObj --> modeMethod["scale.mode()"]
        scaleObj --> gammaMethod["scale.gamma()"]
        scaleObj --> cacheMethod["scale.cache()"]
        scaleObj --> correctLMethod["scale.correctLightness()"]
        scaleObj --> paddingMethod["scale.padding()"]
        scaleObj --> colorsMethod["scale.colors()"]
        scaleObj --> classesMethod["scale.classes()"]
        scaleObj --> outMethod["scale(value)"]
        
        domainMethod -->|"configure"| domainMapping["Input domain mapping"]
        modeMethod -->|"select"| interpolationMode["Color space for interpolation"]
        outMethod -->|"returns"| outputColor["Color at position"]
    end
```

Sources: [src/generator/scale.js](), [src/interpolator/]()

The scale system includes:
- Scale creation with `chroma.scale()`
- Domain configuration
- Interpolation mode selection
- Gamma correction
- Lightness correction
- Padding and classes for discrete scales

### Interpolation Modes

Chroma.js supports different color interpolation modes, each with unique characteristics:

| Mode | Description | Best For | File |
|------|-------------|----------|------|
| rgb  | Standard RGB | Simple gradients | src/interpolator/rgb.js |
| lrgb | Linear RGB | Smoother gradients | src/interpolator/lrgb.js |
| lab  | CIE Lab | Perceptual uniformity | src/interpolator/lab.js |
| lch  | CIE LCH | Hue transitions | src/interpolator/lch.js |
| hsl  | HSL | Rainbow effects | src/interpolator/hsl.js |
| oklab | OKLab | Better perceptual uniformity | src/interpolator/oklab.js |
| oklch | OKLCH | Better hue transitions | src/interpolator/oklch.js |

Sources: [src/interpolator/](), [index.js:21-31]()

## Project Structure

The codebase is organized into functional modules that reflect the architecture:

```mermaid
graph LR
    subgraph "Project Structure"
        index["index.js<br>Main entry point"] --> core["Core files"]
        core --> chroma["src/chroma.js"]
        core --> Color["src/Color.js"]
        core --> version["src/version.js"]
        
        index --> io["src/io/<br>Input/Output"]
        io --> css["css/"]
        io --> hex["hex/"]
        io --> rgb["rgb/"]
        io --> hsl["hsl/"]
        io --> lab["lab/"]
        io --> lch["lch/"]
        io --> cmyk["cmyk/"]
        io --> named["named/"]
        io --> oklab["oklab/"]
        io --> oklch["oklch/"]
        
        index --> ops["src/ops/<br>Operations"]
        ops --> alpha["alpha.js"]
        ops --> darken["darken.js"]
        ops --> saturate["saturate.js"]
        ops --> get["get.js"]
        ops --> set["set.js"]
        ops --> mix["mix.js"]
        ops --> shade["shade.js"]
        
        index --> interp["src/interpolator/"]
        index --> generator["src/generator/"]
        index --> utils["src/utils/"]
        index --> colors["src/colors/"]
    end
```

Sources: [index.js](), [package.json]()

The modular structure allows:
- Selective importing of specific functionality
- Clear separation of concerns
- Easy extension with new color spaces or operations
- Tree-shaking for smaller bundle sizes

## Color Manipulation and Analysis

Chroma.js provides a rich set of methods for manipulating and analyzing colors.

```mermaid
graph TD
    subgraph "Color Operations"
        Color["Color object"] --> Manipulate["Manipulation Operations"]
        Color --> Analyze["Analysis Operations"]
        Color --> Convert["Conversion Operations"]
        
        Manipulate --> darken["darken() / brighten()"]
        Manipulate --> saturate["saturate() / desaturate()"]
        Manipulate --> alpha["alpha()"]
        Manipulate --> set["set()"]
        Manipulate --> mix["mix()"]
        Manipulate --> shade["shade() / tint()"]
        
        Analyze --> luminance["luminance()"]
        Analyze --> contrast["contrast()"]
        Analyze --> distance["distance()"]
        Analyze --> deltaE["deltaE()"]
        
        Convert --> toRGB["rgb()"]
        Convert --> toHSL["hsl()"]
        Convert --> toLab["lab()"]
        Convert --> toLCH["lch()"]
        Convert --> toHex["hex()"]
        Convert --> toCSS["css()"]
    end
```

Sources: [src/ops/](), [index.js:8-18](), [test/manipulate.test.js]()

The operations include:
- **Manipulation**: Modifying colors (darken, brighten, saturate, etc.)
- **Analysis**: Evaluating properties and relationships between colors
- **Conversion**: Transforming colors between different representations

## Bundling and Exports

Chroma.js is distributed in several formats to accommodate different usage patterns.

```mermaid
graph TD
    subgraph "Build Outputs"
        src["Source files"] -->|"Rollup"| outputs["Build outputs"]
        
        outputs --> full["chroma.js/cjs<br>Full version"]
        outputs --> fullMin["chroma.min.js/cjs<br>Minified full"]
        outputs --> light["chroma-light.js/cjs<br>Light version"]
        outputs --> lightMin["chroma-light.min.js/cjs<br>Minified light"]
        
        src -->|"Direct imports"| treeshaking["Tree-shaking capability"]
    end
```

Sources: [dist/chroma.cjs](), [dist/chroma.min.cjs](), [dist/chroma-light.cjs](), [dist/chroma-light.min.cjs]()

The export system provides:
- Full and light bundle versions
- ES module and CommonJS formats
- Support for tree-shaking in modern build systems
- Direct importing from source files for granular inclusion

## Summary

Chroma.js follows a modular architecture with:
1. A central `chroma()` function as the entry point
2. The `Color` class as the core representation
3. RGB as the internal format with conversions to/from other spaces
4. Color operations implemented as methods on the Color prototype
5. Color scales as a powerful abstraction for generating color palettes
6. Modular organization that enables selective importing and tree-shaking

This architecture provides flexibility and power while maintaining a small bundle size, making it ideal for both simple color manipulation tasks and complex visualization applications.

---

# Page: Color System Design

# Color System Design

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dist/chroma-light.cjs](dist/chroma-light.cjs)
- [dist/chroma-light.min.cjs](dist/chroma-light.min.cjs)
- [dist/chroma.cjs](dist/chroma.cjs)
- [dist/chroma.min.cjs](dist/chroma.min.cjs)
- [docs/libs/chroma-light.cjs](docs/libs/chroma-light.cjs)
- [docs/libs/chroma-light.min.cjs](docs/libs/chroma-light.min.cjs)
- [docs/libs/chroma.cjs](docs/libs/chroma.cjs)
- [docs/libs/chroma.min.cjs](docs/libs/chroma.min.cjs)
- [index.js](index.js)
- [src/Color.js](src/Color.js)
- [src/chroma.js](src/chroma.js)
- [src/io/input.js](src/io/input.js)
- [src/version.js](src/version.js)
- [test/manipulate.test.js](test/manipulate.test.js)

</details>



This document describes the internal design of the color representation and conversion systems in the chroma.js library. It explains how colors are represented internally, how conversions between different color spaces are handled, and how these systems support the library's color manipulation capabilities.

For information about the overall architecture of chroma.js, see [Architecture](#2).
For information about the project structure and file organization, see [Project Structure](#2.2).

## 1. Color Class Architecture

The foundation of chroma.js is the `Color` class, which provides a unified representation for colors regardless of their input format.

### Core Components Diagram

```mermaid
graph TD
    A["chroma(...args)"] --> B["new Color(...args)"]
    B --> C["Format detection/conversion"]
    C --> D["Internal _rgb representation"]
    D --> E1["Manipulation methods<br>darken, brighten, etc."]
    D --> E2["Format output methods<br>hex(), rgb(), css(), etc."]
```

Sources: [src/chroma.js:3-10](), [src/Color.js:4-49]()

The main components of the color system are:

1. **Entry point**: The `chroma()` function creates a new `Color` instance
2. **Color class**: Handles format detection, conversion, and provides methods
3. **Internal representation**: All colors are converted to an RGB array
4. **Manipulation methods**: For changing color properties
5. **Format outputs**: For converting to various color formats

### Internal Color Representation

```mermaid
graph LR
    A["Color instance"] --> B["_rgb property"]
    B --> C["[r, g, b, a]"]
    C --> D["r: 0-255"]
    C --> E["g: 0-255"]
    C --> F["b: 0-255"]
    C --> G["a: 0-1"]
```

Sources: [src/Color.js:37-42]()

Colors are internally represented as an array of numbers in the `_rgb` property:

| Index | Value | Range | Description |
|-------|-------|-------|-------------|
| 0     | R     | 0-255 | Red component |
| 1     | G     | 0-255 | Green component |
| 2     | B     | 0-255 | Blue component |
| 3     | A     | 0-1   | Alpha (transparency) |

The `clip_rgb` function ensures all values are within valid ranges and tracks if any clipping occurred with a `_clipped` flag.

## 2. Color Format System

The format system handles parsing various color specifications and converting them to the internal RGB representation.

### Input Format Registry

```mermaid
graph TD
    A["input object"] --> B["input.format"]
    A --> C["input.autodetect"]
    B --> D["Format parsers<br>rgb2rgb, hex2rgb, etc."]
    C --> E["Format detection tests<br>with priorities"]
```

Sources: [src/io/input.js:1-4](), [src/Color.js:17-30]()

The format system consists of:

1. **Format registry**: Maps format names to parser functions
2. **Autodetect array**: List of format detection objects with priorities
3. **Parser functions**: Convert specific formats to RGB

### Color Construction Process

```mermaid
graph TD
    A["chroma(...args)"] --> B["new Color(...args)"]
    B --> C{"Mode specified?"}
    C -->|"Yes"| D["input.format[mode]"]
    C -->|"No"| E["Format autodetection"]
    E --> F["input.autodetect[].test(...args)"]
    F --> G["input.format[detected_mode]"]
    D --> H["rgb = parser(...args)"]
    G --> H
    H --> I["_rgb = clip_rgb(rgb)"]
    I --> J{"_rgb.length === 3?"}
    J -->|"Yes"| K["Add alpha = 1"]
    J -->|"No"| L["Final _rgb with alpha"]
    K --> L
```

Sources: [src/Color.js:16-43](), [index.js:108-122]()

The construction process:

1. If mode is specified, use corresponding parser
2. If not, run autodetection tests in priority order
3. Apply the appropriate parser to convert to RGB
4. Apply `clip_rgb` to ensure valid RGB values
5. Add alpha channel if not present (default 1.0)

## 3. Color Spaces and Conversion System

Chroma.js supports multiple color spaces with conversions between them. All color spaces are converted to and from the internal RGB representation.

### Supported Color Spaces

```mermaid
graph TD
    RGB((RGB)) --- HSL((HSL/HSV))
    RGB --- LAB((LAB))
    RGB --- LCH((LCH/HCL))
    RGB --- CMYK((CMYK))
    RGB --- HEX[Hex]
    RGB --- CSS[CSS Strings]
    RGB --- NUM[Numeric]
    RGB --- TEMP[Temperature]
    RGB --- XYZ((XYZ))
    RGB --- OKLAB((OKLAB))
    RGB --- OKLCH((OKLCH))
    
    LAB --- LCH
    OKLAB --- OKLCH
    XYZ --- LAB
    XYZ --- OKLAB
```

Sources: [index.js:108-122](), [src/io/*/index.js]()

### Color Space Conversion Flow

```mermaid
graph TD
    subgraph "Input Formats"
        A1["CSS String"] --> P1["css2rgb"]
        A2["Hex String"] --> P2["hex2rgb"]
        A3["HSL Array"] --> P3["hsl2rgb"]
        A4["LAB Array"] --> P4["lab2rgb"]
        A5["LCH Array"] --> P5["lch2rgb"]
        A6["CMYK Array"] --> P6["cmyk2rgb"]
        A7["OKLAB Array"] --> P7["oklab2rgb"]
        A8["OKLCH Array"] --> P8["oklch2rgb"]
    end
    
    subgraph "Internal Representation"
        B["RGB Array [r,g,b,a]"]
    end
    
    subgraph "Output Formats"
        C1["rgb2css"] --> D1["CSS String"]
        C2["rgb2hex"] --> D2["Hex String"]
        C3["rgb2hsl"] --> D3["HSL Array"]
        C4["rgb2lab"] --> D4["LAB Array"]
        C5["rgb2lch"] --> D5["LCH Array"]
        C6["rgb2cmyk"] --> D6["CMYK Array"]
        C7["rgb2oklab"] --> D7["OKLAB Array"]
        C8["rgb2oklch"] --> D8["OKLCH Array"]
    end
    
    P1 --> B
    P2 --> B
    P3 --> B
    P4 --> B
    P5 --> B
    P6 --> B
    P7 --> B
    P8 --> B
    
    B --> C1
    B --> C2
    B --> C3
    B --> C4
    B --> C5
    B --> C6
    B --> C7
    B --> C8
```

Sources: [dist/chroma.cjs:220-1087]()

### Color Space Properties and Usage

Different color spaces have different properties that make them suitable for various purposes:

| Color Space | Properties | Use Cases |
|-------------|------------|-----------|
| RGB         | Device-native, additive | Internal representation, digital displays |
| HSL/HSV     | Intuitive for humans | User interfaces, color selection |
| LAB         | Perceptually uniform | Color difference, manipulation |
| LCH         | Perceptual with intuitive parameters | Color scales, gradients |
| CMYK        | Subtractive color model | Print applications |
| OKLAB/OKLCH | Improved perceptual uniformity | Modern color manipulation |
| XYZ         | Device-independent | Conversion between color spaces |

Sources: [dist/chroma.cjs:386-464](), [dist/chroma.cjs:704-726]()

The conversion between color spaces often involves matrix transformations and non-linear corrections. For example, the RGB to LAB conversion involves:

1. Converting RGB to XYZ color space
2. Applying non-linear transformations
3. Converting XYZ to LAB

## 4. Color Manipulation System

Chroma.js provides various methods for manipulating colors, implemented in the operations files.

### Manipulation Method Types

```mermaid
graph TD
    A["Color Manipulation"] --> B["Lightness Operations"]
    A --> C["Saturation Operations"]
    A --> D["Hue Operations"]
    A --> E["Alpha Operations"]
    A --> F["Mixing Operations"]
    
    B --> B1["darken()/darker()"]
    B --> B2["brighten()/brighter()"]
    
    C --> C1["saturate()"]
    C --> C2["desaturate()"]
    
    D --> D1["set() - modify hue"]
    
    E --> E1["alpha()"]
    E --> E2["premultiply()"]
    
    F --> F1["shade() - mix with black"]
    F --> F2["tint() - mix with white"]
    F --> F3["mix() - blend colors"]
```

Sources: [index.js:8-19](), [test/manipulate.test.js:4-78]()

### Manipulation Operations Process

```mermaid
graph TD
    A["Original Color"] --> B["Convert to appropriate color space"]
    B --> C["Modify specific component"]
    C --> D["Convert back to RGB"]
    D --> E["New Color instance"]

    F["Operation example: darken()"] --> G["Convert to LAB"]
    G --> H["Decrease L component"]
    H --> I["Convert back to RGB"]
    I --> J["Return new Color"]
```

Sources: [test/manipulate.test.js:4-27]()

For example, the `darken()` operation:
1. Converts the color to LAB space
2. Decreases the L (lightness) component
3. Converts back to RGB
4. Returns a new Color instance

Different operations use the most appropriate color space:

| Operation | Color Space | Component Modified |
|-----------|-------------|-------------------|
| darken/brighten | LAB | L (lightness) |
| saturate/desaturate | LCH | C (chroma) |
| shade/tint | Various (configurable) | Mix with black/white |
| alpha | Any | Alpha channel |

Sources: [test/manipulate.test.js:49-77]()

## 5. Cross-Format Compatibility

Chroma.js ensures compatibility between different color formats and spaces through a system of conversions and validations.

```mermaid
graph TD
    A["Input Format"] --> B["Automatic Detection"]
    B --> C["Conversion to RGB"]
    C --> D["Validated RGB"]
    D --> E["Internal Operations"]
    E --> F["Color Space Conversion"]
    F --> G["Output Format"]
```

Sources: [src/Color.js:16-30](), [dist/chroma.cjs:779-829]()

Key aspects of this system:
1. **Format detection**: Identifies input format based on structure and content
2. **RGB conversion**: All inputs are converted to a standard RGB representation
3. **Value validation**: The `clip_rgb` function ensures RGB values are in range
4. **Operation consistency**: All operations work with the same internal representation
5. **Format flexibility**: Output can be in any supported format

## Summary

The color system design in chroma.js is built around a central RGB representation with flexible conversion to and from various color spaces. This design allows for:

1. Accepting color inputs in multiple formats
2. Performing color manipulations in the most appropriate color spaces
3. Converting colors to different formats for output
4. Providing a consistent API for all color operations

The system effectively balances flexibility, performance, and accuracy, making chroma.js a powerful tool for color manipulation in JavaScript.

Sources: [index.js:1-123](), [src/Color.js:1-49](), [src/chroma.js:1-11]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [index.js](index.js)
- [package.json](package.json)
- [rollup.config.js](rollup.config.js)
- [src/Color.js](src/Color.js)
- [src/chroma.js](src/chroma.js)
- [src/io/input.js](src/io/input.js)
- [test/manipulate.test.js](test/manipulate.test.js)

</details>



This document details the organization of files and directories in the chroma.js project. It provides a technical overview of the codebase structure, the relationship between key components, and how they are organized. For information about the color system design, see [Color System Design](#2.1). For details about the build system, see [Build System](#3).

## Directory Organization

Chroma.js follows a modular organization pattern with functionality separated into distinct directories based on purpose.

```mermaid
graph TD
    subgraph "Root Directory"
        A["package.json"] 
        B["index.js / index-light.js"] 
        C["rollup.config.js"]
        D["index.umd.js / index.umd.light.js"]
    end
    
    subgraph "Source Code"
        E["src/"]
        E --> F["src/io/"]
        E --> G["src/ops/"]
        E --> H["src/generator/"]
        E --> I["src/interpolator/"]
        E --> J["src/utils/"]
        E --> K["src/colors/"]
        E --> L["src/Color.js"]
        E --> M["src/chroma.js"]
    end
    
    subgraph "Distribution"
        N["dist/"]
        N --> O["dist/chroma.cjs"]
        N --> P["dist/chroma.min.cjs"]
        N --> Q["dist/chroma-light.cjs"]
        N --> R["dist/chroma-light.min.cjs"]
    end
    
    subgraph "Tests"
        S["test/"]
    end
    
    B --> E
    A --> C
    C --> N
    D --> N
```

The project structure consists of:

1. **Root Directory**: Contains configuration files and entry points
2. **Source Code (`src/`)**: Contains all the source code organized by functionality
3. **Distribution (`dist/`)**: Contains built distribution files
4. **Tests (`test/`)**: Contains test files for verifying functionality

Sources: [package.json:1-91](), [index.js:1-123](), [rollup.config.js:1-52]()

## Entry Points and Module Structure

Chroma.js provides different entry points for different use cases:

```mermaid
graph TD
    subgraph "Entry Points"
        A["index.js"] --> B["Full Version - ESM"]
        C["index-light.js"] --> D["Light Version - ESM"]
        E["index.umd.js"] --> F["Full Version - UMD"]
        G["index.umd.light.js"] --> H["Light Version - UMD"]
    end

    subgraph "Core Components"
        I["src/chroma.js"] --> J["Factory Function"]
        K["src/Color.js"] --> L["Color Class"]
    end

    subgraph "Functionality"
        M["IO"] --> N["Format Parsing/Export"]
        O["Operations"] --> P["Color Manipulation"]
        Q["Generators"] --> R["Scale/Palette Creation"]
        S["Interpolators"] --> T["Color Space Interpolation"]
        U["Utils"] --> V["Helpers/Analysis"]
        W["Colors"] --> X["Predefined Palettes"]
    end

    A --> I
    A --> K
    A --> M
    A --> O
    A --> Q
    A --> S
    A --> U
    A --> W
```

The `index.js` file serves as the main entry point, importing the core `chroma` function and extending it with all functionality. It imports:

1. The core `chroma` factory function from `src/chroma.js`
2. Color input/output modules from `src/io/`
3. Color operations from `src/ops/`
4. Interpolators from `src/interpolator/`
5. Color generators from `src/generator/`
6. Utility functions from `src/utils/`
7. Predefined color palettes from `src/colors/`
8. The `Color` class from `src/Color.js`

The light version excludes certain features to create a smaller bundle size.

Sources: [index.js:1-123](), [src/chroma.js:1-11](), [src/Color.js:1-50]()

## Source Code Organization

The source code is organized into distinct modules, each with a specific responsibility:

### Core Files

- **src/chroma.js**: Defines the main `chroma()` factory function
- **src/Color.js**: Implements the `Color` class that represents individual colors

### Functional Modules

| Directory | Purpose | Examples |
|-----------|---------|----------|
| src/io/ | Color format parsing and export | RGB, HSL, LAB, LCH, HEX, CSS |
| src/ops/ | Color operations/manipulation | darken, saturate, mix, alpha |
| src/generator/ | Color generation functions | scale, bezier, cubehelix, random |
| src/interpolator/ | Color space interpolation | rgb, lab, lch, hsl, oklch |
| src/utils/ | Utility functions | contrast, analyze, limits, clip_rgb |
| src/colors/ | Predefined color palettes | w3cx11, colorbrewer |

Each module follows a consistent pattern, either exporting functionality directly or through an index.js file.

Sources: [index.js:1-123](), [src/Color.js:1-50](), [src/chroma.js:1-11](), [src/io/input.js:1-5]()

## Module Dependency Structure

The following diagram illustrates the dependency relationships between major components:

```mermaid
graph TD
    subgraph "Core"
        A["chroma()"] --> B["Color Class"]
    end
    
    subgraph "Color Functionality"
        C["Input Formats"] --> B
        B --> D["Output Formats"]
        B --> E["Color Operations"]
        A --> F["Scale Generation"]
        F --> G["Interpolators"]
        A --> H["Predefined Colors"]
    end
    
    subgraph "Utilities"
        I["Analysis"] --> B
        J["Color Math"] --> B
    end
    
    A --> C
    A --> F
    A --> H
    A --> I
    A --> J
```

Key relationships:
- The `chroma()` function is the main entry point that creates `Color` instances
- The `Color` class relies on input format parsers to interpret different color formats
- Operations act on `Color` instances to transform colors
- Scales and generators use interpolators to create color transitions
- Utility functions provide analysis and computation capabilities

Sources: [index.js:1-123](), [src/Color.js:1-50](), [src/chroma.js:1-11]()

## Package Configuration and Exports

The `package.json` file defines how the package is exported and used:

```mermaid
graph TD
    subgraph "package.json exports"
        A["Main Export (./)"] --> B["ESM: index.js"]
        A --> C["CommonJS: dist/chroma.cjs"]
        
        D["Light Version (./light)"] --> E["ESM: index-light.js"]
        D --> F["CommonJS: dist/chroma-light.cjs"]
        
        G["Granular Exports"] --> H["src/colors/*.js"]
        G --> I["src/generator/*.js"]
        G --> J["src/interpolator/*.js"]
        G --> K["src/io/*.js"]
        G --> L["src/ops/*.js"]
        G --> M["src/utils/*.js"]
    end
```

The package.json exports configuration allows:
1. Importing the full library: `import chroma from 'chroma-js'`
2. Importing the light version: `import chroma from 'chroma-js/light'`
3. Granular imports of specific functionality: `import { rgb2hsl } from 'chroma-js/src/io/hsl'`

This flexible export configuration supports tree-shaking in modern bundlers, allowing users to include only the functionality they need.

Sources: [package.json:24-50]()

## Test Organization

Tests are organized by functionality, with files corresponding to the features they test:

- `test/manipulate.test.js`: Tests for color manipulation functions
- Other test files mirror the structure of the source code

Tests use the Vitest testing framework and follow a describe/it pattern for organizing test cases.

Sources: [test/manipulate.test.js:1-79](), [package.json:58-59]()

## Key Files Reference

| File | Purpose |
|------|---------|
| index.js | Main ESM entry point, imports and exports all functionality |
| index-light.js | Lightweight entry point with reduced functionality |
| index.umd.js | UMD entry point for the full version |
| index.umd.light.js | UMD entry point for the light version |
| package.json | Project metadata, dependencies, scripts, and exports configuration |
| rollup.config.js | Build configuration for bundling the library |
| src/Color.js | Core Color class implementation |
| src/chroma.js | Factory function for creating Color instances |

Sources: [index.js:1-123](), [package.json:1-91](), [rollup.config.js:1-52](), [src/Color.js:1-50](), [src/chroma.js:1-11]()

## Development Workflow

Based on the package.json scripts, the development workflow includes:

1. Building the library: `npm run build`
2. Running tests: `npm test`
3. Linting and formatting code: `npm run lint` and `npm run format`
4. Building documentation: `npm run docs`

The project uses Rollup for bundling, Vitest for testing, ESLint for linting, and Prettier for code formatting.

Sources: [package.json:53-62]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dist/chroma-light.cjs](dist/chroma-light.cjs)
- [dist/chroma-light.min.cjs](dist/chroma-light.min.cjs)
- [dist/chroma.cjs](dist/chroma.cjs)
- [dist/chroma.min.cjs](dist/chroma.min.cjs)
- [package.json](package.json)
- [rollup.config.js](rollup.config.js)
- [src/version.js](src/version.js)

</details>



This page documents the build system used by chroma.js, focusing on how the library is compiled, bundled, and distributed. The build system is responsible for transforming the source code in the `src/` directory into optimized JavaScript bundles for different environments. For information about the architectural design of the library itself, see [Architecture](#2).

## Overview

Chroma.js uses Rollup as its primary bundling tool to create different distribution formats of the library. The build system is designed to produce both standard and minified versions of the library, as well as a full version and a lightweight version with fewer features.

```mermaid
flowchart TB
    subgraph "Source Files"
        src["src/ directory"]
        index["index.js/index-light.js"]
    end

    subgraph "Build Configuration"
        package["package.json"]
        rollup["rollup.config.js"]
    end

    subgraph "Build Process"
        bundle["Rollup Bundling"]
        transpile["Transpilation (Buble)"]
        minify["Minification (Terser)"]
        license["License Injection"]
    end

    subgraph "Output Files"
        full["dist/chroma.cjs"]
        fullMin["dist/chroma.min.cjs"]
        light["dist/chroma-light.cjs"]
        lightMin["dist/chroma-light.min.cjs"]
    end

    src --> index
    index --> bundle
    package --> bundle
    rollup --> bundle

    bundle --> transpile
    transpile --> minify
    minify --> license

    license --> full
    license --> fullMin
    license --> light
    license --> lightMin
```

*The build process flow from source files to distribution bundles*

Sources: [package.json:1-91](), [rollup.config.js:1-51]()

## Build Tools and Dependencies

Chroma.js relies on several tools and packages to facilitate its build process:

| Tool | Purpose | Configuration |
|------|---------|---------------|
| Rollup | JavaScript module bundler | Defined in rollup.config.js |
| Buble | ES6+ transpiler (lighter alternative to Babel) | Used as Rollup plugin |
| Terser | JavaScript minifier | Applied for production builds |
| rollup-plugin-license | License header injection | Adds license from LICENSE file |
| pnpm | Package manager | Specified in package.json |

Sources: [package.json:64-80](), [rollup.config.js:1-7]()

## Build Configuration

### Rollup Configuration

The build process is primarily defined in `rollup.config.js`, which exports configurations for two bundle targets:

```mermaid
flowchart LR
    subgraph "Entry Points"
        umd["index.umd.js"]
        umdLight["index.umd.light.js"]
    end

    subgraph "Bundle Functions"
        bundle["bundle() function"]
    end

    subgraph "Rollup Plugins"
        buble["@rollup/plugin-buble"]
        terser["@rollup/plugin-terser"]
        license["rollup-plugin-license"]
    end

    subgraph "Output Targets"
        chroma["dist/chroma.cjs"]
        chromaMin["dist/chroma.min.cjs"]
        chromaLight["dist/chroma-light.cjs"]
        chromaLightMin["dist/chroma-light.min.cjs"]
    end

    umd --> bundle
    umdLight --> bundle
    
    bundle --> buble
    bundle --> terser
    bundle --> license
    
    buble --> chroma & chromaMin & chromaLight & chromaLightMin
    terser --> chromaMin & chromaLightMin
    license --> chroma & chromaMin & chromaLight & chromaLightMin
```

The configuration uses environment variables to determine whether to minify the output (controlled by `ROLLUP_WATCH` or `DEV` variables).

Sources: [rollup.config.js:8-51]()

### Package.json Configuration

The `package.json` file includes several build-related configurations:

1. **Type declaration**: Sets the project as an ES module
   ```json
   "type": "module"
   ```

2. **Entry points**: Defines the module entry points for different environments
   ```json
   "exports": {
     ".": {
       "import": "./index.js",
       "require": "./dist/chroma.cjs"
     },
     "./light": {
       "import": "./index-light.js",
       "require": "./dist/chroma-light.cjs"
     },
     // Additional granular exports...
   }
   ```

3. **Main entry**: Specifies the default entry point
   ```json
   "main": "./index.js"
   ```

Sources: [package.json:7-52]()

## Build Process and Scripts

The build process can be initiated through npm scripts defined in `package.json`:

```mermaid
flowchart TD
    subgraph "Build Commands"
        build["npm run build"]
        publish["npm publish"]
        test["npm test"]
        prepublish["prepublishOnly"]
    end

    subgraph "Build Steps"
        rollup["rollup -c"]
        rollupDev["cross-env DEV=1 rollup -c"]
        updateVersion["node .bin/update-version.cjs"]
    end

    subgraph "Output"
        dist["dist/ files"]
    end

    publish --> prepublish
    prepublish --> test
    prepublish --> updateVersion
    prepublish --> build
    
    build --> rollup
    build --> rollupDev
    
    rollup --> dist
    rollupDev --> dist
```

Key scripts:

| Script | Command | Purpose |
|--------|---------|---------|
| build | `rollup -c && cross-env DEV=1 rollup -c` | Builds both production (minified) and development versions |
| prepublishOnly | `npm test -- --run && node .bin/update-version.cjs && npm run build` | Runs before publishing to ensure tests pass, version is updated, and fresh builds are created |
| test | `vitest` | Runs tests using Vitest |
| lint | `prettier --check ... && eslint ...` | Checks code formatting and linting |
| format | `prettier --write ...` | Formats code according to project standards |

Sources: [package.json:53-62]()

## Output Formats and Files

The build process generates four main output files:

1. **dist/chroma.cjs**: The full version of the library in CommonJS format
2. **dist/chroma.min.cjs**: Minified full version
3. **dist/chroma-light.cjs**: Lightweight version with fewer features
4. **dist/chroma-light.min.cjs**: Minified lightweight version

Each output file includes:
- A comprehensive license header
- The full bundled code, properly transpiled for compatibility
- Minification for the `.min.cjs` files
- Version information from `src/version.js`

```mermaid
flowchart LR
    subgraph "Source Variants"
        full["Full chroma.js"]
        light["Light chroma.js"]
    end

    subgraph "Build Variants"
        dev["Development Build"]
        prod["Production Build"]
    end

    subgraph "Output Files"
        chromaCjs["chroma.cjs"]
        chromaMinCjs["chroma.min.cjs"]
        chromaLightCjs["chroma-light.cjs"]
        chromaLightMinCjs["chroma-light.min.cjs"]
    end

    full --> dev --> chromaCjs
    full --> prod --> chromaMinCjs
    light --> dev --> chromaLightCjs
    light --> prod --> chromaLightMinCjs
```

Sources: [dist/chroma.cjs:1-56](), [dist/chroma.min.cjs:1-56](), [dist/chroma-light.cjs:1-56](), [dist/chroma-light.min.cjs:1-56]()

## Versioning and Automatic Updates

The version information is stored in `src/version.js` and gets automatically updated during the build process:

```javascript
// this gets updated automatically
export const version = '3.1.2';
```

This version information is incorporated into the built library (as seen in line 211 of `chroma.cjs`):

```javascript
// this gets updated automatically
var version = '3.1.2';
```

The `.bin/update-version.cjs` script (referenced in the `prepublishOnly` script) is responsible for updating this version number based on the version in `package.json`.

Sources: [src/version.js:1-3](), [dist/chroma.cjs:211](), [package.json:54]()

## Development vs Production Builds

The build system differentiates between development and production builds:

1. **Development builds** are created when the `DEV` environment variable is set to 1 or when in watch mode (`ROLLUP_WATCH`).
   - These builds are not minified
   - They contain more readable code for debugging

2. **Production builds** are created by default when running `npm run build`.
   - These builds are minified with Terser
   - They are optimized for size and performance

The differentiation is controlled by the `minify` variable in `rollup.config.js`:

```javascript
const minify = !process.env.ROLLUP_WATCH && !process.env.DEV;
```

Sources: [rollup.config.js:8](), [rollup.config.js:35-38]()

## Full vs Light Versions

The build system produces two variants of the library:

1. **Full version** (`chroma.cjs`/`chroma.min.cjs`):
   - Contains all features and color spaces
   - Larger bundle size
   - Entry point: `index.umd.js`

2. **Light version** (`chroma-light.cjs`/`chroma-light.min.cjs`):
   - Contains a subset of features
   - Smaller bundle size
   - Entry point: `index.umd.light.js`

The different entry points are defined in the `rollup.config.js` file:

```javascript
export default [
    bundle('index.umd.js', 'chroma'),
    bundle('index.umd.light.js', 'chroma-light')
];
```

Sources: [rollup.config.js:14-17](), [package.json:24-32]()

## Conclusion

The chroma.js build system uses Rollup along with several plugins to create optimized bundles for different use cases. It supports both development and production builds, as well as full and lightweight versions of the library. The system is designed to automatically update version information and include license headers in all output files.

---

# Page: Package Configuration

# Package Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [package.json](package.json)
- [rollup.config.js](rollup.config.js)

</details>



This document details the configuration of the chroma.js package as defined in its package.json file and related build configuration files. It covers the package metadata, module type, exports configuration, available scripts, build outputs, and licensing information. For information about the actual build process and Rollup bundling configuration, see [Rollup Configuration](#3.2).

## Package Metadata

The chroma.js package is configured with the following basic metadata:

| Property | Value | Description |
|----------|-------|-------------|
| name | chroma-js | The package name as published to npm |
| description | JavaScript library for color conversions | Brief summary of the library |
| version | 3.1.2 | Current version using semantic versioning |
| packageManager | pnpm@9.6.0 | Preferred package manager and version |
| author | Gregor Aisch | Primary author |
| type | module | Indicates this is an ES module package |
| homepage | https://github.com/gka/chroma.js | Project homepage URL |

The package also includes keywords, maintainer information, and repository details to help with discoverability and contributions.

Sources: [package.json:1-23]()

## Module Type and Exports

Chroma.js is configured as an ES module (`"type": "module"`) but provides compatibility with CommonJS through its exports configuration. The package offers multiple entry points:

```mermaid
graph TD
    subgraph "Package Entry Points"
        A["chroma-js"] --> B["Main Entry Point"]
        A --> C["Light Version"]
        A --> D["Component Modules"]
        
        B --> B1["import: ./index.js"]
        B --> B2["require: ./dist/chroma.cjs"]
        
        C --> C1["import: ./index-light.js"]
        C --> C2["require: ./dist/chroma-light.cjs"]
        
        D --> D1["colors"]
        D --> D2["generator"]
        D --> D3["interpolator"]
        D --> D4["io"]
        D --> D5["ops"]
        D --> D6["utils"]
    end
```

The exports field provides a conditional exports map that determines which file to use based on how the package is being imported:

- The main entry point:
  - For ES modules: `./index.js`
  - For CommonJS: `./dist/chroma.cjs`

- A "light" version with reduced functionality:
  - For ES modules: `./index-light.js`
  - For CommonJS: `./dist/chroma-light.cjs`

- Direct access to component modules:
  - `./src/colors/*.js`
  - `./src/generator/*.js`
  - `./src/interpolator/*.js`
  - `./src/io/*.js`
  - `./src/ops/*.js`
  - `./src/utils/*.js`

This configuration allows users to choose between importing the entire library or only specific components, as well as between the full and light versions.

Sources: [package.json:7-52]()

## Available Scripts

The package.json file defines several npm scripts for different development tasks:

| Script | Command | Purpose |
|--------|---------|---------|
| prepublishOnly | `npm test -- --run && node .bin/update-version.cjs && npm run build` | Automatically run before publishing to npm |
| build | `rollup -c && cross-env DEV=1 rollup -c` | Build both production and development versions |
| docs | `cd docs && make` | Generate documentation |
| docs-preview | `cd docs && make && make preview` | Generate and preview documentation |
| test | `vitest` | Run tests with Vitest |
| test:update | `vitest -u` | Update test snapshots |
| lint | `prettier --check ... && eslint ...` | Check code formatting and lint |
| format | `prettier --write ...` | Fix code formatting issues |
| prepare | `husky` | Set up Git hooks with Husky |

These scripts automate common development workflows and ensure consistent code quality and testing before releases.

```mermaid
flowchart TD
    subgraph "Publishing Flow"
        A["npm publish"] --> B["prepublishOnly"]
        B --> C["test"]
        B --> D["update-version"]
        B --> E["build"]
        
        E --> F["Production Build"]
        E --> G["Development Build"]
    end
    
    subgraph "Development Flow"
        H["Code Changes"] --> I["lint/format"]
        I --> J["test"]
        J --> K["docs-preview"]
        K --> L["build"]
    end
```

Sources: [package.json:53-63]()

## Build Configuration

The build process for chroma.js produces multiple variations of the library:

1. Full version (standard)
2. Light version (reduced functionality)

Each version is built in two formats:
- Unminified (for development)
- Minified (for production)

The build is configured by `rollup.config.js`, which exports an array of bundle configurations for the different versions:

```mermaid
flowchart TD
    subgraph "Build Outputs"
        A["rollup.config.js"] --> B["index.umd.js"]
        A --> C["index.umd.light.js"]
        
        B --> D["dist/chroma.cjs"]
        B --> E["dist/chroma.min.cjs"]
        
        C --> F["dist/chroma-light.cjs"]
        C --> G["dist/chroma-light.min.cjs"]
    end
```

The building process includes:
1. Transpilation with Buble
2. Minification with Terser (for production builds)
3. Adding license information to the output files

The environment variable `DEV` controls whether to build development or production versions, while `ROLLUP_WATCH` determines if Rollup is in watch mode.

Sources: [package.json:55](), [rollup.config.js:1-51]()

## Development Dependencies

Chroma.js uses several development dependencies for building, testing, and maintaining code quality:

| Category | Dependencies |
|----------|-------------|
| Building | @rollup/plugin-buble, @rollup/plugin-terser, rollup, rollup-plugin-license, cross-env |
| Testing | vitest |
| Code Quality | eslint, prettier, husky |
| Documentation | markdown-to-html, http-server |

These dependencies provide the tools necessary for transpiling ES modules, bundling the code, running tests, enforcing code style, and generating documentation.

Sources: [package.json:64-81]()

## Licensing

Chroma.js is distributed under a dual license:

```mermaid
flowchart TD
    subgraph "Chroma.js Licensing"
        A["chroma.js"] --> B["BSD-3-Clause"]
        A --> C["Apache-2.0"]
        
        B --> D["Main Library Code"]
        C --> E["ColorBrewer Colors"]
        A --> F["X11 Color Names"]
    end
```

The main library code is licensed under the BSD-3-Clause license, while the included colors from colorbrewer2.org are under the Apache License 2.0. This is reflected in the `"license"` field in package.json:

```
"license": "(BSD-3-Clause AND Apache-2.0)"
```

The full license text is available in the LICENSE file, which also mentions that the named colors are taken from X11 Color Names.

Sources: [package.json:82](), [LICENSE:1-55]()

## Package Manager Compatibility

While the package primarily uses pnpm as its package manager, it is compatible with other package managers like npm and yarn. The package also includes a special configuration for the SPM package manager, although this appears to be a legacy configuration:

```json
"spm": {
  "main": "chroma.js",
  "ignore": [
    "src",
    "doc",
    "test"
  ]
}
```

This configuration tells SPM which files to include or ignore when installing the package.

Sources: [package.json:5](), [package.json:83-90]()

---

# Page: Rollup Configuration

# Rollup Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [rollup.config.js](rollup.config.js)

</details>



## Purpose and Scope

This document details the Rollup bundling configuration used in chroma.js, explaining how the source code is compiled into distributable formats. It covers the build process, plugins, output formats, and configuration options that transform the modular ES6 codebase into browser and Node.js compatible packages. For information about the overall package configuration and available scripts, see [Package Configuration](#3.1).

## Configuration Overview

The chroma.js build system uses Rollup as its bundler to create both standard and minified distributions of the library. The configuration generates UMD (Universal Module Definition) format outputs that work across different environments including browsers (as a global variable), AMD module loaders, and CommonJS environments like Node.js.

```mermaid
graph TD
    subgraph "Build Configuration"
        A["rollup.config.js"] --> B["bundle function"]
        B -->|"Full version"| C["bundle('index.umd.js', 'chroma')"]
        B -->|"Light version"| D["bundle('index.umd.light.js', 'chroma-light')"]
    end
    
    subgraph "Build Process"
        C --> E["Transpile (Buble)"]
        D --> E
        E --> F["Minify (if production)"]
        F --> G["Add License"]
    end
    
    subgraph "Output Files"
        G -->|"Standard"| H["dist/chroma.cjs"]
        G -->|"Minified"| I["dist/chroma.min.cjs"]
        G -->|"Light standard"| J["dist/chroma-light.cjs"]
        G -->|"Light minified"| K["dist/chroma-light.min.cjs"]
    end
```

Sources: [rollup.config.js:1-51](), [package.json:52-63]()

## Entry Points and Bundle Types

The build system creates two distinct bundles of the library:

1. **Full Version**: Includes all features and color spaces
2. **Light Version**: A smaller bundle that excludes some features for reduced file size

Each bundle is generated in both standard and minified formats, resulting in four main output files:

| Entry Point | Bundle Name | Output File | Description |
|-------------|-------------|-------------|-------------|
| index.umd.js | chroma | dist/chroma.cjs | Full version (standard) |
| index.umd.js | chroma | dist/chroma.min.cjs | Full version (minified) |
| index.umd.light.js | chroma-light | dist/chroma-light.cjs | Light version (standard) |
| index.umd.light.js | chroma-light | dist/chroma-light.min.cjs | Light version (minified) |

The bundle creation is defined by the default export in the configuration file:

```mermaid
graph LR
    A["export default [...]"] --> B["bundle('index.umd.js', 'chroma')"]
    A --> C["bundle('index.umd.light.js', 'chroma-light')"]
    
    B --> D["UMD bundle for full version"]
    C --> E["UMD bundle for light version"]
```

Sources: [rollup.config.js:14-17](), [package.json:24-32]()

## Bundle Configuration Function

The Rollup configuration uses a `bundle()` function to create configuration objects for each bundle type. This function accepts two parameters:

1. `input`: The source file path (entry point)
2. `target`: The output file name base

The function returns a complete Rollup configuration object that specifies:
- Input file
- Output format and options 
- Plugins to apply during bundling

```mermaid
graph TD
    A["bundle(input, target)"] --> B["Configuration Object"]
    
    B --> C["input: entry file path"]
    B --> D["output: { format, file, name, etc. }"]
    B --> E["plugins: [buble, terser, license]"]
    
    D --> F["file: dist/{target}{minify ? '.min' : ''}.cjs"]
    D --> G["format: 'umd'"]
    D --> H["name: 'chroma'"]
```

Sources: [rollup.config.js:19-51]()

## Build Plugins

The configuration uses three main Rollup plugins:

1. **@rollup/plugin-buble**: Transpiles ES6+ syntax to more widely compatible JavaScript
   - Configured with `{ transforms: { dangerousForOf: true } }` to handle `for...of` loops

2. **@rollup/plugin-terser**: Minifies code for production builds
   - Only applied when not in development mode (controlled by environment variables)
   - Configured with `{ mangle: true }` to reduce variable name sizes

3. **rollup-plugin-license**: Adds license information to the output bundles
   - Includes the full LICENSE file content in the bundle header

```mermaid
graph LR
    A["Source Code"] --> B["Buble Transpiler"]
    B --> C{{"Is minify enabled?"}}
    C -->|"Yes"| D["Terser Minifier"]
    C -->|"No"| E["Skip Minification"]
    D --> F["License Injector"]
    E --> F
    F --> G["Final Bundle"]
```

Sources: [rollup.config.js:29-48]()

## Environment Variables and Build Modes

The build process behavior is controlled by environment variables:

1. `process.env.ROLLUP_WATCH`: Set during development watch mode
2. `process.env.DEV`: Can be manually set to indicate development build

Minification is disabled when either of these variables is set, allowing for faster builds during development and readable output for debugging:

```javascript
const minify = !process.env.ROLLUP_WATCH && !process.env.DEV;
```

The build script in `package.json` includes commands for both production and development builds:

```
"build": "rollup -c && cross-env DEV=1 rollup -c ",
```

This creates both minified (production) and non-minified (development) versions in a single command.

Sources: [rollup.config.js:8-8](), [package.json:55-55]()

## Output Configuration

The output configuration specifies how the bundled code should be packaged:

| Option | Value | Purpose |
|--------|-------|---------|
| `file` | `dist/${target}${minify ? '.min' : ''}.cjs` | Output file path with conditional `.min` suffix |
| `format` | `'umd'` | Universal Module Definition format for cross-environment compatibility |
| `exports` | `'default'` | Makes the library available as a default export |
| `name` | `'chroma'` | Global variable name when used in browser environments |

```mermaid
graph TD
    subgraph "Bundle Input"
        A["index.umd.js"] --> C["Full Version"]
        B["index.umd.light.js"] --> D["Light Version"]
    end
    
    subgraph "Bundle Processing"
        C --> E["Rollup + Plugins"]
        D --> E
    end
    
    subgraph "Output Files"
        E -->|"minify=false"| F["dist/chroma.cjs"]
        E -->|"minify=true"| G["dist/chroma.min.cjs"]
        E -->|"minify=false"| H["dist/chroma-light.cjs"]
        E -->|"minify=true"| I["dist/chroma-light.min.cjs"]
    end
    
    subgraph "Export Mapping (package.json)"
        F --> J["import: './index.js'"]
        G --> K["require: './dist/chroma.cjs'"]
        H --> L["import: './index-light.js'"]
        I --> M["require: './dist/chroma-light.cjs'"]
    end
```

Sources: [rollup.config.js:22-28](), [package.json:24-32]()

## Integration with Package Scripts

The Rollup build process is integrated into the npm scripts defined in `package.json`:

1. **Regular build**: `npm run build` creates all output formats
2. **Pre-publish build**: The `prepublishOnly` script runs tests, updates version info, and builds all formats
3. **Development workflow**: Formatting and linting scripts help maintain code quality

The build command creates both production (minified) and development (non-minified) builds in a single command:

```
"build": "rollup -c && cross-env DEV=1 rollup -c "
```

The `cross-env` utility ensures that environment variables work consistently across different operating systems.

Sources: [package.json:53-62]()

## License Handling

The Rollup configuration includes special handling for license information. The `rollup-plugin-license` plugin adds the content of the LICENSE file to the top of each generated bundle:

```mermaid
graph LR
    A["LICENSE file"] --> B["rollup-plugin-license"]
    B --> C["Read license content"]
    C --> D["Add as banner to bundle"]
    D --> E["Final bundle with license header"]
```

This ensures that all distributed files properly maintain the license information, which is particularly important as chroma.js uses a dual license approach (BSD-3-Clause AND Apache-2.0).

Sources: [rollup.config.js:39-47](), [package.json:82-82]()

---

# Page: Color Functionality

# Color Functionality

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [dist/chroma-light.cjs](dist/chroma-light.cjs)
- [dist/chroma-light.min.cjs](dist/chroma-light.min.cjs)
- [dist/chroma.cjs](dist/chroma.cjs)
- [dist/chroma.min.cjs](dist/chroma.min.cjs)
- [docs/index.html](docs/index.html)
- [docs/src/index.md](docs/src/index.md)
- [index.js](index.js)
- [src/Color.js](src/Color.js)
- [src/chroma.js](src/chroma.js)
- [src/io/input.js](src/io/input.js)
- [src/version.js](src/version.js)
- [test/manipulate.test.js](test/manipulate.test.js)

</details>



This page provides an overview of the color-related capabilities in chroma.js, a JavaScript library for color conversions and manipulations. It covers how colors are created, represented, manipulated, and output in various formats and color spaces.

For information about color scales and interpolation, see [Color Scales and Interpolation](#4.5).

## Color System Architecture

The chroma.js library is built around a core color system that provides a rich set of capabilities for working with colors. The following diagram illustrates the overall architecture:

```mermaid
graph TD
    chroma["chroma() function"] --> Color["Color class"]
    Color --> rgb["_rgb property [r,g,b,a]"]
    
    subgraph "InputModule"
        Input["input.format"] --> CSS["css2rgb"]
        Input --> HEX["hex2rgb"]
        Input --> RGB_IN["rgb2rgb"]
        Input --> HSL_IN["hsl2rgb"]
        Input --> LAB_IN["lab2rgb"]
        Input --> LCH_IN["lch2rgb"]
        Input --> CMYK_IN["cmyk2rgb"]
        Input --> OKLAB_IN["oklab2rgb"]
        Input --> OKLCH_IN["oklch2rgb"]
    end
    
    subgraph "OutputMethods"
        Output["Color.prototype"] --> HEX_OUT["hex()"]
        Output --> RGB_OUT["rgb()"]
        Output --> HSL_OUT["hsl()"]
        Output --> CSS_OUT["css()"]
        Output --> LAB_OUT["lab()"]
        Output --> LCH_OUT["lch()"]
        Output --> OKLAB_OUT["oklab()"]
        Output --> OKLCH_OUT["oklch()"]
    end
    
    subgraph "ManipulationMethods"
        Manipulation["Color.prototype"] --> DARKEN["darken()"]
        Manipulation --> BRIGHTEN["brighten()"]
        Manipulation --> SATURATE["saturate()"]
        Manipulation --> ALPHA["alpha()"]
        Manipulation --> MIX["mix()"]
        Manipulation --> SET["set()"]
        Manipulation --> SHADE["shade()"]
        Manipulation --> TINT["tint()"]
    end
    
    subgraph "AnalysisMethods"
        Analysis["Color.prototype"] --> LUMINANCE["luminance()"]
        Analysis --> CONTRAST["contrast()"]
        Analysis --> DISTANCE["distance()"]
        Analysis --> DELTA_E["deltaE()"]
    end
    
    Color --> Input
    Color --> Output
    Color --> Manipulation
    Color --> Analysis
```

Sources: [src/chroma.js](), [src/Color.js](), [index.js]()

## Color Representation

At the core of chroma.js is the `Color` class, which is the internal representation of a color. All operations in the library revolve around creating, manipulating, and outputting this `Color` object.

### Internal RGB Representation

All colors in chroma.js are internally represented as an array of RGB values with an alpha channel:

```
_rgb = [r, g, b, a]
```

Where:
- `r`, `g`, and `b` are the red, green, and blue components (0-255)
- `a` is the alpha (opacity) value (0-1)

When a color is created, regardless of the input format, it is converted to this internal RGB representation. This allows for consistent manipulation across all color spaces.

Sources: [src/Color.js:36-43]()

### Color Creation

Colors can be created using the `chroma()` function, which automatically detects the input format:

```javascript
// Different ways to create the same red color
chroma('red')                // Named color
chroma('#ff0000')            // Hex string
chroma(255, 0, 0)            // RGB values
chroma([255, 0, 0])          // RGB array
chroma(0, 1, 0.5, 'hsl')     // HSL with explicit mode
chroma({h: 0, s: 1, l: 0.5}) // Object notation
```

The `Color` constructor automatically detects the format or uses the specified mode to convert the input to the internal RGB representation.

Sources: [src/Color.js:15-43](), [docs/index.html:75-115]()

## Color Spaces

Chroma.js supports multiple color spaces, each with its own characteristics and use cases. All color spaces are ultimately converted to and from the internal RGB representation.

```mermaid
graph TD
    subgraph "InternalRepresentation"
        RGB["RGB (_rgb=[r,g,b,a])"]
    end
    
    subgraph "RGBbasedSpaces"
        HSL["HSL"]
        HSV["HSV"]
        HCG["HCG"]
        HSI["HSI"]
        CMYK["CMYK"]
        HEX["Hexadecimal"]
    end
    
    subgraph "CIESpaces"
        LAB["Lab"]
        LCH["LCH"]
        XYZ["XYZ"]
    end
    
    subgraph "PerceptualSpaces"
        OKLAB["OKLab"]
        OKLCH["OKLch"]
    end
    
    RGB -- "rgb2hsl()" --> HSL
    HSL -- "hsl2rgb()" --> RGB
    
    RGB -- "rgb2hsv()" --> HSV
    HSV -- "hsv2rgb()" --> RGB
    
    RGB -- "rgb2hcg()" --> HCG
    HCG -- "hcg2rgb()" --> RGB
    
    RGB -- "rgb2hsi()" --> HSI
    HSI -- "hsi2rgb()" --> RGB
    
    RGB -- "rgb2cmyk()" --> CMYK
    CMYK -- "cmyk2rgb()" --> RGB
    
    RGB -- "rgb2hex()" --> HEX
    HEX -- "hex2rgb()" --> RGB
    
    RGB -- "rgb2xyz()" --> XYZ
    XYZ -- "xyz2rgb()" --> RGB
    
    XYZ -- "xyz2lab()" --> LAB
    LAB -- "lab2xyz()" --> XYZ
    
    LAB -- "lab2lch()" --> LCH
    LCH -- "lch2lab()" --> LAB
    
    RGB -- "rgb2oklab()" --> OKLAB
    OKLAB -- "oklab2rgb()" --> RGB
    
    OKLAB -- "oklab2oklch()" --> OKLCH
    OKLCH -- "oklch2oklab()" --> OKLAB
```

### Supported Color Spaces

| Color Space | Description | Components | Range |
|-------------|-------------|------------|-------|
| RGB | Red, Green, Blue | r, g, b | 0-255 |
| HSL | Hue, Saturation, Lightness | h, s, l | h: 0-360, s,l: 0-1 |
| HSV | Hue, Saturation, Value | h, s, v | h: 0-360, s,v: 0-1 |
| HCG | Hue, Chroma, Gray | h, c, g | h: 0-360, c,g: 0-1 |
| HSI | Hue, Saturation, Intensity | h, s, i | h: 0-360, s,i: 0-1 |
| CMYK | Cyan, Magenta, Yellow, Key (Black) | c, m, y, k | 0-1 |
| Lab | CIE L*a*b* | L, a, b | L: 0-100, a,b: -128-127 |
| LCH | CIE LCH (Lightness, Chroma, Hue) | L, c, h | L: 0-100, c: 0-150, h: 0-360 |
| OKLab | Improved perceptual Lab | L, a, b | L: 0-1, a,b: -0.4-0.4 |
| OKLch | Improved perceptual LCH | L, c, h | L: 0-1, c: 0-0.4, h: 0-360 |

Sources: [docs/index.html:129-223](), [docs/src/index.md:128-223]()

### White Point in Lab Color Space

For CIE Lab and LCH color spaces, chroma.js allows controlling the white reference point:

```javascript
// Get current white point
chroma.getLabWhitePoint(); // Default is 'd65'

// Set white point to F2 (cool white fluorescent)
chroma.setLabWhitePoint('F2');
```

Supported white points include: `D50`, `D55`, `D65`, `A`, `B`, `C`, `F2`, `F7`, `F11`, and `E`.

Sources: [docs/index.html:152-176](), [docs/src/index.md:152-176]()

## Color Input and Parsing

Chroma.js can create colors from various input formats. The library automatically detects the format when not explicitly specified.

```mermaid
graph LR
    subgraph "InputFormats"
        HEX["Hexadecimal (#ff0000)"]
        NAME["Named Colors (red)"]
        RGB_VAL["RGB Values (255,0,0)"]
        HSL_VAL["HSL Values (0,1,0.5)"]
        LAB_VAL["Lab Values (50,-80,80)"]
        CSS["CSS Strings (rgb(255,0,0))"]
        OBJ["Object Notation ({r:255,g:0,b:0})"]
    end
    
    subgraph "ChromaFunction"
        CHROMA["chroma()"]
    end
    
    subgraph "ColorObject"
        COLOR["Color(_rgb=[r,g,b,a])"]
    end
    
    HEX --> CHROMA
    NAME --> CHROMA
    RGB_VAL --> CHROMA
    HSL_VAL --> CHROMA
    LAB_VAL --> CHROMA
    CSS --> CHROMA
    OBJ --> CHROMA
    
    CHROMA --> COLOR
```

### Input Methods

| Method | Example | Description |
|--------|---------|-------------|
| Named colors | `chroma('red')` | W3C X11 color names |
| Hex string | `chroma('#ff0000')` | 3 or 6 digit hex, with/without # |
| Hex number | `chroma(0xff0000)` | Numeric hex value |
| RGB values | `chroma(255, 0, 0)` | Red, green, blue as separate arguments |
| RGB array | `chroma([255, 0, 0])` | Red, green, blue as array |
| HSL | `chroma(0, 1, 0.5, 'hsl')` | Hue, saturation, lightness with mode |
| HSV | `chroma(0, 1, 0.6, 'hsv')` | Hue, saturation, value with mode |
| Lab | `chroma(50, -80, 80, 'lab')` | L, a, b with mode |
| LCH | `chroma(50, 100, 0, 'lch')` | L, c, h with mode |
| CMYK | `chroma(0, 1, 1, 0, 'cmyk')` | C, M, Y, K with mode |
| GL | `chroma(1, 0, 0, 'gl')` | RGB in 0-1 range |
| Object | `chroma({h:0, s:1, l:0.5})` | Object with color space components |
| Temperature | `chroma.temperature(5000)` | Color temperature in Kelvin |

### CSS Color String Parsing

Chroma.js can parse CSS color strings including modern CSS color functions:

```javascript
// RGB/RGBA formats
chroma('rgb(255, 0, 0)');
chroma('rgba(255, 0, 0, 0.5)');

// HSL/HSLA formats
chroma('hsl(0, 100%, 50%)');
chroma('hsla(0, 100%, 50%, 0.5)');

// Modern CSS formats (since v3.0)
chroma('lab(50% -80 80)');
chroma('lch(50% 100 0)');
chroma('oklab(0.5 -0.2 0.2)');
chroma('oklch(0.5 0.2 0)');
```

Sources: [docs/index.html:75-126](), [docs/src/index.md:75-126](), [CHANGELOG.md:16-19]()

## Color Output and Formatting

Chroma.js provides various methods to output colors in different formats.

### Output Methods

| Method | Example Result | Description |
|--------|----------------|-------------|
| `hex()` | `"#ff0000"` | Hexadecimal string |
| `hex('rgba')` | `"#ff0000ff"` | Hex with alpha channel |
| `hex('argb')` | `"#ffff0000"` | Hex with alpha channel first |
| `rgb()` | `[255, 0, 0]` | RGB array |
| `rgba()` | `[255, 0, 0, 1]` | RGBA array |
| `hsl()` | `[0, 1, 0.5]` | HSL array |
| `hsv()` | `[0, 1, 1]` | HSV array |
| `hsi()` | `[0, 1, 0.33]` | HSI array |
| `lab()` | `[50, 80, 67]` | Lab array |
| `lch()` | `[50, 105, 40]` | LCH array |
| `oklab()` | `[0.63, 0.22, 0.12]` | OKLab array |
| `oklch()` | `[0.63, 0.25, 30]` | OKLch array |
| `cmyk()` | `[0, 1, 1, 0]` | CMYK array |
| `gl()` | `[1, 0, 0, 1]` | GL array (RGB in 0-1 range) |
| `css()` | `"rgb(255 0 0)"` | CSS string (modern syntax) |
| `css('hsl')` | `"hsl(0deg 100% 50%)"` | CSS string with specified color space |
| `name()` | `"red"` | Color name (if exact match exists) |
| `num()` | `16711680` | Numeric value |
| `temperature()` | `~4600` | Estimated color temperature in K |

### CSS Color Output

The `css()` method outputs colors in modern CSS format:

```javascript
chroma('red').css();                // "rgb(255 0 0)"
chroma('red').alpha(0.5).css();     // "rgba(255 0 0 / 0.5)"
chroma('red').css('hsl');           // "hsl(0deg 100% 50%)"
chroma('red').css('lab');           // "lab(54.291% 80.812 69.89)"
chroma('red').css('oklch');         // "oklch(63.136% 25.339% 29.234deg)"
```

Note: Since version 3.0, chroma.js uses modern CSS color syntax (spaces instead of commas).

Sources: [docs/index.html:424-664](), [docs/src/index.md:424-664](), [CHANGELOG.md:16-19]()

## Color Manipulation

Chroma.js provides a variety of methods to manipulate colors.

```mermaid
graph TD
    subgraph "ColorObject"
        COLOR["Color Object"]
    end
    
    subgraph "LightnessManipulation"
        DARKEN["darken(amount)"]
        BRIGHTEN["brighten(amount)"]
        LUMINANCE["luminance(value)"]
    end
    
    subgraph "SaturationManipulation"
        SATURATE["saturate(amount)"]
        DESATURATE["desaturate(amount)"]
    end
    
    subgraph "AlphaManipulation"
        ALPHA["alpha(value)"]
    end
    
    subgraph "MixingMethods"
        MIX["mix(color, ratio, mode)"]
        SHADE["shade(ratio, mode)"]
        TINT["tint(ratio, mode)"]
    end
    
    subgraph "DirectManipulation"
        SET["set(channel, value)"]
    end
    
    COLOR -- "Chain" --> DARKEN
    COLOR -- "Chain" --> BRIGHTEN
    COLOR -- "Chain" --> LUMINANCE
    COLOR -- "Chain" --> SATURATE
    COLOR -- "Chain" --> DESATURATE
    COLOR -- "Chain" --> ALPHA
    COLOR -- "Chain" --> MIX
    COLOR -- "Chain" --> SHADE
    COLOR -- "Chain" --> TINT
    COLOR -- "Chain" --> SET
    
    DARKEN --> COLOR
    BRIGHTEN --> COLOR
    LUMINANCE --> COLOR
    SATURATE --> COLOR
    DESATURATE --> COLOR
    ALPHA --> COLOR
    MIX --> COLOR
    SHADE --> COLOR
    TINT --> COLOR
    SET --> COLOR
```

### Lightness Manipulation

```javascript
// Darken a color
chroma('red').darken();       // default amount: 1
chroma('red').darken(2);      // larger amount: 2
chroma('red').darker();       // alias for darken()

// Brighten a color
chroma('red').brighten();     // default amount: 1
chroma('red').brighten(2);    // larger amount: 2
chroma('red').brighter();     // alias for brighten()

// Set specific luminance
chroma('red').luminance(0.5); // set to 50% luminance
```

### Saturation Manipulation

```javascript
// Increase saturation
chroma('slategray').saturate();    // default amount: 1
chroma('slategray').saturate(2);   // larger amount: 2

// Decrease saturation
chroma('hotpink').desaturate();    // default amount: 1
chroma('hotpink').desaturate(2);   // larger amount: 2
```

### Alpha Manipulation

```javascript
// Set alpha value
chroma('red').alpha(0.5);     // 50% opacity

// Get alpha value
chroma('rgba(255,0,0,0.35)').alpha(); // returns 0.35
```

### Color Mixing

```javascript
// Mix with another color
chroma('red').mix('blue');              // default ratio: 0.5
chroma('red').mix('blue', 0.25);        // 25% blue, 75% red
chroma('red').mix('blue', 0.75, 'lab'); // in Lab color space

// Mix with black (shade)
chroma('red').shade();                  // default ratio: 0.5
chroma('red').shade(0.25);              // 25% shade

// Mix with white (tint)
chroma('red').tint();                   // default ratio: 0.5
chroma('red').tint(0.25);               // 25% tint
```

### Channel Manipulation

```javascript
// Change a single channel
chroma('skyblue').set('hsl.h', 0);           // set hue to 0
chroma('hotpink').set('lch.c', 30);          // set chroma to 30

// Relative changes
chroma('orangered').set('lab.l', '*0.5');    // multiply lightness by 0.5
chroma('darkseagreen').set('lch.c', '*2');   // double chroma

// Get a channel value
chroma('orangered').get('lab.l');            // get Lab lightness
chroma('orangered').get('rgb.g');            // get green component
```

Sources: [docs/index.html:327-573](), [docs/src/index.md:327-573](), [test/manipulate.test.js](), [CHANGELOG.md:23-24]()

## Color Analysis

Chroma.js includes several methods for analyzing and comparing colors.

### Color Information

```javascript
// Check if color was clipped during conversion
chroma('ultraviolet').clipped(); // true for colors outside RGB gamut

// Get luminance (perceived brightness)
chroma('white').luminance();     // 1
chroma('black').luminance();     // 0
chroma('red').luminance();       // ~0.21
```

### Color Comparison

```javascript
// Calculate contrast ratio (WCAG)
chroma.contrast('pink', 'hotpink');  // ~1.27 (too low)
chroma.contrast('pink', 'purple');   // ~5.16 (sufficient)

// Calculate APCA contrast (new in v3.1)
chroma.contrastAPCA('hotpink', 'pink');  // ~22
chroma.contrastAPCA('purple', 'pink');   // ~58

// Distance between colors in a color space
chroma.distance('#fff', '#ff0', 'rgb');  // Euclidean distance in RGB
chroma.distance('#fff', '#ff0', 'lab');  // Euclidean distance in Lab

// DeltaE color difference (CIE2000)
chroma.deltaE('#efefef', '#eee');        // ~0.89 (barely noticeable)
chroma.deltaE('#efefef', '#000');        // ~100 (maximum difference)
```

Sources: [docs/index.html:252-290](), [docs/src/index.md:252-290](), [docs/index.html:365-386](), [docs/src/index.md:365-386](), [CHANGELOG.md:362-363]()

## Static Color Utilities

In addition to instance methods, chroma.js provides several static utilities for working with colors.

### Color Creation Utilities

```javascript
// Create a random color
chroma.random();

// Mix two colors
chroma.mix('red', 'blue');                // default ratio: 0.5
chroma.mix('red', 'blue', 0.25);          // 25% blue, 75% red
chroma.mix('red', 'blue', 0.5, 'lab');    // in Lab color space

// Average multiple colors
chroma.average(['red', 'blue', 'green']); // average in lrgb mode
chroma.average(['red', 'blue'], 'lab');   // average in Lab mode
chroma.average(['red', 'blue'], 'lch', [2, 1]); // weighted average
```

### Blend Modes

```javascript
// Blend colors using various modes
chroma.blend('4CBBFC', 'EEEE22', 'multiply');
chroma.blend('4CBBFC', 'EEEE22', 'screen');
chroma.blend('4CBBFC', 'EEEE22', 'overlay');
```

Supported blend modes: `multiply`, `darken`, `lighten`, `screen`, `overlay`, `burn`, and `dodge`.

Sources: [docs/index.html:267-337](), [docs/src/index.md:267-337]()

## Color Space Summary

The following table summarizes the key characteristics and use cases for the different color spaces in chroma.js:

| Color Space | Best For | Characteristics |
|-------------|----------|-----------------|
| RGB | Digital displays | Additive model, not perceptually uniform |
| HSL | UI color pickers | Intuitive for humans, not perceptually uniform |
| HSV | UI color pickers | Similar to HSL, better for some use cases |
| CMYK | Print design | Subtractive model for print media |
| Lab | Color analysis | Perceptually uniform, device-independent |
| LCH | Color design | Like Lab but with polar coordinates, more intuitive |
| OKLab | Perceptual color | Improved perceptual uniformity over Lab |
| OKLch | Perceptual color | Like OKLab but with polar coordinates |

Each color space has its strengths for different use cases. For example:
- Use RGB/HSL for basic web color manipulation
- Use Lab/LCH for perceptually uniform color scales
- Use OKLab/OKLch for the most perceptually accurate color manipulations

Sources: [docs/index.html:142-223](), [docs/src/index.md:142-223](), [CHANGELOG.md:31-33]()

---

# Page: Color Spaces

# Color Spaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [dist/chroma-light.cjs](dist/chroma-light.cjs)
- [dist/chroma-light.min.cjs](dist/chroma-light.min.cjs)
- [dist/chroma.cjs](dist/chroma.cjs)
- [dist/chroma.min.cjs](dist/chroma.min.cjs)
- [docs/index.html](docs/index.html)
- [docs/libs/chroma-light.cjs](docs/libs/chroma-light.cjs)
- [docs/libs/chroma-light.min.cjs](docs/libs/chroma-light.min.cjs)
- [docs/libs/chroma.cjs](docs/libs/chroma.cjs)
- [docs/libs/chroma.min.cjs](docs/libs/chroma.min.cjs)
- [docs/src/index.md](docs/src/index.md)
- [src/version.js](src/version.js)

</details>



## Purpose and Scope

This document details the various color spaces supported by chroma.js, how they are represented internally, and how conversions between them work. Color spaces are a fundamental component of chroma.js, enabling accurate color representation, manipulation, and conversion for various use cases. For information about color input and parsing, see [Color Input and Parsing](#4.2). For details on color manipulation, see [Color Manipulation](#4.4).

## Overview of Color Spaces in chroma.js

Color spaces provide different ways to represent and think about colors mathematically. Each color space has its own set of characteristics, advantages, and applications. In chroma.js, RGB serves as the internal representation, with conversions to and from other color spaces built around this central format.

```mermaid
graph TD
    subgraph "Color Space Architecture"
        Input["Color Input"] --> Parser["Format Parser"]
        Parser --> InternalRGB["Internal _rgb Representation"]
        InternalRGB --> Converters["Format Converters"]
        Converters --> Output["Color Output"]
        
        InternalRGB --- Operations["Color Operations"]
    end
    
    subgraph "Color Space Categories"
        RGB_Based["RGB-based Spaces"] --> InternalRGB
        CIE_Based["CIE-based Spaces"] --> InternalRGB
        Perceptual["Perceptual Spaces"] --> InternalRGB
        Other["Other Formats"] --> InternalRGB
    end
    
    RGB_Based --> |"Includes"| RGB_Types["RGB, RGBA, HSL, HSV, HCG, GL"]
    CIE_Based --> |"Includes"| CIE_Types["CIELAB, CIELCH, HCL"]
    Perceptual --> |"Includes"| Perceptual_Types["OKLAB, OKLCH"]
    Other --> |"Includes"| Other_Types["CMYK, Hex, CSS, Temperature"]
```

Sources: [docs/index.html:183-205](), [docs/src/index.md:183-205]()

## Internal Color Representation

All colors in chroma.js are internally represented as RGB arrays with values normalized to the 0-255 range for R, G, and B components, plus an alpha channel (0-1). This representation is stored in the `_rgb` property of color objects.

```mermaid
graph LR
    Color["Color Object"] --> RGB["_rgb Array"]
    RGB --> R["R (0-255)"]
    RGB --> G["G (0-255)"]
    RGB --> B["B (0-255)"]
    RGB --> A["Alpha (0-1)"]
    
    Color --> Methods["Color Methods"]
    Methods --> Converters["Conversion Methods<br>rgb(), hsl(), lab(), etc."]
    Methods --> Manipulators["Manipulation Methods<br>darken(), saturate(), etc."]
```

Sources: [dist/chroma.cjs:74-86](), [dist/chroma.cjs:161-208]()

## Color Space Categories

Chroma.js organizes its color spaces into several categories:

| Category | Color Spaces | Characteristics |
|----------|--------------|-----------------|
| RGB-based | RGB, RGBA, HSL, HSLA, HSV, HSI, HCG, GL | Components based on RGB model or transformations of it |
| CIE-based | CIELAB, CIELCH, HCL | Based on CIE standards; perceptually uniform |
| Perceptual | OKLAB, OKLCH | Modern perceptually uniform spaces |
| Other | CMYK, Hex, CSS, Temperature | Specialized formats for specific use cases |

Sources: [docs/index.html:79-223](), [docs/src/index.md:79-223]()

### RGB-based Color Spaces

RGB-based color spaces use the Red, Green, and Blue components as the foundation or transform them into more intuitive formats.

#### RGB/RGBA

The standard RGB color model represents colors as combinations of red, green, and blue light. In chroma.js, RGB values typically range from 0 to 255.

```javascript
chroma(255, 0, 0);                // red
chroma.rgb(255, 0, 0);            // alternate syntax
chroma(255, 0, 0, 0.5);           // red with 50% opacity
```

#### GL

GL is a variant of RGB where component values are normalized to the range of 0 to 1.

```javascript
chroma.gl(1, 0, 0);               // red
chroma.gl(1, 0, 0, 0.5);          // red with 50% opacity
```

#### HSL/HSLA

HSL (Hue, Saturation, Lightness) represents colors by:
- Hue: angle in degrees (0-360)
- Saturation: percentage (0-1)
- Lightness: percentage (0-1)

```javascript
chroma.hsl(0, 1, 0.5);            // red
chroma(0, 1, 0.5, 'hsl');         // alternate syntax
```

#### HSV

HSV (Hue, Saturation, Value) is similar to HSL but uses value instead of lightness.

```javascript
chroma.hsv(0, 1, 1);              // red
```

#### HCG

HCG (Hue, Chroma, Gray) provides another alternative to HSL and HSV.

```javascript
chroma.hcg(0, 1, 0);              // red
```

Sources: [docs/index.html:79-115](), [docs/index.html:185-245](), [docs/src/index.md:79-115](), [docs/src/index.md:185-245]()

### CIE-based Color Spaces

CIE-based color spaces are based on standards from the International Commission on Illumination (CIE) and are designed to be perceptually uniform.

#### CIELAB (Lab)

The CIELAB color space (also known as L*a*b*) includes:
- L: Lightness (0-100)
- a: Green-Red component (-128 to +127)
- b: Blue-Yellow component (-128 to +127)

```javascript
chroma.lab(50, 40, -60);          // green-blue
```

#### CIELCH (LCh)

CIELCH is a cylindrical representation of CIELAB, with:
- L: Lightness (0-100)
- C: Chroma/colorfulness (0-100+)
- h: Hue angle (0-360)

```javascript
chroma.lch(50, 70, 270);          // blue
```

#### HCL

HCL is the same as CIELCH but with the components reordered (Hue, Chroma, Lightness).

```javascript
chroma.hcl(270, 70, 50);          // blue (same as LCh example)
```

#### White Point Configuration

Chroma.js allows setting the reference white point for CIE color spaces, which affects how colors are interpreted.

```javascript
chroma.getLabWhitePoint();        // get current white point
chroma.setLabWhitePoint('D50');   // set to D50 illuminant
```

Sources: [docs/index.html:140-204](), [docs/src/index.md:140-204](), [dist/chroma.cjs:374-540]()

### Perceptual Color Spaces

Modern color spaces designed for improved perceptual uniformity.

#### OKLAB

An improvement over CIELAB, designed to be more perceptually uniform.

```javascript
chroma.oklab(0.5, -0.1, 0.1);     // teal-like color
```

#### OKLCH

Cylindrical representation of OKLAB (like CIELCH is to CIELAB).

```javascript
chroma.oklch(0.5, 0.2, 240);      // blue
```

Sources: [docs/index.html:205-223](), [docs/src/index.md:205-223]()

### Other Color Formats

#### CMYK

The CMYK (Cyan, Magenta, Yellow, Key/Black) color model used in printing.

```javascript
chroma.cmyk(0, 1, 1, 0);          // red
```

#### Temperature

Color temperatures in Kelvin, corresponding to the color of black-body radiation.

```javascript
chroma.temperature(2000);         // warm/orange (candle light)
chroma.temperature(6500);         // white (daylight)
chroma.temperature(10000);        // cool/blue (northern light)
```

Sources: [docs/index.html:224-256](), [docs/src/index.md:224-256]()

## Color Space Conversion System

Chroma.js implements a comprehensive system for converting between color spaces. All conversions go through the internal RGB representation.

```mermaid
graph TD
    subgraph "Color Space Conversion System"
        RGB((Internal<br>RGB)) --- HSL_conv["hsl2rgb/rgb2hsl"]
        RGB --- LAB_conv["lab2rgb/rgb2lab"]
        RGB --- LCH_conv["lch2rgb/rgb2lch"]
        RGB --- HCL_conv["hcl2rgb/rgb2hcl"]
        RGB --- CMYK_conv["cmyk2rgb/rgb2cmyk"]
        RGB --- OKLAB_conv["oklab2rgb/rgb2oklab"]
        RGB --- OKLCH_conv["oklch2rgb/rgb2oklch"]
        RGB --- TEMP_conv["temp2rgb/rgb2temp"]
        
        LAB_conv --- LCH_conv
        OKLAB_conv --- OKLCH_conv
    end
    
    subgraph "User API"
        Color["Color Object"] --> |".rgb()"| RGB_out["RGB Output"]
        Color --> |".hsl()"| HSL_out["HSL Output"]
        Color --> |".lab()"| LAB_out["LAB Output"]
        Color --> |".lch()"| LCH_out["LCH Output"]
        Color --> |".cmyk()"| CMYK_out["CMYK Output"]
        Color --> |".temperature()"| TEMP_out["Temperature Output"]
        Color --> |".oklab()"| OKLAB_out["OKLAB Output"]
        Color --> |".oklch()"| OKLCH_out["OKLCH Output"]
    end
```

Sources: [dist/chroma.cjs:505-590](), [dist/chroma.cjs:614-650]()

## Color Space Implementation Details

### Conversion Through RGB

All color space conversions in chroma.js go through the internal RGB representation. This means that a conversion from one color space to another follows the path: Source Space → RGB → Target Space.

For example, converting from CIELAB to CMYK follows:
1. Lab → RGB (using `lab2rgb`)
2. RGB → CMYK (using `rgb2cmyk`)

### Key Conversion Functions

| From → To | Function | File Path |
|-----------|----------|-----------|
| RGB → HSL | `rgb2hsl` | [dist/chroma.cjs:323-360]() |
| HSL → RGB | `hsl2rgb` | Internal implementation |
| RGB → Lab | `rgb2lab` | [dist/chroma.cjs:505-523]() |
| Lab → RGB | `lab2rgb` | Multiple steps through XYZ |
| RGB → LCH | `rgb2lch` | [dist/chroma.cjs:633-651]() |
| LCH → RGB | `lch2rgb` | Through Lab using `lab2rgb` |
| RGB → CMYK | `rgb2cmyk` | [dist/chroma.cjs:242-259]() |
| CMYK → RGB | `cmyk2rgb` | [dist/chroma.cjs:222-239]() |
| RGB → OKLAB | `rgb2oklab` | Complex matrix transformations |
| OKLAB → RGB | `oklab2rgb` | Complex matrix transformations |

Sources: [dist/chroma.cjs:222-259](), [dist/chroma.cjs:323-360](), [dist/chroma.cjs:505-523](), [dist/chroma.cjs:633-651]()

### White Point Handling

CIE color spaces (Lab, LCH) use a reference white point. Chroma.js supports multiple standard illuminants:

| Illuminant | Description | Use Case |
|------------|-------------|----------|
| D65 | Average daylight (6500K) | Default, general purpose |
| D50 | Daylight (5000K) | Printing industry |
| D55 | Mid-morning/afternoon daylight (5500K) | Photography |
| E | Equal energy | Theoretical reference |
| A | Incandescent/tungsten (2856K) | Domestic lighting |
| F2 | Cool white fluorescent | Office lighting |
| F7 | D65 simulator fluorescent | Specialized applications |
| F11 | Narrow tri-band fluorescent (4000K) | Specialized applications |

Sources: [dist/chroma.cjs:467-489](), [docs/index.html:140-147](), [docs/src/index.md:140-147]()

## Practical Usage

### Creating Colors in Different Spaces

You can create colors directly in any supported color space:

```javascript
// Create a color in RGB space
const redRGB = chroma(255, 0, 0);

// Create a color in HSL space
const redHSL = chroma.hsl(0, 1, 0.5);

// Create a color in Lab space
const blueishLab = chroma.lab(50, -20, -40);

// Create a color in LCH space
const purpleLCH = chroma.lch(60, 80, 320);

// Create a color in OKLAB space
const tealOKLab = chroma.oklab(0.6, -0.15, -0.10);
```

### Converting Between Spaces

Once you have a color object, you can retrieve its representation in any color space:

```javascript
const color = chroma('hotpink');

// Get representations in different spaces
color.rgb();  // [255, 105, 180]
color.hsl();  // [330, 1, 0.7058823529411765]
color.lab();  // [69.59996459005689, 52.71602146900918, -19.363766969598898]
color.lch();  // [69.59996459005689, 56.218689608211105, 339.83986609648077]
color.cmyk(); // [0, 0.5882352941176471, 0.29411764705882354, 0]
color.gl();   // [1, 0.4117647058823529, 0.7058823529411765, 1]
```

### CSS Output in Different Color Spaces

You can output a color in CSS notation for any supported color space:

```javascript
const color = chroma('teal');

color.css();                  // "rgb(0 128 128)"
color.css('hsl');             // "hsl(180deg 100% 25.1%)"
color.css('lab');             // "lab(50.2% -31.1 -17.8)"
color.css('lch');             // "lch(50.2% 35.8 209.8deg)"
color.css('oklab');           // "oklab(58% -0.1 -0.1)"
color.css('oklch');           // "oklch(58% 0.14 233.7deg)"
```

Sources: [docs/index.html:424-751](), [docs/src/index.md:424-751]()

## Comparing Color Spaces

Different color spaces have different advantages and use cases:

| Color Space | Advantages | Best Uses |
|-------------|------------|-----------|
| RGB | Direct hardware mapping, simple | Digital displays, web colors |
| HSL | Intuitive for humans to think about | User interfaces, color picking |
| Lab | Perceptually uniform, device-independent | Color difference calculations, scientific applications |
| LCH | Perceptually uniform, intuitive (cylindrical) | Design systems, color harmonies |
| OKLAB/OKLCH | More perceptually uniform than Lab/LCH | Modern design systems, gradients |
| CMYK | Represents printing process | Print preparation |

For color interpolation and generating perceptually smooth gradients, perceptual spaces like Lab, LCH, OKLAB, and OKLCH typically produce superior results compared to RGB or HSL.

```javascript
// Compare interpolation in different spaces
chroma.mix('yellow', 'blue', 0.5, 'rgb');  // muddy gray
chroma.mix('yellow', 'blue', 0.5, 'lch');  // vibrant green
```

Sources: [docs/index.html:278-285](), [docs/src/index.md:278-285]()

## Implementation Details

The color space conversions are implemented in the chroma.js source code. Key implementation files include:

- RGB to Lab conversion: [dist/chroma.cjs:505-523]()
- Lab to RGB conversion through XYZ: [dist/chroma.cjs:525-590]()
- RGB to LCH conversion: [dist/chroma.cjs:633-651]()
- White point handling: [dist/chroma.cjs:467-504]()
- OKLAB color space: Added in version 2.4.0 according to [CHANGELOG.md:31]()

Sources: [dist/chroma.cjs:467-590](), [dist/chroma.cjs:633-651](), [CHANGELOG.md:31]()

---

# Page: Color Input and Parsing

# Color Input and Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/io/css/css2rgb.js](src/io/css/css2rgb.js)
- [src/io/hex/hex2rgb.js](src/io/hex/hex2rgb.js)
- [src/io/hex/index.js](src/io/hex/index.js)
- [src/io/num/index.js](src/io/num/index.js)
- [src/utils/valid.js](src/utils/valid.js)
- [test/color.test.js](test/color.test.js)
- [test/io/css2rgb.test.js](test/io/css2rgb.test.js)
- [test/valid.test.js](test/valid.test.js)

</details>



This document details how chroma.js parses and recognizes different color formats. Chroma.js provides a flexible system for accepting colors in various formats and converting them to an internal RGB representation. For information about outputting colors in different formats, see [Color Output and Formatting](#4.3).

## Overview of Color Parsing

Chroma.js can interpret colors specified in numerous formats including hexadecimal codes, CSS color strings, color space objects, and numeric values. The input system is designed to be intuitive and accommodating of common color representations.

```mermaid
graph TD
    A["Color Input"] --> B["Autodetection System"]
    B --> C{"Format Detection"}
    C -->|"Hex"| D1["hex2rgb"]
    C -->|"CSS String"| D2["css2rgb"]
    C -->|"Named Color"| D3["Named Color Parser"]
    C -->|"Numeric"| D4["num2rgb"]
    C -->|"Object (RGB/HSL/etc)"| D5["Object Parser"]
    
    D1 --> E["Internal RGB Representation [r,g,b,a]"]
    D2 --> E
    D3 --> E
    D4 --> E
    D5 --> E
```

Sources: [src/io/hex/hex2rgb.js](), [src/io/css/css2rgb.js](), [src/io/num/index.js]()

## Color Input Detection Flow

When you create a color instance using `chroma()` or `new Color()`, the library follows this process to interpret your input:

```mermaid
flowchart TD
    A["Color Input"] --> B["Input Detection"]
    B --> C{"Input Type?"}
    
    C -->|"String"| D["String Processing"]
    D --> D1{"Format?"}
    D1 -->|"Named Color"| E1["Parse Named Color"]
    D1 -->|"Hex (#RGB)"| E2["Parse Hex"]
    D1 -->|"CSS (rgb, hsl, etc)"| E3["Parse CSS"]
    
    C -->|"Number"| F["Parse as Numeric RGB"]
    
    C -->|"Array"| G["Parse as RGB/RGBA Array"]
    
    C -->|"Object"| H["Color Space Object"]
    H --> H1{"Space?"}
    H1 -->|"rgb"| I1["Parse RGB Object"]
    H1 -->|"hsl"| I2["Parse HSL Object"]
    H1 -->|"lab"| I3["Parse Lab Object"]
    H1 -->|"lch/hcl"| I4["Parse LCH Object"]
    
    E1 --> J["Convert to RGB"]
    E2 --> J
    E3 --> J
    F --> J
    G --> J
    I1 --> J
    I2 --> J
    I3 --> J
    I4 --> J
    
    J --> K["Create Color Instance with RGB Values"]
```

Sources: [src/io/input.js](), [src/io/css/css2rgb.js](), [src/io/hex/hex2rgb.js]()

## Supported Color Formats

Chroma.js supports a wide range of color formats that are automatically detected and parsed:

### 1. Hexadecimal Colors

Hexadecimal colors can be provided with or without the leading `#` and in various lengths:

| Format | Description | Example | Result |
|--------|-------------|---------|--------|
| `#RGB` | 3-digit shorthand | `#F00` | Red |
| `#RGBA` | 4-digit with alpha | `#F00F` | Opaque red |
| `#RRGGBB` | 6-digit standard hex | `#FF0000` | Red |
| `#RRGGBBAA` | 8-digit with alpha | `#FF0000FF` | Opaque red |

The parser handles both 3-digit and 6-digit hex colors, as well as their alpha variants (4 and 8 digits). For 3 and 4-digit formats, each digit is duplicated (e.g., `#F00` becomes `#FF0000`).

Sources: [src/io/hex/hex2rgb.js:4-54]()

### 2. CSS Color Strings

Chroma.js supports both modern CSS color formats and legacy formats:

#### Modern CSS Colors

| Format | Example | Description |
|--------|---------|-------------|
| `rgb(R G B)` | `rgb(255 0 0)` | Red |
| `rgb(R G B / A)` | `rgb(255 0 0 / 0.5)` | Semi-transparent red |
| `hsl(H S L)` | `hsl(0 100% 50%)` | Red |
| `hsl(H S L / A)` | `hsl(0 100% 50% / 0.5)` | Semi-transparent red |
| `lab(L A B)` | `lab(50% -100 0)` | Lab color |
| `lch(L C H)` | `lch(50% 100 0)` | LCH color |
| `oklab(L A B)` | `oklab(0.5 -0.1 0)` | Oklab color |
| `oklch(L C H)` | `oklch(0.5 0.1 0)` | Oklch color |

#### Legacy CSS Colors

| Format | Example | Description |
|--------|---------|-------------|
| `rgb(R,G,B)` | `rgb(255,0,0)` | Red |
| `rgba(R,G,B,A)` | `rgba(255,0,0,0.5)` | Semi-transparent red |
| `hsl(H,S%,L%)` | `hsl(0,100%,50%)` | Red |
| `hsla(H,S%,L%,A)` | `hsla(0,100%,50%,0.5)` | Semi-transparent red |

Sources: [src/io/css/css2rgb.js:10-78](), [src/io/css/css2rgb.js:103-217]()

### 3. Named Colors

Chroma.js supports standard CSS color names:

```javascript
chroma('red')                 // #ff0000
chroma('steelblue')           // #4682b4
chroma('transparent')         // rgba(0,0,0,0)
```

The full list of named colors follows the CSS specification.

Sources: [src/io/css/css2rgb.js:112-116]()

### 4. Numeric Colors

Colors can be specified as numeric values representing RGB:

```javascript
chroma(0xff0000)              // #ff0000
chroma(16711680)              // #ff0000 (same as above)
```

The parser interprets these as RGB integer values where each byte represents a color component.

Sources: [src/io/num/index.js:18-30]()

### 5. Color Space Objects

Colors can be created from objects specifying values in various color spaces:

```javascript
chroma({r: 255, g: 0, b: 0})  // RGB object
chroma({h: 0, s: 1, l: 0.5})  // HSL object
chroma({l: 50, a: -100, b: 0}) // LAB object
chroma({l: 50, c: 100, h: 0})  // LCH object
```

Sources: [test/color.test.js:35-47]()

## Parsing Implementation Details

### Hexadecimal Parsing

Hexadecimal colors are parsed using regular expressions to validate the format and then converted to RGB values:

```javascript
// For 6-digit hex like #FF0000
const u = parseInt(hex, 16);
const r = u >> 16;
const g = (u >> 8) & 0xff;
const b = u & 0xff;
```

For hex colors with alpha (8-digit), the alpha component is also extracted:

```javascript
// For 8-digit hex like #FF0000FF
const a = Math.round(((u & 0xff) / 0xff) * 100) / 100;
```

Sources: [src/io/hex/hex2rgb.js:15-46]()

### CSS Color String Parsing

CSS color strings are parsed using regular expressions to match different formats. The library uses these patterns to extract components for each color space:

```mermaid
graph TD
    A["CSS String"] --> B["css2rgb Function"]
    B --> C{"Format Detection"}
    
    C -->|"rgb/rgba"| D1["Parse RGB Components"]
    C -->|"hsl/hsla"| D2["Parse HSL Components"]
    C -->|"lab"| D3["Parse Lab Components"]
    C -->|"lch"| D4["Parse LCH Components"]
    C -->|"oklab"| D5["Parse OKLab Components"]
    C -->|"oklch"| D6["Parse OKLCH Components"]
    
    D2 --> E2["Convert HSL to RGB (hsl2rgb)"]
    D3 --> E3["Convert Lab to RGB (lab2rgb)"]
    D4 --> E4["Convert LCH to RGB (lch2rgb)"]
    D5 --> E5["Convert OKLab to RGB (oklab2rgb)"]
    D6 --> E6["Convert OKLCH to RGB (oklch2rgb)"]
    
    D1 --> F["Return RGB Array [r,g,b,a]"]
    E2 --> F
    E3 --> F
    E4 --> F
    E5 --> F
    E6 --> F
```

Sources: [src/io/css/css2rgb.js:120-217]()

For CSS color expressions, the parser handles both percentage values and absolute values, correctly normalizing them to the appropriate ranges:

```javascript
// Convert percentage to absolute value
const percentToAbsolute = (pct, min = 0, max = 100, signed = false) => {
    if (typeof pct === 'string' && pct.endsWith('%')) {
        pct = parseFloat(pct.substring(0, pct.length - 1)) / 100;
        if (signed) {
            // signed percentages are in the range -100% to 100%
            pct = min + (pct + 1) * 0.5 * (max - min);
        } else {
            pct = min + pct * (max - min);
        }
    }
    return +pct;
};
```

Sources: [src/io/css/css2rgb.js:86-97]()

## Color Validation

Chroma.js provides a `valid()` function to check if a string or other input can be interpreted as a valid color:

```javascript
chroma.valid('red')           // true
chroma.valid('#F00')          // true
chroma.valid('rgb(255,0,0)')  // true
chroma.valid('bread')         // false
```

This works by attempting to create a Color instance and catching any errors.

Sources: [src/utils/valid.js:3-11](), [test/valid.test.js:6-16]()

## Autodetection System

The autodetection system is implemented as a series of test functions with priorities. Each test checks whether the provided input matches a specific format, and the first matching test determines how the input will be parsed:

```mermaid
graph TD
    A["Color Input"] --> B["Autodetection System"]
    B --> C{"Run Tests in Priority Order"}
    
    C --> D1{"Hex Test (p:4)"}
    D1 -->|"Match"| E1["Parse as Hex"]
    D1 -->|"No Match"| D2{"CSS Test (p:1)"}
    
    D2 -->|"Match"| E2["Parse as CSS"]
    D2 -->|"No Match"| D3{"Named Color Test (p:2)"}
    
    D3 -->|"Match"| E3["Parse as Named Color"]
    D3 -->|"No Match"| D4{"Numeric Test (p:5)"}
    
    D4 -->|"Match"| E4["Parse as Numeric"]
    D4 -->|"No Match"| D5{"RGB Array Test (p:3)"}
    
    E1 --> F["Return RGB Values"]
    E2 --> F
    E3 --> F
    E4 --> F
    D5 --> F
```

The priority (`p` value) determines the order in which tests are run, with lower numbers being checked first.

Sources: [src/io/hex/index.js:16-27](), [src/io/num/index.js:18-30]()

## Examples of Color Input Parsing

Here are some examples demonstrating how chroma.js interprets different color inputs:

```javascript
// Hex colors
chroma('#ff9900')             // RGB: [255, 153, 0, 1]
chroma('#f90')                // RGB: [255, 153, 0, 1]
chroma('ff9900')              // RGB: [255, 153, 0, 1]
chroma('#ff990080')           // RGB: [255, 153, 0, 0.5]

// CSS colors
chroma('rgb(255, 153, 0)')    // RGB: [255, 153, 0, 1]
chroma('rgb(255 153 0)')      // RGB: [255, 153, 0, 1]
chroma('rgb(100%, 60%, 0%)') // RGB: [255, 153, 0, 1]
chroma('rgba(255, 153, 0, 0.5)') // RGB: [255, 153, 0, 0.5]
chroma('hsl(36, 100%, 50%)') // RGB: [255, 153, 0, 1]
chroma('hsla(36, 100%, 50%, 0.5)') // RGB: [255, 153, 0, 0.5]
chroma('lab(70% 20 58)')     // Converted to RGB
chroma('lch(70% 62 71)')     // Converted to RGB

// Named colors
chroma('orange')             // RGB: [255, 165, 0, 1]

// Numeric
chroma(0xff9900)             // RGB: [255, 153, 0, 1]

// Objects
chroma({l: 70, c: 62, h: 71})  // LCH color
```

Sources: [test/io/css2rgb.test.js:7-49](), [test/color.test.js:35-47]()

## Summary

Chroma.js offers a robust and flexible system for parsing colors in various formats. The library intelligently determines the format of the input and converts it to an internal RGB representation for consistent handling throughout the library. This design makes it easy to work with colors regardless of how they are specified, allowing for intuitive and user-friendly color manipulation.

---

# Page: Color Output and Formatting

# Color Output and Formatting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [index.js](index.js)
- [src/Color.js](src/Color.js)
- [src/chroma.js](src/chroma.js)
- [src/io/css/hsl2css.js](src/io/css/hsl2css.js)
- [src/io/css/lab2css.js](src/io/css/lab2css.js)
- [src/io/css/lch2css.js](src/io/css/lch2css.js)
- [src/io/css/oklab2css.js](src/io/css/oklab2css.js)
- [src/io/css/oklch2css.js](src/io/css/oklch2css.js)
- [src/io/hex/hex2rgb.js](src/io/hex/hex2rgb.js)
- [src/io/hex/index.js](src/io/hex/index.js)
- [src/io/input.js](src/io/input.js)
- [src/io/lab/lab2rgb.js](src/io/lab/lab2rgb.js)
- [src/io/lab/rgb2lab.js](src/io/lab/rgb2lab.js)
- [src/io/oklab/rgb2oklab.js](src/io/oklab/rgb2oklab.js)
- [test/color.test.js](test/color.test.js)
- [test/io/rgb2css.test.js](test/io/rgb2css.test.js)
- [test/manipulate.test.js](test/manipulate.test.js)

</details>



This page documents how chroma.js outputs colors in different formats, including hexadecimal strings, CSS color strings, and numeric color values. Once you have a color object in chroma.js, these methods allow you to express that color in any supported format. For information about how to create color objects, see [Color Input and Parsing](#4.2).

## Core Concepts

In chroma.js, all colors are internally represented as RGB values in the `_rgb` property of the `Color` class. The library provides multiple methods to convert this internal representation to various output formats.

```mermaid
graph TD
    A["Color Object"] -->|"_rgb internal representation"| B["Output Methods"]
    
    B --> C1["hex()"]
    B --> C2["css()"]
    B --> C3["rgb()"]
    B --> C4["hsl()"]
    B --> C5["lab()"]
    B --> C6["lch()"]
    B --> C7["oklab()"]
    B --> C8["oklch()"]
    
    C1 --> D1["Hexadecimal String"]
    C2 --> D2["CSS Color String"]
    C3 --> D3["RGB Array/Object"]
    C4 --> D4["HSL Array/Object"]
    C5 --> D5["LAB Array/Object"]
    C6 --> D6["LCH Array/Object"]
    C7 --> D7["OKLAB Array/Object"]
    C8 --> D8["OKLCH Array/Object"]
```

Sources: [src/Color.js:1-49](), [src/io/hex/index.js:1-30]()

## Hexadecimal Output

The `hex()` method converts a color to a hexadecimal string representation. It's also the default string representation when a Color object is converted to a string.

```javascript
const red = chroma('red');
red.hex();        // "#ff0000"
red.toString();   // "#ff0000"

// With alpha transparency
const transparentRed = chroma('red').alpha(0.5);
transparentRed.hex();        // "#ff0000"
transparentRed.hex('rgba');  // "#ff00007f"
```

The `hex()` method accepts an optional parameter to specify the format:

| Mode | Description | Example |
|------|-------------|---------|
| `'rgb'` (default) | 6-digit hex code | `#ff0000` |
| `'rgba'` | 8-digit hex code with alpha | `#ff00007f` |

Sources: [src/Color.js:44-47](), [src/io/hex/index.js:8-10](), [src/io/hex/rgb2hex.js:1-56]()

## CSS String Output

Chroma.js supports outputting colors as modern CSS color strings in various formats using the `css()` method.

```mermaid
graph LR
    A["Color._rgb"] --> B["css() Method"]
    B --> C1["rgb2css()"]
    
    C1 --> D1["RGB CSS"]
    C1 --> D2["HSL CSS"]
    C1 --> D3["LAB CSS"]
    C1 --> D4["LCH CSS"]
    C1 --> D5["OKLAB CSS"]
    C1 --> D6["OKLCH CSS"]
    
    D1 --> E1["rgb(255 0 0)"]
    D2 --> E2["hsl(0deg 100% 50%)"]
    D3 --> E3["lab(54.29% 80.81 69.89)"]
    D4 --> E4["lch(54.29% 106.84 40.85deg)"]
    D5 --> E5["oklab(63.23% 0.22 0.12)"]
    D6 --> E6["oklch(63.23% 0.25 28.3deg)"]
```

### CSS Format Examples

```javascript
const red = chroma('red');
red.css();                // "rgb(255 0 0)"
red.css('hsl');           // "hsl(0deg 100% 50%)"
red.css('lab');           // "lab(54.29% 80.81 69.89)"
red.css('lch');           // "lch(54.29% 106.84 40.85deg)"
red.css('oklab');         // "oklab(63.23% 0.22 0.12)"
red.css('oklch');         // "oklch(63.23% 0.25 28.3deg)"

// With alpha transparency
const transparentRed = chroma('red').alpha(0.5);
transparentRed.css();     // "rgb(255 0 0 / 0.5)"
transparentRed.css('hsl'); // "hsl(0deg 100% 50% / 0.5)"
```

Sources: [test/io/rgb2css.test.js:1-99](), [src/io/css/hsl2css.js:1-27](), [src/io/css/lab2css.js:1-25](), [src/io/css/lch2css.js:1-25](), [src/io/css/oklab2css.js:1-17](), [src/io/css/oklch2css.js:1-17]()

### Modern CSS Color Notation

Chroma.js uses modern CSS color notation (CSS Color Module Level 4):

- Space-separated values: `rgb(255 0 0)` instead of `rgb(255, 0, 0)`
- Alpha values with forward slash: `rgb(255 0 0 / 0.5)` instead of `rgba(255, 0, 0, 0.5)`
- Angular units for hue values: `hsl(0deg 100% 50%)` with `deg` for degrees
- Special handling for achromatic colors: `lch(50.43% 0 none)` when hue is undefined

Sources: [test/io/rgb2css.test.js:4-72](), [src/io/css/lch2css.js:10-22](), [src/io/css/oklch2css.js:3-14]()

## Numeric Color Values

In addition to string outputs, chroma.js provides methods to get color component values as arrays or objects:

### RGB Values

```javascript
const red = chroma('red');
red.rgb();        // [255, 0, 0]
red.rgba();       // [255, 0, 0, 1]
```

### HSL Values

```javascript
const red = chroma('red');
red.hsl();        // [0, 1, 0.5]
```

### LAB Values

```javascript
const red = chroma('red');
red.lab();        // [54.29, 80.81, 69.89]
```

### LCH Values

```javascript
const red = chroma('red');
red.lch();        // [54.29, 106.84, 40.85]
```

### OKLAB and OKLCH Values

```javascript
const red = chroma('red');
red.oklab();      // [0.6323, 0.22, 0.12]
red.oklch();      // [0.6323, 0.25, 28.3]
```

Sources: [src/io/rgb/index.js](), [src/io/hsl/index.js](), [src/io/lab/index.js](), [src/io/lch/index.js](), [src/io/oklab/index.js](), [src/io/oklch/index.js]()

## Formatting and Rounding

Chroma.js applies specific formatting rules to ensure consistent and readable output:

- RGB values are output as integers (0-255)
- LAB and LCH lightness values are formatted as percentages (0-100%)
- Hue angles include the "deg" unit in CSS strings
- Achromatic colors (with no hue) show "none" for the hue value in LCH and OKLCH
- Values are appropriately rounded:
  - Percentages typically to 2 decimal places
  - Angular values to 2 decimal places
  - Color coordinates to 2 or 3 decimal places

Sources: [src/io/css/lch2css.js:11-15](), [src/io/css/oklab2css.js:4-12](), [src/io/css/oklch2css.js:4-12](), [src/utils/index.js]()

## Alpha Transparency Handling

All output methods in chroma.js handle alpha transparency:

- Hex output: 8-digit hex code with `hex('rgba')` (e.g., `#ff00007f`)
- CSS strings: Alpha channel with slash notation (e.g., `rgb(255 0 0 / 0.5)`)
- Array values: Alpha as the fourth element (e.g., `[255, 0, 0, 0.5]`)

When alpha is 1 (fully opaque), it's omitted from CSS strings to keep the output concise.

Sources: [src/io/hex/rgb2hex.js:22-47](), [src/io/css/lch2css.js:16-20](), [test/io/rgb2css.test.js:7-8]()

## Implementation Details

The color output system consists of several interdependent components:

```mermaid
graph TD
    A["Color Object"] -->|"_rgb property"| B["Format-specific Methods"]
    B --> C1["Converter Functions"]
    C1 --> D["Formatted Output"]
    
    E["Color.prototype.toString()"] -->|"Defaults to"| F["Color.prototype.hex()"]
    
    G["Utility Functions"] --> C1
    G --> H1["unpack()"]
    G --> H2["rnd2() / rnd3()"]
    G --> H3["clip_rgb()"]
```

1. **Color Class**: The central class holding the internal `_rgb` representation
2. **Converter Functions**: Each output format has a dedicated converter (e.g., `rgb2hex`, `rgb2css`)
3. **Format-specific Methods**: Added to the Color class prototype (e.g., `hex()`, `css()`)
4. **Utility Functions**: Help with formatting, rounding, and array manipulation

Sources: [src/Color.js:1-49](), [src/io/hex/index.js:8-15](), [src/io/css/lch2css.js:1-25](), [src/io/css/lab2css.js:1-25](), [src/io/css/hsl2css.js:1-27](), [src/io/css/oklab2css.js:1-17](), [src/io/css/oklch2css.js:1-17]()

## Usage Examples

### Converting Between Formats

```javascript
// Create a color and output in different formats
const color = chroma('#ff5500');
color.hex();                // "#ff5500"
color.css();                // "rgb(255 85 0)"
color.css('hsl');           // "hsl(22deg 100% 50%)"
color.rgb();                // [255, 85, 0]
color.hsl();                // [22, 1, 0.5]

// Working with transparency
const transparentColor = chroma('#ff5500').alpha(0.5);
transparentColor.hex('rgba');  // "#ff55007f"  
transparentColor.css();        // "rgb(255 85 0 / 0.5)"
transparentColor.rgba();       // [255, 85, 0, 0.5]
```

### Output After Color Manipulation

```javascript
// Manipulate a color and then output
const color = chroma('red');
color.darken().hex();        // "#c20000"
color.saturate().css('hsl'); // "hsl(0deg 100% 50%)"
color.set('hsl.h', 240).css(); // "rgb(0 0 255)" (blue)
```

Sources: [test/manipulate.test.js:1-78](), [test/color.test.js:1-48]()

## See Also
- [Color Input and Parsing](#4.2) for creating color objects from different inputs
- [Color Spaces](#4.1) for details on the color spaces supported by chroma.js
- [Color Manipulation](#4.4) for methods to modify colors before output

---

# Page: Color Manipulation

# Color Manipulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [docs/index.html](docs/index.html)
- [docs/src/index.md](docs/src/index.md)
- [index.js](index.js)
- [src/Color.js](src/Color.js)
- [src/chroma.js](src/chroma.js)
- [src/io/input.js](src/io/input.js)
- [src/io/lch/hcl2rgb.js](src/io/lch/hcl2rgb.js)
- [src/io/lch/index.js](src/io/lch/index.js)
- [src/io/temp/index.js](src/io/temp/index.js)
- [src/utils/index.js](src/utils/index.js)
- [test/manipulate.test.js](test/manipulate.test.js)
- [test/mix.test.js](test/mix.test.js)

</details>



This page documents the color manipulation capabilities in chroma.js, which allow you to modify existing colors through operations like darkening, brightening, saturating, and mixing. For color creation and parsing, see [Color Input and Parsing](#4.2). For color output functionality, see [Color Output and Formatting](#4.3). For color interpolation and scales, see [Color Scales and Interpolation](#4.5).

## Overview

The color manipulation system in chroma.js provides a set of chainable methods that transform colors in various ways. These methods operate on chroma color instances and return new color instances, allowing for fluent chaining of operations.

```mermaid
graph TD
    subgraph "Color Manipulation System"
        C["chroma('color')"] --> |"creates"| CI["Color Instance"]
        
        CI --> |"methods"| LM["Lightness Methods"]
        CI --> |"methods"| SM["Saturation Methods"]
        CI --> |"methods"| MM["Mixing Methods"]
        CI --> |"methods"| CM["Channel Methods"]
        CI --> |"methods"| OM["Other Methods"]
        
        LM --> D["darken()"]
        LM --> B["brighten()"]
        
        SM --> S["saturate()"]
        SM --> DS["desaturate()"]
        
        MM --> M["mix()"]
        MM --> SH["shade()"]
        MM --> T["tint()"]
        
        CM --> G["get()"]
        CM --> ST["set()"]
        
        OM --> A["alpha()"]
        OM --> L["luminance()"]
        
        D & B & S & DS & M & SH & T & ST & A & L --> |"returns"| NCI["New Color Instance"]
    end
```

Sources: [index.js:8-18](), [docs/index.html:326-381]()

## Core Color Manipulation Methods

Color manipulation methods in chroma.js are attached to color instances and return new color instances. Most manipulation methods work by converting to perceptual color spaces (like LCH) for more natural transformations, then converting back to RGB.

### Lightness Methods

These methods adjust the lightness (or darkness) of a color:

| Method | Description | Default Value | Effect |
|--------|-------------|---------------|--------|
| `darken([value])` | Makes a color darker | 1 | Decreases lightness in LCH space |
| `brighten([value])` | Makes a color brighter | 1 | Increases lightness in LCH space |

Higher values intensify the effect. For example:

```javascript
chroma('hotpink').darken().hex()      // #c20078
chroma('hotpink').darken(2).hex()     // #890054
chroma('hotpink').brighten().hex()    // #ff9ce6
```

Sources: [docs/index.html:333-346](), [src/ops/darken.js]()

### Saturation Methods

These methods adjust the color saturation (colorfulness):

| Method | Description | Default Value | Effect |
|--------|-------------|---------------|--------|
| `saturate([value])` | Increases color saturation | 1 | Increases chromaticity in LCH space |
| `desaturate([value])` | Decreases color saturation | 1 | Decreases chromaticity in LCH space |

For example:

```javascript
chroma('slategray').saturate().hex()       // #4e69c2
chroma('hotpink').desaturate(2).hex()      // #db5136
```

Sources: [docs/index.html:347-360](), [src/ops/saturate.js]()

### Mixing Methods

These methods create mixtures between the original color and other colors:

| Method | Description | Default Parameters | Effect |
|--------|-------------|-------------------|--------|
| `mix(color, [ratio], [mode])` | Mixes with another color | ratio=0.5, mode='lrgb' | Interpolates between colors |
| `shade([ratio], [mode])` | Mixes with black | ratio=0.5, mode='lrgb' | Creates a darker shade |
| `tint([ratio], [mode])` | Mixes with white | ratio=0.5, mode='lrgb' | Creates a lighter tint |

The `ratio` parameter controls the mixing proportion (0-1), and `mode` determines the color space used for interpolation.

For example:

```javascript
chroma('hotpink').mix('blue', 0.5).hex()   // #d60088
chroma('red').shade(0.5).hex()             // #b40000
chroma('red').tint(0.5).hex()              // #ffb4b4
```

Sources: [docs/index.html:361-381](), [CHANGELOG.md:23-25](), [test/manipulate.test.js:49-77]()

```mermaid
graph LR
    subgraph "Mixing Operations"
        C["Original Color"] 
        
        C -->|"mix(blue, 0.5)"| M["50% Original + 50% Blue"]
        C -->|"shade(0.5)"| S["50% Original + 50% Black"]
        C -->|"tint(0.5)"| T["50% Original + 50% White"]
        
        subgraph "Interpolation Modes"
            IM1["rgb"] 
            IM2["lrgb"]
            IM3["lab"]
            IM4["hsl"]
            IM5["lch"]
        end
        
        M & S & T -.->|"can use different modes"| IM1 & IM2 & IM3 & IM4 & IM5
    end
```

Sources: [docs/index.html:206-217](), [docs/index.html:361-381]()

### Channel Manipulation

These methods get or set specific channels in different color spaces:

| Method | Description | Example |
|--------|-------------|---------|
| `get(channel)` | Gets the value of a specific channel | `color.get('hsl.l')` |
| `set(channel, value)` | Sets the value of a specific channel | `color.set('lch.c', 30)` |

Channel specifications follow the format `'colorspace.channel'` (e.g., 'rgb.r', 'hsl.h', 'lab.l', 'lch.c', etc.).

Relative changes are also possible with the syntax `'*factor'`:

```javascript
chroma('orangered').set('lab.l', '*0.5')    // Half the lab lightness
chroma('darkseagreen').set('lch.c', '*2')   // Double the lch chromaticity
```

Sources: [docs/index.html:382-402]()

### Other Manipulation Methods

| Method | Description | Usage |
|--------|-------------|-------|
| `alpha([value])` | Gets or sets the alpha (opacity) | `color.alpha(0.5)` |
| `luminance([value], [mode])` | Gets or sets the relative brightness | `color.luminance(0.5, 'lab')` |
| `clipped()` | Checks if color has been clipped to RGB gamut | `color.clipped()` |

The `luminance()` method is particularly powerful as it can both get the relative luminance (0-1 scale) or set it by interpolating with black or white:

```javascript
chroma('hotpink').luminance()             // ~0.34
chroma('hotpink').luminance(0.5)          // Adjust to 0.5 luminance
```

Sources: [docs/index.html:403-423](), [docs/index.html:326-332](), [docs/index.html:520-530]()

## Implementation Details

Color manipulation operations in chroma.js typically follow this workflow:

```mermaid
flowchart LR
    subgraph "Color Manipulation Process"
        A["Original RGB Color"] --> B["Convert to Target Color Space"]
        B --> C["Modify Values in Target Space"]
        C --> D["Convert Back to RGB"]
        D --> E["Clip to RGB Gamut"]
        E --> F["Return New Color"]
    end
```

Sources: [src/Color.js:4-48](), [src/io/lch/index.js:1-36](), [src/utils/index.js:1-27]()

### Color Space Considerations

Different manipulation methods operate in different color spaces for optimal perceptual results:

| Operation | Typical Color Space | Benefit |
|-----------|---------------------|---------|
| darken/brighten | LCH | Perceptually uniform lightness changes |
| saturate/desaturate | LCH | Controls chroma component directly |
| mix/shade/tint | Specified by mode (default: LRGB) | Flexible for different visual effects |
| luminance adjustment | RGB or specified mode | WCAG-compliant luminance control |

For example, when using `darken()` or `brighten()`, the system internally works with LCH color space because its L component (lightness) corresponds well to human perception of brightness.

Sources: [docs/index.html:333-346](), [docs/index.html:347-360](), [docs/index.html:403-423]()

### Integration with Other Systems

Color manipulation methods integrate with the rest of chroma.js as follows:

```mermaid
graph TD
    subgraph "Chroma.js Systems"
        I["Color Input"] -->|"creates"| C["Color Object"]
        C -->|"applies"| M["Color Manipulation"]
        M -->|"produces"| NC["New Color Object"]
        NC -->|"uses"| O["Color Output"]
        NC -->|"used in"| S["Color Scales"]
        
        subgraph "Color Manipulation Methods"
            M1["darken/brighten"]
            M2["saturate/desaturate"]
            M3["mix/shade/tint"]
            M4["get/set"]
            M5["alpha/luminance"]
        end
        
        M --- M1 & M2 & M3 & M4 & M5
    end
```

Sources: [index.js:1-123](), [src/Color.js:4-48]()

## Common Usage Patterns

### Method Chaining

Color manipulation methods can be chained together for complex transformations:

```javascript
chroma('pink')
  .darken()
  .saturate(2)
  .alpha(0.7)
  .hex()  // "#e30081b3"
```

### Advanced Channel Manipulation

Complex color adjustments can be achieved with `get()` and `set()`:

```javascript
// Converting a color to grayscale while preserving luminance
const color = chroma('hotpink');
const lum = color.luminance();
color.set('lch.c', 0).luminance(lum);
```

### Complementary Colors

Creating complementary colors using hue rotation:

```javascript
// Rotate hue by 180 degrees to get complementary color
const color = chroma('hotpink');
const complement = color.set('hsl.h', (color.get('hsl.h') + 180) % 360);
```

Sources: [docs/index.html:19-23](), [docs/index.html:382-402](), [docs/index.html:560-573]()

## Performance Considerations

- Color manipulations trigger conversions between color spaces, which may impact performance in high-frequency operations.
- For best performance when applying multiple manipulations to the same color:
  - Chain operations to avoid creating unnecessary intermediate color objects
  - Consider using `set()` with multiple changes in the same color space rather than separate method calls that switch between color spaces
  - When working with many colors, consider pre-computing manipulations and using color scales

Sources: [src/Color.js:4-48](), [src/io/lch/index.js:1-36]()

---

# Page: Color Scales and Interpolation

# Color Scales and Interpolation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [docs/index.html](docs/index.html)
- [docs/src/index.md](docs/src/index.md)
- [src/generator/bezier.js](src/generator/bezier.js)
- [src/generator/cubehelix.js](src/generator/cubehelix.js)
- [src/io/num/index.js](src/io/num/index.js)
- [src/utils/scales.js](src/utils/scales.js)

</details>



This document explains the color scale generation and interpolation systems in chroma.js. Color scales map numeric values to colors, allowing for smooth transitions between colors and generating palettes for data visualization.

For information on manipulating individual colors, see [Color Manipulation](#4.4). For details on color spaces that underlie interpolation, see [Color Spaces](#4.1).

## Core Concepts

```mermaid
graph TD
    subgraph "Color Scale System"
        Create["Scale Creation"] --> ScaleObj["Scale Object"]
        ScaleObj --> |"function(value)"| OutputColor["Output Color"]
        
        ScaleObj --> Config["Configuration Methods"]
        Config --> Domain["domain()"]
        Config --> Mode["mode()"]
        Config --> Classes["classes()"]
        Config --> Gamma["gamma()"]
        Config --> CL["correctLightness()"]
        Config --> Padding["padding()"]
        Config --> Cache["cache()"]
        Config --> Colors["colors()"]
    end
```

Sources: [docs/index.html:531-611]()

A color scale in chroma.js is a function that maps numeric values to colors. When you create a scale, you get a function that you can call with a numeric value to retrieve a color. The scale function also has a set of methods for customization.

## Creating Color Scales

The primary function for creating scales is `chroma.scale()`:

```mermaid
graph LR
    subgraph "Scale Creation Methods"
        Default["chroma.scale()"] --> |"Default"| WB["White to Black"]
        TwoColors["chroma.scale(['yellow', 'blue'])"] --> |"Custom"| TwoColorScale["Yellow to Blue"]
        MultiColor["chroma.scale(['yellow', 'red', 'black'])"] --> |"Multiple"| MultiColorScale["3+ Colors"]
        Named["chroma.scale('OrRd')"] --> |"ColorBrewer"| NamedScale["Named Palette"]
    end
```

Sources: [docs/index.html:532-543](), [docs/index.html:286-327]()

### Basic Usage

```javascript
// Default scale (white to black)
const scale = chroma.scale();
scale(0);   // white
scale(0.5); // gray
scale(1);   // black

// Custom colors
const customScale = chroma.scale(['yellow', '#008ae5']);

// Multiple color points
const multiScale = chroma.scale(['yellow', 'red', 'black']);

// Using ColorBrewer palette
const brewerScale = chroma.scale('OrRd');
```

### ColorBrewer Palettes

Chroma.js includes the ColorBrewer palettes accessible via `chroma.brewer`:

```javascript
// See all available palettes
Object.keys(chroma.brewer);
// ['OrRd', 'PuBu', 'BuPu', 'Oranges', 'BuGn', ...]
```

## Color Interpolation

Interpolation calculates intermediate colors between defined color points. Chroma.js supports multiple interpolation methods through different color spaces.

```mermaid
graph TD
    subgraph "Interpolation System"
        Colors["Input Colors"] --> |"Convert to target space"| ColorSpace["Target Color Space"]
        ColorSpace --> |"Channel-wise interpolation"| Interpolated["Interpolated Values"]
        Interpolated --> |"Convert back to RGB"| Output["Output Color"]
        
        Mode["scale.mode()"] --> ColorSpace
        Mode --> RGB["'rgb'"]
        Mode --> LRGB["'lrgb'"]
        Mode --> HSL["'hsl'"]
        Mode --> LAB["'lab'"]
        Mode --> LCH["'lch'"]
        Mode --> OKLAB["'oklab'"]
        Mode --> OKLCH["'oklch'"]
    end
```

Sources: [docs/index.html:557-576]()

### Interpolation Modes

The `mode()` method specifies which color space is used for interpolation:

```javascript
// Default RGB interpolation
chroma.scale(['yellow', 'navy']);

// Lab interpolation (often gives better results)
chroma.scale(['yellow', 'navy']).mode('lab');

// Other modes
chroma.scale(['yellow', 'navy']).mode('hsl');
chroma.scale(['yellow', 'navy']).mode('lch');
chroma.scale(['#f00', '#0f0']).mode('lrgb');
```

Each mode produces visually different results:

- **rgb**: Standard RGB interpolation, can produce muddy colors
- **lrgb**: Linear RGB, better preserves brightness
- **lab**: Perceptually uniform, often gives visually pleasing results
- **lch**: Similar to Lab but with polar coordinates
- **hsl**: Interpolates in hue, saturation, lightness - more vibrant
- **oklab/oklch**: Modern perceptually uniform spaces (added in v2.4.0)

## Special Scale Generators

### Bezier Interpolation

The `chroma.bezier()` function creates a smooth curve through color space:

```mermaid
graph LR
    subgraph "Bezier Interpolation"
        Colors["Color Array"] --> |"Convert to Lab"| Lab["Lab Colors"]
        Lab --> Bezier["Bezier Curve in Lab"]
        Bezier --> |"t=0"| Start["First Color"]
        Bezier --> |"t=0.5"| Middle["Middle (Curved Path)"]
        Bezier --> |"t=1"| End["Last Color"]
        Bezier --> |".scale()"| Scale["Color Scale"]
    end
```

Sources: [src/generator/bezier.js:23-86]()

```javascript
// Create a bezier interpolator
const bezier = chroma.bezier(['white', 'red', 'black']);

// Use directly
bezier(0.5); // Color at midpoint of curve

// Create a scale
const bezierScale = bezier.scale();
```

The bezier implementation in [src/generator/bezier.js:23-80]() uses different formulas based on the number of input colors:
- 2 colors: Linear interpolation
- 3 colors: Quadratic bezier
- 4 colors: Cubic bezier
- 5+ colors: General bezier formula with binomial coefficients

### Cubehelix Interpolation

The `chroma.cubehelix()` function creates spiral paths through the RGB color cube:

```mermaid
graph TD
    subgraph "Cubehelix Parameters"
        Cubehelix["chroma.cubehelix()"] --> Start["start(): Hue angle (default: 300)"]
        Cubehelix --> Rotations["rotations(): # of rotations (default: -1.5)"]
        Cubehelix --> Hue["hue(): Intensity (default: 1)"]
        Cubehelix --> Gamma["gamma(): Gamma correction (default: 1)"]
        Cubehelix --> Lightness["lightness(): Range (default: [0,1])"]
        Cubehelix --> |".scale()"| Scale["Color Scale"]
    end
```

Sources: [src/generator/cubehelix.js:8-87]()

```javascript
// Create a cubehelix scale
const cubehelix = chroma.cubehelix()
    .start(300)
    .rotations(-1.5)
    .gamma(1)
    .lightness([0.3, 0.8]);

// Create a scale
const cubehelixScale = cubehelix.scale();
```

## Customizing Scales

### Domain Mapping

The `domain()` method controls how input values map to positions in the color scale:

```mermaid
graph LR
    subgraph "Domain Mapping Examples"
        Default["Default [0,1]"] --> DefaultMap["Full Color Range"]
        Custom["Custom [0,100]"] --> CustomMap["Full Color Range"]
        
        Input["Input Value"] --> |"domain transformation"| Normalized["Normalized Position (0-1)"]
        Normalized --> |"color interpolation"| Color["Output Color"]
    end
```

Sources: [docs/index.html:544-556]()

```javascript
// Default domain is [0,1]
const scale = chroma.scale(['yellow', '#008ae5']);

// Set domain to [0,100]
const customDomain = chroma.scale(['yellow', '#008ae5']).domain([0,100]);

// Custom positions for colors
const customPositions = chroma.scale(['yellow', 'lightgreen', '#008ae5'])
    .domain([0, 0.25, 1]);
```

### Classes for Discrete Scales

The `classes()` method creates discrete color scales:

```mermaid
graph TD
    subgraph "Discrete vs. Continuous"
        Continuous["Continuous Scale"] --> |"Infinite colors"| ContinuousOutput["Smooth gradient"]
        Discrete["scale.classes(5)"] --> |"5 colors only"| DiscreteOutput["5 distinct colors"]
    end
```

Sources: [docs/index.html:612-623]()

```javascript
// Create a discrete scale with 5 classes
const discreteScale = chroma.scale('OrRd').classes(5);

// Custom class boundaries
const customClasses = chroma.scale('OrRd').classes([0, 0.3, 0.55, 0.85, 1]);
```

### Correcting Lightness

The `correctLightness()` method ensures perceptually uniform lightness progression:

```mermaid
graph TD
    subgraph "Lightness Correction"
        Original["Original Scale"] --> |"non-uniform lightness"| OriginalOutput["Original Output"]
        Corrected["scale.correctLightness()"] --> |"uniform lightness steps"| CorrectedOutput["Corrected Output"]
    end
```

Sources: [docs/index.html:579-587]()

```javascript
// Without correction
const uncorrected = chroma.scale(['black', 'red', 'yellow', 'white']);

// With correction
const corrected = chroma.scale(['black', 'red', 'yellow', 'white'])
    .correctLightness();
```

This is particularly useful for multi-hue color scales where simple gamma correction is insufficient.

### Other Scale Customizations

- **gamma()**: Adjusts the midpoint of the scale (default: 1)
  ```javascript
  scale.gamma(0.5); // Shift midpoint toward start
  scale.gamma(2);   // Shift midpoint toward end
  ```

- **padding()**: Reduces the color range by cutting off portions
  ```javascript
  scale.padding(0.15);       // Same padding both sides
  scale.padding([0.2, 0]);   // Different padding each side
  ```

- **cache()**: Toggles caching of computed values (default: true)
  ```javascript
  scale.cache(false);  // Disable caching
  ```

## Extracting Colors from Scales

The `colors()` method extracts discrete colors from a scale:

```mermaid
graph LR
    subgraph "Color Extraction"
        Scale["Color Scale"] --> |"colors(5)"| FiveColors["5 Equidistant Colors"]
        Scale --> |"colors(5, null)"| ChromaObjects["5 Chroma Objects"]
    end
```

Sources: [docs/index.html:605-611]()

```javascript
// Get 5 colors as hex strings
const hexColors = chroma.scale('OrRd').colors(5);

// Get 5 colors as chroma objects
const chromaColors = chroma.scale('OrRd').colors(5, null);
```

## Implementation Details

### Scale Function Architecture

The scale function in chroma.js is both a callable function and an object with methods:

```mermaid
graph TD
    subgraph "Scale Function Architecture"
        Create["chroma.scale()"] --> |"returns"| ScaleFunction["Scale Function f(value)"]
        ScaleFunction --> |"call with number"| Output["Color at position"]
        ScaleFunction --> |"methods"| Methods["Configuration Methods"]
        
        Methods --> Domain["domain()"]
        Methods --> Mode["mode()"]
        Methods --> Classes["classes()"]
        Methods --> Gamma["gamma()"]
        Methods --> CL["correctLightness()"]
        Methods --> Padding["padding()"]
        Methods --> Cache["cache()"]
        Methods --> Colors["colors()"]
    end
```

Sources: [docs/index.html:530-611]()

### Built-in Scale Generators

Chroma.js includes several built-in scale generators:

```mermaid
graph LR
    subgraph "Built-in Generators"
        Utils["chroma.scales"] --> Cool["cool(): Blue-Purple gradient"]
        Utils --> Hot["hot(): Black-Red-Yellow-White"]
        
        brewer["chroma.brewer"] --> ColorBrewerPalettes["ColorBrewer palettes"]
    end
```

Sources: [src/utils/scales.js:6-15]()

## Example Use Cases

### Data Visualization

Color scales are commonly used for data visualization:

- **Sequential scales**: For numeric data (low to high)
  ```javascript
  const sequentialScale = chroma.scale(['white', 'steelblue']);
  ```

- **Diverging scales**: For data centered around a midpoint
  ```javascript
  const divergingScale = chroma.scale(['red', 'white', 'blue'])
    .domain([-1, 0, 1]);
  ```

- **Categorical scales**: For distinct categories
  ```javascript
  const categoricalColors = chroma.scale('Set1').colors(5);
  ```

### Mapping Data to Colors

Use `chroma.limits()` with scales to map data to colors:

```javascript
const data = [2.0, 3.5, 4.1, 4.9, 5.7, 6.5, 7.2];

// Create class breaks (e.g., quantiles)
const breaks = chroma.limits(data, 'q', 5);

// Create scale with these breaks
const scale = chroma.scale('YlGnBu').domain(breaks);

// Map data to colors
const colors = data.map(d => scale(d));
```

Sources: [docs/index.html:308-325](), [docs/index.html:430-463]()

This document provides a comprehensive overview of the color scale and interpolation systems in chroma.js, enabling effective creation and customization of color palettes for data visualization and other applications.

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [dist/chroma-light.cjs](dist/chroma-light.cjs)
- [dist/chroma-light.min.cjs](dist/chroma-light.min.cjs)
- [dist/chroma.cjs](dist/chroma.cjs)
- [dist/chroma.min.cjs](dist/chroma.min.cjs)
- [docs/index.html](docs/index.html)
- [docs/src/index.md](docs/src/index.md)
- [index.js](index.js)
- [src/Color.js](src/Color.js)
- [src/chroma.js](src/chroma.js)
- [src/io/input.js](src/io/input.js)
- [src/version.js](src/version.js)
- [test/manipulate.test.js](test/manipulate.test.js)

</details>



This document provides a comprehensive reference for the public API of chroma.js, a zero-dependency JavaScript library for color manipulations and conversions. The API reference covers all the primary functions and methods for creating, manipulating, analyzing, and converting colors, as well as utilities for color scales, palettes, and color relationships.

## Core API Structure

```mermaid
graph TD
    subgraph "Main Entry Points"
        A["chroma()"] --> B["Color Class"]
        A --> C["Color Spaces"]
        A --> D["Utilities"]
        A --> E["Scales"]
    end
    
    subgraph "Color Spaces"
        C --> C1["chroma.rgb()"]
        C --> C2["chroma.hsl()"]
        C --> C3["chroma.lab()"]
        C --> C4["chroma.lch()"]
        C --> C5["chroma.cmyk()"]
        C --> C6["chroma.gl()"]
        C --> C7["chroma.temperature()"]
        C --> C8["chroma.oklab()"]
        C --> C9["chroma.oklch()"]
    end
    
    subgraph "Color Operations"
        B --> B1["Getters (rgb, hsl, etc.)"]
        B --> B2["Setters (set)"]
        B --> B3["Manipulations (darken, saturate)"]
        B --> B4["Conversion (hex, css)"]
    end
    
    subgraph "Utilities"
        D --> D1["chroma.mix()"]
        D --> D2["chroma.average()"]
        D --> D3["chroma.blend()"]
        D --> D4["chroma.contrast()"]
        D --> D5["chroma.distance()"]
        D --> D6["chroma.deltaE()"]
        D --> D7["chroma.valid()"]
        D --> D8["chroma.random()"]
        D --> D9["chroma.brewer"]
    end
    
    subgraph "Color Scales"
        E --> E1["chroma.scale()"]
        E1 --> E2["scale.domain()"]
        E1 --> E3["scale.mode()"]
        E1 --> E4["scale.colors()"]
        E1 --> E5["scale.gamma()"]
        E1 --> E6["scale.padding()"]
        E1 --> E7["scale.correctLightness()"]
    end
```

Sources: [docs/index.html:47-106](), [index.js:1-123](), [src/chroma.js:1-11]()

## 1. Color Creation

### 1.1 chroma()

The primary constructor function for creating color instances.

```javascript
// from named color
chroma('hotpink');

// from hex string
chroma('#ff3399');
chroma('F39');

// from RGB values
chroma(255, 51, 153);
chroma([255, 51, 153]);

// from HSL values
chroma(330, 1, 0.6, 'hsl');

// from object
chroma({ h: 120, s: 1, l: 0.75 });
```

Sources: [docs/index.html:48-71](, [docs/src/index.md:73-115]()

### 1.2 Color Space Constructors

chroma.js provides dedicated constructors for each supported color space:

| Constructor | Parameters | Description |
|-------------|------------|-------------|
| `chroma.hsl(h, s, l)` | h: 0-360, s: 0-1, l: 0-1 | Create from HSL values |
| `chroma.hsv(h, s, v)` | h: 0-360, s: 0-1, v: 0-1 | Create from HSV values |
| `chroma.lab(l, a, b)` | l: 0-100, a: -125-125, b: -125-125 | Create from CIE Lab values |
| `chroma.lch(l, c, h)` | l: 0-100, c: 0-150, h: 0-360 | Create from LCH values |
| `chroma.hcl(h, c, l)` | h: 0-360, c: 0-150, l: 0-100 | Create from HCL values (LCH with swapped channels) |
| `chroma.cmyk(c, m, y, k)` | c,m,y,k: 0-1 | Create from CMYK values |
| `chroma.gl(r, g, b, [a])` | r,g,b,a: 0-1 | Create from GL (WebGL) normalized RGB values |
| `chroma.temperature(k)` | k: 1000-40000 | Create from color temperature in Kelvin |
| `chroma.oklab(l, a, b)` | l: 0-1, a,b: -0.4-0.4 | Create from Oklab values |
| `chroma.oklch(l, c, h)` | l: 0-1, c: 0-0.4, h: 0-360 | Create from Oklch values |

Sources: [docs/index.html:80-194](, [docs/src/index.md:129-245]()

### 1.3 Utility Functions for Creation

```javascript
// Create random color
chroma.random();

// Validate color format
chroma.valid('red');      // true
chroma.valid('bread');    // false
```

Sources: [docs/index.html:244-249](, [docs/src/index.md:329-338](), [docs/index.html:73-79](), [docs/src/index.md:117-126]()

## 2. Color Manipulation Methods

The Color class provides numerous methods for manipulating colors:

```mermaid
graph TD
    subgraph "Color Instance Methods"
        A["color instance"] --> B["Manipulation Methods"]
        A --> C["Information Methods"]
        A --> D["Output Methods"]
    end
    
    subgraph "Manipulation Methods"
        B --> B1["color.alpha()"]
        B --> B2["color.darken()"]
        B --> B3["color.brighten()"]
        B --> B4["color.saturate()"]
        B --> B5["color.desaturate()"]
        B --> B6["color.set()"]
        B --> B7["color.mix()"]
        B --> B8["color.shade()"]
        B --> B9["color.tint()"]
        B --> B10["color.luminance()"]
    end
    
    subgraph "Information Methods"
        C --> C1["color.get()"]
        C --> C2["color.rgb()"]
        C --> C3["color.hsl()"]
        C --> C4["color.lab()"]
        C --> C5["color.lch()"]
        C --> C6["color.cmyk()"]
        C --> C7["color.temperature()"]
        C --> C8["color.luminance()"]
        C --> C9["color.clipped()"]
    end
    
    subgraph "Output Methods"
        D --> D1["color.hex()"]
        D --> D2["color.css()"]
        D --> D3["color.name()"]
        D --> D4["color.num()"]
    end
```

Sources: [docs/index.html:326-530](), [docs/src/index.md:465-803](), [test/manipulate.test.js:1-78]()

### 2.1 Alpha Channel

```javascript
// Get alpha value
chroma('rgba(255,0,0,0.35)').alpha();  // 0.35

// Set alpha value
chroma('red').alpha(0.5);  // rgba(255,0,0,0.5)
```

Sources: [docs/index.html:327-333](), [docs/src/index.md:467-474]()

### 2.2 Lightness Manipulation

```javascript
// Darken a color (default amount = 1)
chroma('hotpink').darken();       // #c20000
chroma('hotpink').darken(2);      // #890000

// Brighten a color (default amount = 1)
chroma('hotpink').brighten();     // #ff5a36
chroma('hotpink').brighten(2);    // #ff9264
```

Sources: [docs/index.html:334-347](), [docs/src/index.md:477-497](), [test/manipulate.test.js:4-27]()

### 2.3 Saturation Manipulation

```javascript
// Saturate a color (default amount = 1)
chroma('slategray').saturate();     // more saturated
chroma('slategray').saturate(2);    // even more saturated

// Desaturate a color (default amount = 1)
chroma('hotpink').desaturate();     // less saturated
chroma('hotpink').desaturate(2);    // even less saturated
```

Sources: [docs/index.html:348-360](), [docs/src/index.md:499-519](), [test/manipulate.test.js:29-47]()

### 2.4 Channel Manipulation

```javascript
// Change a specific channel
chroma('skyblue').set('hsl.h', 0);           // change hue to 0 deg (red)
chroma('hotpink').set('lch.c', 30);          // set chromaticity to 30
chroma('orangered').set('lab.l', '*0.5');    // multiply lab lightness by 0.5
chroma('darkseagreen').set('lch.c', '*2');   // double lch saturation

// Get a specific channel value
chroma('orangered').get('lab.l');    // get lab lightness
chroma('orangered').get('hsl.l');    // get hsl lightness
chroma('orangered').get('rgb.g');    // get green component
```

Sources: [docs/index.html:382-402](), [docs/src/index.md:554-584]()

### 2.5 Advanced Manipulation

```javascript
// Mix with another color
chroma('hotpink').mix('blue');                // 50% mix
chroma('hotpink').mix('blue', 0.25);          // 25% mix
chroma('hotpink').mix('blue', 0.75, 'lab');   // 75% mix in lab space

// Shade (mix with black)
chroma('hotpink').shade(0.25);    // 25% shade
chroma('hotpink').shade(0.5);     // 50% shade

// Tint (mix with white)
chroma('hotpink').tint(0.25);     // 25% tint
chroma('hotpink').tint(0.5);      // 50% tint

// Adjust luminance
chroma('hotpink').luminance();                // get luminance (0-1)
chroma('hotpink').luminance(0.5);             // set luminance to 50%
chroma('hotpink').luminance(0.5, 'lab');      // set in lab space
```

Sources: [docs/index.html:361-423](), [docs/src/index.md:521-615](), [test/manipulate.test.js:49-77]()

## 3. Color Information and Output

### 3.1 Color Information

```javascript
// Get RGB components
chroma('orange').rgb();            // [255, 165, 0]
chroma('orange').rgb(false);       // non-rounded values

// Get RGBA components
chroma('orange').rgba();           // [255, 165, 0, 1]

// Get HSL components 
chroma('orange').hsl();            // [39, 1, 0.5]

// Get LAB components
chroma('orange').lab();            // [74.94, 23.93, 78.95]

// Get LCH components
chroma('skyblue').lch();           // [79.21, 20.47, 235.11]

// Get color temperature in Kelvin
chroma('#ff3300').temperature();   // ~1000K

// Check if color was clipped
chroma.hcl(50, 40, 20).clipped();  // false
chroma.hcl(50, 40, 100).clipped(); // true
```

Sources: [docs/index.html:452-529](), [docs/src/index.md:665-803]()

### 3.2 Color Output

```javascript
// Output as hex string
chroma('orange').hex();                  // "#ffa500"
chroma('orange').alpha(0.5).hex();       // "#ffa500ff"
chroma('orange').alpha(0.5).hex('rgb');  // "#ffa500" (no alpha)

// Output as CSS string
chroma('teal').css();                    // "rgb(0 128 128)"
chroma('teal').alpha(0.5).css();         // "rgba(0 128 128 / 0.5)"
chroma('teal').css('hsl');               // "hsl(180deg 100% 25.1%)"
chroma('teal').css('lab');               // "lab(48.3% -28.8 -8.3)"

// Get color name
chroma('#ffa500').name();                // "orange"

// Get numeric representation
chroma('#0000ff').num();                 // 255
```

Sources: [docs/index.html:424-506](), [docs/src/index.md:617-763]()

## 4. Color Comparison and Analysis

```mermaid
graph TD
    subgraph "Color Comparison Functions"
        A["Comparison Methods"] --> B["chroma.contrast()"]
        A --> C["chroma.contrastAPCA()"]
        A --> D["chroma.distance()"]
        A --> E["chroma.deltaE()"]
    end
    
    B --> B1["WCAG Contrast Ratio"]
    C --> C1["APCA Contrast"]
    D --> D1["Euclidean Distance"]
    E --> E1["Delta E 2000"]
    
    subgraph "Usage Examples"
        F["Examples"] --> G["Accessibility Testing"]
        F --> H["Color Similarity"]
        F --> I["Perceptual Difference"]
    end
```

Sources: [docs/index.html:252-286](), [docs/src/index.md:340-391]()

### 4.1 Contrast

```javascript
// WCAG Contrast ratio (4.5:1 is minimum recommended)
chroma.contrast('pink', 'hotpink');    // 1.72 (too low)
chroma.contrast('pink', 'purple');     // 5.04 (sufficient)

// APCA Contrast (for font sizing decisions)
chroma.contrastAPCA('hotpink', 'pink');    // -10.98
chroma.contrastAPCA('purple', 'pink');     // -58.05
```

Sources: [docs/index.html:252-265](), [docs/src/index.md:340-364](), [index.js:45-46]()

### 4.2 Color Distance and Difference

```javascript
// Euclidean distance in a color space (default: lab)
chroma.distance('#fff', '#ff0', 'rgb');    // distance in RGB space
chroma.distance('#fff', '#ff0');           // distance in Lab space

// Delta E 2000 perceptual difference
chroma.deltaE('#ededee', '#edeeed');       // 1.63 (barely perceptible)
chroma.deltaE('#000000', '#ffffff');       // 100 (maximum difference)
```

Sources: [docs/index.html:266-286](), [docs/src/index.md:365-391](), [index.js:44-47]()

## 5. Color Mixing and Blending

```javascript
// Mix two colors with optional ratio and mode
chroma.mix('red', 'blue');                       // 50% mix
chroma.mix('red', 'blue', 0.25);                 // 25% red, 75% blue
chroma.mix('red', 'blue', 0.5, 'lab');           // mix in Lab space

// Average multiple colors
chroma.average(['#ddd', 'yellow', 'red', 'teal']);           // average in lrgb space
chroma.average(['#ddd', 'yellow', 'red', 'teal'], 'lab');    // average in lab space

// Weighted average
chroma.average(['#ddd', 'yellow', 'red', 'teal'], 'lch', [1,1,2,1]);  // weighted

// Blend using RGB channel-wise blend modes
chroma.blend('4CBBFC', 'EEEE22', 'multiply');
chroma.blend('4CBBFC', 'EEEE22', 'darken');
chroma.blend('4CBBFC', 'EEEE22', 'lighten');
// Other modes: screen, overlay, burn, dodge
```

Sources: [docs/index.html:205-243](), [docs/src/index.md:266-327](), [index.js:36-39]()

## 6. Color Scales

Color scales are a powerful feature of chroma.js for creating interpolated color gradients:

```mermaid
graph TD
    subgraph "Scale Creation and Configuration"
        A["chroma.scale()"] --> B["Scale Object"]
        B --> B1["scale(value)"]
        
        B --> C["Configuration Methods"]
        C --> C1["scale.domain()"]
        C --> C2["scale.mode()"]
        C --> C3["scale.gamma()"]
        C --> C4["scale.correctLightness()"]
        C --> C5["scale.padding()"]
        C --> C6["scale.colors()"]
        C --> C7["scale.classes()"]
        C --> C8["scale.cache()"]
    end
    
    subgraph "Scale Usage"
        B1 --> D["Get color at position"]
        C6 --> E["Get n equidistant colors"]
    end
    
    subgraph "Special Scales"
        F["Advanced Scales"] --> F1["chroma.bezier()"]
        F --> F2["chroma.cubehelix()"]
        F --> F3["chroma.brewer"]
    end
```

Sources: [docs/index.html:532-620](), [docs/src/index.md:806-926](), [index.js:35-40]()

### 6.1 Creating Color Scales

```javascript
// Default scale (white to black)
const f = chroma.scale();
f(0.25);    // color at 25% position

// Custom colors
chroma.scale(['yellow', '008ae5']);                  // 2 colors
chroma.scale(['yellow', 'red', 'black']);            // 3+ colors
chroma.scale(['#ff0000', '#00ff00', '#0000ff']);     // RGB colors

// Using ColorBrewer palettes
chroma.scale('OrRd');    // Uses chroma.brewer.OrRd palette
```

Sources: [docs/index.html:533-543](), [docs/src/index.md:808-825](), [docs/index.html:286-306](), [docs/src/index.md:393-428]()

### 6.2 Configuring Scales

```javascript
// Domain mapping (input range)
chroma.scale(['yellow', '008ae5']).domain([0, 100]);             // 0-100 range
chroma.scale(['yellow', 'lightgreen', '008ae5'])
      .domain([0, 0.25, 1]);                                     // custom positions

// Interpolation mode
chroma.scale(['yellow', 'navy']);                                // default RGB
chroma.scale(['yellow', 'navy']).mode('lab');                    // Lab interpolation
chroma.scale(['yellow', 'navy']).mode('lch');                    // LCH interpolation
// Available modes: rgb, lrgb, lab, hsl, lch, oklab, oklch

// Gamma correction
chroma.scale('YlGn').gamma(0.5);                                 // gamma < 1 shifts center toward end
chroma.scale('YlGn').gamma(2);                                   // gamma > 1 shifts center toward beginning

// Correct lightness distribution
chroma.scale(['black', 'red', 'yellow', 'white']).correctLightness();

// Padding (reduce color range)
chroma.scale('RdYlBu').padding(0.15);                            // padding both ends
chroma.scale('OrRd').padding([0.2, 0]);                          // padding just start

// Get discrete colors
chroma.scale('OrRd').colors(5);                                  // 5 equidistant colors
chroma.scale(['white', 'black']).colors(12);                     // 12 equidistant colors
```

Sources: [docs/index.html:544-620](), [docs/src/index.md:827-937]()

### 6.3 Special Scale Generators

```javascript
// Bezier interpolation
chroma.bezier(['yellow', 'red', 'blue']).scale().colors(5);     // bezier curve through colors

// Cubehelix scales (rotation through lightness and hue)
chroma.cubehelix()                                              // default
      .start(200)                                               // start angle
      .rotations(-0.5)                                          // rotations
      .gamma(0.8)                                               // gamma
      .lightness([0.3, 0.8])                                    // lightness range
      .scale().colors(5);                                       // generate 5 colors
```

Sources: [index.js:36-40](), [docs/index.html:286-306](), [docs/src/index.md:393-428]()

## 7. Utility Functions

### 7.1 Color Analysis

```javascript
// Compute class breaks for data visualization
chroma.limits(data, 'e', 4);    // equidistant breaks into 4 classes
chroma.limits(data, 'q', 4);    // quantile breaks into 4 classes
chroma.limits(data, 'k', 4);    // k-means breaks into 4 classes
chroma.limits(data, 'l', 4);    // logarithmic breaks into 4 classes
```

Sources: [docs/index.html:308-325](), [docs/src/index.md:430-463](), [index.js:44-48]()

### 7.2 Pre-defined Color Sets

```javascript
// ColorBrewer palettes
chroma.brewer.OrRd    // Orange-Red sequential palette
chroma.brewer.PiYG    // Pink-YellowGreen diverging palette
chroma.brewer.Set1    // Set1 qualitative palette

// Get all available palette names
Object.keys(chroma.brewer);
```

Sources: [docs/index.html:286-306](), [docs/src/index.md:393-428](), [index.js:56-57]()

## 8. Color Spaces and Parsing

### 8.1 Supported Color Spaces

chroma.js supports a wide range of color spaces with seamless conversion between them:

```mermaid
graph TD
    subgraph "Color Space Conversion System"
        A["RGB"] --- B1["HSL"]
        A --- B2["HSV"]
        A --- B3["CSS"]
        A --- B4["HEX"]
        A --- B5["NUM"]
        
        A --- C1["CMYK"]
        A --- C2["GL"]
        A --- C3["HCG"]
        A --- C4["HEX"]
        
        A --- D1["LAB"]
        A --- D2["LCH/HCL"]
        A --- D3["Temperature"]
        
        A --- E1["OKLAB"]
        A --- E2["OKLCH"]
        
        D1 --- D2
        E1 --- E2
    end
```

Sources: [docs/index.html:80-194](), [docs/src/index.md:129-245](), [index.js:108-122]()

### 8.2 Lab White Points

For CIE Lab and LCH color spaces, chroma.js allows setting the white reference point:

```javascript
// Get current white point
chroma.getLabWhitePoint();    // "d65" (default)

// Set white point
chroma.setLabWhitePoint('d50');  // set to D50
// Available white points: D50, D55, D65, A, B, C, E, F2, F7, F11
```

Sources: [docs/index.html:142-184](), [docs/src/index.md:152-184]()

### 8.3 Color Format Detection

chroma.js automatically detects various color formats and provides explicit validation:

```javascript
// Check if string is a valid color
chroma.valid('red');        // true
chroma.valid('#F0000D');    // true
chroma.valid('bread');      // false
chroma.valid('#FOOOOD');    // false
```

Sources: [docs/index.html:73-79](), [docs/src/index.md:117-126](), [index.js:49]()

## 9. Version and Build Information

```javascript
// Get library version
chroma.version;    // "3.1.2"
```

The library is available in multiple formats:
- Full version: All functionality (~15KB minified)
- Light version: Core functionality with reduced feature set (~10KB minified)

You can import specific functionality for tree-shaking:
```javascript
// Import only what you need
import deltaE from 'chroma-js/src/utils/deltaE.js';  // ~1.24KB
```

Sources: [dist/chroma.cjs:1-56](), [dist/chroma.min.cjs:1-56](), [version.js:1-3](), [docs/index.html:30-46](), [docs/src/index.md:34-64]()

## 10. Changelog Highlights

### Recent Versions

- **3.1.x**:
  - Added APCA contrast ratio calculation
  - Support for parsing 'transparent' as black with 0% opacity
  - Improved CSS color parsing and output

- **3.0.0**:
  - Added support for modern CSS color spaces (lab, lch, oklab, oklch)
  - Added control over CIE Lab and LCH white reference point
  - Modern CSS color output format

- **2.x**:
  - Added color.shade() and color.tint() methods
  - Added support for Oklab and Oklch color spaces
  - ES6 module support for better tree-shaking

Sources: [CHANGELOG.md:1-63]()

---

# Page: chroma Object

# chroma Object

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [LICENSE](LICENSE)
- [docs/index.html](docs/index.html)
- [docs/src/index.md](docs/src/index.md)
- [index.js](index.js)
- [src/Color.js](src/Color.js)
- [src/chroma.js](src/chroma.js)
- [src/io/input.js](src/io/input.js)
- [test/manipulate.test.js](test/manipulate.test.js)

</details>



## Purpose and Scope

The `chroma` object is the primary entry point for the chroma.js library. It serves as a factory function for creating color instances and provides a collection of utility methods for color manipulation, analysis, and generation of color scales. This document details the capabilities and usage of the main `chroma` object, which is the foundation for all operations in the library.

For information about the Color class that the chroma function creates and its methods, see [Color Class](#5.2).

## Object Structure and Functionality

```mermaid
graph TD
    A["chroma()"] --> B["new Color()"]
    A --> C["Utility Methods"]
    
    subgraph "Core Functionality"
        B --- D["Internal _rgb representation"]
        
        C --- E["Color Generation"]
        C --- F["Color Analysis"]
        C --- G["Color Mixing"]
        C --- H["Data Classification"]
    end
    
    E --> E1["scale()"]
    E --> E2["random()"]
    E --> E3["bezier()"]
    E --> E4["cubehelix()"]
    
    F --> F1["contrast()"]
    F --> F2["distance()"]
    F --> F3["deltaE()"]
    F --> F4["valid()"]
    
    G --> G1["mix()"]
    G --> G2["average()"]
    G --> G3["blend()"]
    
    H --> H1["limits()"]
```

Sources: [src/chroma.js:4-10](), [index.js:60-81]()

## Implementation

The `chroma` function is implemented as a simple factory function that creates a new `Color` instance:

```mermaid
graph LR
    A["chroma(...args)"] --> B["return new Color(...args)"]
    C["index.js exports"] --> D["Object.assign(chroma, {...})"]
    D --> E["Attaches utility methods<br>to the chroma object"]
```

Sources: [src/chroma.js:4-10](), [index.js:60-81]()

The implementation is quite straightforward:

```
// Factory function that creates a new Color instance
const chroma = (...args) => {
    return new Color(...args);
};

// Version information attached to the object
chroma.version = version;

// Utility methods are attached via Object.assign in index.js
```

The library adds various utility methods to the `chroma` object through object assignment in the main index.js file:

```
Object.assign(chroma, {
    analyze,
    average,
    bezier,
    blend,
    brewer,
    Color,
    colors,
    contrast,
    contrastAPCA,
    cubehelix,
    deltaE,
    distance,
    // ... and more
});
```

Sources: [src/chroma.js:4-10](), [index.js:60-81]()

## Color Creation

The `chroma` function serves as a versatile constructor that creates new `Color` instances from a wide variety of input formats:

### Named Colors

```
chroma('red')
chroma('hotpink')
```

### Hexadecimal Strings

```
chroma('#ff3399')  // with hash
chroma('F39')      // shorthand (equivalent to #FF3399)
```

### RGB Values

```
chroma(255, 51, 153)         // individual RGB components (0-255)
chroma([255, 51, 153])       // RGB array
chroma(0xff, 0x33, 0x99)     // hexadecimal notation
```

### With Explicit Color Space

```
chroma(330, 1, 0.6, 'hsl')   // specify the color space as last argument
```

### Object Notation

```
chroma({ h: 120, s: 1, l: 0.75 })   // HSL object
chroma({ l: 80, c: 25, h: 200 })    // LCH object
chroma({ c: 1, m: 0.5, y: 0, k: 0.2 }) // CMYK object
```

Sources: [docs/index.html:49-115]()

## Color Space Constructors

The `chroma` object provides specialized constructor functions for each supported color space:

| Method | Description | Example |
|--------|-------------|---------|
| `chroma.hsl()` | Hue (0-360), Saturation (0-1), Lightness (0-1) | `chroma.hsl(330, 1, 0.6)` |
| `chroma.hsv()` | Hue, Saturation, Value | `chroma.hsv(330, 1, 0.6)` |
| `chroma.lab()` | Lightness, a, b (CIE Lab) | `chroma.lab(40, -20, 50)` |
| `chroma.lch()` | Lightness, Chroma, Hue | `chroma.lch(80, 40, 130)` |
| `chroma.hcl()` | Hue, Chroma, Lightness (LCH with reordered params) | `chroma.hcl(130, 40, 80)` |
| `chroma.oklab()` | Oklab color space | `chroma.oklab(0.4, -0.2, 0.5)` |
| `chroma.oklch()` | Oklch color space | `chroma.oklch(0.5, 0.2, 240)` |
| `chroma.cmyk()` | Cyan, Magenta, Yellow, Black (all 0-1) | `chroma.cmyk(0.2, 0.8, 0, 0)` |
| `chroma.gl()` | RGB normalized to 0-1 range | `chroma.gl(0.6, 0, 0.8)` |
| `chroma.temperature()` | Color temperature in Kelvin | `chroma.temperature(6500)` |

Sources: [docs/index.html:129-264](), [index.js:108-122]()

## Color Spaces and Conversions

```mermaid
graph TD
    A["RGB"] <--> B["HSL/HSV"]
    A <--> C["LAB"]
    A <--> D["LCH/HCL"]
    A <--> E["CMYK"]
    A <--> F["Hex"]
    A <--> G["CSS"]
    A <--> H["Temperature"]
    A <--> I["OKLAB"]
    A <--> J["OKLCH"]
    
    C <--> D["LCH/HCL"]
    I <--> J["OKLCH"]
    
    subgraph "String Representations"
        F["Hex"]
        G["CSS"]
    end
    
    subgraph "Perceptual Color Spaces"
        C["LAB"]
        D["LCH/HCL"]
        I["OKLAB"]
        J["OKLCH"]
    end
```

Sources: [index.js:108-122]()

The `chroma` object provides methods to validate colors and work with CIE Lab color spaces:

| Method | Description | Example |
|--------|-------------|---------|
| `chroma.valid()` | Check if an input can be parsed as a color | `chroma.valid('#F0000D')` |
| `chroma.setLabWhitePoint()` | Set Lab reference white point | `chroma.setLabWhitePoint('D65')` |
| `chroma.getLabWhitePoint()` | Get current Lab white point | `chroma.getLabWhitePoint()` |

Sources: [docs/index.html:116-184]()

## Utility Methods

The `chroma` object provides a rich collection of utility methods for working with colors:

### Color Mixing and Interpolation

| Method | Description | Example |
|--------|-------------|---------|
| `chroma.mix()` | Mix two colors with ratio and mode | `chroma.mix('red', 'blue', 0.5, 'lab')` |
| `chroma.blend()` | Blend with blend modes | `chroma.blend('4CBBFC', 'EEEE22', 'multiply')` |
| `chroma.average()` | Average multiple colors | `chroma.average(['red', 'blue', 'green'], 'lch')` |
| `chroma.interpolate` | Alias for mix | `chroma.interpolate('red', 'blue', 0.5)` |

Sources: [docs/index.html:266-315](), [index.js:74]()

### Color Analysis

| Method | Description | Example |
|--------|-------------|---------|
| `chroma.contrast()` | WCAG contrast ratio | `chroma.contrast('pink', 'purple')` |
| `chroma.contrastAPCA()` | APCA contrast metric | `chroma.contrastAPCA('hotpink', 'pink')` |
| `chroma.distance()` | Euclidean distance in color space | `chroma.distance('#fff', '#ff0', 'lab')` |
| `chroma.deltaE()` | Color difference (CIE2000) | `chroma.deltaE('#ededee', '#edeeed')` |

Sources: [docs/index.html:340-390](), [index.js:68-77]()

### Color Generation

| Method | Description | Example |
|--------|-------------|---------|
| `chroma.random()` | Generate random color | `chroma.random()` |
| `chroma.bezier()` | Create bezier interpolator | `chroma.bezier(['red', 'green', 'blue'])` |
| `chroma.cubehelix()` | Create cubehelix colors | `chroma.cubehelix().start(300).rotations(3)` |

Sources: [docs/index.html:329-338](), [index.js:36-40]()

### Data Visualization Helpers

| Method | Description | Example |
|--------|-------------|---------|
| `chroma.limits()` | Calculate data breaks | `chroma.limits(data, 'q', 4)` |
| `chroma.brewer` | ColorBrewer palettes | `chroma.brewer.OrRd` |
| `chroma.analyze()` | Analyze a dataset | `chroma.analyze(data)` |

Sources: [docs/index.html:393-463](), [index.js:61-62]()

## Color Scales

One of the most powerful features of chroma.js is the ability to create and customize color scales through the `chroma.scale()` method:

```mermaid
graph LR
    A["chroma.scale()"] --> B["scale function"]
    
    B --> C["domain()"]
    B --> D["mode()"]
    B --> E["gamma()"]
    B --> F["correctLightness()"]
    B --> G["padding()"]
    B --> H["colors()"]
    B --> I["cache()"]
    B --> J["classes()"]
    B --> K["nodata()"]
    
    L["chroma.brewer"] --> A
    M["chroma.bezier()"] --> A
    N["chroma.cubehelix()"] --> A
```

Sources: [docs/index.html:532-937](), [index.js:40]()

### Creating Scales

```
// Basic scale between two colors
chroma.scale(['yellow', '008ae5'])

// Multi-color scale
chroma.scale(['yellow', 'red', 'black'])

// Using ColorBrewer palette
chroma.scale('OrRd')
```

### Customizing Scales

```
// Adjust domain
chroma.scale(['yellow', '008ae5']).domain([0, 100])

// Change interpolation mode
chroma.scale(['yellow', 'navy']).mode('lab')

// Apply gamma correction
chroma.scale('YlGn').gamma(0.5)

// Correct lightness distribution
chroma.scale(['black', 'red', 'yellow']).correctLightness()

// Adjust padding
chroma.scale('RdYlBu').padding(0.15)
```

### Using Scales

```
const scale = chroma.scale(['yellow', 'navy']);

// Get color at position
scale(0.5)  // color halfway between yellow and navy

// Get multiple colors
scale.colors(5)  // array of 5 colors
```

Sources: [docs/index.html:532-937]()

## Version and License

The current version of chroma.js can be accessed via `chroma.version`. The library is released under a BSD license, with components from ColorBrewer2.org under Apache License 2.0 and named colors from W3C.

Sources: [LICENSE:1-55](), [src/chroma.js:8]()

## Summary

The `chroma` object is a versatile factory function that creates color instances and provides a comprehensive set of color-related utilities. It serves as the central access point for the chroma.js library's functionality, offering methods for color creation, conversion, analysis, and scale generation. The object's design follows a functional approach, providing methods that either create new colors or transform existing ones, making it ideal for both simple color manipulations and complex data visualization tasks.

---

# Page: Color Class

# Color Class

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [dist/chroma-light.cjs](dist/chroma-light.cjs)
- [dist/chroma-light.min.cjs](dist/chroma-light.min.cjs)
- [dist/chroma.cjs](dist/chroma.cjs)
- [dist/chroma.min.cjs](dist/chroma.min.cjs)
- [docs/index.html](docs/index.html)
- [docs/src/index.md](docs/src/index.md)
- [index.js](index.js)
- [src/Color.js](src/Color.js)
- [src/chroma.js](src/chroma.js)
- [src/io/input.js](src/io/input.js)
- [src/version.js](src/version.js)
- [test/manipulate.test.js](test/manipulate.test.js)

</details>



The Color class is the central object representation for colors in the chroma.js library. It provides internal storage for color values and exposes methods for color manipulation, conversion between color spaces, and output formatting. Unlike the main `chroma` function (see [chroma Object](#5.1)), which serves as a factory, the Color class is the actual implementation that stores color data and provides functionality.

## Core Architecture

The Color class serves as the foundation for all color operations in chroma.js. It maintains an internal RGB representation of colors and provides methods for manipulating and converting between different color spaces.

```mermaid
graph TD
    subgraph "Color Class Architecture"
        A["chroma() Factory"] --> B["Color Class"]
        B --> C["Internal _rgb Array"]
        
        B --> D["Color Methods"]
        D --> D1["Get/Output Methods<br>hex(), rgb(), hsl(), etc."]
        D --> D2["Manipulation Methods<br>darken(), saturate(), etc."]
        D --> D3["Conversion Methods<br>cmyk(), lab(), etc."]
        
        E["Input Formats"] --> B
        B --> F["Output Formats"]
        
        C --> G["RGB with Alpha<br>[r, g, b, a]"]
    end
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:1px
    style B fill:#f9f9f9,stroke:#333,stroke-width:2px
    style C fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: [src/Color.js:4-49](), [src/chroma.js:4-10](), [index.js:1-123]()

## Constructor and Initialization

The Color constructor is designed to be flexible, accepting various formats and automatically detecting the color format when possible.

```mermaid
flowchart TB
    A["Color Constructor"] --> B{"Argument is<br>already a Color?"}
    B -->|"Yes"| C["Return existing Color"]
    B -->|"No"| D{"Mode specified?"}
    D -->|"Yes"| E["Use specified mode"]
    D -->|"No"| F["Auto-detect format"]
    F --> G["Sort autodetect functions<br>by priority"]
    G --> H["Test each format"]
    H --> I{"Format detected?"}
    I -->|"Yes"| J["Convert to RGB"]
    I -->|"No"| K["Throw Error"]
    E --> J
    J --> L["Clip RGB values<br>to valid range"]
    L --> M["Add alpha channel<br>if not present"]
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [src/Color.js:4-47](), [dist/chroma.cjs:161-208]()

### Key Constructor Features:

1. **Format Detection**: Automatically detects the input color format when none is specified
2. **Input Flexibility**: Accepts various input formats such as hex strings, RGB arrays, and color space objects
3. **Error Handling**: Throws an error if the format cannot be detected or is invalid
4. **Alpha Channel**: Automatically adds an alpha channel if not present

## Internal Color Representation

The Color class internally represents colors using an RGB array with an alpha channel:

```
_rgb = [red, green, blue, alpha]
```

Where:
- `red`, `green`, `blue` are float values between 0 and 255
- `alpha` is a float value between 0 and 1

This internal representation is used for all color operations and conversions.

Sources: [src/Color.js:37-42](), [dist/chroma.cjs:74-86]()

## Color Methods

The Color class provides a rich set of methods for working with colors. These methods can be categorized into three main types:

### 1. Color Information and Output Methods

These methods return information about the color or output the color in different formats:

| Method | Description | Return Type |
|--------|-------------|-------------|
| `hex()` | Returns color as a hex string | String |
| `rgb()` | Returns color as RGB array | Array |
| `rgba()` | Returns color as RGBA array | Array |
| `css()` | Returns color as CSS string | String |
| `hsl()` | Returns color as HSL array | Array |
| `lab()` | Returns color as Lab array | Array |
| `lch()` | Returns color as LCh array | Array |
| `get()` | Returns specific channel value | Number |
| `name()` | Returns color name if known | String |
| `oklab()` | Returns color as Oklab array | Array |
| `oklch()` | Returns color as Oklch array | Array |
| `luminance()` | Returns relative brightness | Number |
| `clipped()` | Checks if color was clipped | Boolean |

Sources: [docs/src/index.md:466-803](), [docs/index.html:466-803]()

### 2. Color Manipulation Methods

These methods create new Color instances with modified values:

| Method | Description | Return Type |
|--------|-------------|-------------|
| `alpha()` | Gets or sets alpha value | Color / Number |
| `darken()` | Decreases lightness | Color |
| `brighten()` | Increases lightness | Color |
| `saturate()` | Increases saturation | Color |
| `desaturate()` | Decreases saturation | Color |
| `set()` | Sets specific channel value | Color |
| `mix()` | Mixes with another color | Color |
| `shade()` | Mixes with black | Color |
| `tint()` | Mixes with white | Color |

Sources: [docs/src/index.md:466-552](), [docs/index.html:466-552](), [test/manipulate.test.js:1-78]()

### 3. Color Conversion Methods

These methods return the color's values in different color spaces:

| Method | Description | Return Type |
|--------|-------------|-------------|
| `cmyk()` | Returns CMYK values | Array |
| `gl()` | Returns WebGL values (0-1) | Array |
| `temperature()` | Estimates color temperature | Number |
| `num()` | Returns color as number | Number |
| `hsi()` | Returns HSI values | Array |
| `hsv()` | Returns HSV values | Array |
| `hcl()` | Returns HCL values (alias for lch) | Array |

Sources: [docs/src/index.md:706-775](), [docs/index.html:706-775]()

## Color Spaces and Conversion Flow

The Color class serves as a hub for conversion between different color spaces. All conversions go through the internal RGB representation:

```mermaid
graph LR
    subgraph "Input Formats"
        I1["Hex Strings"]
        I2["RGB Values"]
        I3["Named Colors"]
        I4["HSL/HSV"]
        I5["Lab/LCh"]
        I6["CMYK"]
        I7["Oklab/Oklch"]
        I8["Temperature"]
    end
    
    subgraph "Internal Representation"
        C["Color _rgb Property<br>[r, g, b, a]"]
    end
    
    subgraph "Output Methods"
        O1["hex()"]
        O2["rgb()/rgba()"]
        O3["name()"]
        O4["hsl()/hsv()"]
        O5["lab()/lch()"]
        O6["cmyk()"]
        O7["oklab()/oklch()"]
        O8["temperature()"]
        O9["css()"]
        O10["gl()"]
    end
    
    I1 & I2 & I3 & I4 & I5 & I6 & I7 & I8 --> C
    C --> O1 & O2 & O3 & O4 & O5 & O6 & O7 & O8 & O9 & O10
    
    style C fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [src/Color.js:4-49](), [index.js:108-122](), [docs/index.html:75-179]()

## Color Class Integration

The Color class is integrated with the rest of the chroma.js library through the main `chroma` function, which serves as a factory for creating Color instances:

```mermaid
graph TD
    subgraph "chroma.js Library"
        A["chroma()"] --> B["new Color()"]
        
        A --> C["Utility Functions"]
        C --> C1["chroma.mix()"]
        C --> C2["chroma.average()"]
        C --> C3["chroma.contrast()"]
        
        A --> D["Scale Generation"]
        D --> D1["chroma.scale()"]
        D --> D2["chroma.bezier()"]
        
        B --> E["Color Instance"]
        E --> E1["Color Methods"]
        E1 --> E1a["Output Methods"]
        E1 --> E1b["Manipulation Methods"]
        E1 --> E1c["Conversion Methods"]
        
        C1 & C2 & C3 --> B
        D1 & D2 --> B
    end
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:1px
    style B fill:#f9f9f9,stroke:#333,stroke-width:2px
    style E fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: [index.js:1-123](), [src/chroma.js:4-10](), [src/Color.js:4-49]()

## Usage Examples

### Creating Color Instances

Color instances are typically created using the `chroma()` factory function:

```javascript
// From hex string
const red = chroma('#ff0000');

// From RGB values
const green = chroma(0, 255, 0);

// From HSL values
const blue = chroma(240, 1, 0.5, 'hsl');

// From named color
const purple = chroma('purple');
```

### Color Manipulation

Color instances provide methods for manipulation:

```javascript
// Darken a color
const darkRed = chroma('red').darken();

// Increase saturation
const vividBlue = chroma('blue').saturate(2);

// Change alpha
const transparentGreen = chroma('green').alpha(0.5);

// Mix with another color
const orange = chroma('red').mix('yellow');

// Chain operations
const customColor = chroma('hotpink')
  .darken()
  .saturate(2)
  .hex();
```

### Getting Color Information

Color instances provide methods to get information in various formats:

```javascript
const col = chroma('teal');

// Get hex
const hex = col.hex(); // '#008080'

// Get RGB
const rgb = col.rgb(); // [0, 128, 128]

// Get HSL
const hsl = col.hsl(); // [180, 1, 0.25]

// Get specific channel
const lightness = col.get('hsl.l'); // 0.25

// Output as CSS
const css = col.css(); // 'rgb(0 128 128)'
```

Sources: [docs/index.html:21-29](), [docs/index.html:327-446](), [docs/index.html:467-530]()

## Implementation Details

The Color class uses the following design patterns and techniques:

1. **Factory Pattern**: The `chroma()` function acts as a factory for creating Color instances.
2. **Method Chaining**: Most Color methods return a new Color instance, allowing for method chaining.
3. **Lazy Loading**: Some computationally expensive operations are performed only when needed.
4. **Prototype Extension**: The Color prototype is extended with methods from various modules.

The internal implementation relies on a modular approach, where:
- Color formats are registered in the `input.format` object
- Format detection functions are registered in the `input.autodetect` array
- Color manipulation and conversion methods are added to the Color prototype

Sources: [src/Color.js:4-49](), [src/io/input.js:1-4](), [index.js:1-123]()

## Relationship with Other Components

The Color class interacts with several other components in the chroma.js library:

1. **Color Spaces**: The Color class provides conversion between various color spaces.
2. **Scales**: Color scales use Color instances for interpolation.
3. **Utilities**: Utility functions like contrast and distance use Color instances.
4. **Plugins**: The Color class can be extended with additional functionality.

The Color class is designed to be the central component for all color operations in chroma.js, providing a consistent interface for working with colors across the library.

Sources: [index.js:1-123](), [docs/index.html:532-926]()

---

# Page: Color Analysis and Comparison

# Color Analysis and Comparison

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [docs/index.html](docs/index.html)
- [docs/libs/codemirror/mode/shell/shell.js](docs/libs/codemirror/mode/shell/shell.js)
- [docs/src/footer.inc.html](docs/src/footer.inc.html)
- [docs/src/index.css](docs/src/index.css)
- [docs/src/index.md](docs/src/index.md)
- [index.js](index.js)
- [index.umd.js](index.umd.js)
- [src/Color.js](src/Color.js)
- [src/chroma.js](src/chroma.js)
- [src/io/input.js](src/io/input.js)
- [src/utils/contrastAPCA.js](src/utils/contrastAPCA.js)
- [test/contrast.test.js](test/contrast.test.js)
- [test/manipulate.test.js](test/manipulate.test.js)

</details>



This page documents the color analysis and comparison capabilities of chroma.js, which allow developers to calculate relationships between colors, measure perceptual differences, and assess accessibility compliance. These functions are essential for evaluating color palettes, ensuring readability of text, and making informed decisions about color selection in data visualization and interface design.

For information about color manipulation functions like `darken()`, `brighten()`, and `saturate()`, see [Color Manipulation](#4.4). For details about creating color scales and interpolation, see [Color Scales and Interpolation](#4.5).

## Overview of Color Analysis Methods

Chroma.js provides several methods for analyzing and comparing colors, each serving different purposes within color science and accessibility applications.

```mermaid
graph TD
    subgraph "Color Analysis Methods"
        A["chroma.contrast"] --> B["WCAG Contrast Ratio"]
        C["chroma.contrastAPCA"] --> D["APCA Contrast Algorithm"]
        E["chroma.distance"] --> F["Euclidean Distance"]
        G["chroma.deltaE"] --> H["CIE2000 Color Difference"]
        I["color.luminance"] --> J["Relative Brightness"]
        K["color.clipped"] --> L["RGB Clipping Detection"]
    end

    subgraph "Primary Use Cases"
        B --> M["Text Readability"]
        D --> M
        F --> N["Color Similarity"]
        H --> N
        H --> O["Perceptual Difference"]
        J --> P["Brightness Comparison"]
        L --> Q["Color Gamut Checking"]
    end
```

Sources: [index.js:44-48](), [docs/index.html:251-286]()

## Contrast Calculations

Contrast calculations are essential for ensuring text readability and meeting accessibility standards. Chroma.js provides two different methods for calculating contrast.

### WCAG Contrast Ratio

The Web Content Accessibility Guidelines (WCAG) define contrast ratio as a measure of the relative luminance between foreground and background colors. A higher ratio indicates better readability.

```javascript
chroma.contrast('pink', 'hotpink');  // Returns 1.721... (too low)
chroma.contrast('pink', 'purple');   // Returns 5.802... (sufficient)
```

WCAG recommends:
- Minimum 4.5:1 ratio for normal text
- Minimum 3:1 ratio for large text (18pt+)
- Minimum 7:1 ratio for enhanced accessibility

The `contrast()` function calculates the luminance of each color and returns a ratio between 1:1 (no contrast) and 21:1 (maximum contrast).

Sources: [docs/index.html:251-258](), [test/contrast.test.js:7-27]()

### APCA Contrast Method

The Advanced Perceptual Contrast Algorithm (APCA) is a newer approach to contrast calculation that better accounts for human perception.

```javascript
chroma.contrastAPCA('hotpink', 'pink');   // Returns -17.9...
chroma.contrastAPCA('purple', 'pink');    // Returns -69.0...
```

APCA contrast values:
- Range from approximately -108 to 106
- Negative values indicate light text on dark background
- Positive values indicate dark text on light background
- The absolute value indicates the strength of the contrast
- Values below ~15-20 are generally insufficient for text readability

APCA is designed to be used with a lookup table to determine minimum font sizes based on the contrast value.

Sources: [docs/index.html:258-266](), [src/utils/contrastAPCA.js:1-69](), [test/contrast.test.js:29-57]()

## Color Distance Measurements

Color distance helps determine how similar or different two colors appear to the human eye. Chroma.js offers two distance measurement methods.

```mermaid
flowchart LR
    subgraph "Distance Measurement Functions"
        A["chroma.distance"] --> B["Euclidean Distance"]
        C["chroma.deltaE"] --> D["CIE2000 Color Difference"]
    end
    
    subgraph "Color Spaces"
        E["RGB" ]
        F["Lab"]
        G["LCh"]
        H["HSL"]
    end
    
    B --> F
    B -.-> E
    B -.-> G
    B -.-> H
    D --> F
```

Sources: [docs/index.html:365-390]()

### Euclidean Distance

The `distance()` function calculates the Euclidean distance between two colors in a specified color space (defaulting to Lab).

```javascript
chroma.distance('#fff', '#ff0', 'rgb');  // RGB space distance
chroma.distance('#fff', '#f0f');         // Lab space distance (default)
```

Different color spaces produce different results:
- Lab (default): Provides perceptually uniform distance measurements
- RGB: Gives raw RGB channel differences
- HSL/LCh: Provides alternatives for specific use cases

The function returns a numeric value representing the distance - higher values indicate greater difference.

Sources: [docs/index.html:365-375]()

### CIE2000 Color Difference (DeltaE)

The `deltaE()` function implements the CIE2000 color difference formula, which provides an advanced measure of perceptual color difference.

```javascript
chroma.deltaE('#ededee', '#ededee');  // Returns 0 (identical)
chroma.deltaE('#ededee', '#edeeed');  // Returns 0.834... (very slight difference)
chroma.deltaE('#000000', '#ffffff');  // Returns 100 (maximum difference)
```

DeltaE values are generally interpreted as:
- < 1.0: Not perceptible by human eyes
- 1.0 - 2.0: Perceptible only to a trained observer
- 2.0 - 10.0: Perceptible at a glance
- > 10.0: Significantly different colors

The function accepts optional parameters `Kl`, `Kc`, and `Kh` to adjust weightings of lightness, chroma, and hue.

Sources: [docs/index.html:377-390]()

## Luminance and Brightness Analysis

Luminance is a measure of the relative brightness of a color. This is particularly important for accessibility and contrast calculations.

### Luminance Calculation

The `luminance()` method follows the WCAG definition of relative luminance, normalized from 0 (darkest black) to 1 (lightest white).

```javascript
chroma('white').luminance();        // Returns 1
chroma('aquamarine').luminance();   // Returns 0.808...
chroma('hotpink').luminance();      // Returns 0.342...
chroma('black').luminance();        // Returns 0
```

Sources: [docs/index.html:404-411]()

### Luminance Adjustment

Chroma.js also allows adjusting the luminance of a color. The source color is interpolated with black or white until the desired luminance is reached.

```javascript
chroma('hotpink').luminance(0.5);  // Adjusts to 0.5 luminance
chroma('aquamarine').luminance(0.5, 'lab');  // Uses Lab color space for adjustment
```

The second parameter allows specifying the color space for interpolation (default is RGB).

Sources: [docs/index.html:412-423]()

## Color Clipping Detection

When converting colors from one color space to another, some colors fall outside the displayable RGB gamut and need to be "clipped" (adjusted to fit within the RGB range of 0-255).

The `clipped()` method checks if a color has been clipped during conversion to RGB.

```javascript
chroma.hcl(50, 40, 20).clipped();  // Returns false
chroma.hcl(50, 40, 100).clipped(); // Returns true
```

Colors outside the RGB gamut may exist in nature but cannot be displayed on typical RGB monitors. The clipped method helps identify when color space conversions have caused information loss.

Sources: [docs/index.html:521-526]()

## Practical Applications

The color analysis and comparison functions in chroma.js serve several practical applications in design and development:

```mermaid
graph TD
    subgraph "Accessibility Compliance"
        A["Text Readability"]
        B["User Interface Design"]
    end
    
    subgraph "Data Visualization"
        C["Color Palette Selection"]
        D["Perceptual Color Mapping"]
    end
    
    subgraph "Color Science"
        E["Color Matching"]
        F["Color Difference Quantification"]
    end
    
    subgraph "chroma.js Functions"
        G["contrast()"]
        H["contrastAPCA()"]
        I["distance()"]
        J["deltaE()"]
        K["luminance()"]
        L["clipped()"]
    end
    
    G --> A
    H --> A
    G --> B
    H --> B
    I --> C
    J --> C
    K --> C
    I --> D
    J --> D
    K --> D
    I --> E
    J --> E
    J --> F
    L --> D
```

Sources: [docs/index.html:251-286](), [docs/index.html:365-390](), [docs/index.html:404-423]()

### Accessibility Testing

The `contrast()` and `contrastAPCA()` functions enable developers to test their color combinations for accessibility compliance:

```javascript
// Check if text color meets WCAG AA standard (4.5:1)
const meetsCriteriaWCAG = chroma.contrast('textColor', 'backgroundColor') >= 4.5;

// Check if text color meets APCA readability standards
const contrastAPCA = Math.abs(chroma.contrastAPCA('textColor', 'backgroundColor'));
const meetsAPCACriteria = contrastAPCA >= 60; // For body text
```

### Color Palette Creation

When creating color palettes for data visualization, the distance and deltaE functions can help ensure sufficient perceptual difference between colors:

```javascript
// Check if two colors are perceptually distinct
const areDifferent = chroma.deltaE('color1', 'color2') > 10;

// Find the most distinct color from a set
function findDistinctColor(baseColor, candidates) {
    let maxDistance = 0;
    let mostDistinct = null;
    
    for (const candidate of candidates) {
        const distance = chroma.deltaE(baseColor, candidate);
        if (distance > maxDistance) {
            maxDistance = distance;
            mostDistinct = candidate;
        }
    }
    
    return mostDistinct;
}
```

Sources: [docs/src/index.md:340-350](), [docs/src/index.md:377-390]()

## Technical Implementation

The color analysis and comparison functions in chroma.js are implemented as utility methods. They rely on the core color representation and conversion system but are not dependent on other parts of the library.

```mermaid
flowchart TD
    subgraph "Color Analysis System"
        A["contrast.js"] --> B["WCAG Algorithm"]
        C["contrastAPCA.js"] --> D["APCA Algorithm"]
        E["distance.js"] --> F["Euclidean Distance"]
        G["delta-e.js"] --> H["CIE2000 Algorithm"]
    end
    
    subgraph "Core Color System"
        I["Color.js"]
        J["color space conversion"]
    end
    
    A --> I
    C --> I
    E --> I
    G --> I
    A --> J
    C --> J
    E --> J
    G --> J
```

Sources: [index.js:44-48](), [index.umd.js:58-66]()

The analysis functions are imported at the top level of the library and exposed through the main `chroma` object:

```javascript
import contrast from './src/utils/contrast.js';
import contrastAPCA from './src/utils/contrastAPCA.js';
import deltaE from './src/utils/delta-e.js';
import distance from './src/utils/distance.js';

Object.assign(chroma, {
    // ...
    contrast,
    contrastAPCA,
    deltaE,
    distance,
    // ...
});
```

This implementation allows these functions to be used either through the main chroma object or imported directly when using ES modules, enabling tree-shaking for smaller bundle sizes.

Sources: [index.js:44-48](), [index.js:60-81](), [docs/src/index.md:39-52]()

## Summary

Chroma.js provides a comprehensive set of tools for color analysis and comparison:

| Function | Purpose | Return Value | Default Color Space |
|----------|---------|--------------|---------------------|
| `contrast()` | WCAG contrast ratio | 1-21 ratio | N/A (uses RGB luminance) |
| `contrastAPCA()` | APCA contrast assessment | -108 to 106 | N/A (uses RGB luminance) |
| `distance()` | Euclidean distance | Numeric distance | Lab |
| `deltaE()` | Perceptual color difference | 0-100 difference | Lab |
| `luminance()` | Relative brightness | 0-1 value | RGB |
| `clipped()` | RGB gamut checking | Boolean | RGB |

These functions enable developers to:
- Ensure text readability and accessibility compliance
- Measure perceptual differences between colors
- Create effective color palettes for data visualization
- Identify and handle colors outside the displayable RGB gamut

The color analysis and comparison system in chroma.js provides powerful tools that implement established color science algorithms, wrapped in a straightforward API that's easy to use in web development contexts.

---

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [docs/index.html](docs/index.html)
- [docs/libs/chroma-light.cjs](docs/libs/chroma-light.cjs)
- [docs/libs/chroma-light.min.cjs](docs/libs/chroma-light.min.cjs)
- [docs/libs/chroma.cjs](docs/libs/chroma.cjs)
- [docs/libs/chroma.min.cjs](docs/libs/chroma.min.cjs)
- [docs/libs/codemirror/mode/shell/shell.js](docs/libs/codemirror/mode/shell/shell.js)
- [docs/src/footer.inc.html](docs/src/footer.inc.html)
- [docs/src/index.css](docs/src/index.css)
- [docs/src/index.md](docs/src/index.md)
- [index.umd.js](index.umd.js)
- [src/utils/contrastAPCA.js](src/utils/contrastAPCA.js)
- [test/contrast.test.js](test/contrast.test.js)

</details>



The chroma.js documentation system provides interactive API documentation with live code examples, color previews, and responsive design. This page explains how the documentation is structured, generated, and displayed to users. For information about the actual API methods and color functionality, see [API Reference](#5).

## Overview

The chroma.js documentation system combines Markdown content with interactive JavaScript examples that demonstrate the library's functionality. The documentation automatically evaluates code examples and displays their results, including visual previews of colors and gradients.

```mermaid
flowchart TB
    subgraph "Documentation Components"
        A["Markdown Source"] --> B["HTML Documentation"]
        C["Interactive Examples"] --> B
        D["CSS Styling"] --> B
        E["JavaScript Libraries"] --> C
    end

    subgraph "User Interaction"
        B --> F["View Documentation"]
        F --> G["Run Live Examples"]
        G --> H["Visualize Colors"]
        G --> I["Manipulate Parameters"]
        I --> G
    end
```

Sources: [docs/index.html:1-47](), [docs/src/index.md:1-30](), [docs/src/footer.inc.html:1-20]()

## Documentation Structure

The documentation is organized in a hierarchical structure with major API sections and subsections. Each section typically includes explanations, code examples, and visual demonstrations of the API functionality.

### Content Source

The primary documentation content is written in Markdown format, which provides a clean, human-readable source that is then converted to HTML. Code examples are embedded within Markdown code blocks with appropriate language tags.

```mermaid
flowchart LR
    A["index.md"] --> B["HTML Processing"]
    B --> C["index.html"]
    D["footer.inc.html"] --> C
    E["index.css"] --> C
    
    subgraph "Markdown Sections"
        F["API Introduction"]
        G["Color Creation"]
        H["Color Operations"]
        I["Color Scales"]
        J["Color Spaces"]
    end
    
    A --- F
    A --- G
    A --- H
    A --- I
    A --- J
```

Sources: [docs/src/index.md:1-30](), [docs/index.html:10-48]()

### File Organization

The documentation system files are organized in a specific structure:

| Directory/File | Purpose |
|----------------|---------|
| `docs/index.html` | Main documentation page entry point |
| `docs/src/index.md` | Markdown source for documentation content |
| `docs/src/footer.inc.html` | JavaScript for interactive features |
| `docs/src/index.css` | CSS styling for documentation |
| `docs/libs/` | External libraries and dependencies |
| `docs/libs/chroma.min.cjs` | Minified chroma.js used in examples |
| `docs/libs/codemirror/` | CodeMirror code editor library |

Sources: [docs/index.html:1-10](), [docs/src/index.md:1-5](), [docs/src/footer.inc.html:1-7](), [docs/src/index.css:1-10]()

## Interactive Examples System

One of the most distinctive features of the chroma.js documentation is its interactive code examples. These examples allow users to see the results of color operations in real-time and explore different parameter values.

```mermaid
sequenceDiagram
    participant User
    participant CodeMirror as "CodeMirror Editor"
    participant Evaluator as "JavaScript Evaluator"
    participant ChromaJS as "chroma.js Library"
    participant Display as "Result Display"
    
    User->>CodeMirror: Edit code example
    CodeMirror->>Evaluator: Send updated code
    Evaluator->>ChromaJS: Execute code with chroma.js
    ChromaJS->>Evaluator: Return color objects/values
    Evaluator->>Display: Format and display results
    Display->>User: Show color visualizations
```

Sources: [docs/src/footer.inc.html:20-90]()

### Code Execution Pipeline

The interactive example system works through the following process:

1. **Code Entry**: Each code example is wrapped in a CodeMirror editor instance
2. **Automatic Evaluation**: When code changes, it is automatically evaluated
3. **Result Processing**: The results are formatted and processed for display
4. **Visual Rendering**: Colors are displayed with appropriate visual representations
5. **Interactive Controls**: Numeric values can be adjusted with sliders

```mermaid
flowchart LR
    A["Code Block in Markdown"] --> B["CodeMirror Instance"]
    B --> C["JavaScript Evaluation"]
    C --> D["Result Processing"]
    D --> E["DOM Result Rendering"]
    E --> F["Color Visualization"]
    
    subgraph "Result Types"
        G["Color Swatches"]
        H["Gradient Previews"]
        I["Numeric Values"]
        J["Arrays/Objects"]
    end
    
    F --- G
    F --- H
    E --- I
    E --- J
```

Sources: [docs/src/footer.inc.html:37-162]()

### Interactive Features

The documentation implements several interactive features to enhance the learning experience:

1. **Live Color Previews**: Color values (hex, RGB, HSL, etc.) are displayed with their visual representation
2. **Gradient Visualization**: Color scales and gradients are shown with visual previews
3. **Parameter Sliders**: Numeric values can be adjusted with sliders for immediate feedback
4. **Automatic Reevaluation**: Code is automatically reevaluated as changes are made

| Feature | Implementation | Purpose |
|---------|---------------|---------|
| Color Previews | CSS background-color | Shows visual representation of colors |
| Gradient Display | Series of colored spans | Visualizes color scales and transitions |
| Value Sliders | HTML range inputs | Allows interactive parameter adjustment |
| Result Formatting | DOM manipulation | Presents results in readable format |

Sources: [docs/src/footer.inc.html:57-162](), [docs/src/index.css:168-310]()

## Code Syntax Highlighting and Editing

The documentation uses CodeMirror to provide syntax highlighting and a mini code editor for each example. This helps users understand the API usage better and allows them to experiment with the code.

```mermaid
classDiagram
    class CodeMirrorEditor {
        +value: String
        +mode: String
        +lineWrapping: Boolean
        +scrollbarStyle: String
        +initialize()
        +onChange()
        +getDoc()
    }
    
    class ChromaIntegration {
        +evaluateCode()
        +formatResults()
        +visualizeColors()
        +createSliders()
    }
    
    class ResultDisplay {
        +displayResult()
        +renderColors()
        +renderGradients()
        +showNumericValues()
    }
    
    CodeMirrorEditor --> ChromaIntegration: sends code
    ChromaIntegration --> ResultDisplay: sends processed results
    ChromaIntegration ..> "chroma.js Library": uses
```

Sources: [docs/src/footer.inc.html:20-50](), [docs/libs/codemirror/mode/shell/shell.js:1-20]()

### Styling Integration

The documentation system includes careful styling to ensure the code examples and their results are visually appealing and easy to understand. The styling includes:

1. **Code Editor Styling**: Custom CodeMirror themes for code blocks
2. **Result Formatting**: Styled displays for different types of results
3. **Color Visualization**: Visual representation of colors with appropriate contrast
4. **Responsive Design**: Adaptation to different screen sizes

Sources: [docs/src/index.css:130-370]()

## How Chroma Color Visualization Works

The documentation system has specialized handling for color values to provide immediate visual feedback. This is critical for a color library like chroma.js.

```mermaid
flowchart TD
    A["Code Execution"] --> B["Result Identification"]
    B --> C{"Is Color Value?"}
    C -->|Yes| D["Parse Color"]
    C -->|No| E["Standard Display"]
    D --> F["Create Color Swatch"]
    F --> G["Apply Background Color"]
    F --> H["Set Text Color for Contrast"]
    
    subgraph "Color Detection"
        I["Hex String"] --> D
        J["RGB Object"] --> D
        K["Named Color"] --> D
        L["chroma() Object"] --> D
    end
```

Sources: [docs/src/footer.inc.html:63-85](), [docs/src/footer.inc.html:164-190]()

### Color Parsing and Display

When a color value is detected in a result, the documentation system:

1. Parses the color using chroma.js
2. Creates a visual swatch with the appropriate background color
3. Sets a contrasting text color based on the lightness of the background
4. Handles transparency through special CSS

```javascript
// Example of color visualization logic
try {
    if (chroma.valid(val)) {
        const col = chroma(val);
        const l = col.oklch()[0];
        span.attr(
            'style',
            [
                'background-color:' + col.hex(),
                'color:' + (l < 0.7 ? 'white' : 'black'),
                'opacity:' + col.alpha()
            ].join(';')
        );
    }
}
```

Sources: [docs/src/footer.inc.html:174-185]()

## Mobile Responsiveness

The documentation system includes responsive design features that adapt the display for different screen sizes, particularly for mobile devices.

```mermaid
flowchart TB
    A["CSS Media Queries"] --> B["Layout Adaptations"]
    B --> C["Simplified Code Display"]
    B --> D["Adjusted Result Positioning"]
    B --> E["Navigation Menu Changes"]
    
    subgraph "Mobile Adaptations"
        F["Stack Elements Vertically"]
        G["Toggle Menu Button"]
        H["Adjust Font Sizes"]
        I["Simplify CodeMirror View"]
    end
    
    C --- F
    C --- I
    D --- F
    E --- G
    E --- H
```

Sources: [docs/src/index.css:325-385](), [docs/src/footer.inc.html:9-17]()

### Mobile Menu System

For mobile devices, the documentation implements a toggle menu system to conserve screen space:

```javascript
function toggleMenu() {
    const menu = document.querySelector('.toc-container');
    menu.classList.toggle('open');
    menu.addEventListener('click', function (e) {
        if (e.target.tagName === 'A') {
            menu.classList.remove('open');
        }
    });
}
```

Sources: [docs/src/footer.inc.html:9-17](), [docs/src/index.css:325-350]()

## Documentation Content Management

The documentation content is primarily maintained in the `docs/src/index.md` Markdown file, which contains all the API descriptions, examples, and explanations. This approach makes it easier to update and maintain the documentation compared to direct HTML editing.

### Updates and Release Process

When new features are added to chroma.js, the documentation is updated by:

1. Adding new sections to the Markdown file
2. Providing examples that demonstrate the new functionality
3. Updating version numbers and change information
4. Rebuilding the documentation HTML

This process is evident from the changelog entries that correspond to documentation updates.

Sources: [CHANGELOG.md:1-30](), [docs/src/index.md:1-67]()

## Conclusion

The chroma.js documentation system combines straightforward Markdown content with sophisticated interactive features to create an engaging and informative developer experience. By allowing immediate visualization and experimentation with color operations, it helps users understand and effectively use the library's capabilities.

The system serves as both reference documentation and an interactive playground, making it easier for developers to explore color manipulations and understand how different parameters affect the results.

---

# Page: License and Credits

# License and Credits

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [LICENSE](LICENSE)
- [docs/Makefile](docs/Makefile)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [readme.md](readme.md)
- [rollup.config.js](rollup.config.js)

</details>



This document provides comprehensive information about the licensing terms under which chroma.js is distributed and acknowledges the contributors and resources that have made the library possible. For information about the library's functionality and usage, see [Overview](#1).

## License Information

Chroma.js is distributed under dual licensing terms to accommodate both its core functionality and bundled resources.

```mermaid
flowchart TD
    subgraph "Chroma.js Licensing Structure"
        A["Main Project"] --> B["BSD 3-Clause License"]
        A --> C["Bundled Resources"]
        C --> D["ColorBrewer Palettes<br>Apache License 2.0"]
        C --> E["Named Colors<br>X11 Color Names"]
    end
```

Sources: [LICENSE:1-48](), [package.json:82]()

### Main License

Chroma.js is primarily released under the BSD 3-Clause License. This permissive license allows for:

- Redistribution and use in source and binary forms, with or without modification
- Redistribution in binary form must reproduce the copyright notice, conditions list, and disclaimer
- The name of the author (Gregor Aisch) may not be used to endorse derived products without specific permission

**Key Terms**: Free to use, modify, and distribute in both commercial and non-commercial applications, subject to proper attribution.

Sources: [LICENSE:1-28]()

### Bundled Resources Licenses

Chroma.js includes several external resources that carry their own licenses:

1. **ColorBrewer Palettes**: Color schemes from colorbrewer2.org, which are released under the Apache License 2.0
   - Copyright: Cynthia Brewer, Mark Harrower, and The Pennsylvania State University
   
2. **Named Colors**: Color definitions taken from X11 Color Names as defined in the W3C CSS3 Color specification
   - Referenced at http://www.w3.org/TR/css3-color/#svg-color

Sources: [LICENSE:30-53]()

### Historical License Information

Prior to version 0.4, chroma.js was released under the GNU General Public License (GPL). The license change to BSD 3-Clause made the library more accessible for commercial applications.

Sources: [readme.md:106-110]()

## Combined License Declaration

The package.json file declares the combined licensing as:

```
(BSD-3-Clause AND Apache-2.0)
```

This dual license designation ensures proper acknowledgment of all incorporated components.

Sources: [package.json:82]()

## License Integration in Build Process

```mermaid
flowchart LR
    subgraph "Build Process"
        A["rollup.config.js"] --> B["rollup-plugin-license"]
        B --> C["LICENSE file included<br>in distribution bundles"]
        C --> D["dist/chroma.min.cjs"]
        C --> E["dist/chroma-light.min.cjs"]
    end
```

The license information is automatically included in all distribution files through the build process:

1. The Rollup bundler uses the `rollup-plugin-license` plugin
2. This plugin includes the contents of the LICENSE file as a banner comment in all output files
3. This ensures all distributions properly maintain the license information

Sources: [rollup.config.js:39-48]()

## Credits and Acknowledgments

### Main Contributors

Chroma.js was created and is maintained by **Gregor Aisch** (mail@driven-by-data.net, https://vis4.net).

Sources: [package.json:6](), [package.json:12-17](), [readme.md:103-105]()

### External Resources

The library incorporates and acknowledges the following external resources:

1. **ColorBrewer**: Color schemes developed by Cynthia Brewer, Mark Harrower, and The Pennsylvania State University
2. **X11 Color Names**: Standard named colors from W3C CSS3 Color specification

### Similar Libraries and Prior Art

The readme acknowledges similar libraries that either influenced chroma.js or provide similar functionality:

- **Chromatist**: JavaScript color manipulation library
- **GrapeFruit**: Python color manipulation library
- **colors.py**: Python color utility library
- **d3.js**: JavaScript visualization library with color utilities
- **Color Art**: Rust color manipulation library

Sources: [readme.md:93-99]()

## Contributing

The chroma.js project welcomes contributions. Interested contributors can:

- Connect through Discord chat (https://discord.gg/7fgurEqTRe)
- Fork the repository on GitHub
- Submit pull requests with improvements or bug fixes

Sources: [readme.md:65-67](), [readme.md:124-125]()

## License Verification

For verification purposes, the complete license text can be found in the LICENSE file at the root of the repository.

Sources: [LICENSE:1-55]()