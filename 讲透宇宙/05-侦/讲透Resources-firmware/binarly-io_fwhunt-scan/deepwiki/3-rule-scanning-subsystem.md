<!-- source: DeepWiki mcp.deepwiki.com · repo binarly-io/fwhunt-scan · page 3 Rule Scanning Subsystem · fetched 2026-11-16 -->

# Rule Scanning Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fwhunt_scan/uefi_scanner.py](fwhunt_scan/uefi_scanner.py)

</details>



## Purpose and Scope

The Rule Scanning Subsystem is responsible for evaluating UEFI firmware against declarative security rules known as FwHunt rules. It bridges raw or analyzed firmware binaries (`UefiAnalyzer`) with structured threat signatures, enabling pattern matching across strings, wide strings, hex signatures, NVRAM variables, protocols, and disassembled code patterns. 

This is a parent page providing a high-level architectural overview of the rule model and scanning engine. For granular technical details, see the child pages:
- [FwHunt Rule Format (UefiRule, Variants)](#3.1)
- [UefiScanner Matching Engine](#3.2)

---

## High-Level Architecture

The scanning workflow starts with parsing YAML-based FwHunt rules into Python objects (`UefiRuleVariant`, `CodePattern`), which are then evaluated by `UefiScanner` against a pre-analyzed firmware instance (`UefiAnalyzer`).

```mermaid
title "Rule Scanning Subsystem Architecture"
subgraph "Natural Language Space"
  direction TB
  YAMLRule[""YAML Rule Definition""]
  RuleMeta[""Metadata & Targets""]
end

subgraph "Code Entity Space"
  direction TB
  UefiScanner[""UefiScanner (uefi_scanner.py)""]
  UefiRuleVariant[""UefiRuleVariant (uefi_scanner.py)""]
  CodePattern[""CodePattern (uefi_scanner.py)""]
  UefiAnalyzer[""UefiAnalyzer (uefi_analyzer.py)""]
end

YAMLRule --> UefiRuleVariant
RuleMeta --> UefiRuleVariant
UefiRuleVariant --> CodePattern
UefiScanner --> UefiRuleVariant
UefiScanner --> UefiAnalyzer
```

Sources: [fwhunt_scan/uefi_scanner.py:26-193]()

---

## 3.1. FwHunt Rule Format (UefiRule, Variants)

FwHunt rules are authored in YAML and define metadata, target firmware characteristics, volume GUIDs, and specific indicators of compromise (IoCs). The rule parser converts these definitions into `UefiRuleVariant` and `CodePattern` instances [fwhunt_scan/uefi_scanner.py:26-87] for programmatic evaluation.

For a detailed breakdown of rule metadata fields, targeting conditions, volume GUID filters, rule variants, and `CodePattern` structure, see [FwHunt Rule Format (UefiRule, Variants)](#3.1).

Sources: [fwhunt_scan/uefi_scanner.py:26-87]()

---

## 3.2. UefiScanner Matching Engine

The `UefiScanner` engine processes validation logic, evaluates match operators (`and`, `or`, `not-any`, `not-all`), and executes specific scanners for plain strings, wide (UTF-16) strings, hex byte sequences, and disassembler-based code patterns with function boundary constraints.

For a detailed analysis of the matching algorithms, validation routines, string/hex scanners, and the resulting match data structures, see [UefiScanner Matching Engine](#3.2).

Sources: [fwhunt_scan/uefi_scanner.py:1-25]()

---

