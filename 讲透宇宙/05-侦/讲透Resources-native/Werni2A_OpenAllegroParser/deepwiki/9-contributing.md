<!-- source: DeepWiki mcp.deepwiki.com · repo Werni2A/OpenAllegroParser · page 9 Contributing · fetched 2026-11-16 -->

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [find_parameter_set.py](find_parameter_set.py)
- [test/CMakeLists.txt](test/CMakeLists.txt)
- [test/src/unit_tests.cpp](test/src/unit_tests.cpp)

</details>



This document provides guidelines for contributing to the OpenAllegroParser project. It covers development environment setup, testing requirements, code organization, and the submission process for new features or bug fixes.

For information about building and using the project, see [Getting Started](#2). For details on the internal parser architecture, see [Binary Parsing System](#3). For extending the parser with new file format support, see [Extending the Parser](#8.1).

---

## Types of Contributions

The OpenAllegroParser project welcomes several types of contributions, each addressing different aspects of reverse-engineering Cadence Allegro binary file formats.

**Contribution Areas**

```mermaid
graph TD
    Contributions["Contribution Types"]
    
    TestFiles["Test Files<br/>*.pad, *.brd files"]
    FormatDocs["Format Documentation<br/>Binary structure analysis"]
    UnitTests["Unit Tests<br/>Catch2 test cases"]
    CodeImpl["Parser Implementation<br/>New format support"]
    ParamDiscovery["Parameter Discovery<br/>unknownParam configurations"]
    
    Contributions --> TestFiles
    Contributions --> FormatDocs
    Contributions --> UnitTests
    Contributions --> CodeImpl
    Contributions --> ParamDiscovery
    
    TestFiles --> Manual["Manual Creation<br/>Cadence Padstack Editor"]
    TestFiles --> Automated["Automated Generation<br/>SKILL scripts"]
    
    FormatDocs --> BinaryAnalysis["Hex dump analysis"]
    FormatDocs --> StructureDocs["Structure documentation"]
    
    UnitTests --> ExistingFormats["Test existing parsers"]
    UnitTests --> NewFormats["Test new formats"]
    
    CodeImpl --> NewParsers["New file type parsers"]
    CodeImpl --> Bugfixes["Bug fixes"]
    
    ParamDiscovery --> NewConfigs["New unknownParam sets"]
```

Sources: [README.md:370-376]()

**Test File Contributions**

Contributors can provide test files created manually using Cadence Padstack Editor or generated programmatically via SKILL scripts. These files are stored in the `test_cases/` directory with sequential numeric prefixes (e.g., `0000.pad`, `0001.pad`). Access to Cadence tools is available through the free [Cadence Allegro Viewer](https://www.cadence.com/en_US/home/tools/pcb-design-and-analysis/allegro-downloads-start.html).

**Format Documentation**

Since the binary file formats are proprietary and undocumented, reverse-engineering efforts are valuable. Contributors can analyze binary structures using hex editors, document field meanings, and identify patterns that help understand dynamic structure sizing.

**Code Implementation**

Code contributions include new parser implementations for additional file formats (`.brd`, `.mdd`, `.dra`, etc.), bug fixes in existing parsers, and improvements to the XML export functionality.

Sources: [README.md:8-20](), [README.md:370-378]()

---

## Development Environment Setup

### Prerequisites

The project requires a C++17-compliant compiler, CMake 3.5 or higher, and vcpkg for dependency management. The following external libraries are automatically managed by vcpkg:

| Dependency | Purpose |
|------------|---------|
| Boost (program_options) | Command-line argument parsing |
| fmt | String formatting |
| libzippp | ZIP archive extraction |
| magic_enum | Enumeration reflection |
| nameof | Name reflection |
| spdlog | Logging infrastructure |
| TinyXML2 | XML generation |
| Catch2 | Unit testing framework |

Sources: [README.md:52-63]()

### Initial Setup Workflow

```mermaid
graph LR
    Clone["git clone<br/>OpenAllegroParser"]
    Vcpkg["Setup vcpkg<br/>./vcpkg/bootstrap-vcpkg.sh"]
    CMakeConfig["cmake -B build<br/>-DCMAKE_TOOLCHAIN_FILE"]
    CMakeBuild["cmake --build build"]
    RunTests["cd test && ../build/test/test"]
    
    Clone --> Vcpkg
    Vcpkg --> CMakeConfig
    CMakeConfig --> CMakeBuild
    CMakeBuild --> RunTests
    
    Vcpkg --> VcpkgJSON["vcpkg.json<br/>Dependency manifest"]
    CMakeConfig --> RootCMake["CMakeLists.txt"]
    CMakeBuild --> LibBuild["libOpenAllegroParser.so"]
    CMakeBuild --> CliBuild["OpenAllegroParser-cli"]
    CMakeBuild --> TestBuild["test executable"]
```

Sources: [README.md:45-50](), [.github/workflows/main.yml:11-21]()

### Build Commands

```bash
# Clone and setup vcpkg
git clone https://github.com/microsoft/vcpkg.git
./vcpkg/bootstrap-vcpkg.sh

# Configure build with vcpkg toolchain
cmake -B build -S . -DCMAKE_TOOLCHAIN_FILE=vcpkg/scripts/buildsystems/vcpkg.cmake

# Build all targets (library, CLI, tests)
cmake --build build

# Run test suite
cd test
../build/test/test
```

Sources: [README.md:47-50](), [.github/workflows/main.yml:18-25]()

---

## Code Organization

### Repository Structure

```mermaid
graph TD
    Root["Repository Root"]
    
    LibDir["lib/<br/>Core Library"]
    CliDir["cli/<br/>CLI Application"]
    TestDir["test/<br/>Test Suite"]
    Scripts["Python Scripts<br/>find_parameter_set.py<br/>pad_to_pxml.py"]
    CI[".github/workflows/<br/>CI Configuration"]
    
    Root --> LibDir
    Root --> CliDir
    Root --> TestDir
    Root --> Scripts
    Root --> CI
    
    LibDir --> LibSrc["src/<br/>Implementation *.cpp"]
    LibDir --> LibInc["include/<br/>Headers *.hpp"]
    
    CliDir --> CliSrc["src/main.cpp"]
    
    TestDir --> TestSrc["src/unit_tests.cpp<br/>src/Misc/Test_*.cpp"]
    TestDir --> TestCases["test_cases/<br/>0000.pad - 0054.pad"]
    TestDir --> TestCMake["CMakeLists.txt"]
    
    LibSrc --> Parser["Parser.cpp<br/>Binary parsing logic"]
    LibSrc --> DataStream["DataStream.cpp<br/>Binary I/O"]
    LibSrc --> XmlGen["XmlGenerator.cpp<br/>XML export"]
    
    LibInc --> Structures["PadFile.hpp<br/>Pad.hpp<br/>Data structures"]
    LibInc --> Enums["Enumerations<br/>Figure, Layer, Units, etc."]
```

Sources: [README.md:45-50](), [test/CMakeLists.txt:1-40]()

### Key Source Files

**Core Library Components**

| Component | Location | Responsibility |
|-----------|----------|----------------|
| `Parser` | `lib/src/Parser.cpp` | Binary file parsing, format interpretation |
| `DataStream` | `lib/src/DataStream.cpp` | Sequential binary I/O abstraction |
| `XmlGenerator` | `lib/src/XmlGenerator.cpp` | XML export from PadFile objects |
| `PadFile` | `lib/include/PadFile.hpp` | Root data structure for padstack definitions |
| `Pad` | `lib/include/Pad.hpp` | Individual pad layer representation |

**Test Infrastructure**

The test suite is located in `test/src/unit_tests.cpp` and uses the Catch2 framework. Test cases are organized by feature with corresponding test files in `test_cases/`.

Sources: [test/src/unit_tests.cpp:1-10](), [test/CMakeLists.txt:16-20]()

---

## Writing Tests

### Test Structure

All tests use the Catch2 framework with the following pattern:

```cpp
TEST_CASE("Check <Feature> - <Variant>", "[Tag]")
{
    fs::path inputFile = "test_cases/XXXX.pad";
    
    unknownParam uparam;
    uparam.numUserLayers  = 0;
    uparam.bool1    = false;
    uparam.additionalStr2 = 0;
    
    Parser parser{inputFile};
    PadFile padFile = parser.readPadFile(uparam);
    
    REQUIRE(padFile.property == expected_value);
}
```

Sources: [test/src/unit_tests.cpp:11-26]()

### Test Case Workflow

```mermaid
graph LR
    CreatePad["Create Test File<br/>Cadence Padstack Editor"]
    SavePad["Save as 0XXX.pad<br/>in test_cases/"]
    DiscoverParams["Run find_parameter_set.py<br/>Determine unknownParam"]
    WriteTest["Write TEST_CASE<br/>in unit_tests.cpp"]
    RunTest["Run ../build/test/test"]
    CommitTest["Commit test + file"]
    
    CreatePad --> SavePad
    SavePad --> DiscoverParams
    DiscoverParams --> WriteTest
    WriteTest --> RunTest
    RunTest --> PassCheck{Test Pass?}
    PassCheck -->|Yes| CommitTest
    PassCheck -->|No| DebugTest["Debug parser"]
    DebugTest --> WriteTest
```

Sources: [test/src/unit_tests.cpp:11-1283]()

### Test Case Naming Convention

Test files in `test_cases/` use sequential four-digit prefixes starting at `0000.pad`. Each test case focuses on a specific feature or property combination:

| File Range | Feature Coverage |
|------------|------------------|
| `0000.pad` - `0011.pad` | PadstackUsage enumeration values |
| `0012.pad` - `0016.pad` | Drill offset and symbol properties |
| `0017.pad` | Complex drill hole configurations |
| `0019.pad` - `0023.pad` | Units enumeration (mils, inch, mm, cm, μm) |
| `0024.pad` - `0028.pad` | Accuracy levels (0-4) |
| `0033.pad` - `0044.pad` | Drill symbol figure types |
| `0045.pad` - `0049.pad` | Drill hole types |
| `0050.pad` - `0051.pad` | Complex slot configurations |
| `0052.pad` - `0053.pad` | Predefined layer combinations |
| `0054.pad` | User-defined mask layers |

Sources: [test/src/unit_tests.cpp:11-1283]()

### Writing a New Test

1. **Create test pad file** using Cadence Padstack Editor with specific properties
2. **Save to test_cases/** with next sequential number
3. **Discover parameters** using `find_parameter_set.py`:
   ```bash
   python3 find_parameter_set.py test_cases/0055.pad
   ```
4. **Write TEST_CASE** in `test/src/unit_tests.cpp`:
   ```cpp
   TEST_CASE("Check NewFeature - Variant", "[NewFeature]")
   {
       fs::path inputFile = "test_cases/0055.pad";
       
       unknownParam uparam;
       uparam.numUserLayers  = 0;  // From find_parameter_set.py
       uparam.bool1    = true;      // From find_parameter_set.py
       uparam.additionalStr2 = 2;  // From find_parameter_set.py
       
       Parser parser{inputFile};
       PadFile padFile = parser.readPadFile(uparam);
       
       REQUIRE(padFile.newProperty == expected_value);
   }
   ```
5. **Rebuild and run tests**:
   ```bash
   cmake --build build
   cd test && ../build/test/test
   ```

Sources: [test/src/unit_tests.cpp:11-26](), [README.md:72-84]()

---

## Parameter Discovery Process

### Why Parameter Discovery Is Needed

The `.pad` file format contains dynamically-sized structures whose sizes cannot be calculated from file metadata alone. The `unknownParam` structure provides configuration values that control how the parser interprets these dynamic sections.

```mermaid
graph TD
    Problem["Problem: *.pad files have<br/>dynamic structures<br/>without size metadata"]
    
    Solution["Solution: Brute-force<br/>parameter discovery<br/>3,060 combinations"]
    
    FindScript["find_parameter_set.py<br/>Permute parameters"]
    
    UnknownParam["unknownParam structure"]
    Bool1["bool1: affects parsing"]
    Bool2["bool2: layer list selection"]
    Int0["int0: 0-16 range"]
    AddStr["additionalStr2: 0-44 range"]
    
    TestCombination["Execute CLI with<br/>each parameter set"]
    CheckSuccess{CLI returns<br/>success?}
    
    Problem --> Solution
    Solution --> FindScript
    FindScript --> UnknownParam
    
    UnknownParam --> Bool1
    UnknownParam --> Bool2
    UnknownParam --> Int0
    UnknownParam --> AddStr
    
    UnknownParam --> TestCombination
    TestCombination --> CheckSuccess
    CheckSuccess -->|Yes| FoundParams["Valid parameters<br/>found"]
    CheckSuccess -->|No| NextCombo["Try next combination"]
    NextCombo --> TestCombination
```

Sources: [README.md:71-84](), [find_parameter_set.py:1-154]()

### Using find_parameter_set.py

The `find_parameter_set.py` script systematically tests all combinations of `unknownParam` values until finding one that allows successful parsing:

```python
class UnknownParameter:
    def __init__(self):
        self.bool0: bool = False
        self.bool1: bool = False
        self.bool2: bool = False
        self.int0: int = 0
        self.numUserLayers: int = 0
        self.additionalStr2: int = 0

def permute_unknown_parameters():
    param_set = UnknownParameter()
    
    for bool1 in [True, False]:
        param_set.bool1 = bool1
        
        for bool2 in [True, False]:
            param_set.bool2 = bool2
            
            for int0 in range(17):
                param_set.int0 = int0
                
                for additionalStr2 in range(45):
                    param_set.additionalStr2 = additionalStr2
                    
                    yield param_set
```

Sources: [find_parameter_set.py:15-42]()

### Running Parameter Discovery

**For a single file:**
```bash
python3 find_parameter_set.py test_cases/0017.pad
```

**For a directory of files:**
```bash
python3 find_parameter_set.py test_cases/
```

**Example output when parameters are found:**
```text
---------- Found valid Parameter Set -----------
./build/cli/OpenAllegroParser-cli -i test_cases/0017.pad --bool1
```

**When no valid parameters exist:**
```text
-------- No valid parameter set found! ---------
```

Sources: [README.md:72-84](), [find_parameter_set.py:44-154]()

### Parameter Impact on Parsing

The `unknownParam` configuration affects multiple parsing decisions:

| Parameter | Range | Impact on Parser |
|-----------|-------|------------------|
| `bool1` | true/false | Controls drill hole parsing behavior |
| `bool2` | true/false | Selects between two layer list interpretations (layerLst1 vs layerLst2) |
| `int0` | 0-16 | Possibly drill-related offset calculation |
| `numUserLayers` | any | Number of user-defined layers to parse |
| `additionalStr2` | 0-44 | Affects string table size (7 + additionalStr + uparam.additionalStr2) |

Sources: [find_parameter_set.py:15-42](), [test/src/unit_tests.cpp:17-19]()

---

## CI/CD Pipeline

### Automated Testing

Every push to the repository triggers the GitHub Actions CI pipeline, which builds and tests the project on Ubuntu Linux.

```mermaid
graph TB
    Push["git push"]
    Trigger["GitHub Actions Triggered<br/>.github/workflows/main.yml"]
    
    Setup["Setup Environment"]
    InstallDeps["Install Dependencies<br/>apt update, cmake"]
    CloneVcpkg["Clone vcpkg<br/>bootstrap-vcpkg.sh"]
    
    Build["Build Phase"]
    CMakeConfig["cmake -B build<br/>with vcpkg toolchain"]
    CMakeBuild["cmake --build build"]
    
    Test["Test Phase"]
    RunTests["cd test && ../build/test/test"]
    
    Results["Results"]
    PassFail{All tests<br/>pass?}
    
    Push --> Trigger
    Trigger --> Setup
    Setup --> InstallDeps
    InstallDeps --> CloneVcpkg
    
    CloneVcpkg --> Build
    Build --> CMakeConfig
    CMakeConfig --> CMakeBuild
    
    CMakeBuild --> Test
    Test --> RunTests
    
    RunTests --> Results
    Results --> PassFail
    PassFail -->|Yes| Success["✓ Build passes<br/>Ready to merge"]
    PassFail -->|No| Failure["✗ Build fails<br/>Fix required"]
```

Sources: [.github/workflows/main.yml:1-26]()

### CI Workflow Configuration

The CI workflow is defined in `.github/workflows/main.yml`:

**Trigger Configuration:**
```yaml
on: [push]
```

**Build Job Steps:**
1. Checkout code (`actions/checkout@v1`)
2. Install system dependencies (`apt update`, `apt install cmake`)
3. Setup vcpkg package manager
4. Configure CMake with vcpkg toolchain
5. Build library, CLI, and tests
6. Run test suite

Sources: [.github/workflows/main.yml:1-26]()

### Local Testing Before Push

To verify changes locally before pushing:

```bash
# Build everything
cmake -B build -S . -DCMAKE_TOOLCHAIN_FILE=vcpkg/scripts/buildsystems/vcpkg.cmake
cmake --build build

# Run full test suite
cd test
../build/test/test

# Run specific test tags
../build/test/test "[PadstackUsage]"
../build/test/test "[Accuracy]"
../build/test/test "[Complex]"
```

Sources: [.github/workflows/main.yml:18-25](), [test/src/unit_tests.cpp:11-26]()

---

## Submission Process

### Pull Request Workflow

```mermaid
graph LR
    Fork["Fork Repository"]
    Clone["git clone<br/>your fork"]
    Branch["git checkout -b<br/>feature-branch"]
    
    Develop["Develop Changes"]
    AddTests["Add/Update Tests"]
    LocalTest["Run Tests Locally"]
    
    Commit["git commit -m<br/>descriptive message"]
    Push["git push origin<br/>feature-branch"]
    PR["Open Pull Request"]
    
    Review["Code Review"]
    CI["CI Pipeline Runs"]
    
    Fork --> Clone
    Clone --> Branch
    Branch --> Develop
    
    Develop --> AddTests
    AddTests --> LocalTest
    LocalTest --> PassCheck{Tests Pass?}
    PassCheck -->|No| Develop
    PassCheck -->|Yes| Commit
    
    Commit --> Push
    Push --> PR
    
    PR --> Review
    PR --> CI
    
    Review --> Approved{Approved?}
    CI --> CIPassed{CI Passed?}
    
    Approved -->|Yes| ReadyMerge["Ready to Merge"]
    CIPassed -->|Yes| ReadyMerge
    
    Approved -->|No| RequestChanges["Address Feedback"]
    CIPassed -->|No| RequestChanges
    RequestChanges --> Develop
```

### Contribution Checklist

**Before submitting a pull request, ensure:**

- [ ] Code builds successfully with `cmake --build build`
- [ ] All existing tests pass with `../build/test/test`
- [ ] New functionality includes corresponding test cases
- [ ] Test files use sequential numbering in `test_cases/`
- [ ] `unknownParam` values are documented in test code
- [ ] CI pipeline passes on GitHub Actions
- [ ] Code follows existing project structure and style
- [ ] Commit messages are descriptive

**For new file format support:**

- [ ] Parser implementation added to `lib/src/`
- [ ] Header declarations added to `lib/include/`
- [ ] Data structures defined for file content
- [ ] XML export support added to `XmlGenerator`
- [ ] Multiple test cases covering format variations
- [ ] Documentation updated in `doc/` directory

**For bug fixes:**

- [ ] Reproducible test case demonstrating the bug
- [ ] Test case fails before fix, passes after fix
- [ ] Related test cases still pass

Sources: [README.md:370-378](), [.github/workflows/main.yml:1-26]()

---

## Code Style and Standards

### Validation Patterns

The codebase uses defensive programming with validation functions:

**Data Validation:**
- `assumeData()` - Validates expected data patterns
- `assumeZero()` - Verifies zero-valued fields

**Error Handling:**
- Use `std::runtime_error` for parsing errors
- Include context in exception messages
- Use `spdlog` for diagnostic logging

**Example Usage:**
```cpp
// Validate expected structure
mDs.assumeData({0x00, 0x01, 0x02});

// Verify padding bytes
mDs.assumeZero(4);

// Error reporting with context
throw std::runtime_error(fmt::format(
    "Unexpected value at offset {}: expected {}, got {}",
    offset, expected, actual
));
```

### Logging Practices

Use `spdlog` for diagnostic output:
- Info level for normal parsing progress
- Debug level for detailed structure analysis
- Warn level for recoverable inconsistencies
- Error level for parsing failures

Sources: Based on system architecture patterns described in high-level diagrams

---

## Getting Help

### Resources

- **GitHub Issues**: Report bugs or request features at the repository issue tracker
- **Documentation**: See other wiki pages for technical details:
  - [Parser Class](#3.1) - Understanding the parsing system
  - [Data Model](#4) - PadFile and Pad structures
  - [Testing and Quality Assurance](#7) - Test infrastructure details
  - [Extending the Parser](#8.1) - Adding new format support

### Cadence Tool Access

Contributors without access to Cadence tools can obtain the free [Cadence Allegro Viewer](https://www.cadence.com/en_US/home/tools/pcb-design-and-analysis/allegro-downloads-start.html) for viewing and analyzing Allegro files.

Be aware of [Cadence Terms and Conditions](https://www.cadence.com/content/dam/cadence-www/global/en_US/documents/terms-and-conditions/cadence-orcad.pdf) when working with their file formats.

Sources: [README.md:378](), [README.md:382-386]()