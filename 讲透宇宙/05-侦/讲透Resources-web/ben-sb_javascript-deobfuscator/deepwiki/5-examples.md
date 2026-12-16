<!-- source: DeepWiki mcp.deepwiki.com · repo ben-sb/javascript-deobfuscator · page 5 Examples · fetched 2026-11-16 -->

# Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [input/source.js](input/source.js)
- [output/output.js](output/output.js)

</details>



This page provides practical examples of JavaScript deobfuscation using the javascript-deobfuscator library. These examples demonstrate how different obfuscation techniques are transformed into clean, readable code. For information about the deobfuscation pipeline architecture, see [Deobfuscation Pipeline](#3).

## How to Use These Examples

The following examples demonstrate the capabilities of the deobfuscator for different obfuscation techniques. Each example includes the original obfuscated code, the deobfuscated result, and an explanation of the transformation process.

```mermaid
flowchart LR
    ObfuscatedCode["Obfuscated Code"] --> |"deobfuscate()"| DeobfuscatedCode["Deobfuscated Code"]
    
    subgraph "Applied Transformations"
        ArrayUnpacking["Array Unpacking"]
        ProxyRemoval["Proxy Function Removal"]
        ExpressionSimplification["Expression Simplification"]
        StringConcatenation["String Concatenation"]
        VariableRenaming["Variable Renaming"]
    end
    
    ObfuscatedCode -.-> ArrayUnpacking
    ArrayUnpacking -.-> ProxyRemoval
    ProxyRemoval -.-> ExpressionSimplification
    ExpressionSimplification -.-> StringConcatenation
    StringConcatenation -.-> VariableRenaming
    VariableRenaming -.-> DeobfuscatedCode
```

Sources: [README.md:14-22]()

## Array Unpacking

One common obfuscation technique is to store values (typically strings) in arrays and reference them by index. The deobfuscator can unpack these arrays and replace references with the actual values.

### Example:

In this example, an array contains string literals (some encoded with hex escape sequences), and the code references these array elements to build a message.

Original obfuscated code:
```
const a = ['\x20', '\x57\x6f\x72\x6c\x64', '\x48\x65\x6c\x6c\x6f'];
console.log(a[2] + a[0] + a[1]);
```

Deobfuscated result:
```
console.log('Hello' + ' ' + 'World');
```

### Transformation Process:

```mermaid
flowchart TD
    start["Obfuscated Code"] --> parse["Parse Code to AST"]
    parse --> identify["Identify Array Declaration"]
    identify --> extract["Extract Array Values"]
    extract --> replace["Replace Array References"]
    replace --> simplify["Simplify Expressions"]
    simplify --> result["Deobfuscated Code"]

    subgraph "Array Values"
        v1["a[0] = ' '"]
        v2["a[1] = 'World'"]
        v3["a[2] = 'Hello'"]
    end

    extract --> v1
    extract --> v2
    extract --> v3
    v1 -.-> replace
    v2 -.-> replace
    v3 -.-> replace
```

Sources: [README.md:27-41]()

## Proxy Function Removal

Proxy functions are functions that simply wrap other functions or operations, adding an unnecessary layer of indirection. The deobfuscator identifies and removes these proxy functions.

### Simple Proxy Functions

These functions directly call another function with the same arguments.

Original obfuscated code:
```
function a(b, c) {
    return someFunction(b, c);
}

const result = a(5, 6);
```

Deobfuscated result:
```
const result = someFunction(5, 6);
```

Sources: [README.md:47-63]()

### Arithmetic Proxy Functions

These functions perform arithmetic operations and return the result.

Original obfuscated code:
```
function a(b, c) {
    return c + 2 * b;
}

const result = a(5, 6);
```

Deobfuscated result:
```
const result = 6 + 2 * 5;
```

Sources: [README.md:67-83]()

### Chained Proxy Functions

Proxy functions can be chained together, creating multiple layers of indirection.

Original obfuscated code:
```
function a(b, c) {
    return c + 2 * b;
}
function b(c, d) {
    return a(c, d);
}
function c(d, e) {
    return b(d, e);
}

const result = c(5, 6);
```

Deobfuscated result:
```
const result = 6 + 2 * 5;
```

### Transformation Process:

```mermaid
flowchart TD
    start["Obfuscated Code"] --> parse["Parse Code to AST"]
    parse --> build["Build Function Call Graph"]
    build --> identify["Identify Proxy Functions"]
    identify --> replace["Replace Proxy Function Calls"]
    replace --> simplify["Simplify Expressions"]
    simplify --> result["Deobfuscated Code"]

    subgraph "Function Call Graph"
        direction LR
        fnC["c(d,e)"] --> fnB["b(c,d)"]
        fnB --> fnA["a(b,c)"]
        fnA --> expr["c+2*b"]
    end

    build -.-> fnC
    expr -.-> replace
```

Sources: [README.md:87-109]()

## Expression Simplification

The deobfuscator can simplify complex arithmetic expressions and string concatenations.

### Numeric Expression Simplification

Original obfuscated code:
```
let total = 0x2 * 0x109e + -0xc * -0x16a + -0x3234;
for (let i = 0x1196 + 0x97b * 0x3 + -0x2e07; i < -0x95 * -0x38 + -0x1a75 + -0x619; i++) {
    total += i;
}
```

Deobfuscated result:
```
let total = 0;
for (let i = 0; i < 10; i++) {
    total += i;
}
```

Sources: [README.md:115-133](), [input/source.js:10-13](), [output/output.js:1-5]()

### String Concatenation Simplification

Original obfuscated code:
```
console.log('He' + 'll' + 'o' + ' Wo' + 'r' + 'ld');
```

Deobfuscated result:
```
console.log('Hello World');
```

### Transformation Process:

```mermaid
flowchart TD
    start["Obfuscated Code"] --> parse["Parse Code to AST"]
    parse --> identify["Identify Constant Expressions"]
    identify --> evaluate["Evaluate Constant Expressions"]
    evaluate --> replace["Replace With Simplified Values"]
    replace --> result["Deobfuscated Code"]

    subgraph "Expression Evaluation"
        direction TB
        hex1["0x2 * 0x109e"] --> |"Evaluate"| res1["8604"]
        hex2["-0xc * -0x16a"] --> |"Evaluate"| res2["3504"]
        hex3["-0x3234"] --> |"Evaluate"| res3["-12852"]
        add1["8604 + 3504"] --> |"Evaluate"| res4["12108"]
        res4 --> |"+ (-12852)"| final["0"]
    end

    identify -.-> hex1
    identify -.-> hex2
    identify -.-> hex3
    hex1 -.-> add1
    hex2 -.-> add1
    final -.-> replace
```

Sources: [README.md:136-149]()

## Comprehensive Example

This example demonstrates multiple deobfuscation techniques working together:
1. Array unpacking
2. Proxy function removal
3. Expression simplification
4. String concatenation

Original obfuscated code:
```
const ar = [
    '\x48\x65\x6c\x6c\x6f',
    0x95,
    '\x20',
    0x1a75,
    '\x57\x6f\x72\x6c\x64',
    -0x53,
    '\x6c\x6f\x67'
];
const a = function (b, c) {
        return c + 2 * b;
    },
    b = function (c, d) {
        return a(c, d);
    },
    c = function (d, e) {
        return b(d, e);
    };
const message = ar[0] + ar[2] + ar[4];
const result = c(ar[1] * 0x38 + ar[3] + 0x619, 0x12 * ar[5] + 0x1a13 + 0x621);
console[ar[6]](message + ' ' + result);
```

Deobfuscated result:
```
const message = 'Hello World';
const result = 40106;
console.log(message + ' ' + result);
```

### Transformation Process:

```mermaid
flowchart TD
    start["Obfuscated Code"] --> parse["Parse Code to AST"]
    
    parse --> extractArray["Extract Array Values"]
    parse --> buildCallGraph["Build Function Call Graph"]
    
    extractArray --> replaceArray["Replace Array References"]
    buildCallGraph --> replaceProxy["Replace Proxy Function Calls"]
    
    replaceArray --> simplify["Simplify Expressions"]
    replaceProxy --> simplify
    
    simplify --> result["Deobfuscated Code"]
    
    subgraph "Array Values"
        direction TB
        v0["ar[0] = 'Hello'"]
        v1["ar[1] = 0x95 (149)"]
        v2["ar[2] = ' '"]
        v3["ar[3] = 0x1a75 (6773)"]
        v4["ar[4] = 'World'"]
        v5["ar[5] = -0x53 (-83)"]
        v6["ar[6] = 'log'"]
    end
    
    subgraph "Function Call Chain"
        direction LR
        fnC["c(d,e)"] --> fnB["b(c,d)"]
        fnB --> fnA["a(b,c)"]
        fnA --> expr["c+2*b"]
    end
    
    extractArray -.-> v0
    extractArray -.-> v1
    extractArray -.-> v2
    extractArray -.-> v3
    extractArray -.-> v4
    extractArray -.-> v5
    extractArray -.-> v6
    
    buildCallGraph -.-> fnC
```

Sources: [README.md:153-189]()

## Real-World Example

Here's a more detailed real-world example from the repository's example files:

Original obfuscated code from input/source.js:
```
const _0x38a2db = ['\x54\x6f\x74a\x6c', '\x6c\x6f\x67', '\x3a\x20'];
const _0x9b58d9 = function(_0x39ddb7) {
    return _0x38a2db[_0x39ddb7 + (-0x6d5 + 0x58 + 0x11 * 0x62)];
}, _0x498b9b = function(_0x48d808, _0x14da1e) {
    return _0x9b58d9(_0x48d808);
}, _0x34c7bc = function(_0x16af1d, _0x27a29e) {
    return _0x498b9b(_0x16af1d);
}, _0x23a1 = _0x34c7bc;
let total = 0x2 * 0x109e + -0xc * -0x16a + -0x3234;
for (let i = 0x1196 + 0x97b * 0x3 + -0x2e07; i < -0x95 * -0x38 + -0x1a75 + -0x619; i++) {
    total += i;
}
console[_0x34c7bc(-(0x1e7c + -0x1 * -0x1367 + 0x2ef * -0x11))](_0x498b9b(-(0x1020 + 0x253 + 0x7 * -0x2a2)) + _0x23a1(-(0x12c5 + -0x1887 + -0x1 * -0x5c5)) + total);
```

Deobfuscated result in output/output.js:
```
let total = 0;
for (let i = 0; i < 10; i++) {
  total += i;
}
console.log("Total: " + total);
```

### Transformation Steps:

1. Array unpacking:
   - `_0x38a2db` contains the strings "Total", "log", and ": "
   - These are unpacked and directly inserted into the code

2. Proxy function removal:
   - `_0x9b58d9`, `_0x498b9b`, `_0x34c7bc`, and `_0x23a1` are all proxy functions
   - The chain of function calls is simplified

3. Expression simplification:
   - Arithmetic expressions like `(-0x6d5 + 0x58 + 0x11 * 0x62)` are evaluated
   - The loop boundaries are simplified to `i = 0; i < 10`
   - `total = 0x2 * 0x109e + -0xc * -0x16a + -0x3234` is evaluated to `total = 0`

4. Variable renaming:
   - Hex identifiers like `_0x38a2db` are removed

```mermaid
flowchart TD
    start["Obfuscated Code"] --> ArrayStep["Array Unpacking"]
    ArrayStep --> ProxyStep["Proxy Function Removal"]
    ProxyStep --> ExpressionStep["Expression Simplification"]
    ExpressionStep --> VariableStep["Variable Renaming"]
    VariableStep --> result["Deobfuscated Code"]
    
    subgraph "Deobfuscation Pipeline"
        direction LR
        mod1["ProxyRemover"]
        mod2["ExpressionSimplifier"]
        mod3["ArrayUnpacker"]
        mod4["DeadBranchRemover"]
        mod5["PropertySimplifier"]
        mod6["StringDecoder"]
        mod7["VariableRenamer"]
        
        mod1 --> mod2
        mod2 --> mod3
        mod3 --> mod2b["ExpressionSimplifier<br>(second pass)"]
        mod2b --> mod4
        mod4 --> mod5
        mod5 --> mod6
        mod6 --> mod7
    end
    
    ArrayStep -.-> mod3
    ProxyStep -.-> mod1
    ExpressionStep -.-> mod2
    ExpressionStep -.-> mod2b
    VariableStep -.-> mod7
```

Sources: [input/source.js:1-14](), [output/output.js:1-6]()

## Summary of Deobfuscation Techniques

The following table summarizes the main deobfuscation techniques demonstrated in these examples:

| Technique | Description | Example |
|-----------|-------------|---------|
| Array Unpacking | Replaces array references with their literal values | `a[0] + a[1]` → `'Hello' + 'World'` |
| Proxy Function Removal | Eliminates functions that simply wrap other functions | `function a(x) { return b(x); }` → direct call to `b(x)` |
| Expression Simplification | Evaluates constant expressions | `0x2 * 0x109e + -0x3234` → `0` |
| String Concatenation | Combines string literals | `'He' + 'llo'` → `'Hello'` |
| Property Simplification | Converts computed to static properties | `console['log']` → `console.log` |
| Variable Renaming | Renames obfuscated identifiers | `_0x1234` → meaningful names |

For more detailed information about each deobfuscation technique, see:
- [Proxy Function Removal](#3.1)
- [Expression Simplification](#3.2)
- [Array Unpacking](#3.3)
- [Variable Renaming](#3.4)
- [String Decoding](#3.5)
- [Property Simplification](#3.6)

Sources: [README.md:14-22]()

---

