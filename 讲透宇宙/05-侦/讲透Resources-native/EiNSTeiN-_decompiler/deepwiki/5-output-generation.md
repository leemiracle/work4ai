<!-- source: DeepWiki mcp.deepwiki.com · repo EiNSTeiN-/decompiler · page 5 Output Generation · fetched 2026-11-16 -->

# Output Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/host/ida/ui/decompiler_form.py](src/host/ida/ui/decompiler_form.py)
- [src/output/c.py](src/output/c.py)

</details>



This section covers the final stage of the decompilation pipeline: converting the optimized intermediate representation into human-readable C-like code and providing user interfaces for interactive analysis. The output generation system transforms the processed syntax trees and control flow structures into formatted code that developers can read and analyze.

For information about the preceding decompilation phases that produce the input to this system, see [Core Architecture](#2) and [Transformation Systems](#3). For details about the specific C code formatting algorithms, see [C Code Generation](#5.1). For information about the interactive user interface components, see [User Interfaces](#5.2).

## Output Generation Architecture

The output generation system consists of two primary components: a token-based C code generator and user interface components for interactive viewing. The system takes the final decompiled function representation and produces both textual C-like code and visual interfaces for analysis.

**Output Generation Pipeline**

```mermaid
flowchart TD
    A["function_t with optimized statements"] --> B["tokenizer"]
    B --> C["Token Stream"]
    C --> D["C-like Code Text"]
    
    A --> E["DecompilerForm UI"]
    E --> F["FlowBrowser Display"]
    E --> G["Phase Selection Controls"]
    
    H["statement_iterator_t"] --> B
    I["expression_tokens()"] --> B
    J["statement_tokens()"] --> B
    
    K["token classes"] --> C
    L["CHARACTER, KEYWORD, VAR, etc."] --> K
    
    style B fill:#e1f5fe
    style E fill:#f3e5f5
```

Sources: [src/output/c.py:113-177](), [src/host/ida/ui/decompiler_form.py:37-99]()

## Token-Based Code Generation System

The core of the output generation is a sophisticated tokenization system that converts the abstract syntax tree representation into a stream of typed tokens. This approach provides flexibility for different output formats and enables features like syntax highlighting and interactive code navigation.

**Token Type System**

| Token Type | Constant | Purpose | Example |
|------------|----------|---------|---------|
| `CHARACTER` | 0 | Punctuation, operators, whitespace | `;`, `+`, `(` |
| `LMATCH`/`RMATCH` | 1/2 | Matching brackets/parentheses | `(` paired with `)` |
| `KEYWORD` | 3 | Language keywords | `if`, `while`, `return` |
| `VAR` | 4 | Variables, registers, arguments | `eax`, `arg1` |
| `STRING` | 5 | String literals | `"hello"` |
| `NUMBER` | 6 | Numeric constants | `42`, `0x1000` |
| `GLOBAL` | 7 | Function names, labels | `main`, `loc_401000` |

Sources: [src/output/c.py:7-16]()

**Tokenizer Architecture**

```mermaid
classDiagram
    class tokenizer {
        +function: function_t
        +arch: architecture
        +indent: str
        +display_labels: list
        +tokens: generator
        +expression_tokens(obj)
        +statement_tokens(obj, indent)
        +parenthesize(obj)
        +matching(lchar, rchar)
    }
    
    class token {
        +id: int
        +__str__()
    }
    
    class token_character {
        +char: str
    }
    
    class token_keyword {
        +kw: str
    }
    
    class token_var {
        +name: str
    }
    
    class token_number {
        +value: int
    }
    
    class token_global {
        +value: str
    }
    
    class token_lmatch {
        +char: str
        +rmatch: token_rmatch
    }
    
    class token_rmatch {
        +char: str
        +lmatch: token_lmatch
    }
    
    token <|-- token_character
    token <|-- token_keyword
    token <|-- token_var
    token <|-- token_number
    token <|-- token_global
    token <|-- token_lmatch
    token <|-- token_rmatch
    
    tokenizer --> token
    tokenizer --> function_t
```

Sources: [src/output/c.py:17-112](), [src/output/c.py:113-126]()

## Expression and Statement Tokenization

The tokenizer provides specialized methods for converting different types of expressions and statements into token streams. This modular approach handles the complexity of C-like syntax while maintaining the semantic information from the decompiled representation.

**Expression Tokenization Process**

```mermaid
flowchart TD
    A["expression_tokens(obj)"] --> B{"obj type?"}
    
    B -->|"regloc_t, flagloc_t"| C["Register/Flag Names"]
    B -->|"deref_t"| D["Dereference Operators"]
    B -->|"value_t"| E["Constants/Addresses"]
    B -->|"var_t, arg_t"| F["Variable Names"]
    B -->|"call_t"| G["Function Calls"]
    B -->|"Binary Ops"| H["Infix Operators"]
    B -->|"Unary Ops"| I["Prefix/Postfix Ops"]
    B -->|"phi_t"| J["SSA Phi Functions"]
    
    C --> K["token_var with index"]
    D --> L["operator + parenthesized operand"]
    E --> M["token_number or token_global"]
    F --> N["token_var with name"]
    G --> O["function name + parameters"]
    H --> P["op1 operator op2"]
    I --> Q["operator operand"]
    J --> R["Φ(operands...)"]
    
    K --> S["Token Stream"]
    L --> S
    M --> S
    N --> S
    O --> S
    P --> S
    Q --> S
    R --> S
```

Sources: [src/output/c.py:205-379]()

The `expression_tokens` method handles a comprehensive set of expression types including registers, memory dereferences, function calls, arithmetic operations, and SSA phi functions. Each expression type is converted to an appropriate sequence of tokens that preserve both syntax and semantic meaning.

**Statement Tokenization Structures**

The `statement_tokens` method generates tokens for control flow structures, converting the optimized statement representations into structured C-like code:

| Statement Type | Generated Structure | Key Features |
|----------------|-------------------|--------------|
| `statement_t` | `expression;` | Basic expression statements |
| `if_t` | `if (condition) { ... } else { ... }` | Conditional blocks with proper nesting |
| `while_t` | `while (condition) { ... }` | Loop structures |
| `do_while_t` | `do { ... } while (condition);` | Post-test loops |
| `goto_t` | `goto label;` | Direct jumps with label resolution |
| `branch_t` | `goto label1 if (condition) else goto label2;` | Conditional branches |
| `return_t` | `return expression;` | Function returns |

Sources: [src/output/c.py:381-564]()

## User Interface Integration

The output generation system integrates with IDA Pro through a Qt-based user interface that provides interactive decompilation viewing and phase selection capabilities.

**IDA Pro UI Architecture**

```mermaid
flowchart TD
    A["DecompilerForm"] --> B["QVBoxLayout"]
    B --> C["QComboBox phase_selection"]
    B --> D["FlowBrowser editor"]
    
    E["decompilation_phase list"] --> C
    F["decompiler_t"] --> G["d.flow"]
    G --> D
    
    C --> H["phase_selected(index)"]
    H --> I["decompile(wanted_step)"]
    I --> J["dis.create()"]
    J --> K["decompiler_t(dis, ea)"]
    K --> L["d.steps()"]
    L --> M["editor.update(d.flow)"]
    
    N["STEP_DECOMPILED default"] --> C
    O["available_disassemblers['ida']"] --> J
    
    style A fill:#e8f5e8
    style D fill:#f0f8ff
```

Sources: [src/host/ida/ui/decompiler_form.py:37-96]()

The `DecompilerForm` class provides a complete IDA Pro plugin interface with the following key features:

- **Phase Selection**: A dropdown menu allowing users to view intermediate decompilation phases
- **Flow Browser**: An interactive viewer for displaying the decompiled code with navigation capabilities  
- **Real-time Updates**: Automatic re-decompilation when phase selection changes
- **Integration Layer**: Seamless connection to the core decompiler pipeline through the IDA Pro disassembler backend

**Decompilation Phase Integration**

The UI provides access to different stages of the decompilation process through a phase selection system:

```python
decompilation_phase = [
  'Nothing done yet',           # 0
  'Basic block information found', # 1  
  'Intermediate representation form', # 2
  'Static Single Assignment form', # 3
  'Call information found',     # 4
  'Locations renamed',          # 5
  'Expressions propagated',     # 6
  'Dead code pruned',           # 7
  'Decompiled',                 # 8
]
```

Users can select any phase to examine the intermediate state of the decompilation, enabling detailed analysis of the transformation process.

Sources: [src/host/ida/ui/decompiler_form.py:25-35](), [src/host/ida/ui/decompiler_form.py:69-81]()

---

