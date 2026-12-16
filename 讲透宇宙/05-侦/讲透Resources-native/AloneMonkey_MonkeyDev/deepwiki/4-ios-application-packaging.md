<!-- source: DeepWiki mcp.deepwiki.com · repo AloneMonkey/MonkeyDev · page 4 iOS Application Packaging · fetched 2026-11-16 -->

# iOS Application Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MFrameworks/libsubstitute.dylib](MFrameworks/libsubstitute.dylib)
- [MFrameworks/substrate.h](MFrameworks/substrate.h)
- [Tools/mpack.sh](Tools/mpack.sh)
- [Tools/pack.sh](Tools/pack.sh)

</details>



This document explains how MonkeyDev handles the packaging and modification of iOS applications. The packaging system is a core component of MonkeyDev that handles inserting dynamic libraries, modifying application metadata, and managing the code signing process. For information about Dylib injection specifically, see [Dylib Injection](#4.2), and for details on the code signing process, see [Code Signing](#4.3).

## Overview of the Packaging Process

MonkeyDev's iOS application packaging system enables developers to modify iOS applications without requiring a jailbroken device. The system takes an existing application (either as an `.app` directory or `.ipa` file) and transforms it by injecting custom code and making necessary modifications to enable the app to run with the injected components.

```mermaid
flowchart TD
    A["Input App (.ipa/.app)"] --> B["pack.sh"]
    B --> C{"Insert dylibs?"}
    C -->|"Yes"| D["Insert libsubstrate.dylib"]
    C -->|"Yes"| E["Insert Custom Dylib"]
    C -->|"Yes"| F["Insert Debug Tools"]
    C -->|"No"| G["Skip Injection"]
    D --> H["Update Info.plist"]
    E --> H
    F --> H
    G --> H
    H --> I["Process Resources"]
    I --> J["Code Signing"]
    J --> K["Modified iOS App"]
    
    B <--> L["monkeyparser utility"]
```

Sources: [Tools/pack.sh:1-232]()

## The pack.sh Script

The `pack.sh` script is the central component of the iOS application packaging system. It orchestrates the entire process of modifying an iOS application, from preparing the target app to injecting libraries and handling code signing.

### Key Components and Variables

The script uses several important paths and variables:

| Variable | Purpose |
|----------|---------|
| `MONKEYDEV_PATH` | Path to the MonkeyDev installation |
| `TEMP_PATH` | Temporary directory for processing |
| `MONKEYPARSER` | Path to the monkeyparser utility |
| `BUILD_APP_PATH` | Path to the output application |
| `DEMOTARGET_APP_PATH` | Path to the default demo app |
| `FRAMEWORKS_TO_INJECT_PATH` | Path to frameworks for injection |
| `TARGET_APP_PUT_PATH` | Directory where target app is placed |

Sources: [Tools/pack.sh:1-22]()

### Configuration Options

The script supports several configuration options that control its behavior:

| Option | Default | Purpose |
|--------|---------|---------|
| `MONKEYDEV_INSERT_DYLIB` | YES | Controls whether to insert dynamic libraries |
| `MONKEYDEV_TARGET_APP` | Optional | Specifies the target application |
| `MONKEYDEV_ADD_SUBSTRATE` | YES | Controls whether to add substrate library |
| `MONKEYDEV_DEFAULT_BUNDLEID` | NO | Controls whether to use default bundle ID |

Sources: [Tools/pack.sh:24-28]()

## Target App Handling

The packaging system supports several methods for obtaining the target application:

1. Using an `.app` directory provided in the project
2. Using an `.ipa` file provided in the project
3. Pulling a decrypted application from a jailbroken device using the dump.py script
4. Using a built-in demo application if no target is provided

```mermaid
flowchart TD
    A["Start"] --> B{"App exists in\nproject directory?"}
    B -->|"Yes (.app)"| C["Use .app file"]
    B -->|"Yes (.ipa)"| D["Extract .ipa file"]
    B -->|"No"| E{"MONKEYDEV_TARGET_APP\nspecified?"}
    E -->|"Yes"| F["Pull from jailbreak\ndevice using dump.py"]
    E -->|"No"| G["Use demo app"]
    C --> H["Proceed with packaging"]
    D --> H
    F --> H
    G --> H
```

Sources: [Tools/pack.sh:80-123]()

## Dynamic Library Injection

If `MONKEYDEV_INSERT_DYLIB` is set to "YES", the packaging system will inject the following components into the application:

1. The custom dylib built for the project (`lib<TARGET_NAME>Dylib.dylib`)
2. Supporting frameworks from the MonkeyDev frameworks directory
3. Optionally, the substrate library for function hooking (if `MONKEYDEV_ADD_SUBSTRATE` is "YES")
4. Debug tools like RevealServer and Cycript (removed in release builds)

The dynamic libraries are injected into the application's Frameworks directory and loaded at runtime through modifications to the application's binary.

```mermaid
flowchart TD
    A["pack.sh"] --> B{"MONKEYDEV_INSERT_DYLIB\n== YES?"}
    B -->|"No"| C["Skip injection"]
    B -->|"Yes"| D["Create Frameworks directory\nif needed"]
    D --> E["Copy custom dylib"]
    E --> F["Copy supporting frameworks"]
    F --> G{"MONKEYDEV_ADD_SUBSTRATE\n== YES?"}
    G -->|"Yes"| H["Keep libsubstrate.dylib"]
    G -->|"No"| I["Remove libsubstrate.dylib"]
    H --> J{"isRelease()?"}
    I --> J
    J -->|"Yes"| K["Remove debug tools\n(RevealServer, Cycript)"]
    J -->|"No"| L["Keep debug tools"]
    K --> M["Modify app binary to\nload custom dylib"]
    L --> M
    M --> N["End"]
```

Sources: [Tools/pack.sh:140-157](), [Tools/pack.sh:170-178]()

### Library Loading Mechanism

The script uses the `monkeyparser` utility to modify the application binary and insert the necessary load commands for the custom dylib:

```
"$MONKEYPARSER" install -c load -p "@executable_path/Frameworks/lib""${TARGET_NAME}""Dylib.dylib" -t "${BUILD_APP_PATH}/${APP_BINARY}"
```

It also removes code signing restrictions from the binary:

```
"$MONKEYPARSER" unrestrict -t "${BUILD_APP_PATH}/${APP_BINARY}"
```

Sources: [Tools/pack.sh:173-177]()

## Information Property List Modifications

The packaging system makes several modifications to the application's Info.plist file:

1. Updates the bundle identifier (unless `MONKEYDEV_DEFAULT_BUNDLEID` is set to "YES")
2. Updates the display name in localized InfoPlist.strings files
3. Modifies the CFBundleIconFiles array to include the project's icon

These modifications ensure that the modified application has the correct metadata and can be distinguished from the original application.

Sources: [Tools/pack.sh:180-205]()

## Resource Handling

The script processes resources in the project's Resources directory and adds them to the output application. It handles different resource types appropriately:

- Storyboard files (.storyboard) are compiled using `ibtool`
- Other resources are copied directly to the application directory

Additionally, if the project uses CocoaPods, the script sources the CocoaPods script files to handle frameworks and resources:

```bash
if [[ -f "${SRCROOT}/Pods/Target Support Files/Pods-""${TARGET_NAME}""Dylib/Pods-""${TARGET_NAME}""Dylib-frameworks.sh" ]]; then
    source "${SRCROOT}/Pods/Target Support Files/Pods-""${TARGET_NAME}""Dylib/Pods-""${TARGET_NAME}""Dylib-frameworks.sh"
fi
```

Sources: [Tools/pack.sh:158-169](), [Tools/pack.sh:207-222]()

## Code Signing

After all modifications are made to the application, the final step is code signing. This is handled by a separate invocation of the `pack.sh` script with the "codesign" argument:

```mermaid
flowchart TD
    A["pack.sh codesign"] --> B["monkeyparser codesign"]
    B --> C{"MONKEYDEV_INSERT_DYLIB\n== NO?"}
    C -->|"Yes"| D["Remove lib${TARGET_NAME}Dylib.dylib"]
    C -->|"No"| E["Keep dylib"]
    D --> F["End"]
    E --> F
```

The script uses the `monkeyparser` utility to sign the application with the specified code signing identity:

```bash
${MONKEYPARSER} codesign -i "${EXPANDED_CODE_SIGN_IDENTITY}" -t "${BUILD_APP_PATH}"
```

Sources: [Tools/pack.sh:225-232]()

## Integration with Substrate

MonkeyDev includes a compatibility layer for Cydia Substrate called `libsubstitute.dylib`. This library enables function hooking and method swizzling, which are essential for many app modifications.

The substrate.h header file provides macros and functions for hooking Objective-C methods and C functions:

```mermaid
classDiagram
    class MSHookFunction {
        +void MSHookFunction(void* symbol, void* replace, void** result)
        +void MSHookFunction(Type_* symbol, Type_* replace, Type_** result)
        +void MSHookFunction(Type_* symbol, Type_* replace)
        +void MSHookFunction(const char* name, Type_* replace, Type_** result)
    }
    
    class MSHookMessage {
        +void MSHookMessageEx(Class _class, SEL sel, IMP imp, IMP* result)
        +void MSHookMessage(Class _class, SEL sel, Type_* imp, Type_** result)
    }
    
    class MSGetImageByName {
        +MSImageRef MSGetImageByName(const char* file)
    }
    
    class MSFindSymbol {
        +void* MSFindSymbol(MSImageRef image, const char* name)
    }
```

When MonkeyDev injects a custom dylib into an application, it can use these functions to hook into the application's code and modify its behavior at runtime.

Sources: [MFrameworks/substrate.h:73-86]()

## macOS Application Packaging

In addition to iOS application packaging, MonkeyDev also includes a script for macOS application packaging called `mpack.sh`. This script follows a similar workflow but is adapted for macOS applications:

1. Locates the target application in the project directory
2. Restores symbols in the application binary
3. Removes code signatures
4. Inserts the custom dylib and substrate library
5. Launches the modified application

Sources: [Tools/mpack.sh:1-58]()

## Conclusion

The iOS Application Packaging system is a critical component of MonkeyDev that enables developers to modify iOS applications without requiring a jailbroken device. It handles all aspects of the modification process, from preparing the target application to injecting custom code and managing code signing.

Key features of the packaging system include:

1. Support for multiple input formats (.app, .ipa, or direct from device)
2. Dynamic library injection for custom code
3. Integration with debugging tools (Reveal, Cycript)
4. Resource handling and Info.plist modifications
5. Proper code signing to enable app execution

This system provides the foundation for many of MonkeyDev's capabilities, including app reverse engineering, runtime modification, and non-jailbreak tweak development.

---

