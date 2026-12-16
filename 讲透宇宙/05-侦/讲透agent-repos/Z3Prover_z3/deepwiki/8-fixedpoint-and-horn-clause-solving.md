<!-- source: DeepWiki mcp.deepwiki.com · repo Z3Prover/z3 · page 8 Fixedpoint and Horn Clause Solving · fetched 2026-11-19 -->

# Fixedpoint and Horn Clause Solving

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/api/api_datalog.cpp](src/api/api_datalog.cpp)
- [src/api/api_qe.cpp](src/api/api_qe.cpp)
- [src/math/polynomial/algebraic_params.pyg](src/math/polynomial/algebraic_params.pyg)
- [src/muz/base/dl_context.cpp](src/muz/base/dl_context.cpp)
- [src/muz/base/dl_context.h](src/muz/base/dl_context.h)
- [src/muz/base/fp_params.pyg](src/muz/base/fp_params.pyg)
- [src/muz/base/rule_properties.cpp](src/muz/base/rule_properties.cpp)
- [src/muz/base/rule_properties.h](src/muz/base/rule_properties.h)
- [src/muz/fp/dl_cmds.cpp](src/muz/fp/dl_cmds.cpp)
- [src/muz/fp/horn_tactic.cpp](src/muz/fp/horn_tactic.cpp)
- [src/muz/rel/dl_base.cpp](src/muz/rel/dl_base.cpp)
- [src/muz/rel/dl_base.h](src/muz/rel/dl_base.h)
- [src/muz/rel/dl_compiler.cpp](src/muz/rel/dl_compiler.cpp)
- [src/muz/rel/dl_compiler.h](src/muz/rel/dl_compiler.h)
- [src/muz/rel/dl_finite_product_relation.cpp](src/muz/rel/dl_finite_product_relation.cpp)
- [src/muz/rel/dl_instruction.cpp](src/muz/rel/dl_instruction.cpp)
- [src/muz/rel/dl_instruction.h](src/muz/rel/dl_instruction.h)
- [src/muz/rel/dl_relation_manager.cpp](src/muz/rel/dl_relation_manager.cpp)
- [src/muz/rel/dl_relation_manager.h](src/muz/rel/dl_relation_manager.h)
- [src/muz/rel/dl_table.cpp](src/muz/rel/dl_table.cpp)
- [src/muz/rel/dl_table.h](src/muz/rel/dl_table.h)
- [src/muz/rel/dl_table_relation.cpp](src/muz/rel/dl_table_relation.cpp)
- [src/muz/rel/dl_table_relation.h](src/muz/rel/dl_table_relation.h)
- [src/muz/rel/rel_context.cpp](src/muz/rel/rel_context.cpp)
- [src/muz/rel/rel_context.h](src/muz/rel/rel_context.h)
- [src/muz/spacer/spacer_context.cpp](src/muz/spacer/spacer_context.cpp)
- [src/muz/spacer/spacer_context.h](src/muz/spacer/spacer_context.h)
- [src/muz/spacer/spacer_generalizers.cpp](src/muz/spacer/spacer_generalizers.cpp)
- [src/muz/spacer/spacer_generalizers.h](src/muz/spacer/spacer_generalizers.h)
- [src/muz/spacer/spacer_pdr.cpp](src/muz/spacer/spacer_pdr.cpp)
- [src/muz/spacer/spacer_pdr.h](src/muz/spacer/spacer_pdr.h)
- [src/muz/spacer/spacer_quant_generalizer.cpp](src/muz/spacer/spacer_quant_generalizer.cpp)
- [src/muz/spacer/spacer_util.cpp](src/muz/spacer/spacer_util.cpp)
- [src/muz/spacer/spacer_util.h](src/muz/spacer/spacer_util.h)
- [src/solver/parallel_params.pyg](src/solver/parallel_params.pyg)

</details>



This section covers Z3's fixedpoint engine and its specialized solvers for Constrained Horn Clauses (CHC). The engine, primarily housed within the `muz` (mu-Z) directory, provides infrastructure for Datalog-style relational reasoning and modern property-directed reachability (PDR) algorithms.

## Overview

Z3's fixedpoint capabilities are centered around the `datalog::context` class, which manages rules, relations, and the transformation pipeline. It serves as the entry point for both traditional Datalog queries and complex CHC solving using the SPACER engine.

### System Architecture
The following diagram illustrates the relationship between the fixedpoint context, the rule management system, and the underlying solvers.

```mermaid
graph TD
    subgraph "Fixedpoint Infrastructure"
        DC["datalog::context"]
        RM["rule_manager"]
        RT["rule_transformer"]
        RS["rule_set"]
    end

    subgraph "Solving Engines"
        SPACER["spacer::context"]
        REL["rel_context_base"]
    end

    DC["datalog::context"] --> RM["rule_manager"]
    DC["datalog::context"] --> RT["rule_transformer"]
    RT["rule_transformer"] --> RS["rule_set"]
    DC["datalog::context"] --> SPACER["spacer::context"]
    DC["datalog::context"] --> REL["rel_context_base"]

    linkStyle 0,1,2,3,4 stroke-width:2px;
```
Sources: [src/muz/base/dl_context.h:132-201](), [src/muz/base/dl_rule.h:51-61](), [src/muz/spacer/spacer_context.h:43-58]()

