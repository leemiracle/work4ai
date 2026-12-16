<!-- source: DeepWiki mcp.deepwiki.com · repo gka/chroma.js · page 4 Color Functionality · fetched 2026-11-19 -->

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

