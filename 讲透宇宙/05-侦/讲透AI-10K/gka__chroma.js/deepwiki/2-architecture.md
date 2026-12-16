<!-- source: DeepWiki mcp.deepwiki.com · repo gka/chroma.js · page 2 Architecture · fetched 2026-11-19 -->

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

