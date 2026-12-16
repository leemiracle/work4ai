<!-- source: DeepWiki mcp.deepwiki.com · repo UltraSina/androidReverse · page 4 Editing & Tooling · fetched 2026-11-16 -->

# Editing & Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The **Editing & Tooling** subsystem of `androidReverse` provides an on-device development and modification environment tailored for binary analysis and patching. Rather than exporting files to a desktop workstation, users can edit Java, Smali, assembly, and XML files directly within the application using integrated language servers, text highlighters, and AI-assisted tooling. 

This parent page outlines the core editing components, language server protocol (LSP) integrations, automated formatters, AI protocol servers, and persistent productivity utilities available in the suite.

---

## Architecture Overview

The editing and tooling layer bridges raw file buffers with syntax-aware parsing, real-time diagnostics, and external client connections via the Model Context Protocol.

```mermaid
title Editor and Tooling Subsystem Architecture
graph TD
    User["UserSession"] --> Editor["SoraEditor [README.md:104]"]
    Editor --> TextMate["TextMateGrammarPipeline [README.md:106]"]
    Editor --> SmaliTools["SmaliTools [README.md:75]"]
    Editor --> XmlTools["XmlTools [README.md:88]"]
    SmaliTools --> SmaliLsp["SmaliLspServer [README.md:77]"]
    XmlTools --> XmlLsp["XmlLspServer [README.md:90]"]
    Mcp["McpServer [README.md:13]"] --> Project["ProjectStorage [README.md:15]"]
```
Sources: `[README.md:13-16]`, `[README.md:75-95]`, `[README.md:104-107]`

---

## 4.1 Code Editor (Sora Editor)

The core editing surface is built upon [Sora Editor](https://github.com/Rosemoe/sora-editor) [README.md:155], enhanced with custom TextMate grammar pipelines [README.md:106]. It delivers native-speed syntax highlighting and robust text manipulation for multiple languages within a resource-constrained mobile environment.

Supported syntax highlighting domains include Java, Smali, ARM assembly, C, XML, and raw hexadecimal dumps [README.md:106]. For non-code application assets, a general-purpose plain text editor mode activates automatically [README.md:106].

For details, see [Code Editor (Sora Editor)](#4.1).

Sources: `[README.md:104-107]`, `[README.md:155-157]`

---

## 4.2 Smali Tools & LSP

Smali maintenance is supported by an integrated Language Server Protocol (LSP) implementation, allowing precise code navigation and editing capabilities. Developers can format code, import or delete Smali files, and quickly copy class or method paths [README.md:75-81].

Advanced code comprehension features include jump-to-definition from register operations, the Class Structure Compass for filtering methods and fields in large classes, and the Smart Smali Explainer, which provides plain-language natural language explanations for selected blocks of bytecode [README.md:82-84].

```mermaid
title Natural Language Space to Code Entity Space: Smali & Navigation Utilities
graph TD
    NL_Explainer["SmartSmaliExplainer"] --> CE_Explainer["SmaliExplainerEngine [README.md:84]"]
    NL_Compass["ClassStructureCompass"] --> CE_Compass["ClassMemberFilter [README.md:83]"]
    NL_Navigation["JumpToDefinition"] --> CE_Navigation["RegisterSymbolResolver [README.md:82]"]
    NL_Lsp["SmaliLspIntegration"] --> CE_Lsp["SmaliLspServer [README.md:77]"]
```
Sources: `[README.md:75-86]`

For details, see [Smali Tools & LSP](#4.2).

---

## 4.3 XML Tools & Data Converter

XML assets and manifest configurations benefit from dedicated language server support, automated formatting, and inline file search [README.md:90-92]. Inline data converters allow values within XML files to be transformed without leaving the editor context [README.md:93].

Complementing XML-specific utilities, the global **Data Converter** provides on-the-fly encoding and decoding across multiple formats, including Base64, Hex, URL encoding, Unicode escapes, XOR ciphers, and color hex previews [README.md:117-122].

For details, see [XML Tools & Data Converter](#4.3).

Sources: `[README.md:88-95]`, `[README.md:117-122]`

---

## 4.4 MCP Server Integration

`androidReverse` embeds a Model Context Protocol (MCP) server that exposes project files to external, MCP-compatible AI clients [README.md:13-15]. Connected AI models can read and modify resources, binary Android XML (AXML), manifests, and Smali files directly [README.md:13-15].

To maintain stability and project integrity, application compilation and APK rebuilding remain strictly manual, user-triggered steps outside the autonomous boundary of the MCP server [README.md:15].

For details, see [MCP Server Integration](#4.4).

Sources: `[README.md:13-16]`

---

## 4.5 Productivity Utilities

To manage complex reverse engineering sessions, `androidReverse` incorporates several persistent auxiliary tools:
* **Global Notebook:** Maintains multi-session notes, offset records, and script snippets [README.md:123].
* **Class Bookmarking:** Pins critical classes for rapid retrieval [README.md:125].
* **Deep Memory Search:** Executes simultaneous regular expression searches across Smali files, XML assets, class identifiers, and native binary patterns [README.md:127].

For details, see [Productivity Utilities](#4.5).

Sources: `[README.md:123-128]`

---

