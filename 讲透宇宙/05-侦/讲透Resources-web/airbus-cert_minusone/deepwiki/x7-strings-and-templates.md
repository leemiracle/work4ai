<!-- source: DeepWiki mcp.deepwiki.com · repo airbus-cert/minusone · extra page Strings and Templates · fetched 2026-11-16 -->

# Strings and Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/src/js/string.rs](core/src/js/string.rs)
- [core/src/js/tests/string_tests.rs](core/src/js/tests/string_tests.rs)
- [core/src/ps/loops.rs](core/src/ps/loops.rs)

</details>



### Purpose and Scope
This page details the JavaScript string parsing, unescaping, concatenation, template string evaluation, and built-in method resolution subsystem within the `minusone` deobfuscation engine. Located in `[core/src/js/string.rs]()`, this subsystem is responsible for transforming raw tree-sitter string nodes, constructor calls (`String(...)` and `new String(...)`), template literals, and obfuscated string operations (such as those found in JSFuck payloads) into normalized, readable string primitives.

---

## 1. String Literal Parsing and Unescaping

The `ParseString` rule intercepts tree nodes during tree traversal (`[core/src/js/string.rs:17-110]()`) to evaluate literal strings, explicit `String()` calls, and `new String()` object instantiations. 

When a node of kind `"string"` is encountered in the `leave` phase, `ParseString` extracts the raw text and passes it to `unescaped_js_string` (`[core/src/js/string.rs:112-177]()`). This function processes escape sequences including standard control characters (`\n`, `\t`, `\r`), hex escapes (`\xHH`), and Unicode escape sequences (`\uHHHH` or `\u{H}`).

```mermaid
graph TD
    A["ParseStringRule"] --> B["NodeViewKindCheck"]
    B -->|"string"| C["unescaped_js_string"]
    B -->|"call_expression"| D["StringConstructorEvaluation"]
    B -->|"new_expression"| E["StringObjectInstantiation"]
    C --> F["NodeReduceRawStr"]
    D --> F
    E --> G["NodeReduceObject"]

    sub:CodeEntities ["Code Entities"]
    sub:CodeEntities --- A
    sub:CodeEntities --- C
    sub:CodeEntities --- F
```
*Figure 1: Natural Language Space to Code Entity Space mapping for `ParseString` and `unescaped_js_string`.*

**Sources:** `[core/src/js/string.rs:1-177]()`

---

## 2. Unescaping Logic and Character Processing

The unescaping engine strips surrounding quotes and iterates through character streams to resolve escaped codepoints. 

| Escape Sequence | Target Handling | Implementation Reference |
| :--- | :--- | :--- |
| `\n`, `\t`, `\r` | Control characters (`\n`, `\t`, `\r`) | `[core/src/js/string.rs:123-125]()` |
| `\b`, `\v`, `\f` | Backspace, vertical tab, form feed | `[core/src/js/string.rs:126-128]()` |
| `\xHH` | 8-bit hex conversion via `u8::from_str_radix` | `[core/src/js/string.rs:163-177]()` |
| `\uHHHH` / `\u{H}` | Unicode scalar value conversion via `u32::from_str_radix` | `[core/src/js/string.rs:132-162]()` |

```mermaid
graph TD
    Input["RawStringLiteral"] --> Check["CharIteratorNext"]
    Check -->|"\\u"| UnicodeParse["ParseHexCodePoint"]
    Check -->|"\\x"| HexParse["ParseByteCodePoint"]
    Check -->|"StandardEscape"| MapChar["MapToControlChar"]
    UnicodeParse --> Push["PushCharToResult"]
    HexParse --> Push
    MapChar --> Push

    sub:CodeEntities ["Code Entities"]
    sub:CodeEntities --- Input
    sub:CodeEntities --- UnicodeParse
    sub:CodeEntities --- HexParse
    sub:CodeEntities --- Push
```
*Figure 2: Sequence processing pipeline inside `unescaped_js_string`.*

**Sources:** `[core/src/js/string.rs:112-177]()`

---

## 3. String Built-ins, Concat, and JSFuck Patterns

In addition to literal parsing, the string subsystem integrates with broader reduction rules like `Concat`, `StringBuiltins`, `FromCharCode`, and `TemplateString` (exercised in test suites such as `[core/src/js/tests/string_tests.rs:21-48]()`). 

- **Concatenation (`Concat`)**: Simplifies binary addition operations involving string operands into single unified string literals (`[core/src/js/tests/string_tests.rs:75-80]()`).
- **Character Access & Substrings**: Normalizes bracket notation or `.charAt()` / `.at()` method lookups against static strings (`[core/src/js/tests/string_tests.rs:83-105]()`).
- **`String.fromCharCode`**: Evaluates numeric character code arguments into concatenated string literals, a core mechanism for deobfuscating character-code-encoded JSFuck strings (`[core/src/js/tests/string_tests.rs:124-135]()`).
- **Template Strings**: Parses template literal nodes and interpolates evaluated expressions.

**Sources:** `[core/src/js/string.rs:1-177]`, `[core/src/js/tests/string_tests.rs:1-182]()`

---

