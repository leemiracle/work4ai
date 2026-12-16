<!-- source: DeepWiki mcp.deepwiki.com · repo Fuzion24/JustTrustMe · page 7 Testing · fetched 2026-11-16 -->

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/androidTest/java/me/trust/just/justtrustme/ApplicationTest.java](app/src/androidTest/java/me/trust/just/justtrustme/ApplicationTest.java)
- [app/src/main/java/just/trust/me/Main.java](app/src/main/java/just/trust/me/Main.java)

</details>



This page documents methods and procedures for testing the JustTrustMe module to ensure it correctly bypasses SSL/TLS certificate validation in Android applications. For information on how the module's hooks are implemented, see [SSL/TLS Validation Bypass Architecture](#2).

## Testing Prerequisites

Before testing JustTrustMe, ensure you have the following prerequisites configured:

- Android device or emulator with root access
- Xposed Framework installed and activated
- JustTrustMe module installed and enabled in Xposed Installer
- Test application(s) that use SSL/TLS certificate validation
- Network traffic interceptor (such as Burp Suite, Charles Proxy, or mitmproxy)

Sources: [app/src/main/java/just/trust/me/Main.java:64-66]()

## Testing Architecture Overview

The following diagram illustrates the overall architecture for testing the JustTrustMe module:

```mermaid
flowchart TD
    subgraph "Testing Environment"
        A["Test Android Device"]
        B["Proxy Server (Burp Suite/Charles)"]
        C["Test Applications"]
        D["Log Monitoring (Logcat)"]
    end
    
    subgraph "JustTrustMe Components"
        E["Main.handleLoadPackage()"]
        F["SSL/TLS Hooks"]
        G["Custom Trust Implementations"]
    end
    
    A --> C
    C --> F
    F --> G
    E --> F
    A <--> B
    A --> D
    D --> |"Verify Log Messages"| E
    
    class E,F,G implementation;
    classDef implementation fill:#fff,stroke:#000;
```

Sources: [app/src/main/java/just/trust/me/Main.java:69-327]()

## Installation Verification

To verify that JustTrustMe is properly installed and functioning, check for the following indicators:

1. **Xposed Installer Status**: Ensure JustTrustMe appears as "Active" in Xposed Installer
2. **Log Output**: Monitor logcat for JustTrustMe's initialization messages

```mermaid
sequenceDiagram
    participant User
    participant Xposed as "Xposed Installer"
    participant JTM as "JustTrustMe Module"
    participant LogCat as "Android Logcat"
    
    User->>Xposed: Enable JustTrustMe module
    User->>Xposed: Reboot device
    Xposed->>JTM: Load module
    JTM->>LogCat: Log initialization ("Hooking...")
    User->>LogCat: Verify logs for "JustTrustMe" tag
    Note over User,LogCat: Check for messages like<br>"Hooking TrustManagerFactory.getTrustManagers()"
```

Use the following commands to monitor JustTrustMe's initialization logs:

```
adb logcat -s "JustTrustMe"
```

Look for messages like:
- `Hooking DefaultHTTPClient for: [package]`
- `Hooking TrustManagerFactory.getTrustManagers() for: [package]`
- `Hooking WebViewClient.onReceivedSslError(...) for: [package]`

Sources: [app/src/main/java/just/trust/me/Main.java:66-327]()

## Testing Certificate Bypass Functionality

### Component Testing Map

The following diagram maps the testing points to corresponding code components in the JustTrustMe module:

```mermaid
graph TD
    subgraph "Testing Categories"
        A["Core Android SSL/TLS Testing"]
        B["WebView Testing"]
        C["Third-Party Library Testing"]
    end
    
    subgraph "Code Components"
        D["TrustManagerFactory Hooks"]
        E["SSLContext Hooks"]
        F["WebViewClient Hooks"]
        G["OkHttp Hooks"]
        H["Apache HttpClient Hooks"]
        I["xUtils Hooks"]
    end
    
    A --> D
    A --> E
    B --> F
    C --> G
    C --> H
    C --> I
    
    D --> |"Lines 179-193"| J["Main.java"]
    E --> |"Lines 234-244"| J
    F --> |"Lines 217-231"| J
    G --> |"Lines 447-556"| J
    H --> |"Lines 76-172"| J
    I --> |"Lines 424-444"| J
```

Sources: [app/src/main/java/just/trust/me/Main.java:76-556]()

### Testing Core Android SSL/TLS Hooks

To test that JustTrustMe correctly hooks into core Android SSL/TLS validation components:

1. Configure a proxy server with a self-signed certificate
2. Set up Android device to use this proxy
3. Run an application that uses standard Android SSL/TLS libraries
4. Verify that the application connects without certificate errors

**Verification points:**

| Hook Target | Location in Code | Expected Behavior |
|-------------|------------------|-------------------|
| `TrustManagerFactory.getTrustManagers()` | [Main.java:179-193]() | Returns a custom trust manager that always verifies certificates |
| `SSLContext.init()` | [Main.java:234-244]() | Replaces trust managers with custom implementations |
| `HttpsURLConnection` methods | [Main.java:196-209]() | Prevents setting legitimate verifiers |

Sources: [app/src/main/java/just/trust/me/Main.java:179-244]()

### Testing WebView Hooks

To test WebView certificate validation bypass:

