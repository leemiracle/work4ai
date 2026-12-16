<!-- source: DeepWiki mcp.deepwiki.com · repo rescript-lang/rescript · page 3 Language Processing · fetched 2026-11-17 -->

# Language Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/core/lam_compile_external_call.ml](compiler/core/lam_compile_external_call.ml)
- [compiler/frontend/ast_core_type.ml](compiler/frontend/ast_core_type.ml)
- [compiler/frontend/ast_core_type.mli](compiler/frontend/ast_core_type.mli)
- [compiler/frontend/ast_derive_abstract.ml](compiler/frontend/ast_derive_abstract.ml)
- [compiler/frontend/ast_derive_js_mapper.ml](compiler/frontend/ast_derive_js_mapper.ml)
- [compiler/frontend/ast_derive_projector.ml](compiler/frontend/ast_derive_projector.ml)
- [compiler/frontend/ast_exp_handle_external.ml](compiler/frontend/ast_exp_handle_external.ml)
- [compiler/frontend/ast_external_process.ml](compiler/frontend/ast_external_process.ml)
- [compiler/frontend/ast_typ_uncurry.ml](compiler/frontend/ast_typ_uncurry.ml)
- [compiler/ml/ast_uncurried.ml](compiler/ml/ast_uncurried.ml)
- [compiler/syntax/src/jsx_v4.ml](compiler/syntax/src/jsx_v4.ml)
- [compiler/syntax/src/res_core.ml](compiler/syntax/src/res_core.ml)
- [compiler/syntax/src/res_parens.ml](compiler/syntax/src/res_parens.ml)
- [compiler/syntax/src/res_parsetree_viewer.ml](compiler/syntax/src/res_parsetree_viewer.ml)
- [compiler/syntax/src/res_parsetree_viewer.mli](compiler/syntax/src/res_parsetree_viewer.mli)
- [compiler/syntax/src/res_printer.ml](compiler/syntax/src/res_printer.ml)
- [scripts/test_syntax.sh](scripts/test_syntax.sh)
- [tests/build_tests/super_errors/expected/get_unit_arg.res.expected](tests/build_tests/super_errors/expected/get_unit_arg.res.expected)
- [tests/build_tests/super_errors/fixtures/get_unit_arg.res](tests/build_tests/super_errors/fixtures/get_unit_arg.res)
- [tests/syntax_tests/data/printer/expr/expected/callback.res.txt](tests/syntax_tests/data/printer/expr/expected/callback.res.txt)
- [tests/syntax_tests/data/printer/expr/expected/underscoreApply.res.txt](tests/syntax_tests/data/printer/expr/expected/underscoreApply.res.txt)
- [tests/syntax_tests/data/printer/expr/underscoreApply.res](tests/syntax_tests/data/printer/expr/underscoreApply.res)
- [tests/tests/src/AsInUncurriedExternals.mjs](tests/tests/src/AsInUncurriedExternals.mjs)
- [tests/tests/src/AsInUncurriedExternals.res](tests/tests/src/AsInUncurriedExternals.res)

</details>



This document covers the ReScript frontend language processing pipeline, which transforms ReScript source code through parsing, AST manipulation, and pretty-printing phases. This system handles the conversion from raw source text to abstract syntax trees (AST) and back to formatted source code, including specialized processing for JSX syntax and comment preservation.

