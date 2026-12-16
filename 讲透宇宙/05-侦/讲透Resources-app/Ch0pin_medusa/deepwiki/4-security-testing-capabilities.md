<!-- source: DeepWiki mcp.deepwiki.com · repo Ch0pin/medusa · page 4 Security Testing Capabilities · fetched 2026-11-16 -->

# Security Testing Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [libraries/native.med](libraries/native.med)
- [libraries/natives.py](libraries/natives.py)
- [medusa.py](medusa.py)
- [medusa_ios.py](medusa_ios.py)
- [modules/http_communications/ssl_pinning_bypass.med](modules/http_communications/ssl_pinning_bypass.med)
- [requirements.txt](requirements.txt)

</details>



This page provides an overview of the extensive security testing capabilities available in the Medusa framework. Medusa offers a comprehensive set of tools for dynamic analysis of mobile applications, focusing on various security aspects such as network security, data encryption, privacy analysis, and code behavior monitoring.

For information about installation and basic usage, see [Overview](#1) and [Installation and Setup](#1.1).

## Core Security Testing Features

Medusa provides several key security testing capabilities that enable analysts to gain deep insights into application behavior and identify potential security vulnerabilities.

```mermaid
flowchart TD
    subgraph "Security Testing Capabilities"
        NetworkSecurity["Network Security Testing"]
        CodeAnalysis["Code Behavior Analysis"]
        PrivacyAnalysis["Privacy Analysis"]
        DataStorage["Data Storage Analysis"]
    end

    subgraph "Network Security Testing"
        SSLBypass["SSL Pinning Bypass"]
        HTTPMonitor["HTTP Communications Monitor"]
        WebsocketMonitor["Websocket Monitor"]
        WebviewMonitor["WebView Monitor"]
    end

    subgraph "Code Behavior Analysis"
        NativeCode["Native Code Analysis"]
        DynamicLoading["Dynamic Code Loading Detection"]
        IntentMonitor["Intent/URI Monitoring"]
        JNITracing["JNI Call Tracing"]
    end

    subgraph "Privacy Analysis"
        SpywareDetection["Spyware API Detection"]
        LocationTracking["Location Tracking"]
        CameraUsage["Camera Usage"]
        ContactAccess["Contact Access"]
        ClipboardMonitor["Clipboard Monitoring"]
    end

    subgraph "Data Storage Analysis"
        FileOps["File Operations Monitor"]
        DBInteractions["Database Interactions"]
        EncryptionAnalysis["Encryption Process Monitor"]
        KeyExtraction["Cryptographic Key Extraction"]
    end

    NetworkSecurity --> SSLBypass
    NetworkSecurity --> HTTPMonitor
    NetworkSecurity --> WebsocketMonitor
    NetworkSecurity --> WebviewMonitor
    
    CodeAnalysis --> NativeCode
    CodeAnalysis --> DynamicLoading
    CodeAnalysis --> IntentMonitor
    CodeAnalysis --> JNITracing
    
    PrivacyAnalysis --> SpywareDetection
    PrivacyAnalysis --> LocationTracking
    PrivacyAnalysis --> CameraUsage
    PrivacyAnalysis --> ContactAccess
    PrivacyAnalysis --> ClipboardMonitor
    
    DataStorage --> FileOps
    DataStorage --> DBInteractions
    DataStorage --> EncryptionAnalysis
    DataStorage --> KeyExtraction
```

Sources: [README.md:113-137](), [medusa.py:30-42]()

## SSL Pinning Bypass

Medusa provides one of the most comprehensive SSL pinning bypass capabilities available in mobile application testing tools. This feature allows intercepting HTTPS traffic from applications that implement certificate pinning.

The bypass mechanisms target multiple SSL pinning implementations across various libraries, allowing for thorough security testing of network communications in applications that would otherwise prevent traffic interception.

```mermaid
flowchart TD
    subgraph "SSL Pinning Bypass System"
        SSLPinBypass["SSLPinningBypass Module"]
        TrustManagerImpl["TrustManagerImpl Hooks"]
        OkHTTP["OkHTTP Hooks"]
        Cordova["Cordova WebViewClient"]
        TrustKit["TrustKit Hooks"]
        UnverifiedCertError["SSLPeerUnverifiedException Handler"]
    end

    subgraph "Implementation Targets"
        HttpsURLConn["HttpsURLConnection"]
        SSLContext["SSLContext"]
        AndroidWebView["Android WebViewClient"]
        OkHTTP3["OkHTTP v3 CertificatePinner"]
        OkHTTPs["OkHTTP Squareup"]
        IBM["IBM MobileFirst"]
        Appcelerator["Appcelerator Titanium"]
        PhoneGap["PhoneGap SSL Checker"]
        Conscrypt["Conscrypt CertPinManager"]
        Netty["Netty FingerprintTrustManagerFactory"]
    end

    SSLPinBypass --> UnverifiedCertError
    SSLPinBypass --> TrustManagerImpl
    SSLPinBypass --> OkHTTP
    SSLPinBypass --> Cordova
    SSLPinBypass --> TrustKit
    
    TrustManagerImpl --> HttpsURLConn
    TrustManagerImpl --> SSLContext
    
    OkHTTP --> OkHTTP3
    OkHTTP --> OkHTTPs
    
    Cordova --> AndroidWebView
    Cordova --> PhoneGap
    
    TrustKit --> IBM
    TrustKit --> Appcelerator
    TrustKit --> Conscrypt
    TrustKit --> Netty
```

Sources: [modules/http_communications/ssl_pinning_bypass.med:1-545]()

The SSL pinning bypass functionality works by hooking various methods used in SSL certificate validation and modifying their behavior to accept all certificates, regardless of their validity or whether they match the expected certificate. This allows tools like Burp Suite or mitmproxy to intercept and inspect HTTPS traffic from the application.

Key aspects of the SSL pinning bypass include:

1. **Auto-patcher for certificate exceptions** - Detects when certificate validation fails and dynamically generates patches
2. **Multiple vendor support** - Targets implementations from major libraries and frameworks
3. **Comprehensive approach** - Bypasses pinning at multiple layers of the SSL stack
4. **Cross-version compatibility** - Works with different versions of Android and various libraries

To use the SSL pinning bypass, simply add the module and compile it:

```
medusa> use http_communications/ssl-pinning-bypass
medusa> compile
medusa> run -f com.example.app
```

Sources: [modules/http_communications/ssl_pinning_bypass.med:1-545](), [README.md:174-176]()

## Native Code Analysis

Medusa provides powerful capabilities for analyzing native libraries in Android applications, allowing security researchers to inspect, monitor, and manipulate the behavior of native code.

```mermaid
flowchart TD
    subgraph "Native Code Analysis System"
        NativeHandler["nativeHandler Class"]
        MemOps["Memory Operations"]
        EnumModules["Enumerate Modules"]
        EnumExports["Enumerate Exports"]
        LoadLib["Load Library"]
    end

    subgraph "Memory Operations"
        Read["Read Memory"]
        Write["Write Memory"]
        Scan["Scan Memory"]
        Dump["Dump Memory"]
    end

    subgraph "User Commands"
        LibsCmd["libs Command"]
        EnumerateCmd["enumerate Command"]
        LoadCmd["load Command"]
        MemopsCmd["memops Command"]
        MemrawCmd["memraw Command"]
    end

    NativeHandler --> EnumModules
    NativeHandler --> EnumExports
    NativeHandler --> LoadLib
    NativeHandler --> MemOps
    
    MemOps --> Read
    MemOps --> Write
    MemOps --> Scan
    MemOps --> Dump
    
    LibsCmd --> EnumModules
    EnumerateCmd --> EnumExports
    LoadCmd --> LoadLib
    MemopsCmd --> Read
    MemopsCmd --> Write
    MemopsCmd --> Scan
    MemopsCmd --> Dump
    MemrawCmd --> Read
    MemrawCmd --> Dump
```

Sources: [libraries/natives.py:1-481](), [medusa.py:721-748]()

The native code analysis capabilities allow:

1. **Library enumeration** - List all loaded native libraries in an application
   ```
   medusa> libs -a com.example.app
   ```

2. **Function enumeration** - List exported functions from a specific library
   ```
   medusa> enumerate com.example.app libname.so
   ```

3. **Memory operations** - Read, write, search and dump memory regions
   ```
   medusa> memops com.example.app libname.so
   ```

4. **Forcing library loads** - Load specific native libraries for analysis
   ```
   medusa> load com.example.app /path/to/library.so
   ```

The native code analysis framework is integral for advanced security testing, especially for applications that utilize native code to implement sensitive functionality or anti-tampering measures.

Sources: [libraries/natives.py:16-312](), [medusa.py:283-334]()

## Intent and URI Monitoring

Medusa provides comprehensive capabilities for monitoring and analyzing intents and URIs in Android applications. This is particularly useful for understanding application communication patterns and identifying potential attack vectors.

Medusa can integrate with Stheno, a specialized tool designed for intent monitoring, enhancing the framework's capabilities for tracking inter-component communication.

```mermaid
flowchart TD
    subgraph "Intent Monitoring System"
        IntentModule["Intent Monitoring Module"]
        SthenoIntegration["Stheno Integration"]
        SocketServer["Medusa Socket Server"]
    end

    subgraph "Monitored Intent Types"
        Explicit["Explicit Intents"]
        Implicit["Implicit Intents"]
        Broadcast["Broadcast Intents"]
        PendingIntent["Pending Intents"]
        DeepLink["Deep Links"]
    end

    subgraph "Analysis Functions"
        StartActivity["startActivity Hooks"]
        SendBroadcast["sendBroadcast Hooks"]
        StartService["startService Hooks"]
        ResolveActivity["resolveActivity Hooks"]
    end

    IntentModule --> StartActivity
    IntentModule --> SendBroadcast
    IntentModule --> StartService
    IntentModule --> ResolveActivity
    
    SthenoIntegration --> SocketServer
    SocketServer --> IntentModule
    
    StartActivity --> Explicit
    StartActivity --> Implicit
    StartActivity --> DeepLink
    
    SendBroadcast --> Broadcast
    
    StartService --> Explicit
    StartService --> Implicit
    
    ResolveActivity --> PendingIntent
```

Sources: [README.md:17-39](), [README.md:177-180]()

To use the intent monitoring capability:

1. Include the Intent module:
   ```
   medusa> use intents/start_activity
   ```

2. Start the socket server:
   ```
   medusa> startserver
   ```

3. Launch Stheno and navigate to the Intent Monitor menu, then click on Start to begin monitoring intents.

The Intent monitoring system helps identify security issues such as:
- Unprotected activities that can be launched by malicious apps
- Insecure intent handling that could lead to data leaks
- Potential intent injection attacks
- Unvalidated deep link handling

Sources: [README.md:17-39](), [medusa.py:142-155]()

## Spyware Detection

Medusa offers specialized capabilities for detecting potential spyware behavior in applications by monitoring access to sensitive APIs and resources.

```mermaid
flowchart TD
    subgraph "Spyware Detection System"
        SpywareModule["Spyware Detection Module"]
        APIHooks["Sensitive API Hooks"]
        PermissionTracking["Permission Usage Tracking"]
    end

    subgraph "Monitored APIs"
        Contacts["Contact Access"]
        CallLog["Call Log Access"]
        Camera["Camera Usage"]
        Microphone["Microphone Usage"]
        Location["Location Tracking"]
        FileUpload["File Upload"]
        MediaRecording["Media Recording"]
        Clipboard["Clipboard Access"]
        DeviceInfo["Device Information"]
        Screenshots["Screenshot Capture"]
    end

    subgraph "Detection Patterns"
        DataExfiltration["Data Exfiltration"]
        BackgroundOperation["Background Operation"]
        SensitiveDataAccess["Sensitive Data Access"]
        SurveillanceCapabilities["Surveillance Capabilities"]
    end

    SpywareModule --> APIHooks
    SpywareModule --> PermissionTracking
    
    APIHooks --> Contacts
    APIHooks --> CallLog
    APIHooks --> Camera
    APIHooks --> Microphone
    APIHooks --> Location
    APIHooks --> FileUpload
    APIHooks --> MediaRecording
    APIHooks --> Clipboard
    APIHooks --> DeviceInfo
    APIHooks --> Screenshots
    
    Contacts --> DataExfiltration
    CallLog --> DataExfiltration
    DeviceInfo --> DataExfiltration
    
    Camera --> SurveillanceCapabilities
    Microphone --> SurveillanceCapabilities
    Screenshots --> SurveillanceCapabilities
    
    Location --> SensitiveDataAccess
    Clipboard --> SensitiveDataAccess
    
    MediaRecording --> BackgroundOperation
    FileUpload --> BackgroundOperation
```

Sources: [README.md:199-211]()

The spyware detection capability hooks into various Android APIs that are commonly abused by malicious applications, including:

1. **Contact and call log exfiltration** - Monitors access to contacts and call history
2. **Camera and microphone usage** - Detects when applications access camera or microphone, particularly in the background
3. **Location tracking** - Monitors when applications request location updates
4. **Media recording** - Identifies when applications record audio or video
5. **Clipboard monitoring** - Detects applications that read clipboard contents
6. **Device information gathering** - Monitors collection of device identifiers and system information
7. **Screenshot capture** - Identifies applications that take screenshots without user knowledge

This capability is particularly useful for privacy analysis and malware detection, as it can reveal hidden functionality in applications that may be collecting user data surreptitiously.

Sources: [README.md:199-211](), [README.md:129-133]()

## WebView Analysis

Medusa provides capabilities for monitoring and analyzing WebView components in Android applications, which is critical for identifying potential security issues in hybrid applications or those that display web content.

```mermaid
flowchart TD
    subgraph "WebView Analysis System"
        WebViewModule["WebView Analysis Module"]
        JSBridgeMonitor["JavaScript Bridge Monitor"]
        URLLoadMonitor["URL Loading Monitor"]
        SSLErrorHandler["SSL Error Handler Monitor"]
    end

    subgraph "JavaScript Bridge Analysis"
        JSInterface["JavascriptInterface Detection"]
        ExposedMethods["Exposed Method Analysis"]
        BridgeVulnerability["JS Bridge Vulnerability Check"]
    end

    subgraph "URL Loading Analysis"
        LoadURL["loadUrl Hooks"]
        PostURL["postUrl Hooks"]
        LoadData["loadData Hooks"]
        SchemeValidation["URL Scheme Validation"]
    end

    subgraph "Security Configuration Analysis"
        FileAccess["File Access Settings"]
        JSEnabled["JavaScript Enabled"]
        ContentAccess["Content Access Settings"]
        DOMStorage["DOM Storage Enabled"]
    end

    WebViewModule --> JSBridgeMonitor
    WebViewModule --> URLLoadMonitor
    WebViewModule --> SSLErrorHandler
    
    JSBridgeMonitor --> JSInterface
    JSBridgeMonitor --> ExposedMethods
    JSBridgeMonitor --> BridgeVulnerability
    
    URLLoadMonitor --> LoadURL
    URLLoadMonitor --> PostURL
    URLLoadMonitor --> LoadData
    URLLoadMonitor --> SchemeValidation
    
    SSLErrorHandler --> FileAccess
    SSLErrorHandler --> JSEnabled
    SSLErrorHandler --> ContentAccess
    SSLErrorHandler --> DOMStorage
```

Sources: [README.md:182-184]()

The WebView analysis capabilities allow:

1. **JavaScript bridge monitoring** - Identifies JavaScript interfaces that could lead to code execution vulnerabilities
2. **URL loading analysis** - Monitors URLs loaded in WebViews to detect potential phishing or navigation to malicious sites
3. **SSL error handling** - Detects improper SSL error handling that could enable man-in-the-middle attacks
4. **WebView configuration analysis** - Examines security-relevant WebView settings

This capability is particularly useful for analyzing hybrid applications and applications that display web content, as WebViews often introduce unique security challenges.

Sources: [README.md:123-124]()

## Encryption Monitoring

Medusa provides capabilities for monitoring encryption processes in applications, allowing security researchers to extract keys, initialization vectors, and data being encrypted or decrypted.

```mermaid
flowchart TD
    subgraph "Encryption Monitoring System"
        EncryptionModule["Encryption Monitoring Module"]
        KeyExtraction["Cryptographic Key Extraction"]
        IVCapture["Initialization Vector Capture"]
        AlgorithmDetection["Encryption Algorithm Detection"]
    end

    subgraph "Monitored Cryptographic APIs"
        AndroidCrypto["Android Crypto APIs"]
        BouncyCastle["BouncyCastle Library"]
        JavaCrypto["Java Cryptography APIs"]
        NativeCrypto["Native Cryptographic Functions"]
        KeyStore["Android KeyStore"]
    end

    subgraph "Monitored Operations"
        Encrypt["Encryption Operations"]
        Decrypt["Decryption Operations"]
        Sign["Signature Operations"]
        Verify["Verification Operations"]
        KeyGen["Key Generation"]
    end

    EncryptionModule --> KeyExtraction
    EncryptionModule --> IVCapture
    EncryptionModule --> AlgorithmDetection
    
    KeyExtraction --> AndroidCrypto
    KeyExtraction --> BouncyCastle
    KeyExtraction --> JavaCrypto
    KeyExtraction --> NativeCrypto
    KeyExtraction --> KeyStore
    
    IVCapture --> AndroidCrypto
    IVCapture --> BouncyCastle
    IVCapture --> JavaCrypto
    
    AlgorithmDetection --> AndroidCrypto
    AlgorithmDetection --> BouncyCastle
    AlgorithmDetection --> JavaCrypto
    AlgorithmDetection --> NativeCrypto
    
    AndroidCrypto --> Encrypt
    AndroidCrypto --> Decrypt
    AndroidCrypto --> Sign
    AndroidCrypto --> Verify
    AndroidCrypto --> KeyGen
    
    BouncyCastle --> Encrypt
    BouncyCastle --> Decrypt
    BouncyCastle --> Sign
    BouncyCastle --> Verify
    
    JavaCrypto --> Encrypt
    JavaCrypto --> Decrypt
    JavaCrypto --> Sign
    JavaCrypto --> Verify
    JavaCrypto --> KeyGen
    
    NativeCrypto --> Encrypt
    NativeCrypto --> Decrypt
```

Sources: [README.md:120-121]()

The encryption monitoring capabilities allow:

1. **Key extraction** - Capture cryptographic keys used by the application
2. **IV capture** - Extract initialization vectors for encryption operations
3. **Algorithm detection** - Identify encryption algorithms in use
4. **Monitoring of encryption/decryption operations** - Observe data being encrypted or decrypted

This capability is particularly useful for security assessments where understanding the cryptographic implementation is critical, such as:
- Verifying proper implementation of encryption algorithms
- Identifying weak cryptographic practices
- Finding hardcoded cryptographic keys
- Analyzing custom encryption routines

Sources: [README.md:120-121]()

## File System Monitoring

Medusa provides capabilities for monitoring file system operations performed by applications, which is essential for understanding data storage patterns and identifying potential security issues related to file handling.

```mermaid
flowchart TD
    subgraph "File System Monitoring System"
        FileMonitorModule["File System Monitoring Module"]
        ContentProviderMonitor["Content Provider Monitor"]
        FileOperationsHooks["File Operations Hooks"]
    end

    subgraph "Monitored File Operations"
        Read["File Read Operations"]
        Write["File Write Operations"]
        Delete["File Delete Operations"]
        Create["File Creation"]
        Access["File Access Checks"]
    end

    subgraph "Monitored APIs"
        JavaIO["Java IO API"]
        AndroidFile["Android File API"]
        NIO["Java NIO API"]
        SAF["Storage Access Framework"]
        ContentProvider["Content Providers"]
    end

    subgraph "Security Analysis"
        SensitiveData["Sensitive Data Storage"]
        InsecurePermissions["Insecure File Permissions"]
        ExternalStorage["External Storage Usage"]
        DirectoryTraversal["Directory Traversal Checks"]
    end

    FileMonitorModule --> FileOperationsHooks
    FileMonitorModule --> ContentProviderMonitor
    
    FileOperationsHooks --> JavaIO
    FileOperationsHooks --> AndroidFile
    FileOperationsHooks --> NIO
    FileOperationsHooks --> SAF
    
    ContentProviderMonitor --> ContentProvider
    
    JavaIO --> Read
    JavaIO --> Write
    JavaIO --> Delete
    JavaIO --> Create
    
    AndroidFile --> Read
    AndroidFile --> Write
    AndroidFile --> Delete
    AndroidFile --> Create
    AndroidFile --> Access
    
    NIO --> Read
    NIO --> Write
    NIO --> Access
    
    SAF --> Read
    SAF --> Write
    SAF --> Delete
    SAF --> Create
    
    ContentProvider --> Read
    ContentProvider --> Write
    ContentProvider --> Delete
    ContentProvider --> Create
    
    Read --> SensitiveData
    Write --> SensitiveData
    Access --> InsecurePermissions
    
    Write --> ExternalStorage
    Read --> ExternalStorage
    
    Read --> DirectoryTraversal
    Write --> DirectoryTraversal
```

Sources: [README.md:122](), [README.md:186-188]()

The file system monitoring capabilities allow:

1. **File operation tracking** - Monitor file reads, writes, creations, and deletions
2. **Content provider monitoring** - Track access to content providers
3. **File permission analysis** - Identify insecure file permissions
4. **Sensitive data detection** - Identify sensitive data being written to files

This capability is particularly useful for:
- Identifying insecure storage of sensitive information
- Detecting improper file permissions
- Monitoring access to system or third-party files
- Understanding application data storage patterns

Sources: [README.md:122](), [README.md:186-188]()

## Cross-Platform Support

Medusa provides security testing capabilities for both Android and iOS platforms, with specialized components for each platform.

```mermaid
flowchart TD
    subgraph "Cross-Platform Architecture"
        CoreFramework["Medusa Core Framework"]
        AndroidComponent["Android-Specific Components"]
        iOSComponent["iOS-Specific Components"]
        FridaEngine["Frida Instrumentation Engine"]
    end

    subgraph "Android Components"
        medusapy["medusa.py"]
        mangopy["mango.py"]
        AndroidModules["Android Modules (.med)"]
        AndroidHooks["Android-Specific Hooks"]
    end

    subgraph "iOS Components"
        medusaiOS["medusa_ios.py"]
        iOSModules["iOS Modules (.imed)"]
        iOSHooks["iOS-Specific Hooks"]
    end

    subgraph "Common Components"
        ModuleManager["Module Manager"]
        JScriptCompiler["JavaScript Compiler"]
        FridaSessionHandler["Frida Session Handler"]
        NativeCodeAnalysis["Native Code Analysis"]
    end

    CoreFramework --> FridaEngine
    CoreFramework --> AndroidComponent
    CoreFramework --> iOSComponent
    CoreFramework --> CommonComponents
    
    AndroidComponent --> medusapy
    AndroidComponent --> mangopy
    AndroidComponent --> AndroidModules
    AndroidComponent --> AndroidHooks
    
    iOSComponent --> medusaiOS
    iOSComponent --> iOSModules
    iOSComponent --> iOSHooks
    
    CommonComponents --> ModuleManager
    CommonComponents --> JScriptCompiler
    CommonComponents --> FridaSessionHandler
    CommonComponents --> NativeCodeAnalysis
```

Sources: [medusa.py:1-84](), [medusa_ios.py:1-60]()

The cross-platform support allows security researchers to apply similar testing methodologies across different mobile platforms while addressing platform-specific security concerns. Key differences include:

1. **Platform-specific modules**:
   - Android modules use the `.med` extension
   - iOS modules use the `.imed` extension

2. **Different core scripts**:
   - `medusa.py` for Android analysis
   - `medusa_ios.py` for iOS analysis

3. **Platform-specific hooks**:
   - Android-specific hooks target Java/Kotlin APIs
   - iOS-specific hooks target Objective-C/Swift APIs

Despite these differences, Medusa maintains a consistent approach to security testing across platforms, using Frida as the underlying instrumentation engine for both Android and iOS applications.

Sources: [medusa.py:41-54](), [medusa_ios.py:42-54]()

## Summary

Medusa provides a comprehensive suite of security testing capabilities for mobile applications, covering network security, code behavior analysis, privacy concerns, and data storage. These capabilities enable security researchers to:

1. **Bypass security controls** - SSL pinning bypass, root detection bypass
2. **Monitor sensitive operations** - Encryption, file access, network communications
3. **Analyze application behavior** - Intent monitoring, API usage tracking, native code analysis
4. **Detect privacy issues** - Spyware detection, permission usage monitoring
5. **Identify vulnerabilities** - Insecure data storage, weak encryption, WebView vulnerabilities

The modular architecture of Medusa allows these capabilities to be used individually or in combination, providing flexible and powerful security testing options for both Android and iOS applications.

For information about specific security testing modules, see [SSL Pinning Bypass](#4.1), [Intent and URI Monitoring](#4.2), [Spyware Detection](#4.3), [WebView Analysis](#4.4), [JNI and Native Code Analysis](#4.5), [Encryption Monitoring](#4.6), and [File System Monitoring](#4.7).

Sources: [README.md:113-137](), [medusa.py:30-42]()

---

