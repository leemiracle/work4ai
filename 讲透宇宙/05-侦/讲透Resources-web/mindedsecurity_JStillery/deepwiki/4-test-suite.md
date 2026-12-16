<!-- source: DeepWiki mcp.deepwiki.com · repo mindedsecurity/JStillery · page 4 Test Suite · fetched 2026-11-16 -->

# Test Suite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/tests.js](tests/tests.js)
- [tests/tests_OK/Infinity_NaN.js](tests/tests_OK/Infinity_NaN.js)
- [tests/tests_OK/expected_acc/Infinity_NaN.js](tests/tests_OK/expected_acc/Infinity_NaN.js)

</details>



The test suite validates the correctness and regression resistance of the deobfuscation engine. It relies on a Mocha-based runner located in `tests/tests.js` that scans a directory of input fixtures, deobfuscates each fixture through the engine, and compares the resulting code against accumulated expected baseline outputs.

```mermaid
graph TD
    A["tests/tests.js"] --> B["tests/tests_OK/"]
    A --> C["tests/tests_OK/expected_acc/"]
    B --> D["Input Fixture (.js)"]
    C --> E["Expected Baseline (.js)"]
    D --> F["esdeob.deobfuscate()"]
    F --> G["escodegen.generate()"]
    G --> H["Chai Expect Assertion"]
    E --> H
    
    classDef default stroke:#000,fill:none;
```
*Figure 4.1: Test execution pipeline matching input fixtures against expected accumulators.*

Sources: [tests/tests.js:1-52]()

---

## 4.1. Test Runner and Fixture Convention

The test infrastructure is coordinated by `tests/tests.js`, which uses Mocha and Chai to automate integration testing. The runner reads fixtures from `tests/tests_OK/` and compares their processed outputs against corresponding baseline files in `tests/tests_OK/expected_acc/`.

For details, see [Test Runner and Fixture Convention](#4.1).

Sources: [tests/tests.js:1-52]()

---

## 4.2. Obfuscation Test Cases

JStillery includes various representative test cases targeting common obfuscation techniques. These fixtures ensure that patterns such as heavy coercion, `eval` abstractions, prototype manipulation, global-to-window transformations, and array reversals are correctly simplified.

For details, see [Obfuscation Test Cases](#4.2).

Sources: [tests/tests_OK/expected_acc/Infinity_NaN.js:1-4]()

---

## 4.3. Language Semantics Test Cases

To maintain fidelity with standard JavaScript execution semantics, the test suite covers language edge cases, handling of runtime errors, control flow sequences, and modern ES6 constructs like template literals and tagged templates.

For details, see [Language Semantics Test Cases](#4.3).

Sources: [tests/tests_OK/Infinity_NaN.js:1-4](), [tests/tests_OK/expected_acc/Infinity_NaN.js:1-4]()

---

