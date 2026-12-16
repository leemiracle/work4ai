<!-- source: DeepWiki mcp.deepwiki.com · repo emproof-com/nyxstone · extra page ELFStreamerWrapper · fetched 2026-11-16 -->

# ELFStreamerWrapper

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ELFStreamerWrapper.cpp](src/ELFStreamerWrapper.cpp)
- [src/ELFStreamerWrapper.h](src/ELFStreamerWrapper.h)

</details>



## Purpose and Scope

The `ELFStreamerWrapper` class is a specialized subclass of LLVM's `llvm::MCELFStreamer` [src/ELFStreamerWrapper.h:32](). It acts as a bridge in Nyxstone's assembly pipeline, ensuring that all assembly passes through LLVM's full object-emission infrastructure. This grants correct relocation and fixup handling across all supported targets (such as RISC-V `%pcrel_hi`/`%pcrel_lo` or standard pseudo-instructions) [src/ELFStreamerWrapper.h:23-25](). 

On top of standard LLVM streamer behavior, `ELFStreamerWrapper` provides two primary responsibilities:
1. **Instruction and Text Capture:** Records the raw bytes and formatted assembly text for each emitted instruction sequentially, allowing final per-instruction bytes to be correctly resolved [src/ELFStreamerWrapper.h:26-28]().
2. **Section Switch Restriction:** Intercepts section changes to reject any target other than `.text`, producing an explicit diagnostic error rather than dropping bytes silently [src/ELFStreamerWrapper.h:29-31]().

Sources: `src/ELFStreamerWrapper.h:23-32`

---

## Class Design and API

`ELFStreamerWrapper` inherits from `llvm::MCELFStreamer` and overrides key virtual methods to enforce constraints and capture intermediate assembly data during emission [src/ELFStreamerWrapper.h:32]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Streamer["Assembler Streamer"] --> NL_Restrict["Section Restriction"]
        NL_Streamer --> NL_Capture["Instruction & Text Extraction"]
    end

    subgraph "CodeEntitySpace"
        CE_Base["llvm::MCELFStreamer"] --> CE_Wrapper["nyxstone::ELFStreamerWrapper"]
        CE_Wrapper --> CE_Change["nyxstone::ELFStreamerWrapper::changeSection"]
        CE_Wrapper --> CE_Emit["nyxstone::ELFStreamerWrapper::emitInstruction"]
        CE_Change --> CE_Reject["nyxstone::ELFStreamerWrapper::reject_non_text_section"]
        CE_Emit --> CE_Printer["llvm::MCInstPrinter::printInst"]
    end

    NL_Streamer -.-> CE_Wrapper
    NL_Restrict -.-> CE_Change
    NL_Capture -.-> CE_Emit
```
*Figure 1: Mapping natural language assembler streamer concepts to `ELFStreamerWrapper` code entities.*

Sources: `src/ELFStreamerWrapper.h:32-74`

---

## Section Restriction and Compatibility

Nyxstone targets flat `.text` emission. Directives like `.data` or explicit `.section` declarations are invalid in this context. `ELFStreamerWrapper` intercepts all section switches via `changeSection()` and delegates to `reject_non_text_section()` [src/ELFStreamerWrapper.h:47-69]().

```cpp
// Example of how section changes are intercepted
void changeSection(llvm::MCSection* section, const llvm::MCExpr* subsection) override {
    reject_non_text_section(section);
    llvm::MCELFStreamer::changeSection(section, subsection);
}
```

Because LLVM 19 changed the signature of `changeSection()` (modifying the subsection parameter from `const llvm::MCExpr*` to `uint32_t`), conditional compilation guards are utilized to maintain compatibility across LLVM versions [src/ELFStreamerWrapper.h:47-60]().

Sources: `src/ELFStreamerWrapper.h:47-70`

---

## Instruction Emission and Data Flow (`emitInstruction`)

When `emitInstruction()` is invoked by the parser, the wrapper performs a series of steps to extract the emitted instruction's binary representation and formatted text [src/ELFStreamerWrapper.cpp:18-85]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Emit MCInst"] --> B["Locate .text Section"]
        B --> C["Inspect Fragments"]
        C --> D["Extract Bytes & Print Text"]
    end

    subgraph "CodeEntitySpace"
        E["llvm::MCInst"] --> F["nyxstone::ELFStreamerWrapper::emitInstruction"]
        F --> G["getAssembler()"]
        G --> H["llvm::MCFragment"]
        H --> I["llvm::MCDataFragment / llvm::MCRelaxableFragment"]
        I --> J["llvm::MCInstPrinter::printInst"]
        J --> K["m_instructions->push_back"]
    end

    A -.-> E
    B -.-> G
    C -.-> H
    D -.-> J
```
*Figure 2: Data flow during `emitInstruction` execution.*

### Detailed Execution Steps:
1. **Delegation:** Calls the base `llvm::MCELFStreamer::emitInstruction(inst, sti)` method [src/ELFStreamerWrapper.cpp:18-20]().
2. **Section Resolution:** Scans the assembler instance to locate the active `.text` section. If missing, logs an error to `m_extended_error` [src/ELFStreamerWrapper.cpp:26-37]().
3. **Fragment Analysis:** Iterates through the fragments of the `.text` section, specifically checking for `llvm::MCFragment::FT_Data` and `llvm::MCFragment::FT_Relaxable` fragment kinds [src/ELFStreamerWrapper.cpp:45-57]().
4. **Byte Slicing:** Computes the length of the newly added instruction by tracking accumulated sizes, slicing the raw bytes from the fragment contents [src/ELFStreamerWrapper.cpp:58-75]().
5. **Assembly Formatting:** Uses the provided `llvm::MCInstPrinter` to format the instruction back into human-readable assembly text, normalizes whitespace, and records the resulting `Nyxstone::Instruction` object into `m_instructions` [src/ELFStreamerWrapper.cpp:77-84]().

Sources: `src/ELFStreamerWrapper.cpp:18-85`, `src/ELFStreamerWrapper.h:32-74`

---

