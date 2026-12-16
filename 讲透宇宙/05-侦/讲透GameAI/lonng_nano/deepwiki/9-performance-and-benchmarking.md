<!-- source: DeepWiki mcp.deepwiki.com · repo lonng/nano · page 9 Performance and Benchmarking · fetched 2026-11-12 -->

# Performance and Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- benchmark/io/connector.go
- benchmark/io/io_test.go
- serialize/json/json_test.go
- serialize/protobuf/protobuf_test.go
- session/session_test.go

</details>



This document provides information about Nano's performance characteristics and the benchmarking tools available to measure and test various aspects of the framework. For information about optimizing network traffic specifically, see [Route Compression](#10).

## 1. Overview

Nano includes built-in benchmarking tools that allow developers to evaluate performance under various conditions. These tools focus on key performance aspects:

1. I/O throughput measurements
2. Serialization performance comparisons
3. Concurrent client handling

The benchmarking suite helps developers understand how Nano performs under load and enables informed decisions about configuration options for production deployments.

Sources: [benchmark/io/io_test.go](), [serialize/protobuf/protobuf_test.go](), [serialize/json/json_test.go]()

## 2. Built-in Benchmarking Tools

### 2.1. I/O Benchmarking Tool

Nano provides a comprehensive I/O benchmarking tool that simulates multiple concurrent clients connecting to a server. This tool measures the Query Per Second (QPS) rate that the server can sustain under load.

```mermaid
sequenceDiagram
    participant "TestClient" as Client
    participant "TestServer" as Server
    participant "TestHandler" as Handler
    
    Client->>Server: Connect (WebSocket/TCP)
    Server->>Client: Handshake
    Client->>Client: OnConnected() callback
    
    loop Continuous Messaging
        Client->>Server: Notify("TestHandler.Ping", data)
        Server->>Handler: TestHandler.Ping(session, data)
        Handler->>Handler: Increment metrics counter
        Handler->>Client: Push("pong", pong_data)
    end
    
    note over Handler: Every second: Print QPS and reset counter
```

The benchmark uses a simple ping-pong pattern:
1. Multiple clients send ping messages to the server
2. A handler processes each message, increments a counter, and responds with a pong
3. The server outputs the QPS (Queries Per Second) metric every second

The benchmark supports configuring the number of concurrent clients (default: 1000) to simulate various load scenarios.

Sources: [benchmark/io/io_test.go:21-54](), [benchmark/io/io_test.go:88-105]()

### 2.2. Connector Implementation

The benchmarking tool implements a lightweight client connector that handles:
- Connection setup and handshaking
- Message sending and receiving
- Event callbacks
- Request/response tracking

```mermaid
classDiagram
    class Connector {
        -conn net.Conn
        -codec *codec.Decoder
        -die chan struct{}
        -chSend chan []byte
        -mid uint64
        -events map[string]Callback
        -responses map[uint64]Callback
        -connectedCallback func()
        +Start(addr string) error
        +OnConnected(callback func())
        +Request(route string, v proto.Message, callback Callback) error
        +Notify(route string, v proto.Message) error
        +On(event string, callback Callback)
        +Close()
    }
    
    class Callback {
        <<function>>
        func(data interface{})
    }
    
    Connector -- Callback : Uses
```

This connector simulates a real client application connecting to a Nano server, providing a realistic test environment for measuring performance.

Sources: [benchmark/io/connector.go:52-77](), [benchmark/io/connector.go:90-108](), [benchmark/io/connector.go:138-151]()

### 2.3. Serialization Benchmarks

Nano includes benchmark tests for comparing the performance of different serialization methods. These benchmarks measure both serialization (marshaling) and deserialization (unmarshaling) performance.

The framework supports two primary serialization methods:
- JSON
- Protocol Buffers (Protobuf)

#### Benchmark Results Comparison

The following table provides a general comparison of serialization performance (specific numbers will vary by environment):

| Serializer | Operation    | Performance Characteristics                      |
|------------|--------------|--------------------------------------------------|
| JSON       | Marshal      | Good for readability, moderate performance       |
| JSON       | Unmarshal    | Moderate performance, higher CPU usage           |
| Protobuf   | Marshal      | High performance, compact binary representation  |
| Protobuf   | Unmarshal    | High performance, efficient memory usage         |

Protobuf generally offers better performance and smaller message sizes compared to JSON, making it the recommended choice for production environments where performance is critical.

Sources: [serialize/protobuf/protobuf_test.go:29-57](), [serialize/json/json_test.go:31-59]()

