<!-- source: DeepWiki mcp.deepwiki.com · repo federicodotta/Brida · extra page Context Menu Plugin · fetched 2026-11-16 -->

# Context Menu Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/burp/BridaContextMenuPlugin.java](src/main/java/burp/BridaContextMenuPlugin.java)
- [src/main/java/burp/CustomPlugin.java](src/main/java/burp/CustomPlugin.java)

</details>



This page documents `BridaContextMenuPlugin`, which adds a Frida-backed entry to Burp Suite's right-click context menu. When the user right-clicks on a request or response in any message editor or viewer panel, the plugin calls a configured Frida exported function and routes its output back into the message or a popup. For background on the base class and the full transformation pipeline, see the Custom Plugin Engine page ([2.2](#2.2)). For the analogous HTTP listener and message-editor-tab plugin types, see [2.2.1](#2.2.1) and [2.2.2](#2.2.2).

---

## Class Structure

`BridaContextMenuPlugin` in [src/main/java/burp/BridaContextMenuPlugin.java]() extends `CustomPlugin` and implements the Burp API interface `IContextMenuFactory`.

```
BridaContextMenuPlugin
  extends CustomPlugin
  implements IContextMenuFactory
```

The constructor passes `null` for both `customPluginExecute` and `customPluginExecuteString` — unlike `BridaHttpListenerPlugin`, a context menu plugin has no "when to execute" condition because execution is always user-initiated.

The constructor sets its type to `CustomPlugin.CustomPluginType.ICONTEXTMENU` [src/main/java/burp/BridaContextMenuPlugin.java:35]().

**Constructor parameters:**

| Parameter | Type | Purpose |
|---|---|---|
| `customPluginName` | `String` | Display name for the plugin entry |
| `customPluginExportedFunctionName` | `String` | Frida export to call |
| `customPluginExecuteOn` | `CustomPluginExecuteOnValues` | Request, response, or both |
| `customPluginExecuteOnContextName` | `String` | Label shown on the menu item |
| `customPluginParameter` | `CustomPluginParameterValues` | How to extract the Frida input |
| `customPluginParameterString` | `String` | Auxiliary string (regex pattern or fixed values) |
| `customPluginParameterEncoding` | `List<Transformation>` | Encoding chain applied to input |
| `customPluginFunctionOutput` | `CustomPluginFunctionOutputValues` | Where to send Frida's return value |
| `customPluginFunctionOutputString` | `String` | Auxiliary string (regex for output placement) |
| `customPluginOutputEncoding` | `List<Transformation>` | Encoding chain applied to output |
| `customPluginOutputDecoding` | `List<Transformation>` | Decoding chain applied to Frida return value |

Sources: [src/main/java/burp/BridaContextMenuPlugin.java:23-37]()

---

## Lifecycle: enable and disable

| Method | Burp API call | Side effect |
|---|---|---|
| `enable()` | `callbacks.registerContextMenuFactory(this)` | Sets `isOnOff(true)` |
| `disable()` | `callbacks.removeContextMenuFactory(this)` | Sets `isOnOff(false)` |

[src/main/java/burp/BridaContextMenuPlugin.java:62-72]()

The plugin is inactive until `enable()` is explicitly called. Once registered, Burp calls `createMenuItems` on every right-click event.

Sources: [src/main/java/burp/BridaContextMenuPlugin.java:62-72]()

---

## Menu Construction: `createMenuItems`

**Lifecycle of a right-click event:**

```mermaid
flowchart TD
    RC["Right-click in Burp UI"]
    CC["createMenuItems(invocation)"]
    CK{"invocationContext in\n[EDITOR_REQUEST, EDITOR_RESPONSE,\n VIEWER_REQUEST, VIEWER_RESPONSE]?"}
    STORE["Store invocation as currentInvocation"]
    BUILD["Build JMenuItem(customPluginExecuteOnContextName)"]
    ATTACH["Attach ActionListener -> executeAction()"]
    RETURN_MENU["Return List<JMenuItem>"]
    RETURN_NULL["Return null (no menu entry)"]

    RC --> CC
    CC --> CK
    CK -- "Yes" --> STORE
    STORE --> BUILD
    BUILD --> ATTACH
    ATTACH --> RETURN_MENU
    CK -- "No" --> RETURN_NULL
```

