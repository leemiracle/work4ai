<!-- source: DeepWiki mcp.deepwiki.com · repo mitmproxy/mitmproxy · extra page React Frontend Components · fetched 2026-11-16 -->

# React Frontend Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mitmproxy/contentviews/_api.py](mitmproxy/contentviews/_api.py)
- [mitmproxy/contentviews/_view_css.py](mitmproxy/contentviews/_view_css.py)
- [mitmproxy/contentviews/_view_javascript.py](mitmproxy/contentviews/_view_javascript.py)
- [test/mitmproxy/contentviews/test__api.py](test/mitmproxy/contentviews/test__api.py)
- [web/src/css/app.less](web/src/css/app.less)
- [web/src/css/badges.less](web/src/css/badges.less)
- [web/src/css/codemirror.less](web/src/css/codemirror.less)
- [web/src/css/command.less](web/src/css/command.less)
- [web/src/css/contentview.less](web/src/css/contentview.less)
- [web/src/css/dropdown.less](web/src/css/dropdown.less)
- [web/src/css/eventlog.less](web/src/css/eventlog.less)
- [web/src/css/flowdetail.less](web/src/css/flowdetail.less)
- [web/src/css/flowtable.less](web/src/css/flowtable.less)
- [web/src/css/footer.less](web/src/css/footer.less)
- [web/src/css/global.less](web/src/css/global.less)
- [web/src/css/header.less](web/src/css/header.less)
- [web/src/css/layout.less](web/src/css/layout.less)
- [web/src/css/modal.less](web/src/css/modal.less)
- [web/src/css/mode.less](web/src/css/mode.less)
- [web/src/css/tabs.less](web/src/css/tabs.less)
- [web/src/js/__tests__/components/EventLog/EventListSpec.tsx](web/src/js/__tests__/components/EventLog/EventListSpec.tsx)
- [web/src/js/__tests__/components/FlowTable/FlowColumnsSpec.tsx](web/src/js/__tests__/components/FlowTable/FlowColumnsSpec.tsx)
- [web/src/js/__tests__/components/FlowTable/FlowRowSpec.tsx](web/src/js/__tests__/components/FlowTable/FlowRowSpec.tsx)
- [web/src/js/__tests__/components/FlowTable/FlowTableHeadSpec.tsx](web/src/js/__tests__/components/FlowTable/FlowTableHeadSpec.tsx)
- [web/src/js/__tests__/components/FlowTable/__snapshots__/FlowColumnsSpec.tsx.snap](web/src/js/__tests__/components/FlowTable/__snapshots__/FlowColumnsSpec.tsx.snap)
- [web/src/js/__tests__/components/FlowTable/__snapshots__/FlowRowSpec.tsx.snap](web/src/js/__tests__/components/FlowTable/__snapshots__/FlowRowSpec.tsx.snap)
- [web/src/js/__tests__/components/FlowTableSpec.tsx](web/src/js/__tests__/components/FlowTableSpec.tsx)
- [web/src/js/__tests__/components/FlowViewSpec.tsx](web/src/js/__tests__/components/FlowViewSpec.tsx)
- [web/src/js/__tests__/components/FooterSpec.tsx](web/src/js/__tests__/components/FooterSpec.tsx)
- [web/src/js/__tests__/components/Header/OptionMenuSpec.tsx](web/src/js/__tests__/components/Header/OptionMenuSpec.tsx)
- [web/src/js/__tests__/components/Header/__snapshots__/MainMenuSpec.tsx.snap](web/src/js/__tests__/components/Header/__snapshots__/MainMenuSpec.tsx.snap)
- [web/src/js/__tests__/components/Header/__snapshots__/OptionMenuSpec.tsx.snap](web/src/js/__tests__/components/Header/__snapshots__/OptionMenuSpec.tsx.snap)
- [web/src/js/__tests__/components/Modal/OptionModalSpec.tsx](web/src/js/__tests__/components/Modal/OptionModalSpec.tsx)
- [web/src/js/__tests__/components/Modes/CaptureSetupSpec.tsx](web/src/js/__tests__/components/Modes/CaptureSetupSpec.tsx)
- [web/src/js/__tests__/components/Modes/LocalDropdownSpec.tsx](web/src/js/__tests__/components/Modes/LocalDropdownSpec.tsx)
- [web/src/js/__tests__/components/Modes/__snapshots__/CaptureSetupSpec.tsx.snap](web/src/js/__tests__/components/Modes/__snapshots__/CaptureSetupSpec.tsx.snap)
- [web/src/js/__tests__/components/Modes/__snapshots__/LocalDropdownSpec.tsx.snap](web/src/js/__tests__/components/Modes/__snapshots__/LocalDropdownSpec.tsx.snap)
- [web/src/js/__tests__/components/Modes/__snapshots__/RegularSpec.tsx.snap](web/src/js/__tests__/components/Modes/__snapshots__/RegularSpec.tsx.snap)
- [web/src/js/__tests__/components/ProxyAppSpec.tsx](web/src/js/__tests__/components/ProxyAppSpec.tsx)
- [web/src/js/__tests__/components/__snapshots__/FlowTableSpec.tsx.snap](web/src/js/__tests__/components/__snapshots__/FlowTableSpec.tsx.snap)
- [web/src/js/__tests__/components/__snapshots__/FlowViewSpec.tsx.snap](web/src/js/__tests__/components/__snapshots__/FlowViewSpec.tsx.snap)
- [web/src/js/__tests__/components/__snapshots__/HeaderSpec.tsx.snap](web/src/js/__tests__/components/__snapshots__/HeaderSpec.tsx.snap)
- [web/src/js/__tests__/components/common/SplitterSpec.tsx](web/src/js/__tests__/components/common/SplitterSpec.tsx)
- [web/src/js/__tests__/components/common/__snapshots__/SplitterSpec.tsx.snap](web/src/js/__tests__/components/common/__snapshots__/SplitterSpec.tsx.snap)
- [web/src/js/__tests__/components/contentviews/CodeEditorSpec.tsx](web/src/js/__tests__/components/contentviews/CodeEditorSpec.tsx)
- [web/src/js/__tests__/components/contentviews/HttpMessageSpec.tsx](web/src/js/__tests__/components/contentviews/HttpMessageSpec.tsx)
- [web/src/js/__tests__/components/contentviews/__snapshots__/CodeEditorSpec.tsx.snap](web/src/js/__tests__/components/contentviews/__snapshots__/CodeEditorSpec.tsx.snap)
- [web/src/js/__tests__/components/contentviews/__snapshots__/HttpMessageSpec.tsx.snap](web/src/js/__tests__/components/contentviews/__snapshots__/HttpMessageSpec.tsx.snap)
- [web/src/js/__tests__/components/contentviews/__snapshots__/LineRendererSpec.tsx.snap](web/src/js/__tests__/components/contentviews/__snapshots__/LineRendererSpec.tsx.snap)
- [web/src/js/__tests__/components/contentviews/__snapshots__/ViewSelectorSpec.tsx.snap](web/src/js/__tests__/components/contentviews/__snapshots__/ViewSelectorSpec.tsx.snap)
- [web/src/js/__tests__/components/helpers/AutoScrollSpec.tsx](web/src/js/__tests__/components/helpers/AutoScrollSpec.tsx)
- [web/src/js/__tests__/ducks/_tflow.ts](web/src/js/__tests__/ducks/_tflow.ts)
- [web/src/js/__tests__/ducks/ui/keyboardSpec.tsx](web/src/js/__tests__/ducks/ui/keyboardSpec.tsx)
- [web/src/js/__tests__/flow/utilsSpec.tsx](web/src/js/__tests__/flow/utilsSpec.tsx)
- [web/src/js/components/CommandBar.tsx](web/src/js/components/CommandBar.tsx)
- [web/src/js/components/EventLog.tsx](web/src/js/components/EventLog.tsx)
- [web/src/js/components/EventLog/EventList.tsx](web/src/js/components/EventLog/EventList.tsx)
- [web/src/js/components/FlowTable.tsx](web/src/js/components/FlowTable.tsx)
- [web/src/js/components/FlowTable/FlowColumns.tsx](web/src/js/components/FlowTable/FlowColumns.tsx)
- [web/src/js/components/FlowTable/FlowRow.tsx](web/src/js/components/FlowTable/FlowRow.tsx)
- [web/src/js/components/FlowView.tsx](web/src/js/components/FlowView.tsx)
- [web/src/js/components/FlowView/Messages.tsx](web/src/js/components/FlowView/Messages.tsx)
- [web/src/js/components/FlowView/TcpMessages.tsx](web/src/js/components/FlowView/TcpMessages.tsx)
- [web/src/js/components/FlowView/UdpMessages.tsx](web/src/js/components/FlowView/UdpMessages.tsx)
- [web/src/js/components/FlowView/WebSocket.tsx](web/src/js/components/FlowView/WebSocket.tsx)
- [web/src/js/components/Footer.tsx](web/src/js/components/Footer.tsx)
- [web/src/js/components/Header/FilterDocs.tsx](web/src/js/components/Header/FilterDocs.tsx)
- [web/src/js/components/Header/FlowMenu.tsx](web/src/js/components/Header/FlowMenu.tsx)
- [web/src/js/components/Header/OptionMenu.tsx](web/src/js/components/Header/OptionMenu.tsx)
- [web/src/js/components/MainView.tsx](web/src/js/components/MainView.tsx)
- [web/src/js/components/Modes/CaptureSetup.tsx](web/src/js/components/Modes/CaptureSetup.tsx)
- [web/src/js/components/Modes/Dns.tsx](web/src/js/components/Modes/Dns.tsx)
- [web/src/js/components/Modes/Local.tsx](web/src/js/components/Modes/Local.tsx)
- [web/src/js/components/Modes/LocalDropdown.tsx](web/src/js/components/Modes/LocalDropdown.tsx)
- [web/src/js/components/Modes/ModeToggle.tsx](web/src/js/components/Modes/ModeToggle.tsx)
- [web/src/js/components/Modes/Regular.tsx](web/src/js/components/Modes/Regular.tsx)
- [web/src/js/components/Modes/Reverse.tsx](web/src/js/components/Modes/Reverse.tsx)
- [web/src/js/components/Modes/Socks.tsx](web/src/js/components/Modes/Socks.tsx)
- [web/src/js/components/Modes/Transparent.tsx](web/src/js/components/Modes/Transparent.tsx)
- [web/src/js/components/Modes/Upstream.tsx](web/src/js/components/Modes/Upstream.tsx)
- [web/src/js/components/Modes/Wireguard.tsx](web/src/js/components/Modes/Wireguard.tsx)
- [web/src/js/components/common/Badge.tsx](web/src/js/components/common/Badge.tsx)
- [web/src/js/components/common/Dropdown.tsx](web/src/js/components/common/Dropdown.tsx)
- [web/src/js/components/common/FileChooser.tsx](web/src/js/components/common/FileChooser.tsx)
- [web/src/js/components/common/Icon.tsx](web/src/js/components/common/Icon.tsx)
- [web/src/js/components/common/Splitter.tsx](web/src/js/components/common/Splitter.tsx)
- [web/src/js/components/contentviews/CodeEditor.tsx](web/src/js/components/contentviews/CodeEditor.tsx)
- [web/src/js/components/contentviews/ContentRenderer.tsx](web/src/js/components/contentviews/ContentRenderer.tsx)
- [web/src/js/components/contentviews/HttpMessage.tsx](web/src/js/components/contentviews/HttpMessage.tsx)
- [web/src/js/components/contentviews/ViewSelector.tsx](web/src/js/components/contentviews/ViewSelector.tsx)
- [web/src/js/components/contentviews/useContentView.tsx](web/src/js/components/contentviews/useContentView.tsx)
- [web/src/js/components/helpers/AutoScroll.tsx](web/src/js/components/helpers/AutoScroll.tsx)
- [web/src/js/ducks/ui/keyboard.tsx](web/src/js/ducks/ui/keyboard.tsx)
- [web/src/js/flow/utils.ts](web/src/js/flow/utils.ts)

