<!-- source: DeepWiki mcp.deepwiki.com · repo mitmproxy/mitmproxy · extra page Frontend State Management (Ducks) · fetched 2026-11-16 -->

# Frontend State Management (Ducks)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/mitmproxy/test_version.py](test/mitmproxy/test_version.py)
- [web/eslint.config.mjs](web/eslint.config.mjs)
- [web/gen/all](web/gen/all)
- [web/gen/backend_consts.py](web/gen/backend_consts.py)
- [web/gen/options_js.py](web/gen/options_js.py)
- [web/gen/state_js.py](web/gen/state_js.py)
- [web/gen/tflow_js.py](web/gen/tflow_js.py)
- [web/jest.config.js](web/jest.config.js)
- [web/setup-global-jest.js](web/setup-global-jest.js)
- [web/setup-jest.js](web/setup-jest.js)
- [web/src/js/__tests__/backends/websocketSpec.tsx](web/src/js/__tests__/backends/websocketSpec.tsx)
- [web/src/js/__tests__/components/EventLog/__snapshots__/EventListSpec.tsx.snap](web/src/js/__tests__/components/EventLog/__snapshots__/EventListSpec.tsx.snap)
- [web/src/js/__tests__/components/FlowView/ConnectionSpec.tsx](web/src/js/__tests__/components/FlowView/ConnectionSpec.tsx)
- [web/src/js/__tests__/components/Header/FileMenuSpec.tsx](web/src/js/__tests__/components/Header/FileMenuSpec.tsx)
- [web/src/js/__tests__/components/Header/FilterInputSpec.tsx](web/src/js/__tests__/components/Header/FilterInputSpec.tsx)
- [web/src/js/__tests__/components/Header/MenuToggleSpec.tsx](web/src/js/__tests__/components/Header/MenuToggleSpec.tsx)
- [web/src/js/__tests__/components/Header/__snapshots__/FileMenuSpec.tsx.snap](web/src/js/__tests__/components/Header/__snapshots__/FileMenuSpec.tsx.snap)
- [web/src/js/__tests__/components/Header/__snapshots__/FilterInputSpec.tsx.snap](web/src/js/__tests__/components/Header/__snapshots__/FilterInputSpec.tsx.snap)
- [web/src/js/__tests__/components/Header/__snapshots__/MenuToggleSpec.tsx.snap](web/src/js/__tests__/components/Header/__snapshots__/MenuToggleSpec.tsx.snap)
- [web/src/js/__tests__/components/Modal/OptionSpec.tsx](web/src/js/__tests__/components/Modal/OptionSpec.tsx)
- [web/src/js/__tests__/components/Modal/__snapshots__/OptionSpec.tsx.snap](web/src/js/__tests__/components/Modal/__snapshots__/OptionSpec.tsx.snap)
- [web/src/js/__tests__/components/__snapshots__/EventLogSpec.tsx.snap](web/src/js/__tests__/components/__snapshots__/EventLogSpec.tsx.snap)
- [web/src/js/__tests__/components/common/__snapshots__/DropdownSpec.tsx.snap](web/src/js/__tests__/components/common/__snapshots__/DropdownSpec.tsx.snap)
- [web/src/js/__tests__/ducks/_tbackendstate.ts](web/src/js/__tests__/ducks/_tbackendstate.ts)
- [web/src/js/__tests__/ducks/flows/_utilsSpec.ts](web/src/js/__tests__/ducks/flows/_utilsSpec.ts)
- [web/src/js/__tests__/ducks/flows/indexSpec.tsx](web/src/js/__tests__/ducks/flows/indexSpec.tsx)
- [web/src/js/__tests__/ducks/modes/localSpec.tsx](web/src/js/__tests__/ducks/modes/localSpec.tsx)
- [web/src/js/__tests__/ducks/modes/regularSpec.tsx](web/src/js/__tests__/ducks/modes/regularSpec.tsx)
- [web/src/js/__tests__/ducks/modes/reverseSpec.tsx](web/src/js/__tests__/ducks/modes/reverseSpec.tsx)
- [web/src/js/__tests__/ducks/modes/utilsSpec.tsx](web/src/js/__tests__/ducks/modes/utilsSpec.tsx)
- [web/src/js/__tests__/ducks/modes/wireguardSpec.tsx](web/src/js/__tests__/ducks/modes/wireguardSpec.tsx)
- [web/src/js/__tests__/ducks/tutils.ts](web/src/js/__tests__/ducks/tutils.ts)
- [web/src/js/__tests__/ducks/ui/optionEditorSpec.tsx](web/src/js/__tests__/ducks/ui/optionEditorSpec.tsx)
- [web/src/js/__tests__/modes/socksSpec.ts](web/src/js/__tests__/modes/socksSpec.ts)
- [web/src/js/__tests__/modes/transparentSpec.ts](web/src/js/__tests__/modes/transparentSpec.ts)
- [web/src/js/__tests__/urlStateSpec.tsx](web/src/js/__tests__/urlStateSpec.tsx)
- [web/src/js/__tests__/utilsSpec.tsx](web/src/js/__tests__/utilsSpec.tsx)
- [web/src/js/app.tsx](web/src/js/app.tsx)
- [web/src/js/backends/consts.ts](web/src/js/backends/consts.ts)
- [web/src/js/backends/websocket.tsx](web/src/js/backends/websocket.tsx)
- [web/src/js/components/FlowView/Connection.tsx](web/src/js/components/FlowView/Connection.tsx)
- [web/src/js/components/FlowView/DnsMessages.tsx](web/src/js/components/FlowView/DnsMessages.tsx)
- [web/src/js/components/Header.tsx](web/src/js/components/Header.tsx)
- [web/src/js/components/Header/FilterInput.tsx](web/src/js/components/Header/FilterInput.tsx)
- [web/src/js/components/Header/FlowListMenu.tsx](web/src/js/components/Header/FlowListMenu.tsx)
- [web/src/js/components/Modal/OptionInput.tsx](web/src/js/components/Modal/OptionInput.tsx)
- [web/src/js/components/Modes.tsx](web/src/js/components/Modes.tsx)
- [web/src/js/components/Modes/MissingMode.tsx](web/src/js/components/Modes/MissingMode.tsx)
- [web/src/js/components/common/HideInStatic.tsx](web/src/js/components/common/HideInStatic.tsx)
- [web/src/js/ducks/backendState.ts](web/src/js/ducks/backendState.ts)
- [web/src/js/ducks/flows/_backend_actions.ts](web/src/js/ducks/flows/_backend_actions.ts)
- [web/src/js/ducks/flows/_utils.ts](web/src/js/ducks/flows/_utils.ts)
- [web/src/js/ducks/flows/index.ts](web/src/js/ducks/flows/index.ts)
- [web/src/js/ducks/modes.ts](web/src/js/ducks/modes.ts)
- [web/src/js/ducks/modes/local.ts](web/src/js/ducks/modes/local.ts)
- [web/src/js/ducks/modes/regular.ts](web/src/js/ducks/modes/regular.ts)
- [web/src/js/ducks/modes/reverse.ts](web/src/js/ducks/modes/reverse.ts)
- [web/src/js/ducks/modes/socks.ts](web/src/js/ducks/modes/socks.ts)
- [web/src/js/ducks/modes/transparent.ts](web/src/js/ducks/modes/transparent.ts)
- [web/src/js/ducks/modes/utils.ts](web/src/js/ducks/modes/utils.ts)
- [web/src/js/ducks/modes/wireguard.ts](web/src/js/ducks/modes/wireguard.ts)
- [web/src/js/ducks/options.ts](web/src/js/ducks/options.ts)
- [web/src/js/ducks/store.ts](web/src/js/ducks/store.ts)
- [web/src/js/ducks/ui/optionsEditor.ts](web/src/js/ducks/ui/optionsEditor.ts)
- [web/src/js/ducks/ui/tabs.ts](web/src/js/ducks/ui/tabs.ts)
- [web/src/js/flow.ts](web/src/js/flow.ts)
- [web/src/js/flow/export.ts](web/src/js/flow/export.ts)
- [web/src/js/modes/socks.ts](web/src/js/modes/socks.ts)
- [web/src/js/urlState.ts](web/src/js/urlState.ts)
- [web/src/js/utils.ts](web/src/js/utils.ts)

