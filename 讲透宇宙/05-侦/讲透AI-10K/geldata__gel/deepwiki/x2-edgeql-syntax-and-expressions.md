<!-- source: DeepWiki mcp.deepwiki.com · repo geldata/gel · extra page EdgeQL Syntax and Expressions · fetched 2026-11-19 -->

# EdgeQL Syntax and Expressions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [edb/edgeql-parser/Cargo.toml](edb/edgeql-parser/Cargo.toml)
- [edb/edgeql-parser/edgeql-parser-derive/Cargo.toml](edb/edgeql-parser/edgeql-parser-derive/Cargo.toml)
- [edb/edgeql-parser/edgeql-parser-python/Cargo.toml](edb/edgeql-parser/edgeql-parser-python/Cargo.toml)
- [edb/edgeql-parser/edgeql-parser-python/src/pynormalize.rs](edb/edgeql-parser/edgeql-parser-python/src/pynormalize.rs)
- [edb/edgeql-parser/src/hash.rs](edb/edgeql-parser/src/hash.rs)
- [edb/edgeql-parser/src/keywords.rs](edb/edgeql-parser/src/keywords.rs)
- [edb/edgeql-parser/src/lib.rs](edb/edgeql-parser/src/lib.rs)
- [edb/edgeql-parser/src/preparser.rs](edb/edgeql-parser/src/preparser.rs)
- [edb/edgeql-parser/src/schema_file.rs](edb/edgeql-parser/src/schema_file.rs)
- [edb/edgeql-parser/src/tokenizer.rs](edb/edgeql-parser/src/tokenizer.rs)
- [edb/edgeql-parser/tests/preparser.rs](edb/edgeql-parser/tests/preparser.rs)
- [edb/edgeql-parser/tests/tokenizer.rs](edb/edgeql-parser/tests/tokenizer.rs)
- [edb/edgeql/parser/grammar/keywords.py](edb/edgeql/parser/grammar/keywords.py)
- [edb/edgeql/parser/grammar/statements.py](edb/edgeql/parser/grammar/statements.py)
- [edb/graphql-rewrite/Cargo.toml](edb/graphql-rewrite/Cargo.toml)
- [edb/graphql-rewrite/src/lib.rs](edb/graphql-rewrite/src/lib.rs)
- [edb/server/compiler/status.py](edb/server/compiler/status.py)
- [tests/test_edgeql_expressions.py](tests/test_edgeql_expressions.py)
- [tests/test_edgeql_functions.py](tests/test_edgeql_functions.py)
- [tests/test_edgeql_select.py](tests/test_edgeql_select.py)
- [tests/test_edgeql_syntax.py](tests/test_edgeql_syntax.py)

</details>



This document provides a comprehensive guide to the syntax and expression system in EdgeQL, EdgeDB's primary query language. It covers the lexical structure, literals, operators, and expressions used in EdgeQL. For information about the EdgeQL cast system, see [EdgeQL Cast System](#4.1.2), and for information about GROUP operations and link properties, see [GROUP and Link Properties](#4.1.3).

## 1. Lexical Structure

EdgeQL's lexical structure defines how the language tokenizes input text into meaningful elements that can be parsed into expressions and statements.

### 1.1. Tokens

EdgeQL code is broken down into tokens by the tokenizer. The main token types include:

- **Keywords**: Reserved words with special meaning (e.g., `SELECT`, `INSERT`, `WITH`)
- **Identifiers**: Names of objects, properties, variables, etc.
- **Literals**: Constant values like numbers, strings, etc.
- **Operators**: Symbols that perform operations (+, -, *, /, etc.)
- **Punctuation**: Special characters that define structure (parentheses, braces, etc.)

```mermaid
graph TD
    subgraph "Token Types"
        A["Tokens"] --> B["Keywords"]
        A --> C["Identifiers"]
        A --> D["Literals"]
        A --> E["Operators"]
        A --> F["Punctuation"]
        
        B --> B1["Reserved"]
        B --> B2["Unreserved"]
        B --> B3["Future Reserved"]
        B --> B4["Partial Reserved"]
        
        D --> D1["Numeric Literals"]
        D --> D2["String Literals"]
        D --> D3["Boolean Literals"]
        D --> D4["Special Literals"]
        
        D1 --> D1a["Integer (1, 42)"]
        D1 --> D1b["Float (3.14, 1e10)"]
        D1 --> D1c["Decimal (1.5n)"]
        D1 --> D1d["BigInt (1000n)"]
    end
```

