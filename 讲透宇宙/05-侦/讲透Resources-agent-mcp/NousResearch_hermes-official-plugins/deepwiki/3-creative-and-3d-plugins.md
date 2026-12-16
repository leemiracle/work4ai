<!-- source: DeepWiki mcp.deepwiki.com · repo NousResearch/hermes-official-plugins · page 3 Creative and 3D Plugins · fetched 2026-11-16 -->

# Creative and 3D Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [blender/.gitignore](blender/.gitignore)
- [blender/LICENSE](blender/LICENSE)
- [blender/README.md](blender/README.md)
- [blender/VERIFICATION.md](blender/VERIFICATION.md)
- [blender/mcp.json](blender/mcp.json)
- [blender/plugin.json](blender/plugin.json)
- [blender/skills/blender/SKILL.md](blender/skills/blender/SKILL.md)
- [blender/skills/blender/references/setup.md](blender/skills/blender/references/setup.md)
- [meshy/README.md](meshy/README.md)
- [meshy/plugin.json](meshy/plugin.json)
- [meshy/skills/meshy-3d/SKILL.md](meshy/skills/meshy-3d/SKILL.md)
- [touchdesigner/README.md](touchdesigner/README.md)
- [touchdesigner/plugin.json](touchdesigner/plugin.json)

</details>



The Creative and 3D plugins suite in `hermes-official-plugins` bridges natural language agent workflows with professional 3D generation, scene manipulation, and real-time graphics software. This category includes integrations for cloud-based AI 3D asset generation ([Meshy Plugin](#3.1)), local desktop scene scripting ([Blender Plugin](#3.2)), and generative interactive visuals ([TouchDesigner Plugin](#3.3)). Each integration pairs an MCP server configuration with specialized workflow skills and UI extensions.

Sources: `meshy/README.md:1-22` [meshy/README.md:1-22](), `blender/README.md:1-42` [blender/README.md:1-42](), `touchdesigner/README.md:1-19` [touchdesigner/README.md:1-19]()

---

## 3.1. Meshy Plugin

The Meshy plugin integrates Meshy AI's cloud-based 3D generation pipeline into Hermes. It enables text-to-3d, image-to-3d, texturing, rigging, animation, and 3D-print preparation using a first-party Node.js MCP server executed via `npx` [meshy/README.md:7-17](). 

The plugin defines credit-spending safeguards (`spend_limit: 200`), cost declarations per tool in `plugin.json`, and desktop surfaces featuring inline `::meshy-model` three.js previews and gallery widgets [meshy/plugin.json:24-86]().

```mermaid
graph TD
    A["Natural Language Prompt"] --> B["meshy-3d Skill (SKILL.md)"]
    B --> C["Meshy MCP Server (plugin.json)"]
    C --> D["npx @meshy-ai/meshy-mcp-server@0.6.5"]
    D --> E["Meshy Cloud API"]
    
    classDef default stroke:#000,fill:#fff;
```
Sources: `meshy/plugin.json:1-150` [meshy/plugin.json:1-150](), `meshy/README.md:1-120` [meshy/README.md:1-120](), `meshy/skills/meshy-3d/SKILL.md:1-59` [meshy/skills/meshy-3d/SKILL.md:1-59]()

For details, see [Meshy Plugin](#3.1).

---

## 3.2. Blender Plugin

The Blender plugin connects Hermes to the official Blender Lab MCP server (`blender-mcp`) using an isolated `uv` tool environment pinned to a specific Git revision (`2cea8d566dde07fbac28a61d698909d69724e853`) [blender/mcp.json:3-14](), [blender/README.md:7-34](). 

The MCP server communicates over a loopback TCP bridge (`127.0.0.1:9876`) with an add-on running inside Blender [blender/skills/blender/references/setup.md:7-12](). The bundled `blender` skill handles automatic detection, headless or graphical launching (`--online-mode`), and extension bootstrap [blender/skills/blender/SKILL.md:1-38]().

```mermaid
graph TD
    A["User Request: Scene Query"] --> B["blender Skill (SKILL.md)"]
    B --> C["stdio MCP Server (mcp.json)"]
    C --> D["uv Tool Environment (blender-mcp)"]
    D --> E["TCP Bridge (127.0.0.1:9876)"]
    E --> F["Blender Add-on Instance"]
    
    classDef default stroke:#000,fill:#fff;
```
Sources: `blender/mcp.json:1-15` [blender/mcp.json:1-15](), `blender/README.md:1-42` [blender/README.md:1-42](), `blender/skills/blender/SKILL.md:1-38](), `blender/skills/blender/references/setup.md:1-22` [blender/skills/blender/references/setup.md:1-22]()

For details, see [Blender Plugin](#3.2).

---

## 3.3. TouchDesigner Plugin

The TouchDesigner plugin (registered under the short manifest name `td` to comply with wire-format function-name length limits) drives live TouchDesigner instances via 404.zero's **twozero** plugin [touchdesigner/README.md:7-46](). 

The integration exposes Streamable HTTP endpoints on `127.0.0.1:40404` and bundles the `touchdesigner-mcp` workflow skill containing over 20 reference files covering GLSL, audio-reactive nodes, 3D scene construction, and DAT scripting [touchdesigner/README.md:7-19]().

Sources: `touchdesigner/README.md:1-72` [touchdesigner/README.md:1-71](), `touchdesigner/plugin.json:1-22` [touchdesigner/plugin.json:1-22]()

For details, see [TouchDesigner Plugin](#3.3).

---

