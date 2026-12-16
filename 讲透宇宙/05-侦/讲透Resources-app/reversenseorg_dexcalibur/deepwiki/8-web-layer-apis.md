<!-- source: DeepWiki mcp.deepwiki.com · repo reversenseorg/dexcalibur · page 8 Web Layer & APIs · fetched 2026-11-16 -->

# Web Layer & APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/DexcaliburEngine.ts](src/DexcaliburEngine.ts)
- [src/DexcaliburProject.ts](src/DexcaliburProject.ts)
- [src/TerminalServer.ts](src/TerminalServer.ts)
- [src/TerminalSession.ts](src/TerminalSession.ts)
- [src/User.ts](src/User.ts)
- [src/UserRole.ts](src/UserRole.ts)
- [src/WebServer.ts](src/WebServer.ts)
- [src/database/EngineDatabase.ts](src/database/EngineDatabase.ts)
- [src/errors/EngineDatabaseException.ts](src/errors/EngineDatabaseException.ts)
- [src/errors/UserServiceException.ts](src/errors/UserServiceException.ts)
- [src/user/UserPreferences.ts](src/user/UserPreferences.ts)
- [src/webapi/auth.web.api.ts](src/webapi/auth.web.api.ts)
- [src/webapi/project.web.api.ts](src/webapi/project.web.api.ts)
- [src/webapi/user.web.api.ts](src/webapi/user.web.api.ts)

</details>



## Purpose & Scope

The web layer of Dexcalibur serves as the primary communication bridge between the core analysis engine and external clients (such as web browsers, command-line clients, automated testing harnesses, and IDE plugins). Centered around the `WebServer` class [src/WebServer.ts:177], the architecture exposes a rich Express-based REST API surface enriched with Model Context Protocol (MCP) metadata, real-time WebSocket communication channels, interactive terminal session managers, and mounted front-end static assets.

This parent page provides a high-level architectural overview of how these sub-systems interact. For comprehensive technical breakdowns, consult the child pages:
- [REST API Surface](#8.1)
- [WebSocket & Terminal Services](#8.2)
- [Web GUIs & Static Assets](#8.3)

```mermaid
graph TD
    Client["Client Request"] --> WebServer["WebServer\n[src/WebServer.ts:177]"]
    WebServer --> REST["REST/MCP APIs\n[DelegateWebApi]"]
    WebServer --> WS["WebSocket Server\n[src/WebsocketServer.ts]"]
    WebServer --> Assets["Web GUIs & Static Assets\n[src/webserver/WebGuiHelper.ts]"]
    
    WS --> Terminal["TerminalServer\n[src/TerminalServer.ts:45]"]
    Terminal --> Session["TerminalSession\n[src/TerminalSession.ts:43]"]

    subCode["Code Entity Mapping"]
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: [src/WebServer.ts:177-185], [src/TerminalServer.ts:45-55], [src/DexcaliburEngine.ts:35-42]*

---

## 8.1 REST API Surface

Dexcalibur structures its HTTP endpoints using the `DelegateWebApi` pattern [src/WebServer.ts:70], allowing modular registration of routes across different functional domains. Request pagination, windowing, and filtering are handled by utility classes like `WebApiWindowing` [src/WebServer.ts:68], ensuring uniform data access controls across endpoints.

The REST API catalogue is partitioned into dedicated domain modules mounted by `WebServer` [src/WebServer.ts:49-88], including project management (`project.web.api.ts` [src/WebServer.ts:56]), code inspection (`code.web.api.ts` [src/WebServer.ts:57]), application control (`app.web.api.ts` [src/WebServer.ts:53]), device interactions (`device.web.api.ts` [src/WebServer.ts:49]), user and session handling (`user.web.api.ts` [src/WebServer.ts:61], `auth.web.api.ts` [src/WebServer.ts:50]), security audits (`audit.web.api.ts` [src/WebServer.ts:71]), filesystem utilities (`fs.web.api.ts` [src/WebServer.ts:60]), health checks (`health.web.api.ts` [src/WebServer.ts:78]), and marketplace plugins (`mkplace.web.api.ts` [src/WebServer.ts:81]). Many routes also declare MCP schema documentation (`McpDoc`) to support AI-driven interactions and tool calling.

For details, see [REST API Surface](#8.1).

```mermaid
graph TD
    Req["HTTP Request"] --> WebServer["WebServer\n[src/WebServer.ts:177]"]
    WebServer --> Delegate["DelegateWebApi\n[src/webapi/DelegateWebApi.ts]"]
    Delegate --> ProjApi["PROJECT_WEB_API\n[src/webapi/project.web.api.ts:45]"]
    Delegate --> AuthApi["AUTH_WEB_API\n[src/webapi/auth.web.api.ts:41]"]
    Delegate --> UserApi["USER_WEB_API\n[src/webapi/user.web.api.ts:33]"]
    
    ProjApi --> ProjMgt["ProjectManager\n[src/project/ProjectManager.ts]"]
    AuthApi --> UserService["UserService\n[src/user/UserService.ts]"]
    UserApi --> UserService
```
*Sources: [src/WebServer.ts:49-88], [src/webapi/project.web.api.ts:45], [src/webapi/auth.web.api.ts:41], [src/webapi/user.web.api.ts:33]*

---

## 8.2 WebSocket & Terminal Services

Real-time streaming, live log observation, and remote shell multiplexing are managed via bidirectional communication channels. The `WebsocketServer` instance [src/DexcaliburEngine.ts:40] handles protocols and services such as statistics tracking (`stat`), terminal multiplexing (`xterm`), and hooking runtime events (`hookm`).

Interactive shells and device execution environments are governed by `TerminalServer` [src/TerminalServer.ts:45], which spawns and manages individual `TerminalSession` instances [src/TerminalSession.ts:43]. These sessions support local process streams (`sh`, `bash`) or direct ADB bridge shells against target devices (`dev`) with ownership validations and permission checks [src/TerminalServer.ts:124-180].

For details, see [WebSocket & Terminal Services](#8.2).

*Sources: [src/DexcaliburEngine.ts:40-41], [src/TerminalServer.ts:45-180], [src/TerminalSession.ts:43-85]*

---

## 8.3 Web GUIs & Static Assets

The web layer also handles the delivery of static front-end applications, template rendering, and administrative user interfaces. Configuration parsing is driven by `WebGuiHelper` and `WebGuiConfiguration` [src/DexcaliburEngine.ts:65-66, src/WebServer.ts:72], which determine whether professional or home UI assets should be mounted.

Static assets—including login pages, notification templates, configuration sheets, and packaged UI bundles—are loaded from the server's asset directories and served under configurable route prefixes with appropriate MIME type resolution (`MimeHelper`) [src/WebServer.ts:156-174].

For details, see [Web GUIs & Static Assets](#8.3).

*Sources: [src/DexcaliburEngine.ts:65-66], [src/WebServer.ts:72-174]*

---

