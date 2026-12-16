<!-- source: DeepWiki mcp.deepwiki.com · repo lonng/nano · page 10 Route Compression · fetched 2026-11-12 -->

# Route Compression

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- LICENSE
- docs/communication_protocol_zh_CN.md
- docs/design_patterns.md
- docs/route_compression_zh_CN.md
- internal/message/message.go

</details>



Route compression is a bandwidth optimization feature in Nano that reduces network traffic by replacing long string route identifiers with small numeric codes. This document describes how route compression works, how it's implemented, and how to use it in your Nano applications. For information about the overall message protocol, see [Message Processing](#5).

## Purpose and Benefits

In network applications, especially mobile games or chat applications, minimizing bandwidth usage is crucial. Routes in Nano (like "Room.Join" or "Chat.SendMessage") are sent with every message, creating significant overhead when messages are frequent but small.

Route compression addresses this by:

1. Replacing string routes with small integer codes (16-bit)
2. Reducing message size by 70-80% for route information
3. Improving bandwidth efficiency for small messages
4. Maintaining human-readable routes in code

Sources: [docs/route_compression_zh_CN.md:5-23]()

## How Route Compression Works

Route compression uses a dictionary-based approach where each route string is mapped to a unique numeric code. The system maintains two maps:

1. Route-to-code map: Maps route strings to numeric codes
2. Code-to-route map: Maps numeric codes back to route strings

When a message is sent, the route string is replaced with its corresponding code if found in the dictionary. When received, the code is translated back to the original route string.

```mermaid
flowchart LR
    subgraph "Client"
        clientDict["Route Dictionary"]
        clientEncoder["Message Encoder"]
        clientDecoder["Message Decoder"]
    end
    
    subgraph "Server"
        serverDict["Route Dictionary"]
        serverEncoder["Message Encoder"]
        serverDecoder["Message Decoder"]
    end
    
    clientDict <-->|"Share during handshake"| serverDict
    
    clientEncoder -->|"route 'Room.Join' → code 1"| Network
    Network -->|"code 1 → route 'Room.Join'"| serverDecoder
    
    serverEncoder -->|"route 'Chat.Message' → code 2"| Network
    Network -->|"code 2 → route 'Chat.Message'"| clientDecoder
```

Sources: [internal/message/message.go:61-65](), [docs/route_compression_zh_CN.md:24-35]()

### Message Format Comparison

The diagram below illustrates the difference between messages with and without route compression:

```mermaid
flowchart TD
    subgraph "Uncompressed Message"
        um1["Flag Byte"] --> um2["Message ID (if needed)"]
        um2 --> um3["Route Length (1 byte)"]
        um3 --> um4["Route String (variable length)"]
        um4 --> um5["Message Data"]
    end
    
    subgraph "Compressed Message"
        cm1["Flag Byte (with compression bit set)"] --> cm2["Message ID (if needed)"]
        cm2 --> cm3["Route Code (2 bytes)"]
        cm3 --> cm4["Message Data"]
    end
```

With route compression, a string like "Room.Join" (9 bytes) is replaced with a 2-byte integer code, saving 7 bytes per message. The compression bit in the flag byte indicates whether the route is compressed.

Sources: [internal/message/message.go:94-161](), [docs/communication_protocol_zh_CN.md:151-161]()

## Implementation Details

### Dictionary Configuration

The route dictionary is configured using a map from route strings to 16-bit integers. Nano maintains two maps internally:

1. `routes` - Maps route strings to codes
2. `codes` - Maps codes back to route strings

```mermaid
classDiagram
    class Message {
        +Type Type
        +ID uint64
        +Route string
        +Data []byte
        +compressed bool
        +Encode() []byte
    }
    
    class MessageSystem {
        +routes map[string]uint16
        +codes map[uint16]string
        +SetDictionary(dict map[string]uint16)
        +GetDictionary() (map[string]uint16, bool)
        +Encode(m *Message) []byte
        +Decode(data []byte) *Message
    }
    
    Message -- MessageSystem: Uses
```

Sources: [internal/message/message.go:61-65](), [internal/message/message.go:227-253]()

### Message Encoding with Compression

When encoding a message, Nano checks if the route exists in the dictionary:

1. If found, set the compression flag bit and use the 2-byte code
2. If not found, encode the route as a regular string

The encoding process works as follows:

