<!-- source: DeepWiki mcp.deepwiki.com · repo apache/arrow · page 8 Arrow Flight RPC · fetched 2026-11-19 -->

# Arrow Flight RPC

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dev/archery/archery/benchmark/jmh.py](dev/archery/archery/benchmark/jmh.py)
- [dev/archery/archery/integration/cdata.py](dev/archery/archery/integration/cdata.py)
- [dev/archery/archery/integration/tester.py](dev/archery/archery/integration/tester.py)
- [dev/archery/archery/integration/tester_cpp.py](dev/archery/archery/integration/tester_cpp.py)
- [dev/archery/archery/integration/tester_go.py](dev/archery/archery/integration/tester_go.py)
- [dev/archery/archery/integration/tester_java.py](dev/archery/archery/integration/tester_java.py)
- [dev/archery/archery/integration/tester_js.py](dev/archery/archery/integration/tester_js.py)
- [dev/archery/archery/integration/tester_rust.py](dev/archery/archery/integration/tester_rust.py)
- [dev/archery/archery/lang/java.py](dev/archery/archery/lang/java.py)
- [dev/archery/archery/utils/maven.py](dev/archery/archery/utils/maven.py)

</details>



Arrow Flight RPC is a high-performance, gRPC-based protocol for efficient transport of large datasets over the network. It provides a standardized framework for data services to expose Arrow-formatted data with minimal serialization overhead, supporting streaming transfers, parallel data access, and authentication.

This page documents the Flight protocol specification, its core operations, data model, and implementations across Arrow's language bindings. For information about the Arrow IPC format that Flight uses for data serialization, see [IPC and Feather](#7.2). For cross-language integration testing of Flight, see [Integration Testing Framework](#9.2).

## Protocol Overview

Flight RPC is built on top of gRPC and Protocol Buffers, leveraging bidirectional streaming for efficient data transfer. The protocol defines a set of RPC methods that data services implement, and clients use these methods to discover, retrieve, and upload Arrow data.

### Core Design Principles

| Principle | Description |
|-----------|-------------|
| **Zero-Copy Transfer** | Data is serialized using Arrow IPC format, enabling zero-copy reads on the client side |
| **Parallel Access** | FlightEndpoints can specify multiple locations for parallel data retrieval |
| **Streaming** | All data operations use gRPC streaming to handle datasets larger than memory |
| **Authentication** | Built-in support for various authentication mechanisms via handshake protocol |
| **Extensibility** | DoAction/ListActions allow custom operations beyond standard data transfer |

Sources: [dev/archery/archery/integration/tester.py:210-213](), [dev/archery/archery/integration/tester_java.py:72-85]()

## Flight Protocol Operations

```mermaid
graph TB
    subgraph "Client Operations"
        Client["FlightClient"]
    end
    
    subgraph "Server RPC Methods"
        Handshake["Handshake()<br/>━━━━━━━━━━<br/>Bidirectional authentication"]
        ListFlights["ListFlights()<br/>━━━━━━━━━━<br/>Discover available datasets"]
        GetFlightInfo["GetFlightInfo()<br/>━━━━━━━━━━<br/>Get metadata for dataset"]
        GetSchema["GetSchema()<br/>━━━━━━━━━━<br/>Retrieve schema only"]
        DoGet["DoGet()<br/>━━━━━━━━━━<br/>Download data stream"]
        DoPut["DoPut()<br/>━━━━━━━━━━<br/>Upload data stream"]
        DoExchange["DoExchange()<br/>━━━━━━━━━━<br/>Bidirectional data stream"]
        DoAction["DoAction()<br/>━━━━━━━━━━<br/>Execute custom action"]
        ListActions["ListActions()<br/>━━━━━━━━━━<br/>List available actions"]
    end
    
    subgraph "Server Implementation"
        Server["FlightServerBase"]
    end
    
    Client --> Handshake
    Client --> ListFlights
    Client --> GetFlightInfo
    Client --> GetSchema
    Client --> DoGet
    Client --> DoPut
    Client --> DoExchange
    Client --> DoAction
    Client --> ListActions
    
    Handshake --> Server
    ListFlights --> Server
    GetFlightInfo --> Server
    GetSchema --> Server
    DoGet --> Server
    DoPut --> Server
    DoExchange --> Server
    DoAction --> Server
    ListActions --> Server
```

Sources: [dev/archery/archery/integration/tester.py:262-271](), [dev/archery/archery/integration/tester_cpp.py:36-42]()

### Handshake

