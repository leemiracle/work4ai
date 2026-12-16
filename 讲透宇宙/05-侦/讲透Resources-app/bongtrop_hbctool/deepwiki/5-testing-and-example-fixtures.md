<!-- source: DeepWiki mcp.deepwiki.com · repo bongtrop/hbctool · page 5 Testing and Example Fixtures · fetched 2026-11-16 -->

# Testing and Institute Fixtures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hbctool/test.py](hbctool/test.py)

</details>



The testing and example fixture infrastructure in `hbctool` ensures round-trip fidelity when disassembling Hermes Bytecode (HBC) to HASM and assembling it back into binary form. The test suite validates bit-level serialization, low-level primitives, and version-specific parsing logic. 

For detailed information, refer to the child pages:
- [Test Suites](#5.1) — Covers `hbctool/test.py` [hbctool/test.py:1-111](), the `ByteIO` mock, `BitReader`/`BitWriter` validation, and version-specific test modules.
- [Example Bundles and Reference Dumps](#5.2) — Covers `index.android.bundle` fixtures and reference output comparisons (`raw.out`, `pretty.out`, `objdump.out`).

---

## Test Infrastructure and Execution Flow

The test framework runs unit tests using Python's built-in `unittest` module [hbctool/test.py:1-1]. It mocks file I/O operations and tests bit-level manipulations across various Hermes bytecode revisions.

```mermaid
graph TD
    sub51["TestRunner"] --> unittest["unittest.TestCase"]
    unittest --> ioMock["ByteIO"]
    unittest --> bitWriter["BitWriter"]
    unittest --> bitReader["BitReader"]
    
    sub51 --> testFileUtil["TestFileUtilization"]
    testFileUtil --> testWriter["test_bit_writer"]
    testFileUtil --> testReader["test_bit_reader"]
    testFileUtil --> testConv["test_conversion"]
    
    classDef default fill:none,stroke:black,stroke-width:2px;
```
*Diagram 1: Test execution components and file utilization test cases in `hbctool/test.py`.*

Sources: [hbctool/test.py:1-111]()

---

## Version-Specific Test Integration

In addition to core bit-level utility tests, `hbctool/test.py` integrates version-specific test suites for supported Hermes releases (`hbc59`, `hbc62`, `hbc74`, `hbc76`, etc.) [hbctool/test.py:3-7] to confirm that version handlers correctly parse and serialize bytecode structures.

```mermaid
graph TD
    testPy["hbctool/test.py"] --> hbc76Test["hbctool.hbc.hbc76.test"]
    testPy --> hbc74Test["hbctool.hbc.hbc74.test"]
    testPy --> hbc62Test["hbctool.hbc.hbc62.test"]
    testPy --> hbc59Test["hbctool.hbc.hbc59.test"]
    testPy --> util["hbctool.util"]
    testPy --> hasm["hbctool.hasm"]
    
    classDef default fill:none,stroke:black,stroke-width:2px;
```
*Diagram 2: Module dependencies and version test imports within `hbctool/test.py`.*

Sources: [hbctool/test.py:1-12]()

---

## Summary of Child Topics

### 5.1 Test Suites
For details, see [Test Suites](#5.1). This sub-topic covers `hbctool/test.py` [hbctool/test.py:1-111](), the `ByteIO` class [hbctool/test.py:13-29] used for buffer mocking, bit-level assertions in `TestFileUtilization` [hbctool/test.py:30-106], and the integration of version-specific test modules [hbctool/test.py:3-6].

Sources: [hbctool/test.py:1-111]()

### 5.2 Example Bundles and Reference Dumps
For details, see [Example Bundles and Reference Dumps](#5.2). This sub-topic covers the raw bytecode fixtures derived from React Native Android bundles (such as `index.android.bundle`) and reference output files (`raw.out`, `pretty.out`, `objdump.out`) utilized to verify parser correctness and structure mapping.

Sources: [hbctool/test.py:1-12]()

---

