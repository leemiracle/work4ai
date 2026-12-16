<!-- source: DeepWiki mcp.deepwiki.com · repo marcosd4h/DeepExtractIDA · extra page Control Flow, Loops and Stack Frames · fetched 2026-11-16 -->

# Control Flow, Loops and Stack Frames

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deep_extract/loop_analysis.py](deep_extract/loop_analysis.py)
- [deep_extract/stack_analysis.py](deep_extract/stack_analysis.py)

</details>



This leaf page details the control flow graph (CFG) analysis, loop detection algorithms, cyclomatic metrics, and stack frame heuristics implemented in DeepExtract. Specifically, it covers dominator-based back-edge detection, Tarjan's Strongly Connected Components (SCC) fallback for irreducible loops, and multi-stage stack canary/security feature extraction.

---

## 1. Loop Analysis and Control Flow Graph Processing

Loop discovery in DeepExtract is handled by `deep_extract/loop_analysis.py` [deep_extract/loop_analysis.py:1-7](). The primary entry point is `extract_loop_analysis()` [deep_extract/loop_analysis.py:26-30](), which interfaces with IDA Pro's graph primitives to construct function flow charts and detect natural loops alongside irreducible loops.

### CFG Construction and Size Guardrails
When `extract_loop_analysis()` is invoked for a given function effective address (`function_ea`), it first verifies availability of IDA's graph library (`ida_gdl.FlowChart`) [deep_extract/loop_analysis.py:46-48](). If available, it retrieves the function metadata and constructs a basic block flow chart [deep_extract/loop_analysis.py:74-78]().

To prevent catastrophic performance degradation or recursion exhaustion on massive compiler-generated functions or obfuscated binaries, DeepExtract enforces strict size limits:
- **Block Limit (`chunk_quantity`)**: Compared against `f.size` using configuration limits or `constants.DEFAULT_LOOP_BLOCK_LIMIT` [deep_extract/loop_analysis.py:50-57]().
- **Warning Thresholds**: Functions exceeding `constants.LOOP_ANALYSIS_WARNING_THRESHOLD` trigger high-severity logs noting that security-critical loops may be skipped [deep_extract/loop_analysis.py:81-90]().
- **Recursion Depth Guards**: Max depth constraints are checked during Tarjan's traversal, adjustable via `EXTRACTOR_LOOP_ANALYSIS_MAX_DEPTH` [deep_extract/loop_analysis.py:58-67]().

```mermaid
graph TD
    A["extract_loop_analysis"] --> B["ida_funcs.get_func"]
    B --> C["ida_gdl.FlowChart"]
    C --> D{"f.size > chunk_quantity?"}
    D -- Yes --> E["Log Warning / Skip"]
    D -- No --> F["Build block_id & successors map"]
    F --> G["Execute strongconnect SCC & Dominator Analysis"]
```
*Sources: `deep_extract/loop_analysis.py:26-172`*

### Dominator-Based Back-Edges and Tarjan SCC Fallback
Once the flow chart blocks and successor/predecessor structures are indexed [deep_extract/loop_analysis.py:110-128](), DeepExtract identifies loop structures. For natural loops, dominator-based back-edge analysis isolates edges leading to a dominator. For irreducible control flow or complex cycles, it falls back to Tarjan's Strongly Connected Components (SCC) algorithm via the internal helper `strongconnect(v, depth)` [deep_extract/loop_analysis.py:136-172]():
- Tracks traversal indices and lowlink values (`indices[v]`, `lowlinks[v]`) [deep_extract/loop_analysis.py:140-152]().
- Maintains an explicit recursion stack (`stack`, `on_stack`) bounded by `max_depth` [deep_extract/loop_analysis.py:138-149]().
- Groups nodes into SCCs (`sccs.append(scc)`) whenever `lowlinks[v] == indices[v]` and `len(scc) > 1` [deep_extract/loop_analysis.py:163-172]().

Sources: `deep_extract/loop_analysis.py:1-172`

---

## 2. Stack Frame and Canary Heuristics

Stack frame metrics and security mitigations are extracted by `deep_extract/stack_analysis.py` [deep_extract/stack_analysis.py:1-3](). The core extraction function, `extract_stack_frame_info(function_ea)`, inspects IDA's frame structures, function types, and raw instruction streams to deduce stack layout and compiler security protections [deep_extract/stack_analysis.py:25-31]().

### Frame Metadata Extraction
The analyzer queries IDA Pro APIs to establish baseline stack measurements:
- **Local Variables & Saved Registers**: Extracted directly from function attributes `func.frsize` and `func.frregs` [deep_extract/stack_analysis.py:39-43]().
- **Frame Pointer & Exception Handling**: Checks `func.flags` for `ida_funcs.FUNC_FRAME` (frame pointer present) and `ida_funcs.FUNC_EH` (exception handling metadata via unwind info / `.pdata`) [deep_extract/stack_analysis.py:44-51]().
- **Argument Size Calculation**: Uses `ida_typeinf.guess_tinfo()` and `ida_typeinf.func_type_data_t()` to parse argument types and aggregate argument byte sizes [deep_extract/stack_analysis.py:53-65]().

```mermaid
graph TD
    A["extract_stack_frame_info"] --> B["ida_funcs.get_func"]
    B --> C["Extract frsize, frregs, FUNC_FRAME, FUNC_EH"]
    B --> D["ida_typeinf.guess_tinfo & func_type_data_t"]
    B --> E["ida_frame.get_func_frame"]
    E --> F{"UDT member has SecurityCookie / canary?"}
    F -- Yes --> G["Set has_canary = True"]
    F -- No --> H["Instruction Analysis Pass"]
    H --> I["Check calls to __security_check_cookie"]
    H --> J["Check global cookie refs & XOR patterns"]
```
*Sources: `deep_extract/stack_analysis.py:25-148`*

### Multi-Stage Stack Canary Detection
Stack canaries (security cookies) are detected through a multi-tier heuristic pipeline:
1. **UDT Member Inspection**: Inspects the function frame's User-Defined Type (UDT) details (`ida_frame.get_func_frame`) for variable names containing `SecurityCookie` or `canary` [deep_extract/stack_analysis.py:67-76]().
2. **API Call Pattern Matching**: If name-based checks fail, `idautils.FuncItems()` iterates through instructions searching for calls to validation routines like `__security_check_cookie` or `__stack_chk_fail` [deep_extract/stack_analysis.py:78-105]().
3. **Global Reference & Instruction-Level Heuristics**: 
   - Scans memory operands (`o_mem`) for references to global cookie symbols (`__security_cookie`, `__stack_chk_guard`) [deep_extract/stack_analysis.py:107-115]().
   - Evaluates `XOR` instructions involving frame-relative displacements (`o_displ`) or frame pointers (`ebp`, `rbp`, `esp`, `rsp`) to catch epilogue cookie validation checks [deep_extract/stack_analysis.py:117-135]().
   - Tracks recent frame pointer loads (`mov`, `lea`) to correlate register XOR operations with stack cookies [deep_extract/stack_analysis.py:137-142]().

Sources: `deep_extract/stack_analysis.py:1-157`

---