Sources: [edb/edgeql-parser/src/tokenizer.rs:1-167](). [edb/edgeql-parser/src/keywords.rs:1-151](), [tests/test_edgeql_syntax.py:46-50]().

### 1.2. Identifiers

Identifiers in EdgeQL are used to name objects, properties, variables, and other elements. They follow these rules:

- Can contain letters, numbers, and underscores
- Must start with a letter or underscore
- Cannot start with double underscores (`__`) 
- Reserved keywords can be used as identifiers when quoted with backticks

EdgeQL supports three types of identifiers:
- **Regular identifiers**: `name`, `user_id`, `_temp`
- **Quoted identifiers**: `` `select` ``, `` `with` `` (for reserved keywords)
- **Qualified identifiers**: `schema::Type`, `std::str`

Sources: [tests/test_edgeql_syntax.py:57-72](), [edb/edgeql-parser/src/tokenizer.rs:387-419]().

### 1.3. Keywords

EdgeQL's keywords are divided into several categories:

| Keyword Type | Description | Examples |
|--------------|-------------|----------|
| Reserved | Cannot be used as identifiers without backticks | `SELECT`, `INSERT`, `DELETE`, `WITH` |
| Unreserved | Can be used as identifiers | `ALIAS`, `ALL`, `ABSTRACT` |
| Future Reserved | Reserved for future use | `BEGIN`, `CASE`, `EXPLAIN` |
| Partial Reserved | Special meaning in specific contexts | `EXCEPT`, `INTERSECT`, `UNION` |

Sources: [edb/edgeql-parser/src/keywords.rs:3-240]().

### 1.4. Comments

EdgeQL supports single-line comments, which start with `#` and continue until the end of the line:

```
# This is a comment
SELECT 1 + 1;  # This is also a comment
```

Sources: [edb/edgeql-parser/src/preparser.rs:98-108](), [tests/test_edgeql_syntax.py:47-55]().

## 2. Literals and Constants

Literals are fixed values expressed directly in the code.

### 2.1. Numeric Literals

EdgeQL supports several numeric types:

| Type | Syntax | Examples | Notes |
|------|--------|----------|-------|
| Integer | `1`, `42`, `-10` | `1`, `9223372036854775807` | 64-bit signed integers |
| Float | `1.0`, `3.14`, `1e10` | `3.5432`, `3.5432e20` | 64-bit IEEE 754 binary floating-point |
| Decimal | `1.0n`, `3.14n` | `35400000000000.32n` | Arbitrary precision decimal |
| BigInt | `1n`, `42n` | `40000000000000000000000000n` | Arbitrary precision integer |

Numbers can include underscores for readability: `1_000_000`, `3.141_592`.

Sources: [tests/test_edgeql_expressions.py:46-150](), [tests/test_edgeql_syntax.py:141-149](), [tests/test_edgeql_syntax.py:177-202]().

### 2.2. String Literals

EdgeQL supports various string literal formats:

