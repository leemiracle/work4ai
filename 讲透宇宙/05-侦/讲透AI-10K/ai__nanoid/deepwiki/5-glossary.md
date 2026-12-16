<!-- source: DeepWiki mcp.deepwiki.com · repo ai/nanoid · page 5 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [index.browser.js](index.browser.js)
- [index.d.ts](index.d.ts)
- [index.js](index.js)
- [jsr.json](jsr.json)
- [non-secure/index.d.ts](non-secure/index.d.ts)
- [non-secure/index.js](non-secure/index.js)
- [package.json](package.json)
- [url-alphabet/index.js](url-alphabet/index.js)

</details>



This page provides definitions for technical terms, codebase-specific jargon, and domain concepts used within the `nanoid` repository. It is intended to assist onboarding engineers in understanding the internal mechanics and architectural constraints of the library.

## Core Concepts

### URL Alphabet
The default set of 64 symbols used by Nano ID. It consists of `A-Z`, `a-z`, `0-9`, `_`, and `-`. The specific arrangement of characters is optimized for maximum compression efficiency under Gzip and Brotli.
*   **Definition**: [url-alphabet/index.js:11-12]()
*   **Usage in Core**: [index.js:177-177]()
*   **Usage in Browser**: [index.browser.js:81-81]()

### Modulo Bias
A statistical phenomenon where some symbols in an alphabet become more likely to appear than others when using `random_byte % alphabet_length` if the range of the random byte (0-255) is not a multiple of the alphabet length. Nano ID eliminates this via **Rejection Sampling**.
*   **Detailed explanation in code**: [index.js:30-40]()
*   **Implementation**: [index.js:78-83]()

### Rejection Sampling
The process of discarding random bytes that fall outside of a "safe" range to ensure a perfectly uniform distribution of characters.
*   **safeByteCutoff**: The threshold calculated as `256 - (256 % alphabet.length)`. Any byte equal to or greater than this value is rejected. [index.js:40-40]()
*   **Logic**: [index.js:80-83]()

### String Pool
An optimization in the Node.js implementation that pre-generates random IDs into a large string buffer. Instead of per-character concatenation, IDs are extracted using `substring()`. This significantly reduces the overhead of string allocation and garbage collection.
*   **POOL_MAX**: The upper limit for the pre-generated pool, set to 32,768 bytes (half of `GET_RANDOM_LIMIT`). [index.js:94-94]()
*   **Geometric Growth**: The pool starts small and grows 16x larger each refill until reaching `POOL_MAX`. [index.js:140-141]()

### Masking
For alphabets with a length that is a power of two, Nano ID uses bitwise `& mask` instead of the modulo operator or rejection sampling. This is significantly faster and inherently avoids bias.
*   **Mask Calculation**: [index.js:119-119]()
*   **Masking logic**: [index.js:55-55]() [index.browser.js:81-81]()

## Key Implementation Parameters

| Constant | Value | Purpose |
| :--- | :--- | :--- |
| `GET_RANDOM_LIMIT` | `65536` | Maximum bytes requested from `crypto.getRandomValues` in a single call to avoid environment-specific errors. [index.js:7-7]() |
| `step` | `Math.ceil(...)` | The number of random bytes to request to account for potential rejections, calculated using a magic number `1.6`. [index.js:68-68]() |
| `defaultSize` | `21` | The default ID length chosen to match the collision probability of UUID v4. [index.js:96-96]() |

## System Architecture Diagrams

### Random Generation Data Flow (Node.js)
This diagram maps the natural language concept of "Generating a Secure ID" to the specific entities in `index.js`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["Request ID (size)"]
        Pool["String Pool"]
        Entropy["Hardware Entropy"]
    end

    subgraph "Code Entity Space (index.js)"
        Function_nanoid["nanoid()"]
        Function_customAlphabet["customAlphabet()"]
        Function_fillRandom["fillRandom()"]
        Var_pool["let pool = ''"]
        Var_charCodes["let charCodes = Uint8Array"]
        Crypto["crypto.getRandomValues()"]
    end

    Input --> Function_nanoid
    Function_nanoid --> Function_customAlphabet
    Function_customAlphabet -- "Check poolOffset" --> Var_pool
    Var_pool -- "If empty/exhausted" --> Function_fillRandom
    Function_fillRandom --> Crypto
    Crypto -- "Raw Bytes" --> Var_charCodes
    Var_charCodes -- "toString('latin1')" --> Var_pool
    Var_pool -- "substring()" --> Output["Generated ID String"]
```
**Sources**: [index.js:9-16](), [index.js:129-131](), [index.js:169-174](), [index.js:177-177]()

### Cross-Environment Entry Points
Nano ID uses conditional exports to provide optimized versions for Node.js, Browsers, and React Native.

```mermaid
graph LR
    subgraph "Environment Detection"
        NodeJS["Node.js Runtime"]
        Browser["Web Browser"]
        RN["React Native"]
    end

    subgraph "Entry Point (package.json)"
        Export_Default["exports['.'].default"]
        Export_Browser["exports['.'].browser"]
        Export_RN["exports['.'].react-native"]
    end

    subgraph "Implementation Files"
        File_Index["index.js (Node.js)"]
        File_Browser["index.browser.js (Web/RN)"]
    end

    NodeJS --> Export_Default --> File_Index
    Browser --> Export_Browser --> File_Browser
    RN --> Export_RN --> File_Browser
```
**Sources**: [package.json:30-36](), [index.js:1-177](), [index.browser.js:1-84]()

## Tooling and Metrics

### Opaque Types
TypeScript support for "branding" strings, allowing engineers to ensure that a string passed to a function is specifically a `NanoID` and not just any `string`.
*   **Definition**: [index.d.ts:25-28]()

### Size Limit
The project strictly enforces a size limit of 118 bytes (minified + brotli) for the main `nanoid` export to ensure it remains the smallest secure ID generator available.
*   **Configuration**: [package.json:80-108]()
*   **NPM script**: `pnpm run test:size` [package.json:48-48]()

### Non-Secure Variant
A version of Nano ID that uses `Math.random()` instead of `crypto`. It is intended for non-security-critical environments where the Web Crypto API is unavailable.
*   **Path**: `non-secure/index.js` [non-secure/index.js:1-29]()
*   **Trade-off**: Faster and smaller, but predictable and higher collision risk. [non-secure/index.d.ts:2-5]()

**Sources:**
- [index.js:7-177]()
- [index.browser.js:1-84]()
- [url-alphabet/index.js:1-12]()
- [package.json:30-108]()
- [non-secure/index.js:1-29]()
- [index.d.ts:25-106]()
- [non-secure/index.d.ts:1-48]()