</details>



## Purpose and Scope

This page details the frontend state management architecture of `mitmproxy`'s web interface (`mitmweb`). It covers the Redux Toolkit store implementing the modular 'ducks' pattern, data structures for proxy flows, options, interception modes, UI states, backend synchronization via WebSockets (`WebsocketBackend`), URL state bindings, and auto-generated code pipelines located in `web/gen`.

Sources: `[web/src/js/backends/websocket.tsx:1-59]()`, `[web/src/js/ducks/options.ts:1-52]()`, `[web/src/js/__tests__/ducks/tutils.ts:1-116]()`

---

## Store Architecture and the Ducks Pattern

The state container is built using Redux Toolkit (`@reduxjs/toolkit`), adhering to the "ducks" pattern where actions, action creators, and reducers are collocated within feature-specific modules under `web/src/js/ducks/`.

The global `RootState` aggregates multiple slices including flows, options, backend state, event logs, command bars, proxy modes, and UI components (`[web/src/js/__tests__/ducks/tutils.ts:27-213]()`). The store is instantiated via `TStore` or configured with standard middlewares and reducers (`[web/src/js/__tests__/ducks/tutils.ts:215-223]()`).

```mermaid
graph TD
    subgraph "RootStoreCode [web/src/js/ducks/index.ts]"
        RootStore[RootStore] --> flowsSlice[flowsSlice]
        RootStore --> optionsSlice[optionsSlice]
        RootStore --> backendStateSlice[backendStateSlice]
        RootStore --> eventLogSlice[eventLogSlice]
        RootStore --> modesSlice[modesSlice]
        RootStore --> uiSlice[uiSlice]
    end
    subgraph "BackendSyncCode [web/src/js/backends/websocket.tsx]"
        WebsocketBackend[WebsocketBackend] -->|"dispatch(action)"| RootStore
    end
    subgraph "ReactComponentCode [web/src/js/components/]"
        ReactComponent[ReactComponents] -->|"useAppSelector()"| RootStore
        ReactComponent -->|"useAppDispatch() / thunks"| RootStore
    end

    classDef default stroke:#000,fill:#fff;
```
*Figure 1: Redux Store Architecture mapping to core codebase entities.*

