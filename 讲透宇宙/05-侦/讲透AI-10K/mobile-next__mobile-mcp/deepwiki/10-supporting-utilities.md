<!-- source: DeepWiki mcp.deepwiki.com · repo mobile-next/mobile-mcp · page 10 Supporting Utilities · fetched 2026-11-19 -->

# Supporting Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/image-utils.ts](src/image-utils.ts)
- [src/mobilecli.ts](src/mobilecli.ts)
- [src/png.ts](src/png.ts)
- [test/mobilecli.test.ts](test/mobilecli.test.ts)

</details>



This page documents the utility systems that provide essential infrastructure for the Mobile MCP server. These utilities handle specialized tasks such as image manipulation, PNG metadata parsing, and integration with the `mobilecli` binary for device management and fleet operations.

## Image Processing Utilities

The system provides a robust image processing pipeline to handle screenshots from various mobile devices. This includes resizing, format conversion (PNG to JPEG), and quality adjustment to optimize payload sizes for MCP clients.

### Image Transformation Pipeline

The `ImageTransformer` class implements a fluent interface for defining image operations. It abstracts the underlying system tools, prioritizing `sips` on macOS and falling back to `ImageMagick` (`magick`) on other platforms.

```mermaid
graph TD
    subgraph "Code Entity Space"
        IMG["Image class"]
        TR["ImageTransformer class"]
        SIPS["toBufferWithSips()"]
        IM["toBufferWithImageMagick()"]
    end

    subgraph "Natural Language Space"
        Input["Raw Screenshot Buffer"]
        Resize["Resize Width"]
        Format["Convert to JPEG/PNG"]
        Output["Processed Buffer"]
    end

    Input --> IMG
    IMG -- "resize()" --> TR
    IMG -- "jpeg()" --> TR
    TR -- "toBuffer()" --> SIPS
    TR -- "toBuffer()" --> IM
    SIPS -- "/usr/bin/sips" --> Output
    IM -- "magick" --> Output
```
**Image Processing Flow**

Sources: [src/image-utils.ts:9-48](), [src/image-utils.ts:117-131]()

### Key Components

| Class/Function | Purpose | Source |
|:---|:---|:---|
| `ImageTransformer` | Handles resizing and format conversion logic. | [src/image-utils.ts:9]() |
| `PNG` | Extracts `width` and `height` from PNG IHDR chunks without full decoding. | [src/png.ts:6-20]() |
| `isScalingAvailable` | Checks for presence of `sips` or `magick` binaries. | [src/image-utils.ts:162-164]() |
| `qualityToSips` | Maps numeric quality (0-100) to `sips` discrete levels (low, normal, high, best). | [src/image-utils.ts:50-64]() |

For detailed implementation of scaling and conversion, see [Image Processing Utilities](#10.1).

## mobilecli Integration

The `Mobilecli` class acts as a bridge between the TypeScript codebase and the `mobilecli` Go binary. It manages binary location resolution, command execution, and structured data parsing for device discovery and fleet management.

### Binary Resolution Logic

The system automatically locates the correct `mobilecli` binary based on the host operating system and architecture (e.g., `mobilecli-darwin-arm64` or `mobilecli-linux-amd64`).

```mermaid
graph LR
    subgraph "Resolution Strategy"
        Env["Check MOBILECLI_PATH"]
        NodeMod["Search node_modules/@mobilenext/mobilecli/bin"]
        Parent["Search ../node_modules/..."]
    end

    subgraph "Binary Targets"
        Win["mobilecli-windows-amd64.exe"]
        Mac["mobilecli-darwin-arm64"]
        Lin["mobilecli-linux-amd64"]
    end

    Env -->|Found| Success["Return Path"]
    Env -->|Missing| NodeMod
    NodeMod -->|Found| Success
    NodeMod -->|Missing| Parent
    Parent -->|Found| Success
    Parent -->|Missing| Error["Throw Error"]
```
**Mobilecli Binary Discovery**

Sources: [src/mobilecli.ts:60-99]()

### Fleet and Device Management

The utility provides high-level wrappers for common CLI operations:

*   **Device Discovery**: `getDevices(options)` executes `mobilecli devices` and returns a typed `MobilecliDevicesResponse` [src/mobilecli.ts:126-153]().
*   **Fleet Operations**: Supports `fleetAllocate`, `fleetRelease`, and `fleetListDevices` for managing remote device pools [src/mobilecli.ts:114-124]().
*   **Execution Wrappers**: Provides `executeCommand` (string output), `executeCommandBuffer` (binary output), and `spawnCommand` (streaming) [src/mobilecli.ts:39-58]().

For details on environment configuration and fleet management, see [mobilecli Integration](#10.2).

## Logging & Build System

The project uses a standard TypeScript build pipeline and a lightweight logging utility.

### Logger
The logger in `src/logger.ts` supports both `console.error` and file-based logging via the `LOG_FILE` environment variable. It provides `trace` and `error` levels with ISO timestamps.

### Build Configuration
The system is built using `tsc`, targeting Node.js >= 18. The primary entry point for the MCP server is defined in `package.json` as the `mcp-server-mobile` binary.

| Feature | Details | Source |
|:---|:---|:---|
| **Build Script** | `tsc && chmod +x lib/index.js` | [package.json:14]() |
| **Main Binary** | `lib/index.js` | [package.json:22]() |
| **Dependencies** | `@modelcontextprotocol/sdk`, `fast-xml-parser` | [package.json:24-28]() |

Sources: [package.json:1-60]()

---

