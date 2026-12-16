<!-- source: DeepWiki mcp.deepwiki.com · repo federicodotta/Brida · page 2 Burp Suite Extension · fetched 2026-11-16 -->

# Burp Suite Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/burp/BurpExtender.java](src/main/java/burp/BurpExtender.java)
- [src/main/java/burp/CustomPlugin.java](src/main/java/burp/CustomPlugin.java)

</details>



This page covers the Java layer of Brida: the Burp Suite extension that lives in the `burp` package under `src/main/java/burp/`. It describes the package layout, the principal classes, the GUI structure, and the relationships between subsystems. Detail on individual subsystems is covered in the child pages listed below.

For information on the Python Pyro bridge that this extension starts and communicates with, see [Python Pyro Server](#3). For the Frida agent scripts that the bridge loads into a target process, see [Frida Agent Scripts](#4).

---

## Package Overview

All Java source files are placed in the `burp` package, which is the conventional namespace for Burp Suite extensions. The package contains:

| Class / File | Role |
|---|---|
| `BurpExtender` | Main entry point; implements `IBurpExtender` |
| `CustomPlugin` | Abstract base class for all plugin types |
| `BridaHttpListenerPlugin` | `IHttpListener` / `IProxyListener` plugin |
| `BridaMessageEditorPlugin` | `IMessageEditorTabFactory` plugin |
| `BridaContextMenuPlugin` | `IContextMenuFactory` plugin |
| `BridaButtonPlugin` | `JButton`-based plugin in the hooks panel |
| `DefaultHook` | Data class representing a predefined or tree-derived hook |
| `TrapTableItem` | Row model for the graphical hooks trap table |
| `TrapTableModel` | `AbstractTableModel` backing the trap table |
| `CustomPluginsTableModel` | `AbstractTableModel` backing the custom plugins table |

Sources: [src/main/java/burp/BurpExtender.java:116-116](), [src/main/java/burp/CustomPlugin.java:28-28]()

---

## Class Hierarchy

**Class relationship diagram**

```mermaid
classDiagram
    class BurpExtender {
        +registerExtenderCallbacks()
        +actionPerformed()
        +initializeDefaultHooks()
        +executePyroCall()
        +addButtonToHooksAndFunctions()
    }
    class CustomPlugin {
        <<abstract>>
        +enable()
        +disable()
        +exportPlugin()
        +callFrida()
        +isPluginEnabled()
        +getParametersCustomPlugin()
    }
    class BridaHttpListenerPlugin {
        +processHttpMessage()
        +executeBridaFunction()
    }
    class BridaMessageEditorPlugin {
        +setMessage()
        +getMessage()
    }
    class BridaContextMenuPlugin {
        +createMenuItems()
        +executeAction()
    }
    class BridaButtonPlugin {
        +enable()
        +disable()
    }
    class DefaultHook {
        +name
        +fridaExportName
        +isInterceptorHook
        +parameters
        +isEnabled
    }
    class TrapTableItem {
        +getDefaultHook()
    }

    BurpExtender --> CustomPlugin : manages list of
    CustomPlugin <|-- BridaHttpListenerPlugin
    CustomPlugin <|-- BridaMessageEditorPlugin
    CustomPlugin <|-- BridaContextMenuPlugin
    CustomPlugin <|-- BridaButtonPlugin
    BurpExtender --> DefaultHook : creates via initializeDefaultHooks
    TrapTableItem --> DefaultHook : wraps
```

Sources: [src/main/java/burp/BurpExtender.java:116-116](), [src/main/java/burp/CustomPlugin.java:28-93]()

---

## Plugin Type System

`CustomPlugin` defines the enumeration `CustomPluginType` that identifies which Burp API surface a plugin implementation wraps:

| Enum Value | Concrete Class | Burp API |
|---|---|---|
| `IHTTPLISTENER` | `BridaHttpListenerPlugin` | `IHttpListener`, `IProxyListener` |
| `IMESSAGEEDITORTAB` | `BridaMessageEditorPlugin` | `IMessageEditorTabFactory` |
| `ICONTEXTMENU` | `BridaContextMenuPlugin` | `IContextMenuFactory` |
| `JBUTTON` | `BridaButtonPlugin` | Swing `JButton` in the hooks panel |

Each plugin is instantiated from the Custom Plugins UI form in `BurpExtender` and stored in the list managed by `CustomPluginsTableModel`.

Sources: [src/main/java/burp/CustomPlugin.java:88-93]()

---

## Shared Enumeration Types

These enumerations are defined as inner `enum` types inside `CustomPlugin` and are shared across all four plugin subtypes.

**`CustomPluginExecuteOnValues`** — when a plugin fires:

| Value | Meaning |
|---|---|
| `ALL` | Every request and response |
| `REQUESTS` | Requests only |
| `RESPONSES` | Responses only |
| `CONTEXT` | Context-menu invocation |
| `BUTTON` | Button click invocation |

**`CustomPluginExecuteValues`** — secondary filter condition:

| Value | Meaning |
|---|---|
| `ALWAYS` | Unconditionally |
| `PLAINTEXT` | When message contains a specific substring |
| `REGEX` | When message matches a regex |

**`CustomPluginParameterValues`** — how to extract the Frida function's input:

| Value | Description |
|---|---|
| `NONE` | No parameters |
| `COMPLETE` | Full request/response bytes |
| `HEADERS` | Headers section only |
| `BODY` | Body section only |
| `CONTEXT` | Highlighted selection (context menu only) |
| `REGEX` | Capture group(s) from a regex |
| `FIXED` | Literal value(s), `#,#`-separated |
| `POPUP` | Prompt the user with a dialog |

**`CustomPluginFunctionOutputValues`** — what to do with the Frida return value:

| Value | Description |
|---|---|
| `BRIDA` | Print to Brida console |
| `POPUP` | Show in a popup dialog |
| `CONTEXT` | Replace highlighted selection |
| `REGEX` | Replace regex match in message |
| `MESSAGE_EDITOR` | Display in a named message editor tab |
| `HEADERS` | Replace message headers |
| `BODY` | Replace message body |
| `COMPLETE_RECALCULATE` | Replace entire message, recalculate `Content-Length` |
| `COMPLETE_NOT_RECALCULATE` | Replace entire message, leave `Content-Length` as-is |

Sources: [src/main/java/burp/CustomPlugin.java:95-213]()

---

## GUI Layout

`BurpExtender` builds the entire UI in `registerExtenderCallbacks` on the Swing EDT via `SwingUtilities.invokeLater`. The top-level structure is a horizontal `JSplitPane`: the left side holds a vertical `JSplitPane` (tabs above, Brida console below); the right side holds the control button panel.

**GUI layout diagram**

```mermaid
graph TD
    mainPanel["mainPanel (JPanel)"]
    splitPane["splitPane (JSplitPane HORIZONTAL)"]
    consoleTabbedSplitPane["consoleTabbedSplitPane (JSplitPane VERTICAL)"]
    tabbedPanel["tabbedPanel (JTabbedPane)"]
    console["pluginConsoleTextArea (JEditorPane)"]
    rightSplitPane["rightSplitPane (JPanel, GridBagLayout)"]

    mainPanel --> splitPane
    splitPane --> consoleTabbedSplitPane
    splitPane --> rightSplitPane
    consoleTabbedSplitPane --> tabbedPanel
    consoleTabbedSplitPane --> console

    tabbedPanel --> t1["Tab: Configurations"]
    tabbedPanel --> t2["Tab: JS Editor"]
    tabbedPanel --> t3["Tab: Hooks and functions (JTabbedPane: Android / iOS / Other)"]
    tabbedPanel --> t4["Tab: Graphical analysis (JTree + search bar)"]
    tabbedPanel --> t5["Tab: Graphical hooks (trapTable JTable)"]
    tabbedPanel --> t6["Tab: Custom plugins (form + customPluginsTable JTable)"]
    tabbedPanel --> t7["Tab: Generate stubs (ITextEditor)"]
    tabbedPanel --> t8["Tab: Debug export (executeMethod panel)"]

    rightSplitPane --> b1["Server / App status labels"]
    rightSplitPane --> b2["Start/Kill server buttons"]
    rightSplitPane --> b3["Spawn/Attach/Kill/Detach buttons"]
    rightSplitPane --> b4["Reload JS / Compile buttons"]
    rightSplitPane --> b5["Tab-contextual buttons (show/hide by tab)"]
```

The right-hand buttons are conditionally shown or hidden by `showHideButtons(int selectedTabIndex)` when the active tab changes.

Sources: [src/main/java/burp/BurpExtender.java:434-1586]()

---

## Pyro Communication Path

`BurpExtender.executePyroCall` is the single static method through which every component in the extension talks to the Python Pyro server. Plugin classes call it indirectly through `CustomPlugin.callFrida`, which constructs a `PyroProxy` per call and then delegates to `executePyroCall`.

**Communication flow diagram**

```mermaid
sequenceDiagram
    participant Plugin as "CustomPlugin subclass"
    participant CF as "callFrida() [CustomPlugin]"
    participant EP as "executePyroCall() [BurpExtender]"
    participant PP as "PyroProxy (Pyrolite)"
    participant Pyro as "BridaServicePyro (Python)"
    participant Frida as "Frida Agent (JS)"

    Plugin->>CF: parameters (List<byte[]>)
    CF->>EP: pp, "callexportfunction", [exportName, args]
    EP->>PP: call("callexportfunction", ...)
    PP->>Pyro: Pyro4 RPC over TCP
    Pyro->>Frida: exports_sync.exportName(args)
    Frida-->>Pyro: return value (string)
    Pyro-->>PP: serialized result
    PP-->>EP: Object
    EP-->>CF: String result
    CF-->>Plugin: decoded/encoded byte[]
```

Sources: [src/main/java/burp/CustomPlugin.java:263-302]()

---

## Transformation Pipeline

The `Transformation` inner class (defined inside `BurpExtender`) represents a single encoding or decoding step. Lists of `Transformation` instances are chained as pipelines. Three pipeline fields exist on each plugin:

- `customPluginParameterEncoding` — applied to parameters before they are sent to Frida
- `customPluginOutputDecoding` — applied to the raw string returned by Frida
- `customPluginOutputEncoding` — applied to the decoded output before inserting it back into the message

The static helper methods `encodeCustomPluginValue` and `decodeCustomPluginOutput` in `CustomPlugin` iterate over these lists and apply each step in order.

Sources: [src/main/java/burp/CustomPlugin.java:446-472]()

---

## Default Hooks

`BurpExtender.initializeDefaultHooks` [src/main/java/burp/BurpExtender.java:330-362]() populates the Hooks and functions tab with pre-built `DefaultHook` instances organized into three sub-tabs:

| Sub-tab | Hooks |
|---|---|
| **Android** | SSL pinning bypass (CA + no-CA), OkHttp hostname verifier, root detection, keystore tracing, crypto tracing, fingerprint bypass 1 & 2 |
| **iOS** | SSL pinning bypass (iOS 10–13), jailbreak bypass, TouchID bypass, crypto tracing |
| **Other** | (extensible via tree-based analysis) |

Each `DefaultHook` is passed to `addButtonToHooksAndFunctions`, which creates a `BridaButtonPlugin` entry and adds a `JButton` to the appropriate platform panel.

For detail on `DefaultHook` fields and construction, see [DefaultHook Data Class](#2.4). For detail on `BridaButtonPlugin`, see [Button Plugin](#2.2.4).

---

## Subsystem Map

The diagram below maps each subsystem name used in this wiki to the concrete Java class and source file that implements it.

**Subsystem-to-class mapping**

```mermaid
graph LR
    subgraph "src/main/java/burp/"
        BE["BurpExtender.java\nBurpExtender"]
        CP["CustomPlugin.java\nCustomPlugin (abstract)"]
        HL["BridaHttpListenerPlugin.java\nBridaHttpListenerPlugin"]
        ME["BridaMessageEditorPlugin.java\nBridaMessageEditorPlugin"]
        CM["BridaContextMenuPlugin.java\nBridaContextMenuPlugin"]
        BP["BridaButtonPlugin.java\nBridaButtonPlugin"]
        DH["DefaultHook.java\nDefaultHook"]
        TTI["TrapTableItem.java\nTrapTableItem"]
        TTM["TrapTableModel.java\nTrapTableModel"]
        CPTM["CustomPluginsTableModel\n(inner class of BurpExtender)"]
    end

    BE -- "manages" --> CP
    CP -- "extended by" --> HL
    CP -- "extended by" --> ME
    CP -- "extended by" --> CM
    CP -- "extended by" --> BP
    BE -- "creates" --> DH
    DH -- "wrapped by" --> TTI
    TTI -- "displayed in" --> TTM
    CP -- "displayed in" --> CPTM
```

Sources: [src/main/java/burp/BurpExtender.java:116-116](), [src/main/java/burp/CustomPlugin.java:28-93]()

---

## Child Pages

| Page | Topic |
|---|---|
| [BurpExtender Main Class](#2.1) | `registerExtenderCallbacks`, Pyro lifecycle, Frida session control, `actionPerformed`, settings persistence, `executePyroCall` |
| [Custom Plugin Engine](#2.2) | `CustomPlugin` abstract class, all enumerations, `Transformation` pipeline, `callFrida`, `exportPlugin` |
| [HTTP Listener Plugin](#2.2.1) | `BridaHttpListenerPlugin`, tool flag filtering, parameter extraction, all output modes |
| [Message Editor Tab Plugin](#2.2.2) | `BridaMessageEditorPlugin`, `setMessage`/`getMessage` paths, output location modes |
| [Context Menu Plugin](#2.2.3) | `BridaContextMenuPlugin`, `createMenuItems`, `executeAction`, CONTEXT selection, POPUP output |
| [Button Plugin](#2.2.4) | `BridaButtonPlugin`, `DefaultHook` construction paths, `CustomPluginsTableModel` |
| [Graphical Analysis and Trap Table](#2.3) | Tree-based binary analysis UI, `TreePopup`, `TrapTableItem`, `TrapTableModel` |
| [DefaultHook Data Class](#2.4) | `DefaultHook` fields, `initializeDefaultHooks`, predefined Android/iOS entries |

---