</details>



This page documents the architecture, component tree, data flow, and styling system of the mitmweb React frontend, located under `web/src/js/` and `web/src/css/`. The web interface is a single-page React application that communicates with the Tornado backend via WebSockets and REST APIs, rendering real-time network flows, editing requests/responses, managing proxy modes, and executing interactive commands.

---

## 1. Component Hierarchy and Layout Architecture

The frontend application mounts via a root component (`ProxyApp`) which structures the primary screen into a top navigation header, a resizable or split flow table, a flow detail inspection view (`FlowView`), a command execution bar, and a status footer.

```mermaid
graph TD
    ProxyApp["ProxyApp Root Component"] --> Header["Header web/src/js/components/Header/"]
    ProxyApp --> MainSplit["Main Split View web/src/js/components/common/Splitter.tsx"]
    MainSplit --> FlowTable["FlowTable web/src/js/components/FlowTable.tsx"]
    MainSplit --> FlowView["FlowView web/src/js/components/FlowView.tsx"]
    ProxyApp --> CommandBar["CommandBar web/src/js/components/CommandBar.tsx"]
    ProxyApp --> Footer["Footer web/src/js/components/Footer.tsx"]

    Header --> FlowMenu["FlowMenu web/src/js/components/Header/FlowMenu.tsx"]
    Header --> OptionMenu["OptionMenu web/src/js/components/Header/OptionMenu.tsx"]
    
    FlowTable --> FlowColumns["FlowColumns web/src/js/components/FlowTable/FlowColumns.tsx"]
    FlowView --> HttpMessage["HttpMessage web/src/js/components/contentviews/HttpMessage.tsx"]
```
*Diagram 1: Component Tree Hierarchy bridging natural language modules to code file entities.*

