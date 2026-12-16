<!-- source: DeepWiki mcp.deepwiki.com · repo gka/chroma.js · page 5 API Reference · fetched 2026-11-19 -->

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

