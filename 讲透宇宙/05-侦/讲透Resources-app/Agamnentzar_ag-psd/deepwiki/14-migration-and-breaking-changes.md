<!-- source: DeepWiki mcp.deepwiki.com · repo Agamnentzar/ag-psd · page 14 Migration and Breaking Changes · fetched 2026-11-16 -->

# Migration and Breaking Changes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [initialize-canvas.js](initialize-canvas.js)
- [src/index.ts](src/index.ts)
- [src/initializeCanvas.ts](src/initializeCanvas.ts)
- [src/jpeg.ts](src/jpeg.ts)
- [src/psd.ts](src/psd.ts)
- [src/test/psdWriter.spec.ts](src/test/psdWriter.spec.ts)

</details>



This document provides a comprehensive guide for migrating between major versions of ag-psd. It catalogs all breaking API changes, documents migration patterns, and explains the evolution of core data structures across versions.

For general library usage and current API documentation, see [API Reference](#4). For understanding the data model structure, see [Data Structures](#4.3).

## Overview

The ag-psd library has undergone significant API evolution since its early versions, with breaking changes introduced to improve type safety, align with Photoshop specifications, and simplify common use cases. This document covers:

- **Major version migrations** with step-by-step upgrade instructions
- **Breaking changes catalog** organized by version
- **Common migration patterns** that appear across multiple upgrades
- **API evolution timeline** showing how interfaces have changed

Breaking changes are typically introduced in major version increments (e.g., v10.0.0 → v11.0.0) and are clearly marked in the CHANGELOG. Minor and patch versions maintain backward compatibility.

Sources: [CHANGELOG.md:1-399](), [README.md:1-493]()

## API Evolution Timeline

The following diagram shows the major breaking changes introduced across versions:

```mermaid
timeline
    title ag-psd Breaking Changes Timeline
    section v5-v7
        v5.0.0 : Canvas initialization simplified
               : Import path simplified
        v7.0.0 : Opacity normalized to 0-1 range
               : Colors changed to RGBA arrays
    section v9-v11
        v9.0.0 : Effects fields changed to UnitsValue
        v10.0.0 : Multiple interface removals
                : Mask density to 0-1 range
                : sheetColors renamed to layerColor
        v11.0.0 : Color arrays to typed objects
    section v12-v14
        v12.0.0 : Single effects to effect arrays
        v13.0.0 : Warp meshPoints restructured
        v14.0.0 : Color value ranges fixed
    section Recent
        v22.0.0 : PsdReader type changed
        v28.0.0 : Layer groups restructured
        v29.0.0 : initializeCanvas simplified
```

Sources: [CHANGELOG.md:1-399]()

## Major Version Migrations

### v29.0.0 Migration: Simplified Canvas Initialization

**Breaking Change**: Removed `createCanvasFromData` parameter from `initializeCanvas` function.

**Migration**:

```typescript
// Before (v28.x)
import { createCanvas } from 'canvas';
import { initializeCanvas } from 'ag-psd';

initializeCanvas(createCanvas, createCanvasFromData);

// After (v29.0+)
import { createCanvas } from 'canvas';
import { initializeCanvas } from 'ag-psd';

initializeCanvas(createCanvas);
```

The library now handles canvas data internally without requiring a separate factory function.

Sources: [CHANGELOG.md:9-10](), [src/initializeCanvas.ts:1-9]()

### v28.0.0 Migration: Layer Groups Restructure

**Breaking Change**: Removed `layersGroup` and `layerGroupsEnabledId` from `imageResources`, added `linkGroup` and `linkGroupEnabled` to layer objects.

**Migration**:

```typescript
// Before (v27.x)
const psd: Psd = {
  imageResources: {
    layersGroup: [...],
    layerGroupsEnabledId: [...]
  }
};

// After (v28.0+)
const psd: Psd = {
  children: [
    {
      name: 'Layer 1',
      linkGroup: 1,
      linkGroupEnabled: true
    }
  ]
};
```

Layer grouping information moved from document-level resources to individual layer properties for better encapsulation.

Sources: [CHANGELOG.md:25-26]()

### v14.0.0 Migration: Color Value Ranges

**Breaking Change**: Fixed color value ranges to match Photoshop specification. HSB, CMYK, Lab, and Grayscale color types now use correct ranges.

**Before and After Value Ranges**:

| Color Type | Component | Old Range | New Range |
|------------|-----------|-----------|-----------|
| RGB/RGBA | r, g, b, a | 0-255 | 0-255 (unchanged) |
| HSB | h, s, b | varies | 0-1 |
| CMYK | c, m, y, k | varies | 0-255 |
| LAB | l | varies | 0-1 |
| LAB | a, b | varies | -1 to 1 |
| Grayscale | k | varies | 0-255 |

**Migration**:

```typescript
// Before (v13.x)
const hsbColor = { h: 180, s: 50, b: 100 }; // arbitrary ranges

// After (v14.0+)
const hsbColor: HSB = { h: 0.5, s: 0.5, b: 1.0 }; // normalized 0-1

// Before (v13.x)
const labColor = { l: 50, a: 20, b: -10 }; // arbitrary ranges

// After (v14.0+)
const labColor: LAB = { l: 0.5, a: 0.2, b: -0.1 }; // l: 0-1, a/b: -1 to 1
```

Sources: [CHANGELOG.md:183-196](), [src/psd.ts:25-32]()

### v13.0.0 Migration: Warp Mesh Points

**Breaking Change**: Changed `meshPoints` representation in warp structures from directional arrays to coordinate pairs.

**Migration**:

```typescript
// Before (v12.x)
interface Warp {
  meshPoints: { 
    type: 'horizontal' | 'vertical'; 
    values: number[]; 
  }[];
}

// After (v13.0+)
interface Warp {
  meshPoints: { x: number; y: number; }[];
}

// Migration example
const oldWarp = {
  meshPoints: [
    { type: 'horizontal', values: [0, 10, 20, 30] },
    { type: 'vertical', values: [0, 15, 25, 35] }
  ]
};

const newWarp = {
  meshPoints: [
    { x: 0, y: 0 },
    { x: 10, y: 15 },
    { x: 20, y: 25 },
    { x: 30, y: 35 }
  ]
};
```

Sources: [CHANGELOG.md:203-217](), [src/psd.ts:269-288]()

### v12.0.0 Migration: Multiple Layer Effects

**Breaking Change**: Converted single effect properties to arrays to support multiple instances of the same effect type.

**Affected Properties**:
- `dropShadow` → `dropShadow[]`
- `innerShadow` → `innerShadow[]`
- `solidFill` → `solidFill[]`
- `stroke` → `stroke[]`
- `gradientOverlay` → `gradientOverlay[]`

**Migration**:

```typescript
// Before (v11.x)
const layer: Layer = {
  effects: {
    dropShadow: {
      enabled: true,
      size: { units: 'Pixels', value: 5 }
    }
  }
};

// After (v12.0+)
const layer: Layer = {
  effects: {
    dropShadow: [
      {
        enabled: true,
        size: { units: 'Pixels', value: 5 }
      }
    ]
  }
};
```

**Important**: Writing files with multiple instances of these effects creates a newer effects section format that older Photoshop versions may not read correctly.

Sources: [CHANGELOG.md:230-238](), [src/psd.ts:211-224]()

### v11.0.0 Migration: Color Type System

**Breaking Change**: Changed from numeric arrays to typed color objects with mode-specific fields.

```mermaid
graph LR
    subgraph "Before v11.0.0"
        ARR["color: [r, g, b, a]<br/>number array"]
    end
    
    subgraph "After v11.0.0"
        RGB["RGBA: {r, g, b, a}"]
        HSB["HSB: {h, s, b}"]
        CMYK["CMYK: {c, m, y, k}"]
        LAB["LAB: {l, a, b}"]
        GRAY["Grayscale: {k}"]
        
        UNION["Color = RGBA | HSB | CMYK | LAB | Grayscale"]
        
        RGB --> UNION
        HSB --> UNION
        CMYK --> UNION
        LAB --> UNION
        GRAY --> UNION
    end
    
    ARR -.Migration.-> UNION
```

**Migration**:

```typescript
// Before (v10.x)
var color = [red, green, blue, alpha]; // [255, 0, 0, 255] for red

// After (v11.0+)
var rgbColor: RGB = { r: 255, g: 0, b: 0 };
var rgbaColor: RGBA = { r: 255, g: 0, b: 0, a: 255 };
var hsbColor: HSB = { h: 0.5, s: 1.0, b: 1.0 };
var labColor: LAB = { l: 0.5, a: 0.0, b: 0.5 };
var cmykColor: CMYK = { c: 0, m: 255, y: 255, k: 0 };
var grayscaleColor: Grayscale = { k: 128 };

// Type checking colors
if ('r' in color) {
  // RGB or RGBA color
  const red = color.r;
} else if ('h' in color) {
  // HSB color
  const hue = color.h;
} else if ('l' in color) {
  // Lab color
  const lightness = color.l;
} else if ('c' in color) {
  // CMYK color
  const cyan = color.c;
} else {
  // Grayscale color
  const k = color.k;
}
```

Sources: [CHANGELOG.md:276-308](), [src/psd.ts:25-32]()

### v10.0.0 Migration: Multiple Interface Changes

**Breaking Changes**:
1. Removed `unicodeAlphaNames` image resource (use `alphaChannelNames` instead)
2. Replaced `sheetColors` with `layerColor`
3. Changed mask density from 0-255 to 0-1 range
4. Removed `metadata` field from layers

**Migration**:

```typescript
// Before (v9.x)
const psd: Psd = {
  imageResources: {
    unicodeAlphaNames: ['Alpha 1', 'Alpha 2']
  },
  children: [
    {
      sheetColors: 3,
      metadata: { /* ... */ },
      mask: {
        userMaskDensity: 255
      }
    }
  ]
};

// After (v10.0+)
const psd: Psd = {
  imageResources: {
    alphaChannelNames: ['Alpha 1', 'Alpha 2']
  },
  children: [
    {
      layerColor: 'blue',
      // metadata removed
      mask: {
        userMaskDensity: 1.0 // normalized to 0-1
      }
    }
  ]
};
```

Sources: [CHANGELOG.md:310-318](), [src/psd.ts:1257]()

### v9.0.0 Migration: UnitsValue Introduction

**Breaking Change**: Changed numerical effect properties to `UnitsValue` objects containing both value and units.

```mermaid
graph TD
    subgraph "Before v9.0.0"
        NUM["size: number<br/>distance: number<br/>etc."]
    end
    
    subgraph "After v9.0.0"
        UNITS["UnitsValue Interface"]
        VAL["value: number"]
        UNIT["units: Units"]
        
        UNITS --> VAL
        UNITS --> UNIT
    end
    
    subgraph "Units Enum"
        UNITS_LIST["'Pixels' | 'Points' | 'Picas'<br/>'Millimeters' | 'Centimeters'<br/>'Inches' | 'None' | 'Density'"]
    end
    
    NUM -.Migration.-> UNITS
    UNIT --> UNITS_LIST
```

**Migration**:

```typescript
// Before (v8.x)
const effect: LayerEffectShadow = {
  size: 5,
  distance: 10
};

// After (v9.0+)
const effect: LayerEffectShadow = {
  size: { units: 'Pixels', value: 5 },
  distance: { units: 'Pixels', value: 10 }
};
```

**Affected Properties**: Most size/distance related properties in layer effects, vector strokes, and other measurements.

Sources: [CHANGELOG.md:326-339](), [src/psd.ts:507-512]()

### v7.0.0 Migration: Opacity and Color Normalization

**Breaking Changes**:
1. Opacity normalized to 0-1 range (previously 0-255)
2. Colors changed to arrays of 4 values `[R, G, B, A]` in 0-255 range

**Migration**:

```typescript
// Before (v6.x)
const layer: Layer = {
  opacity: 128, // 0-255 range
  effects: {
    dropShadow: {
      opacity: 200,
      color: /* varied format */
    }
  }
};

// After (v7.0+)
const layer: Layer = {
  opacity: 0.5, // 0-1 range (128/255 ≈ 0.5)
  effects: {
    dropShadow: {
      opacity: 0.78, // 200/255 ≈ 0.78
      color: [255, 0, 0, 255] // RGBA array
    }
  }
};
```

Sources: [CHANGELOG.md:345-350]()

### v5.0.0 Migration: Canvas Initialization Simplification

**Breaking Changes**:
1. Simplified canvas initialization on Node.js
2. Changed `writePsd()` to always return `ArrayBuffer` (use `writePsdBuffer()` for `Buffer`)
3. Unified script import path

**Migration**:

```typescript
// Before (v4.x) - Node.js
import { createCanvas } from 'canvas';
import { readPsd, initializeCanvas } from 'ag-psd';
initializeCanvas(createCanvas);

// After (v5.0+) - Node.js
import 'ag-psd/initialize-canvas';
import { readPsd } from 'ag-psd';

// Before (v4.x) - Import paths
// node
import { readPsd } from 'ag-psd';
// browser
import { readPsd } from 'ag-psd/dist/browser';

// After (v5.0+) - Unified import
import { readPsd } from 'ag-psd'; // works in both environments

// Before (v4.x) - Writing
const buffer: Buffer = writePsd(psd);

// After (v5.0+) - Writing
const arrayBuffer: ArrayBuffer = writePsd(psd);
const buffer: Buffer = writePsdBuffer(psd); // for Node.js
```

Sources: [CHANGELOG.md:368-398](), [README.md:56-99](), [src/initializeCanvas.ts:1-9](), [initialize-canvas.js:1-2]()

## Common Migration Patterns

### Pattern 1: Range Normalization

Multiple versions introduced normalization of numeric ranges to standard 0-1 or 0-255 ranges. This pattern appears in:

- **v7.0.0**: Opacity (0-255 → 0-1)
- **v10.0.0**: Mask density (0-255 → 0-1)
- **v14.0.0**: HSB components (arbitrary → 0-1), Lab L (arbitrary → 0-1)

**General Migration Strategy**:
1. Identify the old range for the property
2. Calculate the normalization factor
3. Divide old values by the factor

```typescript
// Example normalization function
function normalizeToZeroOne(oldValue: number, oldMax: number): number {
  return oldValue / oldMax;
}

// Usage
const opacity = normalizeToZeroOne(128, 255); // 0.5
```

Sources: [CHANGELOG.md:310-318](), [CHANGELOG.md:345-350](), [CHANGELOG.md:183-196]()

### Pattern 2: Primitive to Structured Types

Several migrations involved converting primitive types to structured objects:

- **v9.0.0**: `number` → `UnitsValue`
- **v11.0.0**: `number[]` → `Color` union types
- **v13.0.0**: Directional arrays → coordinate pairs

**Migration Strategy**:

```mermaid
graph LR
    PRIM["Primitive Value"]
    STRUCT["Structured Object"]
    META["Add Metadata"]
    TYPE["Add Type Info"]
    
    PRIM --> META
    META --> TYPE
    TYPE --> STRUCT
```

Sources: [CHANGELOG.md:326-339](), [CHANGELOG.md:276-308](), [CHANGELOG.md:203-217]()

### Pattern 3: Single to Array Properties

**v12.0.0** introduced the pattern of converting single-value properties to arrays to support multiple instances:

```typescript
// Generic migration pattern
function migrateToArray<T>(value: T | undefined): T[] | undefined {
  if (value === undefined) return undefined;
  return [value];
}

// Usage
const oldLayer = { effects: { dropShadow: { ... } } };
const newLayer = { 
  effects: { 
    dropShadow: migrateToArray(oldLayer.effects.dropShadow) 
  } 
};
```

Sources: [CHANGELOG.md:230-238]()

### Pattern 4: Property Relocation

Some migrations moved properties between objects:

- **v28.0.0**: Document-level `layersGroup` → layer-level `linkGroup`
- **v10.0.0**: Layer `sheetColors` → `layerColor`

**Migration Strategy**:
1. Read from old location
2. Transform if needed
3. Write to new location
4. Remove from old location

Sources: [CHANGELOG.md:25-26](), [CHANGELOG.md:310-318]()

## Breaking Changes Reference

Complete table of all breaking changes by version:

| Version | Change | Type | Migration Complexity |
|---------|--------|------|---------------------|
| v29.0.0 | Removed `createCanvasFromData` parameter | Function signature | Low |
| v28.0.0 | `layersGroup` → `linkGroup` on layers | Property relocation | Medium |
| v22.0.0 | Changed `PsdReader` type | Type definition | Low |
| v14.0.0 | Fixed color value ranges | Value normalization | Medium |
| v13.0.0 | `meshPoints` structure changed | Data structure | Medium |
| v12.0.0 | Effects to arrays | Property type | Medium |
| v11.0.0 | Color arrays to typed objects | Type system | High |
| v10.0.0 | Multiple interface changes | Multiple | High |
| v9.0.0 | Numbers to `UnitsValue` | Property type | High |
| v7.0.0 | Opacity and color normalization | Value normalization | Medium |
| v5.0.0 | Canvas initialization simplified | API simplification | Medium |

Sources: [CHANGELOG.md:1-399]()

## Version Compatibility Matrix

The following shows which versions introduced types and when they became incompatible:

```mermaid
graph TD
    subgraph "Type Evolution"
        V5["v5.0.0<br/>Simplified imports"]
        V7["v7.0.0<br/>Opacity: 0-1<br/>Colors: RGBA arrays"]
        V9["v9.0.0<br/>UnitsValue introduced"]
        V10["v10.0.0<br/>layerColor<br/>Normalized density"]
        V11["v11.0.0<br/>Typed color objects"]
        V12["v12.0.0<br/>Effect arrays"]
        V13["v13.0.0<br/>Warp meshPoints"]
        V14["v14.0.0<br/>Color ranges fixed"]
        V28["v28.0.0<br/>Layer link groups"]
        V29["v29.0.0<br/>Canvas init simplified"]
    end
    
    V5 --> V7
    V7 --> V9
    V9 --> V10
    V10 --> V11
    V11 --> V12
    V12 --> V13
    V13 --> V14
    V14 -.Major gap.-> V28
    V28 --> V29
    
    style V11 stroke-width:3px
    style V12 stroke-width:3px
    style V14 stroke-width:3px
```

**Recommendation**: When migrating across multiple major versions, upgrade one major version at a time and test at each step.

Sources: [CHANGELOG.md:1-399]()

## Reading Legacy Files

The library maintains backward compatibility for reading PSD files created with older versions of Photoshop or ag-psd. However, the in-memory representation follows the current API:

- Files written with any version of ag-psd can be read by newer versions
- Older data structures are automatically migrated to current format during read
- Files written with newer effect formats (v12.0.0+) may have compatibility issues with older Photoshop versions

**Example Reading Strategy**:

```typescript
import { readPsd } from 'ag-psd';

// Read options remain stable across versions
const psd = readPsd(buffer, {
  skipLayerImageData: false,
  skipCompositeImageData: false,
  skipThumbnail: false,
  useImageData: true // Recommended to avoid canvas premultiplication
});

// Data structure follows current API
if (psd.children?.[0]?.effects?.dropShadow) {
  // Always an array in v12.0.0+
  const shadows = psd.children[0].effects.dropShadow;
  shadows.forEach(shadow => {
    // UnitsValue format (v9.0.0+)
    const size = shadow.size?.value;
    const units = shadow.size?.units;
  });
}
```

Sources: [src/index.ts:20-25](), [README.md:276-298]()

## Writing Files for Maximum Compatibility

To write files that maintain compatibility with older versions of Photoshop:

1. **Avoid multiple effect instances** (pre-v12.0.0 format):
   - Use only one element in effect arrays
   - Older Photoshop versions may not read files with multiple drop shadows, strokes, etc.

2. **Use standard color modes**:
   - RGB colors are most widely compatible
   - Other color modes may have limited support

3. **Test with target Photoshop version**:
   - Open files in the oldest Photoshop version you need to support
   - Check for warnings or errors

```typescript
// Maximum compatibility write
const psd: Psd = {
  width: 300,
  height: 200,
  children: [
    {
      effects: {
        // Single effect only for older Photoshop compatibility
        dropShadow: [
          {
            enabled: true,
            size: { units: 'Pixels', value: 5 },
            color: { r: 0, g: 0, b: 0 } // RGB for compatibility
          }
        ]
      }
    }
  ]
};

const buffer = writePsdBuffer(psd, {
  generateThumbnail: true, // Helps with previews
  trimImageData: false // Preserve exact dimensions
});
```

Sources: [CHANGELOG.md:230-238](), [src/index.ts:27-45]()

## TypeScript Type Safety During Migration

When migrating, TypeScript can help identify breaking changes:

```typescript
// Use type assertions during migration to identify issues
import { Psd, Layer, LayerEffectsInfo } from 'ag-psd';

// Old code (v11.x)
const oldLayer = {
  effects: {
    dropShadow: { enabled: true } // Single object
  }
};

// TypeScript will error on this assignment in v12.0.0+
const newLayer: Layer = oldLayer; // Error: Type mismatch

// Corrected migration
const migratedLayer: Layer = {
  effects: {
    dropShadow: [oldLayer.effects.dropShadow] // Wrap in array
  }
};
```

**Recommended Migration Workflow**:
1. Update ag-psd version
2. Run TypeScript compiler
3. Fix type errors one by one
4. Test with actual PSD files
5. Verify round-trip read/write

Sources: [src/psd.ts:1-2500](), [src/index.ts:1-50]()

## Testing Migration

When migrating between versions, use this testing strategy:

```typescript
import { readPsd, writePsdBuffer } from 'ag-psd';
import * as fs from 'fs';

// Test round-trip fidelity
function testMigration(inputPath: string) {
  // Read with old version data
  const buffer = fs.readFileSync(inputPath);
  const psd = readPsd(buffer, {
    useImageData: true, // Avoid canvas corruption
    throwForMissingFeatures: true // Fail on unsupported features
  });
  
  // Verify critical properties
  console.assert(psd.width > 0, 'Invalid width');
  console.assert(psd.children?.length > 0, 'No layers');
  
  // Write with new version
  const output = writePsdBuffer(psd);
  
  // Re-read to verify
  const psd2 = readPsd(output, { useImageData: true });
  
  // Compare critical fields
  console.assert(psd.width === psd2.width, 'Width mismatch');
  console.assert(psd.children?.length === psd2.children?.length, 'Layer count mismatch');
  
  return true;
}
```

Sources: [src/test/psdWriter.spec.ts:14-20](), [README.md:359-377]()