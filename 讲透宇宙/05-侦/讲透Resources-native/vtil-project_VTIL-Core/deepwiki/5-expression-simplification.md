<!-- source: DeepWiki mcp.deepwiki.com · repo vtil-project/VTIL-Core · page 5 Expression Simplification · fetched 2026-11-16 -->

# Expression Simplification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VTIL-SymEx/directives/directive.cpp](VTIL-SymEx/directives/directive.cpp)
- [VTIL-SymEx/directives/directive.hpp](VTIL-SymEx/directives/directive.hpp)
- [VTIL-SymEx/directives/fast_matcher.hpp](VTIL-SymEx/directives/fast_matcher.hpp)
- [VTIL-SymEx/directives/transformer.cpp](VTIL-SymEx/directives/transformer.cpp)
- [VTIL-SymEx/directives/transformer.hpp](VTIL-SymEx/directives/transformer.hpp)
- [VTIL-SymEx/simplifier/directives.hpp](VTIL-SymEx/simplifier/directives.hpp)
- [VTIL-SymEx/simplifier/simplifier.cpp](VTIL-SymEx/simplifier/simplifier.cpp)
- [VTIL-SymEx/simplifier/simplifier.hpp](VTIL-SymEx/simplifier/simplifier.hpp)

</details>



The VTIL expression simplification system is a rule-based optimization engine that transforms symbolic expressions into simpler, equivalent forms. This system is fundamental to VTIL's symbolic execution capabilities, reducing the complexity of mathematical expressions through pattern matching and algebraic simplification rules.