Sources: `web/src/js/components/CommandBar.tsx`, `web/src/js/components/FlowTable/FlowColumns.tsx`, `web/src/js/components/contentviews/HttpMessage.tsx`, `web/src/js/components/common/Splitter.tsx`

---

## 2. Flow Table and Column Rendering

The `FlowTable` component renders the list of intercepted or recorded network flows. Each row represents a `Flow` object (`HTTPFlow`, `TCPFlow`, `UDPFlow`, or `DNSFlow`). The table layout, column headers, and individual table cells are defined across `FlowTable.tsx`, `FlowRow.tsx`, and `FlowColumns.tsx`.

### Flow Columns Implementation
Columns are implemented as functional components taking `FlowColumnProps` (`flow`, `rowNumber`) and returning table cell (`<td>`) elements [web/src/js/components/FlowTable/FlowColumns.tsx:25-34](). 

| Column Identifier | File & Entity | Description & Utility |
| :--- | :--- | :--- |
| `tls` | `web/src/js/components/FlowTable/FlowColumns.tsx:36` | Renders a color-coded indicator cell (`col-tls-https` or `col-tls-http`) showing whether TLS is established [web/src/js/components/FlowTable/FlowColumns.tsx:36-47](). |
| `index` | `web/src/js/components/FlowTable/FlowColumns.tsx:50` | Displays the 1-based row index (`rowNumber + 1`) [web/src/js/components/FlowTable/FlowColumns.tsx:50-53](). |
| `icon` | `web/src/js/components/FlowTable/FlowColumns.tsx:70` | Resolves resource type using `getResourceType(flow)` [web/src/js/flow/utils.ts:214]() and maps it to a Lucide icon (`file`, `code`, `braces`, `palette`, `image`, `cable`, `globe`, etc.) [web/src/js/components/FlowTable/FlowColumns.tsx:55-78](). |
| `path` | `web/src/js/components/FlowTable/FlowColumns.tsx:80` | Displays request path (`mainPath(flow)`), replay status badges, interception pause icons, and error warnings [web/src/js/components/FlowTable/FlowColumns.tsx:80-122](). |
| `method` | `web/src/js/components/FlowTable/FlowColumns.tsx:125` | Renders HTTP method inside a `Badge` component [web/src/js/components/FlowTable/FlowColumns.tsx:125-130](). |
| `status` | `web/src/js/components/FlowTable/FlowColumns.tsx:137` | Displays HTTP status code with semantic color classing via `statusClass(code)` [web/src/js/components/FlowTable/FlowColumns.tsx:137-148](). |
| `size` | `web/src/js/components/FlowTable/FlowColumns.tsx:151` | Formats total size using `formatSize(getTotalSize(flow))` [web/src/js/components/FlowTable/FlowColumns.tsx:151-153]() [web/src/js/flow/utils.ts:174](). |
| `time` | `web/src/js/components/FlowTable/FlowColumns.tsx:156` | Computes request duration delta between `startTime(flow)` and `endTime(flow)` [web/src/js/components/FlowTable/FlowColumns.tsx:156-164]() [web/src/js/flow/utils.ts:138-172](). |
| `quickactions` | `web/src/js/components/FlowTable/FlowColumns.tsx:177` | Renders quick-action buttons for resuming intercepted flows or replaying requests [web/src/js/components/FlowTable/FlowColumns.tsx:177-209](). |

