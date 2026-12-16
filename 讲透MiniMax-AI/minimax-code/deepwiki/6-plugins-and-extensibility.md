<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/minimax-code · page 6 Plugins and Extensibility · fetched 2026-12-14 -->

# Plugins and Extensibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/community/groups.md](docs/community/groups.md)
- [docs/community/oncall.md](docs/community/oncall.md)
- [docs/plugins/README.md](docs/plugins/README.md)
- [docs/plugins/host-bindings.md](docs/plugins/host-bindings.md)
- [docs/plugins/package-format-v1.md](docs/plugins/package-format-v1.md)
- [docs/plugins/showcases.md](docs/plugins/showcases.md)
- [schemas/plugins/app-v1.schema.json](schemas/plugins/app-v1.schema.json)
- [schemas/plugins/host-binding-v1.schema.json](schemas/plugins/host-binding-v1.schema.json)
- [schemas/plugins/marketplace-v1.schema.json](schemas/plugins/marketplace-v1.schema.json)

</details>



## Purpose and Scope

This wiki page provides a high-level overview of the MiniMax Code (`mcode`) plugin ecosystem and extensibility model. The plugin architecture enables external authors and internal developers to package capabilities—including MCP servers, connector applications, skills, executable hooks, and host bindings—into standardized portable bundles. 

For detailed technical specifications, refer to the child pages:
- [Plugin Package Format and Schemas](#6.1)
- [Hooks and Host Bindings](#6.2)

Sources: [docs/plugins/README.md:1-16](), [docs/plugins/package-format-v1.md:1-22]()

---

## 6.1. Plugin Package Format and Schemas

The plugin ecosystem relies on strict manifests and JSON schemas defined in `schemas/plugins/` to enforce structure, portable path constraints, and security boundaries. A MiniMax Code plugin bundle is centered around `.minimax-plugin/plugin.json`, adhering to `plugin-v1.schema.json`, alongside auxiliary schemas for applications (`app-v1`), MCP configurations (`mcp-v1`), host bindings (`host-binding-v1`), and marketplace catalogs (`marketplace-v1`).

Local validation tooling—specifically `tools/plugins/validate-plugin.mjs`—allows authors to test packages against these schemas before submitting them to official registries [docs/plugins/README.md:53-74](). 

```mermaid
graph TD
    PluginDirectory["PluginDirectory"] --> PluginSchema["plugin-v1.schema.json"]
    PluginDirectory --> AppSchema["app-v1.schema.json"]
    PluginDirectory --> McpSchema["mcp-v1.schema.json"]
    PluginDirectory --> HostSchema["host-binding-v1.schema.json"]
    PluginSchema --> Validator["tools/plugins/validate-plugin.mjs"]
    AppSchema --> Validator
    McpSchema --> Validator
    HostSchema --> Validator
    Validator --> ValidationResult["ValidationResult"]
```
*Diagram 1: Plugin validation flow bridging directory layout to `tools/plugins/validate-plugin.mjs` and `schemas/plugins/`.*

For deep technical details on manifest structures, portable path restrictions, content digest test vectors, and validation scripts, see [Plugin Package Format and Schemas](#6.1).

Sources: [docs/plugins/README.md:53-74](), [schemas/plugins/app-v1.schema.json:1-25](), [schemas/plugins/marketplace-v1.schema.json:1-15](), [tools/plugins/validate-plugin.mjs:1-15]()

---

## 6.2. Hooks and Host Bindings

Plugins interact with agent execution and system capabilities through synchronous command hooks and optional host bindings. Hooks (`type=command`) execute during turn assembly and lifecycle events (such as `UserPromptSubmit` or `Stop`), operating within the turn workspace using environment variables like `PLUGIN_ROOT` [docs/plugins/package-format-v1.md:63-89]().

Host bindings allow official plugins (such as browser and computer control features) to securely reuse native host capabilities without deploying secondary daemons or custom runtimes. These capabilities map logical tool names (e.g., `browser.control` invoking `browser.use@1`) to host-managed execution contexts while enforcing strict provenance and permission checks [docs/plugins/host-bindings.md:1-59]().

```mermaid
graph TD
    TurnRunner["TurnRunner"] --> PluginHookLifecycle["PluginHookLifecycle"]
    PluginHookLifecycle --> CommandHandler["commandHandler"]
    TurnRunner --> HostBindingManager["HostBindingManager"]
    HostBindingManager --> HostCapability["hostCapability"]
    HostCapability --> McpBrowser["mcp_browser"]
```
*Diagram 2: Hook and host binding integration inside `TurnRunner` and `HostBindingManager`.*

For deep technical details on hook event dispatching, capability attribution, TUI hook message projections, and security policies, see [Hooks and Host Bindings](#6.2).

Sources: [docs/plugins/host-bindings.md:1-73](), [docs/plugins/package-format-v1.md:63-96]()

---

