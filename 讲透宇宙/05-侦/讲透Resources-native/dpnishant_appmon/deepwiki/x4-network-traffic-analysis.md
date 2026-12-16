<!-- source: DeepWiki mcp.deepwiki.com · repo dpnishant/appmon · extra page Network Traffic Analysis · fetched 2026-11-16 -->

# Network Traffic Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/iOS/HTTP/NSURLConnection_start.js](scripts/iOS/HTTP/NSURLConnection_start.js)
- [scripts/iOS/HTTP/setHTTPBody.js](scripts/iOS/HTTP/setHTTPBody.js)
- [scripts/iOS/UserDefaults/NSUserDefaults_standardUserDefaults.js](scripts/iOS/UserDefaults/NSUserDefaults_standardUserDefaults.js)

</details>



This document covers the network traffic analysis capabilities of AppMon's iOS monitoring system, specifically focusing on HTTP request interception, SSL/TLS monitoring, and network behavior analysis for iOS applications. The system uses Frida-based dynamic instrumentation to capture and analyze network communications in real-time.

For information about security bypass techniques including SSL pinning circumvention, see [Security and Authentication](#6.1.1). For data storage monitoring capabilities, see [Data Storage Monitoring](#6.1.2).

## Overview

AppMon's network traffic analysis system intercepts iOS network communications at the Objective-C framework level, capturing HTTP requests before they are transmitted over the network. The system hooks into core networking APIs to extract request metadata, headers, and payload data for security analysis.

**HTTP Request Interception Flow**

```mermaid
flowchart TD
    App["iOS Application"] --> NSURLConnection["NSURLConnection"]
    App --> NSMutableURLRequest["NSMutableURLRequest"]
    
    NSURLConnection --> start_method["-[NSURLConnection start]"]
    NSMutableURLRequest --> setHTTPBody_method["-[NSMutableURLRequest setHTTPBody:]"]
    
    start_method --> frida_interceptor["Frida Interceptor.attach()"]
    setHTTPBody_method --> frida_interceptor
    
    frida_interceptor --> data_extraction["Data Extraction Process"]
    data_extraction --> json_payload["JSON Payload Creation"]
    json_payload --> appmon_database["AppMon Database"]
    
    subgraph "Captured Data Elements"
        http_method["HTTP Method"]
        url["Request URL"]
        headers["HTTP Headers"]
        body["Request Body"]
        content_type["Content-Type"]
        cookies["HTTP Cookies"]
    end
    
    data_extraction --> http_method
    data_extraction --> url
    data_extraction --> headers
    data_extraction --> body
    data_extraction --> content_type
    data_extraction --> cookies
```

Sources: [scripts/iOS/HTTP/NSURLConnection_start.js:1-97](), [scripts/iOS/HTTP/setHTTPBody.js:1-105]()

## HTTP Request Interception

The network monitoring system uses two primary interception points to capture HTTP traffic:

### NSURLConnection Start Method

The system intercepts the `-[NSURLConnection start]` method to capture complete HTTP requests as they are initiated. This provides comprehensive visibility into outbound network communications.

**NSURLConnection Interception Architecture**

```mermaid
flowchart TD
    ApiResolver["ApiResolver('objc')"] --> enumerate_matches["enumerateMatches()"]
    enumerate_matches --> nsurlconnection_start["'-[NSURLConnection start]'"]
    
    nsurlconnection_start --> interceptor_attach["Interceptor.attach()"]
    interceptor_attach --> onEnter["onEnter callback"]
    
    onEnter --> objc_object["new ObjC.Object(args[0])"]
    objc_object --> original_request["conn.originalRequest()"]
    
    original_request --> extract_url["req.URL()"]
    original_request --> extract_method["req.HTTPMethod()"]
    original_request --> extract_headers["req.allHTTPHeaderFields()"]
    original_request --> extract_body["req.HTTPBody()"]
    original_request --> extract_content_type["req.HTTPContentType()"]
    original_request --> extract_cookies["req.HTTPExtraCookies()"]
    
    extract_url --> format_data["Data Formatting"]
    extract_method --> format_data
    extract_headers --> format_data
    extract_body --> format_data
    extract_content_type --> format_data
    extract_cookies --> format_data
    
    format_data --> send_json["send(JSON.stringify())"]
```

Sources: [scripts/iOS/HTTP/NSURLConnection_start.js:18-24](), [scripts/iOS/HTTP/NSURLConnection_start.js:25-97]()

### NSMutableURLRequest HTTP Body Setting

The system also monitors the `-[NSMutableURLRequest setHTTPBody:]` method to capture HTTP request bodies as they are configured, providing additional coverage for request payload analysis.

**Key Implementation Details:**

| Component | Function | Code Reference |
|-----------|----------|----------------|
| `ApiResolver` | Resolves Objective-C method addresses | [scripts/iOS/HTTP/NSURLConnection_start.js:2]() |
| `Interceptor.attach()` | Hooks into method execution | [scripts/iOS/HTTP/NSURLConnection_start.js:26]() |
| `ObjC.Object` | Wraps native objects for JavaScript access | [scripts/iOS/HTTP/NSURLConnection_start.js:29]() |
| `hexify()` | Converts binary data to hexadecimal | [scripts/iOS/HTTP/NSURLConnection_start.js:4-17]() |

Sources: [scripts/iOS/HTTP/setHTTPBody.js:34-42](), [scripts/iOS/HTTP/setHTTPBody.js:43-97]()

## Data Capture and Formatting

The network monitoring system extracts and formats various components of HTTP requests for analysis:

### Request Data Extraction

**HTTP Request Data Processing Pipeline**

```mermaid
flowchart TD
    http_request["HTTP Request Object"] --> extract_components["Component Extraction"]
    
    extract_components --> url_component["URL Component"]
    extract_components --> method_component["Method Component"]
    extract_components --> headers_component["Headers Component"]
    extract_components --> body_component["Body Component"]
    
    url_component --> format_url["HTTPMethod + URL string"]
    method_component --> format_url
    
    headers_component --> enumerate_headers["keyEnumerator() iteration"]
    enumerate_headers --> header_string["key: value pairs"]
    
    body_component --> check_content_type{"Content-Type Check"}
    check_content_type -->|"multipart/form-data"| hex_encoding["Hexadecimal Encoding"]
    check_content_type -->|"text/plain"| utf8_encoding["UTF-8 String Encoding"]
    
    hex_encoding --> hexify_function["hexify() function"]
    utf8_encoding --> memory_read["Memory.readUtf8String()"]
    
    hexify_function --> body_formatted["Formatted Body Data"]
    memory_read --> body_formatted
    
    format_url --> combine_data["Combine URL + Headers + Body"]
    header_string --> combine_data
    body_formatted --> combine_data
    
    combine_data --> data_raw["Complete HTTP Request String"]
```

Sources: [scripts/iOS/HTTP/NSURLConnection_start.js:30-72](), [scripts/iOS/HTTP/setHTTPBody.js:45-81]()

### Binary Data Handling

The system includes a `hexify()` function to handle binary data that cannot be represented as UTF-8 strings:

**Binary Data Processing:**

| Processing Step | Implementation | Purpose |
|----------------|----------------|----------|
| Content-Type Detection | `value.toString().indexOf('multipart/form-data;')` | Identify binary content |
| Memory Reading | `Memory.readByteArray(HTTPBody.bytes(), HTTPBody.length())` | Extract raw bytes |
| Hexadecimal Conversion | `hexify(hexdump(buf))` | Convert to readable format |
| UTF-8 Fallback | `Memory.readUtf8String()` with try-catch | Handle text content |

Sources: [scripts/iOS/HTTP/NSURLConnection_start.js:4-17](), [scripts/iOS/HTTP/NSURLConnection_start.js:51-69]()

## JSON Payload Structure

The captured network data is structured into a standardized JSON format for storage and analysis:

**JSON Payload Schema:**

```mermaid
classDiagram
    class JSONPayload {
        +Date time
        +String txnType
        +String lib
        +String method
        +Array~Artifact~ artifact
    }
    
    class Artifact {
        +String name
        +String value
        +Number argSeq
    }
    
    JSONPayload --> Artifact : contains
    
    note for JSONPayload : "txnType: 'HTTP POST'"
    note for JSONPayload : "lib: 'libobjc.a.dylib'"
    note for Artifact : "name: 'HTTP Request'"
    note for Artifact : "value: URL + Headers + Body"
```

**Standard Payload Structure:**

| Field | Value | Description |
|-------|-------|-------------|
| `time` | `new Date()` | Timestamp of capture |
| `txnType` | `'HTTP POST'` | Transaction type identifier |
| `lib` | `'libobjc.a.dylib'` | Source library |
| `method` | Method signature | Intercepted Objective-C method |
| `artifact[0].name` | `'HTTP Request'` | Data type descriptor |
| `artifact[0].value` | Request string | Complete HTTP request data |
| `artifact[0].argSeq` | `1` | Argument sequence number |

Sources: [scripts/iOS/HTTP/NSURLConnection_start.js:74-86](), [scripts/iOS/HTTP/setHTTPBody.js:83-95]()

## Method-Specific Implementations

### NSURLConnection Start Monitoring

The `-[NSURLConnection start]` interceptor captures requests at the connection initiation point:

**Key Features:**
- Complete request metadata extraction
- Binary and text body handling
- Header enumeration and formatting
- Content-type specific processing

**Implementation Pattern:**
```javascript
// Method resolution and attachment
resolver.enumerateMatches('-[NSURLConnection start]', { ... });
Interceptor.attach(NSURLConnection_start.address, { onEnter: function(args) { ... } });
```

Sources: [scripts/iOS/HTTP/NSURLConnection_start.js:18-97]()

### NSMutableURLRequest HTTP Body Monitoring

The `-[NSMutableURLRequest setHTTPBody:]` interceptor captures request body modifications:

**Key Features:**
- HTTP body content extraction
- Request object property access
- Identical data formatting pipeline
- Same JSON payload structure

**Implementation Pattern:**
```javascript
// Method resolution and attachment
resolver.enumerateMatches('-[NSMutableURLRequest setHTTPBody:]', { ... });
Interceptor.attach(NSMutableURLRequest_setHTTPBody.address, { onEnter: function(args) { ... } });
```

Sources: [scripts/iOS/HTTP/setHTTPBody.js:34-105]()

## Performance Considerations

The network monitoring scripts are optimized for minimal performance impact:

**Optimization Strategies:**

| Strategy | Implementation | Benefit |
|----------|----------------|---------|
| onLeave Omission | Commented out `onLeave` callbacks | Reduced overhead |
| Selective Data Processing | Content-type based encoding decisions | Efficient processing |
| Direct Memory Access | `Memory.readUtf8String()` and `Memory.readByteArray()` | Fast data extraction |
| Conditional Formatting | Only process non-empty request data | Avoid unnecessary work |

**Performance Notes:**
- `onLeave` callbacks are intentionally omitted to reduce performance overhead
- Binary data processing only occurs when `multipart/form-data` content type is detected
- Empty or undefined request data is filtered out before JSON serialization

Sources: [scripts/iOS/HTTP/NSURLConnection_start.js:90-96](), [scripts/iOS/HTTP/setHTTPBody.js:98-104]()

---