The `Handshake()` RPC establishes authentication between client and server. It is a bidirectional streaming call that allows for multi-step authentication protocols.

**Flow:**
1. Client initiates handshake with initial payload
2. Server responds with challenge or token
3. Additional rounds may occur for multi-factor authentication
4. Final result includes bearer token for subsequent requests

### GetFlightInfo

`GetFlightInfo()` retrieves metadata about a dataset without transferring the actual data. The client provides a `FlightDescriptor` identifying the desired dataset, and the server returns a `FlightInfo` object.

**FlightInfo contains:**
- Schema of the dataset
- Total number of records and bytes
- List of `FlightEndpoint` objects specifying where data can be retrieved
- Optional application-specific metadata

This operation enables clients to make informed decisions about data access patterns before initiating expensive data transfers.

### DoGet

`DoGet()` transfers data from server to client as a stream of Arrow record batches. The client provides a `Ticket` (obtained from `FlightInfo`), and the server responds with a stream of `FlightData` messages.

**Data Transfer:**
- First message contains the schema
- Subsequent messages contain record batches in Arrow IPC format
- Server can send data from multiple partitions
- Client reads streaming batches with minimal memory overhead

### DoPut

`DoPut()` uploads data from client to server as a stream of Arrow record batches. The client sends a `FlightDescriptor` followed by the data stream, and the server returns acknowledgment messages.

**Upload Flow:**
- Client sends FlightDescriptor to identify destination
- Client streams record batches in Arrow IPC format
- Server processes batches incrementally
- Server sends PutResult messages to acknowledge receipt

### DoExchange

`DoExchange()` provides bidirectional streaming for complex interactions. Both client and server can send data streams simultaneously, enabling scenarios like iterative computation or data pipeline processing.

**Use Cases:**
- Streaming joins where both sides provide data
- Query execution with intermediate result streaming
- Real-time data processing pipelines

### DoAction and ListActions

`DoAction()` executes custom operations beyond data transfer, while `ListActions()` discovers available actions. These RPCs allow Flight servers to expose domain-specific functionality.

**Examples:**
- Triggering data refresh or cache invalidation
- Executing administrative commands
- Initiating background processing jobs

Sources: [dev/archery/archery/integration/tester_java.py:305-321](), [dev/archery/archery/integration/tester_cpp.py:131-142]()

## Flight Data Model

```mermaid
graph TB
    subgraph "Client Request Objects"
        FlightDescriptor["FlightDescriptor<br/>━━━━━━━━━━<br/>• Type: PATH or CMD<br/>• Path: list of strings<br/>• Cmd: opaque bytes"]
        
        Ticket["Ticket<br/>━━━━━━━━━━<br/>• Opaque bytes<br/>• Server-defined format<br/>• Obtained from FlightInfo"]
    end
    
    subgraph "Server Response Objects"
        FlightInfo["FlightInfo<br/>━━━━━━━━━━<br/>• Schema<br/>• FlightDescriptor<br/>• Endpoints[]<br/>• total_records<br/>• total_bytes"]
        
        FlightEndpoint["FlightEndpoint<br/>━━━━━━━━━━<br/>• Ticket<br/>• Locations[]<br/>• Expiration time"]
        
        Location["Location<br/>━━━━━━━━━━<br/>• URI: grpc://host:port"]
    end
    
    subgraph "Action Objects"
        ActionType["ActionType<br/>━━━━━━━━━━<br/>• Type: string<br/>• Description"]
        
        Action["Action<br/>━━━━━━━━━━<br/>• Type: string<br/>• Body: bytes"]
        
        Result["Result<br/>━━━━━━━━━━<br/>• Body: bytes"]
    end
    
    FlightDescriptor -->|"GetFlightInfo()"| FlightInfo
    FlightInfo -->|"contains"| FlightEndpoint
    FlightEndpoint -->|"contains"| Ticket
    FlightEndpoint -->|"contains"| Location
    Ticket -->|"DoGet()"| FlightData["FlightData stream"]
    
    ActionType -.->|"describes"| Action
    Action -->|"DoAction()"| Result
```

Sources: [dev/archery/archery/integration/tester.py:31-63](), [dev/archery/archery/integration/tester_java.py:149-173]()

### FlightDescriptor

`FlightDescriptor` identifies a particular dataset or operation. It has two variants:

- **PATH**: A hierarchical path represented as a list of strings (e.g., `["database", "schema", "table"]`)
- **CMD**: Opaque command bytes for application-specific semantics (e.g., serialized SQL query)

### Ticket

