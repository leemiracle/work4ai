<!-- source: DeepWiki mcp.deepwiki.com · repo Big5-sec/pcode2code · extra page Declarations, Literals and Expressions · fetched 2026-11-16 -->

# Declarations, Literals and Expressions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pcode2code/pcode2code.py](pcode2code/pcode2code.py)
- [tests/integration/more/more](tests/integration/more/more)
- [tests/integration/more2/more2](tests/integration/more2/more2)

</details>



## Purpose and Scope

This section details how `pcode2code` translates VBA p-code bytecode instructions related to variable declarations, user-defined types, enumerations, literal values, arithmetic/comparison operators, and function/member calls into readable VBA source code. Within the decompiler pipeline, these operations are processed by the `Operations` class and manipulated via the `Stack` class inside `pcode2code/pcode2code.py` [pcode2code/pcode2code.py:39-166]().

Sources: `pcode2code/pcode2code.py`

---

## Variable and Type Declarations

Variable declarations (`Dim`, `VarDefn`), user-defined types (`Type...End Type`), and enumerations (`Enum...End Enum`) translate structural bytecode definitions into standard VBA declarations. The parser and operations engine coordinate to recognize allocation and definition opcodes, ensuring visibility and correct scoping modifiers are restored.

```mermaid
graph TD
    OpcodeStream["Parser parseOpLine"] -->|Dispatch| OpsLookup["Operations.ops Dictionary"]
    OpsLookup -->|VarDefn/Dim| VarHandler["Variable Declaration Handler"]
    OpsLookup -->|Type/Enum| TypeHandler["User-Defined Type / Enum Handler"]
    VarHandler -->|Emits| VBACode["Reconstructed VBA Syntax"]
    TypeHandler -->|Emits| VBACode
```
*Figure 1: Data flow for declaration opcodes mapping to output VBA syntax.*

Sources: `pcode2code/pcode2code.py`

---

## Literal Handling

Literals such as integers (`LitDI2`), long integers, strings (`LitStr`), booleans, and floating-point values are pushed onto the expression evaluation stack during bytecode execution. 

When an opcode representing a literal is parsed, the associated value is wrapped and pushed onto the `Stack` instance managed by `Operations` [pcode2code/pcode2code.py:39-73](). Subsequent expression evaluation opcodes pop these literal tokens to reconstruct binary operations or assignment statements.

| Opcode Category | Example Opcodes | Stack Behavior | Output Representation |
|-----------------|-----------------|----------------|------------------------|
| Integer Literals | `LitDI2`, `LitDI4` | Pushes integer value onto `Stack` | Raw numeric literal (e.g., `42`) |
| String Literals | `LitStr` | Pushes string value onto `Stack` | Quoted string literal (e.g., `"C:\path"`) |
| Object/Null | `LitHI`, `LitNothing` | Pushes reference/null onto `Stack` | `Nothing`, `Null`, or object reference |

Sources: `pcode2code/pcode2code.py`

---

## Arithmetic, Comparison, and Concatenation Operators

Binary and unary operators are mapped directly within the `Operations.ops` dispatch dictionary [pcode2code/pcode2code.py:78-166](). When operator opcodes (`Add`, `Sub`, `Mul`, `Div`, `Concat`, `Eq`, `Ne`, `Lt`, `Gt`, etc.) are encountered, the engine pops the required number of operands from the `Stack`, formats them with appropriate infix or prefix notation, and pushes the resulting expression back onto the stack.

```mermaid
graph TD
    BytecodeOp["Opcode: Add / Concat / Eq"] -->|Pop Operands| OpStack["Stack Instance"]
    OpStack -->|Retrieve Left & Right| OpMethod["Operations Arithmetic/Comparison Method"]
    OpMethod -->|Format Expression| CombinedExpr["Pushed Combined Expression String"]
```
*Figure 2: Stack manipulation during operator evaluation.*

Sources: `pcode2code/pcode2code.py`

---

## Function Calls and Member Loading

Method invocations, function calls, and property/member accesses are handled via specialized opcodes such as `ArgsCall`, `ArgsLd`, and `MemLd` [pcode2code/pcode2code.py:112-144](). 

- **`ArgsCall`**: Invokes a subroutine or function where arguments are evaluated and popped from the opstack.
- **`ArgsLd`**: Loads a variable or array element with arguments.
- **`MemLd`**: Loads a member property or field from an object reference (e.g., `object.property`).

These handlers inspect the current stack layout, reconstruct argument lists enclosed in parentheses, and handle dot-notation chaining for complex object models.

Sources: `pcode2code/pcode2code.py`

---

## Known Limitations

Due to the stack-based nature of VBA p-code and ambiguities in bytecode representation, several limitations affect literal and expression reconstruction:
1. **Complex Nested Expressions**: Deeply nested parentheses or implicit type coercion can occasionally result in redundant grouping parentheses or inverted operator precedence.
2. **Variant Type Resolution**: Explicit type hints on literal constants may be lost if the underlying `pcodedmp` disassembly does not preserve the precise variant subtype tag.
3. **With-Block Contexts**: Complex `With` scoping combined with `MemLdWith` and `ArgsMemLdWith` can occasionally misattribute member resolutions in heavily obfuscated documents.

Sources: `pcode2code/pcode2code.py`

---