1. Create or use an app with WebView components
2. Direct the WebView to an HTTPS site with an invalid certificate
3. Verify that the page loads without certificate errors

**Verification points:**

| Hook Target | Location in Code | Expected Behavior |
|-------------|------------------|-------------------|
| `WebViewClient.onReceivedSslError()` | [Main.java:217-224]() | Calls `proceed()` on the `SslErrorHandler` |
| `WebViewClient.onReceivedError()` | [Main.java:230-231]() | Does nothing, ignoring the error |

Sources: [app/src/main/java/just/trust/me/Main.java:217-231]()

### Testing Third-Party Library Hooks

#### OkHttp Testing

To test OkHttp certificate validation bypass:

1. Use an app that implements OkHttp for network requests
2. Configure a proxy with an invalid certificate
3. Monitor the network requests to verify successful connections

**Verification points:**

| OkHttp Version | Hook Target | Location in Code | Expected Behavior |
|----------------|-------------|------------------|-------------------|
| 2.x | `CertificatePinner.check()` | [Main.java:456-467]() | Always returns true |
| 3.x | `CertificatePinner.check()` | [Main.java:477-483]() | Does nothing |
| 3.x | `OkHostnameVerifier.verify()` | [Main.java:492-502]() | Always returns true |
| 4.2.0+ | `CertificatePinner.check$okhttp()` | [Main.java:532-537]() | Does nothing |

Sources: [app/src/main/java/just/trust/me/Main.java:447-556]()

#### Apache HttpClient Testing

To test Apache HttpClient certificate validation bypass:

1. Use an app that implements Apache HttpClient
2. Configure a proxy with an invalid certificate
3. Monitor network requests to verify successful connections

**Verification points:**

| Hook Target | Location in Code | Expected Behavior |
|-------------|------------------|-------------------|
| `DefaultHttpClient` constructors | [Main.java:80-113]() | Replace connection manager with custom implementation |
| `SSLSocketFactory` | [Main.java:129-165]() | Replace with custom implementation that trusts all certificates |
| `isSecure()` | [Main.java:173]() | Does nothing, allowing connections to be considered secure |

Sources: [app/src/main/java/just/trust/me/Main.java:76-173]()

#### xUtils Testing

To test xUtils certificate validation bypass:

1. Use an app that implements xUtils for network requests
2. Configure a proxy with an invalid certificate
3. Monitor network requests to verify successful connections

**Verification points:**

| Hook Target | Location in Code | Expected Behavior |
|-------------|------------------|-------------------|
| `RequestParams.setSslSocketFactory()` | [Main.java:428-434]() | Replaces with empty SSL factory |
| `RequestParams.setHostnameVerifier()` | [Main.java:435-441]() | Replaces with custom verifier that always returns true |

Sources: [app/src/main/java/just/trust/me/Main.java:424-444]()

## Testing Process Flow

The following diagram illustrates the process flow for testing each component:

```mermaid
flowchart LR
    A["Configure Proxy<br>with Invalid Cert"] --> B["Setup Test App"]
    B --> C["Install JustTrustMe"]
    C --> D["Enable Module<br>in Xposed"]
    D --> E["Reboot Device"]
    E --> F["Run Test App"]
    F --> G["Execute Network Request"]
    G --> H["Monitor Logcat"]
    G --> I["Inspect Proxy Traffic"]
    H & I --> J["Verify Successful<br>Connection"]
    
    subgraph "Verification Types"
        K["Core Android SSL/TLS"]
        L["WebView"]
        M["Third-Party Libraries"]
    end
    
    J --> K & L & M
```

Sources: [app/src/main/java/just/trust/me/Main.java:69-556]()

## Troubleshooting

If testing shows that certificate validation is still occurring despite JustTrustMe being installed, check the following:

1. **Xposed Module Status**: Ensure the module is properly enabled and the device has been rebooted
2. **Log Messages**: Check logcat for any error messages from JustTrustMe
3. **App-Specific Issues**: Some apps may implement certificate validation methods not hooked by JustTrustMe
4. **Android Version Compatibility**: Verify JustTrustMe works with your Android version

**Common Issues and Solutions:**

| Issue | Possible Cause | Solution |
|-------|----------------|----------|
| Module not hooking app | Multi-dex app structure | Check logs to see if multi-dex support is working [Main.java:246-261]() |
| SSL errors in WebView | Custom WebViewClient implementation | Verify WebView hooks are being applied [Main.java:217-231]() |
| OkHttp still validating | Newer OkHttp version | Check if the appropriate version hook is missing [Main.java:447-556]() |
| Module shows in logs but not working | Custom trust implementation | App may be using a validation method not currently hooked |

Sources: [app/src/main/java/just/trust/me/Main.java:246-261](), [app/src/main/java/just/trust/me/Main.java:217-231](), [app/src/main/java/just/trust/me/Main.java:447-556]()

## Testing Tools

For effective testing of JustTrustMe, the following tools are recommended:

1. **Proxy Tools**:
   - Burp Suite
   - Charles Proxy
   - mitmproxy

2. **Monitoring Tools**:
   - Android Logcat
   - Xposed Log

3. **Test Applications**:
   - SSLTest (custom app that tests various SSL validation methods)
   - Various banking or security-focused apps that implement certificate pinning

Sources: [app/src/main/java/just/trust/me/Main.java:64-683]()