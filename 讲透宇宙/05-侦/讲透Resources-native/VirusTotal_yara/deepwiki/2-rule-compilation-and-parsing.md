<!-- source: DeepWiki mcp.deepwiki.com · repo VirusTotal/yara · page 2 Rule Compilation and Parsing · fetched 2026-11-16 -->

# Rule Compilation and Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libyara/compiler.c](libyara/compiler.c)
- [libyara/exec.c](libyara/exec.c)
- [libyara/grammar.c](libyara/grammar.c)
- [libyara/grammar.h](libyara/grammar.h)
- [libyara/grammar.y](libyara/grammar.y)
- [libyara/hex_lexer.c](libyara/hex_lexer.c)
- [libyara/hex_lexer.l](libyara/hex_lexer.l)
- [libyara/include/yara/compiler.h](libyara/include/yara/compiler.h)
- [libyara/include/yara/error.h](libyara/include/yara/error.h)
- [libyara/include/yara/exec.h](libyara/include/yara/exec.h)
- [libyara/lexer.c](libyara/lexer.c)
- [libyara/lexer.l](libyara/lexer.l)
- [libyara/parser.c](libyara/parser.c)
- [libyara/re_lexer.c](libyara/re_lexer.c)
- [libyara/re_lexer.l](libyara/re_lexer.l)
- [tests/test-rules.c](tests/test-rules.c)

</details>



This document explains how YARA compiles and parses rules, describing the process from rule text to compiled rule objects. It covers the lexical analysis, grammar structure, parsing mechanisms, and the compilation pipeline that transforms YARA rules into executable form.

