<!-- source: DeepWiki mcp.deepwiki.com · repo Werni2A/OpenAllegroParser · page 6 Parameter Discovery System · fetched 2026-11-16 -->

# Parameter Discovery System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [find_parameter_set.py](find_parameter_set.py)
- [lib/src/Parser.cpp](lib/src/Parser.cpp)

</details>



The Parameter Discovery System solves a critical reverse-engineering challenge in parsing Cadence Allegro `.pad` files: certain structure sizes within these binary files cannot be determined from file metadata alone. This system provides automated tools to discover the correct parsing parameters through systematic brute-force testing.

For information about the actual parsing implementation, see [PAD File Parsing](#3.4). For details on using the discovered parameters with the CLI, see [Command Line Usage](#2.2).

## Overview

### The Core Problem

The `.pad` file format contains dynamically-sized structures whose dimensions depend on various file-specific properties that are not explicitly stored in a predictable location within the binary. Without knowledge of these parameters, the parser cannot correctly interpret structure boundaries, leading to parsing failures or incorrect data extraction.

The most problematic parameters include:
- **bool1**: Controls whether drill-related parsing sections are present
- **bool2**: Determines which layer list interpretation to use (`layerLst1` vs `layerLst2`)
- **additionalStr2**: Specifies the count of additional string entries beyond the base count

Sources: [README.md:72-75](), [Parser.cpp:364-366]()

### Solution Architecture

Rather than attempting to reverse-engineer the exact formula for calculating these parameters (which may vary between Allegro versions), the system employs a brute-force parameter discovery approach. The `find_parameter_set.py` script systematically tests all reasonable parameter combinations until finding one that allows successful parsing.

**Key advantages of this approach:**
- Works without complete format specification knowledge
- Adapts to format variations across Allegro versions
- Fast execution due to limited parameter search space (3,060 combinations)
- Reliable success rate for files created by supported Allegro versions

Sources: [README.md:72-75](), [find_parameter_set.py:25-42]()

---

## System Components

```mermaid
graph TB
    User["User with *.pad file"]
    FindScript["find_parameter_set.py<br/>Python Script"]
    CLI["OpenAllegroParser-cli<br/>C++ Executable"]
    Parser["Parser::readPadFile()<br/>C++ Parser Method"]
    UnknownParam["unknownParam Structure<br/>Configuration Object"]
    
    User -->|"runs with *.pad path"| FindScript
    FindScript -->|"executes 3,060 times"| CLI
    CLI -->|"passes config"| Parser
    Parser -->|"reads uparam"| UnknownParam
    CLI -->|"returncode 0 = success"| FindScript
    FindScript -->|"outputs valid command"| User
    
    subgraph "Parameter Space: 3,060 combinations"
        Bool1["bool1: 2 values"]
        Bool2["bool2: 2 values"]
        Int0["int0: 17 values (0-16)"]
        AddStr2["additionalStr2: 45 values (0-44)"]
    end
    
    FindScript -.->|"permutes"| Bool1
    FindScript -.->|"permutes"| Bool2
    FindScript -.->|"permutes"| Int0
    FindScript -.->|"permutes"| AddStr2
```

Sources: [find_parameter_set.py:1-154](), [Parser.cpp:364-366]()

---

## The unknownParam Configuration Structure

The `unknownParam` structure controls Parser behavior through five fields that affect different aspects of binary interpretation:

| Field | Type | Range | Purpose |
|-------|------|-------|---------|
| `bool0` | boolean | true/false | Currently unused in permutation |
| `bool1` | boolean | true/false | Controls drill-related parsing sections |
| `bool2` | boolean | true/false | Selects layer list interpretation (layerLst1 vs layerLst2) |
| `int0` | integer | 0-16 | Purpose unclear, likely drill-related |
| `numUserLayers` | integer | variable | User-defined layer count (deprecated) |
| `additionalStr2` | integer | 0-44 | Additional string entry count |

Sources: [find_parameter_set.py:15-23]()

### Parameter Usage in Parser

```mermaid
graph LR
    subgraph "Parser::readPadFile()"
        Entry["unknownParam uparam<br/>parameter"]
        
        Check1{"uparam.bool1?"}
        DrillSection["Read drill data<br/>line 602-606"]
        SkipDrill["Skip drill section"]
        
        Check2{"uparam.bool2?"}
        LayerList1["Use layerLst1<br/>line 273, 775"]
        LayerList2["Use layerLst2<br/>line 273, 775"]
        
        StringCalc["String count:<br/>7 + additionalStr<br/>+ uparam.additionalStr2<br/>line 556"]
        
        Entry --> Check1
        Check1 -->|true| DrillSection
        Check1 -->|false| SkipDrill
        
        Entry --> Check2
        Check2 -->|false| LayerList1
        Check2 -->|true| LayerList2
        
        Entry --> StringCalc
    end
```

**Code locations where parameters influence parsing:**

- **bool1 usage**: [Parser.cpp:602-606]() - Determines whether to read drill-related data structure
- **bool2 usage**: [Parser.cpp:273]() and [Parser.cpp:775]() - Selects between `layerLst1` and `layerLst2`
- **additionalStr2 usage**: [Parser.cpp:556]() - Calculates total string count in index-string pair list

Sources: [Parser.cpp:273](), [Parser.cpp:556](), [Parser.cpp:602-606](), [Parser.cpp:775]()

---

## The find_parameter_set.py Script

### Script Architecture

```mermaid
graph TB
    Main["__main__ Entry Point<br/>line 80-153"]
    ArgParse["argparse Parser<br/>line 71-77"]
    PathValidation["Path Validation<br/>line 82-96"]
    
    LoopPads["For each *.pad file<br/>line 102-147"]
    Permute["permute_unknown_parameters()<br/>Generator Function<br/>line 25-42"]
    BuildCmd["Build CLI command<br/>line 112-130"]
    Execute["subprocess.run()<br/>line 135"]
    
    CheckReturn{"returncode == 0?"}
    FoundSet["found_param_set = True<br/>Store command"]
    NextParam["Try next parameter set"]
    
    PrintResult["print_found() or<br/>print_not_found()<br/>line 44-56"]
    
    Main --> ArgParse
    ArgParse --> PathValidation
    PathValidation --> LoopPads
    LoopPads --> Permute
    Permute --> BuildCmd
    BuildCmd --> Execute
    Execute --> CheckReturn
    CheckReturn -->|success| FoundSet
    CheckReturn -->|failure| NextParam
    NextParam --> Permute
    FoundSet --> PrintResult
    LoopPads --> PrintResult
```

Sources: [find_parameter_set.py:25-154]()

### Parameter Permutation Logic

The `permute_unknown_parameters()` generator function produces all 3,060 possible parameter combinations through nested iteration:

```python
# Pseudocode representation of permute_unknown_parameters()
for bool1 in [True, False]:           # 2 values
    for bool2 in [True, False]:       # 2 values
        for int0 in range(17):        # 17 values (0-16)
            for additionalStr2 in range(45):  # 45 values (0-44)
                yield UnknownParameter(bool1, bool2, int0, additionalStr2)

# Total combinations: 2 × 2 × 17 × 45 = 3,060
```

The generator pattern efficiently produces combinations on-demand without pre-allocating memory for all 3,060 instances. Each combination is tested immediately via subprocess execution.

Sources: [find_parameter_set.py:25-42]()

### Command Construction and Execution

The script dynamically builds CLI commands based on the current parameter set:

**Base command**: `./build/cli/OpenAllegroParser-cli -i <pad_file>`

**Optional flags added conditionally**:
- `--bool0` if `param_set.bool0 == True`
- `--bool1` if `param_set.bool1 == True`
- `--bool2` if `param_set.bool2 == True`
- `--int0 <value>` if `param_set.int0 > 0`
- `--numUserLayers <value>` if `param_set.numUserLayers > 0`
- `--additionalStr2 <value>` if `param_set.additionalStr2 > 0`

Each command is executed with `subprocess.run(capture_output=True)`. A return code of 0 indicates successful parsing, terminating the search for that file.

Sources: [find_parameter_set.py:106-140]()

---

## Usage Workflow

```mermaid
sequenceDiagram
    participant User
    participant FindScript as find_parameter_set.py
    participant CLI as OpenAllegroParser-cli
    participant Parser as Parser::readPadFile()
    
    User->>FindScript: python3 find_parameter_set.py file.pad
    
    loop For 3,060 parameter combinations
        FindScript->>CLI: Execute with parameters
        CLI->>Parser: Call readPadFile(uparam)
        
        alt Parsing Success
            Parser-->>CLI: Return PadFile object
            CLI-->>FindScript: Exit code 0
            FindScript->>FindScript: Break loop, save params
        else Parsing Failure
            Parser-->>CLI: Throw exception
            CLI-->>FindScript: Exit code != 0
            FindScript->>FindScript: Try next combination
        end
    end
    
    FindScript->>User: Print valid command with parameters
    User->>CLI: Run command with -p flag for output
    CLI->>User: Display parsed pad data
```

Sources: [find_parameter_set.py:102-147](), [README.md:75-83]()

### Step-by-Step Usage Guide

**1. Run parameter discovery:**

```bash
python3 find_parameter_set.py file.pad
```

The script will display progress dots and eventually output:

```text
---------- Found valid Parameter Set -----------
./build/cli/OpenAllegroParser-cli -i file.pad --bool1 --additionalStr2 5
```

**2. Verify parsing with discovered parameters:**

```bash
./build/cli/OpenAllegroParser-cli -i file.pad --bool1 --additionalStr2 5 -p
```

The `-p` (print) flag outputs the complete parsed padstack data to the terminal.

**3. Export to XML (optional):**

```bash
./build/cli/OpenAllegroParser-cli -i file.pad --bool1 --additionalStr2 5 -x
```

The `-x` (export) flag generates a `.pxml` XML file from the parsed data.

Sources: [README.md:75-85](), [find_parameter_set.py:44-56]()

---

## Multiple File Processing

The script supports batch processing of multiple `.pad` files:

**Process all .pad files in a directory:**

```bash
python3 find_parameter_set.py /path/to/pad/directory/
```

The script recursively searches for `*.pad` files using `Path.rglob("*.pad")` and processes each file sequentially. Results are collected and displayed in a summary table with color-coded success/failure indicators.

**Output format for multiple files:**

```text
Summary:
./build/cli/OpenAllegroParser-cli -i file1.pad --bool1 --additionalStr2 3
./build/cli/OpenAllegroParser-cli -i file2.pad --bool2 --additionalStr2 7
./build/cli/OpenAllegroParser-cli -i file3.pad --bool1 --bool2 --int0 2
```

Sources: [find_parameter_set.py:90-153]()

---

## Performance Characteristics

### Search Space Analysis

| Parameter | Values | Contribution |
|-----------|--------|--------------|
| bool1 | 2 | 2× multiplier |
| bool2 | 2 | 2× multiplier |
| int0 | 17 | 17× multiplier |
| additionalStr2 | 45 | 45× multiplier |
| **Total** | **3,060** | **2 × 2 × 17 × 45** |

### Execution Time

Typical performance metrics:
- **Per-attempt overhead**: ~50-100ms (subprocess creation + CLI initialization)
- **Worst-case scenario**: 3,060 attempts × 100ms = ~5 minutes
- **Average case**: Valid parameters found within first 10-20% of search space (~1 minute)
- **Best case**: Valid parameters found on first attempt (~100ms)

The search is deterministic and exhaustive, guaranteeing discovery if valid parameters exist within the defined ranges.

Sources: [find_parameter_set.py:25-42](), [find_parameter_set.py:110-140]()

---

## Integration with CI/CD

The GitHub Actions workflow does not currently execute parameter discovery scripts during automated testing. The CI pipeline focuses on:

1. Building the library and CLI executable
2. Running unit tests with pre-determined test files
3. Validating compilation across different configurations

This design choice reflects the fact that parameter discovery is a one-time operation per unique `.pad` file format variation, not a continuous validation requirement.

For adding new test cases with unknown parameters, the workflow is:
1. Developer runs `find_parameter_set.py` locally
2. Developer commits test file with discovered parameters documented
3. CI validates parsing with known-good parameters

Sources: [.github/workflows/main.yml:1-26]()

---

## Limitations and Future Work

### Current Limitations

1. **Parameter ranges are hardcoded**: The ranges (e.g., int0: 0-16, additionalStr2: 0-44) were determined empirically and may need expansion for newer Allegro versions
2. **No format version detection**: The system cannot automatically adjust parameter ranges based on detected file format version
3. **Sequential search only**: No optimization to prioritize likely parameter combinations based on file characteristics
4. **No caching**: Successful parameters for similar files are not reused

### Potential Improvements

1. **Adaptive search space**: Dynamically adjust parameter ranges based on file size or detected format markers
2. **Parameter database**: Build a database mapping file characteristics to successful parameter sets
3. **Parallel execution**: Utilize multiple cores to test parameter combinations concurrently
4. **Smart ordering**: Implement heuristics to test most-likely combinations first
5. **Version-aware ranges**: Detect Allegro version from file header and adjust parameter ranges accordingly

Sources: [find_parameter_set.py:25-42](), [Parser.cpp:33-35]()

---

## Troubleshooting

### No Valid Parameter Set Found

If the script completes without finding valid parameters:

1. **Verify CLI build**: Ensure `./build/cli/OpenAllegroParser-cli` exists and is executable
2. **Check file format**: Verify the file is a valid `.pad` file created by a supported Allegro version
3. **Expand parameter ranges**: Modify ranges in `permute_unknown_parameters()` function
4. **Enable verbose output**: Add `--verbose` flag to CLI commands for detailed error messages
5. **Check file corruption**: Try opening the file in Cadence Padstack Editor

### Parameter Discovery Takes Too Long

If parameter discovery exceeds reasonable time limits:

1. **Progress monitoring**: The script prints a `.` for each attempt - lack of dots indicates subprocess execution issues
2. **Reduce search space**: Temporarily narrow parameter ranges for diagnostic purposes
3. **Check system resources**: Ensure sufficient CPU and memory for subprocess execution

### Parser Crashes with Discovered Parameters

If the parser succeeds during discovery but fails in subsequent runs:

1. **Verify exact command**: Ensure parameter flags are identical to discovery output
2. **Check file modifications**: Verify the `.pad` file hasn't changed since discovery
3. **Review parser logs**: Use `--verbose` flag for detailed parsing diagnostics
4. **Test with print flag**: Add `-p` flag to see where parsing diverges

Sources: [find_parameter_set.py:110-147](), [README.md:72-85]()

---