`Ticket` is an opaque byte array that servers use to identify how to retrieve a specific partition of data. The format is server-defined and typically encodes:
- Partition identifier
- Query execution context
- Access credentials or authorization tokens

Tickets are obtained from `FlightEndpoint` objects within `FlightInfo` responses.

### FlightEndpoint

`FlightEndpoint` specifies where and how to retrieve a data partition:

| Field | Description |
|-------|-------------|
| `ticket` | Ticket to pass to DoGet() |
| `location` | List of URIs where data is available (enables parallel retrieval) |
| `expiration_time` | Optional timestamp when ticket expires |

Multiple endpoints enable parallel data access - clients can issue concurrent DoGet() calls to different locations for the same logical dataset.

### FlightInfo

`FlightInfo` provides comprehensive metadata about a dataset:

| Field | Description |
|-------|-------------|
| `schema` | Arrow schema defining data structure |
| `flight_descriptor` | Descriptor used to request this info |
| `endpoint` | List of FlightEndpoints for data retrieval |
| `total_records` | Total number of rows across all partitions |
| `total_bytes` | Total size in bytes across all partitions |
| `ordered` | Whether endpoints must be consumed in order |

Sources: [dev/archery/archery/integration/tester_java.py:149-158]()

## Authentication and Security

Flight supports multiple authentication mechanisms through the `Handshake()` RPC:

```mermaid
sequenceDiagram
    participant C as FlightClient
    participant S as FlightServer
    
    Note over C,S: Basic Authentication Flow
    C->>S: Handshake(username, password)
    S->>C: HandshakeResponse(bearer_token)
    
    Note over C,S: Subsequent Requests
    C->>S: DoGet(ticket, bearer_token)
    S->>C: FlightData stream
    
    Note over C,S: Custom Authentication Flow
    C->>S: Handshake(initial_payload)
    S->>C: HandshakeResponse(challenge)
    C->>S: HandshakeRequest(response)
    S->>C: HandshakeResponse(bearer_token)
```

### Authentication Methods

| Method | Description |
|--------|-------------|
| **Basic Authentication** | Username/password sent in initial handshake request |
| **Token-Based** | Pre-obtained token passed in gRPC metadata |
| **Mutual TLS** | Certificate-based authentication at gRPC transport layer |
| **Custom** | Application-specific multi-round protocols via Handshake() |

After successful authentication, servers issue a bearer token that clients include in metadata for subsequent requests. The token format is server-defined.

### Transport Security

Flight relies on gRPC's built-in TLS support for transport encryption. Servers can require TLS and optionally enforce mutual TLS for certificate-based client authentication.

Sources: [dev/archery/archery/integration/tester_java.py:323-349](), [dev/archery/archery/integration/tester_cpp.py:104-129]()

## Language Implementations

Arrow provides Flight implementations across multiple languages, each following the same protocol specification but with language-specific APIs.

### C++ Implementation

The C++ implementation serves as the reference implementation for Flight.

**Key Components:**

| Class | Description |
|-------|-------------|
| `arrow::flight::FlightClient` | Client for making Flight RPC calls |
| `arrow::flight::FlightServerBase` | Base class for implementing Flight servers |
| `arrow::flight::FlightCallOptions` | Options for individual RPC calls (timeout, headers) |
| `arrow::flight::Location` | URI representing a Flight service endpoint |

**Test Executables:**
- Server: `flight-test-integration-server` [dev/archery/archery/integration/tester_cpp.py:36-37]()
- Client: `flight-test-integration-client` [dev/archery/archery/integration/tester_cpp.py:38-42]()

**Server Startup:**
```
flight-test-integration-server -port=0 [-scenario scenario_name]
```
Output: `Server listening on localhost:PORT`

Sources: [dev/archery/archery/integration/tester_cpp.py:36-42](), [dev/archery/archery/integration/tester_cpp.py:104-142]()

### Python Implementation (PyArrow)

PyArrow provides Flight bindings through the `pyarrow.flight` module.

**Key Classes:**
- `pyarrow.flight.FlightClient` - Client for Flight operations
- `pyarrow.flight.FlightServerBase` - Base class for servers
- `pyarrow.flight.FlightDescriptor` - Dataset descriptor
- `pyarrow.flight.Ticket` - Data retrieval token
- `pyarrow.flight.FlightInfo` - Dataset metadata

**Example Server Method Signatures:**
```python
def do_get(self, context, ticket):
    # Return generator of RecordBatch
    
def do_put(self, context, descriptor, reader):
    # Process incoming RecordBatch stream
    
def get_flight_info(self, context, descriptor):
    # Return FlightInfo object
```

