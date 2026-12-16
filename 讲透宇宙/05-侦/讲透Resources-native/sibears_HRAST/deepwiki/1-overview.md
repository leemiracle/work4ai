<!-- source: DeepWiki mcp.deepwiki.com · repo sibears/HRAST · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HRAST.py](HRAST.py)
- [README.md](README.md)

</details>



HRAST is an IDA Pro Hex-Rays decompiler extension that provides a composable AST (Abstract Syntax Tree) pattern matcher and rewriter for the Hex-Rays `ctree` [README.md:1-6](). It allows reverse engineers to define declarative patterns matching specific expression or instruction structures in decompiled pseudocode and automatically transform them during the decompiler maturity pipeline [HRAST.py:80-97]().

The core architecture hooks into Hex-Rays maturity events, traverses the function's `ctree`, evaluates defined patterns against expressions and instructions, and applies custom replacement routines [HRAST.py:80-97]().

```mermaid
graph TD
    A["IDA Pro Hex-Rays Engine"] -->|"hxe_maturity CMAT_FINAL"| B["HRAST.py:hexrays_events_callback_m"]
    B -->|"Initialize"| C["traverse.py:FuncProcessor"]
    C -->|"Traverse ctree"| D["Matcher.py:Matcher"]
    D -->|"Evaluate Patterns"| E["ready_patterns.py:PATTERNS"]
    E -->|"Mutate AST"| F["Decompiler Pseudocode View"]
```
*Sources: [HRAST.py:80-97](), [README.md:1-26]()*

## 1.1 Getting Started

HRAST runs as an IDAPython script inside IDA Pro (version 7.1+) [README.md:16-19](). Installation involves loading `HRAST.py` into the IDA environment, which installs a Hex-Rays decompiler event callback [HRAST.py:100-105](). Users define custom transformation rules in `ready_patterns.py` using the `PATTERNS` list and apply them dynamically using the interactive `reLOAD()` function [README.md:18-24]().

For details on installation workflows, module loading (`reLOAD()`, `unLOAD()`), debugging toggles (`deBUG()`), and cleaning up callbacks (`hr_remove()`), see [Getting Started](#1.1).

*Sources: [HRAST.py:60-105](), [README.md:16-26]()*

## 1.2 End-to-End Example Walkthrough

The repository includes several built-in pattern examples demonstrating AST transformations, such as replacing inlined `strlen` calls on global variables, renaming global variables based on assignment patterns, automatic structure field renaming, and C++ stream `operator<<` rewrites [README.md:7-11,36-43](). 

```mermaid
graph LR
    A["ready_patterns.py:PATTERNS"] -->|"Match Rule"| B["Before ctree State"]
    B -->|"Apply Replacer"| C["After ctree State"]
    C -->|"Rendered in pics/"| D["Pseudocode Output"]
```
*Sources: [README.md:7-43]()*

For visual before-and-after screenshots, pattern definitions, and a detailed walkthrough of how expression trees are manipulated, see [End-to-End Example Walkthrough](#1.2).

*Sources: [README.md:7-43]()*

---

