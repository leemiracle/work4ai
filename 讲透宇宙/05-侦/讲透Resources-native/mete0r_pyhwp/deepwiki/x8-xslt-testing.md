<!-- source: DeepWiki mcp.deepwiki.com · repo mete0r/pyhwp · extra page XSLT Testing · fetched 2026-11-16 -->

# XSLT Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [buildout.cfg](buildout.cfg)
- [buildouts/components/xalan-j-2.7.2.cfg](buildouts/components/xalan-j-2.7.2.cfg)
- [buildouts/developer.cfg](buildouts/developer.cfg)
- [buildouts/maintainer.cfg](buildouts/maintainer.cfg)
- [buildouts/tester.cfg](buildouts/tester.cfg)
- [buildouts/translator.cfg](buildouts/translator.cfg)
- [buildouts/user.cfg](buildouts/user.cfg)
- [docs/conf.py](docs/conf.py)
- [misc/docs-upload](misc/docs-upload)
- [samples/aligns.hwp](samples/aligns.hwp)
- [samples/issue30.hwp](samples/issue30.hwp)
- [samples/linespacing.hwp](samples/linespacing.hwp)
- [samples/paragraph-split-page.hwp](samples/paragraph-split-page.hwp)
- [samples/shapecontainer-2.hwp](samples/shapecontainer-2.hwp)
- [samples/shapepict-scaled.hwp](samples/shapepict-scaled.hwp)
- [samples/shaperect.hwp](samples/shaperect.hwp)
- [src/hwp5/compressed.py](src/hwp5/compressed.py)
- [tools/unpack/pyhwp_unpack.py](tools/unpack/pyhwp_unpack.py)
- [tools/unpack/setup.py](tools/unpack/setup.py)
- [tox.ini.in](tox.ini.in)

</details>



## Purpose and Scope

