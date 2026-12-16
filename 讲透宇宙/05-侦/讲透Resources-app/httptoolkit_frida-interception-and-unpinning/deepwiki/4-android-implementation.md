<!-- source: DeepWiki mcp.deepwiki.com · repo httptoolkit/frida-interception-and-unpinning · page 4 Android Implementation · fetched 2026-11-16 -->

# Android Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [android/android-certificate-unpinning-fallback.js](android/android-certificate-unpinning-fallback.js)
- [android/android-certificate-unpinning.js](android/android-certificate-unpinning.js)
- [android/android-proxy-override.js](android/android-proxy-override.js)
- [android/android-system-certificate-injection.js](android/android-system-certificate-injection.js)

</details>



This page provides an overview of the Android-specific components in the Frida interception and unpinning system. These components work together to intercept HTTPS traffic on Android by overriding proxy settings, injecting certificates into the system trust store, and bypassing certificate pinning techniques. For information about the core, platform-agnostic components, see [Core Components](#3).

## Overview

The Android implementation consists of four primary components:

1. **Proxy Override** - Forces all traffic through the configured proxy
2. **System Certificate Injection** - Adds the intercept certificate to the system trust store
3. **Certificate Unpinning** - Disables various certificate pinning implementations
4. **Fallback Certificate Unpinning** - Dynamically handles unknown certificate validation methods

These components can be used together or individually, depending on the interception requirements. When used together, they provide a comprehensive solution for intercepting encrypted HTTPS traffic from Android applications, even when certificate pinning is employed.

```mermaid
flowchart TD
    subgraph "Android Implementation Components"
        A["android-proxy-override.js"] --> |"Routes traffic to proxy"| P("Proxy Redirection")
        B["android-system-certificate-injection.js"] --> |"Injects certificate"| T("Trust Store Modification")
        C["android-certificate-unpinning.js"] --> |"Disables known pinning"| U("Certificate Unpinning")
        D["android-certificate-unpinning-fallback.js"] --> |"Handles unknowns"| F("Dynamic Certificate Exception Handling")
    end

    P --> |"Sends traffic to"| PROXY["Configured Proxy (PROXY_HOST:PROXY_PORT)"]
    T --> |"Trusts"| CERT["Certificate (CERT_PEM)"]
    U --> |"Patches"| LIBS["Common Libraries (OkHttp, Trustkit, etc)"]
    F --> |"Monitors and patches"| ERRORS["Certificate Validation Errors"]

    PROXY --> |"Intercepts"| TRAFFIC["HTTPS Traffic"]
    CERT --> |"Enables"| MITM["TLS Interception"]
    LIBS --> |"Allows"| MITM
    ERRORS --> |"Auto-fixes"| MITM
```

Sources: [README.md:111-114](), [android/android-proxy-override.js:1-21](), [android/android-system-certificate-injection.js:1-21](), [android/android-certificate-unpinning.js:1-24](), [android/android-certificate-unpinning-fallback.js:1-25]()

## Android Proxy Override

The proxy override component ensures all HTTP and HTTPS traffic from the application is routed through the specified proxy. This is implemented at multiple levels to maximize coverage:

1. **System Properties** - Sets Java system properties used by networking APIs
2. **ConnectivityManager** - Overrides the default proxy at the Android system level
3. **ProxySelector** - Intercepts all proxy selection decisions in the application

```mermaid
flowchart LR
    subgraph "android-proxy-override.js"
        SP["System Properties"]
        CM["ConnectivityManager"]
        PS["ProxySelector"]
    end

    SP -->|"Sets"| SYS_PROPS["http.proxyHost
                            http.proxyPort
                            https.proxyHost
                            https.proxyPort"]
    
    CM -->|"Returns"| PROXY_INFO["ProxyInfo(PROXY_HOST, PROXY_PORT, '')"]
    
    PS -->|"Rewrites all implementations of"| SELECT["select()"]
    
    SELECT -->|"Returns"| PROXY_LIST["Collections.singletonList(proxy)"]
    
    NET["Network Requests"] -->|"Use"| SYS_PROPS
    NET -->|"Query"| CM
    NET -->|"Call"| PS
    
    SYS_PROPS -->|"Direct to"| PROXY["Proxy Server"]
    PROXY_INFO -->|"Direct to"| PROXY
    PROXY_LIST -->|"Direct to"| PROXY
```

Sources: [android/android-proxy-override.js:22-97]()

The proxy override component implements protection against applications trying to reset or modify proxy settings. System properties related to proxy configuration are monitored, and any attempts to change them are blocked to maintain the interception proxy settings.

## System Certificate Injection

This component injects the intercepting certificate into Android's system trust store, enabling successful validation of HTTPS connections through the proxy without modifying application code.

```mermaid
flowchart TD
    subgraph "android-system-certificate-injection.js"
        PC["Parse Certificate"]
        TCI["Modify TrustedCertificateIndex"]
    end
    
    CERT_PEM["CERT_PEM from config.js"] -->|"Input"| PC
    PC -->|"Creates"| X509["X.509 Certificate"]
    
    X509 -->|"Injected into"| TCI
    
    TCI -->|"Hooks"| INIT["$init() Constructor"]
    TCI -->|"Hooks"| RESET["reset() Method"]
    
    INIT -->|"Automatically adds certificate during"| CACHE_INIT["Trust Cache Initialization"]
    RESET -->|"Re-adds certificate after"| CACHE_RESET["Trust Cache Reset"]
    
    subgraph "Target Classes"
        C1["com.android.org.conscrypt.TrustedCertificateIndex"]
        C2["org.conscrypt.TrustedCertificateIndex"]
        C3["org.apache.harmony.xnet.provider.jsse.TrustedCertificateIndex"]
    end
    
    TCI -->|"Modifies"| C1
    TCI -->|"Modifies"| C2
    TCI -->|"Modifies"| C3
```

Sources: [android/android-system-certificate-injection.js:22-88]()

The system certificate injection works by directly modifying the TrustedCertificateIndex classes, which are used by Conscrypt (Android's TLS implementation) to cache trusted certificates. By injecting the certificate early in the application lifecycle, this ensures that all TLS connections will trust the certificate by default, without requiring changes to individual TLS client implementations.

## Certificate Unpinning

Certificate pinning is a security technique used by applications to validate specific certificates rather than trusting the entire system certificate store. The certificate unpinning component disables these checks in common libraries and frameworks to allow interception.

```mermaid
flowchart TD
    subgraph "android-certificate-unpinning.js"
        PINNING_FIXES["PINNING_FIXES Dictionary"]
        HOOK_LOGIC["Hook Application Logic"]
    end
    
    PINNING_FIXES -->|"Defines patches for"| LIBRARIES["Multiple Library Implementations"]
    
    subgraph "Target Libraries"
        direction LR
        L1["Native HttpsURLConnection"]
        L2["Native SSLContext"]
        L3["OkHttp v3"]
        L4["SquareUp OkHttp"]
        L5["Trustkit"]
        L6["Appcelerator"]
        L7["PhoneGap/Cordova"]
        L8["IBM WorkLight"]
        L9["Netty"]
        L10["Appmattus Cert Transparency"]
    end
    
    HOOK_LOGIC -->|"Dynamically applies patches to"| LIBRARIES
    
    LIBRARIES -->|"Uses"| PATCH_METHODS["Patch Methods:
                                        NO_OP
                                        RETURN_TRUE
                                        CHECK_OUR_TRUST_MANAGER_ONLY"]
    
    CERT["Custom X509TrustManager"] -->|"Built with"| CERT_PEM["CERT_PEM from config.js"]
    CERT -->|"Used by"| PATCH_METHODS
```

Sources: [android/android-certificate-unpinning.js:26-539]()

The certificate unpinning component implements a declarative approach to handling multiple certificate pinning techniques. It defines a comprehensive set of patches in the `PINNING_FIXES` object, which maps class names to method modifications. For each class, the relevant methods are identified and replaced with implementations that allow the custom certificate to pass validation.

Key strategies for unpinning include:
- Replacing validation methods with no-operation (`NO_OP`) functions
- Forcing validation methods to return `true`
- Replacing certificate checkers with a custom implementation that trusts the provided certificate

## Fallback Certificate Unpinning

The fallback unpinning mechanism serves as a safety net for handling certificate pinning techniques that are unknown or obfuscated. It monitors for certificate validation exceptions and dynamically generates patches for the methods that triggered them.

```mermaid
flowchart TD
    subgraph "android-certificate-unpinning-fallback.js" 
        HOOK["Hook TLS Exceptions"]
        DETECT["Detect Validation Failures"]
        ANALYZE["Analyze Stack Trace"]
        PATCH["Generate Dynamic Patch"]
    end
    
    HOOK -->|"Monitors"| EXCEPTIONS["SSLPeerUnverifiedException
                                    CertificateException"]
    
    EXCEPTIONS -->|"Triggers"| DETECT
    DETECT -->|"Extracts"| ERROR_MSG["Error Message"]
    DETECT -->|"Examines"| ANALYZE
    
    ANALYZE -->|"Identifies"| FAILING_CLASS["Failing Class"]
    ANALYZE -->|"Identifies"| FAILING_METHOD["Failing Method"]
    
    FAILING_CLASS -->|"Input to"| PATCH
    FAILING_METHOD -->|"Input to"| PATCH
    
    PATCH -->|"Creates"| PATCHED_METHOD["Patched Method Implementation"]
    
    subgraph "Recognition Patterns"
        P1["OkHttp Check Method"]
        P2["Appmattus OkHttp Intercept Method"]
        P3["X509TrustManager"]
    end
    
    ERROR_MSG -->|"Matched against"| P1
    ERROR_MSG -->|"Matched against"| P2
    FAILING_CLASS -->|"Matched against"| P3
    
    P1 -->|"Determines"| PATCH_TYPE["Patch Type"]
    P2 -->|"Determines"| PATCH_TYPE
    P3 -->|"Determines"| PATCH_TYPE
    
    PATCH_TYPE -->|"Informs"| PATCH
```

Sources: [android/android-certificate-unpinning-fallback.js:27-242]()

The fallback certificate unpinning mechanism works as follows:

1. **Exception Monitoring**: Hooks into TLS certificate exceptions (`SSLPeerUnverifiedException` and `CertificateException`).
2. **Error Analysis**: When an exception is thrown, extracts the error message and analyzes the stack trace to identify the source of the validation failure.
3. **Pattern Recognition**: Attempts to recognize the failing method based on signature patterns:
   - OkHttp certificate pinning checks
   - Appmattus certificate transparency interceptors
   - X509TrustManager implementations
4. **Dynamic Patching**: Generates and applies appropriate patches based on the recognized pattern.

The fallback mechanism is designed to handle the first failure but patch subsequent validation attempts, making it particularly useful for heavily obfuscated applications where standard unpinning techniques fail.

## Execution Flow

The following diagram illustrates how the Android implementation components work together in a typical HTTPS interception scenario:

```mermaid
sequenceDiagram
    participant App as "Android App"
    participant Proxy as "Proxy Override"
    participant Cert as "System Certificate Injection"
    participant Unpin as "Certificate Unpinning"
    participant Fallback as "Fallback Unpinning"
    participant Interceptor as "Proxy Interceptor"
    participant Server as "Remote Server"
    
    Note over App,Server: Initialization Phase
    Cert->>Cert: Inject certificate into TrustedCertificateIndex
    Unpin->>Unpin: Hook known pinning libraries
    Proxy->>Proxy: Override system proxy settings
    Fallback->>Fallback: Hook certificate exceptions
    
    Note over App,Server: Connection Phase
    App->>App: Initiate HTTPS request
    App->>Proxy: Get proxy configuration
    Proxy->>App: Return PROXY_HOST:PROXY_PORT
    App->>Interceptor: Send request via proxy
    
    Note over App,Server: TLS Handshake Phase
    Interceptor->>App: Present intercepting certificate
    App->>Cert: Validate certificate
    Cert->>App: Certificate trusted (injected)
    
    Note over App,Server: Certificate Pinning Phase
    App->>Unpin: Perform pinning validation
    Unpin->>App: Validation bypassed
    
    Note over App,Server: Request Processing Phase
    App->>Interceptor: Complete HTTPS request
    Interceptor->>Server: Forward request to actual server
    Server->>Interceptor: Send response
    Interceptor->>App: Return response
    
    Note over App,Server: Error Handling Phase
    alt Unknown Pinning Method
        App->>App: Certificate validation fails
        App->>Fallback: Throw certificate exception
        Fallback->>Fallback: Analyze and patch method
        App->>App: Retry request (succeeds)
    end
```

Sources: [README.md:16-43](), [android/android-proxy-override.js](), [android/android-system-certificate-injection.js](), [android/android-certificate-unpinning.js](), [android/android-certificate-unpinning-fallback.js]()

## Integration with Core Components

The Android implementation relies on the core components for configuration and additional functionality. The following table shows the relationships between Android-specific and core components:

| Android Component | Depends On Core Components | Purpose |
|-------------------|----------------------------|---------|
| Proxy Override | `config.js` (PROXY_HOST, PROXY_PORT) | Gets proxy configuration to override system settings |
| System Certificate Injection | `config.js` (CERT_PEM) | Gets certificate to inject into trust store |
| Certificate Unpinning | `config.js` (CERT_PEM, DEBUG_MODE) | Gets certificate for trust validation and debug settings |
| Fallback Unpinning | `config.js` (DEBUG_MODE), Certificate Unpinning | Gets debug settings and uses certificate unpinning utilities |
| All Components | `native-connect-hook.js` | Works alongside low-level socket redirection |
| All Components | `native-tls-hook.js` | Works alongside low-level TLS interception |

Sources: [README.md:30-42](), [README.md:70-81]()

## Technical Implementation Details

### Custom Trust Manager Implementation

A critical part of the Android unpinning system is the creation of a custom trust manager that only trusts the provided certificate:

```mermaid
flowchart TD
    subgraph "Custom Trust Manager Creation"
        CERT_PEM["CERT_PEM from config.js"] -->|"Parse"| X509_CERT["X.509 Certificate"]
        X509_CERT -->|"Store in"| KEYSTORE["Java KeyStore"]
        KEYSTORE -->|"Initialize"| TMF["TrustManagerFactory"]
        TMF -->|"Get"| TMS["TrustManagers[]"]
        TMS -->|"Find"| X509TM["X509TrustManager"]
    end
    
    X509TM -->|"Used by"| UNPIN["Certificate Unpinning"]
    X509TM -->|"Used by"| FALLBACK["Fallback Unpinning"]
    
    subgraph "Usage in Pinning Bypasses"
        UNPIN -->|"Replace validation with"| OUR_VALIDATION["Our validation logic"]
        FALLBACK -->|"Patch methods to use"| OUR_VALIDATION
    end
```

Sources: [android/android-certificate-unpinning.js:26-69]()

The custom trust manager implementation ensures that our certificate is trusted while maintaining standard validation for all other certificates. This approach is more secure than disabling certificate validation entirely, as it only allows interception by the designated proxy.

### Certificate Unpinning Targets

The certificate unpinning component targets a wide range of libraries and frameworks that implement certificate pinning:

| Library/Framework | Target Class | Methods Hooked | Unpinning Approach |
|-------------------|--------------|----------------|-------------------|
| HttpsURLConnection | `javax.net.ssl.HttpsURLConnection` | `setDefaultHostnameVerifier`, `setSSLSocketFactory`, `setHostnameVerifier` | No-operation |
| SSLContext | `javax.net.ssl.SSLContext` | `init` | Replace trust managers |
| Conscrypt | `com.android.org.conscrypt.CertPinManager` | `isChainValid`, `checkChainPinning` | Return true, no-operation |
| Android Network Security Config | `android.security.net.config.NetworkSecurityConfig` | `$init` | Remove pin sets |
| OkHttp (Android) | `com.android.okhttp.*` | Various | Replace with default verifiers |
| OkHttp v3 | `okhttp3.CertificatePinner` | `check` variants | No-operation |
| SquareUp OkHttp | `com.squareup.okhttp.CertificatePinner` | `check` variants | No-operation |
| TrustKit | `com.datatheorem.android.trustkit.pinning.PinningTrustManager` | `checkServerTrusted` | Use custom trust manager |
| Appcelerator | `appcelerator.https.PinningTrustManager` | `checkServerTrusted` | Use custom trust manager |
| PhoneGap/Cordova | Multiple | Multiple | Various approaches |
| IBM WorkLight | Multiple | Multiple | Various approaches |
| Netty | `io.netty.handler.ssl.util.FingerprintTrustManagerFactory` | `checkTrusted` | No-operation |
| Appmattus | `com.appmattus.certificatetransparency.*` | Multiple | Various approaches |

Sources: [android/android-certificate-unpinning.js:81-432]()

The implementation follows a declarative approach, with a central `PINNING_FIXES` dictionary that maps class names to method modifications. This design makes it easy to add support for new libraries and frameworks as they become available.

## Usage and Limitations

The Android implementation is most effective when all components are used together, but individual components can be used separately for specific use cases:

```mermaid
flowchart TD
    subgraph "Usage Scenarios"
        US1["Full Interception"]
        US2["Unpinning Only"]
        US3["Proxy Override Only"]
        US4["Certificate Injection Only"]
    end
    
    US1 -->|"Uses"| COMPONENTS1["All Components:
                              - android-proxy-override.js
                              - android-system-certificate-injection.js
                              - android-certificate-unpinning.js
                              - android-certificate-unpinning-fallback.js
                              - native-connect-hook.js
                              - native-tls-hook.js"]
    
    US2 -->|"Uses"| COMPONENTS2["Unpinning Components:
                               - android-certificate-unpinning.js
                               - android-certificate-unpinning-fallback.js"]
    
    US3 -->|"Uses"| COMPONENTS3["Proxy Components:
                               - android-proxy-override.js
                               - native-connect-hook.js"]
    
    US4 -->|"Uses"| COMPONENTS4["Certificate Components:
                               - android-system-certificate-injection.js
                               - native-tls-hook.js"]
    
    subgraph "Limitations"
        L1["First request may fail with fallback unpinning"]
        L2["Some frameworks (e.g., Flutter) need native hooks"]
        L3["Heavy obfuscation may require additional analysis"]
    end
```

Sources: [README.md:16-43](), [README.md:70-81](), [android/android-certificate-unpinning-fallback.js:10-19]()

### Limitations and Considerations

1. **Fallback Unpinning Behavior**: The fallback unpinning mechanism operates by detecting failures, which means the first request with an unknown pinning technique will fail, but subsequent requests should succeed.

2. **Framework Support**: Some frameworks, particularly those with native networking implementations like Flutter, may not respect system proxy settings and require additional hooks via `native-connect-hook.js`.

3. **Obfuscation**: Heavily obfuscated applications may use custom or renamed certificate pinning implementations that are difficult to detect automatically. In these cases, the fallback mechanism provides diagnostic information to assist with manual analysis.

4. **Maintenance**: As certificate pinning techniques evolve, new implementations may need to be added to the `PINNING_FIXES` dictionary to maintain effectiveness.

Overall, the Android implementation provides a robust and comprehensive approach to intercepting HTTPS traffic from Android applications, with mechanisms to handle both known and unknown certificate pinning techniques.

---

