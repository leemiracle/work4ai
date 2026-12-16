<!-- source: DeepWiki mcp.deepwiki.com · repo AITYunivers/NebulaFD · page 6 Image Processing · fetched 2026-11-16 -->

# Image Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Nebula.Core/Data/Chunks/BankChunks/Images/Image.cs](Nebula.Core/Data/Chunks/BankChunks/Images/Image.cs)
- [Nebula.Core/Data/Chunks/BankChunks/Images/Image1.5.cs](Nebula.Core/Data/Chunks/BankChunks/Images/Image1.5.cs)
- [Nebula.Core/Data/Chunks/BankChunks/Images/Image2.5.cs](Nebula.Core/Data/Chunks/BankChunks/Images/Image2.5.cs)
- [Nebula.Core/Data/Chunks/BankChunks/Images/ImageMFA.cs](Nebula.Core/Data/Chunks/BankChunks/Images/ImageMFA.cs)
- [Nebula.Core/Utilities/ImageTranslatorCPU.cs](Nebula.Core/Utilities/ImageTranslatorCPU.cs)
- [Nebula.Core/Utilities/ImageTranslatorGPU.cs](Nebula.Core/Utilities/ImageTranslatorGPU.cs)

</details>



This page documents the image extraction and translation pipeline in NebulaFD. The system handles reading compressed image data from package files, decompressing it, translating it from various platform-specific graphic modes to standard RGBA format, and exporting to PNG files. The pipeline supports both CPU-based SIMD-optimized translation and GPU-accelerated translation using ILGPU (CUDA/OpenCL).

