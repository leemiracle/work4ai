<!-- source: DeepWiki mcp.deepwiki.com · repo rednaga/APKiD · page 3 YARA Rules System · fetched 2026-11-16 -->

# YARA Rules System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apkid/rules.py](apkid/rules.py)
- [apkid/rules/apk/common.yara](apkid/rules/apk/common.yara)
- [apkid/rules/dex/common.yara](apkid/rules/dex/common.yara)
- [prep-release.py](prep-release.py)

</details>



## Purpose and Scope

This document details the YARA Rules System that forms the core detection engine of APKiD. The system uses YARA, a pattern matching tool, to identify characteristics in Android applications including packers, protectors, obfuscators, compilers, and other features. This page explains how the rules are organized, structured, and managed within the codebase.

For information about specific rule types, see the dedicated pages for [APK Rules](#3.1), [DEX Rules](#3.2), [ELF Rules](#3.3), and [Other Rules](#3.4). For details on how the scanner applies these rules, see [Scanner Implementation](#4).

## Rule Organization

### Directory Structure

The YARA rules in APKiD are organized hierarchically by file type in the `apkid/rules/` directory:

```
apkid/rules/
├── apk/         # Rules for APK files
├── dex/         # Rules for DEX files
├── elf/         # Rules for ELF libraries
├── dll/         # Rules for DLL files
└── resources/   # Rules for resource files
```

### Rule Organization Diagram

The following diagram illustrates how rules are organized by file type and detection category:

```mermaid
graph TD
    RulesSystem["YARA Rules System\n(apkid/rules/)"] --> FileTypes["File Type Rules"]
    FileTypes --> APK["APK Rules\n(apkid/rules/apk/)"]
    FileTypes --> DEX["DEX Rules\n(apkid/rules/dex/)"]
    FileTypes --> ELF["ELF Rules\n(apkid/rules/elf/)"]
    FileTypes --> DLL["DLL Rules\n(apkid/rules/dll/)"]
    FileTypes --> RES["Resource Rules\n(apkid/rules/resources/)"]
    
    APK --> APK_Packers["Packers\n(packer tag)"]
    APK --> APK_Protectors["Protectors\n(protector tag)"]
    APK --> APK_Obfuscators["Obfuscators\n(obfuscator tag)"]
    
    DEX --> DEX_Packers["Packers\n(packer tag)"]
    DEX --> DEX_Protectors["Protectors\n(protector tag)"]
    DEX --> DEX_Obfuscators["Obfuscators\n(obfuscator tag)"]
    DEX --> DEX_Compilers["Compilers\n(compiler tag)"]
    DEX --> DEX_AntiVM["Anti-VM\n(anti_vm tag)"]
    DEX --> DEX_Abnormal["Abnormal\n(abnormal tag)"]
    
    ELF --> ELF_Packers["Packers\n(packer tag)"]
    ELF --> ELF_Protectors["Protectors\n(protector tag)"]
    ELF --> ELF_Obfuscators["Obfuscators\n(obfuscator tag)"]
    ELF --> ELF_AntiVM["Anti-VM\n(anti_vm tag)"]
```

Sources: [apkid/rules/apk/common.yara:28-68](), [apkid/rules/dex/common.yara:30-60]()

## Rule Structure

### Basic YARA Rule Format

Each YARA rule follows this general structure:

```
rule rule_name : tag1 tag2
{
  meta:
    description = "Description of what the rule detects"
    // Optional additional metadata

  strings:
    $string1 = "Text pattern"
    $string2 = { Hex pattern }

  condition:
    Logic that determines when the rule matches
}
```

### File Type Identification Rules

Each file type directory contains a `common.yara` file that defines basic identification rules. For example:

**APK Identification**:
```
rule is_apk : file_type
{
  meta:
    description = "APK"

  strings:
    $zip_head = "PK"
    $manifest = "AndroidManifest.xml"

  condition:
    $zip_head at 0 and $manifest and #manifest >= 2
}
```

**DEX Identification**:
```
rule is_dex : file_type
{
  meta:
    description = "DEX"

  strings:
    $dex = { 64 65 78 0A 30 33 ?? 00 }
    $odex = { 64 65 79 0A 30 33 ?? 00 }

  condition:
    $dex at 0 or
    $odex at 0
}
```

Sources: [apkid/rules/apk/common.yara:28-39](), [apkid/rules/dex/common.yara:30-42]()

## Rule Tags

APKiD uses tags to categorize rules, which helps organize scanning results. The following table lists common tags:

| Tag           | Description                                          |
|---------------|------------------------------------------------------|
| `file_type`   | Identifies the type of file                          |
| `packer`      | Identifies application packing technology            |
| `protector`   | Identifies application protection technology         |
| `obfuscator`  | Identifies code obfuscation techniques               |
| `compiler`    | Identifies compilation tools (primarily for DEX)     |
| `anti_vm`     | Identifies anti-virtual machine techniques           |
| `abnormal`    | Identifies abnormal file characteristics             |
| `internal`    | Used for internal rules, not reported in results     |
| `yara_issue`  | Identifies issues with YARA processing               |

During rule compilation, the system counts and displays tags, providing insights into the distribution of rule types.

Sources: [prep-release.py:54-67]()

## Rules Manager

The `RulesManager` class in `apkid/rules.py` is responsible for loading, compiling, and saving YARA rules.

### RulesManager Operations

```mermaid
graph TD
    RulesManager["RulesManager Class\n(apkid/rules.py)"] --> Load["load()\n(line 45-47)"]
    RulesManager --> Compile["compile()\n(line 59-62)"]
    RulesManager --> Save["save()\n(line 64-67)"]
    RulesManager --> Hash["hash property\n(line 69-77)"]
    
    Compile --> CollectFiles["_collect_yara_files()\n(line 49-57)"]
    CollectFiles --> CompileRules["yara.compile(filepaths=yara_files)"]
    
    Load --> LoadRules["yara.load(self.rules_path)"]
    
    Save --> SaveRules["rules.save(self.rules_path)"]
    Save --> CountRules["Count rules by identifier"]
    
    Hash --> CalculateHash["Calculate SHA-256 of rule files"]
```

Sources: [apkid/rules.py:35-77]()

### Key Methods and Properties

| Method/Property | Description                                                                 |
|-----------------|-----------------------------------------------------------------------------|
| `__init__()`    | Initializes the manager, setting the rules directory and path              |
| `load()`        | Loads compiled rules from the `rules.yarc` file                            |
| `compile()`     | Collects and compiles all YARA rule files into a single rule set           |
| `save()`        | Saves compiled rules to the `rules.yarc` file and returns the rule count    |
| `hash`          | Calculates a SHA-256 hash of all rule files to track changes               |

## Rule Compilation Process

The rule compilation process is handled by the `prep-release.py` script, which prepares rules for distribution.

```mermaid
flowchart TD
    Start["prep-release.py\nmain function (line 46-76)"] --> CreateManager["Create RulesManager\n(line 48)"]
    CreateManager --> CompileRules["Compile Rules\n(line 49)"]
    CompileRules --> SaveRules["Save Rules\n(line 50)"]
    SaveRules --> CalculateHash["Calculate Rules Hash\n(line 52)"]
    CalculateHash --> CollectStats["Collect Tag Statistics\n(line 54-59)"]
    CollectStats --> DisplayStats["Display Tag Counts\n(line 61-67)"]
```

Sources: [prep-release.py:46-76]()

The compilation process follows these steps:

1. Create a `RulesManager` instance
2. Compile all YARA rules using `compile()`
3. Save the compiled rules using `save()`
4. Calculate and display a hash of the rules
5. Collect statistics on rule tags
6. Display tag counts

Sample output from the compilation process:

```
[*] Compiling Yara files
[*] Saved 321 rules to apkid/rules/rules.yarc
[*] Rules hash: a1b2c3d4e5f6...
[*] Rule tag counts:
 |-> abnormal: 15
 |-> anti_vm: 8
 |-> compiler: 42
 |-> file_type: 5
 |-> internal: 19
 |-> obfuscator: 87
 |-> packer: 103
 |-> protector: 38
 |-> yara_issue: 4
[*] Finished preparing APKiD for release.
```

## Rule Application During Scanning

During the scanning process, APKiD applies YARA rules based on the file type.

```mermaid
flowchart TD
    Start["Scanner.scan()"] --> FileType{"Identify File Type"}
    FileType -->|"is_apk (common.yara)"| ExtractContents["Extract APK Contents"]
    FileType -->|"is_dex (common.yara)"| ApplyDEXRules["Apply DEX Rules"]
    FileType -->|"is_elf (common.yara)"| ApplyELFRules["Apply ELF Rules"]
    FileType -->|"is_dll (common.yara)"| ApplyDLLRules["Apply DLL Rules"]
    FileType -->|"Other"| ApplyOtherRules["Apply Other Rules"]
    
    ExtractContents --> ScanContents["Scan Each Extracted File"]
    ScanContents --> FileType
    
    ApplyDEXRules --> CollectMatches["Collect Rule Matches\n(rule.meta.description)"]
    ApplyELFRules --> CollectMatches
    ApplyDLLRules --> CollectMatches
    ApplyOtherRules --> CollectMatches
    
    CollectMatches --> FormatResults["Format Results\n(OutputFormatter)"]
```

Sources: [apkid/rules/apk/common.yara:28-68](), [apkid/rules/dex/common.yara:30-60]()

The scanning process follows these general steps:

1. Identify the file type using `file_type` rules
2. For APK files, extract contents and scan each file recursively
3. Apply appropriate rules based on the file type
4. Collect rule matches, using the rule's description for reporting
5. Format and output the results

## Rule Types Reference

APKiD includes various types of rules for different file formats, each documented in detail in its respective wiki page:

| Rule Type    | Description                                                                                | Wiki Page         |
|--------------|--------------------------------------------------------------------------------------------|-------------------|
| APK Rules    | Rules for APK files, detecting packers, protectors, and obfuscators                        | [APK Rules](#3.1) |
| DEX Rules    | Rules for DEX files, detecting packers, protectors, obfuscators, compilers, and abnormalities | [DEX Rules](#3.2) |
| ELF Rules    | Rules for ELF libraries, detecting packers, protectors, obfuscators, and anti-VM techniques | [ELF Rules](#3.3) |
| Other Rules  | Rules for DLL and resource files                                                           | [Other Rules](#3.4) |

Sources: [apkid/rules/apk](), [apkid/rules/dex](), [apkid/rules/elf](), [apkid/rules/dll](), [apkid/rules/resources]()

---

