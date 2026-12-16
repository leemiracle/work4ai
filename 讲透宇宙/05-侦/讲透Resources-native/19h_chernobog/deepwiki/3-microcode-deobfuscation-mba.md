<!-- source: DeepWiki mcp.deepwiki.com · repo 19h/chernobog · page 3 Microcode Deobfuscation (MBA) · fetched 2026-11-16 -->

# Microcode Deobfuscation (MBA)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/VMP_MBA_FAILURE_WITNESSES.md](docs/VMP_MBA_FAILURE_WITNESSES.md)
- [docs/VMP_MBA_FAILURE_WITNESSES_EVIDENCE.json](docs/VMP_MBA_FAILURE_WITNESSES_EVIDENCE.json)
- [src/deobf/analysis/arch_utils.cpp](src/deobf/analysis/arch_utils.cpp)
- [src/deobf/analysis/arch_utils.h](src/deobf/analysis/arch_utils.h)
- [src/deobf/analysis/ast.h](src/deobf/analysis/ast.h)
- [src/deobf/deobf_types.h](src/deobf/deobf_types.h)
- [src/deobf/handlers/ctree_indirect_call.cpp](src/deobf/handlers/ctree_indirect_call.cpp)
- [src/deobf/handlers/identity_call.cpp](src/deobf/handlers/identity_call.cpp)
- [src/deobf/handlers/mba_simplify.cpp](src/deobf/handlers/mba_simplify.cpp)
- [src/deobf/rules/rule_registry.cpp](src/deobf/rules/rule_registry.cpp)
- [src/deobf/rules/rule_registry.h](src/deobf/rules/rule_registry.h)
- [tests/verify_mba_failure_capture.py](tests/verify_mba_failure_capture.py)

</details>



This page provides a high-level overview of Chernobog's microcode deobfuscation (MBA) capabilities, focusing on rule-based simplification, the underlying Abstract Syntax Tree (AST) and pattern matching infrastructure, and the mechanisms for rule verification and diagnostics. Chernobog leverages Hex-Rays microcode to identify and simplify obfuscated expressions, particularly those involving Mixed Boolean-Arithmetic (MBA) transformations.

The deobfuscation process is driven by a set of predefined rules that match common obfuscation patterns in the microcode and replace them with simpler, semantically equivalent expressions. This page serves as a parent to more detailed discussions on specific components of this system.

## AST and Pattern Infrastructure

Chernobog employs an Abstract Syntax Tree (AST) representation for microcode expressions, enabling robust pattern matching and simplification. The `src/deobf/analysis/ast.h` and `src/deobf/analysis/ast_builder.h` files define the core structures for building and manipulating these ASTs.

The AST system represents microcode instructions as a tree, where `AstNode` objects represent operations (e.g., `m_add`, `m_xor`) and `AstLeaf` objects represent variables, registers, or constants. A crucial aspect is the `MopKey` identity, which allows for efficient comparison and hashing of microcode operands. Patterns are stored and matched using a `PatternStorage` mechanism, which optimizes the lookup of applicable rules. The system also supports "chain simplify" operations, where multiple rules can be applied sequentially to progressively simplify complex expressions. Utility functions in `mop_utils` assist in microcode operand manipulation, and construction bounds are in place to manage the complexity of AST generation.