The accepted invocation contexts are [src/main/java/burp/BridaContextMenuPlugin.java:77-80]():
- `IContextMenuInvocation.CONTEXT_MESSAGE_EDITOR_REQUEST`
- `IContextMenuInvocation.CONTEXT_MESSAGE_EDITOR_RESPONSE`
- `IContextMenuInvocation.CONTEXT_MESSAGE_VIEWER_REQUEST`
- `IContextMenuInvocation.CONTEXT_MESSAGE_VIEWER_RESPONSE`

The menu item label is always `getCustomPluginExecuteOnContextName()`, which is the human-readable name configured when the plugin was created.

The `currentInvocation` field [src/main/java/burp/BridaContextMenuPlugin.java:21]() holds a reference to the active `IContextMenuInvocation`, which `executeAction` reads later.

Sources: [src/main/java/burp/BridaContextMenuPlugin.java:75-103]()

---

## Action Execution: `executeAction`

`executeAction` is the central method. It is called when the user clicks the menu item.

**Overall flow:**

```mermaid
flowchart TD
    START["executeAction()"]
    GUARD{"serverStarted &&\napplicationSpawned?"}
    ERR["printException: not callable"]
    CTX["getSelectedMessages() + getInvocationContext()"]
    REQRESP{"EDITOR_REQUEST or\nVIEWER_REQUEST?"}
    GETREQ["selectedRequestOrResponse = getRequest()"]
    GETRESP["selectedRequestOrResponse = getResponse()"]
    PARAM{"customPluginParameter\n== CONTEXT?"}
    BOUNDS["getSelectionBounds() -> copy byte range"]
    ENCODE["encodeCustomPluginValue(selectedPortion, ...)"]
    GETPARAMS["getParametersCustomPlugin(selectedRequestOrResponse, isRequest)"]
    CALL["callFrida(parameters) -> ret"]
    OUTPUT["Handle output mode (see Output Modes)"]

    START --> GUARD
    GUARD -- "No" --> ERR
    GUARD -- "Yes" --> CTX
    CTX --> REQRESP
    REQRESP -- "Yes" --> GETREQ
    REQRESP -- "No" --> GETRESP
    GETREQ --> PARAM
    GETRESP --> PARAM
    PARAM -- "CONTEXT" --> BOUNDS
    BOUNDS --> ENCODE
    ENCODE --> CALL
    PARAM -- "Other" --> GETPARAMS
    GETPARAMS --> CALL
    CALL --> OUTPUT
```

Sources: [src/main/java/burp/BridaContextMenuPlugin.java:105-332]()

### Parameter Mode: `CONTEXT`

When `customPluginParameter == CustomPluginParameterValues.CONTEXT`, the highlighted text in the Burp editor is the Frida input [src/main/java/burp/BridaContextMenuPlugin.java:126-132]():

1. `getSelectionBounds()` returns `int[]{start, end}`.
2. `Arrays.copyOfRange(selectedRequestOrResponse, start, end)` extracts the bytes.
3. The parameter encoding chain is applied via `encodeCustomPluginValue`.

This is unique to the context menu plugin type; the `functionParametersIContextMenu` enum set in `CustomPlugin` explicitly includes `CONTEXT` while the HTTP listener set does not [src/main/java/burp/CustomPlugin.java:150-158]().

### Other Parameter Modes

All other parameter extraction delegates to `getParametersCustomPlugin` inherited from `CustomPlugin`. Supported modes for context menu plugins:

