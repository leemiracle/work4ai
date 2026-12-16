<!-- source: DeepWiki mcp.deepwiki.com · repo LibreDWG/libredwg · page 6 Testing Framework · fetched 2026-11-16 -->

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dxf-check](dxf-check)
- [dxfb-check](dxfb-check)
- [examples/compare_dxfb.py](examples/compare_dxfb.py)
- [json-check](json-check)
- [oda](oda)
- [programs/alive.test.in](programs/alive.test.in)
- [programs/dxf.test.in](programs/dxf.test.in)
- [programs/json.test.in](programs/json.test.in)
- [programs/svg.test.in](programs/svg.test.in)
- [test/Makefile.am](test/Makefile.am)
- [test/unit-testing/add_test.c](test/unit-testing/add_test.c)
- [test/unit-testing/bits_test.c](test/unit-testing/bits_test.c)
- [test/unit-testing/decode_test.c](test/unit-testing/decode_test.c)
- [test/unit-testing/hash_test.c](test/unit-testing/hash_test.c)
- [test/unit-testing/tests_common.h](test/unit-testing/tests_common.h)
- [test/xmlsuite/Makefile.am](test/xmlsuite/Makefile.am)
- [test/xmlsuite/check.py](test/xmlsuite/check.py)
- [test/xmlsuite/common.c](test/xmlsuite/common.c)
- [test/xmlsuite/helper.py](test/xmlsuite/helper.py)
- [test/xmlsuite/newxml.py](test/xmlsuite/newxml.py)
- [test/xmlsuite/testsuite.c](test/xmlsuite/testsuite.c)
- [test/xmlsuite/txttoxml.py](test/xmlsuite/txttoxml.py)

</details>



This document describes the testing framework used in the LibreDWG project, providing an overview of the different testing approaches and how they ensure the codebase's quality and correctness. The testing framework in LibreDWG consists of unit tests, format roundtrip tests, and an XML-based entity test suite.

## Testing Architecture

The LibreDWG testing framework is organized into multiple layers, each focusing on different aspects of the library's functionality:

```mermaid
flowchart TD
    subgraph "Testing Framework"
        UnitTests["Unit Tests"] --> bits_test["bits_test.c"]
        UnitTests --> decode_test["decode_test.c"]
        UnitTests --> add_test["add_test.c"]
        
        IntegrationTests["Integration Tests"] --> alive_test["alive.test"]
        IntegrationTests --> json_test["json.test"]
        IntegrationTests --> dxf_test["dxf.test"]
        
        RoundtripTests["Roundtrip Tests"] --> json-check["json-check"]
        RoundtripTests --> dxf-check["dxf-check"]
        RoundtripTests --> dxfb-check["dxfb-check"]
        
        XMLSuite["XML Test Suite"] --> testsuite_c["testsuite.c"]
        XMLSuite --> check_py["check.py"]
    end
    
    UnitTests -.- TestUtils["Test Utilities"]
    TestUtils --> tests_common["tests_common.h"]
```

Sources: [test/unit-testing/bits_test.c:1-11](), [test/unit-testing/add_test.c:1-17](), [programs/alive.test.in:1-33](), [json-check:1-5](), [dxf-check:1-6](), [test/unit-testing/tests_common.h:1-16](), [test/xmlsuite/testsuite.c:1-19]()

## Unit Testing
Unit tests target low-level components like bitstream manipulation, specific decoding routines, and the programmatic addition of entities. These tests utilize a common infrastructure defined in `tests_common.h` to manage test state and reporting via functions like `pass()`, `fail()`, and `ok()`.

Key unit test files include:
*   `bits_test.c`: Verifies bit-level reading and writing (e.g., `bit_read_B`, `bit_write_BLL`).
*   `add_test.c`: Validates the `dwg_add` API by programmatically creating entities like `LINE`, `TEXT`, and `CIRCLE`.
*   `decode_test.c`: Focuses on the decoding pipeline.

For details, see [Unit Testing](#6.1).

Sources: [test/unit-testing/bits_test.c:12-254](), [test/unit-testing/add_test.c:137-225](), [test/unit-testing/tests_common.h:42-71]()

## Format Conversion and Roundtrip Testing
Format conversion testing ensures that data integrity is maintained when moving between DWG and other formats (DXF, JSON, DXFB). These tests often involve "roundtripping": converting a file to an intermediate format and then back to DWG to compare the results.

### Roundtrip Validation Lifecycle
The framework uses several shell scripts to automate this lifecycle:
*   `dxf-check`: Performs DWG → DXF → DWG roundtrips, often integrating the ODA FileConverter to validate LibreDWG's output against industry standards.
*   `json-check`: Performs DWG → JSON → DWG roundtrips, utilizing `jq` for structural validation of the intermediate JSON.
*   `dxfb-check`: Validates binary DXF (DXB) conversions.

For details, see [Format Conversion Testing](#6.2).

Sources: [dxf-check:73-138](), [json-check:71-113](), [dxfb-check:50-122]()

## Integration and "Alive" Testing
The `alive.test` suite serves as a high-level sanity check. It iterates through various command-line tools (e.g., `dwgread`, `dwgwrite`, `dwg2SVG`) and runs them against a large set of example DWGs across different versions (R1.4 through R2018). Its primary goal is to ensure that the programs do not crash and return a success exit code.

Sources: [programs/alive.test.in:33-43](), [programs/alive.test.in:50-159]()

## XML Test Suite
Located in `test/xmlsuite/`, this suite provides a high-level validation of entity attributes. It uses `testsuite.c` (linked with `libxml2`) to generate an XML representation of a DWG's entities and compares it against a baseline using `check.py`. This suite specifically targets AutoCAD interface compatibility (e.g., `IAcadLine`, `IAcadCircle`).

```mermaid
flowchart LR
    subgraph "XML Validation Suite"
        DWG["DWG File"] --> testsuite["testsuite.c (libxml2)"]
        testsuite --> ActualXML["Actual XML Output"]
        BaselineXML["Baseline XML"] -.-> check_py["check.py"]
        ActualXML -.-> check_py
        check_py --> Report["HTML Result Report"]
    end
```

Sources: [test/xmlsuite/testsuite.c:49-68](), [test/xmlsuite/check.py:35-82](), [test/xmlsuite/testsuite.c:174-192]()

## Test Data Organization
The project maintains an extensive collection of test files in `test/test-data/`, categorized by version (e.g., `2000`, `2004`, `r14`). These files include `.dwg` samples, `.dxf` baselines, and `.txt` metadata used by the various testing suites.

Sources: [test/Makefile.am:9-216]()

## Continuous Integration
The testing framework is designed to run within CI environments. Makefile targets in `test/` and `test/unit-testing/` drive the execution of these suites during the build process, supporting automated regression testing on every commit.

Sources: [test/Makefile.am:1-7](), [test/unit-testing/tests_common.h:165-175]()

---

