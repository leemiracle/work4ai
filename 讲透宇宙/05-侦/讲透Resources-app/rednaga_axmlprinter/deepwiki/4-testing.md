<!-- source: DeepWiki mcp.deepwiki.com · repo rednaga/axmlprinter · page 4 Testing · fetched 2026-11-16 -->

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/test/java/android/content/res/TestAXMLResource.java](src/test/java/android/content/res/TestAXMLResource.java)
- [src/test/java/android/content/res/TestIntReader.java](src/test/java/android/content/res/TestIntReader.java)
- [src/test/java/android/content/res/TestIssue8.java](src/test/java/android/content/res/TestIssue8.java)
- [src/test/java/android/content/res/chunk/types/GenericChunkTest.java](src/test/java/android/content/res/chunk/types/GenericChunkTest.java)
- [src/test/resources/large_from_malware.xml](src/test/resources/large_from_malware.xml)
- [src/test/resources/qihoo_jiagu_issue8.xml](src/test/resources/qihoo_jiagu_issue8.xml)
- [src/test/resources/test.xml](src/test/resources/test.xml)

</details>



The AXMLPrinter test suite is designed to ensure the integrity of the Android Binary XML parsing and reconstruction pipeline. The strategy combines high-level functional tests using real-world binary fixtures with granular unit tests for individual chunk types and low-level byte utilities.

## Test Strategy Overview

The testing architecture is divided into three primary layers to ensure both broad coverage and specific component reliability.

| Layer | Purpose | Key Components |
| :--- | :--- | :--- |
| **Functional Tests** | End-to-end validation of the `AXMLResource` lifecycle (Read -> Print -> Write -> Re-read). | `TestAXMLResource`, `TestIssue8`, `TestProtobufXMLResource` |
| **Unit Tests** | Validation of individual `Chunk` implementations and the `IntReader` byte-stream logic. | `GenericChunkTest`, `AttributeTest`, `StringSectionTest` |
| **Resource Fixtures** | Binary `.xml` files representing various AXML formats and obfuscation techniques. | `test.xml`, `large_from_malware.xml`, `qihoo_jiagu_issue8.xml` |

### Code Coverage
Coverage is monitored via **JaCoCo**, ensuring that all logic paths within the chunk parsing and XML generation are exercised. The build system is configured to fail or alert if coverage metrics for core parsing logic drop below established thresholds.

---

## Functional and Integration Testing

Functional tests focus on the `AXMLResource` class, which acts as the primary entry point for the library. These tests verify that the library can handle legacy files, large malware-derived manifests, and modern Protobuf-encoded manifests used in Android App Bundles.

*   **Round-Trip Integrity**: Tests verify that attributes can be injected into a binary manifest and successfully written back to a file without corrupting the structure [src/test/java/android/content/res/TestAXMLResource.java:103-129]().
*   **XML Validation**: Output from `toXML()` is parsed using standard `DocumentBuilderFactory` to ensure the generated string is well-formed and contains expected Android namespace values [src/test/java/android/content/res/TestAXMLResource.java:62-80]().
*   **Edge Case Handling**: Specific tests address historical bugs, such as Qihoo Jiagu obfuscation tricks that previously broke parsing tools [src/test/java/android/content/res/TestIssue8.java:30-31]().

For detailed implementation details and a list of all test fixtures, see **[Functional and Integration Tests](#4.1)**.

---

## Chunk Unit Testing

Unit tests target the internal components of the AXML structure. Because many chunk types depend on the state of others (e.g., `StartTag` needs a `StringSection`), these tests utilize **Mockito** to isolate logic.

*   **Byte Accuracy**: Tests like `GenericChunkTest` verify that the `toBytes()` method correctly reconstructs the binary header and size fields [src/test/java/android/content/res/chunk/types/GenericChunkTest.java:79-93]().
*   **Byte Stream Logic**: `TestIntReader` ensures that the `IntReader` correctly handles both Big-Endian and Little-Endian data, which is critical for cross-platform reliability [src/test/java/android/content/res/TestIntReader.java:117-140]().
*   **Mocking Requirements**: Due to the package-private nature of some internal structures, these tests require specific JVM flags (`--add-opens`) to allow Mockito to interact with protected members.

For details on individual chunk test cases and mocking configurations, see **[Chunk Unit Tests](#4.2)**.

---

## Testing Architecture Diagram

The following diagram illustrates how the test suites interact with the core library entities.

### Test Entity Mapping
"The Testing Pipeline"
```mermaid
graph TD
    subgraph "Test Suite Space"
        T_AXML["TestAXMLResource"]
        T_Issue8["TestIssue8"]
        T_IntR["TestIntReader"]
        T_GenC["GenericChunkTest"]
    end

    subgraph "Code Entity Space"
        C_AXML["AXMLResource"]
        C_IntR["IntReader"]
        C_Chunk["GenericChunk"]
        C_Attr["Attribute"]
    end

    subgraph "Resource Space"
        R_Malware["large_from_malware.xml"]
        R_Qihoo["qihoo_jiagu_issue8.xml"]
    end

    T_AXML -- "validates" --> C_AXML
    T_AXML -- "consumes" --> R_Malware
    T_Issue8 -- "reproduces bug with" --> R_Qihoo
    T_IntR -- "mocks" --> C_IntR
    T_GenC -- "extends & tests" --> C_Chunk
    C_AXML -- "uses" --> C_IntR
    C_AXML -- "contains" --> C_Chunk
```
**Sources:** [src/test/java/android/content/res/TestAXMLResource.java:33-35](), [src/test/java/android/content/res/TestIssue8.java:30-32](), [src/test/java/android/content/res/TestIntReader.java:27-32](), [src/test/java/android/content/res/chunk/types/GenericChunkTest.java:39-43]()

---

## Test Execution and Tools

The project uses the JUnit 5 platform for execution. The relationship between the test classes and the underlying system components is mapped below:

### Component Testing Matrix

| Test Class | Target Component | Method Coverage |
| :--- | :--- | :--- |
| `TestIntReader` | `IntReader` | `readInt`, `readShort`, `skip`, `close` |
| `GenericChunkTest` | `GenericChunk` | `toBytes`, `getSize`, `readHeader` |
| `TestAXMLResource` | `AXMLResource` | `read`, `write`, `toXML`, `injectApplicationAttribute` |

### System Interaction Diagram
"Data Flow from Fixture to Assertion"
```mermaid
sequenceDiagram
    participant F as Test Fixture (AXML)
    participant R as IntReader
    participant C as Chunk (StartTag/Attribute)
    participant A as AXMLResource
    participant T as JUnit 5 Test

    T->>A: new AXMLResource(inputStream)
    A->>R: new IntReader(inputStream)
    A->>C: read(IntReader)
    C-->>A: Chunk Object
    A-->>T: AXMLResource Object
    T->>A: toXML()
    A-->>T: String (XML)
    T->>T: assertEquals(expected, actual)
```
**Sources:** [src/test/java/android/content/res/TestAXMLResource.java:53-59](), [src/test/java/android/content/res/TestIntReader.java:62-69](), [src/test/java/android/content/res/chunk/types/GenericChunkTest.java:68-77]()

---

**Next Steps:**
*   For details on functional test cases and resource files, see **[Functional and Integration Tests](#4.1)**.
*   For details on unit testing individual chunks with Mockito, see **[Chunk Unit Tests](#4.2)**.

---