This document describes the XSLT stylesheet testing infrastructure in pyhwp. XSLT tests validate the correctness of XSLT transformations used to convert HWP documents to OpenDocument (ODT) and HTML formats. For information about the XSLT stylesheets themselves, see [XSLT Stylesheets](#5.1). For information about external XSLT tool integration, see [External Tool Integration](#5.3).

The XSLT testing system validates transformations by:
- Converting sample HWP files to XML format
- Applying XSLT stylesheets to the XML
- Comparing results against expected outputs
- Measuring transformation coverage

---

## XSLT Test Architecture

The XSLT testing system consists of custom tooling, fixture generation, and integration with multiple XSLT processors.

```mermaid
graph TD
    subgraph "Test Input Sources"
        SAMPLES["Sample HWP Files<br/>samples/*.hwp"]
        FIXTURES_DIR["Test Fixtures<br/>pyhwp-tests/hwp5_tests/fixtures"]
        XSL_TESTS["XSL Test Suite<br/>pyhwp-tests/hwp5_xsl_tests"]
    end
    
    subgraph "Fixture Preparation"
        PREP_SCRIPT["prepare-hwp5-xsl-fixtures.py"]
        HWP5PROC["hwp5proc xml"]
        XML_FIXTURES["Generated XML Fixtures<br/>*.xml files"]
    end
    
    subgraph "XSLT Test Execution"
        XSLTEST["xsltest Tool<br/>tools/xsltest"]
        STYLESHEETS["XSLT Stylesheets<br/>pyhwp/hwp5/xsl/"]
        XSLTPROC["xsltproc<br/>External Processor"]
    end
    
    subgraph "Coverage Analysis"
        XALAN["Xalan-J 2.7.2<br/>Java XSLT Processor"]
        JXML_COV["jxml-cov-test<br/>Coverage Tool"]
        COV_REPORT["Coverage Report<br/>xsltcoverage.xml"]
    end
    
    subgraph "Test Results"
        GENERATED["Generated Output"]
        EXPECTED["Expected Output"]
        COMPARISON["Test Pass/Fail"]
    end
    
    SAMPLES --> PREP_SCRIPT
    FIXTURES_DIR --> PREP_SCRIPT
    PREP_SCRIPT --> HWP5PROC
    HWP5PROC --> XML_FIXTURES
    
    XML_FIXTURES --> XSLTEST
    XSL_TESTS --> XSLTEST
    STYLESHEETS --> XSLTEST
    XSLTEST --> XSLTPROC
    
    XSLTEST --> GENERATED
    XSL_TESTS --> EXPECTED
    GENERATED --> COMPARISON
    EXPECTED --> COMPARISON
    
    STYLESHEETS --> JXML_COV
    XML_FIXTURES --> JXML_COV
    JXML_COV --> XALAN
    XALAN --> COV_REPORT
```

**Sources:** [tox.ini.in:19-20](), [buildouts/developer.cfg:35-47]()

---

## xsltest Tool

The `xsltest` tool is a custom test runner specifically designed for validating XSLT transformations in the pyhwp project.

### xsltest Command-Line Interface

The `xsltest` tool is invoked with the following parameters:

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `--styles-dir` | Directory containing XSLT stylesheets | `pyhwp/hwp5/xsl` |
| `--import-dir` | Directory with generated XML fixtures | `tmp/hwp5_xsl_fixtures` |
| `--gen-dir` | Directory for generated test outputs | `tmp/hwp5_xsl_tests` |
| Test directory | Path to test suite definitions | `pyhwp-tests/hwp5_xsl_tests` |

### xsltest Integration Points

```mermaid
graph LR
    subgraph "Build Configuration"
        DEVELOPER_CFG["buildouts/developer.cfg<br/>xsltest part"]
        BUILDOUT["Buildout System"]
    end
    
    subgraph "Test Execution Contexts"
        TOX["tox.ini.in<br/>testenv commands"]
        TEST_XSL["bin/test-xsl<br/>Script"]
        TEST_COV["bin/test-xsl-cov<br/>Coverage Script"]
    end
    
    subgraph "xsltest Package"
        XSLTEST_TOOL["tools/xsltest/<br/>Python package"]
        ENTRY_POINT["console_scripts<br/>entry point"]
    end
    
    DEVELOPER_CFG --> BUILDOUT
    BUILDOUT --> XSLTEST_TOOL
    XSLTEST_TOOL --> ENTRY_POINT
    
    ENTRY_POINT --> TOX
    ENTRY_POINT --> TEST_XSL
    ENTRY_POINT --> TEST_COV
```

**Sources:** [buildouts/developer.cfg:16,78-80](), [tox.ini.in:20](), [buildouts/tester.cfg:59]()

---

## Fixture Preparation

XSLT test fixtures are XML representations of sample HWP documents, generated by the `prepare-hwp5-xsl-fixtures.py` script.

### Fixture Generation Workflow

```mermaid
graph TD
    START["Test Execution Starts"]
    PREP["prepare-hwp5-xsl-fixtures.py"]
    
    FIXTURES_IN["--fixtures-dir<br/>pyhwp-tests/hwp5_tests/fixtures"]
    OUT_DIR["--out-dir<br/>envtmpdir/hwp5_xsl_fixtures"]
    
    ITERATE["Iterate Sample HWP Files"]
    CONVERT["hwp5proc xml sample.hwp"]
    XML_OUT["sample.hwp.xml"]
    
    COPY["Copy to Output Directory"]
    READY["Fixtures Ready"]
    
    START --> PREP
    FIXTURES_IN --> PREP
    PREP --> OUT_DIR
    PREP --> ITERATE
    ITERATE --> CONVERT
    CONVERT --> XML_OUT
    XML_OUT --> COPY
    COPY --> OUT_DIR
    OUT_DIR --> READY
    READY --> XSLTEST["xsltest Execution"]
```

The fixture preparation step occurs before `xsltest` execution in the test pipeline:

1. **Source Fixtures**: Located in `pyhwp-tests/hwp5_tests/fixtures`, these are sample HWP files used across all tests
2. **XML Conversion**: `hwp5proc xml` command converts each HWP file to XML format
3. **Temporary Storage**: Generated XML files are placed in `envtmpdir/hwp5_xsl_fixtures` for test isolation
4. **Import to xsltest**: The `--import-dir` parameter references these fixtures during test execution

**Sources:** [tox.ini.in:19](), [buildouts/tester.cfg:58]()

---

## Test Execution in tox

XSLT tests are integrated into the tox multi-environment testing workflow.

### tox Test Pipeline

The XSLT testing occurs as the final stage in the tox test pipeline, after unit tests and CLI tests:

```mermaid
graph TD
    TOX_START["tox testenv"]
    
    CLEANUP["cleanup-pyc.py<br/>Remove compiled files"]
    MKDIR["Create envtmpdir"]
    DEPS["Install Dependencies<br/>wheel, nose, coverage"]
    
    UNIT["Unit Tests<br/>nosetests with coverage"]
    CLI["CLI Tests<br/>test-cli.py"]
    
    PREP_XSL["prepare-hwp5-xsl-fixtures.py<br/>Generate XML fixtures"]
    XSLTEST_RUN["xsltest<br/>Run XSLT tests"]
    
    TOX_END["Test Suite Complete"]
    
    TOX_START --> CLEANUP
    CLEANUP --> MKDIR
    MKDIR --> DEPS
    DEPS --> UNIT
    UNIT --> CLI
    CLI --> PREP_XSL
    PREP_XSL --> XSLTEST_RUN
    XSLTEST_RUN --> TOX_END
```

### tox Environment Variables

| Variable | Description | Example |
|----------|-------------|---------|
| `{toxinidir}` | Root project directory | `/path/to/pyhwp` |
| `{envtmpdir}` | Environment-specific temp dir | `parts/tox/py27/tmp` |
| `{envpython}` | Python interpreter for env | `parts/tox/py27/bin/python` |

**Sources:** [tox.ini.in:8-20]()

---

## XSLT Stylesheets Under Test

The XSLT tests validate transformations defined in the `pyhwp/hwp5/xsl` directory.

### Stylesheet Organization

```mermaid
graph TD
    XSL_DIR["pyhwp/hwp5/xsl/"]
    
    subgraph "OpenDocument Conversion"
        ODT_CONTENT["odt-content.xsl<br/>Document content"]
        ODT_STYLES["odt-styles.xsl<br/>Document styles"]
        ODT_COMMON["odt-*.xsl<br/>Common utilities"]
    end
    
    subgraph "HTML Conversion"
        HWP5CSS["hwp5css.xsl<br/>CSS generation"]
        HTML_XSLT["html-*.xsl<br/>HTML output"]
    end
    
    subgraph "Test Suite"
        XSL_TESTS["pyhwp-tests/hwp5_xsl_tests/<br/>Test definitions"]
        EXPECTED["Expected outputs<br/>per stylesheet"]
    end
    
    XSL_DIR --> ODT_CONTENT
    XSL_DIR --> ODT_STYLES
    XSL_DIR --> ODT_COMMON
    XSL_DIR --> HWP5CSS
    XSL_DIR --> HTML_XSLT
    
    ODT_CONTENT --> XSL_TESTS
    ODT_STYLES --> XSL_TESTS
    HWP5CSS --> XSL_TESTS
    XSL_TESTS --> EXPECTED
```

The `--styles-dir` parameter passed to `xsltest` points to the XSLT stylesheet directory, allowing the test runner to locate and apply transformations.

**Sources:** [tox.ini.in:20](), [buildouts/developer.cfg:38]()

---

## Sample HWP Files for Testing

XSLT tests use a variety of sample HWP files to validate transformation behavior across different document structures.

### Sample File Examples

The provided sample files demonstrate various HWP document features:

| Sample File | Purpose | Key Features |
|-------------|---------|--------------|
| `shaperect.hwp` | Shape with rectangle | GIF image, embedded BIN data |
| `shapecontainer-2.hwp` | Shape container | Nested shapes, complex layout |
| `shapepict-scaled.hwp` | Scaled picture | Image scaling, positioning |
| `aligns.hwp` | Text alignment | Left, center, right, justify |
| `issue30.hwp` | Regression test | Specific bug reproduction |
| `linespacing.hwp` | Line spacing | Paragraph formatting |

### Sample File Structure

Each sample HWP file follows the OLE compound document structure:

```mermaid
graph TD
    HWP["*.hwp File<br/>OLE Compound"]
    
    ROOT["Root Entry"]
    FILEHEADER["FileHeader<br/>Stream"]
    DOCINFO["DocInfo<br/>Stream"]
    BODYTEXT["BodyText<br/>Stream"]
    BINDATA["BinData/<br/>Directory"]
    
    SECTION["Section0<br/>Compressed stream"]
    BIN_FILES["BIN*.jpg<br/>Embedded images"]
    
    HWP --> ROOT
    ROOT --> FILEHEADER
    ROOT --> DOCINFO
    ROOT --> BODYTEXT
    ROOT --> BINDATA
    
    BODYTEXT --> SECTION
    BINDATA --> BIN_FILES
```

**Sources:** [samples/shaperect.hwp](), [samples/shapecontainer-2.hwp](), [samples/shapepict-scaled.hwp](), [samples/aligns.hwp](), [samples/issue30.hwp](), [samples/linespacing.hwp]()

---

## XSLT Coverage Analysis

XSLT test coverage is measured using Xalan-J with the jxml-cov-test tool.

### Coverage Collection Setup

```mermaid
graph LR
    subgraph "Coverage Infrastructure"
        XALAN_CFG["buildouts/components/<br/>xalan-j-2.7.2.cfg"]
        XALAN_DOWNLOAD["Download Xalan-J<br/>xalan-j_2_7_2-bin-2jars.tar.gz"]
        XALAN_JARS["Xalan JAR Files<br/>xalan.jar, xercesImpl.jar,<br/>serializer.jar, xml-apis.jar"]
    end
    
    subgraph "Coverage Execution"
        TEST_XSL_COV["bin/test-xsl-cov<br/>Coverage script"]
        JXML_COV["jxml-cov-test<br/>Coverage tool"]
        CLASSPATH["CLASSPATH with<br/>Xalan JARs"]
    end
    
    subgraph "Coverage Output"
        COV_XML["xsltcoverage.xml<br/>Coverage report"]
    end
    
    XALAN_CFG --> XALAN_DOWNLOAD
    XALAN_DOWNLOAD --> XALAN_JARS
    XALAN_JARS --> CLASSPATH
    
    CLASSPATH --> JXML_COV
    TEST_XSL_COV --> JXML_COV
    JXML_COV --> COV_XML
```

### Coverage Script Configuration

The `test-xsl-cov` script is generated by buildout with the following configuration:

```
CLASSPATH=${xalan-j-2.7.2:jars} ${jxml:location}/bin/jxml-cov-test $*
```

This script:
1. Sets `CLASSPATH` to include Xalan-J JARs
2. Invokes `jxml-cov-test` with Xalan as the XSLT processor
3. Generates coverage data in `xsltcoverage.xml` format

**Sources:** [buildouts/developer.cfg:41-47](), [buildouts/components/xalan-j-2.7.2.cfg:1-17](), [.gitignore:43]()

---

## Test Script Generation

The buildout system generates test execution scripts using templates.

### test-xsl Script

The `test-xsl` script is generated from a template:

```mermaid
graph TD
    INPUT["misc/test-xsl.in<br/>Template file"]
    RECIPE["collective.recipe.template"]
    OUTPUT["bin/test-xsl<br/>Executable script"]
    
    PARAMS["Substitution Parameters:<br/>buildout:directory<br/>buildout:bin-directory"]
    
    INPUT --> RECIPE
    PARAMS --> RECIPE
    RECIPE --> OUTPUT
    OUTPUT --> EXEC["Execute XSLT Tests"]
```

The generated script orchestrates:
- Fixture preparation
- XSLT test execution
- Result validation

**Sources:** [buildouts/developer.cfg:35-39]()

---

## Directory Structure for XSLT Tests

XSLT tests require specific directory organization for fixtures, outputs, and test definitions.

### XSLT Test Directory Layout

```mermaid
graph TD
    ROOT["Project Root"]
    
    subgraph "Source Directories"
        PYHWP["pyhwp/hwp5/xsl/<br/>XSLT stylesheets"]
        TESTS["pyhwp-tests/hwp5_xsl_tests/<br/>Test definitions"]
        FIXTURES["pyhwp-tests/hwp5_tests/fixtures/<br/>Sample HWP files"]
    end
    
    subgraph "Generated Directories (envtmpdir)"
        XML_FIX["hwp5_xsl_fixtures/<br/>Generated XML fixtures"]
        GEN_OUT["hwp5_xsl_tests/<br/>Generated outputs"]
    end
    
    subgraph "Build Artifacts"
        BIN["bin/<br/>xsltest, test-xsl, test-xsl-cov"]
        PARTS["parts/<br/>Downloaded tools"]
    end
    
    ROOT --> PYHWP
    ROOT --> TESTS
    ROOT --> FIXTURES
    ROOT --> XML_FIX
    ROOT --> GEN_OUT
    ROOT --> BIN
    ROOT --> PARTS
```

**Directory Purposes:**

- `pyhwp/hwp5/xsl/`: Source XSLT stylesheets to be tested (referenced by `--styles-dir`)
- `pyhwp-tests/hwp5_xsl_tests/`: Test suite definitions and expected outputs
- `pyhwp-tests/hwp5_tests/fixtures/`: Sample HWP files shared across test types
- `envtmpdir/hwp5_xsl_fixtures/`: Temporary XML fixtures generated per test run
- `envtmpdir/hwp5_xsl_tests/`: Generated transformation outputs for comparison

**Sources:** [tox.ini.in:19-20](), [buildouts/developer.cfg:78-80]()

---

## Expected Output Management

XSLT tests compare generated transformation outputs against expected results stored in the test suite.

### Expected Output Update

The `expected-output-update` script regenerates expected outputs when XSLT transformations are intentionally modified:

```mermaid
graph TD
    UPDATE_START["expected-output-update"]
    FIND_SAMPLES["Find all samples/*.hwp"]
    PARALLEL["GNU parallel execution"]
    
    WORKER["expected-output-update-worker"]
    
    subgraph "Per-Sample Processing"
        HWP5PROC_XML["hwp5proc xml → formatted.xml"]
        HWP5ODT["hwp5odt → .odt.d/ directory"]
        HWP5HTML["hwp5html → .html.d/ directory"]
        
        UNZIP["Unzip ODT package"]
        FORMAT["xmllint --format"]
        C14N["xmllint --c14n<br/>Canonicalization"]
    end
    
    UPDATE_START --> FIND_SAMPLES
    FIND_SAMPLES --> PARALLEL
    PARALLEL --> WORKER
    
    WORKER --> HWP5PROC_XML
    WORKER --> HWP5ODT
    WORKER --> HWP5HTML
    
    HWP5ODT --> UNZIP
    HWP5HTML --> FORMAT
    HWP5PROC_XML --> C14N
    C14N --> FORMAT
```

This workflow ensures that:
1. XML outputs are canonicalized and formatted consistently
2. ODT packages are extracted for inspection
3. HTML outputs are formatted for readable diffs

**Sources:** [buildouts/developer.cfg:258-337]()

---

## Integration with Mass Testing

XSLT tests complement the mass testing infrastructure for validation across many sample files.

### Mass Testing Workflow

```mermaid
graph LR
    subgraph "Sample Collection"
        SAMPLES_LOCAL["samples.local/<br/>Organized by SHA1"]
        BLOB_DIR["blob/<br/>Deduplicated files"]
    end
    
    subgraph "Mass Test Execution"
        MASSTEST["bin/masstest"]
        MASSTEST_WORKER["bin/masstest-worker"]
        PARALLEL_EXEC["GNU parallel"]
    end
    
    subgraph "Test Operations"
        HWP5PROC_XML["hwp5proc xml"]
        XMLLINT["xmllint --format"]
        VALIDATION["XML validation"]
    end
    
    subgraph "Results"
        FAILED["parts/masstest/failed/<br/>Failed samples"]
        ERRORS["parts/masstest/errors/<br/>Error logs"]
        SUCCESS["Success: Remove from failed/"]
    end
    
    SAMPLES_LOCAL --> MASSTEST
    MASSTEST --> PARALLEL_EXEC
    PARALLEL_EXEC --> MASSTEST_WORKER
    
    MASSTEST_WORKER --> HWP5PROC_XML
    HWP5PROC_XML --> XMLLINT
    XMLLINT --> VALIDATION
    
    VALIDATION -->|Fail| FAILED
    VALIDATION -->|Fail| ERRORS
    VALIDATION -->|Pass| SUCCESS
```

The mass testing system validates that:
- All sample HWP files can be converted to valid XML
- XML output is well-formed (validated by `xmllint`)
- Regressions are detected across the entire sample corpus

**Sources:** [buildouts/developer.cfg:148-227]()

---

## clitest Integration

The `clitest` tool is downloaded and used for command-line interface testing, which complements XSLT testing.

### clitest Setup

```mermaid
graph LR
    BUILDOUT_CFG["buildout.cfg"]
    
    RECIPE["hexagonit.recipe.download"]
    DOWNLOAD["Download from GitHub<br/>aureliojargas/clitest/0.3.0"]
    
    DEST["bin/clitest<br/>Executable (mode 0700)"]
    
    CLI_TESTS["misc/test-cli.py<br/>CLI test execution"]
    
    BUILDOUT_CFG --> RECIPE
    RECIPE --> DOWNLOAD
    DOWNLOAD --> DEST
    DEST --> CLI_TESTS
```

The `clitest` tool enables testing of command-line tool behavior, including:
- `hwp5proc` subcommands
- `hwp5odt` conversion options
- `hwp5html` output validation

**Sources:** [buildout.cfg:14-19](), [tox.ini.in:18]()

---

## Test Execution Commands

Summary of commands for running XSLT tests in different contexts.

### Direct Execution

| Command | Purpose | Context |
|---------|---------|---------|
| `bin/xsltest --styles-dir=pyhwp/hwp5/xsl ...` | Run XSLT tests directly | Development |
| `bin/test-xsl` | Run XSLT tests (with setup) | Development |
| `bin/test-xsl-cov` | Run with coverage collection | Development |
| `tox` | Run all tests including XSLT | CI/Local |
| `bin/masstest` | Mass test across all samples | Validation |

### tox Environment Execution

Within a tox environment, XSLT tests are executed as:

```
python misc/prepare-hwp5-xsl-fixtures.py \
  --fixtures-dir=pyhwp-tests/hwp5_tests/fixtures \
  --out-dir=<envtmpdir>/hwp5_xsl_fixtures

bin/xsltest \
  --styles-dir=pyhwp/hwp5/xsl \
  --import-dir=<envtmpdir>/hwp5_xsl_fixtures \
  --gen-dir=<envtmpdir>/hwp5_xsl_tests \
  pyhwp-tests/hwp5_xsl_tests
```

**Sources:** [tox.ini.in:19-20](), [buildouts/developer.cfg:35-47](), [buildouts/tester.cfg:58-59]()

---