Sources: Referenced in integration test infrastructure

### Java Implementation

Java Flight implementation is part of the `arrow-flight` Maven module.

**Maven Artifacts:**
- `arrow-flight-core` - Core Flight protocol implementation
- `flight-integration-tests` - Integration test harness

**Key Classes:**
- `org.apache.arrow.flight.FlightClient` - Client implementation
- `org.apache.arrow.flight.FlightServer` - Server implementation
- `org.apache.arrow.flight.FlightProducer` - Interface for data production
- `org.apache.arrow.flight.Location` - Service location

**Integration Test Classes:**
- Server: `org.apache.arrow.flight.integration.tests.IntegrationTestServer` [dev/archery/archery/integration/tester_java.py:81-82]()
- Client: `org.apache.arrow.flight.integration.tests.IntegrationTestClient` [dev/archery/archery/integration/tester_java.py:83-85]()

**Flight JAR:**
```
java/flight/flight-integration-tests/target/
  flight-integration-tests-{version}-jar-with-dependencies.jar
```

Sources: [dev/archery/archery/integration/tester_java.py:72-85](), [dev/archery/archery/integration/tester_java.py:305-349](), [dev/archery/archery/lang/java.py:37-39]()

### Go Implementation

Go Flight implementation is in the `go/arrow/flight` package.

**Test Executables:**
- Server: `arrow-flight-integration-server` in `$GOBIN` [dev/archery/archery/integration/tester_go.py:38]()
- Client: `arrow-flight-integration-client` in `$GOBIN` [dev/archery/archery/integration/tester_go.py:39-43]()

**Server Command:**
```bash
arrow-flight-integration-server -port=0 [-scenario scenario_name]
```

Sources: [dev/archery/archery/integration/tester_go.py:38-43](), [dev/archery/archery/integration/tester_go.py:93-131]()

### Rust Implementation

Rust Flight implementation is in the `arrow-flight` crate.

**Test Executables:**
- Server: `flight-test-integration-server` [dev/archery/archery/integration/tester_rust.py:36-37]()
- Client: `flight-test-integration-client` [dev/archery/archery/integration/tester_rust.py:38-42]()

Built from source in `rust/target/debug/` directory.

Sources: [dev/archery/archery/integration/tester_rust.py:36-42](), [dev/archery/archery/integration/tester_rust.py:90-128]()

### C# Implementation

C# Flight implementation provides client and server capabilities for .NET applications.

**Capabilities:**
- Flight client for data retrieval
- Flight server for data serving
- Integration with .NET async/await patterns

Sources: Referenced in high-level architecture diagrams

## Flight SQL

Flight SQL is an extension of Arrow Flight that provides a standardized way to interact with SQL databases using the Flight protocol. It defines specific `FlightDescriptor` command formats and action types for SQL operations.

**Standard Commands:**
- `CommandStatementQuery` - Execute SQL query and return results
- `CommandPreparedStatementQuery` - Execute prepared statement
- `CommandGetTables` - Retrieve table metadata
- `CommandGetCatalogs` - List available catalogs
- `CommandGetSchemas` - List schemas
- `CommandGetTableTypes` - Get table type information

**Standard Actions:**
- `CreatePreparedStatement` - Create prepared statement
- `ClosePreparedStatement` - Release prepared statement resources

Flight SQL enables database vendors to expose SQL query capabilities through Flight, providing:
- Efficient bulk data transfer for query results
- Standardized metadata operations
- Support for prepared statements and parameterized queries
- Authentication and authorization integration

## Integration Testing

Flight integration testing validates cross-language compatibility by running client/server combinations across all implementations.

### Test Architecture

