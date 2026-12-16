<!-- source: DeepWiki mcp.deepwiki.com · repo i12bp8/decomp.wtf · page 5 Local Server and Web GUI · fetched 2026-11-16 -->

# Local Server and Web GUI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/decompnet/app/server.py](src/decompnet/app/server.py)
- [src/decompnet/app/static/app.js](src/decompnet/app/static/app.js)

</details>



## Purpose and Scope
This page provides an overview of the local application layer in `decomp.wtf`, which hosts a Starlette and Uvicorn server bound to `127.0.0.1`, serving a REST API, an MCP endpoint, and a static single-page web GUI [src/decompnet/app/server.py:1-6](). The local server acts as the central coordinator between browser clients, background automation jobs, AI agent runners, and peer collaboration rooms. 

As a parent page, this document outlines the core components of the local server and web GUI at a high level. For deep technical details, refer to the child pages:
- [HTTP API and Server Internals](#5.1)
- [Frontend Application (app.js)](#5.2)
- [UI Shell and Design System](#5.3)
- [Collaboration Rooms and Tunnels](#5.4)

Sources: [src/decompnet/app/server.py:1-6]()

---

## 5.1 HTTP API and Server Internals

The server core is implemented in `src/decompnet/app/server.py`, utilizing Starlette as an asynchronous ASGI application and served via Uvicorn. Security is enforced through a `guard()` middleware layer that validates loopback host headers, checks for the presence of the `decomp_live` cookie or `X-Decomp` request header, and issues bearer tokens for AI agent authentication [src/decompnet/app/server.py:1-6](). Background tasks such as ROM imports and toolchain installs are managed by the `Jobs` background runner class, which streams logs and maintains execution states [src/decompnet/app/server.py:87-124](). Configuration persistence is handled by the `Settings` class, storing endpoints and user preferences securely on disk [src/decompnet/app/server.py:126-152]().

For details, see [HTTP API and Server Internals](#5.1).

### Diagram: Server Route and Security Architecture
```mermaid
graph TD
    sub-space ["Natural Language Space to Code Entity Space"]
    Client["Browser / Agent Client"] -->|Request with header/cookie| Guard["guard() Security Check"]
    Guard -->|Valid Request| Router["Starlette App build()"]
    Router -->|GET /api/job| JobsManager["Jobs.start() / background runner"]
    Router -->|POST /api/settings| SettingsStore["Settings.save()"]
    Router -->|MCP Protocol| MCPBridge["MCP Server Mounting"]
    Router -->|Static Assets| StaticFiles["Static UI Shell"]
```
Sources: [src/decompnet/app/server.py:1-152]()

Sources: [src/decompnet/app/server.py:1-152]()

---

## 5.2 Frontend Application (`app.js`)

The web frontend is built as a zero-build Single Page Application (SPA) located in `src/decompnet/app/static/app.js`. It relies on a central state object `S`, hash-based client-side routing, and periodic polling of `/api/live` to reflect real-time progress [src/decompnet/app/static/app.js:78-115](). To maintain performance when rendering tens of thousands of ROM functions, the canvas ROM map uses a double-buffered architecture where static regions are drawn once into a base canvas and only active functions or selection overlays are redrawn dynamically [src/decompnet/app/static/app.js:57-62](). The interface provides a function inspector drawer, a live try-it compilation view, and dedicated management pages for agents, tools, and settings [src/decompnet/app/static/app.js:2-3]().

For details, see [Frontend Application (app.js)](#5.2).

### Diagram: Frontend Polling and Rendering Loop
```mermaid
graph TD
    sub-space ["Natural Language Space to Code Entity Space"]
    HashRoute["window.addEventListener hashchange route()"] --> ViewSelector["show(view) DOM Swap"]
    ViewSelector --> PollLoop["setInterval polling /api/live"]
    PollLoop --> StateSync["Update State Object S"]
    StateSync --> MapRenderer["drawMap() Canvas Double-Buffering"]
    MapRenderer --> BaseCache["base / baseDirty Cache"]
```
Sources: [src/decompnet/app/static/app.js:57-125]()

Sources: [src/decompnet/app/static/app.js:1-139]()

---

## 5.3 UI Shell and Design System

The structural foundation of the web interface is defined in `index.html`, organizing the layout into top-level DOM views, modular tabs, and interactive modal dialogs. The corresponding visual styling and token hierarchy are defined in `app.css`, which manages CSS custom properties, dark/light themes, responsive layout scaling, and distinct color codes for function decompilation states (such as matching, partial, or unstarted).

For details, see [UI Shell and Design System](#5.3).

Sources: [src/decompnet/app/static/app.js:1-139]()

---

## 5.4 Collaboration Rooms and Tunnels

Collaboration features span `collab.py`, `service.py`, and `forkroom.py`, enabling multiple users or agents to coordinate decompilation efforts. The subsystem supports hosting or joining shared rooms, establishing Cloudflare quick tunnels or direct local area network (LAN) hosting, synchronizing claims, symbol renames, and structure definitions, generating shareable invite links, and performing remote match verification.

For details, see [Collaboration Rooms and Tunnels](#5.4).

Sources: [src/decompnet/app/server.py:36-37]()

---

