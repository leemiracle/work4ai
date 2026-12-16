<!-- source: DeepWiki mcp.deepwiki.com · repo m0bilesecurity/RMS-Runtime-Mobile-Security · page 4 Custom Scripts · fetched 2026-11-16 -->

# Custom Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DEMO/Android/DEMO_7_Custom_Script.gif](DEMO/Android/DEMO_7_Custom_Script.gif)
- [DEMO/iOS/DEMO_7_Custom_Script.gif](DEMO/iOS/DEMO_7_Custom_Script.gif)
- [rms.js](rms.js)
- [views/templates/load_frida_script.html](views/templates/load_frida_script.html)

</details>



Custom Scripts is a core feature in Runtime Mobile Security (RMS) that allows users to dynamically inject and execute custom Frida scripts on target applications. This system enables security researchers to extend RMS's built-in capabilities with specialized analysis tools, such as advanced SSL pinning bypasses, root detection evasion, and memory dumpers.

This page provides a high-level overview of the custom script infrastructure. For detailed documentation on platform-specific scripts, see [Android Custom Scripts](#4.1) and [iOS Custom Scripts](#4.2). To learn how to develop your own extensions, see [Creating Custom Scripts](#4.3).

## System Architecture

The Custom Scripts system bridges the Node.js backend with the Frida instrumentation engine. Scripts are stored locally and loaded into the web interface for editing and execution.

### Logic Flow: Web to Device
The following diagram illustrates how a script moves from the local file system to the target process.

```mermaid
graph LR
    subgraph "RMS Server (Node.js)"
        FS["custom_scripts/ directory"] -- "fs.readdirSync" --> Route["/load_frida_script (GET)"]
        Route -- "Render" --> UI["load_frida_script.html"]
        UI -- "POST script content" --> Exec["/load_frida_script (POST)"]
    end

    subgraph "Mobile Device"
        Exec -- "api.loadcustomfridascript" --> Agent["compiled_RMS_core.js"]
        Agent -- "Frida.evaluate" --> Target["Target App Process"]
    end

    style FS stroke-dasharray: 5 5
    style Target stroke-width:4px
```
**Custom Script Injection Pipeline**

Sources: [rms.js:23-23](), [rms.js:1010-1035](), [views/templates/load_frida_script.html:29-56]()

## Directory Structure and Discovery

RMS automatically discovers scripts placed in the `custom_scripts/` directory. This path is defined globally in the server as `CUSTOM_SCRIPTS_PATH`.

*   **Path:** `custom_scripts/` [rms.js:23-23]()
*   **Discovery:** The server reads this directory to populate the sidebar in the "Load Script" view [rms.js:1014-1020]().
*   **Format:** Scripts must be standard JavaScript (`.js`) files [views/templates/load_frida_script.html:54-54]().

### Code Entity Mapping
This diagram maps the natural language concepts to the specific code variables and routes used in the implementation.

```mermaid
classDiagram
    class RMSServer {
        +CUSTOM_SCRIPTS_PATH
        +load_frida_script(req, res)
    }
    class WebUI {
        +textarea#hooktable
        +form[action='/load_frida_script']
    }
    class FridaRPC {
        +loadcustomfridascript(script)
    }

    RMSServer --|> WebUI : Renders list of .js files
    WebUI --|> RMSServer : Submits script via POST
    RMSServer --|> FridaRPC : Calls RPC export
```
**Mapping UI Components to Server Logic**

Sources: [rms.js:23-23](), [rms.js:1010-1035](), [views/templates/load_frida_script.html:30-32]()

## Loading and Execution

The primary interface for managing these scripts is the `/load_frida_script` route.

1.  **Selection:** Users select a script from the `custom_scripts` folder displayed in the web UI [views/templates/load_frida_script.html:46-51]().
2.  **Editing:** The script content is loaded into a CodeMirror editor (identified as `#hooktable`) for on-the-fly modifications [views/templates/load_frida_script.html:74-79]().
3.  **Deployment:** Clicking "Run Custom Frida Script" triggers a POST request to the server [views/templates/load_frida_script.html:32-32]().
4.  **Execution:** The server invokes the `loadcustomfridascript` RPC method on the Frida agent to inject the code into the target application's memory [rms.js:1052-1052]().

## Script Capabilities by Platform

RMS categorizes custom scripts into Android and iOS directories to handle platform-specific APIs (Java vs. ObjC).

### Android Capabilities
Android scripts typically leverage the `Java` object to interact with the ART runtime. Key capabilities include:
*   **Bypasses:** SSL Pinning (OkHttp, TrustManager), Root Detection, and Debugger Detection.
*   **Extraction:** DEX dumping, memory unpacking, and KeyStore credential interception.
*   **Analysis:** Native library export enumeration and JNI hooking.
*   For details, see [Android Custom Scripts](#4.1).

### iOS Capabilities
iOS scripts utilize the `ObjC` and `Interceptor` APIs. Key capabilities include:
*   **Privacy:** Bypassing Jailbreak detection, Touch ID, and Keychain access constraints.
*   **Data Mining:** Dumping `NSUserDefaults`, cookies, and the UI hierarchy.
*   **Traffic:** SSL Pinning bypasses for `libboringssl`.
*   For details, see [iOS Custom Scripts](#4.2).

## Extension Points

The system is designed to be extensible. Developers can create new scripts using the following patterns:
*   **Templates:** Using placeholders like `{className}` and `{classMethod}` which the RMS engine can dynamically populate [rms.js:140-141]().
*   **Messaging:** Using the `send()` function to pipe data back to the RMS Global Console [rms.js:157-157]().
*   **RPC Exports:** Adding new functions to the `rpc.exports` block in the agent to create permanent new features.
*   For details, see [Creating Custom Scripts](#4.3).

Sources: [rms.js:138-162](), [rms.js:1010-1060](), [views/templates/load_frida_script.html:1-95]()

---

