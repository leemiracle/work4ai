<!-- source: DeepWiki mcp.deepwiki.com · repo dpnishant/appmon · extra page Security and Authentication · fetched 2026-11-16 -->

# Security and Authentication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [intruder/scripts/Android/RootDetection.js](intruder/scripts/Android/RootDetection.js)
- [intruder/scripts/iOS/SSLPinning.js](intruder/scripts/iOS/SSLPinning.js)
- [intruder/scripts/iOS/touchID.js](intruder/scripts/iOS/touchID.js)
- [templates/monitor.html](templates/monitor.html)

</details>



This page documents the security bypass and authentication circumvention capabilities implemented in AppMon's iOS monitoring scripts. These scripts enable runtime analysis of iOS applications by bypassing common security mechanisms including Touch ID authentication, SSL certificate pinning, and certificate validation.

For Android-specific security bypasses, see [6.2.1](#6.2.1). For network traffic analysis features, see [6.1.3](#6.1.3).

## Touch ID Bypass Implementation

AppMon implements Touch ID bypass through runtime manipulation of the Local Authentication framework. The bypass targets the `LAContext.evaluatePolicy:localizedReason:reply:` method to force successful authentication regardless of actual biometric verification.

```mermaid
graph TB
    subgraph "Touch ID Bypass Flow"
        APP["iOS Application"] --> LAContext["LAContext.evaluatePolicy"]
        LAContext --> HOOK["Frida Hook Implementation"]
        HOOK --> BLOCK["ObjC.Block Manipulation"]
        BLOCK --> CALLBACK["Modified Callback"]
        CALLBACK --> SUCCESS["Force Success=true"]
        SUCCESS --> APP
    end
    
    subgraph "Code Implementation"
        RESOLVER["ApiResolver('objc')"] --> ENUMERATE["enumerateMatches()"]
        ENUMERATE --> ATTACH["Interceptor.attach()"]
        ATTACH --> ONENTER["onEnter() Handler"]
        ONENTER --> BLOCKMOD["Block Implementation Override"]
    end
    
    LAContext --> RESOLVER
```

The implementation maintains a `pendingBlocks` array to prevent garbage collection of modified callback blocks during the authentication process.

**Sources:** [intruder/scripts/iOS/touchID.js:1-54]()

## SSL Pinning Circumvention Techniques

AppMon implements nine distinct SSL pinning bypass techniques to handle various iOS SSL/TLS implementation patterns. These techniques target different layers of the certificate validation stack.

### Certificate Validation Bypass Matrix

| Technique | Target API | iOS Version | Implementation |
|-----------|------------|-------------|----------------|
| #1 | `AFSecurityPolicy.policyWithPinningMode:` | All | AFNetworking 3.0+ |
| #2 | `AFSecurityPolicy.policyWithPinningMode:withPinnedCertificates:` | All | AFNetworking 3.0+ |
| #3 | `NSURLSession.didReceiveChallenge:completionHandler:` | iOS 7+ | NSURLSession delegate |
| #4 | `NSURLConnection.willSendRequestForAuthenticationChallenge:` | iOS 5+ | NSURLConnection delegate |
| #5 | `SecTrustEvaluate` | All | Security framework |
| #6 | `SSLSetSessionOption` | All | Secure Transport |
| #7 | `SSLCreateContext` | All | Secure Transport |
| #8 | `SSLHandshake` | iOS 9- | Secure Transport |
| #9 | `tls_helper_create_peer_trust` | iOS 10+ | CoreTLS |

```mermaid
graph TD
    subgraph "SSL Bypass Architecture"
        APP["iOS Application"] --> AFNET["AFNetworking Layer"]
        APP --> NSURL["NSURLSession/NSURLConnection"]
        APP --> SECTRUST["Security Framework"]
        APP --> SSL["Secure Transport"]
        APP --> CORETLS["CoreTLS (iOS 10+)"]
        
        AFNET --> TECH1["Technique #1,#2<br/>policyWithPinningMode"]
        NSURL --> TECH3["Technique #3,#4<br/>Challenge Handlers"]
        SECTRUST --> TECH5["Technique #5<br/>SecTrustEvaluate"]
        SSL --> TECH6["Technique #6,#7,#8<br/>SSL Functions"]
        CORETLS --> TECH9["Technique #9<br/>tls_helper_create_peer_trust"]
        
        TECH1 --> BYPASS["Certificate Bypass"]
        TECH3 --> BYPASS
        TECH5 --> BYPASS
        TECH6 --> BYPASS
        TECH9 --> BYPASS
    end
```

**Sources:** [intruder/scripts/iOS/SSLPinning.js:1-201]()

### Security Framework Integration

The SSL bypass implementation leverages multiple native function references:

- `SSLSetSessionOption`: Configures SSL session options [intruder/scripts/iOS/SSLPinning.js:22]()
- `tls_helper_create_peer_trust`: iOS 10+ CoreTLS peer trust creation [intruder/scripts/iOS/SSLPinning.js:26]()  
- `SSLCreateContext`: SSL context creation and configuration [intruder/scripts/iOS/SSLPinning.js:29]()
- `SecTrustEvaluate`: Certificate chain validation [intruder/scripts/iOS/SSLPinning.js:50]()

## Security Bypass Orchestration

AppMon's security bypass system integrates with the main monitoring pipeline through the Frida instrumentation framework. The bypasses operate as runtime patches applied during application execution.

```mermaid
graph LR
    subgraph "Bypass Integration Flow"
        FRIDAHOOK["Frida Hook Injection"] --> TOUCHID["touchID.js"]
        FRIDAHOOK --> SSLPIN["SSLPinning.js"]
        
        TOUCHID --> LACONTEXT["LAContext Methods"]
        SSLPIN --> MULTIPLE["9 SSL/TLS Methods"]
        
        LACONTEXT --> CONSOLE["Console Logging"]
        MULTIPLE --> CONSOLE
        
        CONSOLE --> MONITOR["monitor.html Interface"]
        MONITOR --> DATATABLE["DataTables Display"]
    end
    
    subgraph "Data Flow"
        BYPASS["Security Bypass Events"] --> JSON["JSON Payload"]
        JSON --> FLASK["/api/fetch Endpoint"]
        FLASK --> SQLITE["SQLite Database"]
        SQLITE --> UI["Web Interface"]
    end
    
    CONSOLE --> BYPASS
```

**Sources:** [intruder/scripts/iOS/touchID.js:25-52](), [intruder/scripts/iOS/SSLPinning.js:55-201](), [templates/monitor.html:310-318]()

## Implementation Architecture

### Touch ID Bypass Components

The Touch ID bypass system consists of three primary components:

1. **API Resolution**: Uses `ApiResolver('objc')` to locate Local Authentication methods
2. **Method Interception**: Employs `Interceptor.attach()` for runtime hooking  
3. **Block Manipulation**: Modifies `ObjC.Block` callback implementations

```mermaid
graph TB
    subgraph "touchID.js Implementation"
        RESOLVER["new ApiResolver('objc')"] --> ENUM["enumerateMatches('<br/>-[LAContext evaluatePolicy:localizedReason:reply:]')"]
        ENUM --> MATCH["onMatch Handler"]
        MATCH --> INTERCEPT["Interceptor.attach(match.address)"]
        INTERCEPT --> ONENTER["onEnter Function"]
        ONENTER --> BLOCK["new ObjC.Block(args[4])"]
        BLOCK --> IMPL["block.implementation Override"]
        IMPL --> FORCE["success = true"]
        
        PENDING["pendingBlocks Array"] --> PUSH["pendingBlocks.push(block)"]
        PUSH --> SPLICE["pendingBlocks.splice()"]
        BLOCK --> PUSH
        FORCE --> SPLICE
    end
```

**Sources:** [intruder/scripts/iOS/touchID.js:19-52]()

### SSL Pinning Bypass Architecture

The SSL pinning bypass implements a multi-layered approach targeting different certificate validation mechanisms:

```mermaid
graph TD
    subgraph "SSL Bypass Implementation Layers"
        AFNET_LAYER["AFNetworking Layer<br/>Techniques #1, #2"] --> POLICY["+ policyWithPinningMode:<br/>+ policyWithPinningMode:withPinnedCertificates:"]
        
        DELEGATE_LAYER["Delegate Layer<br/>Techniques #3, #4"] --> URLSESSION["-[* URLSession:didReceiveChallenge:completionHandler:]<br/>-[* connection:willSendRequestForAuthenticationChallenge:]"]
        
        SECURITY_LAYER["Security Framework<br/>Technique #5"] --> SECTRUST["SecTrustEvaluate"]
        
        TRANSPORT_LAYER["Secure Transport<br/>Techniques #6, #7, #8"] --> SSLFUNCS["SSLSetSessionOption<br/>SSLCreateContext<br/>SSLHandshake"]
        
        CORETLS_LAYER["CoreTLS Layer<br/>Technique #9"] --> TLSHELPER["tls_helper_create_peer_trust"]
        
        POLICY --> ZERO["args[2] = 0x0"]
        URLSESSION --> CREDENTIAL["NSURLCredential.credentialForTrust_"]
        SECTRUST --> PROCEED["kSecTrustResultProceed"]
        SSLFUNCS --> NOERR["noErr Return"]
        TLSHELPER --> SUCCESS["errSecSuccess"]
    end
```

**Sources:** [intruder/scripts/iOS/SSLPinning.js:54-201]()

## Error Handling and Logging

Both security bypass scripts implement comprehensive error handling with console logging for debugging and monitoring purposes. Failed bypass attempts are logged with stack traces while successful bypasses generate confirmation messages.

The bypass techniques integrate with AppMon's monitoring interface through console output that gets captured and displayed in the web interface's DataTables implementation.

**Sources:** [intruder/scripts/iOS/touchID.js:32-52](), [intruder/scripts/iOS/SSLPinning.js:65-201](), [templates/monitor.html:212-223]()

---

