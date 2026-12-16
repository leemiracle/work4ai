<!-- source: DeepWiki mcp.deepwiki.com · repo ai/nanoid · page 3 Implementation Details · fetched 2026-11-19 -->

# Implementation Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [index.browser.js](index.browser.js)
- [index.js](index.js)
- [jsr.json](jsr.json)

</details>



This document provides a technical overview of Nano ID's internal architecture and key implementation decisions. It explores how the library generates IDs, optimizes performance through pooling and bitwise operations, and handles cross-environment compatibility.

For specifics on random number generation, see [Random Number Generation](#3.1). For size-related details, see [Size Optimization](#3.2).

## Core Architecture

Nano ID uses different implementation strategies based on the JavaScript environment while maintaining a unified API surface. The library provides a high-performance implementation for Node.js (utilizing `Buffer` and string pooling) and a lightweight implementation for browsers and other environments.

```mermaid
flowchart TB
    subgraph "Entrypoints"
        node["Node.js Implementation<br>(index.js)"]
        browser["Browser Implementation<br>(index.browser.js)"]
        nonsecure["Non-secure Variant<br>(non-secure/index.js)"]
    end

    subgraph "Shared API Surface"
        nanoid["nanoid()"]
        customAlphabet["customAlphabet()"]
        customRandom["customRandom()"]
        urlAlphabet["urlAlphabet"]
    end

    subgraph "Random Sources"
        nodecrypto["crypto.getRandomValues<br>(Node Web Crypto)"]
        webcrypto["crypto.getRandomValues<br>(Web Crypto API)"]
        mathrand["Math.random()"]
    end

    node --> nanoid
    node --> customAlphabet
    node --> customRandom
    
    browser --> nanoid
    browser --> customAlphabet
    browser --> customRandom
    
    nonsecure --> nanoid
    nonsecure --> customAlphabet
    
    node --> nodecrypto
    browser --> webcrypto
    nonsecure --> mathrand
```

Sources: [index.js:1-177](), [index.browser.js:1-84](), [non-secure/index.js:1-29]()

## ID Generation Logic

The library follows a strict process to ensure IDs are secure, uniform, and fast:
1. **Entropy Collection**: Secure random bytes are gathered via `crypto.getRandomValues`.
2. **Rejection Sampling**: Bytes are filtered to eliminate "modulo bias," ensuring every character in the alphabet has an equal mathematical probability of appearing.
3. **Alphabet Mapping**: Random bytes are mapped to the provided alphabet using bitwise masks for performance.

### Uniform Distribution via Masking
To avoid modulo bias, Nano ID calculates a `mask` based on the alphabet length. This mask is the smallest `2^n - 1` that covers all alphabet indexes.

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        bias["Avoid Modulo Bias"]
        perf["High Performance"]
    end

    subgraph "Code Entity Space"
        maskCalc["mask = (2 << (31 - Math.clz32((alphabetLen - 1) | 1))) - 1"]
        rejection["if (index < alphabetLen)"]
        lookup["charCodes[index]"]
    end

    bias --> rejection
    perf --> maskCalc
    maskCalc -.-> index["index = randomByte & mask"]
    index -.-> rejection
    rejection -.-> lookup
```

Sources: [index.js:117-119](), [index.js:161-167](), [index.browser.js:79-81]()

## Performance Optimizations

### String Pooling (Node.js)
In Node.js, Nano ID uses a geometric string pool strategy to minimize the cost of string concatenation and random byte generation. Instead of generating one ID at a time, it pre-fills a `pool` string and returns slices using `substring()`.

*   **Initial Size**: The pool starts at the requested ID size.
*   **Geometric Growth**: The pool grows by a factor of 16 each refill, up to `POOL_MAX`.
*   **Buffer Conversion**: Uses `buffer.toString('latin1')` for the fastest possible conversion from bytes to strings.

```mermaid
flowchart TD
    subgraph "Node.js customAlphabet() Internal State"
        pool["pool (String)"]
        offset["poolOffset (Number)"]
        next["poolNext (Number)"]
    end

    request["Call generated function(size)"]
    check{"poolOffset + size > pool.length?"}
    refill["Refill Pool"]
    alloc["Buffer.allocUnsafe(target)"]
    fill["fillRandom(buffer)"]
    toString["pool = buffer.toString('latin1')"]
    slice["Return pool.substring(...)"]

    request --> check
    check -- "Yes" --> refill
    refill --> alloc --> fill --> toString --> slice
    check -- "No" --> slice
```

Sources: [index.js:129-131](), [index.js:139-173]()

### Rejection Sampling and Step Size
For alphabets that are not a power of two, Nano ID calculates a `step` size—how many random bytes to request at once. It uses a multiplier of `1.6` to ensure that even with rejections, the library rarely needs to make a second system call for entropy.

Sources: [index.js:68](), [index.js:154-156](), [index.browser.js:51]()

## Implementation Variants

### Node.js (`index.js`)
*   Uses `Buffer` for memory management [index.js:24]().
*   Implements `fillRandom` to handle the `GET_RANDOM_LIMIT` (64KB) restriction of the Web Crypto API [index.js:5-16]().
*   Features the advanced string pool optimization [index.js:129-174]().

### Browser (`index.browser.js`)
*   Optimized for bundle size (approx. 118 bytes).
*   Uses `Uint8Array` directly [index.browser.js:10]().
*   Does not include the string pool to keep the footprint minimal for frontend applications.

### Non-Secure (`non-secure/index.js`)
*   Uses `Math.random()` for environments where a CSP or legacy system prevents access to `crypto`.
*   Identical API to the secure version, allowing for easy fallback.

For details on how these are delivered, see [Cross-environment Support](#3.3).

## Key Constants

| Constant | Value | Purpose |
| :--- | :--- | :--- |
| `GET_RANDOM_LIMIT` | `65536` | Max bytes allowed in a single `crypto.getRandomValues` call [index.js:7](). |
| `POOL_MAX` | `32768` | Maximum size of the pre-generated string pool [index.js:94](). |
| `urlAlphabet` | `A-Za-z0-9_-` | The default 64-character URL-safe alphabet [url-alphabet/index.js:1](). |

Sources: [index.js:7](), [index.js:94](), [url-alphabet/index.js:1]()

---

