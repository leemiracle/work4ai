<!-- source: DeepWiki mcp.deepwiki.com · repo ai/nanoid · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [jsr.json](jsr.json)
- [package.json](package.json)

</details>



Nano ID is a tiny, secure, URL-friendly, unique string ID generator for JavaScript. It provides an efficient alternative to UUID with a smaller footprint (only 118 bytes when minified and compressed) while maintaining similar collision resistance. This document covers the core architecture, features, and design principles of the Nano ID library.

For specific installation instructions, see [Installation and Usage](#1.1).

## Core Features

- **Small size**: 118 bytes (minified and brotlied), with no dependencies [package.json:84-85]().
- **Security**: Uses hardware random generators (Web Crypto API in browsers, `crypto` module in Node.js) [README.md:99-101]().
- **Fast**: 50% faster than native `crypto.randomUUID()` [README.md:15]().
- **URL-friendly**: Uses URL-safe characters (`A-Za-z0-9_-`) by default [README.md:157-158]().
- **Shorter IDs**: 21 symbols vs. 36 in UUID, with similar collision probability [README.md:17-18]().
- **Cross-platform**: Works in Node.js, browsers, React Native, and more [package.json:30-42]().
- **Portable**: Ported to over 20 programming languages [README.md:19-20]().

Sources: [package.json:4-19](), [README.md:8-20](), [README.md:157-158]()

## Architecture

Nano ID is designed with a modular architecture that separates core functionality from environment-specific implementations. The library provides different entry points for various environments while maintaining a consistent API via conditional exports [package.json:30-42]().

### System Architecture Diagram

```mermaid
graph TD
    subgraph "Core API Entrypoints"
        nanoidFn["nanoid()"]
        customAlphabetFn["customAlphabet()"]
        customRandomFn["customRandom()"]
        urlAlphabetConst["urlAlphabet"]
    end

    subgraph "Environment Implementations"
        nodeImpl["Node.js Implementation\nindex.js"]
        browserImpl["Browser/Web Implementation\nindex.browser.js"]
        nonSecureImpl["Non-secure Implementation\nnon-secure/index.js"]
    end

    subgraph "Random Sources"
        webCrypto["Web Crypto API\n(crypto.getRandomValues)"]
        nodeCrypto["Node.js crypto\n(node:crypto)"]
        mathRandom["Math.random()"]
    end

    nanoidFn --> nodeImpl
    nanoidFn --> browserImpl
    nanoidFn --> nonSecureImpl
    
    customAlphabetFn --> nodeImpl
    customAlphabetFn --> browserImpl
    customAlphabetFn --> nonSecureImpl
    
    customRandomFn --> nodeImpl
    customRandomFn --> browserImpl
    
    nodeImpl --> nodeCrypto
    browserImpl --> webCrypto
    nonSecureImpl --> mathRandom
    
    urlAlphabetConst --> nanoidFn
    urlAlphabetConst --> customAlphabetFn
```

Sources: [package.json:30-42](), [jsr.json:5-8](), [README.md:99-101]()

## ID Generation Process

The ID generation process in Nano ID follows a carefully designed workflow to ensure security, uniformity, and efficiency. It avoids the common "modulo bias" mistake by using a better algorithm for distribution [README.md:102-106]().

### Logic Flow Diagram

```mermaid
flowchart LR
    request["ID Request"] --> randomBytes["Generate\nRandom Bytes"]
    randomBytes --> mask["Apply Bit Mask\n(Uniform Distribution)"]
    mask --> map["Map to Alphabet\nCharacters"]
    map --> result["Return\nID String"]

    subgraph "Random Source Selection"
        crypto["Hardware RNG\n(Node.js or Web Crypto)"]
        nonSecure["Math.random()\n(nanoid/non-secure)"]
    end

    crypto --> randomBytes
    nonSecure -.-> randomBytes
```

The key steps in the ID generation process:
1. **Random bytes generation**: Uses hardware random number generators for security by default [README.md:99-101]().
2. **Bit masking**: Ensures uniform distribution by rejecting biased values [README.md:105-106]().
3. **Character mapping**: Maps the random bytes to characters from the `urlAlphabet` or a custom set [README.md:157-162]().
4. **String assembly**: Combines the characters into the final ID string.

Sources: [README.md:99-106](), [README.md:157-162]()

## API Overview

Nano ID provides a simple, consistent API across all environments with three main functions and one constant. It also supports TypeScript opaque types [CHANGELOG.md:82-84]().

### API Entity Map

```mermaid
classDiagram
    class nanoid {
        +function nanoid(size?: number): string
        Returns a URL-friendly ID with default (21) or specified length
    }
    
    class customAlphabet {
        +function customAlphabet(alphabet: string, size?: number): function
        Returns a function that generates IDs with custom alphabet and size
    }
    
    class customRandom {
        +function customRandom(alphabet: string, size: number, random: Function): function
        Returns a function that uses custom random byte generator
    }
    
    class urlAlphabet {
        +constant string
        Default URL-friendly characters: A-Za-z0-9_-
    }
    
    nanoid ..> urlAlphabet : uses
    customAlphabet ..> urlAlphabet : default option
    customRandom ..> urlAlphabet : default option
```

### Main Functions
1. **`nanoid(size?)`**: Generates a random ID with the default alphabet. Optional `size` defaults to 21 [README.md:157-170]().
2. **`customAlphabet(alphabet, size?)`**: Creates a custom ID generator with a specified alphabet [README.md:180-189]().
3. **`customRandom(alphabet, size, random)`**: Creates an ID generator with a custom random byte source [README.md:215-219]().
4. **`urlAlphabet`**: The default alphabet constant (`A-Za-z0-9_-`) [README.md:157]().

Sources: [README.md:155-225](), [CHANGELOG.md:82-84]()

## Size Optimization

Nano ID is heavily focused on minimizing code size. The library has strict size limits enforced by `size-limit` [package.json:80-108]():

| Component | Size Limit (Brotli) |
|-----------|------------|
| `nanoid` | 118 bytes |
| `customAlphabet` | 207 bytes |
| `urlAlphabet` | 47 bytes |
| `non-secure nanoid` | 93 bytes |

Size optimization is achieved through aggressive minification, no dependencies, and an ESM-first design [package.json:13-22]().

Sources: [package.json:80-108](), [README.md:13-14]()

## Security Considerations

Nano ID prioritizes security while maintaining a small footprint:
- **Unpredictability**: Uses hardware random generators instead of `Math.random()` [README.md:99-101]().
- **Uniformity**: Uses a better algorithm to ensure even distribution and prevent brute-force efficiency [README.md:102-106]().
- **Collision Probability**: Similar to UUID v4 (126 random bits vs 122 in UUID) [README.md:60-61]().

For applications where security isn't critical, a **non-secure** variant using `Math.random()` is available for environments without a crypto API [README.md:232-241]().

Sources: [README.md:59-71](), [README.md:94-115](), [README.md:232-241]()

## Environment Support

Nano ID works across multiple JavaScript environments via conditional exports in `package.json` [package.json:30-42]():
- **Node.js**: Support for versions `^22 || ^24 || >=26` [package.json:110]().
- **Browser**: Uses `index.browser.js` [package.json:33]().
- **React Native**: Uses `index.browser.js` [package.json:34]().
- **Deno/Bun**: Supported via JSR registry as `@sitnik/nanoid` [README.md:127-145](), [jsr.json:2]().

Sources: [package.json:30-42](), [package.json:110](), [README.md:127-145](), [jsr.json:1-8]()

## Comparison with UUID

Nano ID is comparable to UUID v4 (random-based) but optimized for the web:

| Feature | Nano ID | UUID v4 |
|---------|---------|---------|
| ID Length | 21 characters | 36 characters |
| Random Bits | 126 bits | 122 bits |
| Performance | ~20M ops/sec | ~8M ops/sec |
| URL Safe | Yes | No (includes `-`) |

Sources: [README.md:57-71](), [README.md:75-80]()

## Performance

Nano ID is significantly faster than standard UUID implementations [README.md:75-80]():

```text
nanoid                  20,434,827 ops/sec
customAlphabet          20,544,476 ops/sec
crypto.randomUUID       12,865,759 ops/sec
uuid v4                  7,930,104 ops/sec
```

Recent updates in version 6.0.0 made `nanoid()` and `customAlphabet()` 4 times faster [CHANGELOG.md:11]().

Sources: [README.md:72-92](), [CHANGELOG.md:9-11]()

---

