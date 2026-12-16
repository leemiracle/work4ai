<!-- source: DeepWiki mcp.deepwiki.com · repo SanderMertens/flecs · page 8 Flecs Script · fetched 2026-11-12 -->

# Flecs Script

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/FlecsScript.md
- docs/FlecsScriptTutorial.md
- examples/script/expressions.flecs
- src/addons/script/expr/visit.h
- src/addons/script/expr/visit_refs.c
- src/addons/script/parser.c
- src/addons/script/script.c
- src/addons/script/script.h
- src/addons/script/template.c
- src/addons/script/visit_check.c
- src/addons/script/visit_eval.c
- src/addons/script/visit_eval.h
- test/script/project.json
- test/script/src/Error.c
- test/script/src/Eval.c
- test/script/src/Refs.c
- test/script/src/Template.c
- test/script/src/main.c

</details>



Flecs Script is a declarative domain-specific language (DSL) for defining entities, components, hierarchies, and scenes in Flecs. It provides a text-based format for creating ECS data structures without writing C/C++ code, enabling rapid prototyping, data-driven design, and runtime entity creation. The script system includes an expression language for computed values, templates for parameterized entity blueprints, and a visitor-based execution model.

**Scope:** This page provides a high-level overview of the script language, templates, expressions, and the internal parser/evaluator. For detailed technical specifications, refer to the child pages linked in each section.

## Script Execution Pipeline

Flecs Script follows a multi-stage pipeline from text to ECS entities. The main entry point `ecs_script_run` [src/addons/script/script.c:316-335]() orchestrates this flow:

```mermaid
graph LR
    ScriptText["Script Text<br/>(const char*)"]
    Tokenizer["flecs_token()<br/>src/addons/parser/tokenizer.c"]
    Parser["flecs_script_stmt()<br/>src/addons/script/parser.c"]
    AST["ecs_script_impl_t<br/>AST Representation"]
    Validator["flecs_script_check_scope()<br/>src/addons/script/visit_check.c"]
    Evaluator["flecs_script_eval_scope()<br/>src/addons/script/visit_eval.c"]
    Entities["ecs_entity_t[]<br/>Created Entities"]
    
    ScriptText --> Tokenizer
    Tokenizer --> Parser
    Parser --> AST
    AST --> Validator
    Validator --> Evaluator
    Evaluator --> Entities
```

**Pipeline Stages:**
1.  **Tokenization**: `flecs_token` scans text into tokens like `EcsTokIdentifier` or `EcsTokScopeOpen`.
2.  **Parsing**: `flecs_script_stmt` [src/addons/script/parser.c:159-161]() builds AST nodes from tokens, such as `ecs_script_entity_t` [src/addons/script/ast.h:46-56]().
3.  **Validation**: `flecs_script_check_scope` [src/addons/script/visit_check.c:97-128]() validates references and type compatibility before execution.
4.  **Evaluation**: `flecs_script_eval_scope` [src/addons/script/visit_eval.c:567-607]() executes the AST, calling world operations like `ecs_new` and `ecs_set_id`.

Sources: [src/addons/script/script.c:316-335](), [src/addons/script/visit_eval.c:1-100](), [src/addons/script/parser.c:52-102]()

## Script Language
The Flecs Script language provides a concise syntax for describing ECS data. It supports named and anonymous entities, nested hierarchies using `{}` scopes, and component assignments using the `Identifier: {value}` syntax. It also includes control flow constructs like `if` and `for` to enable procedural generation of scenes.

For details on syntax, entity declarations, and control flow, see [Script Language](#8.1).

Sources: [docs/FlecsScript.md:37-170](), [src/addons/script/parser.c:313-431]()

## Templates
Templates are parameterized entity blueprints that can be instantiated with different property values. They allow for the definition of complex entity structures that react to changes in their input properties. When a template property is updated, Flecs Script can re-evaluate the template body to update the resulting entity hierarchy.

For details on `prop`/`mut` variables and instantiation, see [Templates](#8.2).

Sources: [src/addons/script/template.c:79-156](), [test/script/src/Template.c:65-95]()

## Expression System
The expression system allows scripts to compute values dynamically. It supports standard arithmetic, logical, and bitwise operators, as well as member access and array indexing. The system includes a type inference engine and a constant folder to optimize expressions at parse time.

For details on operators, type inference, and swizzling, see [Expression System](#8.3).

Sources: [src/addons/script/expr/ast.h:11-122](), [docs/FlecsScript.md:296-310]()

## Parser and Evaluator
The parser converts script text into an Abstract Syntax Tree (AST) using a recursive descent approach. The evaluator then traverses this AST using a visitor pattern. The system separates the "check" phase (validation) from the "eval" phase (execution) to ensure scripts are safe to run against the world.

For details on tokenization, AST generation, and the visitor implementation, see [Parser and Evaluator](#8.4).

Sources: [src/addons/script/visit_eval.c:1579-1727](), [src/addons/script/visit_check.c:1-174]()

## Internal Data Structures

The `ecs_script_impl_t` [src/addons/script/script.h:64-76]() represents the internal state of a parsed script, containing the root scope and an allocator for AST nodes.

| Struct | Purpose |
| :--- | :--- |
| `ecs_script_node_t` | Base structure for all AST nodes [src/addons/script/ast.h:20-23](). |
| `ecs_script_scope_t` | Represents a block of statements within `{}` [src/addons/script/ast.h:37-44](). |
| `ecs_script_eval_visitor_t` | The runtime context used during script evaluation [src/addons/script/visit_eval.h:12-25](). |
| `ecs_script_runtime_t` | Holds evaluation state like the `with` and `using` stacks [src/addons/script/script.h:94-111](). |

```mermaid
graph TB
    subgraph "AST Node Hierarchy"
        Base["ecs_script_node_t"]
        Entity["ecs_script_entity_t"]
        Comp["ecs_script_component_t"]
        Template["ecs_script_template_node_t"]
        
        Base --> Entity
        Base --> Comp
        Base --> Template
    end

    subgraph "Evaluation Context"
        Visitor["ecs_script_eval_visitor_t"]
        Runtime["ecs_script_runtime_t"]
        Vars["ecs_script_vars_t"]
        
        Visitor --> Runtime
        Visitor --> Vars
    end
```

Sources: [src/addons/script/ast.h:1-140](), [src/addons/script/script.h:1-219]()

---