```mermaid
graph LR
    subgraph "Archery Orchestration"
        Archery["archery integration<br/>━━━━━━━━━━<br/>Python test runner"]
    end
    
    subgraph "Language Testers"
        JavaTester["JavaTester<br/>━━━━━━━━━━<br/>FLIGHT_SERVER=True<br/>FLIGHT_CLIENT=True"]
        CppTester["CppTester<br/>━━━━━━━━━━<br/>FLIGHT_SERVER=True<br/>FLIGHT_CLIENT=True"]
        GoTester["GoTester<br/>━━━━━━━━━━<br/>FLIGHT_SERVER=True<br/>FLIGHT_CLIENT=True"]
        RustTester["RustTester<br/>━━━━━━━━━━<br/>FLIGHT_SERVER=True<br/>FLIGHT_CLIENT=True"]
    end
    
    subgraph "Test Scenarios"
        BasicScenario["Basic Data Transfer<br/>━━━━━━━━━━<br/>Simple DoGet/DoPut"]
        AuthScenario["Authentication<br/>━━━━━━━━━━<br/>Token validation"]
        ErrorScenario["Error Handling<br/>━━━━━━━━━━<br/>Invalid requests"]
    end
    
    Archery --> JavaTester
    Archery --> CppTester
    Archery --> GoTester
    Archery --> RustTester
    
    JavaTester --> BasicScenario
    CppTester --> BasicScenario
    GoTester --> BasicScenario
    RustTester --> BasicScenario
    
    JavaTester --> AuthScenario
    CppTester --> AuthScenario
    GoTester --> AuthScenario
    RustTester --> AuthScenario
```

Sources: [dev/archery/archery/integration/tester.py:210-213](), [dev/archery/archery/integration/tester_java.py:234-241](), [dev/archery/archery/integration/tester_cpp.py:48-56]()

### Tester Interface

Each language implements the `Tester` interface with Flight capabilities:

```python
class Tester:
    FLIGHT_SERVER = True/False  # Can implement Flight server
    FLIGHT_CLIENT = True/False  # Can implement Flight client
    
    @contextlib.contextmanager
    def flight_server(self, scenario_name=None):
        # Start server on port 0 (dynamic allocation)
        # Yield port number
        # Cleanup on exit
    
    def flight_request(self, port, json_path=None, scenario_name=None):
        # Execute client request against server
```

Sources: [dev/archery/archery/integration/tester.py:206-271]()

### Test Execution Flow

**Server Startup:**
1. Tester starts Flight server with `flight_server()` context manager
2. Server binds to `localhost:0` (OS assigns free port)
3. Server prints: `"Server listening on localhost:PORT"`
4. Tester parses port from stdout

**Client Request:**
1. Tester invokes `flight_request(port, scenario_name="...")` 
2. Client connects to `localhost:PORT`
3. Client executes scenario-specific operations
4. Client validates results and exits with success/failure code

**Cross-Language Matrix:**
All combinations of (language_server × language_client) are tested to ensure protocol compatibility.

Sources: [dev/archery/archery/integration/tester_java.py:323-349](), [dev/archery/archery/integration/tester_cpp.py:104-142](), [dev/archery/archery/integration/tester_go.py:93-131](), [dev/archery/archery/integration/tester_rust.py:90-128]()

### Scenario-Based Testing

Flight integration tests use named scenarios to validate specific protocol features:

| Scenario Type | Description |
|---------------|-------------|
| **Data Transfer** | Basic DoGet/DoPut with various data types |
| **Authentication** | Handshake with bearer token validation |
| **Metadata** | GetFlightInfo, GetSchema operations |
| **Error Handling** | Invalid tickets, unauthorized access |
| **Streaming** | Large datasets, backpressure handling |

Scenarios are defined in both server and client implementations. The test framework passes the scenario name via command-line argument:

**Java Server Example:**
```bash
java -cp flight-integration-tests.jar \
  org.apache.arrow.flight.integration.tests.IntegrationTestServer \
  -port 0 -scenario auth_basic_proto
```

**Java Client Example:**
```bash
java -cp flight-integration-tests.jar \
  org.apache.arrow.flight.integration.tests.IntegrationTestClient \
  -port PORT -scenario auth_basic_proto
```

Sources: [dev/archery/archery/integration/tester_java.py:305-349](), [dev/archery/archery/integration/tester_cpp.py:131-142]()

### Java-Specific Test Configuration

Java Flight tests require specific JVM options for proper operation:

```java
String[] JAVA_OPTS = {
    "-Dio.netty.tryReflectionSetAccessible=true",
    "-Darrow.struct.conflict.policy=CONFLICT_APPEND",
    "--add-opens=java.base/java.nio=org.apache.arrow.memory.core,ALL-UNNAMED",
    "--add-reads=org.apache.arrow.flight.core=ALL-UNNAMED",
    "-XX:-UsePerfData"  // Avoid /tmp/hsperfdata issues
}
```

These options enable:
- Netty reflection for zero-copy buffer access
- Java module system compatibility
- Memory pool configuration
- Performance data collection control

Sources: [dev/archery/archery/integration/tester_java.py:47-53](), [dev/archery/archery/integration/tester_java.py:245-249](), [dev/archery/archery/lang/java.py:37-54]()

---

