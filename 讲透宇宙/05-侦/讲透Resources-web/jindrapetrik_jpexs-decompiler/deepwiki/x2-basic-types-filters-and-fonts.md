<!-- source: DeepWiki mcp.deepwiki.com · repo jindrapetrik/jpexs-decompiler · extra page Basic Types, Filters and Fonts · fetched 2026-11-16 -->

# Basic Types, Filters and Fonts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/helpers/FontHelper.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/helpers/FontHelper.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineButtonCxformTag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineButtonCxformTag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineButtonSoundTag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineButtonSoundTag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineFont2Tag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineFont2Tag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineFont3Tag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineFont3Tag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineFontAlignZonesTag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineFontAlignZonesTag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineFontInfo2Tag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineFontInfo2Tag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineFontInfoTag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineFontInfoTag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineFontNameTag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineFontNameTag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineFontTag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineFontTag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineScalingGridTag.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineScalingGridTag.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/gfx/DefineCompactedFont.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/gfx/DefineCompactedFont.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/BUTTONRECORD.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/BUTTONRECORD.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/FILLSTYLE.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/FILLSTYLE.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/FOCALGRADIENT.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/FOCALGRADIENT.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/GRADIENT.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/GRADIENT.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/GRADRECORD.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/GRADRECORD.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/LINESTYLE.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/LINESTYLE.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/LINESTYLE2.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/LINESTYLE2.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/MORPHFOCALGRADIENT.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/MORPHFOCALGRADIENT.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/MORPHGRADIENT.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/MORPHGRADIENT.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/RGB.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/RGB.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/RGBA.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/RGBA.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/filters/BEVELFILTER.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/filters/BEVELFILTER.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/filters/BLURFILTER.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/filters/BLURFILTER.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/filters/COLORMATRIXFILTER.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/filters/COLORMATRIXFILTER.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/filters/CONVOLUTIONFILTER.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/filters/CONVOLUTIONFILTER.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/filters/DROPSHADOWFILTER.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/filters/DROPSHADOWFILTER.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/filters/FILTER.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/filters/FILTER.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/filters/Filtering.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/filters/Filtering.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/filters/GLOWFILTER.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/filters/GLOWFILTER.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/filters/GRADIENTBEVELFILTER.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/filters/GRADIENTBEVELFILTER.java)
- [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/filters/GRADIENTGLOWFILTER.java](libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/filters/GRADIENTGLOWFILTER.java)
- [libsrc/ffdec_lib/src/com/jpexs/helpers/GradientUtil.java](libsrc/ffdec_lib/src/com/jpexs/helpers/GradientUtil.java)
- [libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/ButtonRecordTest.java](libsrc/ffdec_lib/test/com/jpexs/decompiler/flash/ButtonRecordTest.java)
- [src/com/jpexs/decompiler/flash/gui/FontEmbedDialog.java](src/com/jpexs/decompiler/flash/gui/FontEmbedDialog.java)
- [src/com/jpexs/decompiler/flash/gui/FontPanel.java](src/com/jpexs/decompiler/flash/gui/FontPanel.java)
- [src/com/jpexs/decompiler/flash/gui/TextPanel.java](src/com/jpexs/decompiler/flash/gui/TextPanel.java)

</details>



This page documents the SWF primitive record types (`RECT`, `MATRIX`, `RGBA`, `GRADIENT`, `LINESTYLE`, `BUTTONRECORD`), the bitmap filter architecture (`FILTER`, `Filtering`), and the font tag family (`FontTag`, `DefineFontTag`, `DefineFont2Tag`, `DefineFont3Tag`, `DefineCompactedFont`) along with `FontHelper` utilities in `ffdec_lib`.

---

## 1. SWF Primitive Record Types

The `ffdec_lib` core parses and serializes low-level SWF binary records into dedicated Java type classes. These primitive records represent layout geometry, colors, gradients, lines, and interactive button definitions.

* **`RECT`**: Represents bounding boxes using twips (1/20th of a pixel), storing minimum and maximum X/Y integer coordinates.
* **`MATRIX`**: Represents 2D affine transformations (scale, rotate/skew, and translate) used by place objects and button records.
* **`RGBA` and `RGB`**: Color structures supporting 24-bit RGB and 32-bit RGBA color values with alpha transparency.
* **`GRADIENT` / `GRADRECORD`**: Define linear and radial gradients via arrays of color transition points (`RGBA`) and ratio offsets (`UI8`).
* **`LINESTYLE` / `LINESTYLE2`**: Describe line thickness, join/cap styles, scaling flags, and fill information for vector shapes.
* **`BUTTONRECORD`**: Encapsulates character placement, states (up, over, down, hit test), matrices, color transforms, filter lists, and blend modes for interactive buttons.

```properties
Sources: libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/BUTTONRECORD.java:1-351
```

---

## 2. Bitmap Filters and Filtering Architecture

Flash SWF files support visual effects applied to shapes and display objects via the `FILTER` structure and its subclasses.

### 2.1 Filter Class Hierarchy