Sources: `web/src/js/components/FlowTable/FlowColumns.tsx`, `web/src/js/flow/utils.ts`, `web/src/css/flowtable.less`

---

## 3. Flow View and Content Rendering

When a flow is selected, `FlowView` renders detailed inspection tabs (Request, Response, Detail, Timing, Connection, TLS, or WebSocket messages). Content payloads are managed by specialized content view components.

```mermaid
graph TD
    Selection["Flow Selected in UI"] --> FlowView["FlowView Component"]
    FlowView --> HttpMessage["HttpMessage Component web/src/js/components/contentviews/HttpMessage.tsx"]
    HttpMessage --> CheckMode{"Is Edited?"}
    CheckMode -->|Yes| HttpMessageEdit["HttpMessageEdit (CodeEditor) web/src/js/components/contentviews/CodeEditor.tsx"]
    CheckMode -->|No| HttpMessageView["HttpMessageView"]
    HttpMessageView --> ContentHook["useContentView Hook web/src/js/components/contentviews/useContentView.ts"]
    ContentHook --> FetchAPI["MessageUtils.getContentURL() web/src/js/flow/utils.ts"]
    FetchAPI --> TornadoBackend["Tornado REST API /flows/{id}/content"]
```
*Diagram 2: Data flow for inspecting and editing message content.*

