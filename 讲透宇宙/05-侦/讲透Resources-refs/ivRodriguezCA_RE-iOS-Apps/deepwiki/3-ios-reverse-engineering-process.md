<!-- source: DeepWiki mcp.deepwiki.com · repo ivRodriguezCA/RE-iOS-Apps · page 3 iOS Reverse Engineering Process · fetched 2026-11-16 -->

# iOS Reverse Engineering Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Module-2/README.md](Module-2/README.md)
- [Module-3/README.md](Module-3/README.md)
- [Module-4/README.md](Module-4/README.md)
- [Module-5/README.md](Module-5/README.md)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the iOS application reverse engineering workflow. It covers the end-to-end process from decrypting iOS applications to analyzing and modifying their behavior through binary patching. This guide serves as a technical reference for security researchers, developers, and penetration testers who need to understand iOS application internals.

For environment setup and prerequisites, see [Getting Started](#2) and [Prerequisites](#2.1). For specific vulnerability exploitation techniques, see [Dynamic Analysis and Exploitation](#3.3).

## Reverse Engineering Process Overview

The iOS reverse engineering process follows a systematic approach that progresses through four main phases: decryption, static analysis, dynamic analysis, and binary patching.

```mermaid
flowchart TD
    A["Encrypted iOS Application"] --> B["Decryption Phase"]
    B --> C["Static Analysis Phase"]
    C --> D["Dynamic Analysis Phase"]
    D --> E["Binary Patching Phase"]
    
    subgraph "Decryption Phase"
        B1["Select Decryption Tool\nbased on iOS Version"]
        B2["Execute Decryption\n(Clutch/bfinject/frida-ios-dump/Bagbak)"]
        B3["Obtain Decrypted IPA"]
        B1 --> B2 --> B3
    end
    
    subgraph "Static Analysis Phase"
        C1["Extract IPA Contents"]
        C2["Analyze Configuration Files\n(Info.plist, JSONs)"]
        C3["Review 3rd Party Frameworks"]
        C4["Dump Classes\n(class-dump-z)"]
        C5["Disassemble Binary\n(Hopper/Ghidra)"]
        C1 --> C2
        C1 --> C3
        C1 --> C4
        C1 --> C5
    end
    
    subgraph "Dynamic Analysis Phase"
        D1["URL Scheme Testing"]
        D2["WebView/JavaScript Injection"]
        D3["Network Traffic Analysis"]
        D4["Runtime Manipulation\n(Cycript/Frida)"]
        D1 & D2 & D3 & D4 --> D5["Vulnerability Identification"]
    end
    
    subgraph "Binary Patching Phase"
        E1["Identify Target Functions"]
        E2["Modify Assembly Instructions"]
        E3["Generate Patched Binary"]
        E4["Repackage and Install App"]
        E1 --> E2 --> E3 --> E4
    end
    
    B --> B1
    C --> C1
    D --> D1 & D2 & D3 & D4
    E --> E1
```

Sources: [Module-2/README.md](), [Module-3/README.md](), [Module-4/README.md](), [Module-5/README.md]()

## Decryption Phase

### iOS Application Encryption

All applications downloaded from the Apple App Store are encrypted using Apple's FairPlay DRM technology. Before any analysis can be performed, the application must be decrypted. This is possible because iOS must decrypt the application in memory to execute it.

### Decryption Tools and Techniques

The decryption technique varies depending on the iOS version of the target device:

| iOS Version | Recommended Tool | Key Characteristics |
|-------------|------------------|---------------------|
| iOS 8-13    | Bagbak           | Supports app extensions, uses Frida, node.js dependent |
| iOS < 11.0  | Clutch           | Dumps decrypted app to `/private/var/mobile/Documents/Dumped` |
| iOS 11.x    | bfinject         | Requires app to be running in foreground, uses LiberiOS or Electra jailbreak |
| iOS 12.x    | frida-ios-dump   | Python-based, integrates with Frida |

The decryption process involves:
1. Obtaining a jailbroken device
2. Installing the target application from the App Store
3. Using the appropriate decryption tool to extract the decrypted binary
4. Transferring the decrypted IPA to the analysis machine

Sources: [Module-2/README.md:9-112]()

## Static Analysis Phase

Static analysis examines the application without execution, focusing on its files, code, and structure.

### Application Structure Analysis

```mermaid
graph TD
    IPA["Decrypted IPA File"] --> Extraction["Extract IPA Contents"]
    Extraction --> AppBundle["Application Bundle (.app)"]
    
    AppBundle --> Binary["Main Application Binary"]
    AppBundle --> InfoPlist["Info.plist"]
    AppBundle --> Frameworks["Frameworks/ Directory"]
    AppBundle --> Resources["Resources/ Directory"]
    
    Binary --> Disassembly["Disassemble Binary"]
    Binary --> ClassDump["Dump Classes"]
    
    InfoPlist --> URLSchemes["URL Schemes"]
    InfoPlist --> Permissions["App Permissions"]
    InfoPlist --> ATSSettings["ATS Settings"]
    InfoPlist --> CustomKeys["Custom Keys"]
    
    Frameworks --> FrameworkVersions["Framework Versions"]
    Frameworks --> VulnerableFrameworks["Potentially Vulnerable Frameworks"]
    
    Resources --> ConfigFiles["Configuration Files"]
    Resources --> DatabaseFiles["Database Files"]
    Resources --> Certificates["Certificates"]
    Resources --> UIFiles["UI Files (Storyboards, XIBs)"]
```

Sources: [Module-3/README.md:9-22]()

### Configuration and Embedded Files Analysis

Key files to examine include:
- `Info.plist`: Contains application configuration, URL schemes, permission usage, and transport security settings
- JSON configuration files: May contain API endpoints, credentials, or hardcoded settings
- CoreData models: Can be decompiled with `momdec` to understand data structures
- SQLite databases: May contain sensitive information or insight into application functionality

Example targets to look for:
- Hardcoded credentials or API keys
- Insecure transport security settings (`NSAppTransportSecurity`)
- Custom URL schemes (`CFBundleURLTypes`)
- Debug or test functionality flags

Sources: [Module-3/README.md:23-27]()

### Third-Party Framework Analysis

Analyzing the frameworks bundled with the application is crucial for identifying potential vulnerabilities. These frameworks are located in the `Frameworks/` directory.

Critical aspects to check:
- Framework versions (found in their respective `Info.plist` files)
- Known vulnerabilities in specific versions
- Insecure implementations or configurations
- In the example application, AFNetworking 2.5.1 was identified as vulnerable to SSL validation issues

Sources: [Module-3/README.md:29-34](), [Module-4/README.md:149-150]()

### Class Dumping Techniques

Class dumping extracts the Objective-C class interfaces, providing insights into the application's structure and functionality:

1. The primary tool for this is `class-dump-z`, which extracts class interfaces, methods, and property definitions:
   ```
   class-dump-z AppBinary > dump.txt
   ```

2. Analyzing the dumped classes reveals:
   - Application features through descriptive method names
   - Security-related methods (encryption, authentication)
   - Potential entry points for exploitation
   - Internal APIs and data structures

Sources: [Module-3/README.md:35-43]()

### Binary Disassembly and Decompilation

Two main tools are used for disassembling and decompiling iOS binaries:

| Tool | Type | Strengths |
|------|------|-----------|
| Hopper | Commercial (trial available) | Good decompilation to pseudo-code, interactive interface, supports binary patching |
| Ghidra | Free, open-source | Comprehensive analysis features, supports multiple architectures, extensible |

Key analysis targets:
- Security-critical functions (authentication, encryption)
- Client-side validation logic
- Jailbreak detection mechanisms
- Interesting strings like "secret", "private", "test", or "debug"
- Feature flags and licensing checks

Examples of valuable findings include client-side checks like the `isProVersion` flag that controls premium features, which was discovered in the sample application.

Sources: [Module-3/README.md:45-136]()

## Dynamic Analysis Phase

Dynamic analysis involves examining the application during runtime to understand its behavior and identify security vulnerabilities.

### iOS Reverse Engineering Tools Ecosystem

```mermaid
graph TB
    subgraph "Dynamic Analysis Tools"
        Cycript["Cycript\nRuntime Manipulation"]
        Frida["Frida\nInstrumentation Framework"]
        BetterCap["BetterCap\nNetwork Analysis"]
        iTunnel["iTunnel\nSSH over USB"]
    end
    
    subgraph "Target Areas"
        URLScheme["URL Scheme Handling"]
        WebView["WebView Implementation"]
        NetworkSecurity["TLS/SSL Validation"]
        JailbreakDetection["Jailbreak Detection"]
        ClientValidation["Client-side Validation"]
        DataStorage["Local Data Storage"]
    end
    
    Cycript --> JailbreakDetection
    Cycript --> ClientValidation
    
    Frida --> JailbreakDetection
    Frida --> ClientValidation
    Frida --> DataStorage
    
    BetterCap --> NetworkSecurity
    
    iTunnel --> Cycript
    iTunnel --> Frida
```

Sources: [Module-4/README.md:228-476]()

### URL Scheme Testing

URL scheme testing exploits custom URL handlers implemented by the application:

1. Identify custom URL schemes in `Info.plist` (under `CFBundleURLTypes`)
2. Analyze URL handling logic in the application binary
3. Craft malicious URLs to test:
   - Parameter injection
   - Path traversal
   - Cross-site scripting via WebView rendering
   - Open redirects

In the example application, a vulnerability was found where the application accepted arbitrary HTML in a URL parameter and rendered it in a WebView without sanitization:
```
coinza://news/<html-content>
```

Sources: [Module-4/README.md:33-70]()

### WebView and JavaScript Injection

WebView implementations often introduce security vulnerabilities:

1. Identify WebViews that render remote or user-controlled content
2. Test for JavaScript execution capabilities
3. Check for file access permissions (`allowFileAccessFromFileURLs`)
4. Exploit JavaScript bridges that expose native functionality

In the example application, a WebView vulnerability allowed accessing local files and sending them to a remote server:

```javascript
// Example of malicious JavaScript that could extract database files
var xmlhttp = new XMLHttpRequest();
documentsPath = document.URL.split('/').slice(0, -1).join('/');
filePath = documentsPath + '/' + 'sqlcipher.db';
xmlhttp.open('GET', filePath, true);
xmlhttp.send();
```

Sources: [Module-4/README.md:71-146]()

### Network Traffic Analysis

Network traffic analysis identifies insecure data transmission:

1. Configure a proxy like BetterCap to intercept network traffic
2. Set up a Man-in-the-Middle attack to intercept TLS/SSL traffic
3. Analyze request/response patterns and data formats
4. Identify insecure implementations of certificate validation

The sample application used AFNetworking 2.5.1, which had a vulnerability that accepted invalid SSL certificates, allowing MitM attacks.

Sources: [Module-4/README.md:149-225]()

### Runtime Manipulation

Runtime manipulation tools allow modifying application behavior during execution:

| Tool | Capabilities | Use Cases |
|------|--------------|-----------|
| Cycript | Interactive Objective-C bridge | Modifying UI elements, bypassing jailbreak detection, inspecting objects |
| Frida | Dynamic instrumentation framework | Function hooking, method swizzling, property modification |

Common techniques include:
- Bypassing jailbreak detection by overriding detection methods
- Modifying property values to enable premium features
- Intercepting security-critical function calls
- Accessing restricted application functionality

Example of Frida script to bypass jailbreak detection:
```javascript
function bypassJailbreakDetection() {
    try {
        var hook = ObjC.classes.Utils['+ isJailbroken'];
        Interceptor.attach(hook.implementation, {
            onLeave: function(oldValue) {
                _newValue = ptr("0x0");
                oldValue.replace(_newValue);
            }
        });
    } catch(err) {
        console.log("[-] Error: " + err.message);
    }
}
```

Sources: [Module-4/README.md:227-476]()

## Binary Patching Phase

Binary patching is the process of modifying the application's machine code to permanently alter its behavior.

### Binary Patching Workflow

```mermaid
flowchart LR
    A["Identify Target Function"] --> B["Analyze Assembly Code"]
    B --> C["Identify Critical Instructions"]
    C --> D["Replace Instructions"]
    D --> E["Generate New Binary"]
    E --> F["Repackage Application"]
    F --> G["Install on Device"]
```

Sources: [Module-5/README.md:1-50]()

### Identifying Target Functions

Functions to target for binary patching include:
- Jailbreak detection methods
- License validation
- Feature flags
- Authentication bypass

These are typically identified during the static and dynamic analysis phases.

### Modifying Assembly Instructions

The process involves:
1. Loading the binary in a disassembler like Hopper
2. Locating the target function
3. Identifying critical instructions that control the behavior
4. Replacing those instructions with modified ones

Example: Bypassing jailbreak detection in the sample application:
1. The `isJailbroken` method was identified as the jailbreak detection function
2. The return value was determined by an `orr` instruction:
   ```assembly
   orr w20, wzr, #0x1
   ```
3. This was replaced with:
   ```assembly
   movz w20, #0x0
   ```
4. This modification forced the function to always return `false`, disabling jailbreak detection

Sources: [Module-5/README.md:15-39]()

### Generating and Deploying the Patched Binary

After modifying the binary:
1. Generate a new executable (in Hopper: File > Produce New Executable)
2. Replace the original binary in the application bundle
3. Repackage the application into an IPA:
   ```bash
   zip -qry Modified.ipa Payload
   ```
4. Install the modified application using a tool like Cydia Impactor
5. Test the modified application to verify the changes

Sources: [Module-5/README.md:40-50]()

## Advantages and Limitations of Each Approach

| Phase | Advantages | Limitations |
|-------|------------|-------------|
| Static Analysis | No device needed, comprehensive view of code and resources | Cannot observe runtime behavior, decompilation not always accurate |
| Dynamic Analysis | Real-time behavior observation, interactive testing | Requires device setup, changes not permanent, initialization code executes before hooks |
| Binary Patching | Permanent modifications, no need for runtime hooks | Requires ARM assembly knowledge, more complex, difficult to update with app changes |

## Conclusion

The iOS reverse engineering process provides a systematic approach to understanding and modifying iOS applications. Starting with decryption, progressing through static and dynamic analysis, and culminating in binary patching, this workflow enables security researchers to thoroughly examine iOS applications for vulnerabilities and insecure implementations.

Key insights from the process include:
- Each phase offers unique insights into the application's security posture
- The combined approach provides a comprehensive security assessment
- Findings from one phase often inform the testing in subsequent phases
- The most critical vulnerabilities often result from client-side validation, insecure data storage, or outdated dependencies

For security researchers and developers, understanding this process highlights the importance of implementing proper security controls in iOS applications and the need for regular security testing.

Sources: [Module-3/README.md:140-143](), [Module-4/README.md:483-486](), [Module-5/README.md:51-54]()

---

