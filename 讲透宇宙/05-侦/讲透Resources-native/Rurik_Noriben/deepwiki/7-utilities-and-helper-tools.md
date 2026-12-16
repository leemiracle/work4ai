<!-- source: DeepWiki mcp.deepwiki.com · repo Rurik/Noriben · page 7 Utilities and Helper Tools · fetched 2026-11-16 -->

# Utilities and Helper Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [NoribenRead.py](NoribenRead.py)

</details>



This document covers auxiliary tools that complement the core Noriben analysis functionality. These utilities provide post-analysis capabilities such as searching, querying, and aggregating results across multiple malware analysis sessions.

**Scope**: This page documents standalone helper scripts included in the Noriben distribution. For the core analysis engine, see [Core Analysis Engine](#3). For automated sandbox orchestration, see [Automated Sandbox System](#5). For understanding output formats that these utilities process, see [Analysis Output and Reports](#6).

## Overview

Noriben includes supplementary utilities designed to work with analysis outputs after execution completes. The primary utility is **NoribenRead.py**, which provides search and aggregation capabilities across multiple Noriben report archives.

| Utility | Purpose | Primary Use Case |
|---------|---------|------------------|
| `NoribenRead.py` | Search and query Noriben ZIP archives | Batch analysis, IOC hunting, pattern detection across multiple samples |

These tools are particularly valuable when processing large sets of malware samples, enabling analysts to identify patterns, search for specific indicators, and correlate behaviors across multiple analysis sessions.

Sources: [NoribenRead.py:1-112]()

## NoribenRead.py - Report Search Utility

### Purpose and Functionality

`NoribenRead.py` is a command-line utility that extracts and searches content within `_NoribenReport.zip` archives produced by Noriben analysis sessions. It provides grep-like functionality specifically tailored for Noriben's output format, enabling efficient searching across single archives or entire directories of analysis results.

**Key Capabilities:**
- Extract and search TXT or CSV reports from ZIP archives without manual extraction
- Search individual archives or recursively scan directory trees
- Case-sensitive or case-insensitive pattern matching
- Optional filename display for context or clean output
- Support for searching specific files within archives by name

Sources: [NoribenRead.py:1-112]()

### Architecture and Workflow

#### Search Process Flow

```mermaid
flowchart TD
    START["User Executes NoribenRead.py"] --> ARGS["Parse Command-Line Arguments"]
    ARGS --> MODE{Input Mode?}
    
    MODE -->|"--file"| SINGLE["Process Single Archive"]
    MODE -->|"--dir"| MULTI["Build File List from Directory"]
    
    MULTI --> RECURSIVE{Recursive?}
    RECURSIVE -->|"--recursive"| WALK["os.walk() through subdirectories"]
    RECURSIVE -->|No| TOP["Process only top-level files"]
    
    WALK --> FILELIST["Compiled file list"]
    TOP --> FILELIST
    FILELIST --> LOOP["Iterate over each file"]
    
    SINGLE --> VALIDATE["Validate ZIP filename"]
    LOOP --> VALIDATE
    
    VALIDATE --> CHECK{"Contains '_NoribenReport.zip'?"}
    CHECK -->|No| SKIP["Skip file"]
    CHECK -->|Yes| OPEN["zipfile.ZipFile(archive)"]
    
    OPEN --> ERROR{Valid ZIP?}
    ERROR -->|"BadZipfile"| SKIP
    ERROR -->|Valid| FIND["Find matching file in archive.namelist()"]
    
    FIND --> MATCH{Match found?}
    MATCH -->|No| SKIP
    MATCH -->|Yes| READ["archive.open(filename, 'r')"]
    
    READ --> EXTRACT["txt.readlines()"]
    EXTRACT --> SEARCH["Search each line"]
    
    SEARCH --> PATTERN{Search term provided?}
    PATTERN -->|No| PRINTALL["Print all lines"]
    PATTERN -->|Yes| COMPARE["Line matching logic"]
    
    COMPARE --> CASE{Case sensitivity?}
    CASE -->|"--insensitive"| LOWER["line.lower() comparison"]
    CASE -->|Sensitive| EXACT["Exact string match"]
    
    LOWER --> FOUND{Match?}
    EXACT --> FOUND
    
    FOUND -->|Yes| DISPLAY{Hide filename?}
    FOUND -->|No| NEXT["Next line"]
    
    DISPLAY -->|"--hide"| LINEONLY["Print line only"]
    DISPLAY -->|Show| CONTEXT["Print 'archive_name: line'"]
    
    LINEONLY --> NEXT
    CONTEXT --> NEXT
    PRINTALL --> NEXT
    NEXT --> SEARCH
    
    SKIP --> END["Complete"]
    SEARCH --> END
```

**Process Description:**

1. **Input Selection** - User specifies either a single archive (`--file`) or directory (`--dir`)
2. **File Discovery** - For directory mode, `os.walk()` builds a list of all files, respecting `--recursive` flag
3. **Archive Validation** - Each file is checked for `_NoribenReport.zip` substring [NoribenRead.py:21-22]()
4. **ZIP Processing** - Archives are opened using `zipfile.ZipFile()` with error handling for corrupt files [NoribenRead.py:25-27]()
5. **File Extraction** - Specified log type (`txt`, `csv`, or custom filename) is located in `archive.namelist()` [NoribenRead.py:30-40]()
6. **Line-by-Line Search** - Each line is compared against search pattern if provided [NoribenRead.py:46-65]()
7. **Result Output** - Matching lines are printed with optional archive context

Sources: [NoribenRead.py:10-107]()

#### File Matching Logic

```mermaid
flowchart LR
    LOGARG["--log argument"] --> TYPE{Argument Type?}
    
    TYPE -->|"'txt'"| FINDTXT["Match: startswith('Noriben') AND endswith('txt')"]
    TYPE -->|"'csv'"| FINDCSV["Match: startswith('Noriben') AND endswith('csv')"]
    TYPE -->|"filename"| EXACT["Match: filename == argument"]
    
    FINDTXT --> NAMELIST["Iterate archive.namelist()"]
    FINDCSV --> NAMELIST
    EXACT --> NAMELIST
    
    NAMELIST --> MATCH["Return first match"]
```

The `--log` parameter uses different matching strategies based on input:
- **Extension-based** (`txt`, `csv`): Searches for files starting with `Noriben` and ending with the specified extension [NoribenRead.py:12-13, 32-35]()
- **Exact match** (any other string): Matches the exact filename within the archive [NoribenRead.py:36-40]()

This allows flexibility to extract standard report formats or custom files included in the archive.

Sources: [NoribenRead.py:8-40]()

### Command-Line Interface

#### Arguments Reference

| Argument | Short | Required | Description | Example |
|----------|-------|----------|-------------|---------|
| `--file` | `-f` | No* | Path to single `_NoribenReport.zip` archive | `-f malware123_NoribenReport.zip` |
| `--dir` | `-d` | No* | Directory containing Noriben archives | `-d ./results/` |
| `--recursive` | - | No | Recursively search subdirectories | `--recursive` |
| `--log` | `-l` | **Yes** | Log type to search: `txt`, `csv`, or specific filename | `-l txt` |
| `--search` | `-s` | No | Search pattern to match within logs | `-s "CreateProcess"` |
| `--hide` | - | No | Hide archive filename from output (show only matching lines) | `--hide` |
| `--insensitive` | `-i` | No | Case-insensitive search | `-i` |

\* Either `--file` or `--dir` must be specified [NoribenRead.py:88-90]()

Sources: [NoribenRead.py:76-84]()

#### Usage Patterns

**Pattern 1: Search Single Archive**
```bash
# Search for "CreateProcess" events in text report
python NoribenRead.py --file sample_NoribenReport.zip --log txt --search "CreateProcess"

# Case-insensitive search for registry modifications
python NoribenRead.py -f sample_NoribenReport.zip -l txt -s "regsetvalue" -i
```

**Pattern 2: Batch Search Across Directory**
```bash
# Search all archives in directory for network activity
python NoribenRead.py --dir ./results/ --log txt --search "UDP Send"

# Recursively search for file creation events, hide filenames
python NoribenRead.py -d ./archive/ --recursive -l csv -s "CreateFile" --hide
```

**Pattern 3: Extract Full Reports**
```bash
# Dump entire text report from archive
python NoribenRead.py -f sample_NoribenReport.zip -l txt

# Extract custom file from archive
python NoribenRead.py -f sample_NoribenReport.zip -l "postexec_output.txt"
```

Sources: [NoribenRead.py:75-107]()

### Internal Implementation

#### Core Functions

```mermaid
graph TB
    MAIN["main()"] --> PARSE["argparse.ArgumentParser()"]
    PARSE --> VALIDATE{"--file or --dir?"}
    
    VALIDATE -->|"Neither"| EXIT["print('You're holding it wrong')<br/>sys.exit(1)"]
    VALIDATE -->|"--file"| DIRECT["search_archive(args)<br/>Process single file"]
    VALIDATE -->|"--dir"| BUILD["Build file list"]
    
    BUILD --> GLOB["glob.iglob(args.dir)"]
    GLOB --> WALK["os.walk(result)"]
    WALK --> RECCHECK{args.recursive?}
    RECCHECK -->|No| BREAK["break after first level"]
    RECCHECK -->|Yes| CONTINUE["Continue walking subdirectories"]
    
    BREAK --> FILELIST["files.append(fname)"]
    CONTINUE --> FILELIST
    
    FILELIST --> ITERATE["for file in files"]
    ITERATE --> CALL["search_archive(args)"]
    
    CALL --> SEARCHFUNC["search_archive(args)"]
    SEARCHFUNC --> EXTRACT["Extract archive_name<br/>from file path"]
    EXTRACT --> ZIPOPEN["zipfile.ZipFile(args.file)"]
    ZIPOPEN --> FINDFILE["Locate file in archive"]
    FINDFILE --> READLINES["txt.readlines()"]
    READLINES --> LINELOOP["for line in contents"]
    
    LINELOOP --> SEARCHTERM{args.search?}
    SEARCHTERM -->|No| PRINTLINE["print(line)"]
    SEARCHTERM -->|Yes| MATCHLOGIC["Case-sensitive/insensitive match"]
    
    MATCHLOGIC --> FOUND{Match?}
    FOUND -->|Yes| HIDECHECK{args.hide?}
    FOUND -->|No| NEXTLINE["Continue to next line"]
    
    HIDECHECK -->|Yes| PRINTBARE["print(line)"]
    HIDECHECK -->|No| PRINTCONTEXT["print(archive_name: line)"]
    
    PRINTLINE --> NEXTLINE
    PRINTBARE --> NEXTLINE
    PRINTCONTEXT --> NEXTLINE
    NEXTLINE --> LINELOOP
    
    DIRECT --> DONE["sys.exit(0)"]
    EXIT --> DONE
```

**Function: `search_archive(args)`** [NoribenRead.py:10-72]()

This function performs the core archive search logic:

1. **Archive Name Extraction** - Parses file path to create friendly display name [NoribenRead.py:15-19]()
   - Format: `parent_dir/filename_prefix` (strips `_NoribenReport.zip` suffix)
   - Example: `malware/sample123` from `results/malware/sample123_NoribenReport.zip`

2. **ZIP Validation** - Checks filename contains `_NoribenReport.zip` to avoid processing unrelated files [NoribenRead.py:21-22]()

3. **Archive Opening** - Opens ZIP with exception handling for `BadZipfile` errors [NoribenRead.py:24-27]()

4. **File Location** - Searches `archive.namelist()` for target file [NoribenRead.py:30-43]()
   - If `--log` is `txt` or `csv`: matches files starting with `Noriben` and ending with extension
   - Otherwise: matches exact filename

5. **Content Reading** - Extracts file contents as line list [NoribenRead.py:38-40]()

6. **Search Execution** - Iterates through lines performing pattern matching [NoribenRead.py:46-72]()
   - Unicode handling with error suppression [NoribenRead.py:47-50]()
   - Case-sensitive or insensitive comparison based on `--insensitive` flag [NoribenRead.py:52-65]()
   - Output includes archive context unless `--hide` is specified

**Function: `main()`** [NoribenRead.py:75-107]()

Entry point that orchestrates file discovery and search execution:

1. **Argument Parsing** - Validates required parameters [NoribenRead.py:76-90]()
2. **File Collection** - Builds list based on input mode:
   - Single file: Direct call to `search_archive()`
   - Directory: Uses `glob.iglob()` + `os.walk()` for file discovery [NoribenRead.py:96-102]()
3. **Batch Processing** - Iterates collected files, updating `args.file` for each [NoribenRead.py:104-106]()

Sources: [NoribenRead.py:10-112]()

### Integration with Noriben Workflow

```mermaid
sequenceDiagram
    participant Analyst
    participant NoribenSandbox as NoribenSandbox.py
    participant VM as Guest VM
    participant Noriben as Noriben.py
    participant FS as File System
    participant NoribenRead as NoribenRead.py
    
    Note over Analyst,NoribenRead: Analysis Phase (Multiple Samples)
    
    loop For each malware sample
        Analyst->>NoribenSandbox: Execute with sample
        NoribenSandbox->>VM: Deploy and execute
        VM->>Noriben: Run analysis
        Noriben->>VM: Generate reports
        Noriben->>VM: Create ZIP archive
        VM->>NoribenSandbox: Return _NoribenReport.zip
        NoribenSandbox->>FS: Store in results directory
    end
    
    Note over Analyst,NoribenRead: Post-Analysis Phase (Aggregation)
    
    Analyst->>NoribenRead: python NoribenRead.py --dir results/ --log txt --search "pattern"
    activate NoribenRead
    
    NoribenRead->>FS: os.walk(results/)
    FS-->>NoribenRead: File list
    
    loop For each ZIP archive
        NoribenRead->>NoribenRead: zipfile.ZipFile(archive)
        NoribenRead->>NoribenRead: Extract and search contents
        NoribenRead->>Analyst: Print matching lines with context
    end
    
    deactivate NoribenRead
    
    Note over Analyst: Analyst reviews aggregated results,<br/>identifies patterns across samples
```

**Workflow Context:**

NoribenRead.py operates in the **post-analysis aggregation phase**, after multiple Noriben analysis sessions have completed. It serves as a bridge between individual analysis artifacts and higher-level threat intelligence:

1. **Batch Analysis Storage** - Automated sandbox runs produce multiple `_NoribenReport.zip` files in a results directory
2. **Cross-Sample Analysis** - Analyst uses NoribenRead.py to search for specific indicators across all samples
3. **Pattern Detection** - Common behaviors, IOCs, or techniques are identified through aggregated searches
4. **Report Filtering** - Specific event types or artifacts can be extracted without manually opening each archive

Sources: [NoribenRead.py:1-112]()

### Practical Use Cases

#### Use Case 1: IOC Hunting Across Sample Set

**Scenario**: Security team receives 50 suspicious executables. After analysis, they want to identify which samples attempt to modify registry run keys.

```bash
# Search for registry persistence mechanisms
python NoribenRead.py --dir ./malware_batch/ --recursive \
  --log txt --search "RegSetValue" -i | grep -i "run"

# Example output:
# malware/sample01: RegSetValue,HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Run,Updater
# malware/sample07: RegSetValue,HKCU\Software\Microsoft\Windows\CurrentVersion\Run,svchost
# malware/sample23: RegSetValue,HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\RunOnce,loader
```

#### Use Case 2: Network Communication Analysis

**Scenario**: Analyst needs to extract all network destinations contacted by analyzed samples to update firewall rules.

```bash
# Extract UDP communications, hide archive names for clean list
python NoribenRead.py -d ./results/ -l csv -s "UDP Send" --hide | \
  cut -d',' -f4 | sort -u

# Example output:
# 192.168.1.100:53
# 8.8.8.8:53
# 45.33.32.156:8080
# 185.243.218.27:443
```

#### Use Case 3: File System Activity Correlation

**Scenario**: Identify samples that drop files in temporary directories with executable extensions.

```bash
# Search for CreateFile events in temp directories
python NoribenRead.py --dir ./archives/ -l txt -s "CreateFile" | \
  grep -E "Temp.*\.(exe|dll|bat)" -i

# Example output:
# ransomware/variant_a: CreateFile,C:\Users\Admin\AppData\Local\Temp\setup.exe
# ransomware/variant_b: CreateFile,C:\Windows\Temp\payload.dll
```

#### Use Case 4: Custom Report Extraction

**Scenario**: Extract post-execution script outputs from multiple analysis sessions.

```bash
# Extract custom postexec output file from archives
for archive in results/*_NoribenReport.zip; do
  echo "=== $archive ==="
  python NoribenRead.py -f "$archive" -l "postexec_output.txt"
done
```

Sources: [NoribenRead.py:1-112]()

### Error Handling and Edge Cases

#### Error Conditions

| Condition | Detection | Behavior |
|-----------|-----------|----------|
| **No input specified** | Neither `--file` nor `--dir` provided | Prints `"You're holding it wrong"` and exits [NoribenRead.py:88-90]() |
| **Invalid ZIP file** | `zipfile.BadZipfile` exception | Silently skips file and continues [NoribenRead.py:26-27]() |
| **File not in archive** | Filename not found in `namelist()` | Returns `1` and continues to next archive [NoribenRead.py:41-43]() |
| **Unicode decode error** | Line contains invalid UTF-8 | Suppressed with `pass`, line processing continues [NoribenRead.py:49-50]() |
| **Path parsing error** | `IndexError` when splitting path | Prints error with filename, exits [NoribenRead.py:17-19]() |

#### Design Considerations

**Silent Failures**: The utility employs permissive error handling to enable batch processing:
- Invalid ZIP files don't halt execution [NoribenRead.py:26-27]()
- Missing files within archives are skipped [NoribenRead.py:41-43]()
- Unicode errors in content don't prevent searching remaining lines [NoribenRead.py:49-50]()

This design prioritizes completing searches across large sample sets over strict error reporting, allowing analysts to review partial results even when some archives are corrupted.

**Archive Name Formatting**: The archive name extraction attempts to preserve directory structure context [NoribenRead.py:16]():
```
Input:  results/campaign_x/sample123_NoribenReport.zip
Output: campaign_x/sample123
```

This helps analysts understand sample organization when reviewing aggregated search results.

Sources: [NoribenRead.py:10-72]()

### Limitations and Future Enhancements

**Current Limitations:**

1. **No Structured Output** - Results are printed as plain text; no JSON/CSV export option for programmatic processing
2. **Simple Pattern Matching** - Only supports literal string search; no regex support [NoribenRead.py:51-65]()
3. **Sequential Processing** - Processes archives one at a time; no parallel processing for large datasets
4. **Memory Loading** - Entire file contents loaded into memory via `readlines()` [NoribenRead.py:34, 39]()
5. **Limited File Type Support** - Hardcoded to search `txt` and `csv` extensions [NoribenRead.py:8]()

**Workarounds:**

- **Regex Support**: Pipe output to `grep -E` for regex patterns
- **Structured Data**: Pipe to `jq`, `csvkit`, or custom parsers for further processing
- **Parallel Processing**: Use GNU `parallel` to run multiple NoribenRead.py instances

Sources: [NoribenRead.py:1-112]()

## Summary

NoribenRead.py provides essential post-analysis capabilities for working with Noriben report archives:

- **Efficient Search**: Extracts and searches ZIP archives without manual extraction overhead
- **Batch Analysis**: Recursive directory scanning enables searching across hundreds of analysis sessions
- **Flexible Output**: Configurable filename display and case sensitivity adapt to different analysis workflows
- **Integration-Friendly**: Text-based output pipes cleanly to Unix tools for further processing

This utility complements Noriben's core analysis capabilities by enabling cross-sample analysis, IOC aggregation, and pattern detection across malware campaigns. For detailed information on the report formats that NoribenRead.py processes, see [Report Formats](#6.1). For guidance on interpreting search results, see [Interpreting Results](#6.3).

Sources: [NoribenRead.py:1-112]()

---