### Message Editing and Viewing
The `HttpMessage` component [web/src/js/components/contentviews/HttpMessage.tsx:23]() switches between `HttpMessageView` and `HttpMessageEdit` states:
- **`HttpMessageView`**: Renders content controls, view selectors (`ViewSelector`), file upload replacement via `FileChooser`, and content rendering via `ContentRenderer` [web/src/js/components/contentviews/HttpMessage.tsx:102-179]().
- **`HttpMessageEdit`**: Leverages `CodeEditor` to modify raw message content and dispatches `flowActions.update()` to persist changes back to the backend [web/src/js/components/contentviews/HttpMessage.tsx:50-94]().

Sources: `web/src/js/components/contentviews/HttpMessage.tsx`, `web/src/js/flow/utils.ts`, `web/src/css/flowdetail.less`

---

## 4. Header Menus and Navigation

The header section (`Header`) provides command shortcuts, filtering inputs, file operations (open, save, clear), and configuration toggles through specialized sub-menus like `FlowMenu` and `OptionMenu`.

- **Filter Bar (`.filter-input`)**: Integrates real-time syntax checking and autocomplete popovers for mitmproxy's filter expression DSL [web/src/css/header.less:158-217]().
- **Connection Indicator**: Displays synchronization state with the backend WebSocket (`init`, `fetching`, `established`, `error`, `offline`) [web/src/css/header.less:219-242]().

