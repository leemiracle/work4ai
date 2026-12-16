<!-- source: DeepWiki mcp.deepwiki.com · repo marcosd4h/DeepExtractIDA · extra page Experimental: VTables, Indirect Calls, Interprocedural Flow · fetched 2026-11-16 -->

# Experimental: VTables, Indirect Calls, Interprocedural Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deep_extract/data/apisets.json](deep_extract/data/apisets.json)
- [deep_extract/indirect_call_analysis.py](deep_extract/indirect_call_analysis.py)
- [deep_extract/interprocedural_analysis.py](deep_extract/interprocedural_analysis.py)
- [deep_extract/validation.py](deep_extract/validation.py)
- [deep_extract/vtable_analysis.py](deep_extract/vtable_analysis.py)

</details>



This section details the experimental and advanced control-flow analysis modules of DeepExtractIDA. The purpose of these modules is to reconstruct C++ polymorphic virtual function tables (vtables), resolve indirect calls and jump tables with confidence scoring, track values across function boundaries using bounded interprocedural analysis, and validate calls to mitigate false positives in binary decompilation contexts.

---

## 1. Vtable Reconstruction and Polymorphic Call Resolution

The vtable analysis module inspects memory regions to identify C++ virtual function tables, resolve entries, and map out class polymorphic layouts. 

### Implementation Details

When an instruction makes an indirect call or references a potential vtable pointer, the module evaluates the layout via `get_vtable_context()` [deep_extract/vtable_analysis.py:70-132]() and `_resolve_vtable_entry()` [deep_extract/vtable_analysis.py:29-68](). Pointers before and after the target slot are read according to the architecture bitness (4 bytes for 32-bit, 8 bytes for 64-bit via `ida_ida.inf_is_64bit()`) [deep_extract/vtable_analysis.py:85](). 

Each pointer is resolved to its target address and corresponding function name using `get_function_name_at()` [deep_extract/vtable_analysis.py:48](). Call patterns such as `call [reg + offset]` or `call [reg + reg*scale + offset]` are matched via `is_vtable_call_pattern()` [deep_extract/vtable_analysis.py:170-190]().

```mermaid
graph TD
    subgraph "Vtable Analysis Space"
      A["get_vtable_context"] --> B["_resolve_vtable_entry"]
      B --> C["ida_bytes.get_qword"]
      B --> D["get_function_name_at"]
      E["analyze_vtable_calls"] --> F["is_vtable_call_pattern"]
      F --> G["analyze_vtable_structure"]
      G --> H["resolve_vtable_targets"]
    end

    Sources: deep_extract/vtable_analysis.py:29-190
```
Sources: `deep_extract/vtable_analysis.py:29-190`

---

## 2. Indirect Call and Jump-Table Resolution

Jump tables and switch statements are analyzed in `deep_extract/indirect_call_analysis.py`. The engine prioritizes IDA Pro's built-in switch structure analysis (`ida_nalt.switch_info_t`) and falls back to manual pattern recognition when high-level switch tables are stripped or unannotated.

### Implementation Flow

1. **IDA Switch Info Query**: `analyze_jump_table()` queries `ida_nalt.get_switch_info()` [deep_extract/indirect_call_analysis.py:66-67](). If successful, a high confidence score of `95.0` is assigned [deep_extract/indirect_call_analysis.py:71]().
2. **Target Extraction**: Targets are extracted via cross-references (`idautils.XrefsFrom`) [deep_extract/indirect_call_analysis.py:77] or manual table traversal (`si.get_jtable_element_ea()`, relative address adjustment `SWI_RELADDR`, and signed extension `SWI_SIGNED`) [deep_extract/indirect_call_analysis.py:88-118]().
3. **Manual Fallback**: If IDA switch info is missing, `detect_manual_jump_table()` evaluates indirect jump instructions to reconstruct table bases and register scaling factors [deep_extract/indirect_call_analysis.py:143-172]().

```mermaid
graph TD
    subgraph "Indirect Call & Jump Analysis Space"
      A["analyze_jump_table"] --> B["ida_nalt.get_switch_info"]
      B -- "Found" --> C["idautils.XrefsFrom"]
      B -- "Not Found" --> D["detect_manual_jump_table"]
      C --> E["targets_list"]
      D --> E
    end

    Sources: deep_extract/indirect_call_analysis.py:47-172
```
Sources: `deep_extract/indirect_call_analysis.py:47-172`

---

## 3. Bounded Interprocedural Data-Flow Analysis

Interprocedural data-flow analysis extends indirect call resolution across function boundaries by constructing lightweight summary objects (`FunctionSummary`) rather than performing full symbolic execution.

### Function Summary Structure

The `FunctionSummary` dataclass captures parameter usage, return value behavior, and global variable interactions within a bounded call depth (`INTERPROCEDURAL_MAX_DEPTH = 3`) [deep_extract/interprocedural_analysis.py:41-72]().

```mermaid
graph TD
    subgraph "Interprocedural Analysis Space"
      A["analyze_function_summary"] --> B["FunctionSummary"]
      B --> C["uses_parameter_as_func_ptr"]
      B --> D["makes_indirect_call_from_param"]
      B --> E["makes_indirect_call_from_global"]
      F["resolve_indirect_call_interprocedural"] --> A
    end

    Sources: deep_extract/interprocedural_analysis.py:41-168
```
Sources: `deep_extract/interprocedural_analysis.py:41-168`

---

## 4. Validation Scoring and False Positive Mitigation

To prevent invalid cross-references and hallucinated call targets from polluting the extraction database, `deep_extract/validation.py` performs multi-factor verification.

### Validation Checks

`validate_function_call()` executes six discrete validation checks, accumulating a confidence score against a configurable floor (`CALL_VALIDATION_MIN_CONF`, default `30.0`, bounded between `10.0` and `100.0`) [deep_extract/validation.py:27-154]():

1. **Instruction Context Validation**: Validates instruction encoding and context via `validate_instruction_context()` [deep_extract/validation.py:100]().
2. **Target Address Validation**: Confirms the target effective address is mapped and executable via `validate_target_address()` [deep_extract/validation.py:109]().
3. **Call Flow Validation**: Verifies basic block control flow edges via `validate_call_flow()` [deep_extract/validation.py:119]().
4. **Function Signature Validation**: Checks type signatures and mangled symbols via `validate_function_signature()` [deep_extract/validation.py:128]().
5. **Context Consistency**: Validates segment and calling convention consistency via `validate_context_consistency()` [deep_extract/validation.py:137]().
6. **Specialized Analysis Boosts**: Applies heuristic boosts for high- or medium-confidence analysis metadata [deep_extract/validation.py:146-153]().

```mermaid
graph TD
    subgraph "Validation Space"
      A["validate_function_call"] --> B["validate_instruction_context"]
      A --> C["validate_target_address"]
      A --> D["validate_call_flow"]
      A --> E["validate_function_signature"]
      A --> F["validate_context_consistency"]
      B --> G["ConfidenceScore"]
      C --> G
      D --> G
      E --> G
      F --> G
      G --> H{"Score >= MIN_VALIDATION_CONF"}
      H -- "Yes" --> I["Accept Call"]
      H -- "No" --> J["Reject/Drop Call"]
    end

    Sources: deep_extract/validation.py:78-154
```
Sources: `deep_extract/validation.py:78-154`

---

