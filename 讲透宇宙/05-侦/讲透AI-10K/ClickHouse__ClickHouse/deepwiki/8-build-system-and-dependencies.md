<!-- source: DeepWiki mcp.deepwiki.com · repo ClickHouse/ClickHouse · page 8 Build System and Dependencies · fetched 2026-11-19 -->

# Build System and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [base/poco/Foundation/include/Poco/Base64Decoder.h](base/poco/Foundation/include/Poco/Base64Decoder.h)
- [base/poco/Foundation/include/Poco/Base64Encoder.h](base/poco/Foundation/include/Poco/Base64Encoder.h)
- [base/poco/Foundation/include/Poco/BinaryReader.h](base/poco/Foundation/include/Poco/BinaryReader.h)
- [base/poco/Foundation/include/Poco/ConsoleChannel.h](base/poco/Foundation/include/Poco/ConsoleChannel.h)
- [base/poco/Foundation/include/Poco/DateTimeFormat.h](base/poco/Foundation/include/Poco/DateTimeFormat.h)
- [base/poco/Foundation/include/Poco/DateTimeFormatter.h](base/poco/Foundation/include/Poco/DateTimeFormatter.h)
- [base/poco/Foundation/include/Poco/DigestEngine.h](base/poco/Foundation/include/Poco/DigestEngine.h)
- [base/poco/Foundation/include/Poco/DigestStream.h](base/poco/Foundation/include/Poco/DigestStream.h)
- [base/poco/Foundation/include/Poco/Exception.h](base/poco/Foundation/include/Poco/Exception.h)
- [base/poco/Foundation/include/Poco/FIFOBufferStream.h](base/poco/Foundation/include/Poco/FIFOBufferStream.h)
- [base/poco/Foundation/include/Poco/FileChannel.h](base/poco/Foundation/include/Poco/FileChannel.h)
- [base/poco/Foundation/include/Poco/FileStream.h](base/poco/Foundation/include/Poco/FileStream.h)
- [base/poco/Foundation/include/Poco/FileStream_POSIX.h](base/poco/Foundation/include/Poco/FileStream_POSIX.h)
- [base/poco/Foundation/include/Poco/HexBinaryDecoder.h](base/poco/Foundation/include/Poco/HexBinaryDecoder.h)
- [base/poco/Foundation/include/Poco/HexBinaryEncoder.h](base/poco/Foundation/include/Poco/HexBinaryEncoder.h)
- [base/poco/Foundation/include/Poco/MD5Engine.h](base/poco/Foundation/include/Poco/MD5Engine.h)
- [base/poco/Foundation/include/Poco/NumberParser.h](base/poco/Foundation/include/Poco/NumberParser.h)
- [base/poco/Foundation/include/Poco/NumericString.h](base/poco/Foundation/include/Poco/NumericString.h)
- [base/poco/Foundation/include/Poco/SHA1Engine.h](base/poco/Foundation/include/Poco/SHA1Engine.h)
- [base/poco/Foundation/include/Poco/SharedMemory.h](base/poco/Foundation/include/Poco/SharedMemory.h)
- [base/poco/Foundation/include/Poco/SharedMemory_POSIX.h](base/poco/Foundation/include/Poco/SharedMemory_POSIX.h)
- [base/poco/Foundation/include/Poco/SimpleFileChannel.h](base/poco/Foundation/include/Poco/SimpleFileChannel.h)
- [base/poco/Foundation/include/Poco/StreamConverter.h](base/poco/Foundation/include/Poco/StreamConverter.h)
- [base/poco/Foundation/include/Poco/Task.h](base/poco/Foundation/include/Poco/Task.h)
- [base/poco/Foundation/include/Poco/TaskManager.h](base/poco/Foundation/include/Poco/TaskManager.h)
- [base/poco/Foundation/include/Poco/TextConverter.h](base/poco/Foundation/include/Poco/TextConverter.h)
- [base/poco/Foundation/include/Poco/TextEncoding.h](base/poco/Foundation/include/Poco/TextEncoding.h)
- [base/poco/Foundation/include/Poco/URIStreamOpener.h](base/poco/Foundation/include/Poco/URIStreamOpener.h)
- [base/poco/Foundation/include/Poco/UTF16Encoding.h](base/poco/Foundation/include/Poco/UTF16Encoding.h)
- [base/poco/Foundation/include/Poco/UTF32Encoding.h](base/poco/Foundation/include/Poco/UTF32Encoding.h)
- [base/poco/Foundation/include/Poco/UTF8Encoding.h](base/poco/Foundation/include/Poco/UTF8Encoding.h)
- [base/poco/Foundation/include/Poco/UTF8String.h](base/poco/Foundation/include/Poco/UTF8String.h)
- [base/poco/Foundation/include/Poco/UTFString.h](base/poco/Foundation/include/Poco/UTFString.h)
- [base/poco/Foundation/src/ArchiveStrategy.cpp](base/poco/Foundation/src/ArchiveStrategy.cpp)
- [base/poco/Foundation/src/AsyncChannel.cpp](base/poco/Foundation/src/AsyncChannel.cpp)
- [base/poco/Foundation/src/Base64Decoder.cpp](base/poco/Foundation/src/Base64Decoder.cpp)
- [base/poco/Foundation/src/Base64Encoder.cpp](base/poco/Foundation/src/Base64Encoder.cpp)
- [base/poco/Foundation/src/BinaryReader.cpp](base/poco/Foundation/src/BinaryReader.cpp)
- [base/poco/Foundation/src/ConsoleChannel.cpp](base/poco/Foundation/src/ConsoleChannel.cpp)
- [base/poco/Foundation/src/DateTime.cpp](base/poco/Foundation/src/DateTime.cpp)
- [base/poco/Foundation/src/DateTimeFormat.cpp](base/poco/Foundation/src/DateTimeFormat.cpp)
- [base/poco/Foundation/src/DateTimeFormatter.cpp](base/poco/Foundation/src/DateTimeFormatter.cpp)
- [base/poco/Foundation/src/DigestEngine.cpp](base/poco/Foundation/src/DigestEngine.cpp)
- [base/poco/Foundation/src/DigestStream.cpp](base/poco/Foundation/src/DigestStream.cpp)
- [base/poco/Foundation/src/DirectoryIteratorStrategy.cpp](base/poco/Foundation/src/DirectoryIteratorStrategy.cpp)
- [base/poco/Foundation/src/ErrorHandler.cpp](base/poco/Foundation/src/ErrorHandler.cpp)
- [base/poco/Foundation/src/Event_POSIX.cpp](base/poco/Foundation/src/Event_POSIX.cpp)
- [base/poco/Foundation/src/Exception.cpp](base/poco/Foundation/src/Exception.cpp)
- [base/poco/Foundation/src/FIFOBufferStream.cpp](base/poco/Foundation/src/FIFOBufferStream.cpp)
- [base/poco/Foundation/src/FileChannel.cpp](base/poco/Foundation/src/FileChannel.cpp)
- [base/poco/Foundation/src/FileStream.cpp](base/poco/Foundation/src/FileStream.cpp)
- [base/poco/Foundation/src/FileStream_POSIX.cpp](base/poco/Foundation/src/FileStream_POSIX.cpp)
- [base/poco/Foundation/src/File_UNIX.cpp](base/poco/Foundation/src/File_UNIX.cpp)
- [base/poco/Foundation/src/Glob.cpp](base/poco/Foundation/src/Glob.cpp)
- [base/poco/Foundation/src/HexBinaryDecoder.cpp](base/poco/Foundation/src/HexBinaryDecoder.cpp)
- [base/poco/Foundation/src/JSONString.cpp](base/poco/Foundation/src/JSONString.cpp)
- [base/poco/Foundation/src/MD5Engine.cpp](base/poco/Foundation/src/MD5Engine.cpp)
- [base/poco/Foundation/src/NamedMutex_UNIX.cpp](base/poco/Foundation/src/NamedMutex_UNIX.cpp)
- [base/poco/Foundation/src/NestedDiagnosticContext.cpp](base/poco/Foundation/src/NestedDiagnosticContext.cpp)
- [base/poco/Foundation/src/NumberFormatter.cpp](base/poco/Foundation/src/NumberFormatter.cpp)
- [base/poco/Foundation/src/NumberParser.cpp](base/poco/Foundation/src/NumberParser.cpp)
- [base/poco/Foundation/src/NumericString.cpp](base/poco/Foundation/src/NumericString.cpp)
- [base/poco/Foundation/src/Random.cpp](base/poco/Foundation/src/Random.cpp)
- [base/poco/Foundation/src/SHA1Engine.cpp](base/poco/Foundation/src/SHA1Engine.cpp)
- [base/poco/Foundation/src/Semaphore_POSIX.cpp](base/poco/Foundation/src/Semaphore_POSIX.cpp)
- [base/poco/Foundation/src/SharedLibrary_UNIX.cpp](base/poco/Foundation/src/SharedLibrary_UNIX.cpp)
- [base/poco/Foundation/src/SharedMemory.cpp](base/poco/Foundation/src/SharedMemory.cpp)
- [base/poco/Foundation/src/SharedMemory_POSIX.cpp](base/poco/Foundation/src/SharedMemory_POSIX.cpp)
- [base/poco/Foundation/src/SimpleFileChannel.cpp](base/poco/Foundation/src/SimpleFileChannel.cpp)
- [base/poco/Foundation/src/StreamConverter.cpp](base/poco/Foundation/src/StreamConverter.cpp)
- [base/poco/Foundation/src/StringTokenizer.cpp](base/poco/Foundation/src/StringTokenizer.cpp)
- [base/poco/Foundation/src/Task.cpp](base/poco/Foundation/src/Task.cpp)
- [base/poco/Foundation/src/TaskManager.cpp](base/poco/Foundation/src/TaskManager.cpp)
- [base/poco/Foundation/src/TextConverter.cpp](base/poco/Foundation/src/TextConverter.cpp)
- [base/poco/Foundation/src/TextEncoding.cpp](base/poco/Foundation/src/TextEncoding.cpp)
- [base/poco/Foundation/src/Thread_POSIX.cpp](base/poco/Foundation/src/Thread_POSIX.cpp)
- [base/poco/Foundation/src/URIStreamOpener.cpp](base/poco/Foundation/src/URIStreamOpener.cpp)
- [base/poco/Foundation/src/UTF16Encoding.cpp](base/poco/Foundation/src/UTF16Encoding.cpp)
- [base/poco/Foundation/src/UTF32Encoding.cpp](base/poco/Foundation/src/UTF32Encoding.cpp)
- [base/poco/Foundation/src/UTF8Encoding.cpp](base/poco/Foundation/src/UTF8Encoding.cpp)
- [base/poco/Foundation/src/UnicodeConverter.cpp](base/poco/Foundation/src/UnicodeConverter.cpp)
- [base/poco/JSON/include/Poco/JSON/Query.h](base/poco/JSON/include/Poco/JSON/Query.h)
- [base/poco/JSON/src/Array.cpp](base/poco/JSON/src/Array.cpp)
- [base/poco/JSON/src/ParseHandler.cpp](base/poco/JSON/src/ParseHandler.cpp)
- [base/poco/JSON/src/Query.cpp](base/poco/JSON/src/Query.cpp)
- [base/poco/Net/include/Poco/Net/QuotedPrintableDecoder.h](base/poco/Net/include/Poco/Net/QuotedPrintableDecoder.h)
- [base/poco/Net/include/Poco/Net/QuotedPrintableEncoder.h](base/poco/Net/include/Poco/Net/QuotedPrintableEncoder.h)
- [base/poco/Net/src/QuotedPrintableDecoder.cpp](base/poco/Net/src/QuotedPrintableDecoder.cpp)
- [base/poco/Net/src/QuotedPrintableEncoder.cpp](base/poco/Net/src/QuotedPrintableEncoder.cpp)
- [ci/jobs/scripts/fuzzer/run-fuzzer.sh](ci/jobs/scripts/fuzzer/run-fuzzer.sh)
- [docker/server/entrypoint.sh](docker/server/entrypoint.sh)
- [programs/benchmark/clickhouse-benchmark.cpp](programs/benchmark/clickhouse-benchmark.cpp)
- [programs/check-marks/check-marks.cpp](programs/check-marks/check-marks.cpp)
- [programs/client/clickhouse-client.cpp](programs/client/clickhouse-client.cpp)
- [programs/compressor/Compressor.cpp](programs/compressor/Compressor.cpp)
- [programs/compressor/clickhouse-compressor.cpp](programs/compressor/clickhouse-compressor.cpp)
- [programs/disks/CommandPackedIO.cpp](programs/disks/CommandPackedIO.cpp)
- [programs/docker-init/docker-init.cpp](programs/docker-init/docker-init.cpp)
- [programs/extract-from-config/ExtractFromConfig.cpp](programs/extract-from-config/ExtractFromConfig.cpp)
- [programs/extract-from-config/clickhouse-extract-from-config.cpp](programs/extract-from-config/clickhouse-extract-from-config.cpp)
- [programs/format/clickhouse-format.cpp](programs/format/clickhouse-format.cpp)
- [programs/install/Install.cpp](programs/install/Install.cpp)
- [programs/keeper-bench/KeeperBench.cpp](programs/keeper-bench/KeeperBench.cpp)
- [programs/keeper-bench/keeper-bench.cpp](programs/keeper-bench/keeper-bench.cpp)
- [programs/keeper-converter/clickhouse-keeper-converter.cpp](programs/keeper-converter/clickhouse-keeper-converter.cpp)
- [programs/keeper-data-dumper/KeeperDataDumper.cpp](programs/keeper-data-dumper/KeeperDataDumper.cpp)
- [programs/keeper-data-dumper/keeper-data-dumper.cpp](programs/keeper-data-dumper/keeper-data-dumper.cpp)
- [programs/keeper-utils/keeper-utils.cpp](programs/keeper-utils/keeper-utils.cpp)
- [programs/keeper/Keeper.cpp](programs/keeper/Keeper.cpp)
- [programs/local/LocalServer.cpp](programs/local/LocalServer.cpp)
- [programs/local/clickhouse-local.cpp](programs/local/clickhouse-local.cpp)
- [programs/obfuscator/Obfuscator.cpp](programs/obfuscator/Obfuscator.cpp)
- [programs/obfuscator/clickhouse-obfuscator.cpp](programs/obfuscator/clickhouse-obfuscator.cpp)
- [programs/packed-io/PackedIO.cpp](programs/packed-io/PackedIO.cpp)
- [programs/packed-io/packed-io.cpp](programs/packed-io/packed-io.cpp)
- [programs/server/Server.cpp](programs/server/Server.cpp)
- [programs/server/clickhouse-server.cpp](programs/server/clickhouse-server.cpp)
- [programs/su/clickhouse-su.cpp](programs/su/clickhouse-su.cpp)
- [programs/zookeeper-dump-tree/ZooKeeperDumpTree.cpp](programs/zookeeper-dump-tree/ZooKeeperDumpTree.cpp)
- [programs/zookeeper-dump-tree/zookeeper-dump-tree.cpp](programs/zookeeper-dump-tree/zookeeper-dump-tree.cpp)
- [programs/zookeeper-remove-by-list/ZooKeeperRemoveByList.cpp](programs/zookeeper-remove-by-list/ZooKeeperRemoveByList.cpp)
- [programs/zookeeper-remove-by-list/zookeeper-remove-by-list.cpp](programs/zookeeper-remove-by-list/zookeeper-remove-by-list.cpp)
- [src/Access/AccessControl.cpp](src/Access/AccessControl.cpp)
- [src/Access/AccessControl.h](src/Access/AccessControl.h)
- [src/Access/UsersConfigAccessStorage.cpp](src/Access/UsersConfigAccessStorage.cpp)
- [src/Access/UsersConfigAccessStorage.h](src/Access/UsersConfigAccessStorage.h)
- [src/Access/UsersConfigParser.h](src/Access/UsersConfigParser.h)
- [src/Common/Base64.cpp](src/Common/Base64.cpp)
- [src/Common/BinStringDecodeHelper.h](src/Common/BinStringDecodeHelper.h)
- [src/Common/ThreadPoolTaskTracker.cpp](src/Common/ThreadPoolTaskTracker.cpp)
- [src/Common/ThreadPoolTaskTracker.h](src/Common/ThreadPoolTaskTracker.h)
- [src/Compression/CompressionCodecLZ4.cpp](src/Compression/CompressionCodecLZ4.cpp)
- [src/Compression/CompressionCodecMultiple.cpp](src/Compression/CompressionCodecMultiple.cpp)
- [src/Compression/CompressionCodecMultiple.h](src/Compression/CompressionCodecMultiple.h)
- [src/Compression/CompressionCodecNone.cpp](src/Compression/CompressionCodecNone.cpp)
- [src/Compression/CompressionCodecNone.h](src/Compression/CompressionCodecNone.h)
- [src/Compression/CompressionCodecZSTD.cpp](src/Compression/CompressionCodecZSTD.cpp)
- [src/Compression/CompressionCodecZSTD.h](src/Compression/CompressionCodecZSTD.h)
- [src/Compression/CompressionCodecZXC.cpp](src/Compression/CompressionCodecZXC.cpp)
- [src/Compression/CompressionCodecZXC.h](src/Compression/CompressionCodecZXC.h)
- [src/Compression/ICompressionCodec.cpp](src/Compression/ICompressionCodec.cpp)
- [src/Compression/ICompressionCodec.h](src/Compression/ICompressionCodec.h)
- [src/Compression/getCompressionCodecForFile.cpp](src/Compression/getCompressionCodecForFile.cpp)
- [src/Compression/getCompressionCodecForFile.h](src/Compression/getCompressionCodecForFile.h)
- [src/Compression/registerCompressionCodecs.h](src/Compression/registerCompressionCodecs.h)
- [src/Server/StatelessWorker/StatelessTaskExecutor.cpp](src/Server/StatelessWorker/StatelessTaskExecutor.cpp)
- [src/Server/StatelessWorker/StatelessTaskExecutor.h](src/Server/StatelessWorker/StatelessTaskExecutor.h)
- [src/Server/StatelessWorker/StatelessWorkerClient.h](src/Server/StatelessWorker/StatelessWorkerClient.h)
- [src/Server/StatelessWorker/StatelessWorkerEndpoint.h](src/Server/StatelessWorker/StatelessWorkerEndpoint.h)
- [tests/docker_scripts/stress_tests.lib](tests/docker_scripts/stress_tests.lib)