Sources: `[web/src/js/__tests__/ducks/tutils.ts:27-223]()`, `[web/src/js/backends/websocket.tsx:45-59]()`

---

## Flow Management and Data Models

Traffic captured by mitmproxy (HTTP, TCP, UDP, and DNS flows) is managed centrally in the `flows` duck. The flow model supports rich representation, indexing, sorting, and filtering.

### Flow Types and Structures
Flow definitions are strongly typed in `[web/src/js/flow.ts:1-161]()`:
* `HTTPFlow`: Encapsulates `HTTPMessage`, `HTTPRequest`, `HTTPResponse`, and `WebSocketData` (`[web/src/js/flow.ts:20-25]()`).
* `TCPFlow` / `UDPFlow`: Encapsulates message metadata (`[web/src/js/flow.ts:27-35]()`).
* `DNSFlow`: Encapsulates DNS queries, responses, questions, and resource records (`[web/src/js/flow.ts:125-161]()`).
* `Connection`, `Client`, `Server`, `Certificate`: Models underlying transport parameters, TLS handshakes, SNI, ALPN, ciphers, and peer/socket names (`[web/src/js/flow.ts:45-82]()`).

Sources: `[web/src/js/flow.ts:1-161]()`

---

## Options and Interception Configurations

The `options` duck manages mitmproxy's runtime configuration parameters (e.g., `anticache`, `body_size_limit`, `connection_strategy`, `listen_port`) (`[web/src/js/ducks/options.ts:1-52]()`, `[web/src/js/__tests__/ducks/tutils.ts:29-58]()`).

