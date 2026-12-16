<!-- source: DeepWiki mcp.deepwiki.com · repo lclevy/canon_cr3 · page 4 Reference Data and Validation · fetched 2026-11-16 -->

# Reference Data and Reference Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [exiftool/readme.TXT](exiftool/readme.TXT)
- [output/m50.txt](output/m50.txt)

</details>



## Purpose and Scope
This section covers the methodology and reference data used to validate format findings, parse structures, and parser outputs within `canon_cr3`. By comparing internal tool execution against external verbose dumps and known regression references, the project ensures correct interpretation of ISOBMFF structures, Canon custom UUID boxes, and CRX codec payloads.

For detailed breakdowns, see the child pages:
- [ExifTool Dumps](#4.1)
- [Recorded parse_cr3 Output](#4.2)
- [Sample Files and Test Suite](#4.3)

Sources: `[exiftool/readme.TXT:1-2](), [output/m50.txt:1-113]()`

---

## 4.1 ExifTool Dumps
The repository utilizes third-party verbose metadata dumps to verify tag values, maker notes, and container parsing logic. Specifically, `exiftool/` contains command output logs generated via ExifTool's verbose `-v3` flag against reference bodies like the Canon EOS M50 (`[exiftool/readme.TXT:1-2]()`). These dumps act as an independent specification reference for validating ISOBMFF atom hierarchies and custom tag offsets.

For details, see [ExifTool Dumps](#4.1).

Sources: `[exiftool/readme.TXT:1-2]()`

---

## 4.2 Recorded parse_cr3 Output
The `output/` directory stores historical or baseline text executions of `parse_cr3.py` across different camera models and formats (e.g., `output/m50.txt` for the EOS M50, CRAW variants, G7X Mark III, and CRM files). These files record hierarchical box structures, including major brands (`ftyp`), movie headers (`moov`), Canon metadata UUIDs (`CNCV`, `CCTP`, `CCDT`, `CTBO`), track descriptions (`trak`), and raw data offsets (`co64`) (`[output/m50.txt:1-113]()`). They serve as regression references to catch parser regressions during development.

For details, see [Recorded parse_cr3 Output](#4.2).

Sources: `[output/m50.txt:1-113]()`

### Validation Data Pipeline
```mermaid
graph TD
  "SampleCR3Files" -->|"parse_cr3.py"| "OutputDirectory"
  "OutputDirectory" -->|"m50.txt"| "RegressionReferences"
  "ExifToolBinary" -->|"exiftool/readme.TXT"| "VerboseDumps"
```
Sources: `[exiftool/readme.TXT:1-2](), [output/m50.txt:1-113]()`

---

## 4.3 Sample Files and Test Suite
To maintain stability, the test framework combines raw sample files (`samples/`) with automated test suites (`tests/test_api.py`). These tests validate the high-level Image API, ensuring that previews, thumbnails, and metadata properties are correctly extracted from both CR3 and legacy formats without crashing or producing corrupt binary streams.

For details, see [Sample Files and Test Suite](#4.3).

Sources: `[exiftool/readme.TXT:1-2](), [output/m50.txt:1-113]()`

### Code Entity Validation Mapping
```mermaid
graph LR
  "ExifToolDump" -->|"CrossCheck"| "CrxParser"
  "ParsedOutputTxt" -->|"RegressionBaseline"| "ParseCr3Script"
  "SamplePairs" -->|"APIExpectations"| "TestApiPy"
```
Sources: `[output/m50.txt:1-113]()`

---