For details, see [AST and Pattern Infrastructure](#3.1).

Sources:
- [src/deobf/analysis/ast.h:9-18]()
- [src/deobf/analysis/ast.h:44-45]()
- [src/deobf/analysis/ast.h:70-78]()
- [src/deobf/analysis/ast.h:98-117]()
- [src/deobf/rules/rule_registry.h:16-17]()

## Rule Registry and Rule Families

The `RuleRegistry` (defined in `src/deobf/rules/rule_registry.h`) is the central component for managing all MBA simplification rules. It acts as a singleton, ensuring a single, globally accessible instance for rule registration and lookup. Rules are categorized into families, such as `rules_add`, `rules_sub`, `rules_and`, `rules_or`, `rules_xor`, `rules_misc`, and `rules_predicate`, each targeting specific types of arithmetic or logical obfuscations.

Rules are registered automatically at static initialization using the `REGISTER_MBA_RULE` macro [src/deobf/rules/rule_registry.h:154-162](). Before matching, the registry must be initialized to build an efficient pattern index. The `mba_simplify` handler [src/deobf/handlers/mba_simplify.cpp:1-23]() is responsible for applying these rules to microcode. The `vm_mba` admission flag [src/deobf/deobf_types.h:59]() allows for opt-in VM-family MBA handlers, indicating specialized rules for virtual machine-based obfuscation.

The `RuleRegistry` also tracks statistics, including the number of registered, verified, and rejected rules, as well as the total and successful matches. This provides valuable insights into the effectiveness of the deobfuscation process.

### Rule Registry Initialization and Matching Flow

The following diagram illustrates the high-level flow of rule registration, initialization, and matching within the `RuleRegistry`.

```mermaid
graph TD
    A[Rule Definition] --> B{REGISTER_MBA_RULE Macro};
    B --> C[RuleRegistry::register_rule()];
    C --> D[std::vector<std::unique_ptr<PatternMatchingRule>> rules_];
    D --> E[RuleRegistry::initialize()];
    E --> F{RuleVerifier::verify()};
    F -- Verified --> G[PatternStorage::add_pattern_for_rule()];
    F -- Rejected --> H[rejected_rule_count_++];
    G --> I[RuleRegistry::find_match()];
    I --> J[minsn_to_ast()];
    J --> K[PatternStorage::get_matching_rules()];
    K --> L{MatchBindings};
    L -- Match Found --> M[RuleRegistry::MatchResult];
    M --> N[mba_simplify_handler_t::apply()];

    subgraph Rule Registration
        A -- "PatternMatchingRule" --> B;
        B -- "std::unique_ptr<PatternMatchingRule>" --> C;
        C -- "Adds rule to internal list" --> D;
    end

    subgraph Initialization
        E -- "Called once at plugin init" --> F;
        F -- "Semantic verification" --> G;
        G -- "Adds pattern to optimized storage" --> I;
    end

    subgraph Matching
        I -- "Input: minsn_t" --> J;
        J -- "Converts microcode to AST" --> K;
        K -- "Retrieves candidate rules" --> L;
        L -- "Attempts to bind operands" --> M;
        M -- "Returns best match" --> N;
    end
```
Sources:
- [src/deobf/rules/rule_registry.h:34-41]()
- [src/deobf/rules/rule_registry.h:50]()
- [src/deobf/rules/rule_registry.h:52-53]()
- [src/deobf/rules/rule_registry.h:154-162]()
- [src/deobf/rules/rule_registry.cpp:56-62]()
- [src/deobf/rules/rule_registry.cpp:106-126]()
- [src/deobf/handlers/mba_simplify.cpp:1-23]()
- [src/deobf/deobf_types.h:59]()

For details, see [Rule Registry and Rule Families](#3.2).

## Z3 Rule Verification

To ensure the correctness and semantic equivalence of simplification rules, Chernobog integrates with the Z3 SMT solver. The `RuleVerifier` class [src/deobf/rules/rule_verifier.h]() is responsible for symbolically executing both the original pattern and its proposed replacement using Z3. This process involves `verify_instance` and `verify_constant` checks, which confirm that the replacement yields the same results as the pattern across a range of inputs and bit widths.

The `z3_solver` acts as the symbolic executor, translating microcode ASTs into Z3 expressions and checking for equivalence. This rigorous verification process is critical for maintaining the integrity of the deobfuscation. A `catalog hexdsp harness` is used to test and validate the rules, ensuring that only semantically sound transformations are applied. Rules that fail verification are rejected and logged, preventing incorrect simplifications.

### Rule Verification Process

```mermaid
graph TD
    A[PatternMatchingRule] --> B{RuleVerifier::verify(pattern, replacement)};
    B --> C[Translate AST to Z3 Expressions];
    C --> D[z3_solver::check_equivalence()];
    D -- Equivalent --> E[RuleVerificationResult::Verified];
    D -- Not Equivalent --> F[RuleVerificationResult::Disproved];
    F --> G[rejected_rule_count_++];
    E --> H[verified_rule_count_++];
    H --> I[PatternStorage::add_pattern_for_rule()];

    subgraph Rule Verification
        B -- "Input: Pattern AST, Replacement AST" --> C;
        C -- "Uses z3_solver" --> D;
        D -- "Asserts (pattern == replacement)" --> E;
        D -- "Asserts (pattern != replacement)" --> F;
        F -- "Logs rejection details" --> G;
        E -- "Rule is admitted" --> H;
        H -- "Adds to pattern storage" --> I;
    end
```
Sources:
- [src/deobf/rules/rule_registry.cpp:114]()
- [src/deobf/rules/rule_registry.cpp:124]()
- [src/deobf/rules/rule_registry.cpp:131]()
- [src/deobf/rules/rule_registry.h:103-105]()
- [src/deobf/rules/rule_verifier.h]() (Implicit, as it's the core of verification)
- [src/deobf/handlers/mba_simplify.cpp:9]()

For details, see [Z3 Rule Verification](#3.3).

## MBA Diagnostics and Semantic Audits

Chernobog includes a comprehensive diagnostic system for MBA deobfuscation, managed by `mba_diagnostics`. This system tracks various metrics, including `counters` for different outcomes, `rejection reasons` for failed matches, and a `semantic-miss framework` to understand why rules might not apply or simplify as expected.

The diagnostics capture detailed information about each match attempt, including the `outcome` (e.g., `NoIndexedPattern`, `StructuralMismatch`, `ConstantConstraint`) and specific `rejection_detail` [src/deobf/rules/rule_registry.h:74-80](). This data is crucial for identifying areas where rules are insufficient or where new obfuscation patterns emerge. The system also performs `shift/nested-read audits` and records `failure witnesses` to provide concrete examples of problematic microcode. This allows developers to analyze and improve the rule set, ensuring high-quality deobfuscation. The `docs/VMP_MBA_FAILURE_WITNESSES_EVIDENCE.json` and `docs/VMP_MBA_FAILURE_WITNESSES.md` files provide detailed evidence and documentation of these diagnostic capabilities.

Sources:
- [src/deobf/rules/rule_registry.h:74-80]()
- [src/deobf/rules/rule_registry.cpp:200-201]()
- [src/deobf/handlers/mba_simplify.cpp:31-45]()
- [docs/VMP_MBA_FAILURE_WITNESSES_EVIDENCE.json]()
- [docs/VMP_MBA_FAILURE_WITNESSES.md]()

For details, see [MBA Diagnostics and Semantic Audits](#3.4).

---