## Datalog and Fixedpoint Engine

The Datalog engine provides the foundation for relational reasoning. It processes Horn clauses of the form `Head :- Body`, where the head is a predicate and the body consists of a conjunction of predicates and constraints.

*   **Context Management**: `datalog::context` coordinates the registration of predicates, addition of rules, and execution of queries [src/muz/base/dl_context.cpp:201-226](). It maintains a `trail_stack` for backtracking [src/muz/base/dl_context.h:177]().
*   **Rule Representation**: Rules are managed by `datalog::rule_manager` and stored in `datalog::rule_set` [src/muz/base/dl_context.h:173-184](). Properties of rules, such as monotonicity and sort checks, are analyzed by `rule_properties` [src/muz/base/rule_properties.cpp:29-32]().
*   **Transformations**: Before solving, rules undergo various transformations (e.g., slicing, inlining, and NNF conversion) handled by the `rule_transformer` [src/muz/base/dl_context.h:176]().
*   **Relation Backends**: For finite domains, Z3 uses specialized relation representations like `sparse_table`, `hashtable_table`, and `bitvector_table` [src/muz/rel/rel_context.cpp:107-109](). These are orchestrated by the `relation_manager` [src/muz/rel/dl_relation_manager.cpp:85-95]().
*   **Compilation**: The engine can compile rules into a custom instruction set for efficient execution [src/muz/rel/dl_compiler.cpp:39-51]().

For details, see [Datalog and Fixedpoint Engine](#8.1).

Sources: [src/muz/base/dl_context.cpp:201-226](), [src/muz/base/dl_context.h:173-184](), [src/muz/rel/rel_context.cpp:107-109](), [src/muz/rel/dl_compiler.cpp:39-51](), [src/muz/base/rule_properties.cpp:29-32]()

## SPACER: Property-Directed Reachability

SPACER is Z3's primary solver for Constrained Horn Clauses over infinite domains (e.g., Arithmetic, Arrays). It implements a variant of the Property-Directed Reachability (PDR) algorithm, also known as IC3.

### SPACER Search Context
The core of SPACER's search is the Proof Obligation (POB) system and Predicate Transformers.

```mermaid
graph LR
    subgraph "SPACER Search State"
        SC["spacer::context"]
        POB["spacer::pob"]
        PT["pred_transformer"]
        LEM["spacer::lemma"]
    end

    SC["spacer::context"] --> PT["pred_transformer"]
    PT["pred_transformer"] --> LEM["spacer::lemma"]
    SC["spacer::context"] --> POB["spacer::pob"]
    POB["spacer::pob"] --> PT["pred_transformer"]
```
Sources: [src/muz/spacer/spacer_context.h:58-70](), [src/muz/spacer/spacer_context.h:214-232]()

*   **spacer::context**: Orchestrates the PDR search, managing predicate transformers for each relation and maintaining the search queue [src/muz/spacer/spacer_context.cpp:49-57]().
*   **Proof Obligations (POBs)**: Represent reachability targets that SPACER attempts to block or prove reachable. They track levels, depths, and parent-child relationships in the search tree [src/muz/spacer/spacer_context.cpp:63-81]().
*   **Lemmas and Generalization**: When a state is found to be unreachable, SPACER generates a `lemma` [src/muz/spacer/spacer_context.h:121-148](). It uses generalizers like `lemma_quantifier_generalizer` to find candidates for existential abstraction [src/muz/spacer/spacer_quant_generalizer.cpp:132-136]().
*   **Model-Based Projection (MBP)**: Used to eliminate variables during the search, often utilizing theory-specific projection like `qe_project_spacer` [src/muz/spacer/spacer_util.cpp:166-180]().

For details, see [SPACER: Property-Directed Reachability](#8.2).

Sources: [src/muz/spacer/spacer_context.cpp:63-81](), [src/muz/spacer/spacer_context.h:121-148](), [src/muz/spacer/spacer_util.cpp:166-180](), [src/muz/spacer/spacer_quant_generalizer.cpp:132-136]()

## Interface and Commands

Fixedpoint solving is exposed via the SMT-LIB 2 interface through specialized commands and tactics.

| Command/Class | Role | File Reference |
| :--- | :--- | :--- |
| `(rule ...)` | Adds a Horn clause to the current context | [src/api/api_datalog.cpp:103-105]() |
| `(query ...)` | Initiates a search for a predicate's reachability | [src/muz/rel/rel_context.cpp:128-132]() |
| `horn_tactic` | A tactic that converts goals into Horn clauses for solving | [src/muz/fp/horn_tactic.cpp:34-48]() |
| `fp_params` | Parameters governing fixedpoint engine behavior | [src/muz/base/dl_context.h:166-170]() |
| `fixedpoint_context` | API-level wrapper for the datalog context | [src/api/api_datalog.cpp:40-47]() |

Sources: [src/api/api_datalog.cpp:40-105](), [src/muz/fp/horn_tactic.cpp:34-48](), [src/muz/base/dl_context.h:166-170](), [src/muz/rel/rel_context.cpp:128-132]()

---