## 3. Running Benchmarks

### 3.1. I/O Benchmark

To run the I/O benchmark test:

1. Navigate to the benchmark directory
2. Run the test with the benchmark build tag:

```
cd benchmark/io
go test -tags benchmark -v
```

The test will:
- Start a server on localhost port 13250
- Create 1000 concurrent client connections
- Display QPS statistics in real-time
- Continue running until interrupted (SIGINT, SIGQUIT, or SIGKILL)

You can modify the test parameters in [benchmark/io/io_test.go:21-24]() to adjust:
- Server address
- Number of concurrent connections
- Message sending frequency

Sources: [benchmark/io/io_test.go:88-105]()

### 3.2. Serialization Benchmarks

To run the serialization benchmarks:

```
# For Protobuf benchmarks
cd serialize/protobuf
go test -bench=. -benchmem

# For JSON benchmarks
cd serialize/json
go test -bench=. -benchmem
```

The `-benchmem` flag adds memory allocation statistics to help understand the memory usage patterns of different serializers.

Sources: [serialize/protobuf/protobuf_test.go:29-57](), [serialize/json/json_test.go:31-59]()

## 4. Performance Considerations

### 4.1. Serialization Impact

Choosing the right serializer has a significant impact on overall performance:

```mermaid
graph LR
    subgraph "Client-Server Communication"
        Client["Client"] --> |"1. Serialize Msg"| Serializer
        Serializer --> |"2. Send Bytes"| Network["Network"]
        Network --> |"3. Receive Bytes"| Deserializer
        Deserializer --> |"4. Deserialize Msg"| Server["Server"]
    end
```

Factors to consider:
- **Serialization speed**: Affects how quickly messages can be prepared for transmission
- **Message size**: Smaller messages reduce network bandwidth requirements
- **Deserialization speed**: Affects server processing capacity
- **Client-side performance**: Important for resource-constrained clients (mobile devices)

Nano's benchmarks show that Protobuf generally outperforms JSON in all these aspects, with particularly significant advantages in message size and processing speed.

Sources: [serialize/protobuf/protobuf_test.go](), [serialize/json/json_test.go]()

### 4.2. Concurrent Client Handling

Nano's architecture is designed to efficiently handle large numbers of concurrent clients. The benchmark suite helps evaluate how the system performs under varying levels of concurrency.

Key factors affecting concurrent client performance:
- Available system resources (CPU, memory)
- Network I/O capacity
- Message processing pipeline efficiency
- Handler implementation efficiency

The `TestIO` benchmark in [benchmark/io/io_test.go:88-105]() simulates 1000 concurrent clients by default, providing insights into how the system handles this level of concurrency.

Sources: [benchmark/io/io_test.go:21-24](), [benchmark/io/io_test.go:88-105]()

## 5. Best Practices for Performance Optimization

Based on the benchmarking tools and results, here are key recommendations for optimizing Nano performance:

### 5.1. Serialization

- Use Protobuf serialization in production environments:
  ```go
  nano.Listen(addr,
      nano.WithSerializer(protobuf.NewSerializer()),
      // other options...
  )
  ```

- Keep message structures compact and only include necessary fields
- Consider using route compression for frequently used routes (see [Route Compression](#10))

Sources: [benchmark/io/io_test.go:60-64]()

### 5.2. Handler Implementation

- Keep handler methods lightweight
- Use asynchronous processing for CPU-intensive tasks
- Avoid blocking operations in handlers
- Profile handler performance under load using the benchmark tools

### 5.3. System Configuration

- Tune system resources appropriately for your expected load
- Monitor QPS metrics during load testing to determine capacity limits
- Consider distributing load across multiple nodes using Nano's clustering capabilities (see [Clustering](#4))

## 6. Testing Your Own Application Performance

The built-in benchmark tools can be adapted to test specific application scenarios:

1. Create a custom handler that simulates your application's message patterns
2. Modify the client connector to send relevant messages
3. Adjust the concurrency level and message frequency to match expected usage
4. Run the benchmark and monitor QPS and system resource usage

This approach provides a realistic assessment of how your specific application will perform when deployed with Nano.

Sources: [benchmark/io/io_test.go:26-54](), [benchmark/io/connector.go:138-151]()

## 7. Conclusion

Nano's benchmark tools provide valuable insights into system performance under various conditions. By understanding the performance characteristics and following best practices, you can optimize your application for both throughput and efficiency.

The framework's architecture is designed to handle high concurrency and throughput, with additional optimization options like Protobuf serialization and route compression available for performance-critical applications.

---

