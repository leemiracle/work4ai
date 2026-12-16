<!-- source: DeepWiki mcp.deepwiki.com · repo vercel-labs/json-render · page 8 Document and Media Renderers · fetched 2026-11-19 -->

# Document and Media Renderers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/image/package.json](packages/image/package.json)
- [packages/jotai/package.json](packages/jotai/package.json)
- [packages/react-pdf/package.json](packages/react-pdf/package.json)
- [packages/redux/package.json](packages/redux/package.json)
- [packages/shadcn/package.json](packages/shadcn/package.json)
- [packages/vue/package.json](packages/vue/package.json)
- [packages/xstate/package.json](packages/xstate/package.json)
- [packages/zustand/package.json](packages/zustand/package.json)

</details>



This section provides an overview of the `@json-render` packages designed for generating non-interactive outputs, such as documents, emails, images, and videos. These renderers extend the core `json-render` philosophy of generating UI from JSON specifications to static and time-based media, enabling AI-driven creation of PDFs, emails, images, and videos.

The packages covered are:
- `@json-render/react-pdf`: For generating PDF documents [packages/react-pdf/package.json:5-9]().
- `@json-render/react-email`: For generating HTML emails.
- `@json-render/image`: For generating SVG and PNG images [packages/image/package.json:5-9]().
- `@json-render/remotion`: For generating videos.

Each of these renderers leverages the `json-render` catalog system to define components and their properties, allowing AI models to generate structured specifications that are then rendered into the target output format.

Sources: [packages/react-pdf/package.json:5-9](), [packages/image/package.json:5-9]()

## PDF Rendering API

The `@json-render/react-pdf` package, powered by `@react-pdf/renderer` [packages/react-pdf/package.json:64-64](), enables the generation of high-quality PDF documents from JSON specifications. It is primarily designed for server-side execution, producing static PDF output suitable for reports, invoices, and automated document generation [packages/react-pdf/package.json:5-9]().

This package provides specific server-side rendering APIs exposed via the `./server` entrypoint [packages/react-pdf/package.json:37-41]() for generating PDFs in-memory, as streams, or directly to disk:
- `renderToBuffer(spec)`: Renders a spec to an in-memory PDF buffer.
- `renderToStream(spec)`: Renders to a readable stream, ideal for piping to HTTP responses.
- `renderToFile(spec, path)`: Renders directly to a file on disk.

```mermaid
graph TD
    A["NaturalLanguagePrompt"] --> B["LLMServer"]
    B --> C["JsonSpec"]
    C --> D["renderToBuffer / renderToStream"]
    D --> E["PDFDocumentOutput"]

    classDef default stroke:#000,fill:none;
```

For details, see [PDF Rendering API](#8.1).

Sources: [packages/react-pdf/package.json:5-9](), [packages/react-pdf/package.json:37-41](), [packages/react-pdf/package.json:64-64]()

## PDF Components

The `@json-render/react-pdf` package includes a set of standard components specifically designed for PDF document generation. These components are available via the `./catalog` entrypoint [packages/react-pdf/package.json:42-46]() for schema definitions, allowing AI models to understand and generate valid PDF structures.

The components cover structural elements (`Document`, `Page`), layout components (`View`, `Row`, `Column`), content components (`Heading`, `Text`, `Image`, `Link`), and data/decoration components (`Table`, `List`, `Divider`, `PageNumber`).

For details, see [PDF Components](#8.2).

Sources: [packages/react-pdf/package.json:42-46]()

## Email Rendering API and Components

The `@json-render/react-email` package facilitates the generation of HTML emails from JSON specifications. It integrates with `@react-email` to provide a robust solution for creating cross-client compatible emails using catalog-driven definitions.

Key features include `renderToHtml` for transforming specifications into email-safe HTML strings, server-side entrypoints, and specialized components optimized for the rendering quirks of various email clients.

For details, see [Email Rendering API and Components](#8.3).

Sources: [packages/react-pdf/package.json:37-41]()

## Image Rendering (Satori)

The `@json-render/image` package enables the generation of SVG and PNG images from JSON specifications, leveraging the Satori library [packages/image/package.json:66-66](). This is particularly useful for creating dynamic Open Graph (OG) images, social media cards, or other programmatic image generation needs.

The package offers `renderToSvg` and `renderToPng` APIs, utilizing `resvg` for conversion to raster formats [packages/image/package.json:76-76](), alongside specialized layout catalog components [packages/image/package.json:44-48]().

```mermaid
graph TD
    A["SpecInput"] --> B["renderToSvg"]
    B --> C["SatoriEngine"]
    C --> D["SvgOutput"]
    D --> E["renderToPng"]
    E --> F["ResvgConverter"]
    F --> G["PngBufferOutput"]

    classDef default stroke:#000,fill:none;
```

For details, see [Image Rendering (Satori)](#8.4).

Sources: [packages/image/package.json:5-9](), [packages/image/package.json:44-48](), [packages/image/package.json:66-66](), [packages/image/package.json:76-76]()

## Remotion Video Rendering

The `@json-render/remotion` package extends the `json-render` framework to video generation, integrating with Remotion. This allows for the AI-driven creation of dynamic videos from JSON specifications, enabling complex animations and media compositions.

This package provides video components, a Timeline spec format, `ClipWrapper` utilities, and hooks for managing video state and server-side rendering pipelines.

For details, see [Remotion Video Rendering](#8.5).

Sources: [packages/react-pdf/package.json:5-9]()

---

