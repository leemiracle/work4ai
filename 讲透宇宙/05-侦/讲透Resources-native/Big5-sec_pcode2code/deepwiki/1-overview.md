<!-- source: DeepWiki mcp.deepwiki.com · repo Big5-sec/pcode2code · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [pcode2code/pcode2code.py](pcode2code/pcode2code.py)

</details>



`pcode2code` is a VBA p-code decompiler designed to translate raw bytecode disassembly into readable VBA source code [pcode2code/pcode2code.py:7-10](). Built on top of Dr. Vesselin Bontchev's `pcodedmp`, the tool serves as a post-processor that parses bytecode stack operations and reconstructs original control flows and expressions [pcode2code/pcode2code.py:7-10](), enabling analysts to inspect VBA-stomped Office documents [README.md:3-6]().

The core architecture relies on stack simulation (`Stack`) and opcode translation mapping (`Operations`) to convert raw tokens into structured VBA syntax [pcode2code/pcode2code.py:39-78](). 

Title: "pcode2code Architecture Overview"
```mermaid
graph TD
    Input["InputOfficeDocOrDump"] --> Parser["pcode2code.process()"]
    Parser --> PCodeDmp["pcodedmp.disassemble"]
    PCodeDmp --> StackModel["pcode2code.Stack"]
    StackModel --> OpTranslator["pcode2code.Operations"]
    OpTranslator --> OutputVBA["ReadableVBACode"]
```
Sources: `pcode2code/pcode2code.py:7-78`, `README.md:3-6`

---

## 1.1. Getting Started and Usage

The library can be installed directly from PyPI or via local source setup (`pip install .`) [README.md:86-99](). It supports Python 2.6+ and Python 3.x [README.md:88](). From the command line, users can process stomped OLE2 documents or existing `pcodedmp` dumps using flags like `-p`, `-n`, `-o`, `-d`, and `-v` [README.md:102-117](). Programmatically, the `process()` function provides an API entrypoint for integration into automated analysis pipelines [README.md:126-135]().

For details, see [Getting Started and Usage](#1.1).

Sources: `README.md:86-135`

---

## 1.2. Background: VBA Stomping and p-code

Office documents (OLE2 / OpenXML containers) store VBA macros inside the `vbaProject.bin` stream. In a VBA stomping attack (popularized by tools like EvilClippy), the source code representation is stripped or corrupted while leaving the compiled p-code bytecode intact. When opened, Office executes the bytecode directly without requiring source compilation. Tools like `pcodedmp` extract this bytecode into an intermediate text representation, which `pcode2code` then parses and reconstructs [README.md:3-6]().

For details, see [Background: VBA Stomping and p-code](#1.2).

Sources: `README.md:3-6`

---

