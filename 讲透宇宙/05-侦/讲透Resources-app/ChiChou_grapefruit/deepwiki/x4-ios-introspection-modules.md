<!-- source: DeepWiki mcp.deepwiki.com · repo ChiChou/grapefruit · extra page iOS Introspection Modules · fetched 2026-11-16 -->

# iOS Introspection Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/src/droid/lib/weak.ts](agent/src/droid/lib/weak.ts)
- [agent/src/droid/modules/classes.ts](agent/src/droid/modules/classes.ts)
- [agent/src/droid/modules/rn.ts](agent/src/droid/modules/rn.ts)
- [agent/src/fruity/lib/weak.ts](agent/src/fruity/lib/weak.ts)
- [agent/src/fruity/modules/classdump.ts](agent/src/fruity/modules/classdump.ts)
- [agent/src/fruity/modules/jsc.ts](agent/src/fruity/modules/jsc.ts)
- [agent/src/fruity/modules/rn.ts](agent/src/fruity/modules/rn.ts)
- [agent/src/fruity/modules/webview.ts](agent/src/fruity/modules/webview.ts)
- [gui/src/components/shared/SymbolsTableView.tsx](gui/src/components/shared/SymbolsTableView.tsx)
- [gui/src/components/views/ImportsListView.tsx](gui/src/components/views/ImportsListView.tsx)
- [gui/src/context/ReplContext.tsx](gui/src/context/ReplContext.tsx)
- [gui/src/context/useRepl.ts](gui/src/context/useRepl.ts)

</details>



This page covers the iOS agent's runtime introspection capabilities: ObjC class inspection (`classdump`), WebView enumeration and control (`webview`), and JavaScript context inspection (`jsc`). It also documents the `RefTracker` weak-reference utility that underpins the live-object tracking pattern used across all three modules.

