<!-- source: DeepWiki mcp.deepwiki.com · repo sibears/HRAST · page 5 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HRAST.py](HRAST.py)
- [Matcher.py](Matcher.py)
- [Patterns/Patterns.py](Patterns/Patterns.py)
- [ast_helper.py](ast_helper.py)

</details>



## Purpose and Scope
This section provides precise definitions of core Hex-Rays API concepts, IDA Pro data structures, and HRAST internal terminology used throughout the codebase. It serves as a technical reference linking high-level architectural concepts to their concrete implementations in code files like `Matcher.py`, `ast_helper.py`, `HRAST.py`, and `Patterns/Patterns.py`.

---

### Hex-Rays and IDA Pro Concepts

*   **`ctree`**: The abstract syntax tree representation of a decompiled function provided by the IDA Pro Hex-Rays decompiler. It is composed of structured statements (`cinsn_t`) and expressions (`cexpr_t`).
*   **`cinsn_t`**: A Hex-Rays structure representing a statement in the ctree (e.g., assignments, loops, `if` conditions, block statements). Defined in IDA SDK and manipulated in `[ast_helper.py:67-72]()` and `[Matcher.py:144-165]`.
*   **`cexpr_t`**: A Hex-Rays structure representing an expression in the ctree (e.g., variable references, binary operations, calls, constants). Defined in IDA SDK and constructed in `[ast_helper.py:6-11]()`.
*   **`cblock_t`**: A basic block collection of statements (`cinsn_t`) managed within control-flow constructs or block instructions (`cit_block`). Managed in `[ast_helper.py:95-99]()` and `[Matcher.py:151-165]`.
*   **`cot_*` / `cit_*`**: Hex-Rays enumeration prefixes for ctree expression operations (`cot_expr`, `cot_call`, `cot_num`, etc.) and ctree instruction types (`cit_expr`, `cit_block`, `cit_if`, etc.), referenced across pattern definitions and AST helpers.
*   **`mba`**: Microcode Building Block (`mbl_array`), representing the function's microcode structure. Stored inside variable reference definitions (`[ast_helper.py:55]()`) and captured within `SavedVar` (`[Matcher.py:14-18]()`).
*   **`lvars`**: Local variables array belonging to a decompiled function object (`fcn.lvars`). Accessed to resolve variable names and stack offsets in `[Matcher.py:30]()` and `[ast_helper.py:84-85]()`.
*   **`obj_ea`**: The effective address attribute on `cexpr_t` nodes of type `cot_obj`, representing global data or function references (`[ast_helper.py:39]()`).
*   **`opname`**: Hex-Rays helper utility or string representation of a ctree node operation type.

```mermaid
graph TD
    sub5_1["FuncProcessor fcn"] --> sub5_2["cinsn_t cinsn"]
    sub5_2 --> sub5_3["cexpr_t cexpr"]
    sub5_3 --> sub5_4["cot_call / cot_var"]
    sub5_2 --> sub5_5["cblock_t cblock"]
    sub5_1 --> sub5_6["lvars array"]
    sub5_1 --> sub5_7["mba struct"]
    
    classDef default font-family:monospace;
```
*Sources: [Matcher.py:14-36](), [ast_helper.py:6-72]()*

---

### HRAST Engine and Matcher Terms

*   **`CMAT_FINAL`**: The final maturity level of the Hex-Rays optimization pipeline (`idaapi.CMAT_FINAL`). HRAST hooks into `hxe_maturity` specifically at this level to execute matching and rewriting (`[HRAST.py:84-87]()`).
*   **`hxe_maturity`**: A Hex-Rays event triggered when a function reaches a specific optimization maturity phase (`[HRAST.py:84]()`).
*   **`chain`**: A sequential list of instruction patterns that must match consecutively across multiple statements in a basic block (`[Patterns/Patterns.py:46-64]()`). Managed via `Matcher.chain` (`[Matcher.py:97]()`).
*   **`chain observer`**: A special mode of chain matching where intermediate modifications are observed or recorded before executing a final reduction (`[Matcher.py:133-134]()`).
*   **`replacer`**: A Python callback function associated with a pattern rule that executes a structural rewrite on the AST when a match succeeds (`[Matcher.py:144-165]()`).
*   **`SavedCTX`**: A context container class that records matched variables, global objects, memory references, and saved instructions during a pattern check (`[Matcher.py:27-86]`).

```mermaid
graph TD
    sub5_8["hxe_maturity event"] --> sub5_9["CMAT_FINAL check"]
    sub5_9 --> sub5_10["FuncProcessor.traverse_function"]
    sub5_10 --> sub5_11["Matcher.check"]
    sub5_11 --> sub5_12["SavedCTX"]
    sub5_12 --> sub5_13["Matcher.replace_if_need"]
    sub5_13 --> sub5_14["replacer callback"]

    classDef default font-family:monospace;
```
*Sources: [HRAST.py:84-96](), [Matcher.py:27-167]()*

---

### Pattern Language and AST Helpers

*   **`GreedyPattern`**: A pattern wrapper that matches several instructions consecutively until a specified stopper pattern is encountered (`[Patterns/Patterns.py:80-90]()`).
*   **`DeepExprPattern`**: A pattern combinator that checks an expression against a node and recursively searches inner expressions using traversal utilities (`[Patterns/Patterns.py:66-78]()`).
*   **`call_helper`**: A helper factory function creating a `cot_call` expression wrapper (`[ast_helper.py:6-11]`).
*   **`EXFL_ALONE`**: A Hex-Rays expression flag (`ida_hexrays.EXFL_ALONE`) indicating that an expression stands alone as an instruction or statement helper (`[ast_helper.py:19]()`).
*   **`PATTERNS tuple`**: A tuple structure defining registered rules, containing the serialized pattern string, the replacer callback, and a boolean flag indicating if the rule is a chain (`[HRAST.py:65-67]()`).
*   **`FuncProcessor`**: The core AST traversal driver class that iterates over function instructions and expressions to apply matchers (`[HRAST.py:89]()`).

```mermaid
graph TD
    sub5_15["PATTERNS tuple"] --> sub5_16["ChainPattern / DeepExprPattern"]
    sub5_15 --> sub5_17["replacer callback"]
    sub5_15 --> sub5_18["Chain Flag boolean"]
    sub5_16 --> sub5_19["GreedyPattern"]
    sub5_16 --> sub5_20["ast_helper functions"]

    classDef default font-family:monospace;
```
*Sources: [HRAST.py:60-68](), [Patterns/Patterns.py:46-90](), [ast_helper.py:6-23]()*