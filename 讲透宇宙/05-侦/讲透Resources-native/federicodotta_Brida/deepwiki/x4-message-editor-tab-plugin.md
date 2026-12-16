<!-- source: DeepWiki mcp.deepwiki.com · repo federicodotta/Brida · extra page Message Editor Tab Plugin · fetched 2026-11-16 -->

# Message Editor Tab Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/burp/BridaMessageEditorPlugin.java](src/main/java/burp/BridaMessageEditorPlugin.java)
- [src/main/java/burp/CustomPlugin.java](src/main/java/burp/CustomPlugin.java)

</details>



## Purpose and Scope

This page documents `BridaMessageEditorPlugin`, which adds a custom tab to Burp Suite's message editor. The tab displays the output of a Frida function applied to the current HTTP message (the **view path**), and optionally allows the user to edit that output and have a second Frida function transform it back, updating the original message (the **edit path**).

For background on the `CustomPlugin` base class, transformation chains, and the `callFrida` mechanism, see [Custom Plugin Engine](#2.2). For the HTTP Listener variant of a custom plugin, see [HTTP Listener Plugin](#2.2.1).

---

## Class Structure

`BridaMessageEditorPlugin` is defined in [src/main/java/burp/BridaMessageEditorPlugin.java]() and has two nested levels:

| Class | Interface(s) | Role |
|---|---|---|
| `BridaMessageEditorPlugin` | `IMessageEditorTabFactory`, `CustomPlugin` | Factory registered with Burp; holds all configuration |
| `BridaMessageEditorPlugin.BridaMessageEditorPluginInner` | `IMessageEditorTab` | One instance per open message editor; owns the `ITextEditor` component |

The factory/tab split follows the standard Burp extension model: Burp calls `createNewInstance()` on the factory each time a new message editor opens, and calls `setMessage`/`getMessage` on the returned `IMessageEditorTab` instance.

**Class diagram: BridaMessageEditorPlugin structure**

```mermaid
classDiagram
    class CustomPlugin {
        +callFrida(parameters)
        +getParametersCustomPlugin(content, isRequest)
        +encodeCustomPluginValue(value, transformations)
        +decodeCustomPluginOutput(value, transformations)
        +isPluginEnabled(content, isRequest)
        +exportPlugin()
    }
    class IMessageEditorTabFactory {
        <<interface>>
        +createNewInstance(controller, editable) IMessageEditorTab
    }
    class BridaMessageEditorPlugin {
        -tabCaption: String
        -customPluginEditedContentLocation: BridaMessageEditorPluginOutputLocation
        -customPluginEditedContentLocationString: String
        -customPluginEditedContentEncodingFridaInput: List~Transformation~
        -customPluginEditedContentFridaFunctionName: String
        -customPluginEditedContentFridaOutputDecoding: List~Transformation~
        -customPluginEditedContentOutputEncoding: List~Transformation~
        +enable()
        +disable()
        +exportPlugin(): String
        +createNewInstance(controller, editable): IMessageEditorTab
    }
    class BridaMessageEditorPluginInner {
        -controller: IMessageEditorController
        -txtInput: ITextEditor
        -currentMessage: byte[]
        -isRequest: boolean
        +getTabCaption(): String
        +getUiComponent(): Component
        +isEnabled(content, isRequest): boolean
        +isModified(): boolean
        +setMessage(content, isRequest)
        +getMessage(): byte[]
        +getSelectedData(): byte[]
    }
    CustomPlugin <|-- BridaMessageEditorPlugin
    IMessageEditorTabFactory <|.. BridaMessageEditorPlugin
    BridaMessageEditorPlugin +-- BridaMessageEditorPluginInner
```

Sources: [src/main/java/burp/BridaMessageEditorPlugin.java:14-85](), [src/main/java/burp/CustomPlugin.java:28-82]()

---

## Configuration Fields

`BridaMessageEditorPlugin` carries two distinct groups of configuration, reflecting its two operational paths.

### View path fields (inherited from `CustomPlugin`)

These are set via the `CustomPlugin` constructor and control how the tab content is generated when a message is first displayed:

| Field | Type | Purpose |
|---|---|---|
| `customPluginExportedFunctionName` | `String` | Frida function called to produce the displayed value |
| `customPluginParameter` | `CustomPluginParameterValues` | How to extract parameters from the HTTP message |
| `customPluginParameterEncoding` | `List<Transformation>` | Transformations applied to parameters before Frida call |
| `customPluginOutputDecoding` | `List<Transformation>` | Decode Frida's return value |
| `customPluginOutputEncoding` | `List<Transformation>` | Re-encode before displaying in the text editor |
| `customPluginFunctionOutputString` | `String` | Used as the tab caption (`tabCaption`) |

### Edit path fields (specific to `BridaMessageEditorPlugin`)

These control what happens when the user modifies the tab content and Burp requests the updated message:

| Field | Type | Purpose |
|---|---|---|
| `customPluginEditedContentEncodingFridaInput` | `List<Transformation>` | Encode the edited text before sending to Frida |
| `customPluginEditedContentFridaFunctionName` | `String` | Frida function that converts the edited value back |
| `customPluginEditedContentFridaOutputDecoding` | `List<Transformation>` | Decode Frida's response |
| `customPluginEditedContentOutputEncoding` | `List<Transformation>` | Re-encode before writing back to the HTTP message |
| `customPluginEditedContentLocation` | `BridaMessageEditorPluginOutputLocation` | Where to write the result in the HTTP message |
| `customPluginEditedContentLocationString` | `String` | Regex pattern, used only when location is `REGEX` |

Sources: [src/main/java/burp/BridaMessageEditorPlugin.java:14-85]()

---

## Lifecycle: Enable and Disable

`enable()` and `disable()` register and unregister the factory with Burp's callback system:

```
enable()  → callbacks.registerMessageEditorTabFactory(this)
disable() → callbacks.removeMessageEditorTabFactory(this)
```

Once registered, Burp calls `createNewInstance()` to produce a `BridaMessageEditorPluginInner` for every message editor that opens. The inner instance is stateful — it holds `currentMessage` and a reference to the `ITextEditor` component.

Sources: [src/main/java/burp/BridaMessageEditorPlugin.java:117-130]()

---

## View Path: `setMessage`

`setMessage` is called by Burp whenever a message is loaded into the editor. This path determines what is displayed in the tab.

**Sequence diagram: setMessage (view path)**

```mermaid
sequenceDiagram
    participant Burp as "Burp Suite"
    participant Inner as "BridaMessageEditorPluginInner"
    participant Base as "CustomPlugin"
    participant Pyro as "BridaServicePyro (Python)"
    participant Frida as "Frida Agent"

    Burp->>Inner: "setMessage(content, isRequest)"
    alt "content is null"
        Inner->>Inner: "txtInput.setText(null)"
    else "content not null"
        Inner->>Base: "getParametersCustomPlugin(content, isRequest)"
        Base-->>Inner: "parameters : List<byte[]>"
        Inner->>Base: "callFrida(parameters)"
        Base->>Pyro: "executePyroCall(callexportfunction, customPluginExportedFunctionName, params)"
        Pyro->>Frida: "exports_sync[customPluginExportedFunctionName](params)"
        Frida-->>Pyro: "raw string result"
        Pyro-->>Base: "ret : String"
        Base->>Base: "decodeCustomPluginOutput(ret, customPluginOutputDecoding)"
        Base->>Base: "encodeCustomPluginValue(decoded, customPluginOutputEncoding)"
        Base-->>Inner: "encoded : byte[]"
        Inner->>Inner: "txtInput.setText(encoded)"
        Inner->>Inner: "currentMessage = content"
    end
```

The text displayed in the tab is the Frida return value after applying the `customPluginOutputDecoding` and `customPluginOutputEncoding` transformation chains. The original message bytes are saved as `currentMessage` for use in the edit path.

Sources: [src/main/java/burp/BridaMessageEditorPlugin.java:174-210](), [src/main/java/burp/CustomPlugin.java:263-302]()

---

## Edit Path: `getMessage`

`getMessage` is called by Burp when it needs the message content (e.g. when forwarding or repeating). If the user has modified the text in the tab, this path encodes those edits and calls a second Frida function to reconstruct the HTTP message.

**Sequence diagram: getMessage (edit path)**

```mermaid
sequenceDiagram
    participant Burp as "Burp Suite"
    participant Inner as "BridaMessageEditorPluginInner"
    participant Pyro as "BridaServicePyro (Python)"
    participant Frida as "Frida Agent"

    Burp->>Inner: "getMessage()"
    alt "location is NONE"
        Inner-->>Burp: "currentMessage (unchanged)"
    else "txtInput.isTextModified() == false"
        Inner-->>Burp: "currentMessage (unchanged)"
    else "text was modified"
        Inner->>Inner: "editedContent = txtInput.getText()"
        Inner->>Inner: "encodeCustomPluginValue(editedContent, customPluginEditedContentEncodingFridaInput)"
        Inner->>Pyro: "executePyroCall(callexportfunction, customPluginEditedContentFridaFunctionName, params)"
        Pyro->>Frida: "exports_sync[customPluginEditedContentFridaFunctionName](params)"
        Frida-->>Pyro: "raw string result"
        Pyro-->>Inner: "ret : String"
        Inner->>Inner: "decodeCustomPluginOutput(ret, customPluginEditedContentFridaOutputDecoding)"
        Inner->>Inner: "encodeCustomPluginValue(decoded, customPluginEditedContentOutputEncoding)"
        Inner->>Inner: "route output by customPluginEditedContentLocation"
        Inner-->>Burp: "modified message bytes"
    end
```

If neither Pyro nor the application is running at the time `getMessage` is called, the method logs an error and returns `currentMessage` unchanged ([src/main/java/burp/BridaMessageEditorPlugin.java:364-367]()).

Sources: [src/main/java/burp/BridaMessageEditorPlugin.java:213-373]()

---

## Output Location Modes

The `BridaMessageEditorPluginOutputLocation` enum ([src/main/java/burp/BridaMessageEditorPlugin.java:24-49]()) controls how the final encoded bytes are written back into the HTTP message when `getMessage` is called.

| Enum Value | Display Name | Behavior |
|---|---|---|
| `NONE` | Discard (view only mode) | Returns `currentMessage` immediately; no Frida call is made |
| `CONSOLE` | Print in Brida console and return original request/response | Prints result to Brida console; returns `currentMessage` |
| `COMPLETE_RECALCULATE` | Replace complete request/response (length updated) | Replaces the entire message; `Content-Length` is recalculated via `recalculateMessageBodyLength()` |
| `COMPLETE_NOT_RECALCULATE` | Replace complete request/response (length NOT updated) | Replaces the entire message as-is; no `Content-Length` adjustment |
| `BODY` | Replace request/response body | Replaces body bytes, preserves headers; uses `replaceOutputBody()` |
| `HEADERS` | Replace request/response headers | Replaces headers, preserves body; uses `replaceOutputHeaders()` |
| `REGEX` | Regex (with parenthesys) | Substitutes the first capture group match in `currentMessage` using `customPluginEditedContentLocationString`; falls back to console on no match |

The helper methods `recalculateMessageBodyLength`, `replaceOutputBody`, and `replaceOutputHeaders` are all defined in `CustomPlugin` ([src/main/java/burp/CustomPlugin.java:474-532]()) and use `IExtensionHelpers.buildHttpMessage` internally.

Sources: [src/main/java/burp/BridaMessageEditorPlugin.java:213-373](), [src/main/java/burp/CustomPlugin.java:474-532]()

---

## The Two Frida Calls in Context

A `BridaMessageEditorPlugin` can invoke **two separate Frida functions**, each with its own transformation chain:

**Diagram: Two Frida function call sites**

```mermaid
flowchart TD
    setMsg["setMessage(content, isRequest)"]
    getMsg["getMessage()"]

    viewParams["getParametersCustomPlugin()\ncustomPluginParameter / customPluginParameterEncoding"]
    callFrida["callFrida()\ncustomPluginExportedFunctionName\ncustomPluginOutputDecoding / customPluginOutputEncoding"]
    display["txtInput.setText(result)"]

    editEncode["encodeCustomPluginValue(editedContent)\ncustomPluginEditedContentEncodingFridaInput"]
    editCall["executePyroCall(callexportfunction)\ncustomPluginEditedContentFridaFunctionName"]
    editDecode["decodeCustomPluginOutput()\ncustomPluginEditedContentFridaOutputDecoding"]
    editEncode2["encodeCustomPluginValue()\ncustomPluginEditedContentOutputEncoding"]
    route["route by customPluginEditedContentLocation"]

    setMsg --> viewParams --> callFrida --> display
    getMsg --> editEncode --> editCall --> editDecode --> editEncode2 --> route
```

The two calls are entirely independent: different function names, different parameter extraction strategies, and different transformation chains. A typical use case is: the view function **decrypts** a ciphertext from the message body (so the analyst can read plaintext), and the edit function **re-encrypts** whatever the analyst typed back before forwarding.

Sources: [src/main/java/burp/BridaMessageEditorPlugin.java:174-373](), [src/main/java/burp/CustomPlugin.java:263-302]()

---

## `isEnabled` Check

`BridaMessageEditorPluginInner.isEnabled()` ([src/main/java/burp/BridaMessageEditorPlugin.java:156-161]()) delegates directly to `isPluginEnabled(content, isRequest)` from `CustomPlugin`. This method checks:

1. That `mainPlugin.serverStarted` and `mainPlugin.applicationSpawned` are both true.
2. That the message direction (`isRequest`) matches `customPluginExecuteOn` (`ALL`, `REQUESTS`, or `RESPONSES`).
3. That the message content satisfies `customPluginExecute` (`ALWAYS`, `PLAINTEXT` substring match, or `REGEX` pattern match).

If all three conditions pass, the tab is shown; otherwise it is hidden from the editor.

Sources: [src/main/java/burp/CustomPlugin.java:214-247]()

---

## Serialization: `exportPlugin`

`exportPlugin()` ([src/main/java/burp/BridaMessageEditorPlugin.java:88-115]()) produces a semicolon-delimited string for import/export. Fields are serialized in this order:

1. `getType().ordinal()` — always `1` (`IMESSAGEEDITORTAB`)
2. `customPluginEditedContentLocation.ordinal()`
3. `customPluginEditedContentLocationString` — Base64 encoded
4. `customPluginEditedContentEncodingFridaInput.toString()`
5. `customPluginEditedContentFridaOutputDecoding.toString()`
6. `customPluginEditedContentFridaFunctionName` — Base64 encoded
7. `customPluginEditedContentOutputEncoding.toString()`
8. `customPluginName` — Base64 encoded
9. `customPluginExportedFunctionName` — Base64 encoded
10. `customPluginExecuteOn.ordinal()`
11. `customPluginExecuteOnContextName` — Base64 encoded
12. `customPluginExecute.ordinal()`
13. `customPluginExecuteString` — Base64 encoded
14. `customPluginParameter.ordinal()`
15. `customPluginParameterString` — Base64 encoded
16. `customPluginParameterEncoding.toString()`
17. `customPluginFunctionOutput.ordinal()`
18. `customPluginFunctionOutputString` — Base64 encoded (also used as `tabCaption`)
19. `customPluginOutputEncoding.toString()`
20. `customPluginOutputDecoding.toString()`

Sources: [src/main/java/burp/BridaMessageEditorPlugin.java:88-115]()

---

## Debug Support

`BridaMessageEditorPluginInner` emits debug messages via `printToExternalDebugFrame()` at every significant step of both the view and edit paths. Debug output includes:

- The original request/response bytes
- The parameters sent to Frida (after encoding)
- The Frida return value (after decoding/encoding)
- The final modified message and which output mode was applied

The debug frame itself is a `JTextArea` inside a `JFrame`, opened by calling `enableDebugToExternalFrame()` on the outer `BridaMessageEditorPlugin` instance. This is inherited from `CustomPlugin` ([src/main/java/burp/CustomPlugin.java:313-358]()).

Sources: [src/main/java/burp/BridaMessageEditorPlugin.java:186-203](), [src/main/java/burp/BridaMessageEditorPlugin.java:232-264](), [src/main/java/burp/CustomPlugin.java:304-358]()

---