For information about the build system orchestration that invokes these language processing components, see [Build System Architecture](#2.2). For details about the standard library and language bindings, see [Standard Library](#4).

## Overview

The ReScript language processing pipeline consists of several interconnected phases that transform source code through various representations:

```mermaid
graph LR
    A["ReScript Source (.res)"] --> B["res_scanner.ml<br/>Tokenizer"]
    B --> C["res_parser.ml<br/>Parser"]
    C --> D["Parsetree<br/>(AST)"]
    D --> E["res_parsetree_viewer.ml<br/>AST Analysis"]
    D --> F["jsx_v4.ml<br/>JSX Transform"]
    E --> G["res_printer.ml<br/>Pretty Printer"]
    F --> G
    G --> H["Formatted Output"]
    
    I["res_comments_table.ml<br/>Comment Tracking"] --> G
    J["res_parens.ml<br/>Parentheses Logic"] --> G
```

**Language Processing Pipeline Flow**

Sources: [compiler/syntax/src/res_core.ml:1-10](), [compiler/syntax/src/res_printer.ml:1-10]()

## Core Components

### Parser and Lexer System

The parsing system is centered around `res_core.ml`, which provides the main interface for converting ReScript source code into abstract syntax trees. The system uses a scanner-parser architecture:

```mermaid
graph TD
    A["res_scanner.ml"] --> B["res_parser.ml"]
    B --> C["res_core.ml<br/>Main Interface"]
    C --> D["Parsetree<br/>AST Structure"]
    
    E["res_grammar.ml<br/>Grammar Rules"] --> B
    F["res_token.ml<br/>Token Definitions"] --> A
    G["res_diagnostics.ml<br/>Error Reporting"] --> C
```

**Parser System Components**

The `Res_core` module provides key data structures and utilities:

- `inline_types_context` - Tracks inline type definitions during parsing [compiler/syntax/src/res_core.ml:13-17]()
- `Recover` module - Provides default AST nodes for error recovery [compiler/syntax/src/res_core.ml:19-54]()
- `ErrorMessages` module - Contains user-friendly error messages [compiler/syntax/src/res_core.ml:56-153]()

Sources: [compiler/syntax/src/res_core.ml:1-867](), [compiler/syntax/src/res_scanner.ml](), [compiler/syntax/src/res_parser.ml]()

### AST Structure and Transformations

The ReScript AST is defined in `Parsetree` and manipulated through various viewer and mapper utilities:

```mermaid
graph TB
    A["parsetree.ml<br/>Core AST Definitions"] --> B["res_parsetree_viewer.ml<br/>AST Analysis"]
    A --> C["ast_mapper.ml<br/>AST Transformations"]
    B --> D["res_printer.ml<br/>Pretty Printing"]
    C --> E["jsx_v4.ml<br/>JSX Processing"]
    E --> D
    
    F["ast_helper.ml<br/>AST Construction"] --> A
    G["ast_uncurried.ml<br/>Uncurried Functions"] --> A
```

**AST Processing Components**

The `Res_parsetree_viewer` module provides essential utilities for analyzing AST structures:

- `arrow_type` - Restructures nested arrow types into arguments and return type [compiler/syntax/src/res_parsetree_viewer.ml:3-42]()
- `fun_expr` - Extracts function parameters and body [compiler/syntax/src/res_parsetree_viewer.ml:153-187]()
- `collect_if_expressions` - Flattens nested if-else chains [compiler/syntax/src/res_parsetree_viewer.ml:408-443]()

Sources: [compiler/ml/parsetree.ml:1-500](), [compiler/syntax/src/res_parsetree_viewer.ml:1-693](), [compiler/ml/ast_mapper.ml:1-900]()

### Pretty Printer Architecture

The pretty printer in `res_printer.ml` is responsible for converting AST back to formatted ReScript source code. It uses a sophisticated document-based formatting system:

```mermaid
graph LR
    A["Parsetree AST"] --> B["res_printer.ml<br/>Main Printer"]
    B --> C["res_doc.ml<br/>Document System"]
    B --> D["res_comments_table.ml<br/>Comment Handling"]
    B --> E["res_parens.ml<br/>Parentheses Logic"]
    
    F["callback_style<br/>Formatting Rules"] --> B
    G["State<br/>Custom Layout"] --> B
    
    C --> H["Formatted Output"]
    D --> H
    E --> H
```

**Pretty Printer System**

The printer defines several key types and functions:

- `callback_style` - Determines how callback functions should be formatted [compiler/syntax/src/res_printer.ml:10-19]()
- `State` module - Manages custom layout decisions [compiler/syntax/src/res_printer.ml:566-576]()
- `print_structure` - Main entry point for printing program structures [compiler/syntax/src/res_printer.ml:578-586]()

Sources: [compiler/syntax/src/res_printer.ml:1-100](), [compiler/syntax/src/res_doc.ml](), [compiler/syntax/src/res_parens.ml:1-50]()

## Comment Processing System

ReScript preserves comments through a sophisticated tracking system that associates comments with AST nodes based on their locations:

```mermaid
graph TD
    A["res_comments_table.ml"] --> B["leading: Location -> Comment list"]
    A --> C["inside: Location -> Comment list"]
    A --> D["trailing: Location -> Comment list"]
    
    E["res_comment.ml<br/>Comment Types"] --> A
    F["res_printer.ml<br/>Comment Printing"] --> A
    
    B --> G["print_leading_comments"]
    C --> H["print_comments_inside"]
    D --> I["print_trailing_comments"]
    
    G --> J["Formatted Output"]
    H --> J
    I --> J
```

**Comment Association System**

The comment table maintains three types of associations:

- **Leading comments** - Comments that appear before an AST node
- **Inside comments** - Comments that appear within empty constructs (e.g., empty blocks)
- **Trailing comments** - Comments that appear after an AST node

Key functions for comment processing:

- `attach_comments_to_locations` - Associates parsed comments with AST locations [compiler/syntax/src/res_comments_table.ml:80-300]()
- `print_leading_comment` - Formats leading comments with proper spacing [compiler/syntax/src/res_printer.ml:179-210]()
- `print_trailing_comment` - Handles trailing comments and line breaks [compiler/syntax/src/res_printer.ml:149-177]()

Sources: [compiler/syntax/src/res_comments_table.ml:1-200](), [compiler/syntax/src/res_comment.ml](), [compiler/syntax/src/res_printer.ml:149-320]()

## JSX Processing

JSX syntax receives special handling through the `jsx_v4.ml` transformation system, which converts JSX elements into standard ReScript function calls:

```mermaid
graph LR
    A["JSX Syntax<br/><Comp prop={value} />"] --> B["jsx_v4.ml<br/>Transform"]
    B --> C["Function Call<br/>React.createElement"]
    
    D["jsx_common.ml<br/>Shared Utilities"] --> B
    E["ast_mapper.ml<br/>AST Transformation"] --> B
    
    F["JSX Props"] --> G["Labeled Arguments"]
    H["JSX Children"] --> I["Children Array"]
    
    G --> C
    I --> C
```

**JSX Transformation Pipeline**

The JSX transformation handles several aspects:

- **Component naming** - Converts JSX tag names to module references [compiler/syntax/src/jsx_v4.ml:96-108]()
- **Props processing** - Transforms JSX props into labeled function arguments [compiler/syntax/src/jsx_v4.ml:220-245]()
- **Children handling** - Converts JSX children into appropriate data structures [compiler/ml/ast_mapper_from0.ml:313-330]()

Key transformation functions:

- `modified_binding` - Processes React component bindings [compiler/syntax/src/jsx_v4.ml:415-498]()
- `recursively_transform_named_args_for_make` - Extracts component props [compiler/syntax/src/jsx_v4.ml:247-342]()
- `make_props_record_type` - Generates prop type definitions [compiler/syntax/src/jsx_v4.ml:220-231]()

Sources: [compiler/syntax/src/jsx_v4.ml:1-100](), [compiler/syntax/src/jsx_common.ml](), [compiler/ml/ast_mapper_from0.ml:313-370]()

## Parentheses and Precedence Logic

The `res_parens.ml` module determines when parentheses are needed to maintain correct precedence and readability:

```mermaid
graph TB
    A["Expression AST"] --> B["res_parens.ml"]
    B --> C["Precedence Analysis"]
    B --> D["Context Analysis"]
    
    C --> E["operator_precedence"]
    D --> F["Context Types<br/>(call, binary, unary)"]
    
    E --> G["Parenthesization Decision"]
    F --> G
    
    G --> H["Parenthesized | Braced | Nothing"]
```

**Parentheses Logic System**

The system defines different parenthesization contexts:

- `call_expr` - Determines parentheses for function call arguments [compiler/syntax/src/res_parens.ml:28-60]()
- `binary_expr_operand` - Handles binary expression operands [compiler/syntax/src/res_parens.ml:113-137]()
- `unary_expr_operand` - Manages unary expression operands [compiler/syntax/src/res_parens.ml:79-111]()

The precedence system uses integer values to determine operator precedence:

- Assignment (`:=`) - precedence 1
- Logical OR (`||`) - precedence 2  
- Logical AND (`&&`) - precedence 3
- Arithmetic operators - precedences 8-9
- Access operators (`#`, `##`, `->`) - precedence 11

Sources: [compiler/syntax/src/res_parens.ml:1-400](), [compiler/syntax/src/res_parsetree_viewer.ml:265-278]()

## Key Data Structures

The language processing system uses several important data structures:

| Structure | Purpose | Location |
|-----------|---------|----------|
| `Parsetree.expression` | Core expression AST nodes | [compiler/ml/parsetree.ml:210-290]() |
| `Parsetree.core_type` | Type expression representations | [compiler/ml/parsetree.ml:70-129]() |
| `CommentTable.t` | Comment-to-location associations | [compiler/syntax/src/res_comments_table.ml:5-16]() |
| `fun_param_kind` | Function parameter classifications | [compiler/syntax/src/res_parsetree_viewer.ml:144-151]() |
| `callback_style` | Function formatting styles | [compiler/syntax/src/res_printer.ml:10-19]() |

### Processing Flow Control

The language processing pipeline uses several control mechanisms:

- **Error recovery** - `Recover` module provides default AST nodes when parsing fails [compiler/syntax/src/res_core.ml:19-54]()
- **State management** - Pretty printer maintains formatting state [compiler/syntax/src/res_printer.ml:566-576]()
- **Breadcrumb tracking** - Parser maintains context for error reporting [compiler/syntax/src/res_core.ml:45-53]()

Sources: [compiler/ml/parsetree.ml:1-500](), [compiler/syntax/src/res_comments_table.ml:1-50](), [compiler/syntax/src/res_printer.ml:566-586]()

---