For information about symbolic expressions themselves, see [Symbolic Expressions and Variables](#4.1). For details on how simplified expressions are translated back to VTIL instructions, see [Expression Translation](#4.3).

## Core Architecture

The expression simplification system operates through a directive-based approach where transformation rules are defined as pattern-matching pairs. The system applies these rules recursively until no further simplifications are possible, using sophisticated caching and complexity analysis to ensure termination.

### System Overview

```mermaid
graph TD
    subgraph "Expression Input"
        EXP_INPUT["expression::reference"]
    end
    
    subgraph "Simplification Engine"
        CACHE["simplifier_state<br/>• LRU Cache<br/>• Signature Matching<br/>• Speculative Execution"]
        MAIN["simplify_expression_i()"]
        BOOL["simplify_boolean_expression()"]
        PRETTY["prettify_expression()"]
    end
    
    subgraph "Directive System"
        UNIVERSAL["universal_simplifiers<br/>• Identity rules<br/>• Constant folding<br/>• Operator conversion"]
        BOOLEAN["boolean_simplifiers<br/>• Vector boolean<br/>• Logic optimization"]
        PACK["pack_descriptors<br/>• Complex to simple<br/>• Instruction packing"]
        UNPACK["unpack_descriptors<br/>• Simple to complex<br/>• Instruction unpacking"]
        JOIN["join_descriptors<br/>• Complexity-based<br/>• Recursive merging"]
    end
    
    subgraph "Pattern Matching"
        MATCHER["fast_match()"]
        TRANSFORMER["transform()"]
        TRANSLATOR["translate()"]
    end
    
    EXP_INPUT --> CACHE
    CACHE --> MAIN
    MAIN --> BOOL
    MAIN --> PRETTY
    MAIN --> UNIVERSAL
    MAIN --> BOOLEAN
    MAIN --> PACK
    MAIN --> UNPACK
    MAIN --> JOIN
    
    UNIVERSAL --> MATCHER
    BOOLEAN --> MATCHER
    PACK --> MATCHER
    UNPACK --> MATCHER
    JOIN --> MATCHER
    
    MATCHER --> TRANSFORMER
    TRANSFORMER --> TRANSLATOR
    TRANSLATOR --> EXP_INPUT
```

**Sources:** [VTIL-SymEx/simplifier/simplifier.cpp:595-984](), [VTIL-SymEx/simplifier/simplifier.hpp:57-68]()

### Core Components

| Component | File Location | Purpose |
|-----------|---------------|---------|
| `simplify_expression()` | [VTIL-SymEx/simplifier/simplifier.cpp:981-984]() | Main entry point for expression simplification |
| `simplifier_state` | [VTIL-SymEx/simplifier/simplifier.cpp:87-429]() | Thread-local cache and state management |
| `directive::instance` | [VTIL-SymEx/directives/directive.hpp:149-273]() | Rule definitions and pattern matching |
| `transform()` | [VTIL-SymEx/directives/transformer.hpp:46-132]() | Applies transformation rules to expressions |
| `fast_match()` | [VTIL-SymEx/directives/fast_matcher.hpp:93-202]() | High-performance pattern matching |

**Sources:** [VTIL-SymEx/simplifier/simplifier.cpp:28-35](), [VTIL-SymEx/directives/directive.hpp:28-31]()

## Directive System

The directive system defines transformation rules as pairs of symbolic patterns. Each directive specifies a source pattern to match and a target pattern to generate. The system supports multiple categories of directives for different optimization strategies.

### Directive Categories

```mermaid
graph LR
    subgraph "Rule Categories"
        UNIVERSAL["universal_simplifiers[]<br/>• Always safe<br/>• Reduces complexity<br/>• 70+ rules"]
        BOOLEAN["boolean_simplifiers[]<br/>• 1-bit expressions<br/>• Logic optimization<br/>• Built dynamically"]
        PACK["pack_descriptors[]<br/>• Simple → Complex<br/>• Instruction synthesis<br/>• 17 rules"]
        UNPACK["unpack_descriptors[]<br/>• Complex → Simple<br/>• Instruction breakdown<br/>• 6 rules"]
        JOIN["join_descriptors[]<br/>• Complexity filtered<br/>• Recursive patterns<br/>• 50+ rules"]
        BOOL_JOIN["boolean_joiners[]<br/>• Boolean joining<br/>• Same as JOIN<br/>• For 1-bit expressions"]
    end
    
    subgraph "Application Order"
        ORDER1["1. Boolean Expression Check"]
        ORDER2["2. Universal Simplifiers"]
        ORDER3["3. Boolean Simplifiers (1-bit)"]
        ORDER4["4. Join Descriptors"]
        ORDER5["5. Boolean Joiners (1-bit)"]
        ORDER6["6. Pack/Unpack (if requested)"]
    end
    
    UNIVERSAL --> ORDER2
    BOOLEAN --> ORDER3
    JOIN --> ORDER4
    BOOL_JOIN --> ORDER5
    PACK --> ORDER6
    UNPACK --> ORDER6
```

**Sources:** [VTIL-SymEx/simplifier/directives.hpp:37-424](), [VTIL-SymEx/simplifier/simplifier.cpp:78-83]()

### Rule Definition Syntax

Directives use symbolic variables and mathematical operators to define patterns:

| Symbol | Variable Name | Constraint |
|--------|---------------|------------|
| `A`, `B`, `C`, `D`, `E`, `F`, `G` | General variables | `match_any` |
| `V` | Variable-only | `match_variable` |
| `U` | Constant-only | `match_constant` |
| `Q` | Expression-only | `match_expression` |
| `W` | Non-constant | `match_non_constant` |
| `X` | Non-expression | `match_non_expression` |

Example transformation rules from [VTIL-SymEx/simplifier/directives.hpp:42-77]():

```cpp
// Identity constants
{ A+0,           A },    // Addition identity
{ A^0,           A },    // XOR identity  
{ A&-1,          A },    // AND identity

// Constant results
{ A-A,           0 },    // Self subtraction
{ A^A,           0 },    // Self XOR
{ A&(~A),        0 },    // AND with complement

// Double inverse
{ ~(~A),         A },    // Double NOT
{ -(~A),         A+1 },  // Negate complement
```

**Sources:** [VTIL-SymEx/directives/directive.hpp:296-311](), [VTIL-SymEx/simplifier/directives.hpp:42-88]()

## Simplification Engine

The core simplification algorithm operates through multiple phases, applying different types of rules in a specific order to maximize effectiveness while preventing infinite loops.

### Simplification Algorithm Flow

```mermaid
flowchart TD
    START["simplify_expression(exp)"]
    CACHE_LOOKUP["Cache Lookup<br/>• Check LRU cache<br/>• Signature matching<br/>• Return if found"]
    
    OPERAND_SIMP["Operand Simplification<br/>• Simplify LHS/RHS<br/>• Recursive descent<br/>• Update expression"]
    
    BOOL_CHECK["Boolean Expression Check<br/>• match_boolean_expression()<br/>• Vector boolean analysis<br/>• Pattern recognition"]
    
    UNIVERSAL["Universal Simplifiers<br/>• Apply universal rules<br/>• Always safe<br/>• Reduce complexity"]
    
    BOOLEAN_1BIT["Boolean Simplifiers<br/>• 1-bit expressions only<br/>• Logic optimization<br/>• Boolean algebra"]
    
    JOIN_COMPLEX["Join Descriptors<br/>• Complexity filtering<br/>• Speculative execution<br/>• Pattern merging"]
    
    PRETTIFY["Prettify (if requested)<br/>• Pack descriptors<br/>• Cosmetic improvements<br/>• Final cleanup"]
    
    CACHE_STORE["Cache Result<br/>• Store in LRU<br/>• Mark as simplified<br/>• Update metadata"]
    
    START --> CACHE_LOOKUP
    CACHE_LOOKUP -->|"Cache Hit"| CACHE_STORE
    CACHE_LOOKUP -->|"Cache Miss"| OPERAND_SIMP
    
    OPERAND_SIMP -->|"Operands Changed"| CACHE_STORE
    OPERAND_SIMP -->|"No Change"| BOOL_CHECK
    
    BOOL_CHECK -->|"Boolean Match"| CACHE_STORE
    BOOL_CHECK -->|"Not Boolean"| UNIVERSAL
    
    UNIVERSAL -->|"Rule Applied"| CACHE_STORE
    UNIVERSAL -->|"No Match"| BOOLEAN_1BIT
    
    BOOLEAN_1BIT -->|"Rule Applied"| CACHE_STORE
    BOOLEAN_1BIT -->|"No Match (or not 1-bit)"| JOIN_COMPLEX
    
    JOIN_COMPLEX -->|"Rule Applied"| CACHE_STORE
    JOIN_COMPLEX -->|"No Match"| PRETTIFY
    
    PRETTIFY --> CACHE_STORE
```

**Sources:** [VTIL-SymEx/simplifier/simplifier.cpp:595-977]()

### Complexity-Based Filtering

The join descriptors use complexity analysis to prevent infinite recursion and ensure meaningful simplifications:

```mermaid
graph TD
    subgraph "Complexity Filter Logic"
        FILTER_START["filter(exp_new)"]
        SPEC_CHECK{"is_speculative?"}
        
        SIMPLE_CHECK{"exp_new.complexity < exp.complexity?"}
        SIMPLE_PASS["Accept Immediately"]
        
        SPEC_SIMPLE["Try Simplification<br/>• Limited depth<br/>• Complexity check"]
        SPEC_RESULT{"Complexity Reduced?"}
        
        DEPTH_SET["Set Max Depth<br/>• exp_new.depth * 2<br/>• Begin speculative"]
        DEPTH_SIMP["Speculative Simplification"]
        DEPTH_CHECK{"Max Depth Reached?"}
        DEPTH_REVERT["Trash Speculative<br/>• Revert changes<br/>• Fail filter"]
        DEPTH_ACCEPT["Join Speculative<br/>• Accept changes<br/>• Check complexity"]
    end
    
    FILTER_START --> SPEC_CHECK
    SPEC_CHECK -->|"No"| SIMPLE_CHECK
    SPEC_CHECK -->|"Yes"| SIMPLE_CHECK
    
    SIMPLE_CHECK -->|"Yes"| SIMPLE_PASS
    SIMPLE_CHECK -->|"No (Non-Spec)"| DEPTH_SET
    SIMPLE_CHECK -->|"No (Spec)"| SPEC_SIMPLE
    
    SPEC_SIMPLE --> SPEC_RESULT
    SPEC_RESULT -->|"Yes"| SIMPLE_PASS
    SPEC_RESULT -->|"No"| DEPTH_REVERT
    
    DEPTH_SET --> DEPTH_SIMP
    DEPTH_SIMP --> DEPTH_CHECK
    DEPTH_CHECK -->|"Yes"| DEPTH_REVERT
    DEPTH_CHECK -->|"No"| DEPTH_ACCEPT
```

**Sources:** [VTIL-SymEx/simplifier/simplifier.cpp:834-882]()

## Caching and Performance

The simplification system uses an LRU cache with signature-based matching to avoid redundant computations and improve performance on complex expressions.

### Cache Architecture

| Component | Configuration | Purpose |
|-----------|---------------|---------|
| `VTIL_SYMEX_LRU_CACHE_SIZE` | 0x10000 entries | Maximum cache entries |
| `VTIL_SYMEX_LRU_PRUNE_COEFF` | 0.35 (35%) | Cache pruning threshold |
| `VTIL_SYMEX_SELFGEN_SIGMATCH_DEPTH_LIM` | 3 levels | Signature matching depth limit |

The cache supports three key features:

1. **LRU Eviction**: Least recently used entries are removed when cache is full
2. **Signature Matching**: Similar expressions with different variable names can be matched
3. **Speculative Execution**: Tentative simplifications can be rolled back if they fail

**Sources:** [VTIL-SymEx/simplifier/simplifier.cpp:40-48](), [VTIL-SymEx/simplifier/simplifier.cpp:87-334]()

### Signature-Based Matching

```mermaid
graph LR
    subgraph "Signature Matching Process"
        EXP_A["Expression A<br/>x + y * 2"]
        EXP_B["Expression B<br/>a + b * 2"]
        
        SIG_A["Signature A<br/>VAR + VAR * CONST"]
        SIG_B["Signature B<br/>VAR + VAR * CONST"]
        
        MATCH["Signature Match<br/>• Same pattern<br/>• Variable mapping<br/>• Reuse result"]
        
        RESULT_A["Cached Result A<br/>Simplified form"]
        RESULT_B["Transformed Result B<br/>Apply variable mapping"]
    end
    
    EXP_A --> SIG_A
    EXP_B --> SIG_B
    SIG_A --> MATCH
    SIG_B --> MATCH
    MATCH --> RESULT_A
    RESULT_A --> RESULT_B
```

**Sources:** [VTIL-SymEx/simplifier/simplifier.cpp:129-195](), [VTIL-SymEx/simplifier/simplifier.cpp:344-428]()

## Pattern Matching

The pattern matching system uses the `fast_match()` algorithm to efficiently identify expressions that match directive patterns, supporting both commutative and non-commutative operators.

### Fast Matching Algorithm

```mermaid
flowchart TD
    subgraph "fast_match() Algorithm"
        START["fast_match(directive, expression)"]
        
        TYPE_CHECK{"directive.op == invalid?"}
        VAR_CHECK{"directive.id != null?"}
        CONST_CHECK["Compare Constants"]
        VAR_ADD["Add to Symbol Table"]
        
        OP_MATCH{"directive.op == expression.op?"}
        UNARY_CHECK{"Unary Operator?"}
        COMM_CHECK{"Commutative?"}
        
        MATCH_RHS["Match RHS Operands"]
        MATCH_LHS["Match LHS Operands"]
        
        COMM_BOTH["Try Both Combinations<br/>• LHS-RHS, RHS-LHS<br/>• LHS-LHS, RHS-RHS"]
        
        SUCCESS["Add to Results"]
        FAIL["Remove from Results"]
    end
    
    START --> TYPE_CHECK
    TYPE_CHECK -->|"Yes (Variable/Constant)"| VAR_CHECK
    TYPE_CHECK -->|"No (Expression)"| OP_MATCH
    
    VAR_CHECK -->|"Yes (Variable)"| VAR_ADD
    VAR_CHECK -->|"No (Constant)"| CONST_CHECK
    
    VAR_ADD --> SUCCESS
    CONST_CHECK --> SUCCESS
    
    OP_MATCH -->|"Yes"| UNARY_CHECK
    OP_MATCH -->|"No"| FAIL
    
    UNARY_CHECK -->|"Yes"| MATCH_RHS
    UNARY_CHECK -->|"No"| COMM_CHECK
    
    COMM_CHECK -->|"Yes"| COMM_BOTH
    COMM_CHECK -->|"No"| MATCH_RHS
    
    MATCH_RHS --> MATCH_LHS
    COMM_BOTH --> SUCCESS
    MATCH_LHS --> SUCCESS
```

**Sources:** [VTIL-SymEx/directives/fast_matcher.hpp:93-202]()

### Symbol Table Management

The symbol table maps directive variables to concrete expression components during pattern matching:

| Function | Purpose | Location |
|----------|---------|----------|
| `symbol_table_t::add()` | Map variable to expression | [VTIL-SymEx/directives/fast_matcher.hpp:43-73]() |
| `symbol_table_t::translate()` | Convert variable to expression | [VTIL-SymEx/directives/fast_matcher.hpp:77-88]() |
| `translate()` | Process directive with mappings | [VTIL-SymEx/directives/transformer.cpp:39-252]() |

**Sources:** [VTIL-SymEx/directives/fast_matcher.hpp:37-88](), [VTIL-SymEx/directives/transformer.cpp:28-32]()

## Advanced Features

### Speculative Execution

The simplification engine supports speculative execution for complex transformations, allowing tentative simplifications that can be rolled back if they don't improve the expression:

```cpp
// Speculative execution phases
lstate.begin_speculative();          // Start speculation
simplify_expression(exp_new, false); // Try simplification
if (lstate.max_depth == 0) {
    lstate.trash_speculative();      // Rollback on failure
} else {
    lstate.join_speculative();       // Commit on success
}
```

**Sources:** [VTIL-SymEx/simplifier/simplifier.cpp:235-272](), [VTIL-SymEx/simplifier/simplifier.cpp:846-867]()

### Boolean Expression Optimization

The system includes specialized handling for vector-boolean expressions, converting complex logical operations into simpler bitwise forms:

```cpp
// Boolean expression matching and simplification
auto [is_match, uid_base] = match_boolean_expression(exp);
if (is_match) {
    // Evaluate for both true/false states
    auto r0 = exp->evaluate([&](auto& uid) { return 0ull; });
    auto r1 = exp->evaluate([&](auto& uid) { return ~0ull; });
    
    // Generate optimized normal form
    uint64_t and_mask = ~(r0.known_zero() & r1.known_zero());
    uint64_t or_mask = r0.known_one() & r1.known_one();
    uint64_t xor_mask = r0.known_one() & r1.known_zero();
}
```

**Sources:** [VTIL-SymEx/simplifier/simplifier.cpp:510-590]()

### Configuration Options

The system provides several compile-time configuration options:

| Macro | Default | Purpose |
|-------|---------|---------|
| `VTIL_SYMEX_SIMPLIFY_VERBOSE` | 0 | Enable detailed logging |
| `VTIL_SYMEX_LRU_CACHE_SIZE` | 0x10000 | Cache size limit |
| `VTIL_SYMEX_SELFGEN_SIGMATCH_DEPTH_LIM` | 3 | Signature matching depth |

**Sources:** [VTIL-SymEx/simplifier/simplifier.hpp:35-39](), [VTIL-SymEx/simplifier/simplifier.cpp:40-48]()

---

