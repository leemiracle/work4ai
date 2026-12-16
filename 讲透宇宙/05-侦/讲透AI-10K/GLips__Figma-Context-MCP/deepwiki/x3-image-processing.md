<!-- source: DeepWiki mcp.deepwiki.com · repo GLips/Figma-Context-MCP · extra page Image Processing · fetched 2026-11-19 -->

# Image Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/services/download-figma-images.ts](src/services/download-figma-images.ts)
- [src/services/figma.ts](src/services/figma.ts)
- [src/tests/image-processing.test.ts](src/tests/image-processing.test.ts)
- [src/utils/image-processing.ts](src/utils/image-processing.ts)

</details>



## Purpose and Scope

This document describes the image processing system in `figma-developer-mcp`, which handles downloading, cropping, and metadata extraction for images from Figma files. The system processes both image fills (raster images used as node backgrounds) and rendered nodes (vector graphics or flattened layers exported as images), applying post-processing transformations to match Figma's display using a Jimp-based pipeline.

For information about the MCP tool interface that exposes this functionality, see [MCP Tools](). For details on the FigmaService layer that coordinates API requests, see [Figma Integration]().

**Sources:** [src/services/figma.ts:160-181](), [src/utils/image-processing.ts:142-149]()

## Image Types and Sources

The image processing system handles two distinct categories of images from Figma:

### Image Fills vs Rendered Nodes

| Image Type | Source | Identification | API Endpoint | Common Use Cases |
|------------|--------|----------------|--------------|------------------|
| **Image Fills** | Raster images used as fills | `imageRef` property | `/files/{fileKey}/images` [src/services/figma.ts:123]() | Background images, photos, patterns |
| **Rendered Nodes** | Vector or mixed nodes exported | `nodeId` property | `/images/{fileKey}` [src/services/figma.ts:143]() | Icons, components, complex graphics |

### Format Support

The system supports two output formats with different processing characteristics:

- **PNG/JPEG/GIF**: Raster formats processed via `Jimp`. PNGs have configurable scale (`pngScale` parameter, default 2x). [src/services/figma.ts:142-143]()
- **SVG Images**: Vector format with text outlining and stroke simplification options. SVGs bypass Jimp processing as they are text-based. [src/utils/image-processing.ts:161-162]()

**Sources:** [src/services/figma.ts:133-157](), [src/utils/image-processing.ts:8-14]()

```mermaid
graph TB
    subgraph "Figma API Sources"
        Fills["Image Fills (imageRef)"]
        Renders["Rendered Nodes (nodeId)"]
    end
    
    subgraph "FigmaService Router"
        FillUrls["getImageFillUrls()"]
        RenderUrls["getNodeRenderUrls()"]
    end
    
    subgraph "Format Logic"
        PNG["Raster Path (.png, .jpg, .gif)"]
        SVG["Vector Path (.svg)"]
    end
    
    subgraph "Pipeline"
        Process["downloadAndProcessImage()"]
    end
    
    Fills --> FillUrls
    Renders --> RenderUrls
    
    FillUrls --> Process
    RenderUrls --> PNG
    RenderUrls --> SVG
    
    PNG --> Process
    SVG --> Process
    
    Process --> Output["Local File System + Metadata"]
```

**Sources:** [src/services/figma.ts:170-202](), [src/utils/image-processing.ts:142-155]()

## Processing Pipeline

The image processing pipeline executes several stages to transform Figma image URLs into local files with associated metadata. It uses `Jimp` for raster manipulation.

```mermaid
graph LR
    subgraph "Input: downloadAndProcessImage()"
        FileName["fileName"]
        ImageURL["imageUrl"]
        CropFlag["needsCropping"]
        Transform["cropTransform"]
    end
    
    subgraph "Download Stage"
        Fetch["downloadFigmaImage()"]
    end
    
    subgraph "Jimp Processing Pipeline"
        Read["Jimp.read()"]
        Dim["getImageDimensions()"]
        Crop["applyCropTransform()"]
        Write["image.write()"]
    end
    
    subgraph "SVG Path"
        Parse["parseSvgDimensions()"]
    end
    
    FileName --> Fetch
    ImageURL --> Fetch
    Fetch --> Read
    Fetch --> Parse
    
    Read --> Dim
    CropFlag --> Crop
    Transform --> Crop
    Crop --> Write
    
    Write --> Result["ImageProcessingResult"]
    Parse --> Result
```

**Sources:** [src/utils/image-processing.ts:142-200]()

### Pipeline Stages

