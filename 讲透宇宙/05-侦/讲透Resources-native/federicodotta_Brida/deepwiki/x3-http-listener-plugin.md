<!-- source: DeepWiki mcp.deepwiki.com · repo federicodotta/Brida · extra page HTTP Listener Plugin · fetched 2026-11-16 -->

# HTTP Listener Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/burp/BridaHttpListenerPlugin.java](src/main/java/burp/BridaHttpListenerPlugin.java)
- [src/main/java/burp/CustomPlugin.java](src/main/java/burp/CustomPlugin.java)

</details>



This page documents `BridaHttpListenerPlugin`, the plugin type that intercepts live HTTP traffic as it flows through Burp Suite tools, invokes a Frida exported function via Pyro RPC, and modifies the message in place. For a description of the abstract base class and shared infrastructure (`CustomPlugin`, enumerations, transformation pipeline, `callFrida`), see [Custom Plugin Engine](#2.2). For the message editor tab variant, see [Message Editor Tab Plugin](#2.2.2). For the context menu variant, see [Context Menu Plugin](#2.2.3).

---

## Class Overview

`BridaHttpListenerPlugin` lives in [src/main/java/burp/BridaHttpListenerPlugin.java]() and extends `CustomPlugin` while implementing both Burp's `IHttpListener` and `IProxyListener` interfaces. This dual-interface design is required because Burp routes proxy traffic and non-proxy tool traffic through separate callback chains.

**Class-level fields beyond what `CustomPlugin` holds:**

| Field | Type | Purpose |
|---|---|---|
| `customPluginTools` | `ArrayList<Integer>` | Tool flags this plugin should fire on (e.g. `TOOL_PROXY`, `TOOL_REPEATER`) |
| `processOnlyInScope` | `boolean` | When `true`, skips messages whose URL is not in Burp's active scope |

The `type` is fixed to `CustomPluginType.IHTTPLISTENER` in the constructor [src/main/java/burp/BridaHttpListenerPlugin.java:33]().

---

## Listener Registration

### Diagram: Listener Registration Logic

```mermaid
flowchart TD
    E["enable()"]
    D["disable()"]

    E --> C1{"customPluginTools\ncontains TOOL_PROXY\nAND size == 1?"}
    C1 -->|"Yes"| R1["registerProxyListener(this)"]
    C1 -->|"No"| C2{"customPluginTools\ndoes NOT contain\nTOOL_PROXY?"}
    C2 -->|"Yes"| R2["registerHttpListener(this)"]
    C2 -->|"No"| R3["registerProxyListener(this)\n+\nregisterHttpListener(this)"]

    D --> C4{"same tool\nconditions"}
    C4 -->|"Proxy only"| U1["removeProxyListener(this)"]
    C4 -->|"No proxy"| U2["removeHttpListener(this)"]
    C4 -->|"Both"| U3["removeProxyListener(this)\n+\nremoveHttpListener(this)"]
```

Sources: [src/main/java/burp/BridaHttpListenerPlugin.java:73-102]()

`IHttpListener.processHttpMessage` is **never** called for proxy traffic; Burp delivers proxy messages exclusively through `IProxyListener.processProxyMessage`. For a plugin that needs to intercept both proxy and other tools, both listeners must be registered.

---

## Message Processing Entry Points

Two callback methods gate traffic before delegating to `executeBridaFunction`.

### `processHttpMessage` (non-proxy tools)

[src/main/java/burp/BridaHttpListenerPlugin.java:106-121]()

Checks performed before calling `executeBridaFunction`:

1. **Scope check** — if `processOnlyInScope`, evaluates `callbacks.isInScope(url)`.
2. **Tool flag check** — `customPluginTools.contains(toolFlag)`.
3. **Plugin-enabled check** — delegates to `isPluginEnabled(requestResponseBytes, messageIsRequest)` on the base class, which verifies that the Pyro server is started, the application is spawned, and the `customPluginExecuteOn` / `customPluginExecute` conditions match.
4. **Proxy exclusion** — explicitly requires `toolFlag != IBurpExtenderCallbacks.TOOL_PROXY`, preventing double-processing when both listeners are registered.

### `processProxyMessage` (proxy tool)

[src/main/java/burp/BridaHttpListenerPlugin.java:142-158]()

Checks performed:

1. **Scope check** — same as above.
2. **Tool flag check** — `customPluginTools.contains(IBurpExtenderCallbacks.TOOL_PROXY)`.
3. **Plugin-enabled check** — same base-class call.

There is no proxy exclusion guard here; the proxy path is only reached by the `IProxyListener` callback.

---

## `executeBridaFunction` Orchestration

[src/main/java/burp/BridaHttpListenerPlugin.java:160-296]()

This is the central method that coordinates parameter extraction, the Frida call, and output handling.

### Diagram: executeBridaFunction Flow

```mermaid
sequenceDiagram
    participant Caller as "processHttpMessage /\nprocessProxyMessage"
    participant EBF as "executeBridaFunction()"
    participant GPC as "getParametersCustomPlugin()"
    participant CF as "callFrida()"
    participant OH as "Output Handler"
    participant MI as "IHttpRequestResponse\nmessageInfo"

    Caller->>EBF: "messageInfo, messageIsRequest"
    EBF->>EBF: "extract requestResponseBytes"
    EBF->>EBF: "printToExternalDebugFrame (original message)"
    EBF->>GPC: "requestResponseBytes, messageIsRequest"
    GPC-->>EBF: "List<byte[]> parameters"
    EBF->>EBF: "printToExternalDebugFrame (parameters)"
    EBF->>CF: "parameters"
    CF-->>EBF: "byte[] ret"
    EBF->>EBF: "printToExternalDebugFrame (returned value)"
    EBF->>OH: "dispatch on customPluginFunctionOutput"
    OH-->>MI: "setRequest() or setResponse()"
```

Sources: [src/main/java/burp/BridaHttpListenerPlugin.java:160-296]()

---

## Parameter Extraction

Parameter extraction is handled by `getParametersCustomPlugin` in the `CustomPlugin` base class. The valid parameter modes for `IHttpListener` are defined in `CustomPlugin.functionParametersIHttpListener` [src/main/java/burp/CustomPlugin.java:135-141]():

| `CustomPluginParameterValues` | Behavior |
|---|---|
| `NONE` | Empty parameter list; function is called with no arguments |
| `COMPLETE` | Entire request or response bytes, after encoding |
| `HEADERS` | Bytes from start of message up to (but not including) the double CRLF body separator |
| `BODY` | Bytes from body offset to end of message |
| `REGEX` | Each capture group in `customPluginParameterString` becomes one parameter |
| `FIXED` | Parameters from `customPluginParameterString` split on the literal delimiter `#,#` |

> Note: `POPUP` and `CONTEXT` are **not** available for `IHttpListener` plugins. `POPUP` would block the HTTP thread; `CONTEXT` requires a user selection which is unavailable during passive interception.

Each extracted value is passed through the `customPluginParameterEncoding` transformation chain before being sent to Frida. See [Custom Plugin Engine](#2.2) for transformation chain details.

---

## Output Handling Modes

After `callFrida` returns `byte[] ret` (already decoded and re-encoded per the output transformation chains), the `executeBridaFunction` method dispatches on `customPluginFunctionOutput`.

The valid output modes for `IHttpListener` are defined in `CustomPlugin.functionOutputValuesIHttpListener` [src/main/java/burp/CustomPlugin.java:193-199]():

### Diagram: Output Mode Dispatch

```mermaid
flowchart TD
    RET["byte[] ret from callFrida()"]
    RET --> SW{"customPluginFunctionOutput"}

    SW -->|"BRIDA"| B["printSuccessMessage()\nto Brida console"]
    SW -->|"HEADERS"| H["replaceOutputHeaders()\n→ setRequest / setResponse"]
    SW -->|"BODY"| BD["replaceOutputBody()\n→ setRequest / setResponse"]
    SW -->|"COMPLETE_RECALCULATE"| CR["recalculateMessageBodyLength(ret)\n→ setRequest / setResponse"]
    SW -->|"COMPLETE_NOT_RECALCULATE"| CN["ret used as-is\n→ setRequest / setResponse"]
    SW -->|"REGEX"| RX{"Pattern matches\ncapture group 1\nin original message?"}
    RX -->|"Yes"| RXY["StringBuilder.replace()\n→ rebuild with buildHttpMessage()\n→ setRequest / setResponse"]
    RX -->|"No"| RXN["printException + fallback\nto Brida console"]
```

Sources: [src/main/java/burp/BridaHttpListenerPlugin.java:190-291]()

### Mode Details

| Mode | What Frida returns | How it is applied |
|---|---|---|
| `BRIDA` | Any string | Printed to Brida's stdout/log panel; message is not modified |
| `HEADERS` | Header block as `\r\n`-delimited string | `replaceOutputHeaders()` splits on `\r\n`, keeps original body, rebuilds via `buildHttpMessage()` |
| `BODY` | New body bytes | `replaceOutputBody()` keeps original headers, replaces body, rebuilds via `buildHttpMessage()` |
| `COMPLETE_RECALCULATE` | Entire raw message | `recalculateMessageBodyLength()` re-parses headers/body and rebuilds with correct `Content-Length` |
| `COMPLETE_NOT_RECALCULATE` | Entire raw message | Used verbatim; `Content-Length` is the caller's responsibility |
| `REGEX` | Replacement string for capture group 1 | Regex in `customPluginFunctionOutputString` locates group 1 in the original message; `StringBuilder.replace()` substitutes it; `buildHttpMessage()` corrects `Content-Length` |

For `REGEX`, if the pattern does not match, the output falls back to printing to the Brida console [src/main/java/burp/BridaHttpListenerPlugin.java:282-289]().

For `HEADERS` and `BODY`, helper methods are defined in `CustomPlugin` at [src/main/java/burp/CustomPlugin.java:499-532]().

---

## Plugin Serialization (`exportPlugin`)

[src/main/java/burp/BridaHttpListenerPlugin.java:38-71]()

`exportPlugin()` produces a semicolon-delimited string for persistence (import/export CSV). The format is:

```
<type ordinal>;<tool flags CSV>;<processOnlyInScope>;<name b64>;<function b64>;<executeOn ordinal>;<executeOnContext b64>;<execute ordinal>;<executeString b64>;<parameter ordinal>;<parameterString b64>;<parameterEncoding>;<output ordinal>;<outputString b64>;<outputEncoding>;<outputDecoding>
```

- `type ordinal` is always `0` (`CustomPluginType.IHTTPLISTENER.ordinal()`).
- `tool flags CSV` is the comma-joined integers from `customPluginTools`.
- String fields are Base64-encoded to safely handle special characters.
- Encoding/decoding lists use `List.toString()` directly.

---

## Preconditions for Execution

`isPluginEnabled` (inherited from `CustomPlugin` [src/main/java/burp/CustomPlugin.java:214-247]()) enforces:

1. `mainPlugin.serverStarted` — Pyro server process is running.
2. `mainPlugin.applicationSpawned` — Frida is attached to the target application.
3. `customPluginExecuteOn` matches the message direction (`ALL`, `REQUESTS`, or `RESPONSES`).
4. `customPluginExecute` condition is satisfied:
   - `ALWAYS` — unconditional
   - `PLAINTEXT` — message bytes contain `customPluginExecuteString` as a substring
   - `REGEX` — `customPluginExecuteString` matches the message bytes

If any precondition fails, `processHttpMessage` / `processProxyMessage` silently skip without modifying the message.

---

## Debug Window

`BridaHttpListenerPlugin` inherits the `enableDebugToExternalFrame()` / `printToExternalDebugFrame()` mechanism from `CustomPlugin` [src/main/java/burp/CustomPlugin.java:304-358](). When enabled, a floating `JFrame` with a scrollable `JTextArea` receives step-by-step trace output at each stage of `executeBridaFunction`: original message, extracted parameters, returned value, and modified message.

---

