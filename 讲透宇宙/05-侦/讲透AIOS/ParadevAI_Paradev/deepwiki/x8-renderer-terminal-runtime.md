<!-- source: DeepWiki mcp.deepwiki.com · repo ParadevAI/Paradev · extra page Renderer Terminal Runtime · fetched 2026-11-16 -->

# Renderer Terminal Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/desktop/src/lib/trpc/routers/terminal/terminal.ts](apps/desktop/src/lib/trpc/routers/terminal/terminal.ts)
- [apps/desktop/src/main/lib/terminal-escape-filter.test.ts](apps/desktop/src/main/lib/terminal-escape-filter.test.ts)
- [apps/desktop/src/main/lib/terminal-escape-filter.ts](apps/desktop/src/main/lib/terminal-escape-filter.ts)
- [apps/desktop/src/main/lib/terminal-history.ts](apps/desktop/src/main/lib/terminal-history.ts)
- [apps/desktop/src/main/lib/terminal-host/client.ts](apps/desktop/src/main/lib/terminal-host/client.ts)
- [apps/desktop/src/main/lib/terminal-host/headless-emulator.test.ts](apps/desktop/src/main/lib/terminal-host/headless-emulator.test.ts)
- [apps/desktop/src/main/lib/terminal-host/headless-emulator.ts](apps/desktop/src/main/lib/terminal-host/headless-emulator.ts)
- [apps/desktop/src/main/lib/terminal/session.test.ts](apps/desktop/src/main/lib/terminal/session.test.ts)
- [apps/desktop/src/main/lib/terminal/session.ts](apps/desktop/src/main/lib/terminal/session.ts)
- [apps/desktop/src/main/lib/terminal/types.ts](apps/desktop/src/main/lib/terminal/types.ts)
- [apps/desktop/src/main/terminal-host/pty-subprocess-ipc.ts](apps/desktop/src/main/terminal-host/pty-subprocess-ipc.ts)
- [apps/desktop/src/main/terminal-host/pty-subprocess.ts](apps/desktop/src/main/terminal-host/pty-subprocess.ts)
- [apps/desktop/src/main/terminal-host/session-shell-ready.test.ts](apps/desktop/src/main/terminal-host/session-shell-ready.test.ts)
- [apps/desktop/src/main/terminal-host/session.test.ts](apps/desktop/src/main/terminal-host/session.test.ts)
- [apps/desktop/src/main/terminal-host/session.ts](apps/desktop/src/main/terminal-host/session.ts)
- [apps/desktop/src/renderer/lib/terminal/clipboard-base64.test.ts](apps/desktop/src/renderer/lib/terminal/clipboard-base64.test.ts)
- [apps/desktop/src/renderer/lib/terminal/clipboard-base64.ts](apps/desktop/src/renderer/lib/terminal/clipboard-base64.ts)
- [apps/desktop/src/renderer/lib/terminal/font-settle.test.ts](apps/desktop/src/renderer/lib/terminal/font-settle.test.ts)
- [apps/desktop/src/renderer/lib/terminal/font-settle.ts](apps/desktop/src/renderer/lib/terminal/font-settle.ts)
- [apps/desktop/src/renderer/lib/terminal/launch-command.test.ts](apps/desktop/src/renderer/lib/terminal/launch-command.test.ts)
- [apps/desktop/src/renderer/lib/terminal/launch-command.ts](apps/desktop/src/renderer/lib/terminal/launch-command.ts)
- [apps/desktop/src/renderer/lib/terminal/parser-idle-gate.test.ts](apps/desktop/src/renderer/lib/terminal/parser-idle-gate.test.ts)
- [apps/desktop/src/renderer/lib/terminal/parser-idle-gate.ts](apps/desktop/src/renderer/lib/terminal/parser-idle-gate.ts)
- [apps/desktop/src/renderer/lib/terminal/terminal-addons.ts](apps/desktop/src/renderer/lib/terminal/terminal-addons.ts)
- [apps/desktop/src/renderer/lib/terminal/terminal-parking.ts](apps/desktop/src/renderer/lib/terminal/terminal-parking.ts)
- [apps/desktop/src/renderer/lib/terminal/terminal-runtime-registry.test.ts](apps/desktop/src/renderer/lib/terminal/terminal-runtime-registry.test.ts)
- [apps/desktop/src/renderer/lib/terminal/terminal-runtime-registry.ts](apps/desktop/src/renderer/lib/terminal/terminal-runtime-registry.ts)
- [apps/desktop/src/renderer/lib/terminal/terminal-runtime.ts](apps/desktop/src/renderer/lib/terminal/terminal-runtime.ts)
- [apps/desktop/src/renderer/lib/terminal/terminal-ws-transport.test.ts](apps/desktop/src/renderer/lib/terminal/terminal-ws-transport.test.ts)
- [apps/desktop/src/renderer/lib/terminal/terminal-ws-transport.ts](apps/desktop/src/renderer/lib/terminal/terminal-ws-transport.ts)
- [apps/desktop/src/renderer/lib/terminal/terminalInputModeReclaimer.test.ts](apps/desktop/src/renderer/lib/terminal/terminalInputModeReclaimer.test.ts)
- [apps/desktop/src/renderer/lib/terminal/terminalInputModeReclaimer.ts](apps/desktop/src/renderer/lib/terminal/terminalInputModeReclaimer.ts)
- [apps/desktop/src/renderer/lib/terminal/write-coalescer.test.ts](apps/desktop/src/renderer/lib/terminal/write-coalescer.test.ts)
- [apps/desktop/src/renderer/lib/terminal/write-coalescer.ts](apps/desktop/src/renderer/lib/terminal/write-coalescer.ts)
- [apps/desktop/src/renderer/react-query/workspaces/bootstrap-open-worktree.ts](apps/desktop/src/renderer/react-query/workspaces/bootstrap-open-worktree.ts)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/hooks/usePaneRegistry/components/TerminalPane/TerminalPane.tsx](apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/hooks/usePaneRegistry/components/TerminalPane/TerminalPane.tsx)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/hooks/usePaneRegistry/usePaneRegistry.tsx](apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/hooks/usePaneRegistry/usePaneRegistry.tsx)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/page.tsx](apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/page.tsx)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/types.ts](apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/types.ts)
- [apps/desktop/src/renderer/screens/main/components/WorkspaceView/ContentView/TabsContent/TabContentContextMenu.tsx](apps/desktop/src/renderer/screens/main/components/WorkspaceView/ContentView/TabsContent/TabContentContextMenu.tsx)
- [apps/desktop/src/renderer/screens/main/components/WorkspaceView/ContentView/TabsContent/TabView/TabPane.tsx](apps/desktop/src/renderer/screens/main/components/WorkspaceView/ContentView/TabsContent/TabView/TabPane.tsx)
- [apps/desktop/src/renderer/screens/main/components/WorkspaceView/ContentView/TabsContent/TabView/index.tsx](apps/desktop/src/renderer/screens/main/components/WorkspaceView/ContentView/TabsContent/TabView/index.tsx)
- [apps/desktop/src/renderer/screens/main/components/WorkspaceView/ContentView/TabsContent/Terminal/Terminal.tsx](apps/desktop/src/renderer/screens/main/components/WorkspaceView/ContentView/TabsContent/Terminal/Terminal.tsx)
- [apps/desktop/src/renderer/screens/main/components/WorkspaceView/ContentView/TabsContent/Terminal/config.ts](apps/desktop/src/renderer/screens/main/components/WorkspaceView/ContentView/TabsContent/Terminal/config.ts)
- [apps/desktop/src/renderer/screens/main/components/WorkspaceView/ContentView/TabsContent/Terminal/helpers.ts](apps/desktop/src/renderer/screens/main/components/WorkspaceView/ContentView/TabsContent/Terminal/helpers.ts)
- [apps/desktop/src/renderer/screens/main/components/WorkspaceView/ContentView/TabsContent/Terminal/hooks/useTerminalLifecycle.test.ts](apps/desktop/src/renderer/screens/main/components/WorkspaceView/ContentView/TabsContent/Terminal/hooks/useTerminalLifecycle.test.ts)
- [apps/desktop/src/renderer/screens/main/components/WorkspaceView/ContentView/TabsContent/Terminal/hooks/useTerminalLifecycle.ts](apps/desktop/src/renderer/screens/main/components/WorkspaceView/ContentView/TabsContent/Terminal/hooks/useTerminalLifecycle.ts)
- [apps/desktop/src/renderer/screens/main/components/WorkspaceView/ContentView/TabsContent/Terminal/hooks/useTerminalRefs.ts](apps/desktop/src/renderer/screens/main/components/WorkspaceView/ContentView/TabsContent/Terminal/hooks/useTerminalRefs.ts)
- [apps/desktop/src/renderer/screens/main/components/WorkspaceView/ContentView/TabsContent/Terminal/v1-terminal-cache.ts](apps/desktop/src/renderer/screens/main/components/WorkspaceView/ContentView/TabsContent/Terminal/v1-terminal-cache.ts)
- [apps/desktop/src/renderer/stores/tabs/actions/move-pane.test.ts](apps/desktop/src/renderer/stores/tabs/actions/move-pane.test.ts)
- [apps/desktop/src/renderer/stores/tabs/actions/move-pane.ts](apps/desktop/src/renderer/stores/tabs/actions/move-pane.ts)
- [apps/desktop/src/renderer/stores/tabs/store.ts](apps/desktop/src/renderer/stores/tabs/store.ts)
- [apps/desktop/src/renderer/stores/tabs/terminal-callbacks.ts](apps/desktop/src/renderer/stores/tabs/terminal-callbacks.ts)
- [apps/desktop/src/renderer/stores/tabs/types.ts](apps/desktop/src/renderer/stores/tabs/types.ts)
- [apps/desktop/src/renderer/stores/tabs/utils.test.ts](apps/desktop/src/renderer/stores/tabs/utils.test.ts)
- [apps/desktop/src/renderer/stores/tabs/utils.ts](apps/desktop/src/renderer/stores/tabs/utils.ts)
- [apps/desktop/src/renderer/stores/tabs/utils/terminal-cleanup.ts](apps/desktop/src/renderer/stores/tabs/utils/terminal-cleanup.ts)
- [apps/desktop/src/shared/tabs-types.ts](apps/desktop/src/shared/tabs-types.ts)
- [packages/host-service/src/terminal/terminal-mode-tracker.test.ts](packages/host-service/src/terminal/terminal-mode-tracker.test.ts)
- [packages/host-service/src/terminal/terminal-mode-tracker.ts](packages/host-service/src/terminal/terminal-mode-tracker.ts)
- [packages/host-service/src/terminal/terminal.adoption.node-test.ts](packages/host-service/src/terminal/terminal.adoption.node-test.ts)
- [packages/host-service/src/terminal/terminal.seq-catchup.node-test.ts](packages/host-service/src/terminal/terminal.seq-catchup.node-test.ts)
- [packages/host-service/src/terminal/terminal.ts](packages/host-service/src/terminal/terminal.ts)
- [packages/host-service/src/trpc/router/terminal/terminal.ts](packages/host-service/src/trpc/router/terminal/terminal.ts)
- [packages/shared/src/leaked-input-mode-reclaim.ts](packages/shared/src/leaked-input-mode-reclaim.ts)
- [plans/20260425-v2-terminal-rendering-divergences.md](plans/20260425-v2-terminal-rendering-divergences.md)