For details about the underlying image data structures and the class hierarchy, see [Image Data Model](#6.1). For specifics on the SIMD-optimized and GPU-based translation algorithms, see [Translation Pipeline](#6.2).

## Overview

The image processing system operates on images stored in CCN, MFA, and mobile package formats. Images are stored in a compressed format where color data and alpha channel data are often stored with specific padding and alignment requirements. The system identifies the `GraphicMode` (ranging from mode 0 to 9), extracts the raw data, handles decompression (LZX, Zlib, or OPF), and translates it into standard 32-bit RGBA byte arrays.

**Key Components:**

| Component | Location | Purpose |
|-----------|----------|---------|
| `Image` | [Nebula.Core/Data/Chunks/BankChunks/Images/Image.cs:10-11]() | Abstract base class for all image types with factory and translation logic. |
| `ImageTranslatorCPU` | [Nebula.Core/Utilities/ImageTranslatorCPU.cs:7-8]() | Static utility for CPU-bound image decompression, padding calculation, and mode conversion. |
| `ImageTranslatorGPU` | [Nebula.Core/Utilities/ImageTranslatorGPU.cs:13-14]() | ILGPU-based translation layer for hardware-accelerated image processing. |
| `ImageBank` | [Nebula.Core/Data/Chunks/BankChunks/Images/ImageBank.cs]() | Central repository for managing and loading image assets. |

Sources: [Nebula.Core/Data/Chunks/BankChunks/Images/Image.cs](), [Nebula.Core/Utilities/ImageTranslatorCPU.cs](), [Nebula.Core/Utilities/ImageTranslatorGPU.cs]()

## Pipeline Architecture

The image pipeline bridges the gap between raw binary data in package files and usable `System.Drawing.Bitmap` objects.

```mermaid
graph TB
    subgraph "Input Sources"
        CCN["CCN ImageBank"]
        MFA["MFA ImageBank"]
        APK["Mobile (APK/IPA)"]
    end
    
    subgraph "Code Entity: Data Model"
        NewImage["Image.NewImage() Factory"]
        I15["Image15"]
        I25["Image25"]
        IMFA["ImageMFA"]
        IMob["ImageMobile"]
    end
    
    subgraph "Code Entity: Translation Layer"
        GetData["Image.GetData()"]
        CPU["ImageTranslatorCPU"]
        GPU["ImageTranslatorGPU"]
        Padding["GetPadding() / GetAlphaPadding()"]
    end
    
    subgraph "Code Entity: Memory & Output"
        Decomp["Decompressor (LZX/Zlib/OPF)"]
        BmpCache["Image.BitmapCache"]
        PNG["PNG Export"]
    end
    
    CCN --> NewImage
    MFA --> NewImage
    APK --> NewImage
    
    NewImage --> I15
    NewImage --> I25
    NewImage --> IMFA
    NewImage --> IMob
    
    I15 & I25 & IMFA & IMob --> GetData
    GetData --> Padding
    
    GetData -->|"Parameters.GPUAcceleration == false"| CPU
    GetData -->|"Parameters.GPUAcceleration == true"| GPU
    
    CPU & GPU --> Decomp
    Decomp --> BmpCache
    BmpCache --> PNG
```

**Diagram: Image Processing Pipeline Architecture**

Sources: [Nebula.Core/Data/Chunks/BankChunks/Images/Image.cs:61-76,78-137,139-173](), [Nebula.Core/Utilities/ImageTranslatorCPU.cs:9-37](), [Nebula.Core/Utilities/ImageTranslatorGPU.cs:133-163]()

## Graphic Modes and Formats

NebulaFD supports a wide array of graphic modes used across different Clickteam Fusion runtimes. The `GraphicMode` field [Nebula.Core/Data/Chunks/BankChunks/Images/Image.cs:34]() determines how `GetData()` [Nebula.Core/Data/Chunks/BankChunks/Images/Image.cs:78-137]() routes the translation logic.

| Mode | Description | Code Implementation |
|------|-------------|---------------------|
| **0-2** | Android/iOS Transparency (4bpp, 4444, 5551) | `ImageTranslatorCPU.AndroidMode0-2ToRGBA` |
| **3** | Palette-based (CCN) or Android Non-Transparent | `ImageTranslatorCPU.ColorPaletteToRGBA` |
| **4** | Standard 24-bit BGR with optional Alpha mask | `ImageTranslatorCPU.Normal24BitMaskedToRGBA` |
| **5** | Android JPEG | `ImageTranslatorCPU.AndroidMode5ToRGBA` |
| **6-7** | 15-bit / 16-bit High Color | `ImageTranslatorCPU.Normal16BitToRGBA` |
| **8** | Fusion 2.5+ 32-bit RGBA | `ImageTranslatorCPU.TwoFivePlusToRGBA` |
| **9** | Flash 32-bit (Big Endian) | `ImageTranslatorCPU.FlashToRGBA` |

Sources: [Nebula.Core/Data/Chunks/BankChunks/Images/Image.cs:13-27,84-135]()

## Translation Pipeline

The translation pipeline is responsible for de-interleaving color channels and removing platform-specific padding.

### CPU Translation (SIMD Optimized)
The `ImageTranslatorCPU` handles standard decompression and conversion. It calculates padding based on the `GraphicMode` and Fusion version to ensure rows are correctly aligned. For example, standard 24-bit images calculate padding to align BGR data on specific byte boundaries [Nebula.Core/Utilities/ImageTranslatorCPU.cs:9-37]().

### GPU Translation (ILGPU)
When `Parameters.GPUAcceleration` is enabled, the system offloads translation to the GPU. It uses ILGPU to load kernels like `GetNormal24BitMaskedToRGBAKernel` [Nebula.Core/Utilities/ImageTranslatorGPU.cs:79-131](). This is particularly effective for large image banks, as it parallelizes the per-pixel conversion from BGR+Alpha to RGBA.

```mermaid
graph LR
    subgraph "ImageTranslatorGPU Execution"
        Alloc["Accelerator.Allocate1D (deviceData)"]
        Kernel["LoadAutoGroupedStreamKernel"]
        Sync["Accelerator.Synchronize()"]
        Copy["deviceOutput.CopyToCPU()"]
    end
    
    subgraph "Kernel Logic"
        Pos["Calculate x, y, position"]
        Flip["Flip BGR to RGB"]
        Alpha["Apply Alpha or TransparentColor"]
        Write["Write to output View"]
    end
    
    Alloc --> Kernel
    Kernel --> Pos
    Pos --> Flip
    Flip --> Alpha
    Alpha --> Write
    Write --> Sync
    Sync --> Copy
```

**Diagram: GPU Translation Logic Flow**

Sources: [Nebula.Core/Utilities/ImageTranslatorGPU.cs:79-131,133-163]()

## Memory and Decompression

Images are often stored compressed using Zlib or LZX. The `ReadCCN` and `ReadMFA` implementations for various image types (e.g., `Image25`, `ImageMFA`) handle the initial decompression of the image metadata and the subsequent decompression of the `ImageData` block.

- **Image25/ImageMFA**: Uses `Decompressor.DecompressBlock` to extract the image header and then checks the `LZX` flag to determine if the pixel data needs further decompression [Nebula.Core/Data/Chunks/BankChunks/Images/Image2.5.cs:18-38](), [Nebula.Core/Data/Chunks/BankChunks/Images/ImageMFA.cs:17-34]().
- **Image15**: Uses `Decompressor.DecompressOPFBlock` for Fusion 1.5 specific compression [Nebula.Core/Data/Chunks/BankChunks/Images/Image1.5.cs:21]().

Sources: [Nebula.Core/Data/Chunks/BankChunks/Images/Image2.5.cs:18-38](), [Nebula.Core/Data/Chunks/BankChunks/Images/ImageMFA.cs:17-34](), [Nebula.Core/Data/Chunks/BankChunks/Images/Image1.5.cs:21]()

***

**Child Pages:**
* [Image Data Model](#6.1) — Detailed class hierarchy and property definitions.
* [Translation Pipeline](#6.2) — Deep dive into CPU SIMD and GPU kernel implementations.

---

