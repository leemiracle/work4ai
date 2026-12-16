<!-- source: DeepWiki mcp.deepwiki.com · repo ocornut/imgui · page 4 Font System · fetched 2026-11-12 -->

# Font System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/FAQ.md
- docs/FONTS.md
- imgui_draw.cpp
- imgui_tables.cpp

</details>



## Purpose and Scope

The Font System handles all aspects of loading, rasterizing, and rendering text in Dear ImGui. This includes managing font sources (TTF/OTF files), rasterizing glyphs into texture atlases, supporting multiple fonts and sizes, and coordinating texture uploads with renderer backends.

For integration and basic usage examples, see [Getting Started](#5.1). For backend-specific texture management, see [Backend System](#3). For text rendering details, see [Drawing System](#2.4).

---

## Architecture Overview

The Font System operates as a pipeline from font source files to GPU textures, with major architectural improvements introduced in v1.92 (June 2025) that enable dynamic glyph loading and multi-size support.

#### Font System Component Relationships

```mermaid
graph TB
    subgraph "Application Layer"
        AppCode["Application Code"]
        AddFont["AddFontFromFileTTF()<br/>AddFontFromMemoryTTF()"]
    end
    
    subgraph "Font Management Layer"
        Atlas["ImFontAtlas<br/>(Font Atlas Manager)"]
        Font["ImFont<br/>(Font Source)"]
        FontBaked["ImFontBaked<br/>(Rasterized at Specific Size)"]
        Config["ImFontConfig<br/>(Configuration)"]
    end
    
    subgraph "Rasterization Layer"
        Loader["ImFontLoader Interface"]
        STB["STB TrueType Backend<br/>imstb_truetype.h<br/>(Default)"]
        FreeType["FreeType Backend<br/>imgui_freetype.cpp<br/>(Optional, Higher Quality)"]
    end
    
    subgraph "Texture Management Layer"
        TexData["ImTextureData<br/>(Pixel Storage + Status)"]
        TexRef["ImTextureRef"]
    end
    
    subgraph "Renderer Backend Layer"
        Backend["Renderer Backend<br/>UpdateTexture()"]
        GPU["GPU Texture"]
    end
    
    AppCode -->|"1. Configure + Load"| AddFont
    AddFont -->|"Creates"| Config
    AddFont -->|"Adds to"| Atlas
    Atlas -->|"Owns"| Font
    Atlas -->|"Owns"| TexData
    Atlas -->|"Uses"| Loader
    Font -->|"Contains"| FontBaked
    Config -->|"Configures"| Font
    
    Loader -.->|"Implementation"| STB
    Loader -.->|"Implementation"| FreeType
    
    Loader -->|"Rasterizes glyphs to"| TexData
    TexData -->|"Referenced by"| TexRef
    FontBaked -->|"References glyphs in"| TexData
    
    TexData -->|"WantCreate/WantUpdates"| Backend
    Backend -->|"Uploads to"| GPU
```

**Sources:** [imgui.h:178-189](), [imgui_draw.cpp:2800-3200]()

---

## Core Components

### ImFontAtlas

`ImFontAtlas` is the central manager for all fonts and the texture atlas. Each `ImGuiContext` owns one `ImFontAtlas` by default, though atlases can be shared between contexts. For details, see [Font Atlas and Management](#4.1).

**Key Responsibilities:**
- Managing multiple font sources via `AddFont*()` functions
- Coordinating glyph rasterization through `ImFontLoader`
- Packing glyphs into texture atlas(es)
- Managing texture data via `ImTextureData`
- Handling dynamic glyph loading (v1.92+)

**Key Fields:**
- `Sources` (formerly `ConfigData`): Array of `ImFontConfig` for each added font source
- `Fonts`: Array of `ImFont*` pointers
- `Tex`: `ImTextureData*` containing the atlas texture
- `TexRef`: `ImTextureRef` for referencing the atlas in draw commands
- `FontLoader`: Pointer to `ImFontLoader` implementation (STB or FreeType)

**Sources:** [imgui.h:2800-3000](), [imgui_draw.cpp:2800-2900]()

### ImFont

`ImFont` represents a single font source (TTF/OTF file or memory buffer). With v1.92+, a single `ImFont` can render at multiple sizes without pre-baking. For details, see [Font Atlas and Management](#4.1).

**Key Responsibilities:**
- Storing font source metadata
- Managing multiple `ImFontBaked` instances (one per actively-used size)
- Providing glyph lookup and fallback handling

**Key Fields:**
- `Sources[]`, `SourceCount`: References to `ImFontConfig` sources (font may merge multiple sources)
- `LegacySize`: The size specified during `AddFont*()` call
- `Ascent`, `Descent`: Baseline metrics (moved to `ImFontBaked` in v1.92)
- `FallbackGlyph`: Default glyph when requested glyph not found
- `FallbackFont`: Pointer to another font for fallback

**Note:** In v1.92+, per-size data like `Glyphs[]` and `IndexAdvanceX[]` moved to `ImFontBaked`.

**Sources:** [imgui.h:3100-3200](), [imgui_draw.cpp:3600-3700]()

### ImFontBaked

Introduced in v1.92, `ImFontBaked` holds the rasterized glyph data for a specific font at a specific size. This enables dynamic multi-size support. For details, see [Font Atlas and Management](#4.1).

**Key Fields:**
- `Size`: The font size this baked instance represents
- `Glyphs`: Array of `ImFontGlyph` containing glyph metrics and texture coordinates
- `IndexAdvanceX`: Sparse lookup table for quick glyph advance width queries
- `Ascent`, `Descent`: Vertical metrics for this size

**Key Methods:**
- `FindGlyph()`: Locate glyph by codepoint
- `GetCharAdvance()`: Get horizontal advance width

**Sources:** [imgui.h:3050-3100](), [imgui_draw.cpp:3500-3600]()

### ImFontConfig

Configuration structure passed to `AddFont*()` functions to control font loading behavior.

**Key Configuration Options:**
- `SizePixels`: Requested font size (can be 0.0f to defer sizing to runtime in v1.92+)
- `OversampleH`, `OversampleV`: Rasterizer oversampling (defaults to automatic in v1.92+)
- `PixelSnapH`: Align glyphs to pixel boundaries
- `GlyphRanges`: Unicode ranges to load (obsolete in v1.92+ with dynamic loading)
- `GlyphExcludeRanges`: Ranges to exclude when merging fonts (v1.92+)
- `MergeMode`: Merge glyphs into previous font rather than creating new one
- `FontLoaderFlags`: Backend-specific flags (e.g., `ImGuiFreeTypeLoaderFlags_*`)
- `RasterizerDensity`: Scale rasterization without affecting metrics (for Retina/HiDPI)
- `FontDataOwnedByAtlas`: Whether atlas should free font data (fixed in v1.92.6)

**Sources:** [imgui.h:2700-2800](), [imgui_draw.cpp:2700-2800]()

### ImFontGlyph

Represents a single rasterized glyph within the atlas.

**Key Fields:**
- `Codepoint`: Unicode code point
- `Visible`: Whether glyph has visual representation
- `AdvanceX`: Horizontal distance to advance cursor
- `X0`, `Y0`, `X1`, `Y1`: Glyph bounding box
- `U0`, `V0`, `U1`, `V1`: Texture coordinates in atlas
- `TexID`: Which texture/layer in atlas (for multi-texture support)

**Sources:** [imgui.h:2670-2690]()

---

## Font Rasterization Backends

#### Rasterization Backend Architecture

```mermaid
graph LR
    subgraph "ImFontLoader Interface"
        LoaderInterface["ImFontLoader<br/>Abstract Interface"]
        LoadGlyph["LoadGlyph()"]
        GetMetrics["GetFontMetrics()"]
    end
    
    subgraph "STB TrueType Backend (Default)"
        STBImpl["STB Implementation"]
        STBRaster["stbtt_GetCodepointBitmap()"]
        STBMetrics["stbtt_GetFontVMetrics()"]
    end
    
    subgraph "FreeType Backend (Optional)"
        FTImpl["FreeType Implementation<br/>imgui_freetype.cpp"]
        FTLoad["FT_Load_Char()"]
        FTRender["FT_Render_Glyph()"]
        FTHinting["Hinting Configuration"]
        SVGSupport["SVG Font Support<br/>(lunasvg/plutosvg)"]
    end
    
    LoaderInterface -.->|"Default"| STBImpl
    LoaderInterface -.->|"Optional<br/>#define IMGUI_ENABLE_FREETYPE"| FTImpl
    
    STBImpl --> STBRaster
    STBImpl --> STBMetrics
    
    FTImpl --> FTLoad
    FTImpl --> FTRender
    FTImpl --> FTHinting
    FTImpl --> SVGSupport
    
    LoadGlyph -.-> LoaderInterface
    GetMetrics -.-> LoaderInterface
```

**Sources:** [imgui_internal.h:2200-2300](), [imgui_draw.cpp:2500-2600](), [misc/freetype/imgui_freetype.cpp:1-300]()

### STB TrueType (Default)

The default font rasterizer, embedded in Dear ImGui via `imstb_truetype.h`. Enabled automatically unless FreeType is specified. For details, see [STB TrueType Backend](#4.2).

**Characteristics:**
- No external dependencies
- Lightweight and fast
- Good quality for most use cases
- Supports basic TrueType/OpenType fonts

**Configuration:**
- Automatically used when `IMGUI_ENABLE_FREETYPE` is not defined
- Controlled via `ImFontConfig::OversampleH/V` (though defaults to automatic in v1.92+)

**Sources:** [imgui_draw.cpp:137-161](), [imstb_truetype.h:1-100]()

### FreeType (Optional)

Higher-quality rasterizer using the FreeType library. Particularly beneficial for small or thin fonts due to superior hinting. For details, see [FreeType Integration](#4.3).

**Enabling FreeType:**
1. Add `#define IMGUI_ENABLE_FREETYPE` in `imconfig.h`, OR
2. At runtime: `io.Fonts->SetFontLoader(ImGuiFreeType::GetFontLoader())`

**Benefits:**
- Better hinting for small fonts
- Support for bitmap fonts (`ImGuiFreeTypeLoaderFlags_Bitmap`)
- Color emoji support (`ImGuiFreeTypeLoaderFlags_LoadColor`)
- OpenType SVG fonts (with lunasvg or plutosvg)
- Synthetic bold/italic (`ImGuiFreeTypeLoaderFlags_Bold`, `ImGuiFreeTypeLoaderFlags_Oblique`)

**Configuration Flags** (`ImGuiFreeTypeLoaderFlags_*`):
- `NoHinting`: Disable hinting (blurrier but closer to design)
- `NoAutoHint`: Disable auto-hinter
- `ForceAutoHint`: Prefer auto-hinter over font's native hinter
- `LightHinting`: Lighter hinting (ClearType-style)
- `MonoHinting`: Strong hinting for monochrome
- `Monochrome`: Disable anti-aliasing
- `LoadColor`: Enable color glyphs
- `Bitmap`: Enable bitmap glyphs

**Sources:** [misc/freetype/imgui_freetype.cpp:1-755](), [misc/freetype/imgui_freetype.h:1-83](), [docs/FONTS.md:22-28]()

#### FreeType vs STB Comparison

| Feature | STB TrueType | FreeType |
|---------|-------------|----------|
| **Dependencies** | None (embedded) | External FreeType library |
| **Quality** | Good | Excellent (esp. small fonts) |
| **Hinting** | Basic | Advanced, configurable |
| **Color Emoji** | No | Yes (with LoadColor flag) |
| **SVG Fonts** | No | Yes (with lunasvg/plutosvg) |
| **Bitmap Fonts** | No | Yes |
| **Synthetic Styles** | No | Bold, Oblique |
| **Performance** | Faster | Slightly slower |

**Sources:** [misc/freetype/README.md:1-54]()

---

## Font Atlas Management

### Texture Packing Process (Legacy Behavior)

Prior to v1.92, the atlas was built once and statically:

1. Application calls `AddFont*()` functions during initialization
2. Application specifies `GlyphRanges` for each font (required pre-v1.92)
3. Backend calls `ImFontAtlas::Build()` or `GetTexDataAsRGBA32()` during first frame
4. Atlas rasterizes all glyphs and packs them using stb_rect_pack
5. Single texture uploaded to GPU
6. Static for lifetime of application

**Sources:** [imgui_draw.cpp:2800-3000]()

### Dynamic Loading (v1.92+)

Version 1.92 introduces dynamic, incremental atlas building when using backends with `ImGuiBackendFlags_RendererHasTextures` support. For details, see [Font Atlas and Management](#4.1).

#### Dynamic Atlas Workflow

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Atlas as "ImFontAtlas"
    participant Font as "ImFont"
    participant Baked as "ImFontBaked"
    participant Loader as "ImFontLoader"
    participant TexData as "ImTextureData"
    participant Backend as "Renderer Backend"
    
    Note over App,Backend: Initialization
    App->>Atlas: AddFontFromFileTTF("font.ttf")
    Atlas->>Font: Create ImFont
    Note over Atlas,Font: No rasterization yet
    
    Note over App,Backend: Runtime - First Text Render
    App->>Font: PushFont(font, 16.0f)
    Font->>Baked: GetFontBaked(16.0f)
    Note over Font,Baked: Creates if doesn't exist
    
    App->>Font: RenderText("Hello")
    Font->>Baked: FindGlyph('H')
    Baked-->>Font: Glyph not found
    
    Font->>Loader: LoadGlyph('H', 16.0f)
    Loader-->>Font: Glyph bitmap + metrics
    
    Font->>Atlas: RequestAtlasSpace()
    Atlas->>Atlas: Pack glyph into atlas
    Atlas->>TexData: Mark dirty region
    Note over TexData: Status = WantUpdates
    
    Note over App,Backend: Render Loop
    Backend->>TexData: Check Status
    TexData-->>Backend: WantUpdates
    Backend->>Backend: UpdateTexture()
    Backend->>TexData: Set Status = OK
```

**Sources:** [imgui_draw.cpp:3200-3500](), [docs/FONTS.md:74-86]()

**Key Advantages:**
- No need to specify `GlyphRanges` upfront
- Glyphs loaded on-demand as text is rendered
- Atlas can grow dynamically
- Reduced memory usage (only used glyphs loaded)
- Faster startup (no pre-rasterization)

**Requirements:**
- Backend must support `ImGuiBackendFlags_RendererHasTextures`
- Backend must implement texture update/resize

### Multi-Size Support (v1.92+)

A single `ImFont` can now render at multiple sizes without pre-baking. For details, see [Font Atlas and Management](#4.1).

```cpp
ImFont* font = io.Fonts->AddFontFromFileTTF("font.ttf", 0.0f); // Size deferred

// Later, during rendering:
ImGui::PushFont(font, 16.0f);  // Use at 16px
ImGui::Text("Small text");
ImGui::PopFont();

ImGui::PushFont(font, 32.0f);  // Use at 32px
ImGui::Text("Large text");
ImGui::PopFont();
```

Each size creates a separate `ImFontBaked` instance within the `ImFont`.

**Sources:** [imgui.h:446-449](), [docs/CHANGELOG.txt:444-449]()

### Texture Data Management

`ImTextureData` manages the pixel buffer and coordinates texture updates with renderer backends.

**Status Flags:**
- `ImTextureStatus_OK`: Texture up-to-date on GPU
- `ImTextureStatus_WantCreate`: Texture needs initial creation
- `ImTextureStatus_WantUpdates`: Texture needs update (dirty regions)
- `ImTextureStatus_WantDestroy`: Texture should be destroyed

**Update Flow:**
1. Atlas modifies pixel buffer (add glyphs, resize, etc.)
2. Sets `TexData->Status = ImTextureStatus_WantCreate/WantUpdates`
3. Marks dirty regions if partial update
4. Backend checks status during `NewFrame()` or `Render()`
5. Backend calls `UpdateTexture()` implementation
6. Backend sets `Status = ImTextureStatus_OK`

**Sources:** [imgui.h:2570-2620](), [imgui_draw.cpp:2900-3000]()

---

## Font Loading and Configuration

### Loading Fonts

#### Font Loading API

```mermaid
graph TD
    App["Application Code"]
    
    subgraph "ImFontAtlas Loading Functions"
        AddTTF["AddFontFromFileTTF()<br/>(filename, size_pixels, cfg)"]
        AddMem["AddFontFromMemoryTTF()<br/>(data, size, size_pixels, cfg)"]
        AddMemCompressed["AddFontFromMemoryCompressedTTF()<br/>(compressed_data, size, size_pixels, cfg)"]
        AddDefault["AddFontDefault()<br/>(cfg)"]
    end
    
    Config["ImFontConfig<br/>Configuration Options"]
    Font["ImFont*<br/>(Returns pointer)"]
    
    App --> AddTTF
    App --> AddMem
    App --> AddMemCompressed
    App --> AddDefault
    
    AddTTF --> Config
    AddMem --> Config
    AddMemCompressed --> Config
    AddDefault --> Config
    
    AddTTF --> Font
    AddMem --> Font
    AddMemCompressed --> Font
    AddDefault --> Font
```

**Sources:** [imgui.h:2820-2860](), [imgui_draw.cpp:2950-3100]()

**Common Loading Patterns:**

```cpp
// Basic: Load font from file
ImFont* font = io.Fonts->AddFontFromFileTTF("fonts/Roboto-Regular.ttf", 16.0f);

// With configuration
ImFontConfig config;
config.OversampleH = 2;
config.OversampleV = 1;
config.PixelSnapH = true;
ImFont* font = io.Fonts->AddFontFromFileTTF("font.ttf", 16.0f, &config);

// From memory (useful for embedded fonts)
ImFont* font = io.Fonts->AddFontFromMemoryTTF(
    my_font_data, my_font_size, 16.0f, nullptr);

// Compressed memory (saves binary size)
ImFont* font = io.Fonts->AddFontFromMemoryCompressedTTF(
    my_compressed_data, my_compressed_size, 16.0f, nullptr);
```

### Font Merging

Merging combines glyphs from multiple font sources into a single `ImFont` object. Useful for icon fonts or covering broader Unicode ranges.

**Merging Example:**

```cpp
// Base font
ImFont* font = io.Fonts->AddFontFromFileTTF("Roboto-Regular.ttf", 16.0f);

// Merge icon font
ImFontConfig config;
config.MergeMode = true;
config.GlyphMinAdvanceX = 16.0f; // Monospace icons
io.Fonts->AddFontFromFileTTF("FontAwesome.ttf", 16.0f, &config);
```

**Important Notes (v1.92+):**
- Glyph search order: FIRST font source containing glyph is used
- May need `GlyphExcludeRanges` to prevent base font from providing glyphs intended for merged font
- Example: Exclude icon range from base font to ensure icons come from icon font

```cpp
// Exclude icon range from base font
static const ImWchar exclude_ranges[] = { ICON_MIN_FA, ICON_MAX_FA, 0 };
ImFontConfig cfg_base;
cfg_base.GlyphExcludeRanges = exclude_ranges;
io.Fonts->AddFontFromFileTTF("Roboto-Regular.ttf", 16.0f, &cfg_base);

// Add icon font (will be searched first for icon range)
ImFontConfig cfg_icons;
cfg_icons.MergeMode = true;
io.Fonts->AddFontFromFileTTF("FontAwesome.ttf", 16.0f, &cfg_icons);
```

**Sources:** [imgui.h:451-466](), [docs/FONTS.md:158-189](), [docs/CHANGELOG.txt:450-466]()

### Glyph Ranges (Legacy)

Prior to v1.92, or with backends not supporting `ImGuiBackendFlags_RendererHasTextures`, you must specify glyph ranges explicitly:

```cpp
ImFontConfig config;
config.GlyphRanges = io.Fonts->GetGlyphRangesJapanese();
ImFont* font = io.Fonts->AddFontFromFileTTF("NotoSansJP.ttf", 16.0f, &config);
```

**Built-in Range Functions** (obsolete in v1.92+):
- `GetGlyphRangesDefault()`: Basic Latin + Latin Supplement
- `GetGlyphRangesGreek()`
- `GetGlyphRangesKorean()`
- `GetGlyphRangesJapanese()`
- `GetGlyphRangesChineseSimplifiedCommon()`
- `GetGlyphRangesChineseFull()`
- `GetGlyphRangesCyrillic()`
- `GetGlyphRangesThai()`
- `GetGlyphRangesVietnamese()`

With dynamic loading (v1.92+), these are unnecessary—glyphs load on-demand.

**Sources:** [imgui.h:2880-2900](), [docs/FONTS.md:46-53]()

---

## Using Fonts at Runtime

### Pushing and Popping Fonts

```cpp
// Push font for subsequent widgets
ImGui::PushFont(font);
ImGui::Text("Text in custom font");
ImGui::PopFont();

// Back to previous font (default if none pushed)
ImGui::Text("Text in previous font");
```

**Multi-Size Usage (v1.92+):**

```cpp
// PushFont() now requires size parameter
ImFont* font = io.Fonts->AddFontFromFileTTF("font.ttf", 0.0f); // Defer size

ImGui::PushFont(font, 20.0f);  // Use at 20px
ImGui::Text("Size 20");
ImGui::PopFont();

ImGui::PushFont(font, 30.0f);  // Use at 30px
ImGui::Text("Size 30");
ImGui::PopFont();

// Preserve current size: pass 0.0f or NULL for size
ImGui::PushFont(NULL, 0.0f);  // Keep current font and size
```

**Legacy Compatibility:**
- Pre-v1.92: `PushFont(font)` used `font->FontSize`
- v1.92+: Must use `PushFont(font, font->LegacySize)` for same behavior
- An inline overload `PushFont(font)` exists but will be obsoleted

**Sources:** [imgui.h:737-740](), [imgui_tables.cpp:3900-3950](), [docs/CHANGELOG.txt:446-449]()

### Accessing Current Font

```cpp
ImFont* font = ImGui::GetFont();
float size = ImGui::GetFontSize();
ImFontBaked* baked = ImGui::GetFontBaked(); // v1.92+: access size-specific data
```

**Sources:** [imgui.h:735-745]()

### Manual Text Measurement

```cpp
// Calculate text size
ImVec2 size = ImGui::CalcTextSize("Hello World");

// With wrapping
ImVec2 size = ImGui::CalcTextSize("Long text...", NULL, false, wrap_width);

// Using font directly
ImFont* font = ImGui::GetFont();
float size_pixels = ImGui::GetFontSize();
ImVec2 size = font->CalcTextSizeA(size_pixels, FLT_MAX, 0.0f, "Hello");
```

**Sources:** [imgui.h:750-755]()

---

## Custom Rectangles

Custom rectangles allow embedding custom image data (e.g., icons, UI elements) into the font atlas texture.

### Adding Custom Rectangles

```cpp
// Add rectangle during font setup (before Build/first frame)
int rect_id = io.Fonts->AddCustomRectRegular(width, height);

// After atlas is built, get rectangle and write pixels
ImFontAtlasRect rect;
io.Fonts->GetCustomRect(rect_id, &rect);

// rect.x, rect.y = position in atlas
// rect.w, rect.h = width, height (may be packed differently)
// rect.uv0, rect.uv1 = texture coordinates
unsigned char* pixels = io.Fonts->Tex->GetPixels();
int tex_width = io.Fonts->Tex->Width;
// Write to pixels[(rect.y + y) * tex_width + (rect.x + x)] = ...

// Use in rendering
ImGui::Image(io.Fonts->TexRef, ImVec2(rect.w, rect.h), rect.uv0, rect.uv1);
```

**Convenience API (v1.92+):**
- `AddCustomRectRegular()`: For generic rectangles
- `GetCustomRect()`: Returns `ImFontAtlasRect` with position, size, and UVs
- Replaces older `AddCustomRectRegular()` + `GetCustomRectByIndex()` + `CalcCustomRectUV()`

**Font-Specific Rectangles:**

```cpp
// Add glyph-sized rectangle to a specific font
int rect_id = io.Fonts->AddCustomRectFontGlyph(font, unicode_codepoint, width, height, advance_x, offset);
```

**Sources:** [imgui.h:494-505](), [imgui_draw.cpp:2850-2950](), [docs/CHANGELOG.txt:494-504]()

---

## Advanced Topics

### DPI and Scaling

**Approach 1: Scale Everything**
```cpp
ImGuiStyle& style = ImGui::GetStyle();
style.ScaleAllSizes(scale_factor);

// Scale fonts proportionally
io.Fonts->AddFontFromFileTTF("font.ttf", 16.0f * scale_factor);
```

**Approach 2: Rasterizer Density (Retina/HiDPI)**
```cpp
ImFontConfig config;
config.RasterizerDensity = 2.0f;  // Rasterize at 2x, metrics stay 1x
io.Fonts->AddFontFromFileTTF("font.ttf", 16.0f, &config);
```

**Approach 3: Display Framebuffer Scale (v1.92+)**
With modern backends, `io.DisplayFramebufferScale` is automatically used to set `RasterizerDensity`.

**Sources:** [imgui.h:442-443](), [docs/FONTS.md:90-94](), [docs/FAQ.md:408-460]()

### Font Fallback

```cpp
// Set fallback font
ImFont* primary = io.Fonts->AddFontFromFileTTF("Primary.ttf", 16.0f);
ImFont* fallback = io.Fonts->AddFontFromFileTTF("Fallback.ttf", 16.0f);
primary->FallbackFont = fallback;

// If glyph not found in primary, searches fallback
```

Individual glyphs can also specify fallback via `font->FallbackGlyph`.

**Sources:** [imgui.h:3120-3130]()

### Color Fonts and Emoji

**Using FreeType with Color Support:**

```cpp
// Enable FreeType with color glyph support
ImFontConfig config;
config.FontLoaderFlags = ImGuiFreeTypeLoaderFlags_LoadColor;
io.Fonts->AddFontFromFileTTF("NotoColorEmoji.ttf", 16.0f, &config);
```

**SVG Fonts (OpenType SVG):**

Enable in `imconfig.h`:
```cpp
#define IMGUI_ENABLE_FREETYPE_PLUTOSVG  // or IMGUI_ENABLE_FREETYPE_LUNASVG
```

Then load SVG-based emoji fonts like Twemoji or other SVGinOT fonts.

**Sources:** [misc/freetype/imgui_freetype.h:39-40](), [misc/freetype/README.md:33-54](), [docs/FONTS.md:198-227]()

### Building Without Default Font

```cpp
// Disable default font
io.Fonts->AddFontDefault(nullptr); // Don't call this

// Or clear and add custom fonts only
io.Fonts->Clear();
io.Fonts->AddFontFromFileTTF("MyFont.ttf", 16.0f);
```

If no fonts are added, ImGui will assert during first frame.

**Sources:** [imgui_draw.cpp:3000-3050]()

### Thread Safety Considerations

**Important:** As of v1.92+, font functions are **NOT thread-safe** during dynamic glyph loading. Previously, some functions like `CalcTextSizeA()` were accidentally thread-safe; this is no longer guaranteed.

If you need thread-safe text measurement:
- Pre-load all required glyphs
- Or use mutexes around font access
- Or perform calculations on main thread only

**Sources:** [imgui.h:468]()

---

## Implementation Details

### Key Internal Structures

#### ImFontAtlasBuilder

Internal helper used during atlas packing. Uses `stb_rect_pack` to efficiently pack rectangles.

**Sources:** [imgui_internal.h:3700-3750](), [imgui_draw.cpp:3100-3300]()

#### ImFontGlyphRangesBuilder

Helper to build custom glyph ranges from text or string data:

```cpp
ImFontGlyphRangesBuilder builder;
builder.AddText("Hello World");
builder.AddRanges(io.Fonts->GetGlyphRangesJapanese());
builder.BuildRanges(&ranges);
```

**Note:** With v1.92+ dynamic loading, this is rarely needed.

**Sources:** [imgui.h:2705-2720]()

### Memory Management

**Font Data Ownership:**

By default, `ImFontConfig::FontDataOwnedByAtlas = true`, meaning `ImFontAtlas` frees the font data.

```cpp
// Custom memory management
ImFontConfig config;
config.FontDataOwnedByAtlas = false;
void* font_data = LoadMyFontData();
io.Fonts->AddFontFromMemoryTTF(font_data, font_size, 16.0f, &config);
// You must keep font_data alive until RemoveFont() or atlas destruction
```

**Important Fix (v1.92.6):** Prior to v1.92.6, `FontDataOwnedByAtlas = false` was broken (bug since 2015). Setting it to `false` now **requires** you to keep the font data alive until font removal or shutdown.

**Sources:** [imgui.h:404-410](), [docs/CHANGELOG.txt:404-410]()

**Texture Data:**

`ImTextureData` owns the pixel buffer. When atlas resizes/rebuilds, old buffer is freed and new one allocated.

**Sources:** [imgui_draw.cpp:2600-2700]()

### Debug Tools

#### Fonts Debug Window

```cpp
ImGui::ShowMetricsWindow();
// Navigate to: Fonts -> [Select Font] -> Input Glyphs Overlap Detection Tool
```

Features:
- View all loaded fonts
- Inspect glyph ranges
- Check which font source provides each glyph
- Detect overlapping glyphs in merged fonts
- View atlas texture

**Sources:** [imgui_demo.cpp:11385]()

#### Manual Debugging

```cpp
// Check if font is loaded
if (ImFont* font = ImGui::GetFont())
{
    printf("Font: %s, Size: %.1f\n", font->ConfigData->Name, ImGui::GetFontSize());
    printf("Glyph count: %d\n", font->GetFontBaked(ImGui::GetFontSize())->Glyphs.Size);
}

// Check atlas texture
ImTextureData* tex = io.Fonts->Tex;
printf("Atlas: %dx%d, Status: %d\n", tex->Width, tex->Height, tex->Status);
```

---

## Common Patterns and Best Practices

### Pattern 1: Basic Font Setup

```cpp
// During initialization
ImGuiIO& io = ImGui::GetIO();
io.Fonts->AddFontDefault();
ImFont* myFont = io.Fonts->AddFontFromFileTTF("Roboto-Regular.ttf", 16.0f);

// During rendering
ImGui::PushFont(myFont);
ImGui::Text("Custom font text");
ImGui::PopFont();
```

### Pattern 2: Icons with Font Merging

```cpp
// Base font + icon font merge
ImFont* baseFont = io.Fonts->AddFontFromFileTTF("Roboto.ttf", 16.0f);

ImFontConfig iconConfig;
iconConfig.MergeMode = true;
iconConfig.GlyphMinAdvanceX = 16.0f;
io.Fonts->AddFontFromFileTTF("FontAwesome.ttf", 16.0f, &iconConfig);

// Use: "\uf007" (FontAwesome user icon)
ImGui::Text("User: \uf007");
```

### Pattern 3: Multi-Size Dynamic Font (v1.92+)

```cpp
// Load once, use at multiple sizes
ImFont* font = io.Fonts->AddFontFromFileTTF("font.ttf", 0.0f); // Size = 0 = defer

void RenderUI()
{
    ImGui::PushFont(font, 14.0f);
    ImGui::Text("Small");
    ImGui::PopFont();
    
    ImGui::PushFont(font, 24.0f);
    ImGui::Text("Large");
    ImGui::PopFont();
}
```

### Pattern 4: HiDPI/Retina Support

```cpp
ImFontConfig config;
config.RasterizerDensity = 2.0f;  // 2x rasterization
io.Fonts->AddFontFromFileTTF("font.ttf", 16.0f, &config);
// Glyphs rasterized at 32px, metrics stay 16px
```

---

## Troubleshooting

### Problem: Empty Squares Instead of Text

**Symptom:** All text appears as □□□

**Causes:**
1. Texture failed to upload to GPU (too large)
2. Backend not calling `UpdateTexture()` correctly
3. Texture coordinates corrupted

**Solutions:**
- Check backend implements `ImGuiBackendFlags_RendererHasTextures`
- Reduce oversampling: `config.OversampleH = 1`
- Use `ImFontAtlasFlags_NoPowerOfTwoHeight`
- Check GPU texture size limits

**Sources:** [docs/FONTS.md:34-70]()

### Problem: Missing Glyphs (Legacy)

**Symptom:** Some characters display as default glyph (usually ?)

**Cause:** Glyph range not specified (pre-v1.92)

**Solution:**
```cpp
config.GlyphRanges = io.Fonts->GetGlyphRangesJapanese();
```

With v1.92+ and `ImGuiBackendFlags_RendererHasTextures`, this should not occur.

**Sources:** [docs/FONTS.md:46-53]()

### Problem: Wrong Font After Merge

**Symptom:** Icon glyphs come from base font instead of icon font

**Cause:** Base font contains glyphs in icon range

**Solution (v1.92+):**
```cpp
static const ImWchar exclude[] = { ICON_MIN, ICON_MAX, 0 };
ImFontConfig base_cfg;
base_cfg.GlyphExcludeRanges = exclude;
io.Fonts->AddFontFromFileTTF("base.ttf", 16.0f, &base_cfg);

ImFontConfig icon_cfg;
icon_cfg.MergeMode = true;
io.Fonts->AddFontFromFileTTF("icons.ttf", 16.0f, &icon_cfg);
```

**Sources:** [imgui.h:456-466]()

### Problem: Blurry Text on HiDPI

**Symptom:** Text appears blurry on Retina/HiDPI displays

**Solution:** Use `RasterizerDensity`:
```cpp
ImFontConfig config;
config.RasterizerDensity = window_scale;  // e.g., 2.0f for Retina
io.Fonts->AddFontFromFileTTF("font.ttf", 16.0f, &config);
```

Or with v1.92+, ensure backend sets `io.DisplayFramebufferScale` correctly.

**Sources:** [docs/FAQ.md:408-460]()

---

## Migration Guide: v1.91 → v1.92

Major font system changes in v1.92 require code updates:

### Breaking Change: PushFont() Signature

**Before:**
```cpp
ImGui::PushFont(font);  // Used font->FontSize
```

**After:**
```cpp
ImGui::PushFont(font, font->LegacySize);  // Explicit size required
// Or use dynamic sizing:
ImGui::PushFont(font, 16.0f);
ImGui::PushFont(font, 24.0f);
```

### Breaking Change: Font Fields Moved

**Before:**
```cpp
font->Glyphs[i]
font->IndexAdvanceX[i]
font->Ascent
font->Descent
font->FindGlyph(c)
```

**After:**
```cpp
ImFontBaked* baked = font->GetFontBaked(size);
baked->Glyphs[i]
baked->IndexAdvanceX[i]
baked->Ascent
baked->Descent
baked->FindGlyph(c)
```

### Breaking Change: ImTextureID → ImTextureRef

**Before:**
```cpp
ImGui::Image(my_texture_id, size);
draw_list->AddImage(my_texture_id, ...);
```

**After:**
```cpp
ImGui::Image(ImTextureRef(my_texture_id), size);
draw_list->AddImage(ImTextureRef(my_texture_id), ...);
```

### Breaking Change: Glyph Ranges Optional

**Before (required):**
```cpp
config.GlyphRanges = io.Fonts->GetGlyphRangesJapanese();
io.Fonts->AddFontFromFileTTF("font.ttf", 16.0f, &config);
```

**After (optional with modern backend):**
```cpp
io.Fonts->AddFontFromFileTTF("font.ttf", 16.0f);
// Glyphs load on-demand
```

**Sources:** [docs/CHANGELOG.txt:435-505]()

---

## Related Systems

- **[Drawing System](#2.4):** Text rendering uses `ImDrawList::AddText()` which references font atlas
- **[Backend System](#3):** Renderer backends handle texture upload via `UpdateTexture()` implementation
- **[Context and IO System](#2.1):** `ImGuiIO::Fonts` provides access to the font atlas
- **[Widget System](#2.3):** All text widgets use the font system for rendering

**Sources:** Referenced throughout architecture diagrams

---

