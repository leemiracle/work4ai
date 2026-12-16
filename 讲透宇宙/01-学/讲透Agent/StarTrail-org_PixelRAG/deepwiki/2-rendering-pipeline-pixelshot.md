<!-- source: DeepWiki mcp.deepwiki.com · repo StarTrail-org/PixelRAG · page 2 Rendering Pipeline (pixelshot) · fetched 2026-11-13 -->

# Rendering Pipeline (pixelshot)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [index/src/pixelrag_index/monitor.py](index/src/pixelrag_index/monitor.py)
- [render/src/pixelrag_render/backends/cdp.py](render/src/pixelrag_render/backends/cdp.py)
- [render/src/pixelrag_render/backends/fast_cdp.py](render/src/pixelrag_render/backends/fast_cdp.py)
- [render/src/pixelrag_render/render.py](render/src/pixelrag_render/render.py)
- [tests/test_extract_text.py](tests/test_extract_text.py)
- [tests/test_network_idle.py](tests/test_network_idle.py)

</details>



The `pixelshot` rendering subsystem is responsible for converting various document types, such as web pages and PDFs, into a standardized format of tiled JPEG images. These tiles serve as the visual input for subsequent stages of the PixelRAG pipeline, enabling visual understanding and retrieval.

At its core, `pixelshot` leverages Chromium's rendering capabilities, primarily through the Chrome DevTools Protocol (CDP). It supports both a standard CDP backend, compatible with any stock Chrome browser, and a highly optimized "turbo" path that utilizes a custom-patched `headless_shell` binary for significantly faster capture.

The `pixelshot` CLI provides a unified interface for rendering different input types:
- **URLs (HTTP/HTTPS)** are rendered using a browser backend [render/src/pixelrag_render/render.py:163-164]().
- **Local HTML files** are treated as `file://` URLs and rendered by the browser [render/src/pixelrag_render/render.py:172-174]().
- **PDF files** are converted to images using a dedicated PDF rendering backend [render/src/pixelrag_render/render.py:169-170]().
- **Image files** (PNG, JPG, WebP) are simply copied to the output directory [render/src/pixelrag_render/render.py:176-181]().

The primary entry point for rendering is the `pixelrag_render.render.render_urls` function for web content [render/src/pixelrag_render/render.py:59-70]() and `pixelrag_render.render.render_pdf` for PDFs [render/src/pixelrag_render/render.py:111-133](). The `render_file` function provides an auto-detection mechanism for various input types [render/src/pixelrag_render/render.py:136-186]().

## Rendering Process Overview

The rendering process involves launching a headless Chrome instance, navigating to the target content, waiting for the page to stabilize, and then capturing screenshots in a tiled fashion.

### Diagram: Pixelshot Rendering Flow & Code Entities
```mermaid
graph TD
    Input[""Input: URL, PDF, HTML, Image""] --> FileRouter[""pixelrag_render.render.render_file()""]
    FileRouter -- ""URL/HTML"" --> BackendSelect{""Backend Selection""}
    FileRouter -- "".pdf"" --> PdfRender[""pixelrag_render.render.render_pdf()""]
    FileRouter -- "".png/.jpg"" --> ImageCopy[""Copy Image File""]

    BackendSelect -- ""backend='cdp'"" --> CdpRender[""pixelrag_render.backends.cdp.render_urls()""]

    CdpRender --> FindChrome[""pixelrag_render.chrome.find_chrome()""]
    FindChrome --> TurboCheck{""pixelrag_render.chrome.is_turbo_capable()""}

    TurboCheck -- ""Yes"" --> FastCdp[""pixelrag_render.backends.fast_cdp.render_articles()""]
    TurboCheck -- ""No"" --> StdCdp[""pixelrag_render.backends.cdp (Page.captureScreenshot)""]

    FastCdp --> TileGen[""Tile Generation & Manifests""]
    StdCdp --> TileGen
    PdfRender --> TileGen
    ImageCopy --> TileGen

    TileGen --> Output[""Output: Tiled JPEG Directories""]
```
Sources:
- [render/src/pixelrag_render/render.py:59-186]()
- [render/src/pixelrag_render/backends/cdp.py:1-20]()
- [render/src/pixelrag_render/backends/fast_cdp.py:1-20]()

---

## CDP and Fast-CDP Backends

The core of web page rendering in `pixelshot` is handled by the `pixelrag_render.backends.cdp` module and its optimized companion `pixelrag_render.backends.fast_cdp`. The standard CDP path uses stock Chrome capabilities via `Page.captureScreenshot`, while the turbo path writes raw BGRA dumps directly into `/dev/shm` using custom CDP extensions and offloads compression to a separate pool of workers.

For deep technical details on worker architecture, network-idle readiness, text extraction (`text.md`), and performance characteristics, see [CDP and Fast-CDP Backends](#2.1).

Sources:
- [render/src/pixelrag_render/backends/cdp.py:1-20]()
- [render/src/pixelrag_render/backends/fast_cdp.py:1-20]()
- [tests/test_extract_text.py:8-32]()
- [tests/test_network_idle.py:37-44]()

---

## Chrome Binary Management

`pixelshot` relies on a Chromium `headless_shell` binary for rendering web content. The `pixelrag_render.chrome` module is responsible for locating, installing, and verifying this binary. It manages candidate path search orders, version constraints (`CHROME_VERSION`), installation directories (`INSTALL_DIR`), and turbo capability checks (`is_turbo_capable`).

For a comprehensive guide on how PixelRAG handles browser binaries and candidates, see [Chrome Binary Management](#2.2).

Sources:
- [render/src/pixelrag_render/render.py:212-220]()
- [render/src/pixelrag_render/backends/cdp.py:70-74]()

---

## Building the Patched Chromium

The turbo capture path relies on a custom-patched version of Chromium's `headless_shell`. The source patch `pixelrag-chrome.patch` introduces the `rawFilePath`, `directClip`, and `skipRedraw` CDP extensions which enable direct shared-memory dumping without IPC serialization bottlenecks. The build process is orchestrated using `build-headless-shell.sh` via depot_tools and GitHub Actions.

For step-by-step instructions on building the patched binary from source, see [Building the Patched Chromium](#2.3).

Sources:
- [render/src/pixelrag_render/backends/fast_cdp.py:1-12]()

---

## PDF and Image Rendering

Beyond web pages, `pixelshot` supports local document conversions. The PDF backend (`pixelrag_render.backends.pdf`) transforms multi-page documents into tiled representations, tracking page indices, generating `tiles.json` manifests, correcting EXIF orientations, and deriving deterministic `article_id` values.

For details on how local PDFs and images are processed into tiles, see [PDF and Image Rendering](#2.4).

Sources:
- [render/src/pixelrag_render/render.py:110-137]()

---

## Render Strategies and Throughput Benchmarks

To maximize hardware utilization, PixelRAG implements an experimental family of rendering strategies under `render/src/pixelrag_render/strategies/` (such as `cdp_overlap`, `cdp_pipelined_dc`, `cdp_pipelined_tabs`, `cdp_multitab`, `directclip`, and `phased`). These strategies explore pipelining, tab pooling, and overlap metrics evaluated via `bench_throughput`.

For benchmark results and implementation details of these strategies, see [Render Strategies and Throughput Benchmarks](#2.5).

Sources:
- [render/src/pixelrag_render/render.py:58-108]()

---

