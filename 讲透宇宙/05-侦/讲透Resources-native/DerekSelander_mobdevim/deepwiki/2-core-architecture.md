<!-- source: DeepWiki mcp.deepwiki.com · repo DerekSelander/mobdevim · page 2 Core Architecture · fetched 2026-11-16 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mobdevim/main.m](mobdevim/main.m)
- [mobdevim/misc/helpers.h](mobdevim/misc/helpers.h)

</details>



## Purpose and Scope
This page outlines the core architectural execution flow of `mobdevim`, tracking how a command transforms from raw command-line arguments (`argv`) into specific device management actions. It covers option parsing, target device discovery and selection, session establishment, and action dispatch. 

This is a parent overview page. Detailed implementation mechanics for each subsystem are documented in their respective child pages:
- [CLI Entrypoint and Action Dispatch](#2.1)
- [Device Discovery, Pairing and Sessions](#2.2)
- [Shared Helpers and Output Formatting](#2.3)
- [MobileDevice Private API Bindings](#2.4)

```
Title: "Command Execution Flow to Device Action"
flowchart TD
    subgraph "Natural Language Space"
        A["User Terminal Input"] --> B["Command Line Options"]
        B --> C["Target iOS Device"]
        C --> D["Action Execution"]
    end
    subgraph "Code Entity Space"
        E["main() / getopt_long"] --> F["option_params global_options"]
        F --> G["checkIfMultipleDevicesAndQueryIfNeeded() / AMDCreateDeviceList()"]
        G --> H["connect_and_handle_device() / AMDeviceStartSession()"]
        H --> I["actionFunc(AMDeviceRef device, id getopt_options)"]
    end
    A -.-> E
    B -.-> F
    C -.-> G
    D -.-> I
```
*Sources: [mobdevim/main.m:48-53](), [mobdevim/main.m:95-141](), [mobdevim/main.m:148-196]() *

---

## 2.1. CLI Entrypoint and Action Dispatch

The command-line execution begins in `main.m`, where command line arguments are processed using standard `getopt_long` parsing [mobdevim/main.m:48-51](). Parsed flags populate global configuration structures, and a function pointer (`actionFunc`) is assigned based on the requested verb or command (e.g., application listing, proxy setup, or log streaming). 

Additionally, constructor functions (`__attribute__((constructor))`) and explicit exit handlers (`exit_handler`) manage environment initialization and teardown tasks, such as gracefully disconnecting active device sessions and cleaning up notification subscriptions when the tool terminates [mobdevim/main.m:199-212]().

For details, see [CLI Entrypoint and Action Dispatch](#2.1).

*Sources: [mobdevim/main.m:48-212]()*

---

## 2.2. Device Discovery, Pairing and Sessions

Once arguments are parsed, `mobdevim` queries connected iOS hardware using `AMDCreateDeviceList()` [mobdevim/main.m:149](). Device selection logic handles cases with single or multiple connected units, prioritizing interfaces (USB over Wi-Fi) and matching partial UDIDs specified via command-line options [mobdevim/main.m:148-196]().

When a target is selected, `connect_and_handle_device()` establishes communication [mobdevim/main.m:95-141](). This lifecycle includes establishing a connection (`AMDeviceConnect`), verifying pairing state (`AMDeviceIsPaired`), validating the pairing relationship against the host (`AMDeviceValidatePairing`), starting an active communication session (`AMDeviceStartSession`), and finally executing the dispatched action callback [mobdevim/main.m:99-138]().

```
Title: "Device Connection and Session Lifecycle"
flowchart TD
    A["AMDCreateDeviceList"] --> B["AMDeviceConnect"]
    B --> C{"AMDeviceIsPaired"}
    C -- "No" --> D["AMDevicePairWithCallback"]
    C -- "Yes" --> E["AMDeviceValidatePairing"]
    D --> E
    E --> F["AMDeviceStartSession"]
    F --> G["actionFunc Execution"]
    G --> H["AMDeviceStopSession / Disconnect"]
```
*Sources: [mobdevim/main.m:95-141](), [mobdevim/main.m:148-196]() *

For details, see [Device Discovery, Pairing and Sessions](#2.2).

*Sources: [mobdevim/main.m:95-196]()*

---

## 2.3. Shared Helpers and Output Formatting

To maintain consistency across diverse utility commands, `mobdevim` centralizes common operations into helper modules (`helpers.h` and `helpers.m`). Global configuration state is encapsulated within the `option_params` struct (`global_options`), tracking parameters such as verbosity, quiet execution flags, target bundle identifiers, and partial UDIDs [mobdevim/misc/helpers.h:111-137]().

Output formatting handles both human-readable text and machine-parsable property lists (`plist`), supported by categories like `NSArray+Output`. Diagnostic utilities (`dprint`, `dsdebug`, `derror`) respect environment overrides like `DSCOLOR` and `DSDEBUG`. Furthermore, service initialization macros (`AMDStartService`, `AMDStartService_NOUNLOCK`) encapsulate secure service handshakes with lockdown daemons while handling error logging automatically [mobdevim/misc/helpers.h:59-86]().

For details, see [Shared Helpers and Output Formatting](#2.3).

*Sources: [mobdevim/misc/helpers.h:59-139]()*

---

## 2.4. MobileDevice Private API Bindings

Because Apple's `MobileDevice` framework is private, `mobdevim` relies on an extensive header-based declaration layer (`ExternalDeclarations.h`). This file defines opaque client references (`AMDeviceRef`), service connection structures (`am_device_service_connection`), AFC (Apple File Conduit) file-system references, and MobileDevice service error codes.

Low-level error handling macros (such as `HANDLE_ERR_RET`) map framework-level return values to standard execution statuses, insulating individual command modules from boilerplate interface verification code and providing direct access to private daemon APIs.

For details, see [MobileDevice Private API Bindings](#2.4).

*Sources: [mobdevim/ExternalDeclarations.h](), [mobdevim/misc/helpers.h:59-87]()*

---

