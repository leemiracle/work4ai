<!-- source: DeepWiki mcp.deepwiki.com · repo httptoolkit/frida-interception-and-unpinning · page 8 Advanced Usage · fetched 2026-11-16 -->

# Advanced Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [android/android-certificate-unpinning-fallback.js](android/android-certificate-unpinning-fallback.js)
- [config.js](config.js)

</details>



This document covers advanced techniques, customization options, and troubleshooting for the Frida interception and unpinning scripts. It assumes you've already completed the basic setup as described in the [Overview](#1) and [Setup and Configuration](#2) pages.

## Selective Script Usage

While the basic setup demonstrates using all scripts together, you can selectively load specific scripts to achieve targeted functionality based on your requirements.

### Script Dependencies

```mermaid
flowchart TB
    subgraph "Core"
        config["config.js"] --> native_tls["native-tls-hook.js"]
        config --> native_connect["native-connect-hook.js"]
    end
    
    subgraph "Android"
        native_connect --> android_proxy["android-proxy-override.js"]
        config --> android_cert["android-system-certificate-injection.js"]
        config --> android_unpin["android-certificate-unpinning.js"]
        android_unpin --> android_fallback["android-certificate-unpinning-fallback.js"]
    end
    
    subgraph "iOS"
        config --> ios_connect["ios-connect-hook.js"]
        ios_connect --> native_connect
    end
    
    classDef mandatory fill:#f5f5f5,stroke:#333
    class config mandatory
```

Sources: [README.md:61-108](), [config.js:1-199]()

### Common Script Combinations

| Scenario | Recommended Scripts | Notes |
|----------|---------------------|-------|
| Certificate unpinning only | `config.js`, `android-certificate-unpinning.js` | When proxy configuration is handled separately |
| Minimal Android interception | `config.js`, `native-connect-hook.js`, `android-proxy-override.js` | Basic traffic redirection without unpinning |
| iOS interception without BoringSSL | `config.js`, `ios-connect-hook.js`, `native-connect-hook.js` | For apps not using BoringSSL |
| Full Android with selective fallback | All Android scripts except `android-certificate-unpinning-fallback.js` | When auto-patching might cause issues |

Sources: [README.md:74-81]()

## Advanced Configuration Options

The `config.js` file contains several configuration options beyond the basic ones covered in the setup guide.

### Non-HTTP Traffic Exclusion

You can exclude specific ports from being redirected by the native connect hook:

```mermaid
flowchart LR
    A["Mobile App"] --> B{"Port Check"}
    B -->|"Port in IGNORED_NON_HTTP_PORTS"| C["Direct Connection"]
    B -->|"Other ports"| D["Redirected to Proxy"]
    
    style B stroke-width:2px
```

Configure this by adding port numbers to the `IGNORED_NON_HTTP_PORTS` array in `config.js`:

Sources: [config.js:27-33]()

### Dynamic Module Loading

The configuration system includes a sophisticated module loading mechanism that waits for specific libraries to be loaded before applying hooks:

```mermaid
flowchart TD
    subgraph "Module Loading System"
        A["waitForModule()"] --> B{"Module Already Loaded?"}
        B -->|"Yes"| C["Call Callback Immediately"]
        B -->|"No"| D["Register Callback for Later"]
        D --> E["Monitor dlopen() Calls"]
        E --> F{"Target Module Loaded?"}
        F -->|"Yes"| G["Call Registered Callback"]
        F -->|"No"| E
    end
```

Sources: [config.js:154-199]()

## Customizing Certificate Handling

### Certificate Format Conversion

The scripts include utility functions to convert certificates between formats:

```mermaid
flowchart LR
    A["PEM Certificate"] -->|"pemToDer()"| B["DER Binary"]
    C["Base64 String"] -->|"decodeBase64()"| D["Raw Bytes"]
```

These functions are defined in `config.js` and can be reused in your own custom scripts:

Sources: [config.js:80-152]()

## Platform-Specific Advanced Techniques

### Android Fallback Unpinning

For heavily obfuscated Android apps, the fallback unpinning system provides an automatic patching mechanism:

