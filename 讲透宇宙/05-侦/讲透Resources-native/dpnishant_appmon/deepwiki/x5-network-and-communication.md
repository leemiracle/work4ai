<!-- source: DeepWiki mcp.deepwiki.com · repo dpnishant/appmon · extra page Network and Communication · fetched 2026-11-16 -->

# Network and Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/Android/Bluetooth/Bluetooth.js](scripts/Android/Bluetooth/Bluetooth.js)
- [scripts/Android/Database/DB.js](scripts/Android/Database/DB.js)
- [scripts/Android/FileSystem/Storage.js](scripts/Android/FileSystem/Storage.js)
- [scripts/Android/IPC/IPC.js](scripts/Android/IPC/IPC.js)
- [scripts/Android/Network/HTTP.js](scripts/Android/Network/HTTP.js)
- [scripts/Android/WebView/WebView.js](scripts/Android/WebView/WebView.js)

</details>



This document covers the Android network and communication monitoring capabilities within the AppMon framework. The monitoring scripts in this category capture HTTP traffic, WebView operations, and inter-process communication (IPC) activities during runtime analysis of Android applications.

For information about cryptographic operations monitoring, see [Cryptographic Operations](#6.2.1). For database and file system monitoring, see [Data Storage and File System](#6.2.3).

## Overview

The network and communication monitoring system consists of three primary components that instrument different aspects of Android application communication:

- **HTTP Traffic Monitoring**: Intercepts HTTP requests and responses through OkHttp library hooks
- **WebView Instrumentation**: Monitors web content loading, JavaScript execution, and authentication within WebViews
- **Inter-Process Communication Tracking**: Captures Intent broadcasts, activity launches, and service interactions

## HTTP Traffic Monitoring

### Architecture

The HTTP monitoring system hooks into Android's OkHttp implementation to capture network traffic at the URLConnection level.

**HTTP Traffic Interception Flow**

```mermaid
flowchart TD
    APP["Android Application"] --> OKHTTP["OkHttp Library"]
    OKHTTP --> URLCONN["HttpURLConnectionImpl"]
    URLCONN --> GETOUT["getOutputStream()"]
    URLCONN --> GETIN["getInputStream()"]
    
    GETOUT --> REQ_HOOK["Request Hook"]
    GETIN --> RESP_HOOK["Response Hook"]
    
    REQ_HOOK --> REQ_DATA["Request Data Capture"]
    RESP_HOOK --> RESP_DATA["Response Data Capture"]
    
    REQ_DATA --> JSON_REQ["JSON Payload"]
    RESP_DATA --> JSON_RESP["JSON Payload"]
    
    JSON_REQ --> APPMON["AppMon Backend"]
    JSON_RESP --> APPMON
    
    REQ_DATA --> REQ_DETAILS["• Headers\n• Body\n• Method\n• URL"]
    RESP_DATA --> RESP_DETAILS["• Headers\n• Body\n• Status"]
```

Sources: [scripts/Android/Network/HTTP.js:1-114]()

### Implementation Details

The HTTP monitoring is implemented in `HttpURLConnectionImpl` class hooks with fallback support for different OkHttp versions.

| Component | Class | Method | Purpose |
|-----------|--------|---------|---------|
| Request Capture | `HttpURLConnectionImpl` | `getOutputStream()` | Captures outgoing HTTP request headers and preparation |
| Response Capture | `HttpURLConnectionImpl` | `getInputStream()` | Captures incoming HTTP response headers and body |
| Header Processing | Various | `getHeaderFields()`, `getRequestProperties()` | Extracts HTTP headers from request/response |
| Body Reading | `BufferedReader` | `readLine()` | Streams response body content |

**HTTP Data Capture Structure**

```mermaid
graph TB
    subgraph "HTTP Request Flow"
        REQ_START["getOutputStream() called"]
        REQ_PROPS["Extract Request Properties"]
        REQ_HEADERS["Format Request Headers"]
        REQ_STORE["Store Request Data"]
    end
    
    subgraph "HTTP Response Flow"
        RESP_START["getInputStream() called"]
        RESP_HEADERS["Extract Response Headers"]
        RESP_BODY["Read Response Body"]
        RESP_FORMAT["Format Response Data"]
    end
    
    subgraph "Data Payload"
        JSON_STRUCT["JSON Structure"]
        PAYLOAD_HEADER["• time\n• txnType: 'HTTP'\n• lib: 'HttpURLConnectionImpl'\n• method: 'getInputStream'"]
        PAYLOAD_BODY["• Request/Response combined\n• URL and method\n• Headers and body"]
    end
    
    REQ_START --> REQ_PROPS --> REQ_HEADERS --> REQ_STORE
    RESP_START --> RESP_HEADERS --> RESP_BODY --> RESP_FORMAT
    REQ_STORE --> JSON_STRUCT
    RESP_FORMAT --> JSON_STRUCT
    JSON_STRUCT --> PAYLOAD_HEADER
    JSON_STRUCT --> PAYLOAD_BODY
```

Sources: [scripts/Android/Network/HTTP.js:38-92](), [scripts/Android/Network/HTTP.js:94-112]()

## WebView Instrumentation

### WebView Operations Monitoring

The WebView monitoring system captures all web-related activities within Android WebView components, including URL navigation, content loading, and JavaScript interactions.

**WebView Monitoring Coverage**

```mermaid
graph TD
    subgraph "WebView Class Hooks"
        WEBVIEW["android.webkit.WebView"]
        
        WEBVIEW --> LOAD_URL["loadUrl()"]
        WEBVIEW --> LOAD_DATA["loadData()"]
        WEBVIEW --> LOAD_BASE["loadDataWithBaseURL()"]
        WEBVIEW --> POST_URL["postUrl()"]
        WEBVIEW --> ADD_JS["addJavascriptInterface()"]
        WEBVIEW --> EVAL_JS["evaluateJavascript()"]
        WEBVIEW --> SAVE_PASS["savePassword()"]
        WEBVIEW --> SET_AUTH["setHttpAuthUsernamePassword()"]
        WEBVIEW --> GET_AUTH["getHttpAuthUsernamePassword()"]
        WEBVIEW --> POST_MSG["postWebMessage()"]
    end
    
    subgraph "Captured Data"
        URL_DATA["URL Navigation Data"]
        JS_DATA["JavaScript Execution Data"]
        AUTH_DATA["Authentication Data"]
        MSG_DATA["Web Messaging Data"]
    end
    
    LOAD_URL --> URL_DATA
    LOAD_DATA --> URL_DATA
    LOAD_BASE --> URL_DATA
    POST_URL --> URL_DATA
    
    ADD_JS --> JS_DATA
    EVAL_JS --> JS_DATA
    
    SAVE_PASS --> AUTH_DATA
    SET_AUTH --> AUTH_DATA
    GET_AUTH --> AUTH_DATA
    
    POST_MSG --> MSG_DATA
```

Sources: [scripts/Android/WebView/WebView.js:46-455]()

### WebView Security Monitoring

The WebView hooks capture security-sensitive operations that could indicate potential vulnerabilities or malicious behavior.

| Operation | Security Concern | Captured Data |
|-----------|------------------|---------------|
| `addJavascriptInterface()` | JavaScript bridge exposure | Object reference, interface name |
| `evaluateJavascript()` | Dynamic script execution | JavaScript code content |
| `savePassword()` | Credential storage | Host, username, password |
| `setHttpAuthUsernamePassword()` | HTTP authentication | Host, realm, credentials |
| `loadDataWithBaseURL()` | Content injection | Base URL, data content, MIME type |

Sources: [scripts/Android/WebView/WebView.js:199-230](), [scripts/Android/WebView/WebView.js:324-413]()

## Inter-Process Communication (IPC)

### IPC Components Architecture

The IPC monitoring system hooks into the Android Context system to track component interactions and Intent-based communications.

**IPC Monitoring System**

```mermaid
graph TB
    subgraph "ContextWrapper Hooks"
        CONTEXT["android.content.ContextWrapper"]
        
        CONTEXT --> SEND_BCAST["sendBroadcast()"]
        CONTEXT --> SEND_STICKY["sendStickyBroadcast()"]
        CONTEXT --> START_ACT["startActivity()"]
        CONTEXT --> START_SVC["startService()"]
        CONTEXT --> STOP_SVC["stopService()"]
        CONTEXT --> REG_REC["registerReceiver()"]
    end
    
    subgraph "Intent Analysis"
        INTENT_STR["Intent String"]
        INTENT_EXTRAS["Intent Extras"]
        INTENT_FLAGS["Intent Flags"]
        PERMISSIONS["Permissions"]
    end
    
    subgraph "Component Types"
        BROADCAST["Broadcast Messages"]
        ACTIVITIES["Activity Launches"]
        SERVICES["Service Operations"]
        RECEIVERS["Receiver Registration"]
    end
    
    SEND_BCAST --> BROADCAST
    SEND_STICKY --> BROADCAST
    START_ACT --> ACTIVITIES
    START_SVC --> SERVICES
    STOP_SVC --> SERVICES
    REG_REC --> RECEIVERS
    
    BROADCAST --> INTENT_STR
    ACTIVITIES --> INTENT_STR
    SERVICES --> INTENT_STR
    
    INTENT_STR --> INTENT_EXTRAS
    INTENT_EXTRAS --> INTENT_FLAGS
    INTENT_FLAGS --> PERMISSIONS
```

Sources: [scripts/Android/IPC/IPC.js:17-257]()

### IPC Data Capture Details

The IPC monitoring captures comprehensive details about inter-component communications:

**Broadcast Operations**
- `sendBroadcast()`: Regular broadcast messages with optional receiver permissions
- `sendStickyBroadcast()`: Persistent broadcast messages that remain after sending

**Component Lifecycle Operations**
- `startActivity()`: Activity launches with Intent data and optional Bundle parameters
- `startService()`: Service startup operations
- `stopService()`: Service shutdown operations

**Intent Data Structure**
Each IPC operation captures:
- Intent string representation via `toString()`
- Intent extras Bundle via `getExtras()`
- Intent flags via `getFlags()`
- Receiver permissions (where applicable)

Sources: [scripts/Android/IPC/IPC.js:22-104](), [scripts/Android/IPC/IPC.js:146-221]()

## Data Flow and Integration

### Common Monitoring Pattern

All network and communication monitoring scripts follow a standardized data capture and reporting pattern:

**Monitoring Script Data Flow**

```mermaid
flowchart LR
    subgraph "Instrumentation Layer"
        JAVA_HOOK["Java.perform()"]
        CLASS_HOOK["Class Hook"]
        METHOD_HOOK["Method Override"]
    end
    
    subgraph "Data Capture"
        EXTRACT["Extract Arguments"]
        FORMAT["Format Data"]
        TIMESTAMP["Add Timestamp"]
    end
    
    subgraph "Payload Structure"
        JSON_HEADER["JSON Header"]
        JSON_BODY["JSON Body"]
        ARTIFACT_ARRAY["Artifact Array"]
    end
    
    subgraph "Transmission"
        STRINGIFY["JSON.stringify()"]
        SEND_FUNC["send() function"]
        APPMON_BACKEND["AppMon Backend"]
    end
    
    JAVA_HOOK --> CLASS_HOOK --> METHOD_HOOK
    METHOD_HOOK --> EXTRACT --> FORMAT --> TIMESTAMP
    TIMESTAMP --> JSON_HEADER --> JSON_BODY --> ARTIFACT_ARRAY
    ARTIFACT_ARRAY --> STRINGIFY --> SEND_FUNC --> APPMON_BACKEND
```

Sources: [scripts/Android/Network/HTTP.js:74-87](), [scripts/Android/IPC/IPC.js:27-55](), [scripts/Android/WebView/WebView.js:51-64]()

### Integration with AppMon Core

The captured network and communication data integrates with the main AppMon system through the standardized JSON payload format and the global `send()` function that transmits data to the Flask backend for storage and analysis.

Sources: [scripts/Android/Network/HTTP.js:87](), [scripts/Android/IPC/IPC.js:55](), [scripts/Android/WebView/WebView.js:64]()

---

