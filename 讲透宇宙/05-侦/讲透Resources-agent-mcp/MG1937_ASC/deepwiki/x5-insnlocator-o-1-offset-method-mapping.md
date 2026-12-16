<!-- source: DeepWiki mcp.deepwiki.com · repo MG1937/ASC · extra page InsnLocator: O(1) Offset→Method Mapping · fetched 2026-11-16 -->

# InsnLocator: O(1) Offset→Method Mapping

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/asc_core/findrefs/locator/insn_locator.py](src/asc_core/findrefs/locator/insn_locator.py)

</details>



## Purpose and Scope

The `InsnLocator` class is responsible for mapping bytecode instruction offsets directly to Dalvik method indices (`midx`) in $O(1)$ constant time. Operating within the Droid ASC core reference-finding subsystem (`src/asc_core/findrefs/locator/insn_locator.py`), it processes DEX code items by aligning instructions into 16-byte memory buckets. It explicitly handles R8 compiler deduplication (where multiple methods share identical instruction bodies) and utilizes a compiled regular expression (`INSN_VERIFY`) for opcode boundary validation.

Sources: `src/asc_core/findrefs/locator/insn_locator.py:1-45`

---

## 1. Data Structures and 16-Byte Bucketing

To achieve $O(1)$ lookup performance without linear scanning, `InsnLocator` avoids standard array searches by dividing the code section into fixed-size 16-byte buckets (`src/asc_core/findrefs/locator/insn_locator.py:34-36`). 

Every Dalvik code item begins with a 16-byte header (`register_size`, `ins_size`, `outs_size`, `tries_size`, `debug_info_off`, `insns_size`), followed immediately by the instruction stream (`ushort` array) starting at `codeitem offset + 16` (`src/asc_core/findrefs/locator/insn_locator.py:15-24`). By right-shifting the instruction offset by 4 bits (`insn_off >> 4`), `InsnLocator` derives a bucket key (`src/asc_core/findrefs/locator/insn_locator.py:23`, `67`). Methods spanning multiple buckets fill all intersecting buckets from start to end (`src/asc_core/findrefs/locator/insn_locator.py:25-26`, `81-82`).

```mermaid
graph TD
    subgraph "Natural_Language_Space"
      A["CodeItem_Header"] -->| "16_Bytes" | B["Instruction_Stream"]
      B -->| "Right_Shift_16" | C["Bucket_Index"]
      C -->| "O_1_Access" | D["Method_Index"]
    end
    subgraph "Code_Entity_Space"
      E["InsnLocator"] -->| "_encoded_method_parse" | F["insn_maps"]
      F -->| "Bucket_Key" | G["method_bounds"]
    end
    A -.-> E
    C -.-> F
    D -.-> G
```
*Figure 1: Mapping natural offset concepts to `InsnLocator` data structures.*

Sources: `src/asc_core/findrefs/locator/insn_locator.py:15-37`, `src/asc_core/findrefs/locator/insn_locator.py:67-82`

---

## 2. Parsing Pipeline and R8 Deduplication

DEX files optimized through R8 frequently exhibit instruction deduplication, where distinct methods point to identical bytecode sequences to reduce binary size. `InsnLocator` manages this via `_encoded_method_parse()`, which checks if a bucket already points to an existing method index (`src/asc_core/findrefs/locator/insn_locator.py:59-80`).

```mermaid
graph TD
    subgraph "Parsing_Pipeline"
      H["parse"] --> I["_build_map_bymap"]
      I --> J["_class_data_parse"]
      J --> K["_encoded_method_parse"]
      K -->| "Extract_insn_off_and_size" | L["Compute_Buckets"]
      L -->| "Check_Existing_Mapping" | M{"Deduplicated?"}
      M -->| "Yes" | N["Append_to_List"]
      M -->| "No" | O["Store_Single_midx"]
    end
```
*Figure 2: Control flow of the method parsing and bucket allocation routine.*

When `parse()` is invoked (`src/asc_core/findrefs/locator/insn_locator.py:151-161`), it attempts a fast parse using the DEX map list (`0x2000`) via `_build_map_bymap()` (`src/asc_core/findrefs/locator/insn_locator.py:116-138`), falling back to class definitions via `_build_map_bydef()` if necessary (`src/asc_core/findrefs/locator/insn_locator.py:139-150`). Class data items are parsed by `_class_data_parse()`, reading ULEB128-encoded fields and methods (`src/asc_core/findrefs/locator/insn_locator.py:88-114`).

Sources: `src/asc_core/findrefs/locator/insn_locator.py:59-161`

---

## 3. Instruction Verification (`INSN_VERIFY`)

To guard against instruction boundary mismatches and invalid offset lookups (particularly in obfuscated binaries), `InsnLocator` initializes a compiled regular expression engine (`INSN_VERIFY`) during construction (`src/asc_core/findrefs/locator/insn_locator.py:40-57`).

`_build_insn_verify()` queries Dalvik opcode metadata from `models.dvm_opcode.opcodes` (`src/asc_core/findrefs/locator/insn_locator.py:49`), groups opcodes by their instruction length (`oplen`) (`src/asc_core/findrefs/locator/insn_locator.py:48-51`), and builds a high-performance C-level regular expression (`re.compile`) to match valid instruction byte structures quickly without falling back to slow Python-level iteration (`src/asc_core/findrefs/locator/insn_locator.py:52-57`).

```mermaid
graph TD
    subgraph "Verification_Subsystem"
      P["models.dvm_opcode.opcodes"] --> Q["_build_insn_verify"]
      Q -->| "Group_by_oplen" | R["insns_re_List"]
      R -->| "re.compile" | S["InsnLocator.INSN_VERIFY"]
      S -->| "Boundary_Validation" | T["Bytecode_Stream"]
    end
```
*Figure 3: `INSN_VERIFY` compilation and validation flow.*

Sources: `src/asc_core/findrefs/locator/insn_locator.py:40-57`

---

## 4. Offset Lookup Flow

Once parsed, the `locate()` method takes a list of raw bytecode offsets, queries `self.insn_maps` using $O(1)$ bucket indexing, and resolves them to their corresponding method indices (`src/asc_core/findrefs/locator/insn_locator.py:163-173`). Because R8 deduplication can cause a single bucket to map to multiple methods, `locate()` handles both scalar integer method IDs and list containers (`src/asc_core/findrefs/locator/insn_locator.py:72-80`, `163-173`).

Sources: `src/asc_core/findrefs/locator/insn_locator.py:163-173`

---