1. **URL Fetching**: Downloads the raw image from Figma's CDN using `downloadFigmaImage`. [src/utils/image-processing.ts:155]()
2. **SVG Handling**: If the file is an SVG, it reads intrinsic dimensions from the markup using `parseSvgDimensions` and skips raster processing. [src/utils/image-processing.ts:161-174]()
3. **Metadata Extraction**: For rasters, `getImageDimensions` reads the width and height using `Jimp`. [src/utils/image-processing.ts:177]()
4. **Cropping**: If `needsCropping` is true, `applyCropTransform` uses Figma's 2x3 matrix to calculate and apply a crop region. [src/utils/image-processing.ts:16-58]()
5. **File Writing**: Processed images are saved (overwriting the original download) to the local path. [src/utils/image-processing.ts:51]()

**Sources:** [src/utils/image-processing.ts:155-185]()

## Cropping and Transform Handling

Figma uses a transformation matrix to define how an image fill is positioned within its container (e.g., when "Fill" or "Crop" mode is used).

### Transform Matrix Interpretation

The `applyCropTransform` function extracts the visible portion of the image based on the `Transform` matrix `[[scaleX, skewX, translateX], [skewY, scaleY, translateY]]`. [src/utils/image-processing.ts:24-27]()

- **scaleX/scaleY**: Represent the percentage of the original image visible in the container (0.0 to 1.0).
- **translateX/translateY**: Represent the offset of the visible area relative to the image size.

**Sources:** [src/utils/image-processing.ts:32-43]()

```mermaid
graph TD
    Matrix["Transform Matrix<br/>cropTransform: [[sX, 0, tX], [0, sY, tY]]"]
    Image["Jimp Image Instance"]
    
    Calc["Calculate Region:<br/>left = tX * width<br/>top = tY * height<br/>width = sX * width<br/>height = sY * height"]
    
    Execute["image.crop()"]
    
    Matrix --> Calc
    Image --> Calc
    Calc --> Execute
    Execute --> Saved["Cropped Image Saved"]
```

**Sources:** [src/utils/image-processing.ts:24-51]()

## SVG Handling

Since `Jimp` only decodes raster formats, SVGs are handled separately. The system parses the SVG markup to find intrinsic dimensions, preferring `width`/`height` attributes and falling back to the `viewBox`. [src/utils/image-processing.ts:79-87]()

- **`parseSvgDimensions(svg)`**: Uses regex to extract attributes from the `<svg>` tag. [src/utils/image-processing.ts:88-120]()
- **Result**: Returns `{width, height}`. Returns `{0,0}` if no usable size is found. [src/utils/image-processing.ts:119]()

**Sources:** [src/utils/image-processing.ts:88-120](), [src/tests/image-processing.test.ts:49-71]()

## Integration: download-figma-images Service

The `downloadFigmaImages` service (not to be confused with the tool) manages the orchestration of batch downloads, including deduplication and hook execution.

### Deduplication Strategy

To optimize performance, the service deduplicates image fills based on their `imageRef`. [src/services/download-figma-images.ts:117-135]()

1. **Unique Key**: Generated as `${imageRef}-${filenameSuffix || "none"}`. [src/services/download-figma-images.ts:118]()
2. **Mapping**: Tracks which requested filenames map to a single unique download in `downloadToRequests`. [src/services/download-figma-images.ts:121-125]()
3. **Aliasing**: The final result returns a single `ImageProcessingResult` but lists all `requestedFileNames` that it satisfies. [src/services/download-figma-images.ts:158-161]()

**Sources:** [src/services/download-figma-images.ts:89-142]()

### Service Lifecycle

| Phase | Responsibility | Code Reference |
|-------|----------------|----------------|
| **Initialization** | Resolve unique downloads and replace `-` with `:` in node IDs | [src/services/download-figma-images.ts:92-142]() |
| **Download** | Invoke `figmaService.downloadImages` | [src/services/download-figma-images.ts:147-149]() |
| **Post-Process** | Apply cropping and extract dimensions via `Jimp` | [src/utils/image-processing.ts:142-200]() |
| **Completion** | Execute `onComplete` hook with telemetry data | [src/services/download-figma-images.ts:168-181]() |

**Sources:** [src/services/download-figma-images.ts:65-182]()

## Configuration and Options

### PNG Scale
PNG exports default to `scale: 2` (Retina/High-DPI). This is configurable via the `pngScale` parameter in the tool or service input. [src/services/figma.ts:142](), [src/services/download-figma-images.ts:26]()

### SVG Options
The system defaults to:
- `outlineText: true` (prevents font dependency issues)
- `includeId: false`
- `simplifyStroke: true`

**Sources:** [src/services/figma.ts:147-151]()

---

