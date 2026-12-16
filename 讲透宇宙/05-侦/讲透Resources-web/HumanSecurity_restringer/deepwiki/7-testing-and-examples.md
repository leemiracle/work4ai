<!-- source: DeepWiki mcp.deepwiki.com · repo HumanSecurity/restringer · page 7 Testing and Examples · fetched 2026-11-16 -->

# Testing and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/modules/safe/unwrapSimpleOperations.js](src/modules/safe/unwrapSimpleOperations.js)
- [tests/resources/evalOxd.js-deob.js](tests/resources/evalOxd.js-deob.js)
- [tests/resources/jsfuck.js](tests/resources/jsfuck.js)
- [tests/resources/jsfuck.js-deob.js](tests/resources/jsfuck.js-deob.js)
- [tests/samples.test.js](tests/samples.test.js)

</details>



This document covers REstringer's comprehensive testing framework and provides real-world examples of JavaScript deobfuscation. The testing system validates REstringer's effectiveness against diverse obfuscation techniques through sample-based verification, where obfuscated JavaScript files are processed and compared against expected deobfuscated outputs.

For information about the core deobfuscation architecture, see [Core Architecture](#3). For details about individual deobfuscation modules, see [Module System](#4).

## Testing Framework Architecture

REstringer employs a sample-based testing approach where real obfuscated JavaScript samples are deobfuscated and compared against known correct outputs. The framework is built using Node.js's native test runner and covers both individual module functionality and end-to-end deobfuscation scenarios.

### Test Organization Structure

```mermaid
graph TB
    subgraph "Test Categories"
        SAMPLES["samples.test.js<br/>End-to-end deobfuscation tests"]
        MODULES["modules/*.test.js<br/>Individual module tests"]
        UTILS["utils/*.test.js<br/>Utility function tests"]
    end
    
    subgraph "Test Resources"
        RESOURCE_DIR["tests/resources/<br/>Sample files directory"]
        OBFUSCATED["*.js<br/>Obfuscated samples"]
        DEOBFUSCATED["*.js-deob.js<br/>Expected outputs"]
    end
    
    subgraph "Test Execution"
        GET_DEOB["getDeobfuscatedCode()<br/>Helper function"]
        RESTRINGER_INSTANCE["new REstringer(code)<br/>Test instance"]
        COMPARISON["assert.strictEqual()<br/>Result validation"]
    end
    
    SAMPLES --> RESOURCE_DIR
    RESOURCE_DIR --> OBFUSCATED
    RESOURCE_DIR --> DEOBFUSCATED
    
    SAMPLES --> GET_DEOB
    GET_DEOB --> RESTRINGER_INSTANCE
    RESTRINGER_INSTANCE --> COMPARISON
    
    OBFUSCATED --> GET_DEOB
    DEOBFUSCATED --> COMPARISON
```

**Test Framework Flow**: The testing system reads obfuscated samples, processes them through REstringer, and validates results against expected deobfuscated outputs.

Sources: [tests/samples.test.js:1-106]()

### Sample Test Implementation Pattern

The core testing pattern follows a consistent structure across all sample tests:

```mermaid
flowchart TD
    READ_SAMPLE["readFileSync(sampleFilename)<br/>Load obfuscated code"]
    READ_EXPECTED["readFileSync(expectedSolutionFilename)<br/>Load expected result"]
    CREATE_RESTRINGER["new REstringer(code)<br/>Initialize deobfuscator"]
    SET_LOG_LEVEL["restringer.logger.setLogLevel(NONE)<br/>Suppress output"]
    DEOBFUSCATE["restringer.deobfuscate()<br/>Process code"]
    GET_RESULT["restringer.script<br/>Extract result"]
    ASSERT["assert.strictEqual(result, expected)<br/>Validate output"]
    
    READ_SAMPLE --> CREATE_RESTRINGER
    READ_EXPECTED --> ASSERT
    CREATE_RESTRINGER --> SET_LOG_LEVEL
    SET_LOG_LEVEL --> DEOBFUSCATE
    DEOBFUSCATE --> GET_RESULT
    GET_RESULT --> ASSERT
```

**Sample Test Pattern**: Each test loads an obfuscated file and its expected deobfuscated result, processes the obfuscated code through REstringer, and validates the output matches expectations.

Sources: [tests/samples.test.js:8-13](), [tests/samples.test.js:18-25]()

## Obfuscation Sample Categories

REstringer's test suite covers a comprehensive range of obfuscation techniques encountered in real-world scenarios, from simple string encoding to complex malware obfuscation.

### Supported Obfuscation Types

| Obfuscation Type | Sample File | Description | Status |
|------------------|-------------|-------------|--------|
| JSFuck | `jsfuck.js` | Extreme JavaScript obfuscation using only `[]()!+` characters | ✅ Active |
| Ant & Cockroach | `ant.js` | Custom obfuscation scheme with encoded identifiers | ✅ Active |
| New Function IIFE | `newFunc.js` | Dynamic function generation with immediate execution | ✅ Active |
| Hunter | `hunter.js` | Complex proxy-based obfuscation patterns | ✅ Active |
| Minimal Alphabet | `udu.js` | Variable names reduced to minimal character sets like `_$_` | ✅ Active |
| Prototype Calls | `prototypeCalls.js` | Method calls obfuscated through prototype manipulation | ✅ Active |
| Caesar Cipher | `caesar.js` | String rotation-based encoding | ⏸️ Skip (TODO: FIX) |
| eval(Ox$ Pattern | `evalOxd.js` | Complex eval-based obfuscation with custom decoders | ✅ Active |
| Obfuscator.io | `obfuscatorIo.js` | Output from popular online obfuscation service | ✅ Active |
| $s Pattern | `ds.js` | Single-character function name obfuscation | ✅ Active |
| Local Proxies | `localProxies.js` | Local variable access through proxy functions | ✅ Active |

Sources: [tests/samples.test.js:18-105]()

### JSFuck Deobfuscation Example

JSFuck represents the extreme end of JavaScript obfuscation, encoding all functionality using only six characters: `[]()!+`. REstringer successfully handles this esoteric obfuscation technique.

**Obfuscated JSFuck Sample**:
```javascript
[][(![]+[])[+[]]+(![]+[])[!+[]+!+[]]+(![]+[])[+!+[]]+(!![]+[])[+[]]][([][(![]+[])[+[]]+(![]+[])[!+[]+!+[]]+(![]+[])[+!+[]]+(!![]+[])[+[]]]+[])[!+[]+!+[]+!+[]]+(!![]+[][(![]+[])[+[]]+(![]+[])[!+[]+!+[]]+(![]+[])[+!+[]]+(!![]+[])[+[]]])[+!+[]+[+[]]]+([][[]]+[])[+!+[]]+(![]+[])[!+[]+!+[]+!+[]]+(!![]+[])[+[]]+(!![]+[])[+!+[]]+([][[]]+[])[+[]]+([][(![]+[])[+[]]+(![]+[])[!+[]+!+[]]+(![]+[])[+!+[]]+(!![]+[])[+[]]]+[])[!+[]+!+[]+!+[]]+(!![]+[])[+[]]+(!![]+[][(![]+[])[+[]]+(![]+[])[!+[]+!+[]]+(![]+[])[+!+[]]+(!![]+[])[+[]]])[+!+[]+[+[]]]+(!![]+[])[+!+[]]]((!![]+[])[+!+[]]+(!![]+[])[!+[]+!+[]+!+[]]+(!![]+[])[+[]]+([][[]]+[])[+[]]+(!![]+[])[+!+[]]+([][[]]+[])[+!+[]]+(+[![]]+[][(![]+[])[+[]]+(![]+[])[!+[]+!+[]]+(![]+[])[+!+[]]+(!![]+[])[+[]]])[+!+[]+[+!+[]]]+(!![]+[])[!+[]+!+[]+!+[]]+(+(!+[]+!+[]+!+[]+[+!+[]]))[(!![]+[])[+[]]+(!![]+[][(![]+[])[+[]]+(![]+[])[!+[]+!+[]]+(![]+[])[+!+[]]+(!![]+[])[+[]]])[+!+[]+[+[]]]+([]+[])[([][(![]+[])[+[]]+(![]+[])[!+[]+!+[]]+(![]+[])[+!+[]]+(!![]+[])[+[]]]+[])[!+[]+!+[]+!+[]]+(!![]+[][(![]+[])[+[]]+(![]+[])[!+[]+!+[]]+(![]+[])[+!+[]]+(!![]+[])[+[]]])[+!+[]+[+[]]]+([][[]]+[])[+!+[]]+(![]+[])[!+[]+!+[]+!+[]]+(!![]+[])[+[]]+(!![]+[])[+!+[]]+([][[]]+[])[+[]]+([][(![]+[])[+[]]+(![]+[])[!+[]+!+[]]+(![]+[])[+!+[]]+(!![]+[])[+[]]]+[])[!+[]+!+[]+!+[]]+(!![]+[])[+[]]+(!![]+[][(![]+[])[+[]]+(![]+[])[!+[]+!+[]]+(![]+[])[+!+[]]+(!![]+[])[+[]]])[+!+[]+[+[]]]+(!![]+[])[+!+[]]][([][[]]+[])[+!+[]]+(![]+[])[+!+[]]+((+[])[([][(![]+[])[+[]]+(![]+[])[!+[]+!+[]]+(![]+[])[+!+[]]+(!![]+[])[+[]]]+[])[!+[]+!+[]+!+[]]+(!![]+[][(![]+[])[+[]]+(![]+[])[!+[]+!+[]]+(![]+[])[+!+[]]+(!![]+[])[+[]]])[+!+[]+[+[]]]+([][[]]+[])[+!+[]]+(![]+[])[!+[]+!+[]+!+[]]+(!![]+[])[+[]]+(!![]+[])[+!+[]]+([][[]]+[])[+[]]+([][(![]+[])[+[]]+(![]+[])[!+[]+!+[]]+(![]+[])[+!+[]]+(!![]+[])[+[]]]+[])[!+[]+!+[]+!+[]]+(!![]+[])[+[]]+(!![]+[][(![]+[])[+[]]+(![]+[])[!+[]+!+[]]+(![]+[])[+!+[]]+(!![]+[])[+[]]])[+!+[]+[+[]]]+(!![]+[])[+!+[]]]+[])[+!+[]+[+!+[]]]+(!![]+[])[!+[]+!+[]+!+[]]]](!+[]+!+[]+!+[]+[!+[]+!+[]])+(![]+[])[+!+[]]+(![]+[])[!+[]+!+[]])()((![]+[])[+!+[]]+(![]+[])[!+[]+!+[]]+(!![]+[])[!+[]+!+[]+!+[]]+(!![]+[])[+!+[]]+(!![]+[])[+[]]+([][(![]+[])[+[]]+(![]+[])[!+[]+!+[]]+(![]+[])[+!+[]]+(!![]+[])[+[]]]+[])[+!+[]+[!+[]+!+[]+!+[]]]+[+!+[]]+([+[]]+![]+[][(![]+[])[+[]]+(![]+[])[!+[]+!+[]]+(![]+[])[+!+[]]+(!![]+[])[+[]]])[!+[]+!+[]+[+[]]])
```

**Deobfuscated Result**:
```javascript
alert(1);
```

Sources: [tests/resources/jsfuck.js:1](), [tests/resources/jsfuck.js-deob.js:1]()

## Real-World Malware Examples

REstringer's test suite includes samples from actual malware encountered in production environments, demonstrating its practical application in security analysis.

### Payment Form Injector Analysis

The `evalOxd.js` sample represents a sophisticated payment form injector that targets e-commerce checkout pages. This malware demonstrates advanced obfuscation techniques including custom string encoding and dynamic function generation.

```mermaid
graph TB
    subgraph "Malware Components"
        DECODER["Ox$(z, i)<br/>Custom string decoder function"]
        POLYFILL["polyfill()<br/>sendBeacon fallback implementation"]
        MONITOR["progress_()<br/>Form monitoring and data collection"]
        EXFIL["sendBeacon/XMLHttpRequest<br/>Data exfiltration to analytics endpoint"]
    end
    
    subgraph "Obfuscation Techniques"
        CHAR_SHUFFLE["Character array shuffling<br/>String obfuscation via permutation"]
        FUNC_WRAP["Function wrapping<br/>Simple operations hidden in functions"]
        EVAL_BASED["eval() generation<br/>Dynamic code construction"]
        VAR_RENAME["Variable renaming<br/>Meaningful names obfuscated"]
    end
    
    subgraph "Target Detection"
        URL_CHECK["RegExp test<br/>onepage|checkout|onestep|payment"]
        FORM_SELECTORS["jQuery selectors<br/>input, checkbox, textarea, select"]
        BUTTON_EVENTS["Event handlers<br/>Place Order button clicks"]
    end
    
    DECODER --> CHAR_SHUFFLE
    POLYFILL --> FUNC_WRAP
    MONITOR --> EVAL_BASED
    EXFIL --> VAR_RENAME
    
    URL_CHECK --> MONITOR
    FORM_SELECTORS --> MONITOR
    BUTTON_EVENTS --> MONITOR
```

**Malware Deobfuscation Process**: The payment form injector uses multiple layers of obfuscation including custom string encoding, function wrapping, and dynamic code generation to hide its data collection and exfiltration capabilities.

After deobfuscation, the malware reveals its true functionality:

| Component | Obfuscated Pattern | Deobfuscated Function |
|-----------|-------------------|----------------------|
| String Decoder | `Ox$(z, i)` with character shuffling | Clear string decoding algorithm |
| DOM Monitoring | Wrapped jQuery selectors | `input, checkbox, textarea, select` targeting |
| Data Collection | Encoded localStorage operations | Credit card form data harvesting |
| Exfiltration | Obfuscated endpoint URL | `https://www.gocgle-analytics.com/__utm.gif` |
| Anti-Detection | Obfuscated DevTools detection | Window size monitoring for developer tools |

Sources: [tests/resources/evalOxd.js-deob.js:1-571]()

### Module Testing Examples

Individual modules are tested to ensure proper functionality in isolation. The `unwrapSimpleOperations` module demonstrates the testing approach for safe deobfuscation modules.

```mermaid
graph LR
    subgraph "Input Patterns"
        BINARY_WRAP["function(a,b){return a+b;}<br/>Binary operation wrapper"]
        UNARY_WRAP["function(a){return !a;}<br/>Unary operation wrapper"]
        LOGICAL_WRAP["function(a,b){return a&&b;}<br/>Logical operation wrapper"]
    end
    
    subgraph "unwrapSimpleOperations Module"
        MATCH_BINARY["matchBinaryOrLogical()<br/>Pattern detection"]
        MATCH_UNARY["matchUnaryOrUpdate()<br/>Pattern detection"]
        HANDLE_BINARY["handleBinaryOrLogical()<br/>AST transformation"]
        HANDLE_UNARY["handleUnaryAndUpdate()<br/>AST transformation"]
    end
    
    subgraph "Output Results"
        DIRECT_BINARY["a + b<br/>Direct binary expression"]
        DIRECT_UNARY["!a<br/>Direct unary expression"]
        DIRECT_LOGICAL["a && b<br/>Direct logical expression"]
    end
    
    BINARY_WRAP --> MATCH_BINARY
    UNARY_WRAP --> MATCH_UNARY
    LOGICAL_WRAP --> MATCH_BINARY
    
    MATCH_BINARY --> HANDLE_BINARY
    MATCH_UNARY --> HANDLE_UNARY
    
    HANDLE_BINARY --> DIRECT_BINARY
    HANDLE_BINARY --> DIRECT_LOGICAL
    HANDLE_UNARY --> DIRECT_UNARY
```

**Module Testing Pattern**: Individual modules like `unwrapSimpleOperations` are tested by providing specific obfuscated patterns and verifying the correct AST transformations are applied.

Sources: [src/modules/safe/unwrapSimpleOperations.js:1-93]()

## Running Tests

The test suite is executed through npm scripts and integrates with the CI/CD pipeline for continuous validation across multiple Node.js versions.

### Test Execution Commands

```mermaid
flowchart TD
    NPM_TEST["npm test<br/>Run all tests"]
    NODE_TEST["node --test<br/>Native Node.js test runner"]
    CI_MATRIX["GitHub Actions<br/>Node.js 18.x, 20.x, 22.x"]
    
    subgraph "Test Categories"
        SAMPLES_EXEC["samples.test.js<br/>End-to-end validation"]
        MODULE_EXEC["modules/*.test.js<br/>Individual module tests"]
        UTILS_EXEC["utils/*.test.js<br/>Utility function tests"]
    end
    
    NPM_TEST --> NODE_TEST
    NODE_TEST --> SAMPLES_EXEC
    NODE_TEST --> MODULE_EXEC
    NODE_TEST --> UTILS_EXEC
    
    CI_MATRIX --> NPM_TEST
```

**Test Execution Flow**: Tests run through Node.js's native test runner and are automatically executed across multiple Node.js versions in the CI pipeline.

The test framework provides comprehensive coverage of REstringer's deobfuscation capabilities, validating both individual module functionality and end-to-end deobfuscation scenarios against real-world obfuscated JavaScript samples.

Sources: [tests/samples.test.js:1-106]()

---