Sources: `web/src/css/header.less`

---

## 5. Proxy Modes Configuration Panels

The `Modes` view allows users to dynamically configure proxy operation modes (Regular, Reverse, Transparent, SOCKS5, and WireGuard) directly from the browser UI.

### Reverse Proxy Configuration (`Reverse.tsx`)
The `Reverse` component renders a list of active reverse proxy targets, allowing users to configure target protocols, destination hosts, listen ports, and advanced host bindings [web/src/js/components/Modes/Reverse.tsx:28-59]().

```tsx
export default function Reverse() {
    const servers = useAppSelector((state) => state.modes.reverse);
    // Renders ReverseToggleRow for each server instance
}
```
*Each server row encapsulates a `ModeToggle`, protocol dropdown (`ReverseProxyProtocols`), `ValueEditor` for destination specification, and a `Popover` for advanced listen-host/port settings [web/src/js/components/Modes/Reverse.tsx:61-156]().*

Sources: `web/src/js/components/Modes/Reverse.tsx`, `web/src/css/mode.less`

---

## 6. Command Bar and Modals

The `CommandBar` component [web/src/js/components/CommandBar.tsx:130] implements an interactive command-line interface inside the web UI, mirroring mitmproxy's console command prompt:
- **`CommandHelp`**: Displays argument suggestions, signature help (`help` string containing `->`), command documentation, and matching available commands [web/src/js/components/CommandBar.tsx:87-128]().
- **`Results`**: Renders execution output history with automatic DOM scroll anchoring [web/src/js/components/CommandBar.tsx:55-85]().
- **State & Dispatch**: Interacts with backend command registries via `/commands` endpoints and command history stores (`commands.history.get`, `commands.history.add`) [web/src/js/components/CommandBar.tsx:150-166]().

Sources: `web/src/js/components/CommandBar.tsx`, `web/src/css/command.less`

---

## 7. Styling Architecture (Less & CSS Custom Properties)

The frontend styling relies on LESS stylesheets bundled via Vite [web/src/css/app.less:1-17](). Theme switching and component styling are driven by CSS Custom Properties defined in `:root` and overridden under `[data-theme="dark"]` [web/src/css/global.less:4-192]().

### Semantic Design Token Categories
- **Surfaces**: `--mitmweb-bg`, `--mitmweb-bg-alt`, `--mitmweb-bg-muted`, `--mitmweb-bg-hover`, `--mitmweb-bg-active` [web/src/css/global.less:9-14]().
- **Text & Typography**: `--mitmweb-fg`, `--mitmweb-fg-muted`, `--mitmweb-fg-strong`, font family variables [web/src/css/global.less:16-20]().
- **Borders & Shadows**: `--mitmweb-border`, `--mitmweb-border-light`, `--mitmweb-shadow` [web/src/css/global.less:28-31, 94]().
- **State Colors**: `--mitmweb-info`, `--mitmweb-success`, `--mitmweb-danger`, `--mitmweb-warning` [web/src/css/global.less:42-48]().
- **Row Highlighting & Selection**: `--mitmweb-row-highlight`, `--mitmweb-row-selected` [web/src/css/global.less:82-87]().

Sources: `web/src/css/app.less`, `web/src/css/global.less`, `web/src/css/flowtable.less`, `web/src/css/flowdetail.less`, `web/src/css/header.less`, `web/src/css/mode.less`, `web/src/css/layout.less`

---

