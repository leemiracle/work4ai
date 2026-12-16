<!-- source: DeepWiki mcp.deepwiki.com · repo corkami/pics · extra page Peace Flag Posters · fetched 2026-11-16 -->

# Peace Flag Posters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [posters/PeaceFlag/arabic.pdf](posters/PeaceFlag/arabic.pdf)
- [posters/PeaceFlag/arabic.png](posters/PeaceFlag/arabic.png)
- [posters/PeaceFlag/arabic.svg](posters/PeaceFlag/arabic.svg)
- [posters/PeaceFlag/english.pdf](posters/PeaceFlag/english.pdf)
- [posters/PeaceFlag/english.png](posters/PeaceFlag/english.png)
- [posters/PeaceFlag/english.svg](posters/PeaceFlag/english.svg)
- [posters/PeaceFlag/farsi.pdf](posters/PeaceFlag/farsi.pdf)
- [posters/PeaceFlag/farsi.png](posters/PeaceFlag/farsi.png)
- [posters/PeaceFlag/farsi.svg](posters/PeaceFlag/farsi.svg)
- [posters/PeaceFlag/french.pdf](posters/PeaceFlag/french.pdf)

</details>



## Purpose and Scope

This document describes the Peace Flag localization project, a collection of peace symbol designs available in multiple languages within the corkami/pics repository. These posters maintain a consistent visual design while adapting text for different languages and writing systems. For information about other poster types, see [Comics Posters](#3.1.1) or the parent [Posters Collection](#3.1).

Sources: [posters/PeaceFlag/farsi.svg:1-49](), [posters/PeaceFlag/english.svg:1-59]()

## Overview

The Peace Flag Posters feature a minimalist peace symbol design on a white background. The symbol consists of a circle with the classic peace sign (circle with an inverted Y-shape inside). Each variant uses the same visual design with text in different languages.

### Available Formats and Languages

```mermaid
graph TD
    PF["Peace Flag Collection"] --> Formats
    PF --> Languages
    
    Formats --> SVG["SVG Format\n(Vector Graphics)"]
    Formats --> PNG["PNG Format\n(Raster Graphics)"]
    Formats --> PDF["PDF Format\n(Printable Document)"]
    
    Languages --> EN["English"]
    Languages --> FA["Farsi/Persian"]
    Languages --> AR["Arabic"]
    Languages --> FR["French"]
    
    EN --- SVG
    EN --- PNG
    
    FA --- SVG
    FA --- PNG
    FA --- PDF
    
    AR --- PNG
    AR --- PDF
    
    FR --- PDF
```

The Peace Flag design is available in multiple file formats across several languages:

| Language | SVG | PNG | PDF |
|----------|:---:|:---:|:---:|
| English  | ✓   | ✓   | -   |
| Farsi    | ✓   | ✓   | ✓   |
| Arabic   | -   | ✓   | ✓   |
| French   | -   | -   | ✓   |

Sources: [posters/PeaceFlag/farsi.svg:1](), [posters/PeaceFlag/farsi.png:1](). [posters/PeaceFlag/farsi.pdf:1](), [posters/PeaceFlag/english.svg:1](), [posters/PeaceFlag/english.png:1](), [posters/PeaceFlag/arabic.png:1](), [posters/PeaceFlag/arabic.pdf:1](), [posters/PeaceFlag/french.pdf:1]()

## Technical Details

### Dimensions and Structure

```mermaid
graph TD
    SVG["SVG Document (504×304)"] --> META["Metadata"]
    SVG --> LAYER["Main Layer\n(g element)"]
    
    LAYER --> BG["Background\n(white rectangle)"]
    LAYER --> PEACE["Peace Symbol"]
    LAYER --> TEXT["Language Text"]
    
    PEACE --> CIRCLE["Circle Element\n(r=106)"]
    PEACE --> PATHS["Path Elements\n(vertical + diagonal lines)"]
    
    BG --> RECT["Rectangle\n(width=500, height=300)"]
    
    TEXT --> FONT["Font Properties"]
    TEXT --> CONTENT["Language-specific\nText Content"]
```

All Peace Flag SVGs follow a consistent structure:

- **Canvas dimensions**: 504×304 pixels
- **Main elements**:
  - Background rectangle (width=500, height=300)
  - Peace symbol (circle with radius≈106 units plus internal paths)
  - Language-specific text
- **SVG namespaces**: Standard SVG, Dublin Core, Creative Commons, RDF

Sources: [posters/PeaceFlag/farsi.svg:2-48](). [posters/PeaceFlag/english.svg:2-58]()

### SVG Implementation Details

The SVG implementation consists of several key components:

1. **Document setup**:
   ```xml
   <svg xmlns="http://www.w3.org/2000/svg" width="504" height="304">
   ```

2. **Background layer**: A white rectangle that fills the canvas
   ```xml
   <rect width="500" height="300" fill="#ffffff" />
   ```

3. **Peace symbol**: Constructed from a circle and path elements
   ```xml
   <circle cx="125" cy="125" r="106" fill="#ffffff" stroke="#000000" />
   <path d="m 125,19 0,212 m 0,-106 -75,75 m 75,-75 75,75" />
   ```

4. **Text layer**: Contains language-specific text elements with positioning and font properties

In the English version, the peace symbol is represented using a circle with internal paths creating the classic peace sign. The Farsi version follows a similar structure but includes different text paths for the Farsi characters.

Sources: [posters/PeaceFlag/farsi.svg:26-48](). [posters/PeaceFlag/english.svg:26-58]()

### Peace Symbol Construction

The peace symbol consists of two main components:

1. **Outer circle**: 
   - Circle element with radius 106 units
   - Stroke style: black with width 21 units
   - Fill style: white

2. **Internal lines**:
   - Vertical line from top to bottom of circle
   - Two diagonal lines forming the inverted Y-shape
   - Same stroke style as the circle

The symbol is centered within the poster, with text elements positioned around it.

Sources: [posters/PeaceFlag/english.svg:44-58]()

### Language Text Implementation

Language text is implemented differently based on the writing system:

#### Farsi Implementation
The Farsi version uses a complex text path structure to render right-to-left text properly:

```xml
<g id="text4161" style="font-style:normal;font-variant:normal;font-weight:normal;
font-stretch:normal;font-size:53.77731705px;line-height:100%;
font-family:'Arabic Typesetting';-inkscape-font-specification:'Arabic Typesetting';
text-align:end;letter-spacing:0px;word-spacing:0px;text-anchor:end;
fill:#000000;fill-opacity:1;stroke:none">
```

The text paths are then specified as a series of SVG path elements that form the characters.

Sources: [posters/PeaceFlag/farsi.svg:54-128]() 

#### English Implementation
The English version uses standard SVG text elements positioned appropriately on the canvas:

```xml
<g id="text2987" style="font-style:normal;font-variant:normal;font-weight:normal;
font-stretch:normal;font-size:32px;line-height:170.00000477%;
font-family:'Amiri Quran';-inkscape-font-specification:'Amiri Quran';
text-align:end;letter-spacing:0px;word-spacing:0px;text-anchor:end;
fill:#ff00ff;fill-opacity:1;stroke:none">
```

Sources: [posters/PeaceFlag/english.svg:64-79]()

## File Format Conversion

```mermaid
graph LR
    SVG["SVG Source Files"] --> PNG["PNG Export\n(Raster Graphics)"]
    SVG --> PDF["PDF Export\n(Printable Document)"]
    
    SVG --> EDIT["Editing/Modifications"]
    PNG --> WEB["Web Display"]
    PDF --> PRINT["Printing"]
```

The different file formats serve specific purposes:

- **SVG files**: Source files for editing and modifications
- **PNG files**: Rasterized versions for web display
- **PDF files**: Optimized for printing

The conversion from SVG to PNG and PDF maintains the visual design while adapting it to the requirements of each format.

Sources: [posters/PeaceFlag/farsi.svg:1](). [posters/PeaceFlag/farsi.png:1](). [posters/PeaceFlag/farsi.pdf:1]()

## Usage Considerations

- **SVG files** provide maximum flexibility for modification and scaling
- **PNG files** are suitable for web display and situations requiring raster graphics
- **PDF files** are optimized for printing and distribution

Each language variant maintains the core peace symbol design while accommodating the specific characteristics of the language's writing system.

Sources: [posters/PeaceFlag/farsi.svg:1-49](). [posters/PeaceFlag/english.svg:1-59]()

---