* **`OPTIONS_RECEIVE`**: Action handling initialization and bulk option synchronization from the backend (`[web/src/js/ducks/options.ts:20-41]()`).
* **`OPTIONS_UPDATE`**: Action handling incremental updates to configuration attributes (`[web/src/js/ducks/options.ts:22-48]()`).
* **`update(name, value)`**: Thunk action creator that dispatches UI editor status via `optionsEditor` and performs asynchronous puts to `/options` via `pureSendUpdate` (`[web/src/js/ducks/options.ts:54-81]()`).

```mermaid
sequenceDiagram
    participant OptionsComp as "Options Component"
    participant ThunkUpdate as "update() [web/src/js/ducks/options.ts]"
    participant FetchApiPut as "fetchApi.put() [web/src/js/utils.ts]"
    participant BackendServer as "mitmproxy Server"

    OptionsComp->>ThunkUpdate: "dispatch(update(name, value))"
    ThunkUpdate->>OptionsComp: "dispatch(startUpdate())"
    ThunkUpdate->>FetchApiPut: "pureSendUpdate(name, value, dispatch)"
    FetchApiPut->>BackendServer: "PUT /options"
    BackendServer-->>FetchApiPut: "200 OK"
    FetchApiPut-->>ThunkUpdate: "Response Success"
    ThunkUpdate->>OptionsComp: "dispatch(updateSuccess())"
```
*Figure 2: Option Update Flow sequence from UI component to backend code entities.*

Sources: `[web/src/js/ducks/options.ts:1-81]()`, `[web/src/js/utils.ts:115-124]()`

---

## Backend WebSocket Connection (`WebsocketBackend`)

Real-time synchronization between the Python backend and the React frontend is handled by `WebsocketBackend` defined in `[web/src/js/backends/websocket.tsx:45-195]()`.

### Core Responsibilities
* **Connection Lifecycle**: Establishes a WebSocket connection at `./updates` (using `location.origin` mapped to `ws://` or `wss://`) (`[web/src/js/backends/websocket.tsx:61-73]()`).
* **Initial State Fetching**: On opening (`onOpen`), dispatches `connectionActions.startFetching()`, fetches initial states (`Resource.State`, `Resource.Flows`, `Resource.Events`, `Resource.Options`) via REST endpoints, and then dispatches `connectionActions.finishFetching()` (`[web/src/js/backends/websocket.tsx:75-90]()`).
* **Message Queueing**: Queues outgoing messages if the socket is in the `CONNECTING` state via `sendMessage()` (`[web/src/js/backends/websocket.tsx:170-178]()`).
* **Filter Synchronization**: Subscribes to store updates (`onStoreUpdate`) and forwards modified search/highlight filters to the backend using `flows/updateFilter` messages (`[web/src/js/backends/websocket.tsx:92-109]()`).
* **Dispatch Routing**: Routes incoming JSON messages through `onMessage()` to appropriate duck actions (`FLOWS_ADD`, `FLOWS_UPDATE`, `EVENTS_ADD`, `OPTIONS_UPDATE`, `STATE_UPDATE`) (`[web/src/js/backends/websocket.tsx:123-168]()`).

Sources: `[web/src/js/backends/websocket.tsx:45-195]()`

---

## URL State Synchronization

URL parameters and app states are synchronized to support bookmarking, deep linking, and shareable UI states via helpers implemented in `[web/src/js/urlState.ts:1-1]()`. Changes to filters, selected flows, or active tabs synchronize bidirectionally with browser query strings (`[web/src/js/__tests__/urlStateSpec.tsx:1-1]()`).

Sources: `[web/src/js/__tests__/urlStateSpec.tsx:1-1]()`, `[web/src/js/urlState.ts:1-1]()`

---

## Generated Code (`web/gen`)

To maintain schema consistency between the Python backend and TypeScript frontend, code generation scripts (such as `[web/gen/state_js.py:1-1]()`) compile Python configuration state definitions, schemas, and backend constants into TypeScript types and mock structures (e.g., `[web/src/js/__tests__/ducks/_tbackendstate.ts:1-58]()`, `[web/src/js/ducks/_options_gen.ts]()`).

Sources: `[web/gen/state_js.py:1-1]()`, `[web/src/js/__tests__/ducks/_tbackendstate.ts:1-3]()`

---

