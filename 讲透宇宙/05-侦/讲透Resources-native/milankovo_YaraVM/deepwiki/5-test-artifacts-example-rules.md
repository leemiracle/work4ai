<!-- source: DeepWiki mcp.deepwiki.com · repo milankovo/YaraVM · page 5 Test Artifacts & Example Rules · fetched 2026-11-16 -->

# Test Artifacts & Example Rules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiled_rules/test.yar](compiled_rules/test.yar)
- [compiled_rules/test.yar.bin](compiled_rules/test.yar.bin)

</details>



This section provides an overview of the `compiled_rules/` directory, which contains the essential artifacts used to validate the YaraVM plugin. These files serve as the primary "ground truth" for testing the loader's segment mapping, the processor's disassembly accuracy, and the type library's structure application.

The test suite consists of a human-readable YARA source file and its corresponding compiled binary, which contains the bytecode and data structures analyzed by YaraVM within IDA Pro.

### Artifact Relationship

The relationship between the source rules and the binary artifact is illustrated below. The source defines the logic, while the binary contains the serialized `YR_ARENA` structures and bytecode that `yara_loader.py` and `yara_proc.py` operate upon.

**Diagram: Artifact Compilation and Analysis Flow**
```mermaid
graph LR
    subgraph "Natural Language Space (Source)"
        SR["test.yar"]
    end

    subgraph "Code Entity Space (Binary & Plugin)"
        BIN["test.yar.bin"]
        LOADER["yara_loader.py"]
        PROC["yara_proc.py"]
        TIL["libyara.til"]
    end

    SR -- "yr_compiler_save" --> BIN
    BIN -- "accept_file()" --> LOADER
    LOADER -- "create segments" --> PROC
    TIL -- "apply_type()" --> LOADER
    PROC -- "ev_ana_insn" --> BIN
```
**Sources:** [compiled_rules/test.yar:1-41](), [compiled_rules/test.yar.bin:1-1]()

---

### Source YARA Rules (`test.yar`)

The `test.yar` file defines a variety of YARA rules designed to exercise different parts of the YARA engine and, consequently, the YaraVM processor. It includes:

*   **Simple Conditions:** Rules like `dummy_cond` and `dummy_private` test basic boolean logic and private rule flags [compiled_rules/test.yar:2-12]().
*   **String Matching:** The `string` rule utilizes `ascii` and `wide` modifiers to test how the loader handles string pool offsets [compiled_rules/test.yar:14-21]().
*   **Hexadecimal Patterns:** The `hexstring` rule tests raw byte sequence matching [compiled_rules/test.yar:23-30]().
*   **Complex Regex & Dependencies:** The `regex` rule combines regular expressions with cross-rule dependencies (e.g., `not hexstring or string`), forcing the processor to handle `OP_INIT_RULE` and `OP_MATCH_RULE` opcodes [compiled_rules/test.yar:32-41]().

For a detailed breakdown of the syntax and logic used in these rules, see **[Source YARA Rules (test.yar)](#5.1)**.

**Sources:** [compiled_rules/test.yar:1-41]()

---

### Compiled Binary (`test.yar.bin`)

The `test.yar.bin` file is the compiled output of the source rules. It is a serialized "Arena" format that YaraVM is specifically designed to reverse engineer. 

| Component | Description |
| :--- | :--- |
| **Magic Header** | The file begins with the `YARA` magic signature [compiled_rules/test.yar.bin:1-1](). |
| **Arena Headers** | Contains `YR_ARENA_FILE_HEADER` and `YR_ARENA_FILE_BUFFER` structures that define the layout of the rules, strings, and code [compiled_rules/test.yar.bin:1-1](). |
| **Bytecode** | The `YR_CODE_SECTION` containing the virtual machine instructions for evaluating rule conditions. |
| **Regex Engine** | The `YR_RE_CODE_SECTION` containing specialized bytecode for the YARA regex engine. |

When loaded into IDA Pro, this file serves as the demonstration target. The loader maps these binary blobs into segments such as `YR_RULES_TABLE` and `YR_STRINGS_TABLE`, allowing the processor to provide a structured disassembly of the underlying logic.

For details on the binary layout and how it is consumed by the plugin, see **[Compiled Binary (test.yar.bin)](#5.2)**.

**Sources:** [compiled_rules/test.yar.bin:1-1]()

---

### Integration with YaraVM

The following diagram bridges the physical file components found in `test.yar.bin` to the internal logic of the YaraVM plugin.

**Diagram: Mapping Binary Blobs to Code Entities**
```mermaid
graph TD
    subgraph "test.yar.bin (File)"
        MAGIC["'YARA' Magic"]
        STR_POOL["String Pool ('dummy', 'default')"]
        CODE_BLOB["Bytecode Blobs"]
    end

    subgraph "YaraVM Plugin Logic"
        LDR_ACC["yara_loader.py: accept_file()"]
        LDR_MAP["yara_loader.py: arena_data_type_mapping"]
        PRC_OP["yara_proc.py: OPCODES table"]
    end

    MAGIC --> LDR_ACC
    STR_POOL --> LDR_MAP
    CODE_BLOB --> PRC_OP
```
**Sources:** [compiled_rules/test.yar.bin:1-2](), [compiled_rules/test.yar.bin:2-2]()

---

