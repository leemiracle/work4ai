<!-- source: DeepWiki mcp.deepwiki.com · repo CheckPointSW/Karta · page 6 Disassembler Abstraction Layer · fetched 2026-11-16 -->

# Disassembler Abstraction Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/disassembler.md](docs/disassembler.md)
- [docs/file_layer.md](docs/file_layer.md)
- [src/disassembler/IDA/ida_analysis_api.py](src/disassembler/IDA/ida_analysis_api.py)
- [src/disassembler/IDA/ida_api.py](src/disassembler/IDA/ida_api.py)
- [src/disassembler/__init__.py](src/disassembler/__init__.py)
- [src/disassembler/disas_api.py](src/disassembler/disas_api.py)

</details>



The purpose of the Disassembler Abstraction Layer is to decouple Karta's matching engine and feature extractors from any specific reverse engineering tool or disassembler. By utilizing a unified interface defined in `src/disassembler/disas_api.py` [src/disassembler/disas_api.py:7-15](), Karta can interact with binary databases, extract functions, resolve strings, and record canonical representations consistently regardless of the underlying backend [docs/disassembler.md:7-16](). 

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["AbstractDisassemblerAPI"]
        B["IDAProBackend"]
        C["CanonicalRepresentationEngine"]
    end
    subgraph "CodeEntitySpace"
        D["DisasAPI src/disassembler/disas_api.py"]
        E["AnalyzerIDA src/disassembler/IDA/ida_analysis_api.py"]
        F["IdaLogHandler src/disassembler/IDA/ida_api.py"]
    end
    A --> D
    B --> F
    C --> E
```
Sources: `src/disassembler/disas_api.py`, `src/disassembler/IDA/ida_analysis_api.py`, `src/disassembler/IDA/ida_api.py`, `docs/disassembler.md`

## Architecture Overview

The abstraction layer is partitioned into four primary functional components, which any supported disassembler backend must implement or adapt [docs/disassembler.md:11-15]():

1. **Basic API**: Provides fundamental operations such as listing functions, retrieving segments, querying string definitions, and resolving symbol exports [src/disassembler/disas_api.py:32-104]().
2. **Command-Line (Cmd) API**: Exposes execution routines allowing Karta scripts to be invoked headlessly or via command-line arguments.
3. **Verifier API**: Serves as a detection mechanism for the disassembler factory to determine the active environment at runtime.
4. **Analysis API**: Implements core logic for parsing instructions, basic blocks, and constructing Karta's canonical function representations via tools like `sark` [src/disassembler/IDA/ida_analysis_api.py:6-16]() [docs/disassembler.md:15-17]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        G["FactoryHandlerSelection"]
        H["DisassemblerVerification"]
    end
    subgraph "CodeEntitySpace"
        I["DisasAPI src/disassembler/disas_api.py"]
        J["AnalyzerIDA src/disassembler/IDA/ida_analysis_api.py"]
    end
    I --> J
    G --> I
    H --> I
```
Sources: `src/disassembler/disas_api.py`, `src/disassembler/IDA/ida_analysis_api.py`, `docs/disassembler.md`

---

## 6.1 IDA Backend

The IDA backend is Karta's primary reference implementation, leveraging `sark` and native IDA Pro SDK modules (`idautils`, `idaapi`, `idc`) [src/disassembler/IDA/ida_api.py:1-10](). It defines concrete realizations of the abstract disassembler interface, custom logging handlers like `IdaLogHandler` [src/disassembler/IDA/ida_api.py:16-26](), and interactive graphical components including `ConfigForm` and `ChooseForm` [src/disassembler/IDA/ida_api.py:47-120]().

For details, see [IDA Backend](#6.1).

Sources: `src/disassembler/IDA/ida_api.py`, `src/disassembler/IDA/ida_analysis_api.py`

---

## 6.2 Disassembler Factory & Verification

The factory pattern manages disassembler instantiation and dynamic handler selection. Through verification routines, Karta checks the execution runtime and routes requests to the appropriate backend implementation (such as IDA) [docs/disassembler.md:11-14](). Adding a new disassembler requires implementing a subclass of `DisasAPI` [src/disassembler/disas_api.py:7-15]() along with corresponding verification logic.

For details, see [Disassembler Factory & Verification](#6.2).

Sources: `src/disassembler/disas_api.py`, `src/disassembler/__init__.py`, `docs/disassembler.md`

---

