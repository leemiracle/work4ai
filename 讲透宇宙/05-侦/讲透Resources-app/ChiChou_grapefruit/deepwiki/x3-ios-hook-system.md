<!-- source: DeepWiki mcp.deepwiki.com · repo ChiChou/grapefruit · extra page iOS Hook System · fetched 2026-11-16 -->

# iOS Hook System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/src/common/threads.ts](agent/src/common/threads.ts)
- [agent/src/droid/router.ts](agent/src/droid/router.ts)
- [agent/src/fruity/hooks/firebase.ts](agent/src/fruity/hooks/firebase.ts)
- [agent/src/fruity/hooks/index.ts](agent/src/fruity/hooks/index.ts)
- [agent/src/fruity/router.ts](agent/src/fruity/router.ts)
- [gui/src/App.tsx](gui/src/App.tsx)
- [gui/src/components/panels/ThreadsPanel.tsx](gui/src/components/panels/ThreadsPanel.tsx)

</details>



This page documents the iOS agent's hook management system: the built-in hook groups, the `createNative` lifecycle API, the `UserHook` interface for user-defined hooks, and the Firebase Firestore monitoring implementation.

For details on native function hooks shared between iOS and Android, see [Common Agent Modules](#6.3). For information on NSURLSession network interception (a separate hook subsystem), see [NSURLSession Network Interception](#6.1.3). The GUI panel that drives hook activation is documented in [Runtime Event Monitoring](#5.7).

---

## Overview

The iOS hook system is implemented in [agent/src/fruity/hooks/index.ts]() and is exposed to the router as the `hook` namespace via [agent/src/fruity/router.ts:8,44](). It provides two distinct capabilities:

1. **Built-in hook groups** — pre-written Frida interceptors for six security-relevant subsystems, activated and deactivated by name at runtime.
2. **User-defined hook reporting** — aggregation of all currently-active ObjC method hooks and native function hooks installed through the REPL.

---

## Hook Groups

The constant `HOOK_GROUPS` at [agent/src/fruity/hooks/index.ts:12-19]() defines the full set of available built-in groups:

| Group name | Source module | Functions called |
|---|---|---|
| `pasteboard` | `./pasteboard.js` | `pasteboard.monitor()` |
| `fileops` | `./fileops.js` | `fileops.monitor()` |
| `deviceid` | `./deviceid.js` | `deviceid.spoof()` |
| `biometric` | `./biometric.js` | `biometric.bypass()` |
| `sqlite` | `./sqlite.js` | `sqlite.open()`, `sqlite.bind()`, `sqlite.prepare()`, `sqlite.exec()` |
| `firebase` | `./firebase.js` | `firebase.query()`, `firebase.write()` |

Each group is mapped to its interceptors by the `get(group)` dispatch function at [agent/src/fruity/hooks/index.ts:21-40]().

**Hook group dispatch diagram:**

```mermaid
flowchart TD
    A["get(group)"] --> B{"group"}
    B -->|"\"pasteboard\""| C["pasteboard.monitor()"]
    B -->|"\"fileops\""| D["fileops.monitor()"]
    B -->|"\"deviceid\""| E["deviceid.spoof()"]
    B -->|"\"biometric\""| F["biometric.bypass()"]
    B -->|"\"sqlite\""| G["sqlite.open()\nsqlite.bind()\nsqlite.prepare()\nsqlite.exec()"]
    B -->|"\"firebase\""| H["firebase.query()\nfirebase.write()"]
    C & D & E & F & G & H --> I["InvocationListener[]"]
```

Sources: [agent/src/fruity/hooks/index.ts:1-43]()

---

## createNative Lifecycle API

The four exported RPC functions — `list`, `status`, `start`, `stop` — are produced by `createNative` from `@/common/hooks/group.js`:

```
[agent/src/fruity/hooks/index.ts:42]
const { list, status, start, stop } = createNative(HOOK_GROUPS, get);
```

`createNative` receives the `HOOK_GROUPS` tuple and the `get` dispatch function. It manages a map of group name → active `InvocationListener[]` instances internally.

| Exported function | Signature | Behavior |
|---|---|---|
| `list` | `() => string[]` | Returns all group names from `HOOK_GROUPS` |
| `status` | `(group: string) => boolean` | Returns whether a group currently has active listeners |
| `start` | `(group: string) => void` | Calls `get(group)`, stores the resulting listeners |
| `stop` | `(group: string) => void` | Calls `.detach()` on each listener for the group |

Sources: [agent/src/fruity/hooks/index.ts:42-43]()

---

## UserHook Interface

User-defined hooks installed interactively through the REPL (via the `objc` and `native` modules) are reported through the `userHooks()` function:

```typescript
// agent/src/fruity/hooks/index.ts:48-54
export interface UserHook {
  type: "objc" | "native";
  module?: string | null;
  cls?: string;
  name: string;
  sig?: { args: string[]; returns: string };
}
```

`userHooks()` ([agent/src/fruity/hooks/index.ts:59-82]()) aggregates both sources:

- **ObjC hooks**: iterates `objc.list()` (from `./objc.js`) — each entry becomes `{ type: "objc", cls, name: sel }`.
- **Native hooks**: iterates `native.list()` (from `@/common/hooks/native.js`) — each entry becomes `{ type: "native", module, name, sig }`.

**UserHook aggregation diagram:**

```mermaid
flowchart LR
    A["userHooks()"] --> B["objc.list()"]
    A --> C["native.list()"]
    B --> D["UserHook\ntype=objc\ncls, name=sel"]
    C --> E["UserHook\ntype=native\nmodule, name, sig"]
    D --> F["UserHook[]"]
    E --> F
```

Sources: [agent/src/fruity/hooks/index.ts:48-82]()

---

## Firebase Firestore Monitoring

The `firebase` hook group is implemented in [agent/src/fruity/hooks/firebase.ts](). It instruments the Firebase iOS SDK (`FirebaseFirestore`) to intercept Firestore queries and writes.

### Data Structures

```typescript
// agent/src/fruity/hooks/firebase.ts:8-17
interface WhereClause {
  field: string;
  value: string;
}

interface QueryInfo {
  type: "collection" | "doc";
  path: string;
  whereClauses: WhereClause[];
}
```

`queryStack: QueryInfo[]` ([agent/src/fruity/hooks/firebase.ts:19]()) is a module-level array that accumulates query state across multiple ObjC method calls before the query is executed. Because Firestore query building is a chain of calls, the stack correlates those calls before emitting a single event.

### query() — Intercepted ObjC Methods

`query()` ([agent/src/fruity/hooks/firebase.ts:137-145]()) composes four internal functions:

| Function | ObjC target | Action |
|---|---|---|
| `hookCollection()` | `FIRFirestore - collectionWithPath:` | Pushes a new `QueryInfo` with `type: "collection"` onto `queryStack` |
| `hookDocument()` | `FIRCollectionReference - documentWithPath:` | Pushes a new `QueryInfo` with `type: "doc"` and emits a `hook`/`firebase` event |
| `hookWhere()` | `FIRQuery - queryWhereField:isEqualTo:` | Appends a `WhereClause` to the top `QueryInfo` on `queryStack` |
| `hookExec()` | `FIRQuery` — 6 execution selectors | Pops the top `QueryInfo` and emits the full query as a `hook`/`firebase` event |

The six execution selectors intercepted by `hookExec()` ([agent/src/fruity/hooks/firebase.ts:96-132]()):
- `- getDocuments`
- `- addSnapshotListener:`
- `- getDocument`
- `- addDocumentSnapshotListener:`
- `- getDocumentsWithCompletion:`
- `- getDocumentWithCompletion:`

### write() — Intercepted Write Methods

`write()` ([agent/src/fruity/hooks/firebase.ts:152-189]()) hooks `FIRDocumentReference` write operations:

| Selector | Type label |
|---|---|
| `- setData:completion:` | `set` |
| `- setData:` | `set` |
| `- updateData:completion:` | `update` |
| `- updateData:` | `update` |

Each write interception calls `toJS(data)` (from `@/fruity/bridge/object.js`) to serialize the NSDictionary argument and formats the event line as `firebase.doc("<path>").<type>(<json>)`.

### Event Shape

All Firebase events are sent via Frida's `send()` with this shape:

```
{
  subject: "hook",
  category: "firebase",
  symbol: "-[ClassName selectorName]",
  dir: "enter",
  line: "firebase.collection(...).where(...)",
  backtrace: bt(this.context),
  extra: { op: "query" | "doc" | "set" | "update", ... }
}
```

`bt(this.context)` is imported from `@/common/hooks/context.js` and provides a formatted backtrace.

**Firebase query lifecycle diagram:**

```mermaid
sequenceDiagram
    participant App as "iOS App"
    participant C as "hookCollection()\nFIRFirestore"
    participant W as "hookWhere()\nFIRQuery"
    participant E as "hookExec()\nFIRQuery"
    participant S as "queryStack[]"
    participant Relay as "send() → relay"

    App->>C: "collectionWithPath:"
    C->>S: "push QueryInfo{type:collection}"
    App->>W: "queryWhereField:isEqualTo:"
    W->>S: "append WhereClause to top"
    App->>E: "getDocumentsWithCompletion:"
    E->>S: "pop QueryInfo"
    E->>Relay: "send hook/firebase event"
```

Sources: [agent/src/fruity/hooks/firebase.ts:1-189]()

---

## Router Registration

The `hook` namespace is registered in the fruity router at [agent/src/fruity/router.ts:8,44](). The full export surface accessible over RPC is:

| RPC path | Function |
|---|---|
| `hook.list` | List available group names |
| `hook.status` | Check if a group is active |
| `hook.start` | Activate a hook group |
| `hook.stop` | Deactivate a hook group |
| `hook.userHooks` | Return all active user-defined hooks |

Sources: [agent/src/fruity/router.ts:8,44](), [agent/src/fruity/hooks/index.ts:42-43]()

---

