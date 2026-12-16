<!-- source: DeepWiki mcp.deepwiki.com · repo 0xdea/frida-scripts · page 3 iOS Snippets · fetched 2026-11-16 -->

# iOS Snippets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ios-snippets/raptor_frida_ios_stalker.js](ios-snippets/raptor_frida_ios_stalker.js)
- [ios-snippets/raptor_frida_ios_touchid.js](ios-snippets/raptor_frida_ios_touchid.js)

</details>



## Purpose and Scope

This page documents the collection of iOS-specific Frida scripts in the repository designed for specialized mobile application analysis tasks. These scripts complement the core iOS tracing functionality covered in [iOS Tracing](#2.1) by providing targeted capabilities for security bypasses, low-level analysis, and debugging utilities.

These snippets are designed to be compact, focused solutions for common challenges faced during iOS application security assessments and reverse engineering tasks.

Sources: [README.md:20-23]()

## Overview of iOS Snippets

The iOS snippets collection provides specialized instrumentation capabilities for various scenarios encountered during iOS application analysis. Each snippet focuses on a specific functionality, from bypassing security controls to enabling detailed function tracing.

```mermaid
graph TD
    subgraph "iOS Snippets Collection"
        TOUCHID["ios_touchid.js"]
        STALKER["ios_stalker.js"]
        LOWLEVEL["ios_lowlevel1/2.js"]
        DEBUG["ios_debug.js"]
        CALL["ios_call.js"]
        BYPASS["ios_bypass1/2.js"]
        AUTOINT["ios_autoIntercept.js"]
    end

    TOUCHID -->|"Implements"| AUTH["TouchID Authentication Bypass"]
    STALKER -->|"Provides"| PRECISE["Precise Function Call Tracing"]
    LOWLEVEL -->|"Monitors"| SYS["System & Low-level Operations"]
    DEBUG -->|"Offers"| DBGUTIL["Debugging Utilities"]
    CALL -->|"Enables"| INVOKE["Dynamic Method Invocation"]
    BYPASS -->|"Circumvents"| SEC["Security Mechanisms"]
    AUTOINT -->|"Automates"| HOOK["Method Interception"]
```

Sources: [README.md:23](), [ios-snippets/raptor_frida_ios_touchid.js](), [ios-snippets/raptor_frida_ios_stalker.js]()

## TouchID Bypass Script

The `raptor_frida_ios_touchid.js` script enables bypassing TouchID authentication in iOS applications by hooking the Local Authentication framework. This is particularly useful for security researchers who need to bypass biometric authentication during app assessments.

### Implementation Details

The script works by intercepting the standard TouchID authentication flow:

```mermaid
sequenceDiagram
    participant "iOS App" as App
    participant "LAContext" as LA
    participant "Frida Hook" as Hook

    App->>LA: "evaluatePolicy:localizedReason:reply:"
    LA->>Hook: "Intercepted by Frida"
    Hook->>Hook: "Modify reply callback"
    Hook->>App: "Return success (true)"
    Note over App: "User taps Cancel in TouchID prompt"
```

The script hooks the `evaluatePolicy:localizedReason:reply:` method in the `LAContext` class, which is the primary method iOS apps use to implement TouchID authentication. When this method is called, the script intercepts it and modifies the reply callback block to always return success (`true`), effectively bypassing the authentication check regardless of the actual TouchID verification result.

After executing the script, the user needs to tap "Cancel" in the TouchID popup that appears, but the app will still proceed as if authentication was successful.

Sources: [ios-snippets/raptor_frida_ios_touchid.js:20-46]()

## Function Stalking Script

The `raptor_frida_ios_stalker.js` script provides advanced function call tracing capabilities beyond what the standard tracing scripts offer. It uses Frida's Stalker API to follow the execution of functions at a granular level, allowing for detailed analysis of an application's execution flow.

### Architecture and Flow

The stalker script implements a sophisticated tracing mechanism that tracks function calls within a target function's execution:

```mermaid
flowchart TD
    START["stalk() Function"] --> RESOLVE["Determine API Type<br>(module or objc)"]
    RESOLVE --> MATCHES["Find Matching Functions"]
    MATCHES --> UNIQUE["Remove Duplicates"]
    UNIQUE --> STALKFUNC["Call stalkFunction()<br>for Each Target"]
    
    STALKFUNC --> INTERCEPT["Intercept Target Function"]
    INTERCEPT --> CHECK["Check if Already Stalking"]
    CHECK --> ACTIVATE["Activate Stalker<br>on Function Entry"]
    ACTIVATE --> EVENTS["Configure Event Tracking<br>(CALL instructions)"]
    EVENTS --> SUMMARY["Process Call Summary"]
    SUMMARY --> DEACTIVATE["Deactivate Stalker<br>on Function Exit"]
```

### Key Components

The script consists of three main functions:

1. `stalk(pattern)`: Takes a search pattern and finds matching functions to stalk
2. `uniqBy(array, key)`: Utility function to remove duplicates from the results
3. `stalkFunction(impl, name)`: The core function that implements the stalking logic

When activated, the script follows function execution and records all function calls made during that execution. The results are presented as a summary showing which functions were called and how many times.

The script uses a flag system to ensure that stalking is only active for one function at a time, preventing recursion issues.

Sources: [ios-snippets/raptor_frida_ios_stalker.js:19-123]()

## Usage Examples

The iOS snippets are designed to be used with Frida's command-line tools. Here are typical usage patterns for these scripts:

| Script | Usage Command | Notes |
|--------|---------------|-------|
| TouchID Bypass | `frida -U -f com.xxx.yyy -l raptor_frida_ios_touchid.js --no-pause` | Tap "Cancel" in TouchID popup after execution |
| Function Stalking | `frida -U -f com.xxx.yyy -l raptor_frida_ios_stalker.js --no-pause` | Requires modifying the script to target specific functions |

To use the TouchID bypass script effectively, you need to:
1. Identify the target application's bundle identifier
2. Run the script before triggering the TouchID prompt in the application
3. Tap "Cancel" when the TouchID prompt appears
4. Observe that the application proceeds as if authentication was successful

For the function stalking script, you need to:
1. Uncomment or modify the example patterns at the end of the script to specify functions to stalk
2. Launch the script against your target application
3. Trigger the functionality that would call your target functions
4. Review the call summary output showing all functions called during execution

Sources: [ios-snippets/raptor_frida_ios_touchid.js:15-17](), [ios-snippets/raptor_frida_ios_stalker.js:15-17]()

## Understanding the Snippet Structure

All iOS snippets in the repository follow a common structure and coding pattern:

```mermaid
flowchart TD
    HEADER["Script Header<br>Copyright & Purpose"]
    CHECK["ObjC.available Check"]
    IMPLEMENTATION["Script-specific Implementation"]
    ERROR["Error Handling"]
    
    HEADER --> CHECK
    CHECK -->|"ObjC Available"| IMPLEMENTATION
    CHECK -->|"ObjC Not Available"| ERROR
```

This structure ensures that:
1. Each script begins with clear attribution and purpose information
2. Scripts verify the Objective-C runtime is available before attempting to execute
3. Script-specific implementation uses consistent patterns for hooking and interception
4. Scripts provide appropriate error handling when requirements aren't met

The consistent structure makes it easier to understand and modify the snippets for specific use cases.

Sources: [ios-snippets/raptor_frida_ios_touchid.js:1-18](), [ios-snippets/raptor_frida_ios_touchid.js:44-46](), [ios-snippets/raptor_frida_ios_stalker.js:1-17](), [ios-snippets/raptor_frida_ios_stalker.js:121-123]()

## Relationship to Core Functionality

The iOS snippets complement the core tracing functionality provided by `raptor_frida_ios_trace.js` and `raptor_frida_ios_enum.js`. While the core scripts offer comprehensive tracing and enumeration capabilities, the snippets provide more targeted solutions for specific scenarios.

```mermaid
graph TB
    subgraph "Core iOS Functionality"
        TRACE["raptor_frida_ios_trace.js<br>Comprehensive Method Tracing"]
        ENUM["raptor_frida_ios_enum.js<br>Class & Method Enumeration"]
    end
    
    subgraph "iOS Snippets"
        TOUCHID["TouchID Bypass"]
        STALKER["Function Stalking"]
        OTHER["Other Specialized Scripts"]
    end
    
    TRACE -->|"Provides foundation for"| SNIPPETS["All Snippets"]
    ENUM -->|"Helps identify targets for"| SNIPPETS
    
    SNIPPETS --- TOUCHID
    SNIPPETS --- STALKER
    SNIPPETS --- OTHER
```

This layered approach allows users to:
1. Start with enumeration to identify classes and methods of interest
2. Use the core tracing functionality to understand general application behavior
3. Apply specialized snippets to address specific security controls or analysis needs

Sources: [README.md:20-23]()

## Conclusion

The iOS snippets in the frida-scripts repository provide valuable, specialized tools for iOS application analysis. From bypassing security controls to enabling detailed function tracing, these scripts help security researchers overcome common challenges encountered during iOS app assessments.

The modular design of these snippets allows them to be used independently or in combination with the core tracing functionality, providing a flexible and powerful toolkit for dynamic analysis of iOS applications.

For security bypasses specifically focused on jailbreak detection and other protection mechanisms, refer to [iOS Security Bypasses](#3.1).

---