</details>



## Purpose and Scope

The Renderer Terminal Runtime manages `xterm.js` instances, WebSockets, stream catch-up, and rendering optimizations within the Paradev Electron desktop renderer. It decouples the DOM container lifecycle from the underlying PTY transport session using a registry pattern, enabling terminals to survive workspace switching, layout reflows, and temporary network disconnections without losing state or scrollback history.

Sources: `apps/desktop/src/renderer/lib/terminal/terminal-runtime.ts` `[apps/desktop/src/renderer/lib/terminal/terminal-runtime.ts:46-78]()`, `apps/desktop/src/renderer/lib/terminal/terminal-runtime-registry.ts` `[apps/desktop/src/renderer/lib/terminal/terminal-runtime-registry.ts:66-86]()`

---

## 1. Terminal Runtime Registry & Lifecycle

The `TerminalRuntimeRegistryImpl` class maintains a global registry of terminal runtimes (`TerminalRuntime`) and their associated WebSocket transports (`TerminalTransport`) across tabs and panes `[apps/desktop/src/renderer/lib/terminal/terminal-runtime-registry.ts:66-80]()`. 

When a terminal pane mounts, `TerminalRuntimeRegistry.mount()` checks whether an existing `TerminalRuntime` exists for the given `terminalId`. If not, it provisions a new headless xterm instance, loads registered addons, and attaches it to a detached wrapper element `[apps/desktop/src/renderer/lib/terminal/terminal-runtime-registry.ts:187-204]`. This decoupled wrapper approach lets the DOM container be re-parented or unmounted entirely without disposing the xterm instance or losing output.

