<!-- source: DeepWiki mcp.deepwiki.com · repo Ch0pin/medusa · page 6 Use Cases · fetched 2026-11-16 -->

# Use Cases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [libraries/db.py](libraries/db.py)
- [libraries/libguava.py](libraries/libguava.py)
- [libraries/libmango.py](libraries/libmango.py)
- [libraries/native.med](libraries/native.med)
- [libraries/natives.py](libraries/natives.py)
- [mango.py](mango.py)
- [medusa.py](medusa.py)
- [medusa_ios.py](medusa_ios.py)

</details>



This page describes practical applications of the Medusa framework for Android and iOS application analysis. Medusa provides a comprehensive set of tools for dynamic analysis, making it suitable for security testing, vulnerability assessment, malware analysis, and reverse engineering.

For installation and setup instructions, see [Installation and Setup](#1.1). For details on individual components, see [Core Components](#2).

## Security Testing Use Cases

Medusa offers powerful capabilities for security assessments of mobile applications.

### SSL Pinning Bypass

SSL pinning is a technique used by applications to prevent man-in-the-middle attacks. However, when performing security assessments, bypassing SSL pinning is often necessary to analyze encrypted traffic.

**Workflow:**

1. Load the target application
2. Add the SSL pinning bypass module
3. Compile and run the script
4. Intercept HTTPS traffic with a proxy tool (e.g., Burp Suite)

```bash
medusa> use http_communications/ssl_pinning_bypass
medusa> compile
medusa> run com.example.app
```

This will automatically attempt to bypass various SSL pinning implementations, including OkHttp, TrustManager, and other common libraries.

### Identifying Vulnerable Deeplinks

Deeplinks can be a source of vulnerabilities if not properly implemented. Medusa's Mango component helps identify and test deeplinks.

1. Import the application in Mango
2. Identify deeplinks with the exposure command
3. Test each deeplink for vulnerabilities

```bash
mango> import /path/to/app.apk
mango> show exposure
mango> deeplink scheme://host/path
```

Diagram: SSL Pinning Bypass and Deeplink Testing Process

```mermaid
flowchart TB
    subgraph "SSL Pinning Bypass"
        A1["Load Application"] --> B1["Add SSL Bypass Module"]
        B1 --> C1["Compile & Run Script"]
        C1 --> D1["Intercept HTTPS Traffic"]
    end
    
    subgraph "Deeplink Analysis"
        A2["Import APK"] --> B2["Extract Deeplinks"]
        B2 --> C2["Test Each Deeplink"]
        C2 --> D2["Check for Parameter Handling"]
    end
```

Sources: [medusa.py:93-116](), [README.md:116-117](), [libraries/libmango.py:416-436]()

### Content Provider Exposure

Content providers can potentially expose sensitive data. Medusa helps identify and test exposed content providers.

1. Use Mango to identify exposed providers
2. Use modules to analyze content provider interactions

```bash
mango> show manifest_entry -e
# Look for exported content providers
```

Sources: [libraries/libmango.py:203-218](), [libraries/db.py:114-117]()

## Malware Analysis Use Cases

### Spyware Detection

Medusa includes modules specifically designed to detect spyware behavior by monitoring sensitive API calls.

**Workflow:**

1. Add the spyware detection module
2. Run the application and monitor for suspicious behavior
3. Analyze the output for indicators of spyware activity

```bash
medusa> use spyware/spyware_detection
medusa> compile
medusa> run com.suspicious.app
```

The module monitors common spyware behaviors including:
- Contact list access
- Call log exfiltration
- Camera and microphone usage
- Location tracking
- SMS message access
- Clipboard tracking

### Dynamic Code Loading Detection

Malware often uses dynamic code loading to hide malicious functionality. Medusa can help detect and analyze this behavior.

```bash
medusa> use detection/dex_loader
medusa> compile
medusa> run com.suspicious.app
```

Diagram: Malware Analysis Workflow

```mermaid
flowchart TD
    A["Select Target Application"] --> B["Add Relevant Detection Modules"]
    B --> C["Run Application with Medusa"]
    C --> D["Monitor for Suspicious API Calls"]
    D --> E["Capture Data Exfiltration Attempts"]
    E --> F["Document Findings"]
    
    subgraph "Detection Modules"
        M1["spyware_detection"]
        M2["dex_loader"]
        M3["click_fraud"]
        M4["toll_fraud"]
    end
    
    B --> M1
    B --> M2
    B --> M3
    B --> M4
```

Sources: [medusa.py:113-129](), [README.md:129-133](), [README.md:198-212]()

## Application Behavior Monitoring

### HTTP Communication Analysis

Monitor all HTTP communications made by an application to understand its network behavior.

```bash
medusa> use http_communications/okhttp3_monitoring
medusa> use http_communications/httpurlconnection_monitoring
medusa> compile
medusa> run com.example.app
```

### Encryption Monitoring

Track how applications use encryption by monitoring key generation, data encryption, and decryption operations.

```bash
medusa> use encryption/cipher_monitoring
medusa> use encryption/keystore_monitoring
medusa> compile
medusa> run com.example.app
```

### WebView Analysis

Analyze WebView usage, JavaScript bridges, and potentially dangerous JavaScript interfaces.

```bash
medusa> use webview/webview_monitoring
medusa> compile
medusa> run com.example.app
```

Diagram: Application Behavior Monitoring Components

```mermaid
flowchart LR
    A["Target Application"] --> B["Medusa Framework"]
    
    B --> C1["HTTP Monitoring"]
    B --> C2["Encryption Monitoring"]
    B --> C3["WebView Monitoring"]
    B --> C4["File Operations Monitoring"]
    B --> C5["Database Monitoring"]
    
    C1 --> D1["Network Traffic Analysis"]
    C2 --> D2["Cryptographic Operations Analysis"]
    C3 --> D3["WebView Content & JS Bridge Analysis"]
    C4 --> D4["File Access Pattern Analysis"]
    C5 --> D5["Database Query Analysis"]
```

Sources: [README.md:120-127](), [medusa.py:63-75]()

## Reverse Engineering Use Cases

### Native Library Analysis

Medusa provides powerful tools for analyzing native libraries, including function enumeration and memory operations.

**Workflow:**

1. Identify loaded libraries
2. Enumerate exported functions
3. Analyze memory regions or perform memory operations

```bash
medusa> libs -j com.example.app
medusa> enumerate com.example.app libexample.so
medusa> memops com.example.app libexample.so
```

The `memops` command launches an interactive console for working with the native library's memory:

- Read memory: `r@offset`
- Write memory: `w@offset`
- Search memory: `scan`
- Dump memory: `dump`

### JNI Call Monitoring

Monitor Java Native Interface (JNI) calls to understand how the application interacts with native code.

```bash
medusa> use jni/jni_monitoring
medusa> compile
medusa> run com.example.app
```

Diagram: Native Code Analysis Workflow

```mermaid
flowchart TD
    A["Identify Target Application"] --> B["Enumerate Loaded Libraries"]
    B --> C["Select Library for Analysis"]
    C --> D1["Enumerate Exported Functions"]
    C --> D2["Memory Operations"]
    C --> D3["JNI Call Monitoring"]
    
    D2 --> E1["Read Memory"]
    D2 --> E2["Write Memory"]
    D2 --> E3["Search Memory"]
    D2 --> E4["Dump Memory"]
    
    subgraph "Module Selection"
        F1["natives.py nativeHandler Class"]
        F2["jni/jni_monitoring Module"]
    end
    
    D1 --> F1
    D3 --> F2
```

Sources: [libraries/natives.py:16-81](), [README.md:191-196](), [medusa.py:298-309]()

## Intent and URI Monitoring

Monitor intents and URI handling to understand application workflows and potential entry points.

### Intent Monitoring

Track intents sent and received by the application to understand component interactions.

```bash
medusa> use intents/intent_monitoring
medusa> compile
medusa> run com.example.app
```

### Integration with Stheno for Intent Analysis

Medusa can be integrated with Stheno for advanced intent monitoring:

1. Add the intent module
2. Start the socket server
3. Launch Stheno and connect to Medusa

```bash
medusa> use intents/start_activity
medusa> startserver
# Then launch Stheno and click Start in the Intent Monitor menu
```

Diagram: Intent Monitoring System

```mermaid
flowchart LR
    A["Android Application"] --> B["Frida Agent"]
    B --> C["Medusa Framework"]
    C --> D["Socket Server"]
    D --> E["Stheno Client"]
    
    subgraph "Intent Flow Capture"
        F1["startActivity()"]
        F2["sendBroadcast()"]
        F3["startService()"]
    end
    
    A --> F1
    A --> F2
    A --> F3
    F1 --> B
    F2 --> B
    F3 --> B
```

Sources: [README.md:17-39](), [medusa.py:134-170](), [README.md:177-179]()

## Application Analysis with Mango

Mango is Medusa's companion tool for static analysis of Android APKs.

### APK Analysis and Entry Point Identification

1. Import the APK for analysis
2. Explore the application's attack surface
3. Identify entry points like exported components

```bash
mango> import /path/to/app.apk
mango> show exposure
mango> show manifest_entry -e
```

### Patching Applications for Analysis

Mango can patch APKs to make them debuggable, facilitating further analysis:

```bash
mango> patch /path/to/app.apk
# This sets the debuggable flag to true and signs the APK
```

Diagram: Mango Analysis Workflow

```mermaid
flowchart TD
    A["Import APK"] --> B["Database Analysis"]
    B --> C1["Manifest Analysis"]
    B --> C2["Component Enumeration"]
    B --> C3["Attack Surface Mapping"]
    
    C1 --> D1["Permissions Analysis"]
    C2 --> D2["Exported Components"]
    C3 --> D3["Deeplinks"]
    C3 --> D4["Content Providers"]
    
    subgraph "Database Operations"
        E1["Guava.full_analysis()"]
        E2["apk_db"]
    end
    
    B --> E1
    E1 --> E2
```

Sources: [mango.py:460-494](), [libraries/libguava.py:316-344](), [libraries/db.py:1-34]()

## Memory Inspection and Manipulation

### Memory Dumping

Dump the memory of native libraries or specific memory regions for further analysis:

```bash
medusa> memraw com.example.app pid base_address size
```

### Memory Operations

Perform memory operations like reading, writing, and searching through the memory of a process:

```bash
medusa> memops com.example.app libexample.so
# Interactive console:
# r@offset - Read memory at offset
# w@offset - Write memory at offset
# scan - Search memory for patterns
# dump - Dump memory to a file
```

Diagram: Memory Operations Workflow

```mermaid
flowchart TD
    A["Select Target Application"] --> B["Identify Target Memory Region"]
    B --> C1["Library Memory"]
    B --> C2["Process Memory Region"]
    
    C1 --> D1["memops Command"]
    C2 --> D2["memraw Command"]
    
    D1 --> E1["Read Operations"]
    D1 --> E2["Write Operations"]
    D1 --> E3["Search Operations"]
    D1 --> E4["Dump Operations"]
    
    D2 --> F1["Memory Region Dump"]
    
    subgraph "natives.py Implementation"
        G1["nativeHandler.memops()"]
        G2["nativeHandler.memraw()"]
        G3["nativeHandler.dump()"]
    end
    
    E1 --> G1
    E2 --> G1
    E3 --> G1
    E4 --> G3
    F1 --> G2
```

Sources: [libraries/natives.py:238-312](), [libraries/natives.py:141-237](), [medusa.py:541-544]()

## UI Manipulation and Translation

### UI Restriction Bypass

Bypass various UI restrictions like flag secure (which prevents screenshots):

```bash
medusa> use ui/flag_secure_bypass
medusa> compile
medusa> run com.example.app
```

### Application Translation

Translate the application UI by hooking setText calls:

```bash
medusa> use helpers/translator
medusa> compile
medusa> run com.example.app
```

Diagram: Translation System Architecture

```mermaid
flowchart LR
    A["Android Application"] --> B["setText() Method"]
    B --> C["Frida Hook"]
    C --> D["Medusa Translator Module"]
    D --> E["Google Translation API"]
    E --> F["Translated Text"]
    F --> G["UI Display"]
    
    subgraph "Translation Process"
        H1["Intercept Original Text"]
        H2["Send to Translation Service"]
        H3["Replace with Translated Text"]
    end
    
    C --> H1
    H1 --> H2
    H2 --> H3
    H3 --> G
```

Sources: [README.md:215-222](), [medusa.py:67-70]()

## Creating Custom Analysis Scenarios

One of Medusa's strengths is its ability to combine multiple modules for custom analysis scenarios.

### Combined Security Assessment

Combine multiple security-related modules for a comprehensive security assessment:

```bash
medusa> use http_communications/ssl_pinning_bypass
medusa> use webview/webview_monitoring
medusa> use file_system/file_monitor
medusa> use encryption/cipher_monitoring
medusa> compile
medusa> run com.example.app
```

### Custom Module Creation

Create custom modules for specific analysis needs:

1. Create a new .med file in the modules directory
2. Follow the module format with metadata and code sections
3. Add the module using the `add` command

Diagram: Custom Analysis Workflow

```mermaid
flowchart TD
    A["Identify Analysis Requirements"] --> B["Select Relevant Modules"]
    B --> C["Combine Modules"]
    C --> D["Create Custom Modules if Needed"]
    D --> E["Compile Final Script"]
    E --> F["Run Analysis"]
    F --> G["Analyze Results"]
    
    subgraph "Module Selection Process"
        H1["Security Modules"]
        H2["Monitoring Modules"]
        H3["Custom Modules"]
    end
    
    B --> H1
    B --> H2
    D --> H3
```

Sources: [medusa.py:173-185](), [README.md:161-163]()

## Automated Analysis with Recipes

Medusa supports saving and loading analysis configurations as "recipes" for repeatable analysis:

```bash
# Save the current configuration
medusa> export myanalysis.recipe

# Load a saved configuration
medusa> reload -r myanalysis.recipe
# Or at startup
$ python3 medusa.py -r myanalysis.recipe
```

For non-interactive analysis:

```bash
$ python3 medusa.py --recipe myanalysis.recipe --not-interactive --time 300 --package-name com.example.app --device emulator-5554 --save output.log
```

This allows for integration into automated testing pipelines.

Sources: [medusa.py:356-375](), [medusa.py:134-170]()

## Conclusion

Medusa's modular architecture and extensive capabilities make it suitable for a wide range of mobile application analysis scenarios. Whether performing security assessments, analyzing malware, or reverse engineering applications, Medusa provides the tools needed to gain insights into application behavior and identify potential security issues.

For more information on specific components, refer to the other sections of this documentation:
- [Core Components](#2) for details on medusa.py and mango.py
- [Module System](#3) for information on creating and managing modules
- [Security Testing Capabilities](#4) for in-depth coverage of security testing features