<!-- source: DeepWiki mcp.deepwiki.com · repo smacke/ffsubsync · page 4 Browser (WebAssembly) Application · fetched 2026-12-09 -->

# 4. Browser (WebAssembly) Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/browser.rst](docs/browser.rst)
- [web/README.md](web/README.md)
- [web/index.html](web/index.html)
- [web/src/main.js](web/src/main.js)

</details>



The `ffsubsync` browser application, located in the `web/` directory, provides a client-side, backendless solution for synchronizing subtitles. It leverages WebAssembly and Pyodide to run the core `ffsubsync` Python logic directly in the user's browser, ensuring that no subtitle or video/audio files are ever uploaded to a server. This page provides a high-level overview of its architecture, key components, and build process.

The application supports two main synchronization modes:
1.  **Subtitle-vs-subtitle alignment**: This mode performs pure numeric computation by cross-correlating speech patterns between two subtitle files.
2.  **Video/audio reference alignment**: This mode decodes audio from a video or audio file using `ffmpeg.wasm` and then applies a Voice Activity Detector (VAD) to build a reference speech signal, similar to the command-line tool.

For details on the user interface, worker communication, and the Python bridge, see [Web UI and Worker Bridge](#4.1). For information on how the application is built and packaged, refer to [Web Build and Vendoring Pipeline](#4.2). To understand the audio decoding process and testing methodology, consult [Browser Audio Decoding and Web Tests](#4.3).

## Architecture Overview

The browser application operates within a Web Worker to prevent blocking the main UI thread. The core `ffsubsync` Python logic runs inside a Pyodide environment within this worker. Audio decoding for video/audio references is handled by `ffmpeg.wasm` on the main thread, with the resulting PCM data transferred to the Pyodide worker.

The overall flow involves:
1.  User interaction with `index.html` and `src/main.js` to select files and options.
2.  `src/main.js` communicates with `src/worker.js` via `postMessage` [web/src/main.js:46-63]().
3.  `src/worker.js` initializes Pyodide and loads the `ffsubsync` engine.
4.  For video/audio references, `src/main.js` uses `ffmpeg.wasm` to decode audio [web/src/main.js:145-157]().
5.  The Pyodide worker executes the `ffsubsync` logic, potentially using the decoded PCM data.
6.  Results are sent back to `src/main.js` for display and download.

```mermaid
graph TD
    User["User (Browser)"] -->|Interacts with| UI[("index.html + src/main.js")]
    UI -->|Posts messages to| WebWorker[("Web Worker (src/worker.js)")]
    WebWorker -->|Initializes| PyodideEnv[("Pyodide Environment")]
    PyodideEnv -->|Loads & Runs| FFSyncEngine[("ffsubsync Python Engine")]

    subgraph Audio Decoding (Main Thread)
        UI -->|Imports & Calls| FFMpegDecode[("src/ffmpeg_decode.mjs")]
        FFMpegDecode -->|Uses| FFMpegWasm[("ffmpeg.wasm")]
        FFMpegWasm -->|Decodes audio from| UserFile[("User's Video/Audio File")]
        FFMpegDecode -->|Transfers PCM data to| WebWorker
    end

    FFSyncEngine -->|Processes| UserSubtitle[("User's Subtitle File")]
    FFSyncEngine -->|Processes| UserReference[("User's Reference (Subtitle or PCM)")]
    FFSyncEngine -->|Generates| SyncedSubtitle[("Synced Subtitle Data")]
    WebWorker -->|Posts results to| UI
    UI -->|Displays & Allows Download of| SyncedSubtitle
```
Sources:
- [web/src/main.js:1-4]()
- [web/src/main.js:46-63]()
- [web/src/main.js:145-157]()
- [web/README.md:1-5]()
- [web/README.md:17-22]()
- [web/README.md:31-38]()
- [docs/browser.rst:1-7]()
- [docs/browser.rst:23-27]()

### Pyodide Worker and Python Bridge

The core `ffsubsync` logic runs within a Pyodide environment inside a Web Worker (`src/worker.js`). This worker is responsible for loading the Pyodide runtime, installing necessary Python packages (like `numpy`, `pysubs2`, `srt`), and executing the `ffsubsync` code. The `ffsubsync` Python code itself is bundled from the local repository and written into Pyodide's in-memory filesystem at runtime [web/README.md:28-30]().

A Python bridge module, `src/ffsubsync_bridge.py`, acts as a thin, runtime-agnostic entry point. It drives the main `ffsubsync.run(...)` function, mirroring how the command-line interface operates [web/README.md:34-36](). This bridge handles the communication between the JavaScript worker and the Python `ffsubsync` library.

For details, see [Web UI and Worker Bridge](#4.1).
Sources:
- [web/README.md:28-30]()
- [web/README.md:34-36]()
- [web/src/worker.js]()

### `ffmpeg.wasm` for Audio Decoding

When a video or audio file is provided as a reference, its audio track needs to be decoded into PCM (Pulse Code Modulation) data. This process is handled by `ffmpeg.wasm`, which runs on the main browser thread to avoid issues with nested workers [web/src/main.js:138-142](). `ffmpeg.wasm` can lazily mount large files via WORKERFS, meaning the entire file is not loaded into memory at once, allowing for multi-gigabyte movies to be processed efficiently [docs/browser.rst:29-32](). The decoded PCM data is then transferred to the Pyodide worker for Voice Activity Detection (VAD) and alignment [web/src/main.js:168-181]().

For details, see [Browser Audio Decoding and Web Tests](#4.3).
Sources:
- [web/src/main.js:138-142]()
- [web/src/main.js:168-181]()
- [web/README.md:17-22]()
- [docs/browser.rst:23-27]()
- [docs/browser.rst:29-32]()

### Build and Vendoring Pipeline

The browser application is a static site built from the `web/` directory. The build process involves bundling the `ffsubsync` Python sources, cross-compiling C-extension dependencies (like `webrtcvad` and `cchardet`) into WebAssembly wheels, and assembling the final `dist/site` directory. This is managed by a `Makefile` in the `web/` directory [web/README.md:44-45](). The `scripts/vendor.mjs` script plays a crucial role in bundling the local `ffsubsync/` package into `vendor/py_sources.json`, which is then used by Pyodide [web/README.md:28-30]().

```mermaid
graph TD
    A[("ffsubsync Python Source (local)")] -->|scripts/vendor.mjs| B[("vendor/py_sources.json")]
    C[("C-Extension Dependencies (e.g., webrtcvad, cchardet)")] -->|make wheels (scripts/build_wheels.sh)| D[("WASM Wheels (.whl)")]
    D -->|Stored in| E[("vendor/wheels/")]
    F[("web/src/")] -->|Bundled by| G[("web/Makefile")]
    G -->|Assembles| H[("dist/site/")]
    H -->|Served as| StaticSite[("Static Web Site")]
```
Sources:
- [web/README.md:28-30]()
- [web/README.md:44-45]()
- [web/README.md:65-81]()

For details, see [Web Build and Vendoring Pipeline](#4.2).
Sources:
- [web/README.md:44-45]()
- [web/README.md:65-81]()

### Web Tests

The browser application includes a comprehensive testing suite to ensure functionality across different environments. This includes:
*   **Native tests**: These verify subtitle-vs-subtitle alignment and the audio path (PCM to VAD to alignment) using `uv` offline [web/README.md:56-57]().
*   **Browser tests**: These run the full Pyodide path in a headless Chromium browser using Playwright, requiring network access [web/README.md:58]().

These tests are integrated into the Continuous Integration (CI) workflow, which also handles cross-compilation of `webrtcvad` and deployment to GitHub Pages [web/README.md:60-63]().

For details, see [Browser Audio Decoding and Web Tests](#4.3).
Sources:
- [web/README.md:56-58]()
- [web/README.md:60-63]()

---

