<!-- source: DeepWiki mcp.deepwiki.com · repo Immediate-Mode-UI/Nuklear · page 5 Font System · fetched 2026-11-12 -->

# Font System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- example/stb_image.h
- nuklear.h
- src/CHANGELOG
- src/nuklear.h
- src/nuklear_buffer.c
- src/nuklear_color.c
- src/nuklear_combo.c
- src/nuklear_draw.c
- src/nuklear_font.c
- src/nuklear_internal.h
- src/nuklear_layout.c
- src/nuklear_popup.c
- src/nuklear_string.c
- src/nuklear_style.c
- src/nuklear_widget.c
- src/nuklear_window.c

</details>



The Font System in Nuklear provides functionality for text rendering, font management, and glyph handling within the immediate mode GUI library. It includes support for custom fonts, font atlases, TTF font baking, and Unicode text rendering. This page documents the core components of the font system, their relationships, and how to utilize them in your application.

For information about text editing widgets, see the Widgets and UI Elements page instead.

## Overview

Nuklear's font system is designed to be flexible, supporting multiple approaches to font handling:

1. Using the built-in default font (when `NK_INCLUDE_DEFAULT_FONT` is defined)
2. Loading custom fonts from TTF files (when `NK_INCLUDE_FONT_BAKING` is defined) 
3. Implementing custom font rendering through callbacks

The font system centers around font atlases, which are textures containing all glyphs from one or more fonts, packed efficiently to minimize texture space.

```mermaid
graph TD
    A["Font System"] --> B["Font Atlas"]
    B --> C["Font Baking<br>NK_INCLUDE_FONT_BAKING"]
    B --> D["Default Font<br>NK_INCLUDE_DEFAULT_FONT"]
    
    C --> E["TTF Loading<br>stb_truetype.h"]
    C --> F["Glyph Packing<br>stb_rect_pack.h"]
    
    B --> G["Custom Font"]
    G --> H["User Font Callbacks"]
```

Sources: [nuklear.h:104-107](), [src/nuklear_font.c:4-21]()

## Core Components

The font system consists of several interrelated structures that work together to manage and render text:

```mermaid
classDiagram
    class nk_user_font {
        width(handle, h, text, len): float
        height: float
        userdata: nk_handle
        texture: nk_handle
        query(handle, h, glyph, codepoint, next_codepoint)
    }
    
    class nk_font {
        info: nk_baked_font
        scale: float
        glyphs: nk_font_glyph*
        fallback: nk_font_glyph*
        fallback_codepoint: nk_rune
        texture: nk_handle
        config: nk_font_config*
        handle: nk_user_font
    }
    
    class nk_font_atlas {
        pixel: void*
        tex_width: int
        tex_height: int
        permanent: nk_allocator
        temporary: nk_allocator
        custom: nk_recti
        cursors: nk_cursor[NK_CURSOR_COUNT]
        glyph_count: int
        glyphs: nk_font_glyph*
        fonts: nk_font*
        config: nk_font_config*
        font_num: int
    }
    
    class nk_font_glyph {
        codepoint: nk_rune
        xadvance: float
        x0,y0,x1,y1: float
        w,h: float
        u0,v0,u1,v1: float
    }
    
    nk_font_atlas *-- nk_font : contains
    nk_font *-- nk_font_glyph : contains
    nk_font --> nk_user_font : exposes
```

Sources: [nuklear.h:465](), [src/nuklear_font.c:28-48](), [src/nuklear_font.c:445-562]()

### Key Structures

1. **nk_user_font**: The main interface between the application and Nuklear's text rendering system
2. **nk_font_atlas**: Container for multiple fonts that manages the texture atlas
3. **nk_font**: Internal representation of a font with all its metrics and glyphs
4. **nk_font_glyph**: Contains data for a single character glyph including position, size, and texture coordinates

## Font Atlas Usage

The font atlas is the central component for managing fonts in Nuklear. It stores one or more fonts in a shared texture. Here's the typical workflow for setting up and using fonts:

```mermaid
sequenceDiagram
    participant App as Application
    participant Atlas as nk_font_atlas
    participant CTX as nk_context
    participant GPU as GPU (Your Renderer)
    
    App->>Atlas: nk_font_atlas_init()
    App->>Atlas: nk_font_atlas_begin()
    
    Note over App,Atlas: Add one or more fonts
    App->>Atlas: nk_font_atlas_add() or nk_font_atlas_add_default()
    
    App->>Atlas: nk_font_atlas_end()
    Atlas-->>App: Return atlas image
    
    App->>GPU: Upload atlas image as texture
    
    App->>Atlas: Set texture handle in atlas
    
    Note over App,CTX: Use atlas when initializing Nuklear context
    App->>CTX: nk_init_xxx(ctx, font->handle)
```

Sources: [src/nuklear_font.c:116-147](), [src/nuklear_font.c:148-161](), [src/nuklear_font.c:534-562]()

### Basic Font Atlas Setup

Here's how to set up a font atlas with the default font:

```c
struct nk_font_atlas atlas;
// Initialize the atlas
nk_font_atlas_init(&atlas, &your_allocator);

// Begin adding fonts
nk_font_atlas_begin(&atlas);

// Add the default font
struct nk_font *default_font = nk_font_atlas_add_default(&atlas, 13.0f, NULL);

// Finish the atlas and generate the texture data
const void *image_data = nk_font_atlas_bake(&atlas, &width, &height, NK_FONT_ATLAS_RGBA32);

// Upload texture to your rendering backend and get a handle
your_texture_handle = your_texture_upload_function(image_data, width, height);

// Tell the atlas about the texture
nk_font_atlas_end(&atlas, nk_handle_id(your_texture_handle), NULL);

// Use the font when initializing Nuklear context
nk_init_xxx(&ctx, &default_font->handle);
```

