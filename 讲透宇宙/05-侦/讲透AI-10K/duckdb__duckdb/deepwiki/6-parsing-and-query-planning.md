<!-- source: DeepWiki mcp.deepwiki.com · repo duckdb/duckdb · page 6 Parsing and Query Planning · fetched 2026-11-19 -->

# Parsing and Query Planning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/patches/extensions/ducklake/0028-nested-schema-capability-error.patch](.github/patches/extensions/ducklake/0028-nested-schema-capability-error.patch)
- [.github/patches/extensions/quack/0003-nested-schema-capability.patch](.github/patches/extensions/quack/0003-nested-schema-capability.patch)
- [extension/autocomplete/autocomplete_extension.cpp](extension/autocomplete/autocomplete_extension.cpp)
- [src/catalog/catalog.cpp](src/catalog/catalog.cpp)
- [src/catalog/catalog_entry/column_dependency_manager.cpp](src/catalog/catalog_entry/column_dependency_manager.cpp)
- [src/catalog/catalog_entry/duck_schema_entry.cpp](src/catalog/catalog_entry/duck_schema_entry.cpp)
- [src/catalog/catalog_entry/duck_table_entry.cpp](src/catalog/catalog_entry/duck_table_entry.cpp)
- [src/catalog/catalog_entry/schema_catalog_entry.cpp](src/catalog/catalog_entry/schema_catalog_entry.cpp)
- [src/catalog/catalog_entry/table_catalog_entry.cpp](src/catalog/catalog_entry/table_catalog_entry.cpp)
- [src/catalog/catalog_search_path.cpp](src/catalog/catalog_search_path.cpp)
- [src/catalog/duck_catalog.cpp](src/catalog/duck_catalog.cpp)
- [src/execution/operator/schema/physical_drop.cpp](src/execution/operator/schema/physical_drop.cpp)
- [src/include/duckdb/catalog/catalog.hpp](src/include/duckdb/catalog/catalog.hpp)
- [src/include/duckdb/catalog/catalog_entry/column_dependency_manager.hpp](src/include/duckdb/catalog/catalog_entry/column_dependency_manager.hpp)
- [src/include/duckdb/catalog/catalog_entry/duck_schema_entry.hpp](src/include/duckdb/catalog/catalog_entry/duck_schema_entry.hpp)
- [src/include/duckdb/catalog/catalog_entry/duck_table_entry.hpp](src/include/duckdb/catalog/catalog_entry/duck_table_entry.hpp)
- [src/include/duckdb/catalog/catalog_entry/schema_catalog_entry.hpp](src/include/duckdb/catalog/catalog_entry/schema_catalog_entry.hpp)
- [src/include/duckdb/catalog/catalog_entry/table_catalog_entry.hpp](src/include/duckdb/catalog/catalog_entry/table_catalog_entry.hpp)
- [src/include/duckdb/catalog/catalog_search_path.hpp](src/include/duckdb/catalog/catalog_search_path.hpp)
- [src/include/duckdb/catalog/duck_catalog.hpp](src/include/duckdb/catalog/duck_catalog.hpp)
- [src/include/duckdb/main/parse_iterator.hpp](src/include/duckdb/main/parse_iterator.hpp)
- [src/include/duckdb/optimizer/remote_pushdown_optimizer.hpp](src/include/duckdb/optimizer/remote_pushdown_optimizer.hpp)
- [src/include/duckdb/parser/column_definition.hpp](src/include/duckdb/parser/column_definition.hpp)
- [src/include/duckdb/parser/grammar_extension.hpp](src/include/duckdb/parser/grammar_extension.hpp)
- [src/include/duckdb/parser/parsed_data/alter_table_info.hpp](src/include/duckdb/parser/parsed_data/alter_table_info.hpp)
- [src/include/duckdb/parser/parser.hpp](src/include/duckdb/parser/parser.hpp)
- [src/include/duckdb/parser/parser_options.hpp](src/include/duckdb/parser/parser_options.hpp)
- [src/include/duckdb/parser/peg/ast/column_constraints.hpp](src/include/duckdb/parser/peg/ast/column_constraints.hpp)
- [src/include/duckdb/parser/peg/ast/generated_column_definition.hpp](src/include/duckdb/parser/peg/ast/generated_column_definition.hpp)
- [src/include/duckdb/parser/peg/ast/sequence_option.hpp](src/include/duckdb/parser/peg/ast/sequence_option.hpp)
- [src/include/duckdb/parser/peg/autocomplete_catalog_provider.hpp](src/include/duckdb/parser/peg/autocomplete_catalog_provider.hpp)
- [src/include/duckdb/parser/peg/compiled_grammar.hpp](src/include/duckdb/parser/peg/compiled_grammar.hpp)
- [src/include/duckdb/parser/peg/matcher.hpp](src/include/duckdb/parser/peg/matcher.hpp)
- [src/include/duckdb/parser/peg/matcher/choice_matcher.hpp](src/include/duckdb/parser/peg/matcher/choice_matcher.hpp)
- [src/include/duckdb/parser/peg/matcher/list_matcher.hpp](src/include/duckdb/parser/peg/matcher/list_matcher.hpp)
- [src/include/duckdb/parser/peg/matcher/optional_matcher.hpp](src/include/duckdb/parser/peg/matcher/optional_matcher.hpp)
- [src/include/duckdb/parser/peg/matcher/repeat_matcher.hpp](src/include/duckdb/parser/peg/matcher/repeat_matcher.hpp)
- [src/include/duckdb/parser/peg/matcher_factory.hpp](src/include/duckdb/parser/peg/matcher_factory.hpp)
- [src/include/duckdb/parser/peg/matcher_stack.hpp](src/include/duckdb/parser/peg/matcher_stack.hpp)
- [src/include/duckdb/parser/peg/parsed_grammar.hpp](src/include/duckdb/parser/peg/parsed_grammar.hpp)
- [src/include/duckdb/parser/peg/peg_parser.hpp](src/include/duckdb/parser/peg/peg_parser.hpp)
- [src/include/duckdb/parser/peg/transformer/parse_result.hpp](src/include/duckdb/parser/peg/transformer/parse_result.hpp)
- [src/include/duckdb/planner/bind_context.hpp](src/include/duckdb/planner/bind_context.hpp)
- [src/include/duckdb/planner/binder.hpp](src/include/duckdb/planner/binder.hpp)
- [src/include/duckdb/planner/table_binding.hpp](src/include/duckdb/planner/table_binding.hpp)
- [src/include/duckdb/planner/tableref/bound_joinref.hpp](src/include/duckdb/planner/tableref/bound_joinref.hpp)
- [src/include/duckdb/storage/serialization/parse_info.json](src/include/duckdb/storage/serialization/parse_info.json)
- [src/main/parse_iterator.cpp](src/main/parse_iterator.cpp)
- [src/main/parser_context.cpp](src/main/parser_context.cpp)
- [src/optimizer/remote_pushdown_optimizer.cpp](src/optimizer/remote_pushdown_optimizer.cpp)
- [src/parser/column_definition.cpp](src/parser/column_definition.cpp)
- [src/parser/parsed_data/alter_table_info.cpp](src/parser/parsed_data/alter_table_info.cpp)
- [src/parser/parser.cpp](src/parser/parser.cpp)
- [src/parser/peg/CMakeLists.txt](src/parser/peg/CMakeLists.txt)
- [src/parser/peg/autocomplete_core.cpp](src/parser/peg/autocomplete_core.cpp)
- [src/parser/peg/compiled_grammar.cpp](src/parser/peg/compiled_grammar.cpp)
- [src/parser/peg/matcher.cpp](src/parser/peg/matcher.cpp)
- [src/parser/peg/matcher_factory.cpp](src/parser/peg/matcher_factory.cpp)
- [src/parser/peg/matcher_process.cpp](src/parser/peg/matcher_process.cpp)
- [src/parser/peg/matcher_stack.cpp](src/parser/peg/matcher_stack.cpp)
- [src/parser/peg/parsed_grammar.cpp](src/parser/peg/parsed_grammar.cpp)
- [src/parser/peg/peg_parser.cpp](src/parser/peg/peg_parser.cpp)
- [src/parser/peg/transformer/peg_transformer.cpp](src/parser/peg/transformer/peg_transformer.cpp)
- [src/parser/peg/transformer/transform_pivot.cpp](src/parser/peg/transformer/transform_pivot.cpp)
- [src/planner/bind_context.cpp](src/planner/bind_context.cpp)
- [src/planner/binder.cpp](src/planner/binder.cpp)
- [src/planner/binder/statement/bind_create.cpp](src/planner/binder/statement/bind_create.cpp)
- [src/planner/binder/statement/bind_create_table.cpp](src/planner/binder/statement/bind_create_table.cpp)
- [src/planner/binder/statement/bind_delete.cpp](src/planner/binder/statement/bind_delete.cpp)
- [src/planner/binder/statement/bind_drop.cpp](src/planner/binder/statement/bind_drop.cpp)
- [src/planner/binder/statement/bind_insert.cpp](src/planner/binder/statement/bind_insert.cpp)
- [src/planner/binder/statement/bind_update.cpp](src/planner/binder/statement/bind_update.cpp)
- [src/planner/binder/tableref/bind_basetableref.cpp](src/planner/binder/tableref/bind_basetableref.cpp)
- [src/planner/binder/tableref/bind_joinref.cpp](src/planner/binder/tableref/bind_joinref.cpp)
- [src/planner/table_binding.cpp](src/planner/table_binding.cpp)
- [src/storage/serialization/serialize_parse_info.cpp](src/storage/serialization/serialize_parse_info.cpp)
- [test/api/test_grammar_extension.cpp](test/api/test_grammar_extension.cpp)
- [test/api/test_nested_schema_capability.cpp](test/api/test_nested_schema_capability.cpp)
- [test/sql/catalog/view/deferred_binding.test](test/sql/catalog/view/deferred_binding.test)
- [test/sql/generated_columns/virtual/circular_dependency_stresstest.test](test/sql/generated_columns/virtual/circular_dependency_stresstest.test)