| `CustomPluginParameterValues` | Input source |
|---|---|
| `NONE` | No parameters sent to Frida |
| `COMPLETE` | Entire request or response bytes |
| `HEADERS` | Bytes up to (but not including) the body |
| `BODY` | Bytes from body offset to end |
| `CONTEXT` | Bytes highlighted by user in the editor |
| `REGEX` | Captured groups from a regex applied to the message |
| `FIXED` | Literal strings from `customPluginParameterString`, split on `#,#` |
| `POPUP` | User-entered string in a JOptionPane dialog, split on `#,#` |

Sources: [src/main/java/burp/CustomPlugin.java:150-158](), [src/main/java/burp/BridaContextMenuPlugin.java:126-137]()

---

## Output Modes

After `callFrida` returns `ret`, the output is routed based on `customPluginFunctionOutput`. The supported values for context menu plugins are declared in `CustomPlugin.functionOutputValuesIContextMenu` [src/main/java/burp/CustomPlugin.java:202-210]().

```mermaid
flowchart TD
    RET["ret = callFrida(parameters)"]
    OUT{"customPluginFunctionOutput"}
    BRIDA["printSuccessMessage to Brida console"]
    POPUP["JOptionPane.showMessageDialog\n(JTextArea in JScrollPane)"]
    HEADERS["replaceOutputHeaders() -> setRequest/setResponse"]
    BODY["replaceOutputBody() -> setRequest/setResponse"]
    COMPLETER["recalculateMessageBodyLength(ret) -> setRequest/setResponse"]
    COMPLETEN["setRequest/setResponse(ret) directly"]
    REGEX_CK{"invocationContext is\nEDITOR_*?"}
    REGEX_MATCH["Pattern.compile(outputString).matcher -> replace group 1"]
    REGEX_NOMATCH["Fallback to Brida console"]
    REGEX_VIEWER["Fallback to Brida console (non-editable)"]
    CONTEXT_CK{"invocationContext is\nEDITOR_*?"}
    CONTEXT_EDIT["getSelectionBounds -> splice ret\ninto pre + ret + post bytes"]
    CONTEXT_VIEWER["Fallback to JOptionPane popup"]

    RET --> OUT
    OUT -- "BRIDA" --> BRIDA
    OUT -- "POPUP" --> POPUP
    OUT -- "HEADERS" --> HEADERS
    OUT -- "BODY" --> BODY
    OUT -- "COMPLETE_RECALCULATE" --> COMPLETER
    OUT -- "COMPLETE_NOT_RECALCULATE" --> COMPLETEN
    OUT -- "REGEX" --> REGEX_CK
    REGEX_CK -- "Yes (editable)" --> REGEX_MATCH
    REGEX_CK -- "No (viewer)" --> REGEX_VIEWER
    REGEX_MATCH -- "no match" --> REGEX_NOMATCH
    OUT -- "CONTEXT" --> CONTEXT_CK
    CONTEXT_CK -- "Yes (editable)" --> CONTEXT_EDIT
    CONTEXT_CK -- "No (viewer)" --> CONTEXT_VIEWER
```

Sources: [src/main/java/burp/BridaContextMenuPlugin.java:159-323]()

### Output Mode Details

| Output mode | Editable context required | Behavior |
|---|---|---|
| `BRIDA` | No | Calls `printSuccessMessage` in Brida's output tab |
| `POPUP` | No | Opens a `JOptionPane` containing a scrollable `JTextArea` with `ret` |
| `HEADERS` | No | Calls `replaceOutputHeaders(selectedRequestOrResponse, isRequest, new String(ret))`, updates the item |
| `BODY` | No | Calls `replaceOutputBody(selectedRequestOrResponse, isRequest, ret)`, updates the item |
| `COMPLETE_RECALCULATE` | No | Calls `recalculateMessageBodyLength(ret, isRequest)` to fix `Content-Length`, then sets the message |
| `COMPLETE_NOT_RECALCULATE` | No | Sets the full message to `ret` without recalculating `Content-Length` |
| `REGEX` | Yes (`EDITOR_*`) | Compiles `customPluginFunctionOutputString` as a regex; replaces capture group 1 with `ret`; falls back to Brida console on non-editable or no match |
| `CONTEXT` | Yes (`EDITOR_*`) | Reads selection bounds; replaces the highlighted byte range with `ret`; falls back to `JOptionPane` popup on non-editable |