### Terminal Registry Architecture

```mermaid
graph TD
  A["TerminalPaneUI"] --> B["TerminalRuntimeRegistryImpl"]
  B --> C["RegistryEntry"]
  C --> D["TerminalRuntime"]
  C --> E["TerminalTransport"]
  C --> F["TerminalLinkManager"]
  D --> G["XTerm"]
  D --> H["FitAddon"]
  D --> I["SerializeAddon"]
  E --> J["RelaySocket"]
  
  classDef default font-family:monospace;
```
*Figure 1: Component relationships within the terminal runtime registry.*

Sources: `apps/desktop/src/renderer/lib/terminal/terminal-runtime-registry.ts` `[apps/desktop/src/renderer/lib/terminal/terminal-runtime-registry.ts:49-204]()`, `apps/desktop/src/renderer/lib/terminal/terminal-runtime.ts` `[apps/desktop/src/renderer/lib/terminal/terminal-runtime.ts:46-78]()`

---

## 2. Parking & Memory Management

Because each live `xterm.js` instance with full scrollback and a WebGL context consumes significant memory (~55–70 MB RSS), the registry enforces a parked runtime capacity (`parkedRuntimeCap`, defaulting to `DEFAULT_TERMINAL_PARKED_RUNTIME_CAP`) `[apps/desktop/src/renderer/lib/terminal/terminal-runtime-registry.ts:73-86]`.