For information on executing compiled rules during scanning, see [Rule Scanning and Execution](#3). For details on pattern matching mechanisms, see [Pattern Matching Engine](#4).

## Rule Structure

YARA rules follow a specific structure that the parser must recognize and process. A rule consists of several parts:

```
rule example {
    meta:
        description = "Example rule"
        author = "Author"
    
    strings:
        $a = "text string"
        $b = { 01 02 03 ?? }
        $c = /regex pattern/
    
    condition:
        $a and $b and not $c
}
```

- **Rule header**: Contains rule name and optional modifiers (`private`, `global`)
- **Meta section**: Contains metadata about the rule (author, description, etc.)
- **Strings section**: Defines the patterns to be searched for
- **Condition section**: Specifies the logical conditions that must be satisfied

The compiler processes each section in a specific way to build an internal representation of the rule.

Sources: [libyara/grammar.y:390-424](libyara/grammar.y:390-424), [libyara/lexer.l:174-211](libyara/lexer.l:174-211)

## Lexical Analysis

Before parsing, YARA performs lexical analysis to break the input rule text into tokens. The lexical analyzer (lexer) recognizes specific patterns defined in its grammar.

### Token Types

The lexer identifies various types of tokens:

- **Keywords**: `rule`, `meta`, `strings`, `condition`, `private`, etc.
- **Identifiers**: Rule names, string identifiers
- **Operators**: `and`, `or`, `not`, `==`, `!=`, `>`, `<`, etc.
- **Literals**: String literals, hex strings, regular expressions, numbers
- **Comments**: Line comments (`//`) and block comments (`/* */`)

### Example Tokens

Here's how a simple rule is broken down into tokens:

```
rule test {
    strings:
        $s = "abc"
    condition:
        $s
}
```

Tokenized as: `RULE`, `IDENTIFIER("test")`, `{`, `STRINGS`, `:`, `STRING_IDENTIFIER("$s")`, `=`, `TEXT_STRING("abc")`, `CONDITION`, `:`, `STRING_IDENTIFIER("$s")`, `}`

Sources: [libyara/lexer.l:163-215](libyara/lexer.l:163-215), [libyara/lexer.c:664-866](libyara/lexer.c:664-866)

## Lexer Implementation

The YARA lexer is implemented using Flex, a lexical analyzer generator. The lexer definition in `lexer.l` specifies patterns for recognizing tokens using regular expressions.

The lexer handles various special cases:

- **String literals**: Processes escape sequences
- **Hex strings**: Parses hex byte patterns
- **Regular expressions**: Recognizes regex syntax
- **Includes**: Processes include directives to load other YARA rule files

When a token is recognized, the lexer passes it to the parser along with any associated values (like the text of an identifier or the value of a number).

Sources: [libyara/lexer.l:158-322](libyara/lexer.l:158-322), [libyara/lexer.c:1-500](libyara/lexer.c:1-500)

## Grammar and Parsing

YARA uses a grammar defined in `grammar.y` and processed by Bison to generate a parser. The grammar defines the structure of valid YARA rules.

### YARA Rule Grammar

The diagram below illustrates the structure of the YARA rule grammar:

```mermaid
graph TD
    subgraph "Rule Structure"
        RuleDecl["rule"] --> RuleID["identifier"]
        RuleID --> Tags["tags (optional)"]
        Tags --> RuleBody["{"]
        RuleBody --> MetaSection["meta section (optional)"]
        MetaSection --> StringsSection["strings section (optional)"]
        StringsSection --> ConditionSection["condition section"]
        ConditionSection --> RuleEnd["}"]
    end

    subgraph "Meta Section"
        Meta["meta:"] --> MetaDecl["meta_declarations"]
        MetaDecl --> MetaID["identifier"]
        MetaID --> Equals["="]
        Equals --> MetaValue["value (string/int/bool)"]
    end

    subgraph "Strings Section"
        Strings["strings:"] --> StringDecl["string_declarations"]
        StringDecl --> StringID["string_identifier ($name)"]
        StringID --> StringEquals["="]
        StringEquals --> StringType["string_type"]
        StringType --> |"text string"| TextString["\"text\""]
        StringType --> |"hex string"| HexString["{ bytes }"]
        StringType --> |"regex"| Regex["/pattern/"]
        StringType --> StringMods["modifiers (optional)"]
    end

    subgraph "Condition Section"
        Condition["condition:"] --> BoolExpr["boolean_expression"]
        BoolExpr --> |"operators"| Operators["and/or/not"]
        BoolExpr --> |"functions"| Functions["functions"]
        BoolExpr --> |"string refs"| StringRefs["$string_id"]
        BoolExpr --> |"matching ops"| MatchOps["contains/matches"]
        BoolExpr --> |"for loops"| ForLoops["for...of/in"]
    end
```

The parser processes tokens from the lexer and constructs a parse tree according to the grammar rules. It performs syntax checking and generates appropriate error messages for invalid rules.

Sources: [libyara/grammar.y:359-470](libyara/grammar.y:359-470), [libyara/grammar.y:645-702](libyara/grammar.y:645-702)

## Rule Compilation Pipeline

The rule compilation process involves multiple stages, from lexical analysis to code generation.

```mermaid
flowchart LR
    subgraph "Compilation Pipeline"
        Input["YARA Rule Text"] --> Lexer["Lexical Analysis\n(lexer.c)"]
        Lexer --> Parser["Syntax Parsing\n(grammar.c)"]
        Parser --> AST["Abstract Syntax Tree"]
        AST --> Strings["String Processing"]
        
        Strings --> |"Text Strings"| TextProc["Store String"]
        Strings --> |"Hex Strings"| HexProc["Parse Hex Pattern"]
        Strings --> |"Regex"| RegexProc["Compile Regex"]
        
        TextProc & HexProc & RegexProc --> Atoms["Atom Extraction\n(atoms.c)"]
        Atoms --> ACBuild["Build AC Automaton\n(ahocorasick.c)"]
        
        AST --> Condition["Condition Processing"]
        Condition --> CodeGen["Code Generation"]
        
        ACBuild & CodeGen --> Rule["Compiled Rule Object"]
    end
```

### 1. Lexical Analysis

The lexer (`lexer.c`) breaks the input rule text into tokens. Each token represents a meaningful element in the rule, such as keywords, identifiers, operators, or literals.

### 2. Syntax Parsing

The parser (`grammar.c`) applies grammar rules to the token stream, building a parse tree that represents the structure of the rule. It verifies that the rule syntax is correct.

### 3. String Extraction and Processing

For each string in the rule:
- Text strings: Stored directly
- Hex strings: Parsed into byte patterns, allowing for wildcards
- Regular expressions: Compiled into a form suitable for pattern matching

### 4. Atom Extraction

Atoms are small, fixed-length portions of strings used for faster pattern matching. The atom extraction process (`atoms.c`) identifies the best atoms from each string based on their frequency and uniqueness.

### 5. Automaton Construction

An Aho-Corasick automaton is built from the extracted atoms. This automaton allows for efficient pattern matching during rule execution.

### 6. Condition Compilation

The condition section is compiled into bytecode instructions that will be executed by the YARA virtual machine.

### 7. Rule Finalization

The compiled rule, including metadata, strings, and condition code, is stored in the rule object.

Sources: [libyara/compiler.c:217-286](libyara/compiler.c:217-286), [libyara/parser.c:442-566](libyara/parser.c:442-566)

## Rule Compilation Phases

The rule compilation process is divided into multiple phases that handle different aspects of rule processing.

### Phase 1: Rule Declaration

In this phase, the compiler processes the rule header, including:
- Rule name
- Rule modifiers (`private`, `global`)
- Tags

```c
// Example of rule declaration phase 1
int yr_parser_reduce_rule_declaration_phase_1(
    yyscan_t yyscanner,
    int32_t flags,
    const char* identifier,
    YR_ARENA_REF* ref)
```

This function allocates space for the rule in the arena and initializes its basic properties.

### Phase 2: Rule Body Processing

In this phase, the compiler processes:
- Meta information
- String declarations
- Condition compilation

```c
// Example of rule declaration phase 2
int yr_parser_reduce_rule_declaration_phase_2(
    yyscan_t yyscanner,
    YR_ARENA_REF* ref)
```

This function finalizes the rule compilation by linking all components together.

Sources: [libyara/grammar.y:390-424](libyara/grammar.y:390-424), [libyara/parser.c:1168-1298](libyara/parser.c:1168-1298)

## String Compilation

Strings in YARA rules are compiled differently based on their type.

### Types of Strings

1. **Text Strings**
   - Plain text enclosed in double quotes
   - Can have modifiers like `wide`, `ascii`, `nocase`, etc.

2. **Hex Strings**
   - Binary data specified in hexadecimal format
   - Can include wildcards (`??`) and jumps (`[-]`)

3. **Regular Expressions**
   - Pattern matching expressions using regex syntax
   - Can have modifiers like `wide`, `ascii`, `nocase`, etc.

### String Modifiers

Modifiers affect how strings are matched:

| Modifier   | Description                                   |
|------------|-----------------------------------------------|
| `wide`     | Match 2-byte (UTF-16LE) encoded strings       |
| `ascii`    | Match 1-byte ASCII encoded strings            |
| `nocase`   | Case-insensitive matching                     |
| `fullword` | Match only complete words                     |
| `private`  | String won't appear in reporting              |
| `xor`      | Match XOR-encoded versions of the string      |
| `base64`   | Match base64-encoded versions of the string   |

The compilation process handles these modifiers to generate the appropriate string-matching instructions.

Sources: [libyara/grammar.y:652-686](libyara/grammar.y:652-686), [libyara/grammar.y:705-880](libyara/grammar.y:705-880)

## String Processing Implementation

The string processing implementation involves several steps:

1. **Parsing String Declaration**
   - The parser identifies string identifier and type
   - It processes any modifiers
   - It allocates a `YR_STRING` structure

2. **String Storage**
   - Text strings are stored directly
   - Hex strings are parsed into byte patterns
   - Regular expressions are compiled

3. **Atom Extraction**
   - The compiler extracts "atoms" (fixed-length strings) for optimization
   - It chooses the best atoms based on quality metrics
   - Atoms are used to build an Aho-Corasick automaton

Sources: [libyara/parser.c:442-566](libyara/parser.c:442-566), [libyara/grammar.y:639-702](libyara/grammar.y:639-702)

## Condition Compilation

The condition section of a rule is compiled into bytecode that will be executed by the YARA virtual machine.

### Condition Expressions

Conditions can include various types of expressions:

- **Boolean operators**: `and`, `or`, `not`
- **Comparison operators**: `==`, `!=`, `>`, `<`, `>=`, `<=`
- **String references**: `$string_id`
- **String operators**: `contains`, `matches`, `startswith`, `endswith`
- **Functions**: `filesize()`, `entrypoint()`, etc.
- **Loops**: `for...of`, `for...in`

### Expression Types

The compiler tracks the type of each expression:

| Type        | Description                           |
|-------------|---------------------------------------|
| `INTEGER`   | Integer value                         |
| `FLOAT`     | Floating-point value                  |
| `BOOLEAN`   | Boolean value                         |
| `STRING`    | String value                          |
| `REGEXP`    | Regular expression                    |
| `OBJECT`    | Module object                         |
| `UNDEFINED` | Undefined value                       |

Type checking ensures that operations are performed on compatible types.

### Code Generation

The condition is compiled into bytecode instructions that implement the condition logic. These instructions will be executed by the YARA virtual machine during rule evaluation.

The `exec.c` file contains the implementation of the virtual machine that executes these instructions.

Sources: [libyara/grammar.y:466-470](libyara/grammar.y:466-470), [libyara/exec.c:418-586](libyara/exec.c:418-586)

## Internal Rule Representation

After compilation, rules are stored in a structured format that consists of several tables:

```mermaid
graph TD
    subgraph "Compiled Rule Structure"
        Rules["Rules Table"] --> Rule1["Rule 1"]
        Rules --> Rule2["Rule 2"]
        Rules --> RuleN["Rule N..."]
        
        Rule1 --> RuleProps["Properties\n- name\n- flags\n- tags"]
        Rule1 --> MetaTable["Meta Table"]
        Rule1 --> StringTable["Strings Table"]
        Rule1 --> Code["Condition Code"]
        
        MetaTable --> Meta1["Meta 1"]
        MetaTable --> Meta2["Meta 2"]
        MetaTable --> MetaN["Meta N..."]
        
        StringTable --> String1["String 1"]
        StringTable --> String2["String 2"]
        StringTable --> StringN["String N..."]
        
        String1 --> StringProps["String Properties\n- identifier\n- flags\n- pattern"]
        String1 --> Atoms["Atoms"]
        
        Atoms --> AC["Aho-Corasick Automaton"]
    end
```

### Rules Table

The rules table contains all compiled rules, each with:
- Rule identifier and flags
- Pointers to meta information
- Pointers to strings
- Compiled condition code

### Strings Table

The strings table contains all string patterns, each with:
- String identifier
- Flags (wide, ascii, nocase, etc.)
- Pattern data
- References to atoms for fast matching

### Meta Table

The meta table contains all metadata for rules, like author, description, etc.

### Aho-Corasick Automaton

All atoms extracted from strings are organized into an Aho-Corasick automaton for efficient matching.

Sources: [libyara/grammar.y:392-423](libyara/grammar.y:392-423), [libyara/compiler.c:217-286](libyara/compiler.c:217-286)

## Error Handling

The compiler handles various types of errors that can occur during rule compilation:

### Syntax Errors

Syntax errors occur when the rule text doesn't conform to the YARA grammar. Examples include:
- Missing braces or semicolons
- Invalid identifiers
- Invalid expressions

### Semantic Errors

Semantic errors occur when a rule is syntactically correct but has logical problems:
- Undefined identifiers
- Type mismatches
- Duplicate identifiers
- Unreferenced strings

### Error Reporting

When an error occurs, the compiler:
1. Sets an error code
2. Often includes additional information (like the name of an undefined identifier)
3. Reports the error to the user with line number information
4. Continues parsing when possible to report multiple errors

Sources: [libyara/error.h:47-90](libyara/error.h:47-90), [libyara/grammar.y:80-95](libyara/grammar.y:80-95)

## Conclusion

The YARA rule compilation and parsing system uses a flexible and powerful approach to transform text-based rules into an efficient internal representation. Key aspects include:

1. **Lexical analysis** to break rules into tokens
2. **Grammar-based parsing** to verify syntax and build a parse tree
3. **String processing** to handle different types of string patterns
4. **Atom extraction** to optimize string matching
5. **Condition compilation** to generate executable bytecode
6. **Structured storage** of the compiled rule components

This pipeline enables YARA to efficiently compile complex pattern matching rules that can then be applied to target files or memory regions during scanning.

---

