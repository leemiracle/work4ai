<!-- source: DeepWiki mcp.deepwiki.com · repo nokka/d2s · page 5 Testing and Examples · fetched 2026-11-16 -->

# Testing and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [d2s_test.go](d2s_test.go)
- [examples/nokkasorc](examples/nokkasorc)

</details>



The `d2s` package includes an automated test suite designed to validate core parsing correctness against real-world binary save files. The primary test runner executes integration assertions using a bundled character fixture, ensuring that binary deserialization, header decoding, and attribute parsing remain stable across changes.

For details on test execution and binary layout of test files, see [TestParse and Binary Fixtures](#5.1).
For details on the serialized JSON representation of the test character, see [Example JSON Output](#5.2).

```mermaid
graph TD
    A["TestParse"] -->|opens| B["os.Open"]
    B -->|reads file| C["examples/nokkasorc"]
    C -->|streams bytes| D["Parse"]
    D -->|produces| E["Character"]
    E -->|verifies name| F["Header.Name"]
    
    sub: "Code Entity Space"
    class A,B,D,E,F codeEntity;
```
Sources: [d2s_test.go:12-29]

## Test Execution and Fixture Architecture

The test architecture relies on integration testing rather than isolated unit tests, passing actual binary files through the primary `Parse` entry point. The primary test case is defined in `[d2s_test.go:12-29]()`, which targets the example character file located at `[examples/nokkasorc:1-10]()`.

```mermaid
graph LR
    F1["examples/nokkasorc"] -->|raw binary| T1["d2s_test.go"]
    T1 -->|calls| P1["Parse"]
    P1 -->|validates| V1["Name Assertion"]
```
Sources: [d2s_test.go:12-29], [examples/nokkasorc:1-10]

For in-depth analysis of how `TestParse` sets up file descriptors and handles errors, see [TestParse and Binary Fixtures](#5.1).

## Reference Output and Verification

To ensure that internal data structures like attributes, skills, and items map cleanly to higher-level application layers, the package verifies structural integrity against expected states. The expected output formatting can be inspected via reference JSON files.

For a comprehensive walkthrough of the serialized fields, structures, and item properties generated from the test fixture, see [Example JSON Output](#5.2).

---