**`CONTEXT` output splice logic** [src/main/java/burp/BridaContextMenuPlugin.java:282-323]():
```
pre  = bytes[0 .. selectionStart]
post = bytes[selectionEnd .. end]
newMessage = pre + ret + post
```
This is handled with `Arrays.copyOfRange` and `ArrayUtils.addAll` from Apache Commons Lang.

Sources: [src/main/java/burp/BridaContextMenuPlugin.java:159-323](), [src/main/java/burp/CustomPlugin.java:202-210]()

---

## Serialization: `exportPlugin`

`exportPlugin` produces a semicolon-delimited string for persisting the plugin configuration to disk [src/main/java/burp/BridaContextMenuPlugin.java:40-60]():

| Position | Field | Encoding |
|---|---|---|
| 0 | `type.ordinal()` | Plain integer (`2` for `ICONTEXTMENU`) |
| 1 | `customPluginName` | Base64 |
| 2 | `customPluginExportedFunctionName` | Base64 |
| 3 | `customPluginExecuteOn.ordinal()` | Plain integer |
| 4 | `customPluginExecuteOnContextName` | Base64 |
| 5 | `customPluginParameter.ordinal()` | Plain integer |
| 6 | `customPluginParameterString` | Base64 |
| 7 | `customPluginParameterEncoding.toString()` | List toString |
| 8 | `customPluginFunctionOutput.ordinal()` | Plain integer |
| 9 | `customPluginFunctionOutputString` | Base64 |
| 10 | `customPluginOutputEncoding.toString()` | List toString |
| 11 | `customPluginOutputDecoding.toString()` | List toString |

This format is the counterpart to the CSV import logic in `BurpExtender`. The `customPluginExecute` and `customPluginExecuteString` fields present on HTTP listener plugins are absent here (no positions 6 and 7 equivalent), because context menu plugins do not define execution conditions.

Sources: [src/main/java/burp/BridaContextMenuPlugin.java:40-60]()

---

## Relationship to CustomPlugin Base Class

```mermaid
classDiagram
    class CustomPlugin {
        +callFrida(parameters) byte[]
        +getParametersCustomPlugin(bytes, isRequest) List~byte[]~
        +encodeCustomPluginValue(bytes, transformations) byte[]
        +decodeCustomPluginOutput(string, transformations) byte[]
        +recalculateMessageBodyLength(bytes, isRequest) byte[]
        +replaceOutputHeaders(bytes, isRequest, headers) byte[]
        +replaceOutputBody(bytes, isRequest, body) byte[]
        +enable() abstract
        +disable() abstract
        +exportPlugin() abstract
    }
    class BridaContextMenuPlugin {
        +currentInvocation IContextMenuInvocation
        +createMenuItems(invocation) List~JMenuItem~
        +executeAction()
        +enable()
        +disable()
        +exportPlugin() String
    }
    class IContextMenuFactory {
        <<interface>>
        +createMenuItems(invocation) List~JMenuItem~
    }
    CustomPlugin <|-- BridaContextMenuPlugin
    IContextMenuFactory <|.. BridaContextMenuPlugin
```

`BridaContextMenuPlugin` contributes only the menu construction and action dispatch. All Frida communication, parameter extraction, transformation chains, and message mutation utilities are inherited from `CustomPlugin`.

Sources: [src/main/java/burp/BridaContextMenuPlugin.java:19-37](), [src/main/java/burp/CustomPlugin.java:28-82]()

---