</details>



ClickHouse employs a sophisticated build system centered around **CMake** that enables building a high-performance, statically linked binary. This system deeply integrates numerous third-party libraries, manages Rust-based components for extended functionality, and provides tooling for creating Docker images and managing release workflows.

This page provides a high-level overview of the build system's architecture and tooling components, bridging those concepts to relevant code entities. For detailed technical information, please consult the child pages dedicated to each topic:
- [CMake Build Configuration](#8.1)
- [Rust Integration and Packaging](#8.2)

---

## CMake Build Configuration

The build process is driven by the root `CMakeLists.txt`, which governs project-wide policies, compiler flags, and environment setup, prioritizing reproducibility and isolation of third-party dependencies vendored in the `contrib/` directory from the global scope [CMakeLists.txt:1-18]().

ClickHouse supports diverse build modes such as optimized release builds (`RelWithDebInfo`) and configurations with sanitizers including AddressSanitizer (ASan), MemorySanitizer (MSan), ThreadSanitizer (TSan), and UndefinedBehaviorSanitizer (UBSan) via `cmake/sanitize.cmake` [CMakeLists.txt:123](). Integration with fuzzing frameworks like `libfuzzer` is also supported [CMakeLists.txt:77-83]().

The internal code structure is orchestrated by `src/CMakeLists.txt`, which compiles the sources into logical libraries like `clickhouse_common_io` and `dbms`, facilitating modular development. Core modules such as `Common`, `IO`, `Functions`, and `Storages` are organized into distinct directories for maintainability [src/CMakeLists.txt:43-64]().

For details on top-level CMake structure, third-party library integration in `contrib/`, sanitizers, CPU feature detection, JIT setup via LLVM, and base/utility layer libraries (including the Poco fork and glibc compatibility), see the child page: [CMake Build Configuration](#8.1).

Sources:
- `CMakeLists.txt:1-123`
- `src/CMakeLists.txt:43-64`

---

## Base Utilities and Third-Party Management

ClickHouse bundles numerous third-party dependencies inside the `contrib/` directory to guarantee consistent compiler options and simplify release packaging [.gitmodules:4-203](). The foundational base layer is implemented in `base/`, and a heavily patched version of the Poco C++ library is used for networking and utilities [cmake/linux/default_libs.cmake:9-26]().

Key highlights include:
- **Custom Toolchain:** A PGO+BOLT optimized Clang toolchain is built under CI to ensure maximum execution performance and consistent behavior across various Linux distributions [ci/jobs/build_toolchain.py:90-115]().
- **Memory Tracking:** The system replaces default memory operators (`new` and `delete`) with tracking variants to monitor and profile memory usage across the entire engine [src/Common/AllocationInterceptors.cpp:54-212]().
- **SIMD-Optimized libc Calls:** For x86_64 and ARM64, `libllvmlibc` supplies optimized, version-agnostic implementations of critical libc routines like `memcpy`, `memset`, and `memcmp` [contrib/libllvmlibc-cmake/CMakeLists.txt:75-156]().
- **Coding Style Checks:** A parallelized style enforcement system runs static checks to validate formatting, namespace comment consistency, and correct usage of internal constants like `ErrorCodes` and `ProfileEvents` [ci/jobs/scripts/check_style/check_cpp.sh:41-144]().

Sources:
- `.gitmodules:4-203`
- `cmake/linux/default_libs.cmake:9-26`
- `ci/jobs/build_toolchain.py:90-115`
- `src/Common/AllocationInterceptors.cpp:54-212`
- `contrib/libllvmlibc-cmake/CMakeLists.txt:75-156`
- `ci/jobs/scripts/check_style/check_cpp.sh:41-144`

---

## Rust Integration and Packaging

ClickHouse incorporates Rust components for better safety guarantees and leveraging specific ecosystem capabilities, including `delta-kernel-rs`, `wasmtime`, `prql`, and `chcache` [contrib/CMakeLists.txt:114-116](). The Rust code is integrated into the C++ build using the `corrosion` CMake macros, which enable selecting Cargo workspaces and crates and embedding them in the native build system smoothly.

Packaging caters to multiple deployment scenarios, including DEB and RPM Linux packages, Docker images (`docker/server/entrypoint.sh` and `programs/docker-init/docker-init.cpp`), and universal executables acting as multiple tools based on arguments or symlinks [programs/main.cpp:134-194]().

For details covering the Rust workspace structure, `corrosion` integration, vendor management, and packaging utilities, see the child page: [Rust Integration and Packaging](#8.2).

Sources:
- `contrib/CMakeLists.txt:114-116`
- `docker/server/entrypoint.sh:1-50`
- `programs/docker-init/docker-init.cpp:1-50`
- `programs/main.cpp:134-194`

---

## Build System to Code Entity Mapping

```mermaid
graph TD
    subgraph "Build Infrastructure"
        TC["Custom Toolchain"]
        DEP["Third-Party Dependency Management"]
        STYLE["Style & Quality Checks"]
        ENTRY["Unified Entrypoint & Packaging"]
    end

    subgraph "Code Entities"
        TC --> BPY["ci/jobs/build_toolchain.py"]
        BPY --> NINJA["Custom Ninja Build Optimizations"]

        DEP --> GMOD[".gitmodules"]
        DEP --> CONTR["contrib/CMakeLists.txt"]
        CONTR --> CORR["corrosion CMake Integration"]

        STYLE --> SCP["ci/jobs/scripts/check_style/check_cpp.sh"]
        STYLE --> TIDY["cmake/clang_tidy.cmake"]

        ENTRY --> MAIN["programs/main.cpp"]
        MAIN --> APPS["clickhouse_applications[] array"]
    end
```
Sources:
- `ci/jobs/build_toolchain.py:90-115`
- `contrib/CMakeLists.txt:114-116`
- `ci/jobs/scripts/check_style/check_cpp.sh:41-144`
- `programs/main.cpp:134-194`

---

## Build Dependency and Artifact Flow

```mermaid
graph LR
    subgraph "Source & Contrib"
        SRC["src/ (C++)"]
        RUST["Rust Workspace"]
        EXT["contrib/ (Third-party)"]
    end

    subgraph "Build Process"
        CMAKE["CMake root configuration CMakeLists.txt"]
        LLVML["libllvmlibc SIMD libc routines"]
        ALLOC["AllocationInterceptors.cpp Memory Tracking"]
    end

    subgraph "Outputs"
        BIN["clickhouse universal executable programs/main.cpp"]
        DEB["DEB/RPM Packages packages/"]
        DOCKER["Docker Images docker/"]
    end

    EXT --> CMAKE
    RUST -->|corrosion integration| CMAKE
    SRC --> CMAKE
    CMAKE -->|linking| LLVML
    CMAKE -->|memory hooks injection| ALLOC
    CMAKE --> BIN
    BIN --> DEB
    BIN --> DOCKER
```
Sources:
- `CMakeLists.txt:1-18`
- `contrib/CMakeLists.txt:114-116`
- `src/Common/AllocationInterceptors.cpp:54-212`
- `programs/main.cpp:134-194`

---

## Summary

The ClickHouse build system is a tightly integrated multi-language ecosystem centered on CMake, supported by:
- A comprehensive vendored third-party codebase managed under `contrib/` and `.gitmodules` [.gitmodules:4-203]().
- Seamless Rust workspace integration via the `corrosion` build system macros [contrib/CMakeLists.txt:114-116]().
- A custom-built, highly optimized toolchain to ensure maximum runtime performance [ci/jobs/build_toolchain.py:90-115]().
- Unified universal binaries where one executable serves multiple roles [programs/main.cpp:134-194]().
- Robust tooling for Docker packaging and release automation [programs/docker-init/docker-init.cpp:1-50]().

For exhaustive technical details, see the child pages:
- [CMake Build Configuration](#8.1)
- [Rust Integration and Packaging](#8.2)

Sources:
- `.gitmodules:4-203`
- `contrib/CMakeLists.txt:114-116`
- `ci/jobs/build_toolchain.py:90-115`
- `programs/main.cpp:134-194`
- `programs/docker-init/docker-init.cpp:1-50`

---

