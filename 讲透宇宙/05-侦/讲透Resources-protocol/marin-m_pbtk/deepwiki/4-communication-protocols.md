<!-- source: DeepWiki mcp.deepwiki.com · repo marin-m/pbtk · page 4 Communication Protocols · fetched 2026-11-16 -->

# Communication Protocols

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [utils/pburl_decoder.py](utils/pburl_decoder.py)
- [utils/transports.py](utils/transports.py)

</details>



This document covers how pbtk handles different methods of transmitting protobuf data over HTTP and other network protocols. It focuses on the transport plugin system and the various encoding formats supported for sending protobuf messages to target APIs.

For detailed information about specific transport implementations, see [Transport Systems](#4.1). For Google Maps specific URL encoding, see [Protobuf-URL Encoding](#4.2). For the overall plugin architecture, see [Plugin System](#5.1).

## Transport Plugin Architecture

pbtk implements a flexible transport system using the `@register_transport` decorator to support multiple HTTP communication methods. Each transport plugin handles serialization, deserialization, and network transmission for a specific protocol format.

### Transport Registration System

```mermaid
graph TD
    subgraph "Transport Plugin Registration"
        REG["@register_transport decorator"]
        CLASSES["Transport Classes"]
        REGISTRY["utils.common transport registry"]
    end
    
    subgraph "Transport Implementations"
        RAW["RawPOST class"]
        B64["Base64GET class"] 
        PRIV["GMapsAPIPrivate class"]
        PUB["GMapsAPIPublic class"]
    end
    
    subgraph "Transport Interface"
        INIT["__init__(pb_param, url)"]
        SERIAL["serialize_sample(sample)"]
        LOAD["load_sample(sample, pb_msg)"]
        PERFORM["perform_request(pb_data, tab_data)"]
    end
    
    RAW --> REG
    B64 --> REG
    PRIV --> REG
    PUB --> REG
    
    REG --> REGISTRY
    CLASSES --> REGISTRY
    
    RAW --> INIT
    RAW --> SERIAL
    RAW --> LOAD
    RAW --> PERFORM
    
    B64 --> INIT
    B64 --> SERIAL
    B64 --> LOAD
    B64 --> PERFORM
```

Sources: [utils/transports.py:1-162](), [utils/common.py:register_transport]()

## HTTP Protocol Methods

pbtk supports four primary methods for transmitting protobuf data over HTTP, each designed for different API architectures and encoding requirements.

### Protocol Comparison

| Transport | HTTP Method | Data Location | Encoding | Use Case |
|-----------|-------------|---------------|----------|----------|
| `RawPOST` | POST | Request Body | Binary | Direct protobuf APIs |
| `Base64GET` | GET | URL Parameter | Base64 | REST-style APIs |
| `GMapsAPIPrivate` | GET | URL Parameter | Protobuf-URL (!) | Google Maps Private |
| `GMapsAPIPublic` | GET | URL Parameter | Protobuf-URL (&) | Google Maps Public |

### Request Flow Architecture

```mermaid
sequenceDiagram
    participant GUI as "GUI/Fuzzer"
    participant Transport as "Transport Plugin"
    participant Encoder as "Protocol Encoder"
    participant HTTP as "HTTP Client"
    participant API as "Target API"
    
    GUI->>Transport: "perform_request(pb_data, tab_data)"
    Transport->>Transport: "SerializeToString()"
    
    alt RawPOST
        Transport->>HTTP: "post(url, binary_data)"
    else Base64GET  
        Transport->>Encoder: "urlsafe_b64encode(binary_data)"
        Encoder-->>Transport: "base64_string"
        Transport->>HTTP: "get(url + '?param=' + base64)"
    else GMapsAPI
        Transport->>Encoder: "proto_url_encode(pb_data)"
        Encoder-->>Transport: "protobuf_url_string"
        Transport->>HTTP: "get(url + '?' + pb_url)"
    end
    
    HTTP->>API: "HTTP Request"
    API-->>HTTP: "HTTP Response"
    HTTP-->>Transport: "Response Object"
    Transport-->>GUI: "Response Object"
```

Sources: [utils/transports.py:35-36](), [utils/transports.py:64-71](), [utils/transports.py:103-109](), [utils/transports.py:150-154]()

## Protocol-Specific Features

### Header Management

Each transport implements custom header handling for its target protocol:

```mermaid
graph LR
    subgraph "RawPOST Headers"
        RAW_UA["User-Agent: Mozilla/5.0..."]
        RAW_CT["Content-Type: application/x-protobuf"]
    end
    
    subgraph "GET-based Headers" 
        GET_UA["User-Agent: Mozilla/5.0..."]
        GET_ONLY["Headers only"]
    end
    
    subgraph "Google Maps Features"
        GM_TOKEN["Dynamic token generation"]
        GM_CALLBACK["JSONP callback support"]
        GM_HASH["URL hash-based tokens"]
    end
    
    RAW_UA --> RAW_CT
    GET_UA --> GET_ONLY
    GM_TOKEN --> GM_CALLBACK
    GM_CALLBACK --> GM_HASH
```

Sources: [utils/transports.py:13](), [utils/transports.py:31-33](), [utils/transports.py:156-161]()

### URL Template Processing

The `Base64GET` and Google Maps transports support URL templating using `{parameter_name}` syntax for dynamic endpoint construction:

```mermaid
graph TD
    subgraph "URL Template Processing"
        TEMPLATE["URL with {param} placeholders"]
        EXTRACT["Extract tab_data parameters"]
        SUBSTITUTE["sub('\\{(\\w+)\\}', replacement_func)"]
        FINAL["Final URL with parameters"]
    end
    
    subgraph "Parameter Sources"
        TAB["tab_data from UI"]
        PROTO["Protobuf parameter"]
        BUILTIN["Built-in parameters"]
    end
    
    TAB --> EXTRACT
    PROTO --> EXTRACT
    BUILTIN --> EXTRACT
    
    TEMPLATE --> SUBSTITUTE
    EXTRACT --> SUBSTITUTE
    SUBSTITUTE --> FINAL
```

Sources: [utils/transports.py:68-70](), [utils/transports.py:106-108]()

## Error Handling and Validation

Transport plugins implement validation for sample data and graceful error handling:

- **Sample Validation**: `serialize_sample()` returns `False` if required parameters are missing
- **Protobuf Parsing**: `load_sample()` handles malformed protobuf data using `ParseFromString()`
- **HTTP Errors**: Network errors are propagated through the `requests` library response objects

Sources: [utils/transports.py:51-55](), [utils/transports.py:88-94]()

## Integration with Core Systems

The transport system integrates with pbtk's core components through well-defined interfaces:

- **GUI Integration**: Transport plugins are selected and configured through the main GUI workflow
- **Fuzzer Integration**: The interactive fuzzer uses transports to send modified protobuf data
- **Plugin Registry**: All transports are registered using the common plugin system for dynamic discovery

For implementation details of specific transport protocols, see [Transport Systems](#4.1). For Google Maps protobuf-URL encoding specifics, see [Protobuf-URL Encoding](#4.2).

---