The abstract base class `FILTER` defines the interface for all filter types, including an internal `enabled` flag used by the GUI editor [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/filters/FILTER.java:35-58](). Concrete subclasses include:
* `BLURFILTER`: Applies horizontal and vertical blur using configurable passes.
* `GLOWFILTER`: Adds a glowing effect around object edges.
* `DROPSHADOWFILTER`: Renders a shadow with offset, blur, and color properties.
* `BEVELFILTER`: Creates a raised or lowered edge effect.
* `GRADIENTGLOWFILTER` and `GRADIENTBEVELFILTER`: Glow and bevel effects utilizing multi-color gradients instead of flat colors [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/filters/GRADIENTBEVELFILTER.java:35-115](), [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/filters/GRADIENTGLOWFILTER.java:35-117]().
* `COLORMATRIXFILTER`: Transforms image colors using a 4x5 color matrix.
* `CONVOLUTIONFILTER`: Applies custom matrix convolutions for sharpening, embossing, or edge detection.

### 2.2 Pixel Manipulation and Rendering (`Filtering`)

The `Filtering` utility class provides Java-based image processing algorithms to simulate Flash filter rendering when exporting assets or previewing in the GUI:
* **Box Blur Implementation**: Uses two-pass horizontal and vertical box blur routines (`boxBlurHorizontal` and `boxBlurVertical`) bounded by pixel limits configuration [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/filters/Filtering.java:153-182]().
* **Gradient Conversion**: Maps SWF 0–255 gradient ratios to Java `LinearGradientPaint` floating-point ratios via `convertRatiosToJavaGradient` [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/filters/FILTER.java:103-139]().

```mermaid
graph TD
  FilterBase["FILTER"] --> Blur["BLURFILTER"]
  FilterBase --> Glow["GLOWFILTER"]
  FilterBase --> Shadow["DROPSHADOWFILTER"]
  FilterBase --> Bevel["BEVELFILTER"]
  FilterBase --> GradGlow["GRADIENTGLOWFILTER"]
  FilterBase --> GradBev["GRADIENTBEVELFILTER"]
  FilterBase --> ColorMat["COLORMATRIXFILTER"]
  FilterBase --> Conv["CONVOLUTIONFILTER"]
  Blur --> ImgProc["Filtering.boxBlurHorizontal / Filtering.boxBlurVertical"]
  Glow --> ImgProc
  Shadow --> ImgProc
  GradGlow --> ImgProc
  GradBev --> ImgProc
```

```properties
Sources: libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/filters/FILTER.java:1-141, libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/filters/Filtering.java:40-205, libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/filters/GRADIENTBEVELFILTER.java:35-132, libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/types/filters/GRADIENTGLOWFILTER.java:35-135
```

---

## 3. Font Tags and Font Helper

Font embedding and vector glyph definitions are managed through the `FontTag` hierarchy and helper utilities.

### 3.1 Font Tag Family

* **`FontTag`**: Abstract base class representing font character definitions.
* **`DefineFontTag` (ID 10)**: Earliest font definition tag; stores unscaled shape records mapped via offset tables and relies on separate `DefineFontInfo` tags for character codes [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineFontTag.java:45-114]().
* **`DefineFont2Tag` (ID 48)**: Integrates font flags, name, layout metrics (ascent, descent, leading), glyph shapes, advance tables, bounds tables, and kerning records directly into a single tag [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineFont2Tag.java:49-110]().
* **`DefineFont3Tag` (ID 75)**: Extends `DefineFont2Tag` for SWF version 8+, utilizing finer coordinate precision [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineFont3Tag.java:49-107]().
* **`DefineCompactedFont` (ID 1005)**: Scaleform (GFX) extension tag defining compacted font structures and glyph info types [libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/gfx/DefineCompactedFont.java:52-125]().

### 3.2 FontHelper Utilities

`FontHelper` bridges Java AWT font rendering environments with SWF font data:
* **`getInstalledFonts()`**: Queries `GraphicsEnvironment` for available system fonts, filtering out logical Java font families [libsrc/ffdec_lib/src/com/jpexs/helpers/FontHelper.java:56-108]().
* **Kerning and Metrics**: Calculates character advance values and extracts kerning pairs using `GlyphVector` and TTF parsing loaders [libsrc/ffdec_lib/src/com/jpexs/helpers/FontHelper.java:148-187]().

### 3.3 GUI Integration

* **`FontPanel`**: Provides UI controls in the Swing interface for inspecting font attributes, embedding new characters, and editing font metrics [src/com/jpexs/decompiler/flash/gui/FontPanel.java:69-160]().
* **`TextPanel`**: Manages editing of dynamic/edit text tags (`DefineEditTextTag`) and text layout alignment [src/com/jpexs/decompiler/flash/gui/TextPanel.java:53-156]().

```mermaid
graph TD
  FontTagBase["FontTag"] --> DefFont["DefineFontTag"]
  FontTagBase --> DefFont2["DefineFont2Tag"]
  FontTagBase --> DefFont3["DefineFont3Tag"]
  FontTagBase --> DefComp["DefineCompactedFont"]
  DefFont2 --> Helper["FontHelper"]
  DefFont3 --> Helper
  DefComp --> Helper
  Helper --> SysFonts["FontHelper.getInstalledFonts"]
  Helper --> Kerning["FontHelper.getFontKerningPairs"]
  FontPanel["FontPanel"] --> FontTagBase
  TextPanel["TextPanel"] --> FontTagBase
```

```properties
Sources: libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineFontTag.java:45-114, libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineFont2Tag.java:49-110, libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/DefineFont3Tag.java:49-107, libsrc/ffdec_lib/src/com/jpexs/decompiler/flash/tags/gfx/DefineCompactedFont.java:52-125, libsrc/ffdec_lib/src/com/jpexs/helpers/FontHelper.java:56-187, src/com/jpexs/decompiler/flash/gui/FontPanel.java:69-160, src/com/jpexs/decompiler/flash/gui/TextPanel.java:53-156
```

---