| Type | Syntax | Example | 
|------|--------|---------|
| Single-quoted | `'text'` | `'Hello, world!'` |
| Double-quoted | `"text"` | `"Hello, world!"` |
| Raw strings | `r'text'`, `r"text"` | `r'\n\d'` (doesn't interpret escapes) |
| Dollar-quoted | `$$text$$` | `$$Hello "world"!$$` |
| Named dollar-quoted | `$name$text$name$` | `$tag$Hello "world"!$tag$` |
| Byte strings | `b'text'`, `b"text"` | `b'Hello\x00'` |

Strings support escape sequences:
- `\n`, `\t`, `\r` - newline, tab, carriage return
- `\xHH` - hex byte
- `\uHHHH` - Unicode character
- `\UHHHHHHHH` - Unicode character

Sources: [tests/test_edgeql_syntax.py:151-170](), [tests/test_edgeql_syntax.py:203-309](), [edb/edgeql-parser/src/tokenizer.rs:386-522]().

### 2.3. Boolean Literals

EdgeQL has two boolean literals:
- `true` - represents the boolean value true
- `false` - represents the boolean value false

Boolean literals are case-insensitive, so `TRUE`, `True`, and `true` are equivalent.

Sources: [tests/test_edgeql_syntax.py:204-208](), [tests/test_edgeql_expressions.py:44-45]().

### 2.4. Special Constants

EdgeQL includes several special constants:

- **Empty sets**: `<type>{}` represents an empty set of a specific type, e.g., `<int64>{}`, `<str>{}`.
- **Parameters**: `$name` or `$0` represents a query parameter.
- **Optional parameters**: `<OPTIONAL type>$name` represents an optional parameter.
- **Required parameters**: `<REQUIRED type>$name` represents a required parameter.

Sources: [tests/test_edgeql_expressions.py:191-230](), [tests/test_edgeql_expressions.py:1031-1107]().

## 3. Operators

EdgeQL provides a rich set of operators for various operations.

### 3.1. Arithmetic Operators

| Operator | Description | Example |
|----------|-------------|---------|
| `+` | Addition | `2 + 3` → `5` |
| `-` | Subtraction | `5 - 2` → `3` |
| `*` | Multiplication | `2 * 3` → `6` |
| `/` | Division | `6 / 2` → `3` |
| `//` | Floor division | `5 // 2` → `2` |
| `%` | Modulo | `5 % 2` → `1` |
| `^` | Power | `2 ^ 3` → `8` |

Sources: [tests/test_edgeql_expressions.py:303-347](), [tests/test_edgeql_expressions.py:411-465](), [tests/test_edgeql_syntax.py:605-624]().

### 3.2. String Operators

| Operator | Description | Example |
|----------|-------------|---------|
| `++` | String concatenation | `'foo' ++ 'bar'` → `'foobar'` |
| `LIKE` | Pattern matching | `User.name LIKE 'A%'` |
| `ILIKE` | Case-insensitive pattern matching | `User.name ILIKE 'a%'` |

Sources: [tests/test_edgeql_expressions.py:558-564](), [tests/test_edgeql_select.py:793-927]().

### 3.3. Comparison Operators

| Operator | Description | Example |
|----------|-------------|---------|
| `=` | Equal | `2 = 2` → `true` |
| `!=` | Not equal | `2 != 3` → `true` |
| `>` | Greater than | `3 > 2` → `true` |
| `<` | Less than | `2 < 3` → `true` |
| `>=` | Greater than or equal | `3 >= 3` → `true` |
| `<=` | Less than or equal | `2 <= 2` → `true` |
| `?=` | Equivalence (equals or both empty) | `<int64>{} ?= <int64>{}` → `true` |
| `?!=` | Non-equivalence | `1 ?!= <int64>{}` → `true` |

Sources: [tests/test_edgeql_expressions.py:428-456](), [tests/test_edgeql_expressions.py:642-681](), [tests/test_edgeql_syntax.py:626-637]().

### 3.4. Logical Operators

| Operator | Description | Example |
|----------|-------------|---------|
| `AND` | Logical AND | `true AND false` → `false` |
| `OR` | Logical OR | `true OR false` → `true` |
| `NOT` | Logical NOT | `NOT false` → `true` |

Sources: [tests/test_edgeql_expressions.py:588-603](), [tests/test_edgeql_syntax.py:626-637]().

### 3.5. Membership and Type Operators

| Operator | Description | Example |
|----------|-------------|---------|
| `IN` | Set membership | `1 IN {1, 2, 3}` → `true` |
| `NOT IN` | Set non-membership | `4 NOT IN {1, 2, 3}` → `true` |
| `IS` | Type check | `User IS SystemUser` → `true/false` |
| `IS NOT` | Negated type check | `User IS NOT SystemUser` → `true/false` |

Sources: [tests/test_edgeql_expressions.py:683-797](), [tests/test_edgeql_syntax.py:638-645]().

### 3.6. Operator Precedence

```mermaid
graph TB
    subgraph "Operator Precedence (Highest to Lowest)"
        A["1. Parentheses, brackets ()[]"]
        B["2. Path navigation (.)"]
        C["3. Cast operators &lt;type&gt;"]
        D["4. Unary operators (+, -, NOT)"]
        E["5. Exponentiation (^)"]
        F["6. Multiplicative operators (*, /, //, %)"]
        G["7. Additive operators (+, -)"]
        H["8. String concatenation (++)"]
        I["9. Comparison operators (=, !=, <, >, etc.)"]
        J["10. IS, IS NOT operators"]
        K["11. IN, NOT IN operators"]
        L["12. AND operator"]
        M["13. OR operator"]
        N["14. IF-THEN-ELSE expressions"]
        A --> B --> C --> D --> E --> F --> G --> H --> I --> J --> K --> L --> M --> N
    end
```

Sources: [tests/test_edgeql_expressions.py:458-525](), [tests/test_edgeql_syntax.py:626-743]().

## 4. Expressions

EdgeQL expressions combine literals, operators, and identifiers to compute values.

### 4.1. Path Expressions

Path expressions navigate between objects using the dot (`.`) operator:

```
User.name         # Access the 'name' property of User
User.friends.name # Access the 'name' property of User's friends
```

For backlinks (accessing objects that link to the current object), use the `.<` operator:

```
User.<owner       # All objects that link to User via 'owner'
```

Sources: [tests/test_edgeql_select.py:37-64](), [tests/test_edgeql_syntax.py:169-194]().

### 4.2. Set Expressions

EdgeQL treats query results as sets. Set expressions include:

- **Set literals**: `{1, 2, 3}` or `{'a', 'b', 'c'}`
- **Empty sets**: `<int64>{}` or `<str>{}`
- **Array expressions**: `[1, 2, 3]`
- **Array indexing**: `array[index]`
- **Array slicing**: `array[start:end]`

Sources: [tests/test_edgeql_expressions.py:191-263](), [tests/test_edgeql_syntax.py:892-895]().

### 4.3. Conditional Expressions

Conditional expressions use the `IF-THEN-ELSE` construct:

```
SELECT 42 IF condition ELSE 24
```

This can be nested for multiple conditions:

```
SELECT 
    42 IF condition1 ELSE
    43 IF condition2 ELSE
    44
```

Sources: [tests/test_edgeql_expressions.py:702-744](), [tests/test_edgeql_syntax.py:702-726]().

### 4.4. Query Expressions

The main query expression is `SELECT`, which retrieves data:

```
SELECT User {
    name,
    email,
    age
}
FILTER User.age > 18
ORDER BY User.name
```

Other query expressions include:
- `INSERT` - Creates new data
- `UPDATE` - Modifies existing data
- `DELETE` - Removes data

Sources: [tests/test_edgeql_select.py:37-762](), [edb/server/compiler/status.py:177-197]().

### 4.5. Computed Expressions

EdgeQL allows computed properties in shape expressions:

```
SELECT User {
    name,
    email,
    full_year_age := .age + 1
}
```

Modifiers for computed expressions:
- `single` - Ensures property is a singleton
- `multi` - Ensures property is a set
- `required` - Ensures property is not empty

Sources: [tests/test_edgeql_select.py:66-639]().

## 5. Expression Processing Flow

The following diagram illustrates how EdgeQL expressions are processed from text to executable form:

```mermaid
flowchart TB
    subgraph "EdgeQL Expression Processing"
        Input["EdgeQL Query Text"] --> Tokenizer["Tokenizer"]
        Tokenizer --> Tokens["Token Stream"]
        Tokens --> Parser["Parser"]
        Parser --> AST["Abstract Syntax Tree"]
        AST --> Compiler["Compiler"]
        Compiler --> IR["Intermediate Representation"]
        IR --> PgSQL["PostgreSQL Query"]
    end
```

Sources: [edb/edgeql-parser/src/tokenizer.rs:173-311](), [edb/edgeql-parser/src/lib.rs:1-12]().

## 6. Statement Structure

EdgeQL statements follow a predictable structure and have clear termination rules.

### 6.1. Statement Termination

Statements in EdgeQL are terminated with a semicolon (`;`). Multiple statements can be separated by semicolons:

```
SELECT 1;
SELECT 2;
```

The semicolon can be omitted for the last statement in a block or script.

Sources: [tests/test_edgeql_syntax.py:81-99](), [edb/edgeql-parser/src/preparser.rs:1-30]().

### 6.2. Blocks and Scope

EdgeQL uses braces `{}` to define blocks and scopes:

```
WITH
    x := {1, 2, 3}
SELECT x;
```

Blocks can be nested to create complex expressions and control flow.

Sources: [edb/edgeql-parser/src/schema_file.rs:49-80](), [tests/test_edgeql_select.py:166-258]().

## Summary

EdgeQL's syntax and expression system provides a rich, flexible language for querying and manipulating data in EdgeDB. Its expression-oriented nature allows for concise, powerful queries that can handle complex data relationships.

---

