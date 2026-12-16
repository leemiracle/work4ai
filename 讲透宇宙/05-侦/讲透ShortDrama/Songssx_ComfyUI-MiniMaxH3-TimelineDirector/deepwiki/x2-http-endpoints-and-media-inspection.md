<!-- source: DeepWiki mcp.deepwiki.com · repo Songssx/ComfyUI-MiniMaxH3-TimelineDirector · extra page HTTP Endpoints and Media Inspection · fetched 2026-11-12 -->

# HTTP Endpoints and Media Inspection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- minimax_h3_timeline_director.py
- tests/browser_prompt_interaction.py
- tests/smoke_media_pipeline.py

</details>



## Purpose and Scope

This page documents the backend HTTP routing and media inspection layer implemented in `minimax_h3_timeline_director.py`. The module registers specialized `aiohttp` endpoints (`/minimax_h3_timeline/media_info` and `/minimax_h3_timeline/preview_proxy`) to support the timeline UI frontend [minimax_h3_timeline_director.py:34-43](), [tests/smoke_media_pipeline.py:49-54](). These endpoints provide asynchronous inspection of uploaded assets, enforce strict media bounds, and generate downscaled proxy videos (480x270 at 12fps) with bounded disk caching to ensure real-time scrubbing performance without overwhelming memory or storage limits.

Sources: [minimax_h3_timeline_director.py:34-74](), [tests/smoke_media_pipeline.py:49-54]()

---

## Media Inspection and Bounded Upload Policy

The backend restricts client uploads and media references through a dedicated upload subdirectory `UPLOAD_SUBDIR = "minimax_h3_timeline_director"` [minimax_h3_timeline_director.py:53](). Assets processed by the timeline must adhere to strict dimensional, duration, and file-size boundaries to prevent out-of-memory errors during downstream VAE encoding.

The inspection route (`POST /minimax_h3_timeline/media_info`) evaluates uploaded files using an asynchronous semaphore `_MEDIA_INFO_SEMAPHORE` configured with a concurrency limit of `MEDIA_INFO_CONCURRENCY = 2` [minimax_h3_timeline_director.py:65,72](). This prevents thread exhaustion when multiple client panels inspect media simultaneously.

The following limits are enforced globally across media inspection operations:
* Maximum file size (`MAX_HTTP_MEDIA_BYTES`): 512 MB [minimax_h3_timeline_director.py:58]().
* Maximum media duration (`MAX_HTTP_MEDIA_SECONDS`): 30 minutes [minimax_h3_timeline_director.py:59]().
* Maximum resolution dimension (`MAX_HTTP_MEDIA_DIMENSION`): 16,384 pixels [minimax_h3_timeline_director.py:61]().
* Maximum pixel count (`MAX_HTTP_MEDIA_PIXELS`): $8192 \times 8192$ [minimax_h3_timeline_director.py:62]().

```mermaid
graph TD
  A["Client UI Request"] --> B["POST /minimax_h3_timeline/media_info"]
  B --> C["_MEDIA_INFO_SEMAPHORE (Concurrency=2)"]
  C --> D["Validate Path & UPLOAD_SUBDIR"]
  D --> E["Check MAX_HTTP_MEDIA_BYTES (512MB)"]
  E --> F["Inspect Metadata via av / PIL"]
  F --> G["Return Media Properties JSON"]

  style A fill:none,stroke:#000,stroke-width:2px
  style B fill:none,stroke:#000,stroke-width:2px
  style C fill:none,stroke:#000,stroke-width:2px
  style D fill:none,stroke:#000,stroke-width:2px
  style E fill:none,stroke:#000,stroke-width:2px
  style F fill:none,stroke:#000,stroke-width:2px
  style G fill:none,stroke:#000,stroke-width:2px
```

Sources: [minimax_h3_timeline_director.py:53-72](), [tests/smoke_media_pipeline.py:49-53]()

---

## Proxy Generation and Caching

To facilitate smooth playback scrubbing inside the timeline UI canvas, the backend exposes the `/minimax_h3_timeline/preview_proxy` route [tests/smoke_media_pipeline.py:54](). This endpoint converts high-resolution source videos into lightweight proxy streams stored under `PREVIEW_SUBDIR = "minimax_h3_timeline_director/preview_proxies"` [minimax_h3_timeline_director.py:54]().

Proxy generation parameters are strictly bounded:
* Target maximum width (`PREVIEW_MAX_WIDTH`): 480 pixels [minimax_h3_timeline_director.py:55]().
* Target maximum height (`PREVIEW_MAX_HEIGHT`): 270 pixels [minimax_h3_timeline_director.py:56]().
* Target frame rate (`PREVIEW_FPS`): 12 fps [minimax_h3_timeline_director.py:57]().
* Maximum source duration for proxying (`MAX_PREVIEW_SOURCE_SECONDS`): 15 minutes [minimax_h3_timeline_director.py:60]().

To manage cache accumulation on disk, the proxy subsystem enforces limits on total cache volume and file count via `MAX_PREVIEW_CACHE_BYTES = 2 * 1024 * 1024 * 1024` (2 GB) and `MAX_PREVIEW_CACHE_FILES = 256` [minimax_h3_timeline_director.py:63-64](). Concurrent proxy rendering is serialized using `_PREVIEW_SEMAPHORE` with `PREVIEW_CONCURRENCY = 1` [minimax_h3_timeline_director.py:66,73]().

```mermaid
graph TD
  A["Timeline UI Scrubbing"] --> B["POST /minimax_h3_timeline/preview_proxy"]
  B --> C["_PREVIEW_SEMAPHORE (Concurrency=1)"]
  C --> D["Check Cache (Max 2GB / 256 Files)"]
  D -- "Cache Miss" --> E["Transcode Source (480x270 @ 12fps)"]
  E --> F["Store in PREVIEW_SUBDIR"]
  D -- "Cache Hit" --> G["Serve Cached Proxy Path"]
  F --> G

  style A fill:none,stroke:#000,stroke-width:2px
  style B fill:none,stroke:#000,stroke-width:2px
  style C fill:none,stroke:#000,stroke-width:2px
  style D fill:none,stroke:#000,stroke-width:2px
  style E fill:none,stroke:#000,stroke-width:2px
  style F fill:none,stroke:#000,stroke-width:2px
  style G fill:none,stroke:#000,stroke-width:2px
```

Sources: [minimax_h3_timeline_director.py:54-73](), [tests/smoke_media_pipeline.py:54]()

---