When hidden or evicted via LRU policy (`selectRuntimesToEvict`), the runtime's full buffer is serialized via `SerializeAddon` and persisted to `localStorage`, and the underlying `xterm` instance is disposed `[apps/desktop/src/renderer/lib/terminal/terminal-runtime.ts:121-167]`. When the user refocuses or re-mounts the terminal, it is reconstructed from the persisted buffer and synchronized with the PTY stream `[apps/desktop/src/renderer/lib/terminal/terminal-runtime-registry.ts:196-203]`.

### Parking State Flow

```mermaid
graph TD
  A["MountTerminal"] --> B{"RuntimeExists?"}
  B -- "Yes" --> C["AttachWrapperToDOM"]
  B -- "No" --> D["CreateRuntimeAndLoadAddons"]
  D --> E["SerializeExistingOrRestoreBuffer"]
  E --> C
  C --> F["UserSwitchesTabOrHidesPane"]
  F --> G["EvictOrParkRuntime"]
  G --> H["SerializeBufferToLocalStorage"]
  H --> I["DisposeXTermInstance"]
  
  classDef default font-family:monospace;
```
*Figure 2: Terminal parking and LRU eviction cycle.*

Sources: `apps/desktop/src/renderer/lib/terminal/terminal-runtime.ts` `[apps/desktop/src/renderer/lib/terminal/terminal-runtime.ts:121-210]`, `apps/desktop/src/renderer/lib/terminal/terminal-runtime-registry.ts` `[apps/desktop/src/renderer/lib/terminal/terminal-runtime-registry.ts:73-86]()`

---

## 3. Performance Protections: Write Coalescing & Parser Idle Gate

Agent CLIs and build tools frequently emit rapid bursts of small output chunks. Without rate limiting, per-chunk writes trigger immediate parse and DOM render cycles, locking up the renderer thread.

- **Write Coalescer (`WriteCoalescer`)**: Batches incoming PTY data chunks and flushes them into `xterm.write()` once per animation frame (`requestAnimationFrame`) `[apps/desktop/src/renderer/lib/terminal/terminal-ws-transport.ts:123-127]()`.
- **Parser Idle Gate (`ParserIdleGate`)**: Wraps `xterm.write` to monitor parser load `[apps/desktop/src/renderer/lib/terminal/parser-idle-gate.ts]`, `[apps/desktop/src/renderer/lib/terminal/helpers.ts:113-114]()`. During high-volume streams, it defers non-critical decorative updates or heavy DOM reflows until the xterm parser queue is fully idle (`runWhenParserIdle`) `[apps/desktop/src/renderer/lib/terminal/terminal-runtime.ts:14-20]()`.

