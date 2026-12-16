<!-- source: DeepWiki mcp.deepwiki.com · repo ai/nanoid · page 2 API Reference · fetched 2026-11-19 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [index.browser.js](index.browser.js)
- [index.d.ts](index.d.ts)
- [index.js](index.js)
- [non-secure/index.d.ts](non-secure/index.d.ts)

</details>



This document provides a comprehensive reference of all public functions and values exported by the `nanoid` library. It covers parameter details, return types, and specific behaviors of each API across different environments.

## API Overview

`nanoid` exports five main APIs that serve different use cases, from simple ID generation to fully customized IDs with custom alphabets and random generators.

### Relationship Diagram

The following diagram maps the relationship between natural language requirements and the specific code entities provided by the library.

**Diagram: API Entity Mapping**
```mermaid
flowchart TD
    subgraph "Natural Language Requirements"
        secure["Secure, URL-safe IDs"]
        customChars["Custom character sets"]
        customGen["External entropy source"]
        lowSecurity["High performance, non-secure"]
    end

    subgraph "Code Entity Space (API)"
        nanoid["nanoid()"]
        customAlphabet["customAlphabet()"]
        customRandom["customRandom()"]
        urlAlphabet["urlAlphabet"]
        random["random()"]
        nonSecure["nanoid/non-secure"]
    end

    secure --- nanoid
    secure --- urlAlphabet
    customChars --- customAlphabet
    customGen --- customRandom
    customGen --- random
    lowSecurity --- nonSecure

    nanoid -.->|"uses"| urlAlphabet
    customAlphabet -.->|"wraps"| customRandom
    nanoid -.->|"default size 21"| size21[21 symbols]
```
Sources: [index.d.ts:1-106](), [non-secure/index.d.ts:1-48]()

## Core Functions

The core functions are exported from the main entry point and utilize cryptographically secure random number generators. For a deep dive into these functions, see [Core Functions](#2.1).

### `nanoid(size?)`
The primary function for generating secure, URL-friendly unique IDs. It uses the `urlAlphabet` by default.
*   **Parameters:** `size` (optional number, defaults to 21).
*   **Returns:** A random string.
*   **Implementation:** Uses `crypto.getRandomValues` via `fillRandom` [index.js:9-16]() and implements a string pool optimization in Node.js [index.js:121-131]().

### `customAlphabet(alphabet, defaultSize?)`
Creates a reusable ID generator function using a provided string of characters.
*   **Parameters:** `alphabet` (string), `defaultSize` (number).
*   **Constraint:** Alphabet should be 256 symbols or less [index.d.ts:33-34]().
*   **Optimization:** Uses bitmasking to avoid modulo bias [index.js:119]().

### `customRandom(alphabet, defaultSize, getRandom)`
The low-level customization API allowing for a custom entropy source.
*   **Parameters:** `alphabet` (string), `defaultSize` (number), `getRandom` (function returning `Uint8Array`).
*   **Logic:** Calculates a `step` size to minimize expensive system calls for entropy [index.js:66-68]().

### `random(bytes)`
A helper that returns a `Uint8Array` of secure random bytes. In Node.js, it uses `Buffer.allocUnsafe` for performance [index.js:24]().

### `urlAlphabet`
A constant string containing `A-Za-z0-9_-`.

Sources: [index.js:1-177](), [index.d.ts:1-106](), [index.browser.js:1-84]()

## Non-secure Variant

For environments where cryptographic security is not required or hardware random generators are unavailable, `nanoid` provides a non-secure version.

**Diagram: Secure vs Non-secure Execution Flow**
```mermaid
flowchart LR
    subgraph "Secure Path (index.js)"
        S1["customAlphabet()"] --> S2["random()"]
        S2 --> S3["crypto.getRandomValues()"]
    end

    subgraph "Non-secure Path (non-secure/index.js)"
        NS1["customAlphabet()"] --> NS2["Math.random()"]
    end

    S3 --> OutS["Secure ID"]
    NS2 --> OutNS["Predictable ID"]
```

For detailed trade-offs and usage, see [Non-secure Variant](#2.2).

Sources: [non-secure/index.d.ts:1-48]()

## Command Line Interface

`nanoid` includes a CLI tool for generating IDs directly from the terminal.
*   **Path:** `bin/nanoid.js`
*   **Options:** Supports `--size`, `--alphabet`, `--version`, and `--help`.

For examples and full option descriptions, see [Command Line Interface](#2.3).

Sources: [bin/nanoid.js:1-55]()

## Environment-specific Behavior

The library uses conditional exports to provide the best implementation for each environment:
*   **Node.js:** Uses `index.js` with `Buffer` and a geometric string pool [index.js:127-131]().
*   **Browser/React Native:** Uses `index.browser.js` which relies directly on the Web Crypto API [index.browser.js:10]().

Sources: [index.js:89-131](), [index.browser.js:1-84]()

## Type Support

All generator functions support **TypeScript Opaque Types**. By providing a generic `Type`, the returned ID will be treated as that specific type rather than a generic string, helping prevent logic errors where different types of IDs (e.g., `UserId` vs `OrderId`) might be swapped.

```typescript
export function nanoid<Type extends string>(size?: number): Type
```
Sources: [index.d.ts:25-28](), [index.d.ts:78-82]()

---