```mermaid
sequenceDiagram
    participant App as "Mobile App"
    participant Fallback as "Fallback Unpinning"
    participant TLS as "TLS Libraries"
    
    App->>TLS: First HTTPS Request
    TLS->>Fallback: Throws SSLPeerUnverifiedException
    Fallback->>Fallback: Identify Throwing Method
    Fallback->>Fallback: Generate Dynamic Patch
    Note over Fallback: Apply patch based on method signature
    App->>TLS: Subsequent HTTPS Requests
    TLS->>App: Success (Bypassed)
```

The fallback system works by:

1. Monitoring for specific TLS-related exceptions
2. Analyzing the stack trace to identify the method causing the exception
3. Dynamically generating and applying a patch based on the method signature

Sources: [android/android-certificate-unpinning-fallback.js:10-42](), [android/android-certificate-unpinning-fallback.js:110-220]()

### Automatic Method Detection

The fallback system can automatically detect and patch:

| Method Type | Detection Technique | Patching Approach |
|-------------|---------------------|-------------------|
| OkHttp certificate check | Error message pattern matching | Return void |
| Appmattus OkHttp interceptor | Argument type analysis | Forward request to chain |
| X509TrustManager implementations | Interface assignment check | Delegate to default trust manager |

Sources: [android/android-certificate-unpinning-fallback.js:42-108](), [android/android-certificate-unpinning-fallback.js:222-234]()

## Troubleshooting Common Issues

### Diagnosing Certificate Problems

If you're encountering certificate-related issues:

1. Enable `DEBUG_MODE` in `config.js` to get detailed logging:
   ```javascript
   const DEBUG_MODE = true;
   ```

2. Look for specific exception patterns in the logs:
   - `SSLPeerUnverifiedException` indicates certificate pinning
   - `CertificateException` suggests general certificate trust issues

3. Monitor the fallback auto-patcher output for unsupported pinning mechanisms:
   ```
   !!! --- Unexpected TLS failure --- !!!
   ```

Sources: [config.js:24-25](), [android/android-certificate-unpinning-fallback.js:113-131]()

### Testing IP Connectivity

Use the included IP connectivity testing utility to verify network connectivity:

```mermaid
flowchart TD
    A["test-ip-connectivity.js"] --> B["Test Multiple IP Addresses"]
    B --> C{"Connection Successful?"}
    C -->|"Yes"| D["Report First Working IP"]
    C -->|"No"| E["Try Next IP"]
    E --> C
```

This is particularly useful when you're not sure which IP address the device should use to reach your proxy server.

Sources: [README.md:138-143]()

## Advanced Hooking Techniques

### Targeting Specific Libraries

For more targeted interception, you can modify the hooks to apply only to specific libraries instead of all TLS connections:

```mermaid
flowchart TB
    subgraph "Selective Hooking"
        A["Identify Target Library"] --> B["Use waitForModule()"]
        B --> C["Apply Specific Hooks"]
        C --> D["Monitor for Success/Failure"]
    end
```

By using the `waitForModule` function, you can ensure hooks are only applied when the target library is loaded:

Sources: [config.js:154-172]()

### Custom Certificate Verification

To implement custom certificate verification rules rather than simply bypassing all checks:

1. Create a custom X509TrustManager implementation
2. Apply selective verification logic
3. Use it in hooks instead of the default trust-all implementation

This allows for more granular control over which certificates are accepted.

Sources: [android/android-certificate-unpinning-fallback.js:175-197]()

## Security Considerations

When using these scripts, be aware of the security implications:

1. **Scope control**: Consider using selective script loading to minimize the security impact
2. **Temporary privileges**: Apply hooks only when needed and remove them afterwards
3. **Data sensitivity**: Be cautious with the intercepted data, as it may contain sensitive information

## Known Limitations

- The fallback unpinning system requires at least one initial request failure before applying patches
- Some heavily obfuscated apps may require manual analysis and custom hooks
- Network Framework interception on iOS may not capture all traffic types
- The scripts primarily target HTTPS traffic; other encrypted protocols may require additional hooks

Sources: [android/android-certificate-unpinning-fallback.js:16-19](), [README.md:16-18]()