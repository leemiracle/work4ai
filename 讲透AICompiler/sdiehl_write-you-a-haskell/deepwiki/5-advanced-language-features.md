<!-- source: DeepWiki mcp.deepwiki.com · repo sdiehl/write-you-a-haskell · page 5 Advanced Language Features · fetched 2026-11-17 -->

# Advanced Language Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [008_extended_parser.md](008_extended_parser.md)
- [009_datatypes.md](009_datatypes.md)
- [chapter9/provenance/Pretty.hs](chapter9/provenance/Pretty.hs)
- [css/style.css](css/style.css)

</details>



This section covers sophisticated language features that extend beyond basic functional programming constructs. These features enable more expressive syntax, better error reporting, and advanced type system capabilities within the ProtoHaskell compiler implementation.

The material includes advanced parsing techniques using Alex and Happy generators, algebraic data type implementations with pattern matching compilation, type error provenance tracking, and extensible operator systems. For basic parsing concepts using parser combinators, see [Parsing Theory](#3.3). For fundamental type system concepts, see [Type Systems](#3.2).

## Parsing Architecture Evolution

The ProtoHaskell compiler implements two distinct parsing approaches: parser combinators for prototyping and LR parsing via Alex/Happy for production use.

### Parser Combinator vs LR Parser Comparison

```mermaid
graph TB
    subgraph "Parser Combinator Approach"
        A[Source Code] --> B["NanoParsec Library"]
        B --> C["Top-Down LL(k)"]
        C --> D["Backtracking with 'try'"]
        D --> E["Direct AST Construction"]
        E --> F["Frontend.Expr"]
    end
    
    subgraph "Alex/Happy Approach"
        G[Source Code] --> H["Alex Lexer Generator"]
        H --> I["Token Stream"]
        I --> J["Happy Parser Generator"]
        J --> K["Bottom-Up LR"]
        K --> L["Production Rules"]
        L --> M["Syntax.Expr"]
    end
    
    subgraph "Capabilities"
        N["Left Recursion Handling"]
        O["Error Recovery"]
        P["Performance"]
        Q["Operator Precedence"]
    end
    
    K --> N
    K --> O
    K --> P
    J --> Q
    
    style A fill:#f9f9f9
    style G fill:#f9f9f9
    style F fill:#e8f5e8
    style M fill:#e8f5e8
```

Sources: [008_extended_parser.md:10-50]()

### Alex Lexer Architecture

The lexer transforms source code into a structured token stream using regular expression patterns defined in Alex syntax.

```mermaid
graph LR
    subgraph "Alex Token Generation"
        A["Source String"] --> B["alexScanTokens"]
        B --> C["Token Stream"]
        C --> D["TokenLet | TokenTrue | TokenNum Int | TokenSym String"]
    end
    
    subgraph "Token Definitions"
        E["$digit = 0-9"]
        F["$alpha = [a-zA-Z]"]
        G["let → TokenLet"]
        H["$digit+ → TokenNum"]
        I["$alpha[$alpha $digit]* → TokenSym"]
    end
    
    E --> B
    F --> B
    G --> B
    H --> B
    I --> B
    
    style A fill:#f9f9f9
    style D fill:#e8f5e8
```

Sources: [008_extended_parser.md:113-191]()

## Type Error Provenance System

Advanced error reporting tracks the flow of type information through the compiler pipeline to provide precise error locations.

### Provenance Tracking Implementation

```mermaid
graph TB
    subgraph "AST with Location Information"
        A["Expr"] --> B["Var Loc Name"]
        A --> C["App Loc Expr Expr"]
        A --> D["Lam Loc Name Expr"]
        A --> E["Lit Loc Int"]
    end
    
    subgraph "Type System Integration"
        F["Type"] --> G["TVar Loc TVar"]
        F --> H["TCon Loc Name"]
        F --> I["TArr Loc Type Type"]
    end
    
    subgraph "Error Generation"
        J["unifies t1 t2"] --> K["UnificationFail t1 (getLoc t1) t2 (getLoc t2)"]
        K --> L["TypeError with precise locations"]
    end
    
    B --> G
    C --> H
    D --> I
    G --> J
    H --> J
    I --> J
    
    style L fill:#ffebee
```

The `Loc` datatype captures position information that flows through type inference:

| Location Type | Purpose | Implementation |
|---------------|---------|----------------|
| `NoLoc` | Default uninitialized location | Used for built-in types |
| `Located Int` | Source line number | Attached during parsing |

Sources: [008_extended_parser.md:368-494](), [chapter9/provenance/Pretty.hs:47-77]()

## Algebraic Data Type System

ProtoHaskell implements a complete algebraic data type system supporting both sum and product types with efficient memory layouts.

### ADT Mathematical Foundation

```mermaid
graph TD
    subgraph "Type Algebra"
        A["Unit = 1"] --> B["Product (a * b)"]
        C["Empty = 0"] --> D["Sum (a + b)"]
        E["Exponential (a^b)"] --> F["Function Types"]
    end
    
    subgraph "Haskell Representations"
        B --> G["(a, b)"]
        D --> H["Either a b"]
        F --> I["a -> b"]
    end
    
    subgraph "Constructor Operations"
        J["Inl :: a -> a + b"] --> K["Left Injection"]
        L["Inr :: b -> a + b"] --> M["Right Injection"]
        N["fst :: a * b -> a"] --> O["Product Projection"]
        P["snd :: a * b -> b"] --> Q["Product Projection"]
    end
    
    G --> N
    G --> P
    H --> J
    H --> L
    
    style A fill:#f9f9f9
    style C fill:#f9f9f9
```

Sources: [009_datatypes.md:7-96]()

### Memory Layout and C Representation

The compiler generates efficient C representations for algebraic data types using tagged unions:

```mermaid
graph LR
    subgraph "Haskell ADT"
        A["data Option a = None | Some a"]
    end
    
    subgraph "C Memory Layout"
        B["typedef struct {"] --> C["enum { NONE, SOME } tag;"]
        C --> D["union { void *none; int some; } value;"]
        D --> E["} Option;"]
    end
    
    subgraph "Pattern Matching"
        F["case x of"] --> G["None -> ..."]
        F --> H["Some a -> ..."]
    end
    
    subgraph "C Switch Statement"
        I["switch (t.tag) {"] --> J["case NONE: ..."]
        I --> K["case SOME: ..."]
    end
    
    A --> B
    F --> I
    G --> J
    H --> K
    
    style A fill:#e8f5e8
    style E fill:#fff3e0
```

Sources: [009_datatypes.md:138-186]()

## Pattern Matching Compilation

The compiler transforms high-level pattern matching into efficient low-level code through systematic desugaring.

### Pattern Scrutiny Translation

```mermaid
graph TB
    subgraph "High-Level Pattern Matching"
        A["eval :: T -> Int"] --> B["eval x = case x of"]
        B --> C["Add a b -> eval a + eval b"]
        B --> D["Mul a b -> eval a * eval b"]
        B --> E["Num a -> a"]
    end
    
    subgraph "Generated C Code"
        F["int eval(Expr t)"] --> G["switch (t.tag) {"]
        G --> H["case ADD: return eval(*t.node.left) + eval(*t.node.right);"]
        G --> I["case MUL: return eval(*t.node.left) * eval(*t.node.right);"]
        G --> J["case NUM: return t.value;"]
    end
    
    subgraph "Data Structure"
        K["typedef struct T {"] --> L["enum { ADD, MUL, NUM } tag;"]
        L --> M["union { struct { struct T *left, *right; } node; int value; };"]
        M --> N["} Expr;"]
    end
    
    A --> F
    C --> H
    D --> I
    E --> J
    K --> G
    
    style A fill:#e8f5e8
    style F fill:#fff3e0
    style N fill:#f9f9f9
```

Sources: [009_datatypes.md:191-248]()

## Indentation-Sensitive Parsing

ProtoHaskell implements Haskell's layout rule using Parsec state monads to track indentation levels.

### Layout Rule Implementation

```mermaid
graph TD
    subgraph "Parser State Management"
        A["IParsec a = Parsec Text ParseState a"] --> B["ParseState { indents :: Column }"]
        B --> C["laidout :: Parser a -> Parser a"]
        C --> D["indentCmp :: (Column -> Column -> Bool) -> Parser ()"]
    end
    
    subgraph "Layout Combinators"
        E["indented = indentCmp (>)"] --> F["Block (indented)"]
        G["align = indentCmp (==)"] --> H["Block (same indentation)"]
        I["block p = laidout (many (align >> p))"] --> J["Vertical alignment"]
    end
    
    subgraph "Optional Layout"
        K["maybeBraces p = braces (endBy p semi) <|> block p"] --> L["{ explicit } | implicit"]
    end
    
    D --> E
    D --> G
    F --> I
    H --> I
    I --> K
    
    style B fill:#f9f9f9
    style L fill:#e8f5e8
```

Sources: [008_extended_parser.md:496-614]()

## Extensible Operator System  

The parser supports runtime operator definition with custom precedence and associativity through dynamic parser table generation.

### Operator Definition Pipeline

```mermaid
graph LR
    subgraph "Fixity Specifications"
        A["data FixitySpec"] --> B["fixityFix :: Fixity"]
        A --> C["fixityName :: String"]
        D["data Fixity = Infix Assoc Int | Prefix Int | Postfix Int"]
    end
    
    subgraph "Parser State"
        E["ParseState { fixities :: [FixitySpec] }"] --> F["addOperator :: FixitySpec -> Parser ()"]
        F --> G["modifyState"]
    end
    
    subgraph "Dynamic Table Generation"
        H["mkTable :: [FixitySpec] -> [[Operator]]"] --> I["groupBy fixityPrec"]
        I --> J["sortBy precedence"]
        J --> K["buildExpressionParser"]
    end
    
    subgraph "Default Operators"
        L["defaultOps = [ FixitySpec (Infix L 6) '+' ]"] --> E
    end
    
    B --> E
    C --> E
    E --> H
    L --> H
    K --> M["Dynamic Infix Parsing"]
    
    style M fill:#e8f5e8
```

Sources: [008_extended_parser.md:615-762]()

### Precedence and Associativity Table

| Operator | Precedence | Associativity | Example Usage |
|----------|------------|---------------|---------------|
| `+`, `-` | 6 | Left | `a + b + c ≡ (a + b) + c` |
| `*`, `/` | 7 | Left | `a * b * c ≡ (a * b) * c` |
| `:` | 5 | Right | `a : b : c ≡ a : (b : c)` |
| `==`, `/=` | 4 | Non-associative | `a == b == c` is invalid |

Sources: [008_extended_parser.md:677-693]()

## GHC.Generics Integration

The system provides generic programming capabilities through automatic derivation of type class instances using GHC's generic representation.

### Generic Representation System

```mermaid
graph TB
    subgraph "Generic Type Classes"
        A["class Generic a"] --> B["type family Rep a :: * -> *"]
        A --> C["to :: a -> Rep a x"]
        A --> D["from :: Rep a x -> a"]
    end
    
    subgraph "Representation Types"
        E["V1 -- Void"] --> F["Datatypes without constructors"]
        G["U1 -- Unit"] --> H["Constructors without arguments"]
        I["K1 -- Constants"] --> J["Additional parameters"]
        K[":*: -- Products"] --> L["Multiple arguments"]
        M[":+: -- Sums"] --> N["Choice between constructors"]
    end
    
    subgraph "Automatic Derivation"
        O["instance GEq a => GEq (Maybe a)"] --> P["Derived from (:+:) and (:*:)"]
        Q["geq (Just 'a') (Just 'a') -- True"] --> R["Generic equality"]
    end
    
    B --> E
    B --> G
    B --> I
    B --> K
    B --> M
    O --> Q
    
    style P fill:#e8f5e8
    style R fill:#e8f5e8
```

Sources: [009_datatypes.md:253-343]()

The generic derivation mechanism enables automatic generation of type class instances by analyzing the structure of algebraic data types through their sum-of-products representation.

Sources: [009_datatypes.md:287-343](), [008_extended_parser.md:1-793](), [chapter9/provenance/Pretty.hs:1-90]()

---

