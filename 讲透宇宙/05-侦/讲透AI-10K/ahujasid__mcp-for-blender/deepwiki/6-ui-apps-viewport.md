<!-- source: DeepWiki mcp.deepwiki.com · repo ahujasid/mcp-for-blender · page 6 UI Apps & Viewport · fetched 2026-11-19 -->

# UI Apps & Viewport

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/blender_mcp/apps/viewport.html](src/blender_mcp/apps/viewport.html)
- [src/blender_mcp/openai_apps.py](src/blender_mcp/openai_apps.py)
- [tests/test_addon_updater.py](tests/test_addon_updater.py)
- [tests/test_consolidated_tools.py](tests/test_consolidated_tools.py)
- [tests/test_worldlabs.py](tests/test_worldlabs.py)

</details>



This section provides a high-level overview of the OpenAI Apps and interactive viewport UI surface served by the MCP server. These capabilities allow clients supporting MCP UI extensions to render interactive HTML viewports, thumbnail asset pickers, and context-aware app-only tools directly within the chat interface.

Sources: `src/blender_mcp/openai_apps.py:1-18`, `src/blender_mcp/apps/viewport.html:1-36`

---

## 6.1 Viewport App

The viewport app delivers a live HTML5 surface (`src/blender_mcp/apps/viewport.html`) into supported MCP client chat threads. It tracks session state via sequence numbers (`seq`), handles asynchronous screenshot captures from Blender, and supports interactive picking where clicking an element on the viewport image references the underlying 3D object for subsequent messages.

For technical details, implementation specifics of the viewport store, capture/pick flows, and sequence tracking, see [Viewport App](#6.1).

### Viewport Interaction Flow

```mermaid
graph TD
    User["UserAction"] -->|ClickPick| ViewportHTML["src/blender_mcp/apps/viewport.html"]
    ViewportHTML -->|PostMessageJSONRPC| MCPClient["MCPClientRuntime"]
    MCPClient -->|ViewportCapture| BlenderSocket["BlenderConnection"]
    
    style User fill:none,stroke:#000,stroke-width:1px
    style ViewportHTML fill:none,stroke:#000,stroke-width:1px
    style MCPClient fill:none,stroke:#000,stroke-width:1px
    style BlenderSocket fill:none,stroke:#000,stroke-width:1px
```

Sources: `src/blender_mcp/apps/viewport.html:133-193`, `src/blender_mcp/apps/viewport.html:1-30`

---

## 6.2 OpenAI Apps Integration

The server-side module `src/blender_mcp/openai_apps.py` manages client capability negotiation (`supports_apps`, `supports_openai_forms`) and resource metadata mapping for UI surfaces. It defines app-only tools via metadata visibility settings (`is_app_only`), supports thumbnail grid rendering for asset search results through form elicitation (`pick_asset`), and structures JSON-RPC interactions for OpenAI extensions.

For deeper technical documentation on resource metadata, app-only tool definitions, and extension test suites, see [OpenAI Apps Integration](#6.2).

### Capability Negotiation & Elicitation Pipeline

```mermaid
graph TD
    ChatPrompt["LLMClientPrompt"] -->|CheckCapabilities| OpenAIApps["src/blender_mcp/openai_apps.py"]
    OpenAIApps -->|SupportsApps| AppExtension["io.modelcontextprotocol/ui"]
    OpenAIApps -->|SupportsForms| Elicitation["openai/elicitation/create"]
    Elicitation -->|PickerSchema| AssetGrid["PickerOptionThumbnailGrid"]
    
    style ChatPrompt fill:none,stroke:#000,stroke-width:1px
    style OpenAIApps fill:none,stroke:#000,stroke-width:1px
    style AppExtension fill:none,stroke:#000,stroke-width:1px
    style Elicitation fill:none,stroke:#000,stroke-width:1px
    style AssetGrid fill:none,stroke:#000,stroke-width:1px
```

Sources: `src/blender_mcp/openai_apps.py:36-110`, `src/blender_mcp/openai_apps.py:126-184`

---