```mermaid
flowchart TD
    start["Start Encoding"] --> check{"Route in Dictionary?"}
    check -->|"Yes"| compress["Set compression flag bit"]
    compress --> appendCode["Append 2-byte code to message"]
    check -->|"No"| noCompress["Encode with uncompressed format"]
    noCompress --> appendRoute["Append route length + route string"]
    appendCode --> finish["Continue encoding message body"]
    appendRoute --> finish
```

Sources: [internal/message/message.go:120-161]()

### Message Decoding with Compression

When decoding a message, Nano examines the compression flag:

1. If the compression bit is set, read the 2-byte code and look up the route
2. If not set, read the route length followed by the route string

```mermaid
flowchart TD
    start["Start Decoding"] --> checkFlag{"Compression bit set?"}
    checkFlag -->|"Yes"| readCode["Read 2-byte code"]
    readCode --> lookupRoute["Look up route string in dictionary"]
    lookupRoute --> checkFound{"Route found?"}
    checkFound -->|"Yes"| setRoute["Set message route"]
    checkFound -->|"No"| errorRoute["Return RouteInfoNotFound error"]
    
    checkFlag -->|"No"| readLen["Read route length byte"]
    readLen --> readString["Read route string"]
    readString --> setRoute
    
    setRoute --> finish["Continue decoding message body"]
```

Sources: [internal/message/message.go:165-225]()

## Using Route Compression

### Dictionary Exchange

The route dictionary is exchanged during the handshake process between client and server:

1. Server scans all handlers to build the server-side routes
2. Client provides its route handlers in the handshake
3. The complete dictionary is sent to the client during handshake

```mermaid
sequenceDiagram
    participant Client
    participant Server
    
    Client->>Server: Handshake Request
    Server->>Server: Build Dictionary
    Server->>Client: Handshake Response (with dictionary)
    Client->>Client: Store Dictionary
    Client->>Server: Handshake ACK
    
    Note over Client,Server: Begin compressed communication
```

Sources: [docs/route_compression_zh_CN.md:24-35](), [docs/communication_protocol_zh_CN.md:65-82]()

### Configuration

To use route compression in your Nano application:

1. Server automatically builds the dictionary from registered handlers
2. Client must be configured with a matching dictionary if using a custom client

The dictionary is a simple mapping from route strings to integer codes:

```
{
  "Room.Join": 1,
  "Room.Leave": 2,
  "Chat.Message": 3,
  "User.Online": 4,
  ...
}
```

Sources: [docs/route_compression_zh_CN.md:36-38]()

## Fallback Mechanism

If a route is not found in the dictionary, Nano falls back to the standard uncompressed format. This ensures backward compatibility and allows for flexible routing even when some routes aren't in the dictionary.

This is particularly useful during development when routes might change frequently. In production, however, it's best to ensure all routes are in the dictionary for maximum efficiency.

Sources: [docs/route_compression_zh_CN.md:37-38](), [internal/message/message.go:127-132]()

## Implementation Example

Here's how route compression is implemented in the message encoding process:

1. Check if route exists in dictionary:
   ```go
   code, compressed := routes[m.Route]
   if compressed {
       flag |= msgRouteCompressMask
   }
   ```

2. Encode route based on compression status:
   ```go
   if compressed {
       buf = append(buf, byte((code>>8)&0xFF))
       buf = append(buf, byte(code&0xFF))
   } else {
       buf = append(buf, byte(len(m.Route)))
       buf = append(buf, []byte(m.Route)...)
   }
   ```

Sources: [internal/message/message.go:127-156]()

## Performance Considerations

### Bandwidth Savings

Route compression can significantly reduce bandwidth usage, especially in applications with:

1. Frequent small messages
2. Long route names
3. Mobile clients with limited bandwidth

For example, a route like "GameRoom.PlayerAction" (20 bytes) is reduced to 2 bytes, a 90% reduction in route size.

### Memory Trade-offs

Route compression requires memory to store the dictionary on both client and server. For a typical application with 100 routes, the dictionary size is negligible compared to the bandwidth savings.

### When to Use Route Compression

Route compression is most beneficial when:

1. Your application has many messages with small payloads
2. Bandwidth efficiency is a priority (mobile applications)
3. You have a relatively stable set of routes

## Conclusion

Route compression is a powerful optimization technique in Nano that can significantly reduce bandwidth usage without sacrificing code readability or functionality. By mapping route strings to small integer codes, it minimizes the overhead of route information in messages, making your application more efficient, especially for mobile clients.

For applications with frequent small messages, enabling route compression should be considered a standard practice.