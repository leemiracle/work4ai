<!-- source: DeepWiki mcp.deepwiki.com · repo java-decompiler/jd-core · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [build.gradle](build.gradle)
- [src/main/java/org/jd/core/v1/api/Decompiler.java](src/main/java/org/jd/core/v1/api/Decompiler.java)
- [src/website/img/btn_donate_euro.gif](src/website/img/btn_donate_euro.gif)
- [src/website/img/btn_donate_usd.gif](src/website/img/btn_donate_usd.gif)

</details>



JD-Core is a standalone Java library that implements a robust Java decompiler written entirely in Java [README.md:1-3](). It supports class files ranging from Java 1.1.8 up to Java 12.0, featuring comprehensive handling of modern language constructs such as lambda expressions, method references, and default methods [README.md:13-15](). JD-Core serves as the core decompilation engine for projects like JD-GUI [README.md:16]().

Sources: `[README.md:1-16]()`

## Decompilation Pipeline Architecture

The decompilation lifecycle revolves around three primary interface contracts: `Loader` (to retrieve raw `.class` binary data by internal name), `Decompiler` (orchestrating the translation), and `Printer` (receiving structured tokens to construct the final source string) [README.md:28-35](), [src/main/java/org/jd/core/v1/api/Decompiler.java:15-19]().

```mermaid
graph TD
    User["User Application"] -->|Calls decompiler.decompile| DecompilerImpl["ClassFileToJavaSourceDecompiler"]
    DecompilerImpl -->|Requests .class bytes| LoaderInterface["org.jd.core.v1.api.loader.Loader"]
    LoaderInterface -->|Returns byte[]| DecompilerImpl
    DecompilerImpl -->|Emits tokens & formatting| PrinterInterface["org.jd.core.v1.api.printer.Printer"]
    PrinterInterface -->|Generates source output| User
```
*Figure 1: High-level API integration contract bridging consumer applications with `Decompiler`, `Loader`, and `Printer`.*

Sources: `[README.md:28-111](), [src/main/java/org/jd/core/v1/api/Decompiler.java:15-19]()`

## Pipeline Stages At-A-Glance

Internally, JD-Core transforms raw binary data into an abstract syntax tree (AST) and serializes it back into formatted text through a series of specialized transformation steps.

```mermaid
graph LR
    Bytes["ClassFile Binaries"] -->|Deserialization| CF["ClassFile Model"]
    CF -->|CFG Construction & Reduction| AST["Java Syntax AST"]
    AST -->|Syntax Update Passes| ASTUpdated["Refined AST"]
    ASTUpdated -->|Fragment & Tokenization| Tokens["Token Stream"]
    Tokens -->|Printer Output| Source["Java Source Code"]
```
*Figure 2: Internal translation flow from bytecode to source text.*

Sources: `[README.md:28-111]()`

## Child Pages

For detailed technical documentation on specific subsystems, consult the following parent-child sections:

- **[Getting Started and Build](#1.1)** — Covers the Gradle build script configuration [build.gradle:1-108](), external test dependencies, publication tasks for JCenter/Maven [build.gradle:56-101](), licensing [README.md:113-114](), and library consumption examples [README.md:26-111]().
- **[Public API: Loader, Printer, Decompiler](#1.2)** — Details the core integration contracts, including `Decompiler` [src/main/java/org/jd/core/v1/api/Decompiler.java:15-19](), `Loader`, and `Printer` interfaces [README.md:28-102]().
- **[Message Pipeline Architecture](#1.3)** — Explains how message headers and bodies flow through chained processors from raw bytes down to syntax tokens.

Sources: `[README.md:26-114](), [build.gradle:1-108](), [src/main/java/org/jd/core/v1/api/Decompiler.java:15-19]()`

---

