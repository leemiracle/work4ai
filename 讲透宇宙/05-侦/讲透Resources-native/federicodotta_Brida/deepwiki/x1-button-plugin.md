<!-- source: DeepWiki mcp.deepwiki.com · repo federicodotta/Brida · extra page Button Plugin · fetched 2026-11-16 -->

# Button Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/burp/BridaButtonPlugin.java](src/main/java/burp/BridaButtonPlugin.java)
- [src/main/java/burp/CustomPlugin.java](src/main/java/burp/CustomPlugin.java)
- [src/main/java/burp/CustomPluginsTableModel.java](src/main/java/burp/CustomPluginsTableModel.java)

</details>



This page documents `BridaButtonPlugin`, which is the `CustomPluginType.JBUTTON` variant of the custom plugin system. A button plugin adds a clickable `JButton` to the Brida hooks and functions panel, allowing a Frida-exported function to be invoked on demand rather than automatically on HTTP traffic. This page also covers `CustomPluginsTableModel`, which renders all active plugins (of any type) in the plugin management `JTable`.

For background on the abstract base class, enumerations, and the general plugin pipeline, see the Custom Plugin Engine page ([2.2](#2.2)). For the `DefaultHook` data class that button plugins wrap, see [2.4](#2.4).

---

## Class Overview

`BridaButtonPlugin` ([src/main/java/burp/BridaButtonPlugin.java:9-92]()) extends `CustomPlugin` and holds two instance-level references:

| Field | Type | Purpose |
|---|---|---|
| `buttonPanel` | `JPanel` | The panel added to the hooks/functions UI; returned by `addButtonToHooksAndFunctions` |
| `hookOrFunction` | `DefaultHook` | Encapsulates all metadata needed to render and execute the button |

The plugin type is fixed at `CustomPlugin.CustomPluginType.JBUTTON` and is set unconditionally in the constructor ([src/main/java/burp/BridaButtonPlugin.java:35]()).

---

## Supported Parameter and Output Modes

Button plugins do not operate on HTTP messages, so their parameter and output options are a strict subset of what other plugin types support.

**Allowed parameter modes** (`functionParametersJButton`, [src/main/java/burp/CustomPlugin.java:159-162]()):

| `CustomPluginParameterValues` | Meaning |
|---|---|
| `NONE` | No parameters passed to the Frida function |
| `FIXED` | Parameters embedded in plugin definition, split by `#,#` |
| `POPUP` | User is prompted for parameters at click time |

**Allowed output modes** (`functionOutputValuesJButton`, [src/main/java/burp/CustomPlugin.java:211-212]()):

| `CustomPluginFunctionOutputValues` | Meaning |
|---|---|
| `BRIDA` | Return value is printed to the Brida console |

Because a button plugin does not operate on a live HTTP message, all output modes that reference request/response content (`HEADERS`, `BODY`, `COMPLETE_RECALCULATE`, `CONTEXT`, etc.) are unavailable.

Sources: [src/main/java/burp/CustomPlugin.java:159-162](), [src/main/java/burp/CustomPlugin.java:211-212]()

---

## DefaultHook Construction Paths

The constructor builds a `DefaultHook` through one of three branches depending on the combination of `isInterceptorHook` and `customPluginParameter` ([src/main/java/burp/BridaButtonPlugin.java:27-34]()):

**Construction path diagram:**

```mermaid
flowchart TD
    C["BridaButtonPlugin constructor"]
    C --> Q1{"isInterceptorHook?"}
    Q1 -- "true" --> A["new DefaultHook(name, platform, exportName,\n isInterceptorHook=true,\n params=empty list,\n encoding=null,\n popupParameters=false)"]
    Q1 -- "false" --> Q2{"customPluginParameter\n== POPUP?"}
    Q2 -- "true" --> B["new DefaultHook(name, platform, exportName,\n isInterceptorHook=false,\n params=empty list,\n encoding=customPluginParameterEncoding,\n popupParameters=true)"]
    Q2 -- "false" --> C2["new DefaultHook(name, platform, exportName,\n isInterceptorHook=false,\n params=getParametersCustomPlugin(null,false),\n encoding=customPluginParameterEncoding,\n popupParameters=false)"]
```

**Path details:**

| Condition | `popupParameters` | `parameters` | Notes |
|---|---|---|---|
| `isInterceptorHook == true` | `false` | Empty `ArrayList` | Interceptor hooks cannot accept parameters; encoding is `null` |
| `isInterceptorHook == false` AND `POPUP` | `true` | Empty `ArrayList` | Prompt shown at click time by `DefaultHook` |
| `isInterceptorHook == false` AND not `POPUP` | `false` | Result of `getParametersCustomPlugin(null, false)` | Resolves `FIXED` or `NONE` immediately at construction |

The `getParametersCustomPlugin(null, false)` call ([src/main/java/burp/CustomPlugin.java:360-435]()) safely handles `NONE` (returns empty list) and `FIXED` (splits `customPluginParameterString` by `#,#`). Passing `null` as the request/response byte array is safe because neither `NONE` nor `FIXED` inspect message content.

Sources: [src/main/java/burp/BridaButtonPlugin.java:27-34](), [src/main/java/burp/CustomPlugin.java:360-435]()

---

## Enable and Disable Lifecycle

**Lifecycle diagram:**

```mermaid
stateDiagram-v2
    [*] --> Disabled: "constructor (isEnabled=false)"
    Disabled --> Enabled: "enable() calls addButtonToHooksAndFunctions(hookOrFunction)"
    Enabled --> Disabled: "disable() -> removeButtonFromHooksAndFunctions() returns true"
    Enabled --> Enabled: "disable() -> removeButtonFromHooksAndFunctions() returns false\n(application running; interceptor hook cannot be removed)"
```

### `enable()`

[src/main/java/burp/BridaButtonPlugin.java:66-70]()

1. Calls `getMainPlugin().addButtonToHooksAndFunctions(hookOrFunction)`, which renders a `JButton` in the Brida UI and returns the enclosing `JPanel`.
2. Stores the returned panel in `buttonPanel`.
3. Calls `setOnOff(true)`.

### `disable()`

[src/main/java/burp/BridaButtonPlugin.java:73-79]()

1. Only proceeds if `isOn()` is `true`.
2. Calls `getMainPlugin().removeButtonFromHooksAndFunctions(buttonPanel, hookOrFunction)`.
3. **Conditional failure:** For interceptor hooks, removal may be refused if the Frida application is currently running. In that case the method returns `false` and `setOnOff(false)` is **not** called — the plugin remains in the `Enabled` state.
4. If removal succeeds, calls `setOnOff(false)`.

This asymmetry is intentional: an active interceptor hook cannot safely be removed while the agent is attached.

Sources: [src/main/java/burp/BridaButtonPlugin.java:66-79]()

---

## Plugin Serialization (`exportPlugin`)

`exportPlugin()` ([src/main/java/burp/BridaButtonPlugin.java:40-63]()) serializes the plugin to a semicolon-delimited string. String fields are Base64-encoded to avoid delimiter collisions.

**Field order in the exported string:**

| Position | Value | Encoding |
|---|---|---|
| 0 | `getType().ordinal()` (= `3` for `JBUTTON`) | Plain integer |
| 1 | `hookOrFunction.getOs()` | Plain integer |
| 2 | `hookOrFunction.isInterceptorHook()` | `true`/`false` string |
| 3 | `getCustomPluginName()` | Base64 |
| 4 | `getCustomPluginExportedFunctionName()` | Base64 |
| 5 | `getCustomPluginExecuteOn().ordinal()` | Plain integer |
| 6 | `getCustomPluginExecuteOnContextName()` | Base64 |
| 7 | `getCustomPluginParameter().ordinal()` | Plain integer |
| 8 | `getCustomPluginParameterString()` | Base64 |
| 9 | `getCustomPluginParameterEncoding().toString()` | List `toString()` |
| 10 | `getCustomPluginFunctionOutput().ordinal()` | Plain integer |
| 11 | `getCustomPluginFunctionOutputString()` | Base64 |
| 12 | `getCustomPluginOutputEncoding().toString()` | List `toString()` |
| 13 | `getCustomPluginOutputDecoding().toString()` | List `toString()` |

Sources: [src/main/java/burp/BridaButtonPlugin.java:40-63]()

---

## CustomPluginsTableModel

`CustomPluginsTableModel` ([src/main/java/burp/CustomPluginsTableModel.java:9-122]()) extends `AbstractTableModel` and backs the `JTable` that displays all registered plugins in the Brida UI, regardless of type. It holds a `List<CustomPlugin>` and maps each row to a `CustomPlugin` entry.

### Column Schema

[src/main/java/burp/CustomPluginsTableModel.java:34-112]()

| Column index | Name | Type | Value |
|---|---|---|---|
| 0 | Status | `String` | `"Enabled"` or `"Disabled"` via `isOn()` |
| 1 | Plugin name | `String` | `getCustomPluginName()` |
| 2 | Plugin type | `String` | `convertPluginType(getType())` — e.g. `"JButton"` |
| 3 | Frida export name | `String` | `getCustomPluginExportedFunctionName()` |
| 4 | Enable/Disable | `JButton` | Label toggles between `"ENABLE"` and `"DISABLE"` |
| 5 | Debug | `JButton` or `null` | `null` when `type == JBUTTON`; `"OPEN DEBUG WINDOW"` otherwise |
| 6 | Edit | `JButton` | `"EDIT"` |
| 7 | Remove | `JButton` | `"REMOVE"` |

The `Debug` column returns `null` for `JBUTTON` plugins ([src/main/java/burp/CustomPluginsTableModel.java:59-63]()), consistent with `CustomPlugin.enableDebugToExternalFrame()` which explicitly rejects debug windows for this type ([src/main/java/burp/CustomPlugin.java:315-349]()).

Column classes for indices 0–3 are `String.class`; indices 4–7 are `JButton.class` ([src/main/java/burp/CustomPluginsTableModel.java:115-119]()).

**Table model class relationships:**

```mermaid
classDiagram
    class CustomPluginsTableModel {
        +List~CustomPlugin~ customPlugins
        +getColumnCount() int
        +getRowCount() int
        +getValueAt(row, col) Object
        +getColumnName(col) String
        +getColumnClass(col) Class
        +convertPluginType(type) String
    }
    class AbstractTableModel {
        <<abstract>>
    }
    class CustomPlugin {
        <<abstract>>
        +isOn() boolean
        +getCustomPluginName() String
        +getType() CustomPluginType
        +getCustomPluginExportedFunctionName() String
    }
    class BridaButtonPlugin {
        -JPanel buttonPanel
        -DefaultHook hookOrFunction
        +enable()
        +disable()
        +exportPlugin() String
    }
    AbstractTableModel <|-- CustomPluginsTableModel
    CustomPluginsTableModel "1" o-- "many" CustomPlugin
    CustomPlugin <|-- BridaButtonPlugin
```

Sources: [src/main/java/burp/CustomPluginsTableModel.java:9-122](), [src/main/java/burp/CustomPlugin.java:315-349]()

---

## End-to-End Flow

**Diagram: button click to Frida call**

```mermaid
sequenceDiagram
    participant U as "User (Burp UI)"
    participant BP as "BridaButtonPlugin"
    participant DH as "DefaultHook"
    participant ME as "BurpExtender"
    participant PP as "PyroProxy (Pyro4)"
    participant FR as "Frida Agent"

    U->>ME: "clicks JButton in hooks panel"
    ME->>DH: "reads isInterceptorHook, popupParameters, parameters"
    alt "popupParameters == true"
        ME->>U: "JOptionPane.showInputDialog"
        U-->>ME: "user input string"
    end
    ME->>PP: "callexportfunction(exportName, params[])"
    PP->>FR: "rpc.exports[exportName](params)"
    FR-->>PP: "return value (String)"
    PP-->>ME: "ret (String)"
    ME->>BP: "decodeCustomPluginOutput + encodeCustomPluginValue"
    ME->>ME: "print to Brida console (BRIDA output mode)"
```

Sources: [src/main/java/burp/BridaButtonPlugin.java:66-70](), [src/main/java/burp/CustomPlugin.java:263-301]()

---

