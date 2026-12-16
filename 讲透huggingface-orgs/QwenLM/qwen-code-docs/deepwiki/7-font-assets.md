<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/qwen-code-docs · page 7 Font Assets · fetched 2026-11-18 -->

# Font Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [website/public/fonts/Monoton/Monoton-Regular.ttf](website/public/fonts/Monoton/Monoton-Regular.ttf)
- [website/public/fonts/Monoton/OFL.txt](website/public/fonts/Monoton/OFL.txt)
- [website/public/fonts/Orbitron/OFL.txt](website/public/fonts/Orbitron/OFL.txt)
- [website/public/fonts/Orbitron/Orbitron-VariableFont_wght.ttf](website/public/fonts/Orbitron/Orbitron-VariableFont_wght.ttf)
- [website/public/fonts/Orbitron/README.txt](website/public/fonts/Orbitron/README.txt)

</details>



This document catalogs the font files included in the Qwen Code documentation website repository. These static font assets are stored in the `website/public/fonts/` directory and are loaded dynamically by the `FontLoader` component at runtime. For information about the font loading mechanism and how these files are injected into the page, see [Font Loading System](#3.2).

The project includes two primary display typefaces:
- **Orbitron**: A geometric sans-serif font with variable weight support
- **Monoton**: A retro display font with inline styling

These fonts complement the code-focused typefaces (JetBrains Mono and Fira Code) imported via Google Fonts, providing distinctive branding for the documentation site.

---

## Font Asset Directory Structure

The following diagram illustrates the organization of font files within the repository:

```mermaid
graph TD
    PublicFonts["website/public/fonts/"]
    
    OrbitronDir["Orbitron/"]
    MonotonDir["Monoton/"]
    
    OrbitronVar["Orbitron-VariableFont_wght.ttf"]
    OrbitronStatic["static/"]
    OrbitronLicense["OFL.txt"]
    OrbitronReadme["README.txt"]
    
    OrbitronReg["Orbitron-Regular.ttf"]
    OrbitronMed["Orbitron-Medium.ttf"]
    OrbitronSemi["Orbitron-SemiBold.ttf"]
    OrbitronBold["Orbitron-Bold.ttf"]
    OrbitronExtra["Orbitron-ExtraBold.ttf"]
    OrbitronBlack["Orbitron-Black.ttf"]
    
    MonotonFont["Monoton-Regular.ttf"]
    MonotonLicense["OFL.txt"]
    
    PublicFonts --> OrbitronDir
    PublicFonts --> MonotonDir
    
    OrbitronDir --> OrbitronVar
    OrbitronDir --> OrbitronStatic
    OrbitronDir --> OrbitronLicense
    OrbitronDir --> OrbitronReadme
    
    OrbitronStatic --> OrbitronReg
    OrbitronStatic --> OrbitronMed
    OrbitronStatic --> OrbitronSemi
    OrbitronStatic --> OrbitronBold
    OrbitronStatic --> OrbitronExtra
    OrbitronStatic --> OrbitronBlack
    
    MonotonDir --> MonotonFont
    MonotonDir --> MonotonLicense
```

**Sources:** [website/public/fonts/Orbitron/README.txt:1-69](), [website/public/fonts/Monoton/OFL.txt:1-95](), [website/public/fonts/Orbitron/OFL.txt:1-94]()

---

## Font Asset Overview

| Font Family | Format | Weights Available | Variable Font | File Size Type | Primary Use |
|-------------|--------|-------------------|---------------|----------------|-------------|
| Orbitron | TrueType (.ttf) | Regular, Medium, SemiBold, Bold, ExtraBold, Black | Yes | Variable + 6 static | UI elements, headings |
| Monoton | TrueType (.ttf) | Regular only | No | Static | Display/decorative text |

Both font families are licensed under the **SIL Open Font License (OFL) Version 1.1**, which permits free use, modification, and distribution with proper attribution.

**Sources:** [website/public/fonts/Orbitron/README.txt:1-14](), [website/public/fonts/Monoton/OFL.txt:1-10]()

---

## Font Loading Integration

The following diagram shows how these static font assets integrate with the dynamic font loading system:

```mermaid
graph LR
    FontAssets["Font Assets<br/>/public/fonts/"]
    FontLoader["FontLoader Component<br/>website/app/components/FontLoader.tsx"]
    AssetPath["Asset Path Resolution<br/>basePath detection"]
    
    OrbitronFiles["Orbitron-VariableFont_wght.ttf<br/>+ static/*.ttf"]
    MonotonFiles["Monoton-Regular.ttf"]
    
    ClientInjection["Client-side @font-face injection"]
    Browser["Browser Font Rendering"]
    
    FontAssets --> OrbitronFiles
    FontAssets --> MonotonFiles
    
    OrbitronFiles --> AssetPath
    MonotonFiles --> AssetPath
    
    AssetPath --> FontLoader
    FontLoader --> ClientInjection
    ClientInjection --> Browser
    
    EnvCheck["NODE_ENV check<br/>production vs development"]
    BasePath["/qwen-code-docs (production)<br/>vs / (development)"]
    
    FontLoader --> EnvCheck
    EnvCheck --> BasePath
    BasePath --> AssetPath
```

The `FontLoader` component constructs font file URLs by detecting the environment and prepending the appropriate base path (`/qwen-code-docs` for GitHub Pages deployment). It then injects `@font-face` rules referencing these font files into the document head.

**Sources:** [website/public/fonts/Orbitron/README.txt:9-10](), [website/public/fonts/Monoton/Monoton-Regular.ttf:1]() (binary reference)

---

## License Compliance

Both font families are distributed under the **SIL Open Font License (OFL) Version 1.1**, which requires the following:

### Key License Requirements

| Requirement | Details |
|-------------|---------|
| **Attribution** | Copyright notices must be preserved |
| **Reserved Font Names** | "Orbitron" and "Monoton" cannot be used for derivative works without permission |
| **Distribution** | Font software must remain under OFL; cannot be sold standalone |
| **Modification** | Modifications are permitted but must include original copyright notice |
| **No Warranty** | Fonts provided "AS IS" without warranties |

### Copyright Attributions

- **Orbitron**: Copyright 2018 The Orbitron Project Authors (https://github.com/theleagueof/orbitron)
- **Monoton**: Copyright (c) 2011 by vernon adams (vern@newtypography.co.uk)

The full license text is available in the `OFL.txt` files within each font directory.

**Sources:** [website/public/fonts/Orbitron/OFL.txt:1-94](), [website/public/fonts/Monoton/OFL.txt:1-95]()

---

## Font Technical Specifications

### File Format Details

Both font families use the **TrueType (.ttf)** format, which provides:
- Cross-platform compatibility (Windows, macOS, Linux)
- Support for web font usage via `@font-face`
- Scalability without quality loss (vector-based)
- Hinting for optimal screen rendering

### Orbitron Variable Font Axis

The Orbitron variable font includes a single axis:

| Axis | Code | Range | Description |
|------|------|-------|-------------|
| Weight | `wght` | 400-900 | Interpolates between Regular (400) and Black (900) |

This variable font file (`Orbitron-VariableFont_wght.ttf`) allows selecting any weight value within the range, not just the predefined static weights. Applications that support variable fonts can access intermediate weight values (e.g., 450, 575, 725).

**Sources:** [website/public/fonts/Orbitron/README.txt:1-14]()

---

## Static Font Weight Mapping

For applications that do not support variable fonts, Orbitron provides six static font files:

| Static File | CSS font-weight | Numeric Weight | Use Case |
|-------------|-----------------|----------------|----------|
| Orbitron-Regular.ttf | normal | 400 | Body text, default UI |
| Orbitron-Medium.ttf | 500 | 500 | Emphasized text |
| Orbitron-SemiBold.ttf | 600 | 600 | Subheadings |
| Orbitron-Bold.ttf | bold | 700 | Headings, strong emphasis |
| Orbitron-ExtraBold.ttf | 800 | 800 | Large headings |
| Orbitron-Black.ttf | 900 | 900 | Display text, hero sections |

The Monoton font provides only a single weight (Regular), suitable for its decorative display purpose.

**Sources:** [website/public/fonts/Orbitron/README.txt:15-20]()

---

## Browser Support Considerations

### Variable Font Support

The Orbitron variable font is supported in:
- Chrome 62+
- Firefox 62+
- Safari 11+
- Edge 17+

For older browsers, the static font files serve as fallbacks. The `FontLoader` component does not include explicit fallback logic; it relies on the browser's native font handling to use available formats.

### Font Loading Strategy

The font files are loaded asynchronously after page hydration to avoid blocking initial page render. The `FontLoader` component injects fonts client-side using a `useEffect` hook, ensuring they are available for dynamic content without impacting First Contentful Paint (FCP) metrics.

**Sources:** [website/public/fonts/Orbitron/README.txt:12-14](), [website/public/fonts/Orbitron/README.txt:30-46]()

---

## Usage in Codebase

These font assets are referenced by the `FontLoader` component, which constructs `@font-face` declarations dynamically. The component builds font URLs by:

1. Detecting the environment (`NODE_ENV`)
2. Setting the base path (`/qwen-code-docs` for production, `/` for development)
3. Constructing full paths to font files (e.g., `${basePath}/fonts/Orbitron/Orbitron-VariableFont_wght.ttf`)
4. Injecting `<style>` elements with `@font-face` rules into the document head

This approach allows the fonts to be served as static assets by GitHub Pages while maintaining proper paths in both development and production environments.

**Sources:** [website/public/fonts/Orbitron/README.txt:1-14](), [website/public/fonts/Monoton/OFL.txt:1-2]()

---