Sources: `apps/desktop/src/renderer/lib/terminal/terminal-ws-transport.ts` `[apps/desktop/src/renderer/lib/terminal/terminal-ws-transport.ts:123-127]()`, `apps/desktop/src/renderer/lib/terminal/parser-idle-gate.ts` `[]()`

---

## 4. Sequence Anchors & Catch-Up Stream Sync

To prevent output loss or duplication across WebSocket reconnects, the transport uses stream sequence anchors (`seq`) `[apps/desktop/src/renderer/lib/terminal/terminal-ws-transport.ts:57-63]()`. 

When a transport connects, the host sends a `synced` message containing an `epoch`, `seq` index, and sync `mode` (`exact`, `tail`, or `reanchor`) `[apps/desktop/src/renderer/lib/terminal/terminal-ws-transport.ts:57-63]()`. The client persists this anchor (`persistSeqAnchor`) `[apps/desktop/src/renderer/lib/terminal/terminal-seq-anchor.ts]` so that if the connection drops, the subsequent dial requests precisely the byte range missed during the outage.

Sources: `apps/desktop/src/renderer/lib/terminal/terminal-ws-transport.ts` `[apps/desktop/src/renderer/lib/terminal/terminal-ws-transport.ts:57-63]()`, `apps/desktop/src/renderer/lib/terminal/terminal-seq-anchor.ts` `[]()`

---

## 5. Addons & Font Settle

Each runtime initializes with a standard set of xterm addons loaded dynamically `[apps/desktop/src/renderer/lib/terminal/terminal-addons.ts]`:
- `FitAddon`: Dynamically measures container dimensions and calculates column/row geometry `[apps/desktop/src/renderer/lib/terminal/terminal-runtime.ts:49,89]`
- `SerializeAddon`: Captures terminal scrollback buffers for persistence `[apps/desktop/src/renderer/lib/terminal/terminal-runtime.ts:50,90]`
- `SearchAddon`: Powers in-terminal text searching `[apps/desktop/src/renderer/lib/terminal/terminal-runtime.ts:51]`
- `ClipboardAddon` & `Unicode11Addon`: Handles selection, copy/paste codecs, and wide-character / emoji rendering `[apps/desktop/src/renderer/lib/terminal/helpers.ts:119-124]`

**Font Settle (`scheduleFontSettleRefit`)**: When custom fonts load asynchronously or CSS variables update, layout measurements can race element creation. The font settle utility schedules debounced refits to ensure character cell metrics are fully computed before fitting columns and rows `[apps/desktop/src/renderer/lib/terminal/font-settle.ts]`, `[apps/desktop/src/renderer/lib/terminal/terminal-runtime.ts:13]`.

Sources: `apps/desktop/src/renderer/lib/terminal/terminal-addons.ts` `[]()`, `apps/desktop/src/renderer/lib/terminal/font-settle.ts` `[]()`, `apps/desktop/src/renderer/lib/terminal/helpers.ts` `[apps/desktop/src/renderer/lib/terminal/helpers.ts:119-148]()`

---

## 6. Clipboard Handling & Security

The terminal clipboard subsystem replaces default xterm-addon-clipboard behaviors to ensure cross-platform compatibility and safety:
- **`Utf8Base64`**: Replaces unsafe default codecs to guarantee multi-byte UTF-8 sequences pass reliably through copy/paste buffers without corruption `[apps/desktop/src/renderer/lib/terminal/helpers.ts:118]`
- **`FocusAwareClipboardProvider`**: Integrates with window focus events to prevent unauthorized clipboard reads or writes when terminal panes are backgrounded `[apps/desktop/src/renderer/lib/terminal/helpers.ts:119-122]`

Sources: `apps/desktop/src/renderer/lib/terminal/clipboard-base64.ts` `[]()`, `apps/desktop/src/renderer/lib/terminal/clipboard-provider.ts` `[]()`, `apps/desktop/src/renderer/lib/terminal/helpers.ts` `[apps/desktop/src/renderer/lib/terminal/helpers.ts:118-122]()`

---

