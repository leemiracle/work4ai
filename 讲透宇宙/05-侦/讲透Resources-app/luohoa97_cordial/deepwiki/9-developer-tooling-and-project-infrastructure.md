<!-- source: DeepWiki mcp.deepwiki.com · repo luohoa97/cordial · page 9 Developer Tooling and Project Infrastructure · fetched 2026-11-16 -->

# Developer Tooling and Project Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cordial-runtime/src/recording.rs](crates/cordial-runtime/src/recording.rs)
- [crates/cordial-shell/src/branding.rs](crates/cordial-shell/src/branding.rs)
- [docs/adr/ADR-059-recording-is-the-swapchain-read-on-a-timer-handed-to-ffmpeg.md](docs/adr/ADR-059-recording-is-the-swapchain-read-on-a-timer-handed-to-ffmpeg.md)
- [docs/recording.md](docs/recording.md)
- [packaging/icons/hicolor/scalable/apps/io.github.luohoa97.Cordial.Frostbite.svg](packaging/icons/hicolor/scalable/apps/io.github.luohoa97.Cordial.Frostbite.svg)
- [site/compare.html](site/compare.html)
- [site/index.html](site/index.html)
- [site/robots.txt](site/robots.txt)
- [site/sitemap.xml](site/sitemap.xml)
- [tools/cordial-mcp.py](tools/cordial-mcp.py)

</details>



This page provides an overview of the developer tooling, harness scripts, issue automation, website, and documentation infrastructure maintained under `tools/` and `site/`. Cordial relies on a suite of testing harnesses, AI agent control surfaces, automated issue bridging, and static site tooling to support development and user onboarding.

For comprehensive details on specific sub-systems, refer to the child pages:
- [E2E Harnesses and Probes](#9.1)
- [Discord Issue Bridge](#9.2)
- [Website and Documentation Site](#9.3)

---

## 9.1. E2E Harnesses and Probes

The `tools/` directory contains various automation scripts, test harnesses, and probes used for end-to-end testing, gesture verification, and engine telemetry analysis. These tools include pointer and keyboard simulation holders, Hyprland drag handlers, touch compositor proxies, text input E2E test scripts, startup freeze surveys, flog channel surveys, Dex method analyzers, and the Sober corpus comparison utilities.

Additionally, developer tooling includes the MCP server implementation in `tools/cordial-mcp.py`, which allows AI agents and external scripts to drive and inspect a running Cordial instance via its control socket (`tools/cordial-mcp.py:61-110`).

```mermaid
graph TD
    subgraph "Natural Language / Agent Space"
        A["AI Agent or Tester"] -->|"Invokes MCP"| B["tools/cordial-mcp.py"]
    end
    subgraph "Code Entity Space"
        B -->|"Connects to Unix Socket"| C["Cordial: Cordial.send()"]
        C -->|"Reads pid()"| D["Process Runtime"]
        D -->|"Exposes Swapchain & Input"| E["native/accessibility.cpp"]
    end
```

Sources: [tools/cordial-mcp.py:1-110]()

---

## 9.2. Discord Issue Bridge

The Discord issue bridge (`tools/discord-bridge`) is a Deno and Cloudflare Worker application that transforms Discord user interactions, commands, and reports directly into GitHub issues. It automates issue forms, tag application, label routing, edit flows, and deployment pipelines. 

This bridge serves as the primary gateway for community bug reports, bridging Discord slash commands and message components into structured GitHub issues complete with logs and environment diagnostics.

For details, see [Discord Issue Bridge](#9.2).

---

## 9.3. Website and Documentation Site

The project web presence and documentation infrastructure are housed under `site/` and built via `tools/docs-site`. The public website comprises static pages (`site/index.html`, `site/compare.html`), structured sitemaps (`site/sitemap.xml`), robots directives (`site/robots.txt`), and branding assets.

The visual identity and branding rules (such as seasonal branding like Frostbite) are governed by `crates/cordial-shell/src/branding.rs` and matching icon vectors like `packaging/icons/hicolor/scalable/apps/io.github.luohoa97.Cordial.Frostbite.svg`.

```mermaid
graph TD
    subgraph "Natural Language / Web Space"
        A["Landing Page"] -->|Refers to| B["site/index.html"]
        C["Comparison Page"] -->|Refers to| D["site/compare.html"]
    end
    subgraph "Code Entity Space"
        E["Branding Engine"] -->|Defines Brand::Frostbite| F["crates/cordial-shell/src/branding.rs"]
        F -->|Selects Icon| G["packaging/icons/hicolor/scalable/apps/io.github.luohoa97.Cordial.Frostbite.svg"]
        H["Sitemap Generator"] -->|Builds| I["site/sitemap.xml"]
    end
```

Sources: [site/index.html:1-31](), [site/sitemap.xml:1-13](), [crates/cordial-shell/src/branding.rs:35-76](), [packaging/icons/hicolor/scalable/apps/io.github.luohoa97.Cordial.Frostbite.svg:1-27]()

---