These modules are distinct from the iOS data-access modules (file system, keychain, cookies, user defaults) documented in [iOS Core Modules](#6.1.1), and from the network interception layer described in [NSURLSession Network Interception](#6.1.3). They are registered with the fruity router and exposed through the RPC contract described in [iOS Agent (Fruity)](#6.1).

---

## Module Overview

The three introspection modules share a common architectural pattern: they enumerate live Objective-C instances using Frida's `ObjC.choose` / `ObjC.chooseSync`, store references via `RefTracker`, and return serializable descriptors to the server.

**Module map:**

| File | Module ID | Primary Responsibility |
|------|-----------|----------------------|
| `agent/src/fruity/modules/classdump.ts` | `classdump` | ObjC class hierarchy, per-class introspection |
| `agent/src/fruity/modules/webview.ts` | `webview` | UIWebView / WKWebView enumeration, JS eval, navigation |
| `agent/src/fruity/modules/jsc.ts` | `jsc` | JSContext listing, global object dump, script eval |
| `agent/src/fruity/lib/weak.ts` | _(utility)_ | `RefTracker` — handle-keyed weak-reference table |

Sources: [agent/src/fruity/modules/classdump.ts:1-10](), [agent/src/fruity/modules/webview.ts:1-15](), [agent/src/fruity/modules/jsc.ts:1-18](), [agent/src/fruity/lib/weak.ts:1-27]()

---

## RefTracker — Weak-Reference Utility

`RefTracker` is the mechanism all three introspection modules use to keep references to live Objective-C objects that need to survive across RPC calls.

### Implementation

`RefTracker` wraps an `NSMapTable` configured with `strongToWeakObjectsMapTable`. The map table holds a **strong** reference on the key side (a string handle) and a **weak** reference on the value side (the ObjC object). If the host application deallocates the object, the weak slot becomes `nil`, and the next `get()` call throws with a descriptive error.

[agent/src/fruity/lib/weak.ts:1-27]()

**Methods:**

| Method | Behaviour |
|--------|-----------|
| `put(handle, instance)` | Stores `instance` under `handle` in the `NSMapTable` |
| `has(handle)` | Returns `true` if the slot is non-null |
| `get(handle)` | Returns the object or throws `"(handle) has been deallocated"` |

A module-level singleton is created on first use via `getTracker()`. All three introspection modules call `getTracker().put(handle, instance)` when they enumerate live objects, then call `getTracker().get(handle)` when a subsequent RPC call references that handle.

Sources: [agent/src/fruity/lib/weak.ts:3-26]()

---

## classdump — ObjC Class Introspection

The `classdump` module exposes the full Objective-C class graph of the running process. It covers three distinct capabilities: the class hierarchy tree, per-module class listing, and deep per-class inspection.

### Exported Functions

| Function | Signature | Description |
|----------|-----------|-------------|
| `list` | `(scope: string) → string[]` | Lists class names filtered by scope |
| `classesForModule` | `(path: string) → string[]` | Lists classes owned by a specific dylib path |
| `hierarchy` | `() → Tree<string>` | Returns the full superclass tree |
| `inspect` | `(name: string) → ClassDetail` | Returns full introspection for a single class |

Sources: [agent/src/fruity/modules/classdump.ts:43-72](), [agent/src/fruity/modules/classdump.ts:105-122](), [agent/src/fruity/modules/classdump.ts:208-250]()

### Scope Handling in `list`

The `list` function accepts a `scope` string that controls which classes are returned. Three built-in scope values are recognised:

| Scope value | `ModuleMap` filter |
|-------------|-------------------|
| `__global__` | All loaded modules |
| `__app__` | Modules under the main bundle path |
| `__main__` | The process main module only |

Any other string is treated as a filesystem path and matched against module paths directly. The function uses `ObjC.enumerateLoadedClassesSync({ ownedBy })` internally.

[agent/src/fruity/modules/classdump.ts:49-72]()

### `ClassDetail` Type

The `inspect` function returns a `ClassDetail` object:

```
ClassDetail {
  name: string           // class name
  protocols: string[]    // adopted protocol names
  methods: Method[]      // all methods (own + inherited)
  ownMethods: string[]   // selector strings from $ownMethods
  proto: string[]        // superclass chain, root-first
  ivars: Ivar[]          // instance variables
  module: string         // dylib path ($moduleName)
  properties: Record<string, Property>  // declared properties
}
```

**`Method` type:**

| Field | Type | Source |
|-------|------|--------|
| `name` | `string` | Selector string (e.g. `- viewDidLoad`) |
| `impl` | `string` | Pointer address string |
| `types` | `string` | ObjC type encoding |

**`Ivar` type:**

| Field | Type | Source |
|-------|------|--------|
| `name` | `string` | `ivar_getName` |
| `offset` | `number` | `ivar_getOffset` |
| `type` | `string` | `ivar_getTypeEncoding` |

**`Property` type:** A `Record` keyed by attribute characters from the string `"TRC&WNOD"`, mapping each to its value string. These correspond to ObjC property attribute keys (`T` = type encoding, `R` = readonly, `C` = copy, `&` = strong, `W` = weak, `N` = nonatomic, `O` = old-style release, `D` = dynamic).

Sources: [agent/src/fruity/modules/classdump.ts:20-41](), [agent/src/fruity/modules/classdump.ts:74-103](), [agent/src/fruity/modules/classdump.ts:124-163](), [agent/src/fruity/modules/classdump.ts:165-206](), [agent/src/fruity/modules/classdump.ts:208-250]()

### Data Flow for `inspect`

**Diagram: classdump.inspect data flow**

```mermaid
flowchart TD
    A["inspect(name)"] --> B["ObjC.classes[name]"]
    B --> C["clazz.$methods.map(sel → Method)"]
    B --> D["Object.keys(clazz.$protocols)"]
    B --> E["copyIvars(clazz)\n(class_copyIvarList)"]
    B --> F["copyProperties(clazz)\n(class_copyPropertyList)"]
    B --> G["clazz.$ownMethods"]
    B --> H["superClass chain → proto[]"]
    C --> I["ClassDetail"]
    D --> I
    E --> I
    F --> I
    G --> I
    H --> I
```

Sources: [agent/src/fruity/modules/classdump.ts:208-250]()

---

## webview — WebView Enumeration and Control

The `webview` module supports both legacy `UIWebView` and modern `WKWebView` instances. Because `UIWebView` has been deprecated since iOS 12 and removed from the App Store review process, both kinds are enumerated separately.

### WebView Kinds

The constant `WebViewKinds = ["UI", "WK"] as const` defines the two supported variants. The `Kind` type is the union of these two literals.

[agent/src/fruity/modules/webview.ts:12-14]()

### Exported Functions

| Function | Signature | Description |
|----------|-----------|-------------|
| `listWK` | `() → Promise<WKWebViewInfo[]>` | Enumerates all live `WKWebView` instances |
| `listUI` | `() → Promise<UIWebViewInfo[]>` | Enumerates all live `UIWebView` instances |
| `evaluate` | `(kind, handle, js) → Promise<string>` | Runs JavaScript in the specified WebView |
| `navigate` | `(kind, handle, url) → Promise<void>` | Loads a URL in the specified WebView |

Sources: [agent/src/fruity/modules/webview.ts:97-244]()

### Returned Info Types

**`WebViewInfo` (base):**

| Field | Type |
|-------|------|
| `handle` | `string` — raw pointer |
| `kind` | `"UI"` or `"WK"` |
| `title` | `string?` |
| `url` | `string?` |

**`WKWebViewInfo` extends `WebViewInfo`:**

| Field | Description |
|-------|-------------|
| `js` | `javaScriptEnabled()` from `WKPreferences` |
| `contentJs` | `allowsContentJavaScript()` from `WKWebpagePreferences` |
| `jsAutoOpenWindow` | `javaScriptCanOpenWindowsAutomatically()` |
| `fileURLAccess` | _(field declared, not currently populated by listWK)_ |
| `universalFileAccess` | _(field declared, not currently populated by listWK)_ |

`UIWebViewInfo` is the same as `WebViewInfo` with no extra fields.

Sources: [agent/src/fruity/modules/webview.ts:65-81]()

### Instance Lifecycle

Enumeration uses the private `choose` helper that wraps `ObjC.choose` in a Promise. Each found instance is registered with `getTracker().put(handle, instance)`. Subsequent `evaluate` or `navigate` calls retrieve the object via `getInstance(kind, handle)` which calls `getTracker().get(handle)`.

All UI operations are dispatched on the main thread via `performOnMainThread` (from `@/fruity/lib/dispatch.js`). JavaScript evaluation on `WKWebView` uses an `ObjC.Block` completion handler callback.

**Diagram: webview module execution model**

```mermaid
sequenceDiagram
    participant RPC as "RPC caller"
    participant listWK as "listWK()"
    participant ObjCChoose as "ObjC.choose(WKWebView)"
    participant RefTracker as "RefTracker.put(handle, instance)"
    participant MainThread as "performOnMainThread"
    participant WKWebView as "WKWebView instance"

    RPC->>listWK: "call"
    listWK->>ObjCChoose: "enumerate live WKWebView instances"
    ObjCChoose-->>listWK: "instances[]"
    listWK->>RefTracker: "put(handle, instance) for each"
    listWK->>MainThread: "dispatch config + title fetch"
    MainThread->>WKWebView: "evaluateJavaScript_completionHandler_('document.title', block)"
    WKWebView-->>MainThread: "title string"
    MainThread-->>RPC: "WKWebViewInfo[]"
```

Sources: [agent/src/fruity/modules/webview.ts:83-95](), [agent/src/fruity/modules/webview.ts:97-130](), [agent/src/fruity/modules/webview.ts:191-193](), [agent/src/fruity/modules/webview.ts:195-219]()

### JavaScript Evaluation

- **`UIWebView`:** calls `stringByEvaluatingJavaScriptFromString_` synchronously on the main thread.
- **`WKWebView`:** calls `evaluateJavaScript_completionHandler_` with an `ObjC.Block`. The block resolves or rejects a Promise depending on whether the `error` argument is non-null.

Title fetching during `listWK` uses `WKGetTitle`, which requires the current thread to be the main thread; it throws `"Invalid thread"` otherwise.

Sources: [agent/src/fruity/modules/webview.ts:161-189](), [agent/src/fruity/modules/webview.ts:195-219]()

---

## jsc — JavaScript Context Introspection

The `jsc` module targets `JSContext` objects — the Objective-C bridge into JavaScriptCore (used by UIWebView internals, some native SDKs, and WebKit). It provides listing, global scope dumping, and script execution.

### Exported Functions

| Function | Signature | Description |
|----------|-----------|-------------|
| `list` | `() → Record<string, string>` | Returns handle → description map for all live `JSContext`s |
| `dump` | `(handle: string) → Record<string, DumpValue>` | Dumps the global object's enumerable keys |
| `run` | `(handle: string, js: string) → string` | Evaluates a script and returns the result string |

Sources: [agent/src/fruity/modules/jsc.ts:19-28](), [agent/src/fruity/modules/jsc.ts:139-180](), [agent/src/fruity/modules/jsc.ts:182-187]()

### `BridgedValue` Type System

When `dump` serialises a global key, it uses the `serialize` function. Each ObjC object is mapped to one of the following `BridgedValue` variants:

| Variant | Condition | Fields |
|---------|-----------|--------|
| `null` | Object is null | — |
| `boolean` | `__NSCFBoolean` instance | — |
| `number` | `NSNumber` instance | float |
| `string` | `NSString` instance | — |
| `BridgedArray` | `NSArray` instance | `type: "array"`, `size` |
| `BridgedDict` | `NSDictionary` instance | `type: "dict"`, `keys[]`, `size` |
| `BridgedInstance` | ObjC instance with `JSExport` protocol | `type: "instance"`, `clazz`, `handle`, `methods{}`, `properties{}` |
| `BridgedClass` | ObjC class object | `type: "class"`, `clazz` |

Function-like values extend this with `FunctionLikeDump`:

| Variant | Condition | Fields |
|---------|-----------|--------|
| `BridgedBlock` | Value is an `NSBlock` | `type: "block"`, `handle`, `invoke` (symbol string) |
| `JsFunction` | JS function (non-native-block) | `type: "function"`, `source` |

The full union `DumpValue = BridgedValue | FunctionLikeDump`.

Sources: [agent/src/fruity/modules/jsc.ts:34-66](), [agent/src/fruity/modules/jsc.ts:68-104](), [agent/src/fruity/modules/jsc.ts:125-137]()

### `BridgedInstance` and JSExport

When `serialize` encounters an ObjC instance, it calls `findJSExport(obj)`. This iterates the object's `$protocols` looking for one that itself has `"JSExport"` in its `.protocols`. If found, the protocol's `methods` and `properties` dictionaries are extracted and returned as the `methods` and `properties` maps of the `BridgedInstance`. If no `JSExport`-conforming protocol is found, `findJSExport` throws.

[agent/src/fruity/modules/jsc.ts:106-123]()

### `dump` Implementation Detail

`dump` calls `jsc.evaluateScript_("Object.keys(this)")` to get the top-level enumerable keys of the global object, then iterates each one. If a key holds a function-like value, it distinguishes between `NSBlock` (native Obj-C block) and a plain JS function by checking `val.isInstanceOf_(funcClass)` and then `obj.isKindOfClass_(ObjC.classes.NSBlock)`. For blocks, it reads the `invoke` field pointer at `handle + pointerSize * 2` and resolves it to a symbol via `DebugSymbol.fromAddress`.

[agent/src/fruity/modules/jsc.ts:139-180]()

### `run` Error Handling

`run` calls `jsc.evaluateScript_(js)`. If the result is undefined and `jsc.exception()` is non-null, it returns `jsc.exception().toString()` instead of the result. Otherwise the result value's `.toString()` is returned.

[agent/src/fruity/modules/jsc.ts:182-187]()

---

## Cross-Module Architecture Diagram

**Diagram: iOS introspection modules — code entities and relationships**

```mermaid
graph TD
    subgraph WeakRef["agent/src/fruity/lib/weak.ts"]
        RT["RefTracker\n(NSMapTable strongToWeak)"]
        getTracker["getTracker()"]
        getTracker --> RT
    end

    subgraph ClassDump["agent/src/fruity/modules/classdump.ts"]
        list["list(scope)"]
        classesForModule["classesForModule(path)"]
        hierarchy["hierarchy()"]
        inspect["inspect(name)"]
        copyIvars["copyIvars(clazz)"]
        copyProperties["copyProperties(clazz)"]
        ObjCRuntime["ObjCRuntime()\n(libobjc.A.dylib NativeFunctions)"]
        inspect --> copyIvars
        inspect --> copyProperties
        copyProperties --> ObjCRuntime
    end

    subgraph WebView["agent/src/fruity/modules/webview.ts"]
        listWK["listWK()"]
        listUI["listUI()"]
        evaluate["evaluate(kind, handle, js)"]
        navigate["navigate(kind, handle, url)"]
        choose["choose(clazz) → Promise"]
        listWK --> choose
        listUI --> choose
        evaluate --> RT
        navigate --> RT
        listWK --> RT
        listUI --> RT
    end

    subgraph JSC["agent/src/fruity/modules/jsc.ts"]
        jsc_list["list()"]
        dump["dump(handle)"]
        run["run(handle, js)"]
        serialize["serialize(obj) → BridgedValue"]
        findJSExport["findJSExport(obj)"]
        dump --> serialize
        serialize --> findJSExport
        jsc_list --> RT
        dump --> RT
        run --> RT
    end
```

Sources: [agent/src/fruity/lib/weak.ts:1-27](), [agent/src/fruity/modules/classdump.ts:43-250](), [agent/src/fruity/modules/webview.ts:83-244](), [agent/src/fruity/modules/jsc.ts:19-187]()

---

## Comparison of Instance-Tracking Patterns

All three modules follow the same handle lifecycle:

**Diagram: handle lifecycle across introspection modules**

```mermaid
sequenceDiagram
    participant GUI as "GUI / RPC client"
    participant Module as "classdump / webview / jsc"
    participant Tracker as "RefTracker (NSMapTable)"
    participant ObjC as "ObjC Runtime"

    GUI->>Module: "list() / listWK() / listUI()"
    Module->>ObjC: "ObjC.choose / chooseSync"
    ObjC-->>Module: "instances[]"
    Module->>Tracker: "put(handle, instance)"
    Module-->>GUI: "descriptors with handle strings"

    GUI->>Module: "inspect(handle) / evaluate(handle, js) / dump(handle)"
    Module->>Tracker: "get(handle)"
    alt "Object still alive"
        Tracker-->>Module: "ObjC.Object"
        Module->>ObjC: "call methods on instance"
        ObjC-->>GUI: "result"
    else "Object deallocated"
        Tracker-->>Module: "throw Error('has been deallocated')"
        Module-->>GUI: "RPC error"
    end
```

Sources: [agent/src/fruity/lib/weak.ts:14-18](), [agent/src/fruity/modules/webview.ts:107-109](), [agent/src/fruity/modules/webview.ts:143-146](), [agent/src/fruity/modules/jsc.ts:21-27]()

---

