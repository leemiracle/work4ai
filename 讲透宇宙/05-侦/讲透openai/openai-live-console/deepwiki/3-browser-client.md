<!-- source: DeepWiki mcp.deepwiki.com · repo openai/openai-live-console · page 3 Browser Client · fetched 2026-11-24 -->

# Browser Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/App.tsx](client/App.tsx)
- [client/main.tsx](client/main.tsx)
- [index.html](index.html)

</details>



The browser client is a React and Vite single-page application responsible for rendering the user interface, managing local audio input/output devices, handling WebRTC peer connections, and synchronizing real-time event streams with the local Node backend. 

```mermaid
graph TD
    sub-graph-html["HTML Entrypoint"]
    IndexHTML["index.html"] --> MainTSX["client/main.tsx"]

    sub-graph-react["React Application"]
    MainTSX --> AppTSX["client/App.tsx"]
    AppTSX --> StateTS["client/state.ts"]
    AppTSX --> SessionTS["client/session.ts"]

    sub-graph-styling["Styling"]
    MainTSX --> StylesCSS["client/styles.css"]

    style IndexHTML fill:none,stroke:#333,stroke-width:2px
    style MainTSX fill:none,stroke:#333,stroke-width:2px
    style AppTSX fill:none,stroke:#333,stroke-width:2px
    style StateTS fill:none,stroke:#333,stroke-width:2px
    style SessionTS fill:none,stroke:#333,stroke-width:2px
    style StylesCSS fill:none,stroke:#333,stroke-width:2px
```
*Figure 1: Frontend Architecture Mapping Natural Language Concepts to Code Entities*

Sources: `client/App.tsx:1-175`, `client/main.tsx:1-6`, `index.html:1-17`

---

## 3.1 BrowserSession and WebRTC Transport

The transport layer coordinates the WebRTC peer connection, WebRTC data channels, ICE gathering phases, and local audio device enumeration. It interacts with the local server to exchange Session Description Protocol (SDP) offers and maintains CSRF-authenticated connections. 

For complete technical details on peer connection lifecycle, microphone and speaker routing, audio level metering, heartbeats, and session teardown, see [BrowserSession and WebRTC Transport](#3.1).

Sources: `client/App.tsx:74-116`

---

## 3.2 UI and State Management

The user interface layer is built around `App` and powered by a reducer-based state management pattern. It normalizes incoming console events, maintains transcript histories, tracks tool activities, and reflects session phases (`idle`, `connecting`, `live`, `closing`, `closed`, `incomplete`, `error`).

```mermaid
graph TD
    Server["LocalNodeServer"] -->|"ConsoleEvent /api/config"| AppComp["App() client/App.tsx"]
    AppComp -->|"dispatch(ConsoleEvent)"| Reducer["reduceEvent() client/state.ts"]
    Reducer -->|"ViewState"| UI["UI Rendering"]
    AppComp -->|"BrowserSession API"| Session["BrowserSession client/session.ts"]

    style Server fill:none,stroke:#333,stroke-width:2px
    style AppComp fill:none,stroke:#333,stroke-width:2px
    style Reducer fill:none,stroke:#333,stroke-width:2px
    style UI fill:none,stroke:#333,stroke-width:2px
    style Session fill:none,stroke:#333,stroke-width:2px
```
*Figure 2: Event Flow and State Reduction Mapping*

For complete technical details on component composition, reducer state shapes, styling conventions, and the entrypoint configuration, see [UI and State Management](#3.2).

Sources: `client/App.tsx:1-175`, `client/main.tsx:1-6`, `index.html:1-17`

---