Sources: [nuklear.h:104-106](), [src/nuklear_font.c:27-42]()

## Font Baking

Font baking is the process of converting TTF fonts into a texture atlas containing rendered glyphs. This is enabled with the `NK_INCLUDE_FONT_BAKING` define.

```mermaid
flowchart TD
    A["Load TTF File"] --> B["nk_font_atlas_add"]
    B --> C["nk_font_bake_pack"]
    C --> D["Calculate Atlas Size"]
    D --> E["Allocate Atlas Memory"]
    E --> F["nk_font_bake"]
    F --> G["Render Glyphs to Atlas"]
    G --> H["Process Font Metrics"]
    H --> I["Return Font"]
```

Sources: [src/nuklear_font.c:10-22](), [src/nuklear_font.c:162-279](), [src/nuklear_font.c:280-392]()

### Adding a Custom TTF Font

To add a custom TTF font to your atlas:

```c
// Load TTF file data into memory
FILE *file = fopen("your_font.ttf", "rb");
fseek(file, 0, SEEK_END);
size_t file_size = ftell(file);
fseek(file, 0, SEEK_SET);
char *font_data = malloc(file_size);
fread(font_data, file_size, 1, file);
fclose(file);

// Configure the font
struct nk_font_config config = nk_font_config(15.0f); // 15 pixel height
config.range = nk_font_default_glyph_ranges(); // Basic Latin characters

// Add the font to the atlas
struct nk_font *custom_font = nk_font_atlas_add_from_memory(&atlas, font_data, file_size, 15.0f, &config);

// Continue with baking and ending the atlas as shown in the previous example
```

Sources: [src/nuklear_font.c:162-279](), [src/nuklear_font.c:280-392]()

## Glyph Ranges

Nuklear provides several predefined glyph ranges that define which Unicode characters a font should support:

| Function Name | Purpose | Unicode Range |
|---------------|---------|---------------|
| `nk_font_default_glyph_ranges()` | Basic Latin characters | 0x0020 - 0x00FF |
| `nk_font_chinese_glyph_ranges()` | Latin + Chinese/Japanese/Korean | Multiple ranges |
| `nk_font_cyrillic_glyph_ranges()` | Latin + Cyrillic | 0x0020 - 0x00FF, 0x0400 - 0x052F, etc. |
| `nk_font_korean_glyph_ranges()` | Latin + Korean Hangul | 0x0020 - 0x00FF, 0x3131 - 0x3163, 0xAC00 - 0xD79D |

Sources: [src/nuklear_font.c:74-115]()

## Font Finding and Text Measurement

Once fonts are set up, Nuklear provides functions to find glyphs and measure text:

1. `nk_font_find_glyph`: Finds a glyph by Unicode codepoint
2. `nk_font_text_width`: Calculates the width of text when rendered with the font

```mermaid
flowchart LR
    A["Text"] --> B["nk_font_text_width"]
    B --> C["Calculate width by summing each glyph"]
    C --> D1["nk_utf_decode"] 
    C --> D2["nk_font_find_glyph"]
    D2 --> E["Return glyph"]
    E --> F["Sum glyph.xadvance * scale"]
```

Sources: [src/nuklear_font.c:446-477](), [src/nuklear_font.c:506-533]()

## Integration with Rendering Backends

Nuklear doesn't render fonts directly but provides all necessary information for backend renderers. When using the vertex buffer output, Nuklear queries font glyphs via the `nk_font_query_font_glyph` function, which provides vertex/texture information for rendering.

```mermaid
sequenceDiagram
    participant App as Application
    participant Nuklear as Nuklear Context
    participant Font as nk_font
    participant Backend as Rendering Backend
    
    App->>Nuklear: Define UI (with text elements)
    Nuklear->>Font: Query text dimensions (nk_font_text_width)
    Nuklear->>Font: Query glyph data (nk_font_find_glyph)
    Nuklear->>Nuklear: Generate draw commands
    App->>Nuklear: nk_convert() to generate vertices
    Nuklear->>Font: nk_font_query_font_glyph() for each character
    App->>Backend: Render vertices using font atlas texture
```

Sources: [src/nuklear_font.c:478-505]()

## Default Font

When `NK_INCLUDE_DEFAULT_FONT` is defined, Nuklear includes ProggyClean.ttf (12px) as a built-in font, allowing applications to use the library without providing their own font.

```c
// Simple default font usage
struct nk_font_atlas atlas;
nk_font_atlas_init_default(&atlas);
nk_font_atlas_begin(&atlas);
struct nk_font *default_font = nk_font_atlas_add_default(&atlas, 13.0f, NULL);
// Continue with baking the atlas...
```

Sources: [nuklear.h:106](), [src/nuklear_font.c:564-583]()

## Performance Considerations

- Font baking is typically performed once during initialization, not during rendering
- The font atlas texture should be uploaded to GPU memory for efficient rendering
- For larger Unicode ranges, atlas size increases significantly

## Conclusion

Nuklear's font system provides a flexible approach to text rendering in immediate mode GUIs. By understanding the font atlas, font baking process, and glyph management, you can efficiently render text in various languages and styles within your Nuklear application.

---

