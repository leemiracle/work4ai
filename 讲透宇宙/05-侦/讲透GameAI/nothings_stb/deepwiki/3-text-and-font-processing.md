<!-- source: DeepWiki mcp.deepwiki.com · repo nothings/stb · page 3 Text and Font Processing · fetched 2026-11-12 -->

# Text and Font Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- stb_divide.h
- stb_rect_pack.h
- stb_textedit.h
- stb_truetype.h

</details>



The STB library offers a comprehensive set of tools for text and font processing, enabling developers to handle TrueType fonts, generate glyphs, create texture atlases, and implement text editing widgets. This page documents the core text and font processing functionality available in the STB libraries, including font parsing, glyph rendering, and text editing capabilities.

For image processing functionality, see [Image Processing](#2). For audio processing, see [Audio Processing](#4).

## Overview

The text and font processing system in STB consists of three primary components:

1.  **TrueType Font Processing** (`stb_truetype.h`) - Parsing, extracting metrics, and rendering glyphs from TrueType and OpenType font files.
2.  **Rectangle Packing** (`stb_rect_pack.h`) - Efficiently organizing glyphs into texture atlases using the Skyline Bottom-Left algorithm.
3.  **Text Editing** (`stb_textedit.h`) - A state management engine for building text input controls with cursor, selection, and undo/redo capabilities.

### System Architecture

The following diagram illustrates the relationship between the font parsing logic, the packing utilities, and the text state management.

```mermaid
graph TD
    subgraph "Text and Font Processing System"
        TTF["TrueType/OpenType File"] --> stb_truetype["stb_truetype.h<br/>stbtt_fontinfo"]
        
        stb_truetype --> Metrics["stbtt_GetFontVMetrics<br/>stbtt_GetCodepointHMetrics"]
        stb_truetype --> Glyphs["stbtt_GetCodepointBitmap<br/>Rasterization"]
        stb_truetype --> SDF["stbtt_GetCodepointSDF<br/>Signed Distance Fields"]
        
        stb_truetype --> stb_rect_pack["stb_rect_pack.h<br/>stbrp_pack_rects"]
        stb_rect_pack --> TextureAtlas["stbtt_pack_context<br/>Glyph Texture Atlas"]
        
        UserInput["User Input"] --> stb_textedit["stb_textedit.h<br/>STB_TexteditState"]
        stb_textedit --> TextState["stb_textedit_key<br/>stb_textedit_click"]
        
        Metrics --> TextRendering["Final Text<br/>Rendering"]
        Glyphs --> TextRendering
        TextureAtlas --> TextRendering
        SDF --> TextRendering
        TextState --> TextRendering
    end
```

Sources: [stb_truetype.h:13-24](), [stb_textedit.h:4-14](), [stb_rect_pack.h:4-15]().

## TrueType Font Processing (stb_truetype.h)

The `stb_truetype.h` library provides full-featured font processing capabilities. It handles TrueType (`.ttf`) and OpenType (`.otf`) formats, including CFF (Type 2) charstrings and TrueType collections (`.ttc`) [stb_truetype.h:73-74]().

For details, see [TrueType Font Processing (stb_truetype)](#3.1).

### Core Capabilities
- **Parsing**: Initialize font info via `stbtt_InitFont` [stb_truetype.h:116-116]().
- **Metrics**: Query vertical metrics (ascent, descent, lineGap) [stb_truetype.h:127-129]() and horizontal metrics (advance, leftSideBearing) [stb_truetype.h:126-126]().
- **Rasterization**: Render glyphs to 8-bit bitmaps [stb_truetype.h:121-122]() or generate Signed Distance Fields (SDF) for high-quality scaling [stb_truetype.h:18-18]().
- **Packing**: Use the "Improved 3D API" (`stbtt_PackBegin`, `stbtt_PackFontRanges`) to generate optimized texture atlases with oversampling support [stb_truetype.h:107-113]().

Sources: [stb_truetype.h:13-18](), [stb_truetype.h:104-137]().

## Rectangle Packing (stb_rect_pack.h)

The `stb_rect_pack.h` library provides a specialized 2D bin packing algorithm. While it is a general-purpose tool, it is the primary engine behind `stb_truetype`'s texture atlas generation [stb_rect_pack.h:13-15]().

For details, see [Rectangle Packing (stb_rect_pack)](#3.3).

### Key Features
- **Algorithm**: Implements the Skyline Bottom-Left algorithm [stb_rect_pack.h:24-24]().
- **Context**: Uses `stbrp_context` and `stbrp_node` for state management without internal memory allocations [stb_rect_pack.h:175-192]().
- **Heuristics**: Supports different strategies like `STBRP_HEURISTIC_Skyline_BL_sortHeight` and `STBRP_HEURISTIC_Skyline_BF_sortHeight` [stb_rect_pack.h:162-167]().

Sources: [stb_rect_pack.h:1-28](), [stb_rect_pack.h:90-113](), [stb_rect_pack.h:130-150]().

## Text Editing (stb_textedit.h)

The `stb_textedit.h` library implements the logic for a multi-line text-editing widget. It maps user inputs (keyboard/mouse) to string modifications and state updates [stb_textedit.h:4-8]().

For details, see [Text Editing (stb_textedit)](#3.2).

### Key Features
- **State Management**: Encapsulates cursor position, selection, and undo/redo history in `STB_TexteditState` [stb_textedit.h:74-76]().
- **Abstraction**: Requires the user to define macros for string manipulation, such as `STB_TEXTEDIT_INSERTCHARS` and `STB_TEXTEDIT_DELETECHARS` [stb_textedit.h:138-140]().
- **Layout Interaction**: Communicates with the application's layout engine via `STB_TEXTEDIT_LAYOUTROW` to handle word-wrapping and multi-line navigation [stb_textedit.h:126-127]().

Sources: [stb_textedit.h:4-15](), [stb_textedit.h:64-112]().

## Integration and Usage Patterns

### Font Rendering Pipeline

The typical workflow for text rendering involves coordinating font parsing, packing, and state management. The following sequence shows how `stb_truetype` interacts with the packing library.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant TT as "stb_truetype.h"
    participant RP as "stb_rect_pack.h"
    participant TE as "stb_textedit.h"
    
    App->>TT: stbtt_InitFont()
    App->>TT: stbtt_PackBegin()
    TT->>RP: stbrp_init_target()
    App->>TT: stbtt_PackFontRanges()
    TT->>RP: stbrp_pack_rects()
    TT->>TT: Render glyphs to bitmap
    App->>TT: stbtt_PackEnd()
    
    Note over App,TE: Interactive Loop
    
    App->>TE: stb_textedit_key() / stb_textedit_click()
    TE-->>App: STB_TexteditState (cursor/selection)
    App->>TT: stbtt_GetPackedQuad()
    TT-->>App: Quad UVs & Positions
    App->>App: Render to Screen
```

Sources: [stb_truetype.h:104-113](), [stb_rect_pack.h:90-91](), [stb_rect_pack.h:130-131]().

## Performance and Security

- **No Security Guarantee**: `stb_truetype` does not perform range checking on file offsets and is not suitable for untrusted font files [stb_truetype.h:6-11]().
- **Memory Management**: Both `stb_rect_pack` and `stb_textedit` avoid runtime allocations, using caller-provided buffers or fixed-size internal arrays [stb_rect_pack.h:21-21](), [stb_textedit.h:27-27]().
- **Integer Division**: For mathematically consistent coordinate calculations in layout, `stb_divide.h` provides floor and Euclidean division modes to ensure fixed-size buckets [stb_divide.h:41-48]().

Sources: [stb_truetype.h:6-11](), [stb_rect_pack.h:21-21](), [stb_textedit.h:27-27](), [stb_divide.h:59-65]().

---

