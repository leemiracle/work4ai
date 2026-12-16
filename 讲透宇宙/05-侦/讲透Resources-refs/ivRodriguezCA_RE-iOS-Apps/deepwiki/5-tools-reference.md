<!-- source: DeepWiki mcp.deepwiki.com · repo ivRodriguezCA/RE-iOS-Apps · page 5 Tools Reference · fetched 2026-11-16 -->

# Tools Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Module-1/README.md](Module-1/README.md)
- [Module-2/README.md](Module-2/README.md)
- [Module-3/README.md](Module-3/README.md)
- [Module-4/README.md](Module-4/README.md)

</details>



This document provides a comprehensive reference of the various tools used throughout the iOS reverse engineering process as taught in the RE-iOS-Apps course. It catalogs essential utilities for environment setup, application decryption, static analysis, dynamic analysis, and exploitation. For practical application of these tools in identifying specific vulnerabilities, see [Dynamic Analysis and Exploitation](#3.3).

## iOS Reverse Engineering Toolchain

The following diagram illustrates the categories of tools and their specific purposes within the iOS reverse engineering process:

```mermaid
graph TD
    subgraph "Environment Setup Tools"
        ES1["iTunnel"] --> ES11["SSH over USB Connection"]
        ES2["Cydia Impactor"] --> ES21["App Installation/Signing"]
    end

    subgraph "Decryption Tools"
        DT1["Clutch"] --> DT11["iOS < 11"]
        DT2["bfinject"] --> DT21["iOS 11.x"]
        DT3["frida-ios-dump"] --> DT31["iOS 12.x"]
        DT4["Bagbak"] --> DT41["iOS 8-13"]
    end

    subgraph "Static Analysis Tools"
        ST1["class-dump-z"] --> ST11["Objc Class Extraction"]
        ST2["Hopper"] --> ST21["Disassembly/Decompilation"]
        ST3["Ghidra"] --> ST31["Open Source Alternative"]
        ST4["momdec"] --> ST41["CoreData Model Analysis"]
    end

    subgraph "Dynamic Analysis Tools"
        DA1["Cycript"] --> DA11["Runtime Manipulation"]
        DA2["Frida"] --> DA21["Advanced Instrumentation"]
        DA3["Bettercap"] --> DA31["Network Attacks"]
    end

    subgraph "File Management Tools"
        FM1["iExplorer/iFunBox"] --> FM11["File System Access"]
    end
```

Sources: [Module-1/README.md:7-21]()

## iOS Reverse Engineering Process Flow

This flowchart demonstrates how different tools integrate into the complete iOS application reverse engineering workflow:

```mermaid
flowchart TD
    A["App Store iOS App"] --> B["Jailbroken iOS Device"]
    
    B --> C{"iOS Version"}
    C -->|"iOS < 11"| D1["Clutch"]
    C -->|"iOS 11.x"| D2["bfinject"]
    C -->|"iOS 12.x"| D3["frida-ios-dump"]
    C -->|"iOS 8-13"| D4["Bagbak"]
    
    D1 & D2 & D3 & D4 --> E["Decrypted IPA"]
    
    E --> F["Extract IPA Contents"]
    
    F --> G1["class-dump-z\nClass Structure Analysis"]
    F --> G2["Hopper/Ghidra\nDisassembly & Decompilation"]
    F --> G3["momdec\nCoreData Model Analysis"]
    
    G1 & G2 & G3 --> H["Static Analysis Findings"]
    
    B --> I1["Cycript\nRuntime Manipulation"]
    B --> I2["Frida\nScript Injection"]
    B --> I3["Bettercap\nMitM Attacks"]
    
    I1 & I2 & I3 --> J["Dynamic Analysis Findings"]
    
    H & J --> K["Security Vulnerability Identification"]
```

Sources: [Module-2/README.md:3-7](), [Module-3/README.md:3-5](), [Module-4/README.md:2-6]()

## Tool to Attack/Analysis Mapping

This diagram illustrates which tools are used for specific types of attacks or vulnerability analyses:

```mermaid
graph TD
    subgraph "Tools"
        T1["class-dump-z"]
        T2["Hopper/Ghidra"]
        T3["Cycript"]
        T4["Frida"]
        T5["Bettercap"]
    end
    
    subgraph "Attacks/Analyses"
        A1["Class/Method Enumeration"]
        A2["Hardcoded Secrets Detection"]
        A3["Jailbreak Detection Bypass"]
        A4["Runtime Manipulation"]
        A5["Man-in-the-Middle"]
        A6["SSL Pinning Bypass"]
        A7["URL Scheme Injection"]
        A8["XSS in WebViews"]
        A9["Client-side Authorization"]
    end
    
    T1 --> A1
    
    T2 --> A1
    T2 --> A2
    
    T3 --> A3
    T3 --> A4
    
    T4 --> A3
    T4 --> A4
    T4 --> A6
    T4 --> A9
    
    T5 --> A5
```

Sources: [Module-4/README.md:33-145](), [Module-4/README.md:227-343]()

## Environment Setup Tools

### iTunnel

iTunnel enables SSH connections over USB to iOS devices by forwarding SSH traffic through a USB connection.

#### Key Features:
- SSH over USB connection
- Traffic forwarding
- Works with all jailbroken iOS versions

#### Installation:
Download from [Google Code Archive](https://code.google.com/archive/p/iphonetunnel-usbmuxconnectbyport/downloads).

#### Basic Usage:
```bash
itnl --lport 2222 --iport 22
```
- `lport`: Local port on your computer
- `iport`: Target port on your iOS device (22 for SSH)

After running iTunnel, you can SSH into your device:
```bash
ssh -p 2222 root@localhost
```

Sources: [Module-1/README.md:9](), [Module-1/README.md:43-55]()

### Cydia Impactor

Cydia Impactor installs IPA files on iOS devices, signing the application with your Apple ID.

#### Key Features:
- Install IPA files on both jailbroken and non-jailbroken devices
- Automatic app signing
- Support for both free and paid developer accounts

#### Installation:
Download from [cydiaimpactor.com](http://www.cydiaimpactor.com/).

#### Basic Usage:
1. Connect your device to your computer
2. Open Cydia Impactor
3. Drag and drop the IPA file onto the Impactor window
4. Enter your Apple ID credentials
5. Wait for the installation to complete

#### Troubleshooting:
- For app-specific password issues: Generate an app-specific password for your Apple ID
- For certificate request issues: Use the "Revoke Certificates" option in the Xcode menu
- For trust issues: Approve the developer profile in iOS Settings → General → Profiles & Device Management

Sources: [Module-1/README.md:10](), [Module-4/README.md:14-30]()

## Application Decryption Tools

### Clutch

Clutch decrypts iOS applications by dumping the decrypted app from memory while it's running.

#### Key Features:
- Dumps decrypted application binaries
- Works directly on the device
- Simple command-line interface

#### Basic Usage:
```bash
Clutch -i      # List installed applications
Clutch -d 1    # Decrypt the application with index 1
```

#### Compatibility: 
Best for iOS versions older than 11.0.

Sources: [Module-1/README.md:22-23](), [Module-2/README.md:45-58]()

### bfinject

bfinject injects dynamic libraries into running iOS applications, enabling decryption and runtime manipulation.

#### Key Features:
- Injects libraries into running processes
- Supports decryption of iOS applications
- Supports Cycript injection

#### Basic Usage:
```bash
bash bfinject -P <app-name> -L decrypt   # Decrypt application
bash bfinject -P <app-name> -L cycript   # Inject Cycript
```

#### Compatibility: 
Designed for iOS 11.x, specifically for Electra and LiberiOS jailbreaks.

Sources: [Module-1/README.md:25-26](), [Module-2/README.md:79-88](), [Module-4/README.md:275-279]()

### frida-ios-dump

frida-ios-dump leverages Frida to dump decrypted iOS app binaries from memory automatically.

#### Key Features:
- Automates the decryption process
- Works over both USB and network connections
- Python-based with simple commands

#### Installation:
```bash
sudo pip install -r requirements.txt --upgrade
```

#### Basic Usage:
```bash
./dump.py -l                 # List installed applications
./dump.py <app-identifier>   # Decrypt the specified application
```

#### Compatibility: 
Works with iOS 12.x and requires Frida installed on the device.

Sources: [Module-1/README.md:28-30](), [Module-2/README.md:101-111]()

### Bagbak

Bagbak is a Node.js-based tool for decrypting iOS applications across a wide range of iOS versions.

#### Key Features:
- Support for iOS 8-13
- Support for decrypting app extensions
- No SSH required, only Frida
- Only depends on Node.js

#### Installation:
```bash
npm install -g bagbak
```

#### Basic Usage:
```bash
bagbak -l                                 # List available apps
bagbak [AppName or bundle identifier]     # Decrypt specified app
```

Sources: [Module-2/README.md:9-33]()

## Static Analysis Tools

### class-dump-z

class-dump-z extracts Objective-C class information from Mach-O files, helping understand application structure.

#### Key Features:
- Extracts class information, methods, and properties
- Generates header files for analysis
- Command-line interface

#### Basic Usage:
```bash
class-dump-z [binary file] > dump.txt   # Dump class information to a file
```

#### Compatibility: 
Works with Objective-C applications, has limited support for Swift applications.

Sources: [Module-1/README.md:19](), [Module-3/README.md:37-43]()

### Hopper Disassembler

Hopper is a reverse engineering tool that disassembles, decompiles, and allows debugging of ARM applications.

#### Key Features:
- Disassembles and decompiles ARM binaries
- Provides pseudo-code view
- Allows searching for strings and references
- Interactive Control Flow Graph visualization

#### Basic Usage:
1. Open Hopper and import the binary
2. Choose the architecture to disassemble
3. Use the Procedures tab to navigate methods
4. Use the Str tab to search for strings
5. Switch between assembly and pseudo-code view

#### Analysis Techniques:
- String search: Find sensitive information or debug functions
- Reference tracing: Track usage of specific strings or functions
- Pseudo-code analysis: Review decompiled logic for vulnerabilities

Sources: [Module-1/README.md:11-12](), [Module-3/README.md:47-69](), [Module-3/README.md:74-94]()

### Ghidra

Ghidra is an open-source software reverse engineering tool developed by the NSA, providing similar capabilities to Hopper.

#### Key Features:
- Free and open-source
- Cross-platform (Windows, Linux, macOS)
- Powerful decompiler
- Extensible plugin system

#### Basic Usage:
1. Create a new project
2. Import the binary
3. Analyze the binary with default analyzers
4. Navigate the Symbol Tree
5. Use the Decompiler to view C-like code

Sources: [Module-1/README.md:21](), [Module-3/README.md:99-137]()

### momdec

momdec decompiles CoreData model files (.momd) back into .xcdatamodel format viewable in Xcode.

#### Key Features:
- Decompiles Core Data models
- Allows inspection of database schemas
- Reveals data structures and relationships

#### Basic Usage:
```bash
momdec input.momd output.xcdatamodel
```

Sources: [Module-1/README.md:20](), [Module-3/README.md:27]()

## Dynamic Analysis Tools

### Cycript

Cycript is an interpretive language that bridges JavaScript and Objective-C, allowing runtime manipulation of iOS applications.

#### Key Features:
- Interactive console for runtime manipulation
- Hybrid of JavaScript and Objective-C syntax
- Allows inspection and modification of running apps

#### Basic Usage:
```bash
cycript -p CoinZa           # Attach to process by name
cycript -p 1427             # Attach to process by PID
```

For iOS 11.x with bfinject:
```bash
bash bfinject -P CoinZa -L cycript
cycript -r <Device-IP>:1337
```

#### Example Commands:
```javascript
// Find and dismiss an alert
var alert = choose(UIAlertController)[0]
[alert dismissViewControllerAnimated:YES completion:nil]

// Override a method
Utils.constructor.prototype['isJailbroken'] = function() { return NO; }
```

Sources: [Module-1/README.md:12](), [Module-4/README.md:228-342]()

### Frida

Frida is a dynamic instrumentation toolkit that injects JavaScript into running processes for advanced manipulation.

#### Key Features:
- Cross-platform support
- Scriptable with JavaScript
- Memory manipulation and function hooking
- Supports both USB and network connections

#### Installation:
On computer:
```bash
sudo pip install frida-tools
```
On iOS device (via Cydia):
Add the repo: `https://build.frida.re`

#### Basic Usage:
```bash
frida -U CoinZa                # Attach to process over USB
frida -U -l script.js CoinZa   # Run a script in a process
```

#### Example Script (Bypassing Jailbreak Detection):
```javascript
function bypassJailbreakDetection() {
    try {
        var hook = ObjC.classes.Utils['+ isJailbroken'];
        Interceptor.attach(hook.implementation, {
            onLeave: function(retval) {
                retval.replace(0x0);
            }
        });
    } catch(err) {
        console.log("[-] Error: " + err.message);
    }
}
bypassJailbreakDetection();
```

#### Example Script (Enabling Pro Features):
```javascript
function setProVersion() {
    var userDefaultsClass = ObjC.classes.NSUserDefaults.standardUserDefaults();
    userDefaultsClass.setObject_forKey_('YES', 'isProVersion');
}
setProVersion();
```

Sources: [Module-1/README.md:13-17](), [Module-4/README.md:344-480]()

### Bettercap

Bettercap is a network attack tool used for Man-in-the-Middle attacks, including SSL interception.

#### Key Features:
- Network sniffing
- ARP spoofing
- DNS spoofing
- HTTPS proxying with SSL stripping

#### Installation:
```bash
brew install bettercap      # On macOS with Homebrew
```

#### Basic Usage:
```bash
sudo bettercap -eval "set arp.spoof.targets <Device-IP>; arp.spoof on; https.proxy on" --debug
```

The command performs:
1. ARP spoofing targeted at the specified IP address
2. Enables HTTPS proxy for intercepting SSL traffic
3. Provides debug output for monitoring the attack

Sources: [Module-1/README.md:18](), [Module-4/README.md:186-224]()

## File Management Tools

### iExplorer/iFunBox

These utilities provide GUI access to the iOS filesystem from your computer.

#### Key Features:
- Browse iOS file system
- Extract files from iOS devices
- View application data
- Alternative to SCP for file transfer

#### Use Cases:
- Retrieving decrypted IPAs when SCP isn't working
- Browsing application storage directories
- Examining application data files

Sources: [Module-2/README.md:163]()

## Version-Specific Tool Compatibility Table

This table summarizes which decryption tools are compatible with different iOS versions:

| Tool | iOS 8-9 | iOS 10.x | iOS 11.x | iOS 12.x | iOS 13.x |
|------|---------|----------|----------|----------|----------|
| Clutch | ✓ | ✓ | ✗ | ✗ | ✗ |
| bfinject | ✗ | ✗ | ✓ | ✗ | ✗ |
| frida-ios-dump | ✗ | ✗ | ✗ | ✓ | ✗ |
| Bagbak | ✓ | ✓ | ✓ | ✓ | ✓ |

Sources: [Module-2/README.md:9-15]()

## Common Attack Techniques and Required Tools

This table maps specific attack techniques to the tools needed to execute them:

| Attack Technique | Primary Tool | Supporting Tools | Description |
|------------------|--------------|------------------|-------------|
| URL Scheme Injection | Hopper/Ghidra | Cydia Impactor | Exploiting custom URL schemes to execute code or access sensitive data |
| XSS in WebViews | Browser | Hopper/Ghidra | Injecting JavaScript into WebViews to access local files |
| MitM Attack | Bettercap | - | Intercepting network traffic by exploiting vulnerable TLS implementations |
| Jailbreak Detection Bypass | Cycript/Frida | Hopper/Ghidra | Manipulating runtime behavior to circumvent jailbreak detection |
| Enabling Pro Features | Frida | Hopper/Ghidra | Modifying local storage or runtime behavior to enable premium functionality |
| Binary Patching | Hopper | - | Modifying the application binary to change functionality |

Sources: [Module-4/README.md:33-67](), [Module-4/README.md:71-146](), [Module-4/README.md:149-225](), [Module-4/README.md:227-343](), [Module-4/README.md:344-480]()

## Conclusion

The tools described in this reference document form a comprehensive toolkit for iOS application reverse engineering. Each plays a specialized role in the process of analyzing, understanding, and manipulating iOS applications. Mastering these tools provides the technical foundation needed to thoroughly assess iOS application security posture, identify vulnerabilities, and understand the inner workings of iOS applications.

For practical applications and specific examples of using these tools to identify vulnerabilities, refer to the detailed exercises in [Dynamic Analysis and Exploitation](#3.3).

Sources: [Module-4/README.md:483-486]()

---