</details>



This page outlines how DuckDB turns SQL text into bound statements and logical plans. It focuses on the connections between parsing, binding, name resolution, catalog lookup, and planning; detailed subsystem documentation is linked below. For the next phase, see [Query Optimization](#9); for execution, see [Query Execution](#8).

Sources: [src/parser/parser.cpp:27-51](), [src/planner/binder.cpp:78-141]()

## Overview

At a high level, SQL is parsed into statement and query structures, then `Binder` resolves references and dispatches binding by statement type. Binding uses catalog and context information to produce bound representations used in planning. The supplied code excerpts show the parser’s built-in compiled grammar setup and the binder’s statement dispatch; they do not show the complete logical-plan construction path.

For details on the PEG grammar and parser implementation, see [PEG Parser](#6.1). For name resolution and binding contexts, see [Binder System](#6.2) and [Expression Binding](#6.3). Related topics include [CREATE and DML Statement Binding](#6.4), [Catalog Management](#6.5), and [Subquery and Join Planning](#6.6).

Sources: [src/parser/parser.cpp:33-51](), [src/planner/binder.cpp:78-141](), [src/include/duckdb/planner/binder.hpp:28-35]()

### From SQL text to bound statement

The parser provides `Parser::GetBuiltinParser()`, which constructs a parser using `ParserOptions::Builtin()` and its default compiled grammar. The binder’s `Bind(SQLStatement &)` dispatches on statement type, including `SELECT`, DML, DDL, transaction, and other statement forms. These are separate stages: parsing establishes SQL structure, while binding interprets that structure against query and catalog context.

Sources: [src/parser/parser.cpp:33-51](), [src/planner/binder.cpp:78-141]()

**Diagram: Parsing and binding mapped to code entities**

```mermaid
flowchart LR
    Input["SQL text"] --> Parser["Parser::GetBuiltinParser"]
    Parser --> Grammar["CompiledGrammar::DefaultGrammar"]
    Grammar --> Parsed["SQLStatement"]
    Parsed --> Bind["Binder::Bind"]
    Bind --> Bound["BoundStatement"]
```

Sources: [src/parser/parser.cpp:33-51](), [src/planner/binder.cpp:78-141]()

### Name resolution and planning context

`Binder` owns a `BindContext` and can be created with a parent binder. When a parent exists, the constructor shares query-wide `GlobalBinderState`, inherits the entry retriever, and carries selected bindings into the child binder. This structure supports binding across nested query scopes. Table-reference binding dispatches by reference type, while catalog lookup and search-path logic support resolution of qualified names.

The binder interface also includes `LogicalOperator` and bound-query types, connecting binding to logical planning. The excerpts provided here do not expose the complete sequence for constructing a logical plan, so that detail is left to the relevant child pages.

Sources: [src/planner/binder.cpp:55-76](), [src/planner/binder.cpp:144-164](), [src/include/duckdb/planner/binder.hpp:28-35](), [src/planner/binder/statement/bind_create.cpp:71-110]()

**Diagram: Name resolution mapped to code entities**

```mermaid
flowchart LR
    Ref["BaseTableRef"] --> Binder["Binder::Bind"]
    Binder --> CTE["GetCTEBinding"]
    Binder --> Replacement["BindWithReplacementScan"]
    Binder --> Catalog["Catalog::GetCatalogEntry"]
    Catalog --> Search["CatalogSearchPath"]
    Binder --> Context["BindContext"]
```

Sources: [src/planner/binder/tableref/bind_basetableref.cpp:48-109](), [src/planner/binder/tableref/bind_basetableref.cpp:146-167](), [src/catalog/catalog.cpp:85-123](), [src/include/duckdb/planner/binder.hpp:28-35]()

## 6.1. PEG Parser

DuckDB’s `Parser` uses a compiled grammar; `ParserOptions::Builtin()` selects `CompiledGrammar::DefaultGrammar()`. The parser implementation also includes UTF-8 validation and handling for Unicode whitespace, keeping input normalization and syntax parsing within the parser layer.

For details on grammar files, grammar generation, matchers, transformers, formatting, and autocomplete, see [PEG Parser](#6.1).

Sources: [src/parser/parser.cpp:33-51](), [src/parser/parser.cpp:80-102]()

## 6.2. Binder System

`Binder` dispatches binding based on SQL statement type and query-node or table-reference type. Its state includes a `BindContext`, parent-binder relationship, entry retriever, and shared `GlobalBinderState`, which provides the scaffolding for query-scope-aware name resolution.

For details on table references, CTEs, replacement scans, search paths, and binding contexts, see [Binder System](#6.2).

Sources: [src/planner/binder.cpp:55-76](), [src/planner/binder.cpp:78-141](), [src/planner/binder.cpp:144-164](), [src/include/duckdb/planner/binder.hpp:209-217]()

## 6.3. Expression Binding

The binder interface references `ExpressionBinder`, and the planner’s binding code uses specialized binders for particular tasks. For example, the provided CREATE-table binding code uses `CheckBinder` and `ConstantBinder` while binding constraints and expressions. Expression binding turns parsed expressions into bound expressions suitable for later planning.

For details on the expression binder hierarchy, function overload resolution, column references, aggregates, windows, operators, and subqueries, see [Expression Binding](#6.3).

Sources: [src/include/duckdb/planner/binder.hpp:46-53](), [src/planner/binder/statement/bind_create_table.cpp:1-9](), [src/planner/binder/statement/bind_create_table.cpp:89-105]()

## 6.4. CREATE and DML Statement Binding

The binder dispatches CREATE, INSERT, UPDATE, DELETE, and MERGE statements to their statement-specific binding paths. The supplied CREATE and INSERT excerpts show binding code involving constraints, table metadata, insert-column counts, defaults, and logical operators.

For details on CREATE and DML binding, including other statement forms and their validation, see [CREATE and DML Statement Binding](#6.4).

Sources: [src/planner/binder.cpp:78-96](), [src/planner/binder.cpp:126-132](), [src/planner/binder/statement/bind_create_table.cpp:89-155](), [src/planner/binder/statement/bind_insert.cpp:47-103]()

## 6.5. Catalog Management

Catalog lookup participates in name resolution. `Catalog::GetCatalogEntry` handles special temporary and system catalogs and otherwise consults the database manager; binder code also examines catalog and schema qualification and the search path.

For details on catalog entries, schema and table lookup, dependencies, and search-path behavior, see [Catalog Management](#6.5).

Sources: [src/catalog/catalog.cpp:85-123](), [src/planner/binder/statement/bind_create.cpp:71-110](), [src/planner/binder/tableref/bind_basetableref.cpp:121-144]()

## 6.6. Subquery and Join Planning

The binder’s table-reference dispatch distinguishes joins and subqueries, and binder state supports parent scopes and correlated-column information. These are key interfaces between binding nested query structures and subsequent logical planning. The supplied excerpts do not show the detailed transformations or logical operator construction.

For details on subquery flattening, correlated expressions, join planning, lateral joins, and recursive CTEs, see [Subquery and Join Planning](#6.6).

Sources: [src/planner/binder.cpp:144-164](), [src/include/duckdb/planner/binder.hpp:127-144](), [src/include/duckdb/planner/binder.hpp:28-35]()

---

