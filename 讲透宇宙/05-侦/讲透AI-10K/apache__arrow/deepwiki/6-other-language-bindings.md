<!-- source: DeepWiki mcp.deepwiki.com · repo apache/arrow · page 6 Other Language Bindings · fetched 2026-11-19 -->

# Other Language Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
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
- [docs/source/developers/java/building.rst](docs/source/developers/java/building.rst)

</details>



This page covers the language bindings for Apache Arrow beyond Python and R. While Python (PyArrow) and R have dedicated sections due to their tight C++ integration and extensive feature sets, this page documents Java, C#, JavaScript, Go, Rust, and Ruby implementations. Each binding provides access to Arrow's columnar format through different integration strategies.

## Language Binding Architecture

Apache Arrow supports multiple language bindings through three primary integration strategies:

1. **JNI Bridge (Java)**: Uses Java Native Interface to call into C++ implementations
2. **Native Implementations (JavaScript, C#, Rust)**: Independent implementations of the Arrow format specification
3. **CGo Integration (Go)**: Go implementation with C interop for the C Data Interface
4. **GObject Bindings (Ruby)**: Uses Arrow GLib wrapper for dynamic language integration

All implementations support the **C Data Interface**, enabling zero-copy data exchange between any Arrow-enabled language without shared C++ dependencies.

**Diagram: Language Binding Integration Patterns**

```mermaid
graph TB
    subgraph "Core C++ Library"
        CPP_LIB["libarrow.so/dll"]
        CPP_FLIGHT["Flight C++"]
        C_DATA["C Data Interface<br/>ArrowSchema/ArrowArray"]
    end
    
    subgraph "JNI-Based"
        JAVA_VECTOR["Java ValueVector"]
        JAVA_FLIGHT["Java Flight"]
        JNI["JNI Bridge"]
    end
    
    subgraph "Native Implementations"
        JS_IMPL["JS/TypeScript<br/>Pure Implementation"]
        CSHARP_IMPL["C# Apache.Arrow<br/>.NET Implementation"]
        RUST_IMPL["Rust arrow-rs<br/>Native Implementation"]
    end
    
    subgraph "CGo-Based"
        GO_ARRAY["Go arrow.Array"]
        GO_CGO["CGo Layer"]
    end
    
    subgraph "GObject-Based"
        GLIB["Arrow GLib Wrapper"]
        RUBY_GEM["red-arrow Ruby Gem"]
    end
    
    CPP_LIB --> JNI
    JNI --> JAVA_VECTOR
    CPP_FLIGHT --> JAVA_FLIGHT
    
    CPP_LIB --> C_DATA
    C_DATA -.->|Import/Export| JAVA_VECTOR
    C_DATA -.->|Import/Export| JS_IMPL
    C_DATA -.->|Import/Export| CSHARP_IMPL
    C_DATA -.->|Import/Export| RUST_IMPL
    C_DATA --> GO_CGO
    GO_CGO --> GO_ARRAY
    
    CPP_LIB --> GLIB
    GLIB --> RUBY_GEM
    
    style C_DATA fill:#f9f9f9
```

Sources: [dev/archery/archery/integration/tester_java.py:1-356](), [dev/archery/archery/integration/tester_go.py:1-241](), [dev/archery/archery/integration/tester_js.py:1-75](), [dev/archery/archery/integration/tester_rust.py:1-228]()

## Java

The Java implementation (`arrow-java`) provides a complete Arrow implementation with JNI bridges to C++ for high-performance operations. Java is a first-class Arrow implementation with production-grade features.

### Architecture

**Diagram: Java Arrow Components and Build System**

```mermaid
graph TB
    subgraph "Build System"
        POM["java/pom.xml<br/>Maven Build"]
        MAVEN_PROPS["Maven Properties<br/>JDK 17+"]
    end
    
    subgraph "Core Java Modules"
        VECTOR["arrow-vector<br/>ValueVector Hierarchy"]
        MEMORY["arrow-memory<br/>BufferAllocator"]
        FORMAT["arrow-format<br/>Flatbuffers Schema"]
    end
    
    subgraph "I/O and File Formats"
        IPC["arrow-ipc<br/>RecordBatch Streaming"]
        PARQUET["arrow-compression<br/>Codec Support"]
        JDBC["arrow-jdbc<br/>JDBC Integration"]
    end
    
    subgraph "Compute and Query"
        DATASET["arrow-dataset<br/>Scanner API"]
        FLIGHT["arrow-flight<br/>RPC Framework"]
        FLIGHT_SQL["arrow-flight-sql<br/>SQL over Flight"]
    end
    
    subgraph "C Data Interface"
        C_DATA_JAVA["arrow-c-data<br/>ArrowArray/ArrowSchema"]
        JNI_LAYER["JNI Bridge"]
    end
    
    subgraph "Integration Testing"
        TOOLS_JAR["arrow-tools-{version}.jar<br/>Integration Test Executable"]
        FLIGHT_JAR["flight-integration-tests.jar<br/>Flight Test Server/Client"]
    end
    
    POM --> VECTOR
    POM --> MEMORY
    POM --> FORMAT
    POM --> IPC
    POM --> DATASET
    POM --> FLIGHT
    POM --> C_DATA_JAVA
    
    VECTOR --> MEMORY
    VECTOR --> FORMAT
    IPC --> VECTOR
    DATASET --> IPC
    FLIGHT --> IPC
    FLIGHT_SQL --> FLIGHT
    C_DATA_JAVA --> JNI_LAYER
    
    POM --> TOOLS_JAR
    POM --> FLIGHT_JAR
    
    style C_DATA_JAVA fill:#f9f9f9
```

Sources: [dev/archery/archery/integration/tester_java.py:36-86](), [dev/archery/archery/lang/java.py:1-88]()

### Maven Build Configuration

The Java build uses Maven with specific JVM options for memory management and module access:

**Table: Required Java Options**

| Option | Purpose |
|--------|---------|
| `--add-opens=java.base/java.nio=org.apache.arrow.memory.core,ALL-UNNAMED` | Allows Arrow memory module to access NIO internals |
| `-Darrow.memory.debug.allocator=true` | Enables memory debugging (integration tests only) |
| `-Dio.netty.tryReflectionSetAccessible=true` | Netty reflection configuration |
| `-Darrow.struct.conflict.policy=CONFLICT_APPEND` | Struct field conflict resolution |
| `-XX:-UsePerfData` | Avoids `/tmp/hsperfdata_*` access issues |

Sources: [dev/archery/archery/integration/tester_java.py:47-53](), [dev/archery/archery/lang/java.py:36-55]()

### ValueVector Hierarchy

Java Arrow represents columnar data using the `ValueVector` interface with type-specific implementations:

**Core Types:**
- `IntVector`, `BigIntVector`, `Float4Vector`, `Float8Vector` - Numeric types
- `VarCharVector`, `VarBinaryVector` - Variable-length data
- `ListVector`, `StructVector`, `MapVector` - Nested types
- `DictionaryVector` - Dictionary-encoded data

**Memory Management:**
- `BufferAllocator` - Hierarchical memory allocation with reference counting
- `RootAllocator` - Top-level allocator for the JVM
- `ArrowBuf` - Reference-counted buffer wrapping Netty ByteBuf

Sources: [dev/archery/archery/integration/tester_java.py:102-145]()

### C Data Interface Integration

Java supports the C Data Interface through the `arrow-c-data` module using JPype for integration testing:

**Diagram: Java C Data Interface Flow**

```mermaid
graph LR
    subgraph "Java Side"
        JSON_FILE["JsonFileReader"]
        VECTOR_ROOT["VectorSchemaRoot"]
        DICT_PROVIDER["DictionaryProvider"]
        EXPORT["Data.exportVectorSchemaRoot()"]
        IMPORT["Data.importIntoVectorSchemaRoot()"]
    end
    
    subgraph "C Data Interface"
        ARROW_SCHEMA["ArrowSchema struct<br/>Pointer wrapped by ArrowSchema.wrap()"]
        ARROW_ARRAY["ArrowArray struct<br/>Pointer wrapped by ArrowArray.wrap()"]
    end
    
    subgraph "Other Languages"
        OTHER_IMPORT["C++ / Python / Go<br/>Import"]
        OTHER_EXPORT["C++ / Python / Go<br/>Export"]
    end
    
    JSON_FILE --> VECTOR_ROOT
    JSON_FILE --> DICT_PROVIDER
    VECTOR_ROOT --> EXPORT
    DICT_PROVIDER --> EXPORT
    EXPORT --> ARROW_SCHEMA
    EXPORT --> ARROW_ARRAY
    
    ARROW_SCHEMA --> OTHER_IMPORT
    ARROW_ARRAY --> OTHER_IMPORT
    
    OTHER_EXPORT --> ARROW_SCHEMA
    OTHER_EXPORT --> ARROW_ARRAY
    ARROW_SCHEMA --> IMPORT
    ARROW_ARRAY --> IMPORT
    IMPORT --> VECTOR_ROOT
    
    style ARROW_SCHEMA fill:#f9f9f9
    style ARROW_ARRAY fill:#f9f9f9
```

Sources: [dev/archery/archery/integration/tester_java.py:147-231]()

### Flight RPC

Java provides complete Flight server and client implementations:

**Integration Test Components:**
- Flight Server: `org.apache.arrow.flight.integration.tests.IntegrationTestServer`
- Flight Client: `org.apache.arrow.flight.integration.tests.IntegrationTestClient`
- JAR: `flight-integration-tests-{version}-jar-with-dependencies.jar`

The server listens on a free port (port 0) and outputs the actual port to stdout for client discovery.

Sources: [dev/archery/archery/integration/tester_java.py:80-350]()

### Integration Testing

Java integration testing uses three main JAR files:

| JAR | Purpose | Main Classes |
|-----|---------|--------------|
| `arrow-tools-{version}.jar` | IPC format testing | `org.apache.arrow.tools.Integration` |
| `arrow-c-data-{version}.jar` | C Data Interface testing | `org.apache.arrow.c.Data` |
| `flight-integration-tests-{version}.jar` | Flight RPC testing | Flight server/client implementations |

**Test Operations:**
- `VALIDATE` - Validate Arrow IPC file against JSON
- `JSON_TO_ARROW` - Convert JSON integration file to Arrow IPC
- Stream ↔ File conversion

Sources: [dev/archery/archery/integration/tester_java.py:56-79](), [dev/archery/archery/integration/tester_java.py:233-356]()

## C#

The C# implementation (`Apache.Arrow`) is a native .NET implementation of the Arrow format specification, independent of the C++ library.

### Architecture

The C# binding provides:
- Native .NET implementation of Arrow types
- `Apache.Arrow.Flight` for Flight RPC support
- Integration with .NET memory management
- Support for .NET 8.0+

The implementation is built and tested in integration tests using the .NET SDK installed via `dotnet-install.sh`.

**Environment Configuration:**
- `DOTNET_ROOT=/opt/dotnet`
- Installed via: `curl -sSL https://dot.net/v1/dotnet-install.sh | bash /dev/stdin -Channel 8.0`

Sources: [ci/docker/conda-integration.dockerfile:53-55]()

### Integration Testing

C# is included in cross-language integration testing but maintains a separate implementation from C++. The C Data Interface enables zero-copy data exchange with other Arrow implementations.

Sources: [ci/docker/conda-integration.dockerfile:18-79]()

## JavaScript

The JavaScript implementation (`arrow-js`) is a pure TypeScript implementation of Arrow, designed for browser and Node.js environments.

### Architecture and Build System

**Diagram: JavaScript Arrow Structure**

```mermaid
graph TB
    subgraph "Source Structure"
        JS_ROOT["js/ directory<br/>ARROW_JS_ROOT env var"]
        PACKAGE_JSON["package.json<br/>Yarn workspace"]
        TSCONFIG["tsconfig.json<br/>TypeScript config"]
    end
    
    subgraph "Core Modules"
        ARROW_PKG["@apache-arrow/arrow<br/>Main package"]
        VECTOR["Vector classes<br/>Type-specific vectors"]
        TABLE["Table/RecordBatch<br/>Columnar structures"]
        BUILDER["Builder classes<br/>Data construction"]
    end
    
    subgraph "I/O and Formats"
        IPC_READER["RecordBatchReader<br/>Streaming/File"]
        IPC_WRITER["RecordBatchWriter<br/>Streaming/File"]
        JSON_IO["JSON integration<br/>Test format support"]
    end
    
    subgraph "Integration Test Binaries"
        INTEGRATION_TS["bin/integration.ts<br/>VALIDATE mode"]
        JSON_TO_ARROW["bin/json-to-arrow.ts<br/>Conversion tool"]
        STREAM_TO_FILE["bin/stream-to-file.ts<br/>Format conversion"]
        FILE_TO_STREAM["bin/file-to-stream.ts<br/>Format conversion"]
    end
    
    JS_ROOT --> PACKAGE_JSON
    JS_ROOT --> ARROW_PKG
    ARROW_PKG --> VECTOR
    ARROW_PKG --> TABLE
    ARROW_PKG --> BUILDER
    ARROW_PKG --> IPC_READER
    ARROW_PKG --> IPC_WRITER
    
    IPC_READER --> JSON_IO
    IPC_WRITER --> JSON_IO
    
    JS_ROOT --> INTEGRATION_TS
    JS_ROOT --> JSON_TO_ARROW
    JS_ROOT --> STREAM_TO_FILE
    JS_ROOT --> FILE_TO_STREAM
```

Sources: [dev/archery/archery/integration/tester_js.py:24-75]()

### Integration Testing

The JavaScript implementation supports IPC format testing through TypeScript executables:

**Integration Test Executables:**

| Script | Purpose |
|--------|---------|
| `bin/integration.ts` | Validates Arrow IPC files against JSON integration files |
| `bin/json-to-arrow.ts` | Converts JSON integration format to Arrow IPC |
| `bin/stream-to-file.ts` | Converts Arrow IPC stream to file format |
| `bin/file-to-stream.ts` | Converts Arrow IPC file to stream format |

**Test Capabilities:**
- Producer: Can generate Arrow IPC from JSON ✓
- Consumer: Can validate Arrow IPC against JSON ✓
- Flight Server: Not implemented
- Flight Client: Not implemented
- C Data Interface: Not implemented in integration tests

All integration tests run with `cwd=ARROW_JS_ROOT` to use the Yarn workspace.

Sources: [dev/archery/archery/integration/tester_js.py:32-75](), [dev/archery/archery/integration/tester.py:202-278]()

## Go, Rust, and Ruby

These implementations take different approaches to Arrow integration, each suited to their language ecosystems.

### Go (arrow-go)

The Go implementation provides an idiomatic Go API with minimal CGo usage, relying on CGo only for C Data Interface interop.

**Diagram: Go Arrow Integration Architecture**

```mermaid
graph TB
    subgraph "Go Package Structure"
        GOPATH_BIN["$GOBIN<br/>Binary Location"]
        INTEGRATION_EXE["arrow-json-integration-test<br/>Test executable"]
        STREAM_TO_FILE["arrow-stream-to-file"]
        FILE_TO_STREAM["arrow-file-to-stream"]
        FLIGHT_SERVER["arrow-flight-integration-server"]
        FLIGHT_CLIENT["arrow-flight-integration-client"]
    end
    
    subgraph "Go Source Modules"
        ARROW_PKG["arrow package<br/>Core types"]
        ARRAY_PKG["array package<br/>Type implementations"]
        MEMORY_PKG["memory package<br/>Allocation"]
        FLIGHT_PKG["flight package<br/>RPC implementation"]
    end
    
    subgraph "CGo C Data Interface"
        CDATA_DIR["go/arrow/internal/cdata_integration"]
        GO_INTEGRATION_DLL["arrow_go_integration.so/dylib/dll"]
        EXPORT_FUNCS["ArrowGo_ExportSchemaFromJson<br/>ArrowGo_ExportBatchFromJson"]
        IMPORT_FUNCS["ArrowGo_ImportSchemaAndCompareToJson<br/>ArrowGo_ImportBatchAndCompareToJson"]
        GC_FUNCS["ArrowGo_BytesAllocated<br/>ArrowGo_RunGC<br/>ArrowGo_FreeError"]
    end
    
    subgraph "C Data Interface Structs"
        C_SCHEMA["ArrowSchema<br/>uintptr_t pointer"]
        C_ARRAY["ArrowArray<br/>uintptr_t pointer"]
    end
    
    GOPATH_BIN --> INTEGRATION_EXE
    GOPATH_BIN --> STREAM_TO_FILE
    GOPATH_BIN --> FILE_TO_STREAM
    GOPATH_BIN --> FLIGHT_SERVER
    GOPATH_BIN --> FLIGHT_CLIENT
    
    ARROW_PKG --> ARRAY_PKG
    ARROW_PKG --> MEMORY_PKG
    ARROW_PKG --> FLIGHT_PKG
    
    CDATA_DIR --> GO_INTEGRATION_DLL
    GO_INTEGRATION_DLL --> EXPORT_FUNCS
    GO_INTEGRATION_DLL --> IMPORT_FUNCS
    GO_INTEGRATION_DLL --> GC_FUNCS
    
    EXPORT_FUNCS --> C_SCHEMA
    EXPORT_FUNCS --> C_ARRAY
    IMPORT_FUNCS --> C_SCHEMA
    IMPORT_FUNCS --> C_ARRAY
    
    style GO_INTEGRATION_DLL fill:#f9f9f9
    style C_SCHEMA fill:#f9f9f9
    style C_ARRAY fill:#f9f9f9
```

Sources: [dev/archery/archery/integration/tester_go.py:29-48](), [dev/archery/archery/integration/tester_go.py:140-241]()

**Key Features:**
- Pure Go implementation of Arrow format
- CGo only for C Data Interface (uintptr_t pointer passing)
- Full Flight server and client support
- Memory tracking via `ArrowGo_BytesAllocated()` and `ArrowGo_RunGC()`
- Error handling with `ArrowGo_FreeError()` to release Go-allocated strings

**Environment Variables:**
- `GOPATH` - Go workspace (defaults to `~/go`)
- `GOBIN` - Binary installation directory (defaults to `$GOPATH/bin`)

Sources: [dev/archery/archery/integration/tester_go.py:30-43](), [dev/archery/archery/integration/tester_go.py:51-138]()

### Rust (arrow-rs)

The Rust implementation is maintained in a separate `arrow-rs` repository and must be cloned to `rust/` for integration testing.

**Diagram: Rust Integration Testing Setup**

```mermaid
graph TB
    subgraph "Repository Structure"
        ARROW_ROOT["arrow/ directory"]
        RUST_DIR["rust/ directory<br/>(clone of arrow-rs)"]
        BUILD_DIR["Build directory<br/>rust/target/debug"]
    end
    
    subgraph "Integration Binaries"
        INTEGRATION_EXE["arrow-json-integration-test"]
        STREAM_TO_FILE["arrow-stream-to-file"]
        FILE_TO_STREAM["arrow-file-to-stream"]
        FLIGHT_SERVER["flight-test-integration-server"]
        FLIGHT_CLIENT["flight-test-integration-client"]
    end
    
    subgraph "C Data Interface Library"
        INTEGRATION_DLL["libarrow_integration_testing.so/dylib/dll"]
        EXPORT_FUNCS["arrow_rs_cdata_integration_export_*"]
        IMPORT_FUNCS["arrow_rs_cdata_integration_import_*"]
        FREE_FUNC["arrow_rs_free_error"]
    end
    
    subgraph "Build Configuration"
        CARGO["Cargo.toml"]
        ARROW_TEST_DATA["ARROW_TEST_DATA env var"]
        PARQUET_TEST_DATA["PARQUET_TEST_DATA env var"]
        RUSTFLAGS["RUSTFLAGS=-C debuginfo=1"]
    end
    
    ARROW_ROOT --> RUST_DIR
    RUST_DIR --> BUILD_DIR
    
    BUILD_DIR --> INTEGRATION_EXE
    BUILD_DIR --> STREAM_TO_FILE
    BUILD_DIR --> FILE_TO_STREAM
    BUILD_DIR --> FLIGHT_SERVER
    BUILD_DIR --> FLIGHT_CLIENT
    BUILD_DIR --> INTEGRATION_DLL
    
    INTEGRATION_DLL --> EXPORT_FUNCS
    INTEGRATION_DLL --> IMPORT_FUNCS
    INTEGRATION_DLL --> FREE_FUNC
    
    CARGO --> RUSTFLAGS
    CARGO --> ARROW_TEST_DATA
    CARGO --> PARQUET_TEST_DATA
    
    style INTEGRATION_DLL fill:#f9f9f9
```

Sources: [ci/scripts/rust_build.sh:1-66](), [dev/archery/archery/integration/tester_rust.py:29-46]()

**Build Process:**

The Rust build is handled by `ci/scripts/rust_build.sh`:

```
# Build only integration testing binaries
cargo build -p arrow-integration-testing --target-dir "${build_dir}"

# Environment variables
export ARROW_TEST_DATA=${arrow_dir}/testing/data
export PARQUET_TEST_DATA=${arrow_dir}/cpp/submodules/parquet-testing/data
export RUSTFLAGS="-C debuginfo=1"  # Reduce debug symbols for faster builds
```

**Integration Testing:**

The Rust implementation requires explicit opt-in via `ARCHERY_INTEGRATION_WITH_RUST` environment variable. If the `rust/` directory is missing, the build script provides instructions to clone `arrow-rs`.

**C Data Interface:**

Rust's C Data Interface functions use `uintptr_t` for pointer passing and dynamically allocate error strings that must be freed with `arrow_rs_free_error()`.

Sources: [ci/scripts/rust_build.sh:20-66](), [dev/archery/archery/integration/tester_rust.py:137-228]()

### Ruby (red-arrow)

Ruby support is implemented through Arrow GLib, providing GObject Introspection bindings for dynamic languages.

**Diagram: Ruby/GLib Architecture**

```mermaid
graph TB
    subgraph "C++ Layer"
        CPP_LIB["libarrow.so"]
        CPP_FLIGHT["libarrow-flight.so"]
        CPP_DATASET["libarrow-dataset.so"]
        PARQUET_LIB["libparquet.so"]
    end
    
    subgraph "GLib Wrapper Layer"
        ARROW_GLIB["libarrow-glib.so<br/>Arrow GLib wrapper"]
        FLIGHT_GLIB["libarrow-flight-glib.so"]
        DATASET_GLIB["libarrow-dataset-glib.so"]
        PARQUET_GLIB["libparquet-glib.so"]
        GANDIVA_GLIB["libgandiva-glib.so"]
    end
    
    subgraph "GObject Introspection"
        GI_TYPELIB["Arrow-1.0.typelib<br/>GI metadata"]
        GI_SYSTEM["GObject Introspection<br/>FFI bindings"]
    end
    
    subgraph "Ruby Gems"
        RED_ARROW["red-arrow<br/>Core gem"]
        RED_ARROW_DATASET["red-arrow-dataset"]
        RED_PARQUET["red-parquet"]
        RED_ARROW_FLIGHT["red-arrow-flight"]
        RED_ARROW_FLIGHT_SQL["red-arrow-flight-sql"]
        RED_GANDIVA["red-gandiva"]
    end
    
    CPP_LIB --> ARROW_GLIB
    CPP_FLIGHT --> FLIGHT_GLIB
    CPP_DATASET --> DATASET_GLIB
    PARQUET_LIB --> PARQUET_GLIB
    
    ARROW_GLIB --> GI_TYPELIB
    FLIGHT_GLIB --> GI_TYPELIB
    DATASET_GLIB --> GI_TYPELIB
    PARQUET_GLIB --> GI_TYPELIB
    GANDIVA_GLIB --> GI_TYPELIB
    
    GI_TYPELIB --> GI_SYSTEM
    GI_SYSTEM --> RED_ARROW
    
    RED_ARROW --> RED_ARROW_DATASET
    RED_ARROW --> RED_PARQUET
    RED_ARROW --> RED_ARROW_FLIGHT
    RED_ARROW_FLIGHT --> RED_ARROW_FLIGHT_SQL
    RED_ARROW --> RED_GANDIVA
```

Sources: [dev/archery/archery/integration/tester.py:1-278]()

**Ruby Gem Ecosystem:**

| Gem | Purpose | Wrapped Library |
|-----|---------|-----------------|
| `red-arrow` | Core Arrow types and operations | `libarrow-glib` |
| `red-arrow-dataset` | Multi-file dataset scanning | `libarrow-dataset-glib` |
| `red-parquet` | Parquet format support | `libparquet-glib` |
| `red-arrow-flight` | Flight RPC client/server | `libarrow-flight-glib` |
| `red-arrow-flight-sql` | Flight SQL protocol | `libarrow-flight-sql-glib` |
| `red-gandiva` | LLVM-based expression compiler | `libgandiva-glib` |
| `red-arrow-cuda` | CUDA GPU support | `libarrow-cuda-glib` |

The GLib wrapper enables Ruby and other GObject Introspection-compatible languages (Python via PyGObject, Vala, etc.) to use Arrow without custom C extensions.

Sources: [dev/archery/archery/integration/tester.py:202-278]()

## Packaging and Distribution

All language bindings are distributed through platform-specific package managers:

### Operating System Packages

Arrow provides official packages for multiple Linux distributions, which include language bindings:

```mermaid
graph TD
    subgraph "Debian-based"
        APT["APT Repository"]
        DEBIAN["Debian Packages"]
        UBUNTU["Ubuntu Packages"]
    end

    subgraph "RPM-based"
        YUM["Yum/DNF Repository"]
        RHEL["RHEL/CentOS Packages"]
        FEDORA["Fedora Packages"]
        AMAZON["Amazon Linux Packages"]
        ALMALINUX["AlmaLinux Packages"]
    end

    APT --> DEBIAN
    APT --> UBUNTU
    YUM --> RHEL
    YUM --> FEDORA
    YUM --> AMAZON
    YUM --> ALMALINUX
```

Sources: [dev/tasks/linux-packages/apache-arrow/yum/arrow.spec.in:1-563](), [dev/tasks/linux-packages/apache-arrow/debian/control.in:1-563](), [dev/release/verify-release-candidate.sh:202-266](), [dev/release/verify-release-candidate.sh:267-303]()

### Language-Specific Package Distribution

Each language binding is also available through its native package manager:

| Language | Package Manager | Package Name |
|----------|-----------------|--------------|
| Go | Go modules | `github.com/apache/arrow/go/arrow` |
| Ruby | RubyGems | `red-arrow`, `red-parquet`, etc. |

Sources: [dev/release/verify-release-candidate.sh:719-753](), [dev/tasks/tasks.yml:94-97]()

## Verification Process

Arrow maintains a comprehensive verification process to ensure that all language bindings are properly tested before release:

```mermaid
graph LR
    subgraph "Verification Process"
        SOURCE["Source Verification"]
        CPP["C++ Test"]
        BINDINGS["Language Bindings Tests"]
        INTEGRATION["Integration Tests"]
        PACKAGES["Package Tests"]
    end

    SOURCE --> CPP
    CPP --> BINDINGS
    BINDINGS --> INTEGRATION
    INTEGRATION --> PACKAGES

    subgraph "Language Binding Tests"
        RUBY_TEST["Ruby Tests"]
        GO_TEST["Go Tests"]
        GLIB_TEST["GLib Tests"]
    end

    BINDINGS --> RUBY_TEST
    BINDINGS --> GO_TEST
    BINDINGS --> GLIB_TEST
```

Sources: [dev/release/verify-release-candidate.sh:34-71](), [dev/release/verify-release-candidate.sh:683-716](), [dev/release/verify-release-candidate.sh:719-753]()

## Conclusion

Apache Arrow supports a rich ecosystem of language bindings beyond the main implementations. The Go and Ruby bindings provide idiomatic access to Arrow's functionality in those language ecosystems. The C GLib binding extends Arrow's reach to any language with GObject Introspection support. All these bindings benefit from the C Data Interface, which allows zero-copy data sharing between different implementations.

These bindings are fully integrated into Arrow's release and verification process, ensuring consistent functionality and quality across all supported languages.

---

