# Page: Overview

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

# Page: Installation and Usage

# Installation and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.ar.md](README.ar.md)
- [README.id-ID.md](README.id-ID.md)
- [README.ja.md](README.ja.md)
- [README.ko.md](README.ko.md)
- [README.md](README.md)
- [README.ru.md](README.ru.md)
- [README.zh-CN.md](README.zh-CN.md)

</details>



This page provides detailed instructions for installing and using the `nanoid` library. `nanoid` is a tiny, secure, URL-friendly, unique string ID generator for JavaScript. It is designed to be a faster and more compact alternative to UUID v4 [README.md:57-70]().

## Installation Methods

Nanoid can be installed and used in several different ways depending on your project's environment and requirements. It supports modern browsers, Node.js, and React Native [README.md:23-29]().

### Natural Language to Code Entity Mapping: Installation

```mermaid
flowchart TD
    subgraph "Installation Methods"
        ESM["ESM (Modern JS)<br>npm install nanoid"]
        CJS["CommonJS<br>npm install nanoid@3"]
        JSR["JSR Registry<br>npx jsr add @sitnik/nanoid"]
        CDN["CDN<br>Import from URL"]
    end
    
    subgraph "Environment Support"
        node["Node.js"]
        browser["Browsers"]
        react["React"]
        reactNative["React Native"]
        deno["Deno"]
    end
    
    ESM --> node & browser & react & reactNative
    CJS --> node
    JSR --> node & deno
    CDN --> browser
    
    classDef default stroke-width:1px;
```

**Sources:** [README.md:121-153](), [package.json:32-46]()

### ESM Installation
For modern JavaScript projects using ES modules:
```bash
npm install nanoid
```
This is the recommended method. The library uses conditional exports to provide the correct version for Node.js and browsers [package.json:32-46]().

### CommonJS Installation
If your project uses CommonJS (`require`), you have two primary options:
1. **Node.js 22.12+**: Use `require('nanoid')` directly as it supports ESM imports.
2. **Legacy Node.js**: Install the previous major version:
   ```bash
   npm install nanoid@3
   ```

### JSR Installation
For projects using the [JSR](https://jsr.io) registry, which offers open governance and native TypeScript support [README.md:127-130]():
```bash
npx jsr add @sitnik/nanoid
```
For Deno specifically [README.md:143-144]():
```bash
deno add jsr:@sitnik/nanoid
```

### CDN Usage
For quick prototyping, you can load `nanoid` directly from a CDN [README.md:148-152]():
```js
import { nanoid } from 'https://cdn.jsdelivr.net/npm/nanoid/nanoid.js'
```

**Sources:** [README.md:121-153](), [package.json:32-46]()

## Basic Usage

Nanoid provides several functions for generating unique IDs, with different levels of customization regarding character sets and randomness sources.

### Natural Language to Code Entity Mapping: API Functions

```mermaid
flowchart TD
    subgraph "API Functions"
        fn_nanoid["nanoid(size?: number)"]
        fn_customAlphabet["customAlphabet(alphabet: string, size?: number)"]
        fn_customRandom["customRandom(alphabet: string, size: number, random: Function)"]
        const_urlAlphabet["urlAlphabet"]
    end
    
    subgraph "Random Sources"
        nodeCrypto["Node.js 'crypto' module"]
        webCrypto["Web Crypto API"]
        mathRandom["Math.random()"]
    end
    
    fn_nanoid -->|"Uses secure"| nodeCrypto & webCrypto
    fn_nanoid -->|"Uses"| const_urlAlphabet
    fn_customAlphabet -->|"Secure"| nodeCrypto & webCrypto
    fn_customRandom -->|"User-defined"| mathRandom
    
    classDef default stroke-width:1px;
```

**Sources:** [README.md:155-213](), [index.js:1-68]()

### Default Implementation
The `nanoid` function generates a 21-character ID using URL-friendly symbols (`A-Za-z0-9_-`) by default [README.md:157-163]().
```js
import { nanoid } from 'nanoid'
model.id = nanoid() //=> "V1StGXR8_Z5jdHi6B-myT"
```
You can override the length by passing a `size` argument [README.md:168-169]():
```js
nanoid(10) //=> "IRFa-VaY2b"
```

### Custom Alphabet
The `customAlphabet` function allows you to define a specific set of characters and a default ID size [README.md:182-189]().
```js
import { customAlphabet } from 'nanoid'
const nanoid = customAlphabet('1234567890abcdef', 10)
model.id = nanoid() //=> "4f90d13a42"
```
**Constraint:** The alphabet must contain 256 symbols or less to ensure the security of the internal generator algorithm [README.md:201-202]().

### Non-Secure Variant
For environments without a hardware random generator, or where security is not a priority, a non-secure version is available [README.md:217-223]().
```js
import { nanoid } from 'nanoid/non-secure'
const id = nanoid() //=> "Uakgb_J5m9g-0JDMbcJqLJ"
```
*Note: The non-secure version is actually slower than the secure version in most environments and should only be used when necessary [README.md:224-225]().*

**Sources:** [README.md:155-225](), [index.js:1-68](), [non-secure/index.js:1-29]()

## Environment-Specific Usage

### React
Do not use `nanoid()` to generate `key` props in React lists. Keys must be stable across renders to maintain component state and performance [README.md:230-247]().
* **Recommended:** Use stable IDs from your database.
* **Alternative:** Use the index as a key (if the list is static).
* **Form Elements:** Use the native `useId` hook (React 18+) for linking labels to inputs [README.md:267-269]().

### React Native
React Native lacks a built-in random generator. You must use a polyfill [README.md:273-281]():
1. Install `react-native-get-random-values`.
2. Import it **before** `nanoid`.
```js
import 'react-native-get-random-values'
import { nanoid } from 'nanoid'
```

### PouchDB and CouchDB
Since these databases do not allow IDs to start with an underscore (`_`), and `nanoid` may include underscores, always add a prefix [README.md:287-298]():
```js
db.put({
  _id: 'id' + nanoid(),
  ...
})
```

**Sources:** [README.md:230-298]()

## Command Line Interface (CLI)

Nanoid includes a CLI tool for generating IDs directly in the terminal [README.md:301-303]().

```bash
npx nanoid
# => "LZfXLFzPPR4NNrgjlWDxn"
```

### CLI Options
The CLI supports the following arguments [bin/nanoid.js:4-23]():
* `--size` / `-s`: Set the length of the generated ID.
* `--alphabet` / `-a`: Define a custom character set (requires `--size`).

**Example:**
```bash
npx nanoid --alphabet abc --size 15
# => "bccbcabaabaccab"
```

**Sources:** [README.md:301-325](), [bin/nanoid.js:1-42]()

---

# Page: API Reference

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

# Page: Core Functions

# Core Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [index.d.ts](index.d.ts)
- [index.js](index.js)
- [non-secure/index.d.ts](non-secure/index.d.ts)
- [url-alphabet/index.js](url-alphabet/index.js)

</details>



This page details the main functions exported from the primary entrypoint of the `nanoid` library. These functions provide the mechanism for generating secure, unique, and URL-friendly identifiers.

## Overview

The core API consists of four functions and one string constant. The library is designed to be as small as possible (118 bytes minified and brotlied) while maintaining cryptographic security and uniform distribution.

| Function/Constant | Purpose | Default Size | Implementation Strategy |
| :--- | :--- | :--- | :--- |
| `nanoid()` | Default secure ID generator | 21 | String Pool + Rejection Sampling |
| `customAlphabet()` | Custom alphabet generator | 21 | String Pool + Rejection Sampling |
| `customRandom()` | Low-level generator with custom RNG | User-defined | Direct Mapping / Rejection Sampling |
| `random()` | Secure random byte generator | N/A | `crypto.getRandomValues` |
| `urlAlphabet` | Default 64-character set | 64 | Static string |

Sources: [index.js:177-177](), [index.js:96-96](), [index.js:29-29](), [index.js:18-18](), [url-alphabet/index.js:11-12]()

## API Hierarchy and Data Flow

The following diagram illustrates how the core functions interact. Note that `nanoid` is a pre-configured instance of `customAlphabet` using the `urlAlphabet`.

```mermaid
graph TD
    subgraph "Public API"
        nanoid["nanoid(size)"]
        customAlphabet["customAlphabet(alphabet, size)"]
        customRandom["customRandom(alphabet, size, getRandom)"]
        random["random(bytes)"]
        urlAlphabet["urlAlphabet"]
    end

    subgraph "Internal Logic"
        fillRandom["fillRandom(buffer)"]
        stringPool["String Pool (pool, poolOffset)"]
        rejectionSampling["Rejection Sampling (mask)"]
    end

    urlAlphabet --> nanoid
    nanoid -- "uses" --> customAlphabet
    customAlphabet -- "uses" --> customRandom
    customAlphabet -- "uses" --> random
    customAlphabet -- "uses" --> stringPool
    customRandom -- "uses" --> rejectionSampling
    random -- "calls" --> fillRandom
    fillRandom -- "calls" --> crypto["crypto.getRandomValues"]
```

Sources: [index.js:9-27](), [index.js:29-87](), [index.js:96-177]()

## Function Details

### nanoid()
The standard secure ID generator. It uses the `urlAlphabet` (`A-Za-z0-9_-`) and a default size of 21 characters to provide collision resistance similar to UUID v4.

*   **Parameters**: `size?: number` (Default: 21).
*   **Returns**: `Type extends string` (Opaque type support).
*   **Behavior**: It utilizes a geometric string pool to minimize the cost of string allocations and system calls for entropy.

Sources: [index.js:177-177](), [index.d.ts:28-28]()

### customAlphabet()
Creates a generator function using a user-defined alphabet.

*   **Parameters**:
    *   `alphabet: string`: A string of up to 256 characters.
    *   `defaultSize?: number`: Default ID length (Default: 21).
*   **Returns**: `(size?: number) => Type`.
*   **Optimization**: If the alphabet contains only single-byte characters (ASCII), it uses a high-performance path involving a `Uint8Array` of `charCodes` and `Buffer.toString('latin1')` to fill a string pool.

Sources: [index.js:96-115](), [index.js:169-173](), [index.d.ts:47-50]()

### customRandom()
The low-level primitive for building custom generators, often used when a non-standard source of randomness is required (e.g., a hardware device or a specific seedable PRNG).

*   **Parameters**:
    *   `alphabet: string`: The characters to use.
    *   `defaultSize: number`: The default ID length.
    *   `getRandom: (bytes: number) => Uint8Array`: A function returning random bytes.
*   **Logic**:
    *   **Power-of-two alphabets**: Uses a bitwise `& mask` for maximum speed.
    *   **Non-power-of-two**: Uses **Rejection Sampling** with a `safeByteCutoff` to eliminate modulo bias, ensuring every character has an equal mathematical probability.

Sources: [index.js:29-87](), [index.d.ts:78-82]()

### random()
A wrapper around the environment's secure hardware random generator.

*   **Parameters**: `bytes: number`.
*   **Returns**: `Uint8Array` (or `Buffer` in Node.js).
*   **Safety**: Handles the `65536` byte limit of `crypto.getRandomValues` by chunking requests via the internal `fillRandom` helper.

Sources: [index.js:5-16](), [index.js:18-27](), [index.d.ts:106-106]()

### urlAlphabet
A pre-optimized string for compression (Gzip/Brotli).

*   **Value**: `useandom-26T198340PX75pxJACKVERYMINDBUSHWOLF_GQZbfghjklqvwyzrict`
*   **Note**: The specific ordering of characters is designed to match Brotli's default dictionary to reduce the bundle size of applications using Nano ID.

Sources: [url-alphabet/index.js:11-12]()

## TypeScript Opaque Type Support

Nano ID supports TypeScript generics to allow developers to use "Opaque Types" or "Branded Types". This prevents accidental assignment of a generic string to a variable that specifically requires a Nano ID.

```typescript
type UserId = string & { __brand: 'UserId' }
const genId = customAlphabet<UserId>('123456', 10)
const id: UserId = genId() // Valid
const other: UserId = '123' // Error (missing brand)
```

Sources: [index.d.ts:25-28](), [index.d.ts:75-82]()

## Implementation: The String Pool

To achieve high performance, `customAlphabet` and `nanoid` do not generate strings character-by-character. Instead, they manage a `pool`.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Gen as "Generated Function"
    participant Pool as "Internal Pool"
    participant Crypto as "Hardware RNG"

    App->>Gen: nanoid()
    alt Pool is empty or too small
        Gen->>Crypto: Request Random Bytes (target * 16)
        Crypto-->>Gen: Uint8Array
        Gen->>Gen: Map bytes to charCodes
        Gen->>Pool: Buffer.toString('latin1')
    end
    Pool-->>App: pool.substring(offset, offset + size)
```

*   **Geometric Growth**: The pool starts at the requested size and grows by `target * 16` up to a `POOL_MAX` of 32,768 bytes. This ensures that short-lived generators don't allocate unnecessary memory while long-running ones benefit from batching.
*   **Rejection Sampling**: When the alphabet size is not a power of two, the generator requests `1.6` times more bytes than needed to account for bytes that must be rejected to maintain uniform distribution.

Sources: [index.js:93-94](), [index.js:129-141](), [index.js:154-167](), [index.js:173-173]()

---

# Page: Non-secure Variant

# Non-secure Variant

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [index.d.ts](index.d.ts)
- [non-secure/index.d.ts](non-secure/index.d.ts)
- [non-secure/index.js](non-secure/index.js)
- [test/non-secure.test.js](test/non-secure.test.js)

</details>



This document describes the non-secure variant of `nanoid`, which provides an alternative implementation of ID generation that prioritizes performance and environment compatibility over cryptographic security. This variant uses JavaScript's built-in `Math.random()` instead of hardware random generators.

For information about the secure implementation of nanoid, see [Core Functions]().

## Overview

The non-secure variant of `nanoid` is a lightweight alternative that provides the same API as the secure version but with a different random number generation mechanism. While the standard `nanoid` implementation uses cryptographically secure random number generators (`crypto` in Node.js and Web Crypto API in browsers), the non-secure variant uses JavaScript's `Math.random()`.

### Code Entity Association

The following diagram maps the high-level concepts to the specific exported functions in the `non-secure` module.

```mermaid
flowchart TD
    subgraph "nanoid/non-secure API"
        ns_nanoid["nanoid()"]
        ns_customAlphabet["customAlphabet()"]
    end
    
    subgraph "Internal Logic (non-secure/index.js)"
        math_rand["Math.random()"]
        url_alpha["urlAlphabet"]
        bitwise_floor["| 0 (Bitwise Floor)"]
    end
    
    ns_nanoid -- "uses" --> url_alpha
    ns_nanoid -- "calls" --> math_rand
    ns_customAlphabet -- "returns generator using" --> math_rand
    math_rand -- "truncated by" --> bitwise_floor
```

### Use Cases

The non-secure variant is suitable for:

1. Environments without hardware random generators (e.g., some legacy environments or restricted runtimes).
2. Applications where ID collision risk is acceptable and security is not a requirement [non-secure/index.d.ts:2-5]().
3. Scenarios where IDs don't need to be cryptographically unpredictable.

### Security Considerations

The non-secure variant is **not recommended** for:

- Production systems that require secure IDs.
- Applications where ID predictability could pose security risks.
- Cases where malicious users could exploit predictable IDs [non-secure/index.d.ts:15-17]().

Sources: [non-secure/index.js:1-29](), [non-secure/index.d.ts:1-48]()

## Implementation

The non-secure implementation provides the same interface as the secure version but replaces the random number generation mechanism with `Math.random()`.

### Data Flow for ID Generation

The generation process iterates through the requested size, picking characters from the alphabet based on a `Math.random()` index.

```mermaid
flowchart TD
    subgraph "Generation Logic [non-secure/index.js]"
        start["Input: size"] --> init["id = ''"]
        init --> loop_check{"i-- > 0?"}
        loop_check -- "Yes" --> calc_idx["Index = (Math.random() * alphabet.length) | 0"]
        calc_idx --> append["id += alphabet[Index]"]
        append --> loop_check
        loop_check -- "No" --> finish["Return id"]
    end
```

### Key Implementation Details

1. **Alphabet**: `nanoid()` uses the standard `urlAlphabet` (`A-Za-z0-9_-`) [non-secure/index.js:3](), [non-secure/index.js:26]().
2. **Random Index Generation**: Uses `(Math.random() * alphabet.length) | 0` to generate indices [non-secure/index.js:13](), [non-secure/index.js:26]().
3. **Bitwise Operations**: Uses `| 0` as a more compact and faster alternative to `Math.floor()` [non-secure/index.js:12](), [non-secure/index.js:25]().
4. **Safety Checks**: The loop uses `i-- > 0` to prevent negative sizes from looping forever [non-secure/index.js:9-11](), [non-secure/index.js:22-24]().

Sources: [non-secure/index.js:5-29](), [test/non-secure.test.js:120-128]()

## API Reference

The non-secure variant exports two functions with identical signatures to their secure counterparts.

### `nanoid(size = 21)`

Generates a random ID with the specified size using the default `urlAlphabet`.

- **Parameters**: `size` (optional `number`). Default is 21 [non-secure/index.js:19]().
- **Returns**: A random string [non-secure/index.d.ts:27]().

### `customAlphabet(alphabet, defaultSize = 21)`

Creates a function that generates random IDs using the specified custom alphabet.

- **Parameters**: 
  - `alphabet`: String with the custom alphabet characters [non-secure/index.js:5]().
  - `defaultSize` (optional): Default length for the generated IDs [non-secure/index.js:5]().
- **Returns**: A function `(size?: number) => string` [non-secure/index.d.ts:47-48]().

Sources: [non-secure/index.js:5-29](), [non-secure/index.d.ts:14-48]()

## Performance and Distribution

### Distribution Analysis

Tests confirm that the non-secure variant maintains a flat distribution of characters, which is important for minimizing collision probability. Character frequency analysis shows that the variance between the most and least frequent characters is minimal:

| Metric | Requirement | Source |
|--------|-------------|--------|
| Distribution Variance | `max - min <= 0.05` | [test/non-secure.test.js:61]() |
| Collision Test | 0 collisions in 100k IDs | [test/non-secure.test.js:32-37]() |

### Input Handling

The implementation handles edge cases gracefully:
- **Zero Size**: Returns an empty string `''` [test/non-secure.test.js:9]().
- **Negative Size**: Returns an empty string `''` [test/non-secure.test.js:121-127]().
- **Floating Point Size**: Truncated via bitwise OR (`size | 0`) [non-secure/index.js:10](), [test/non-secure.test.js:65]().

Sources: [test/non-secure.test.js:8-128](), [non-secure/index.js:10-13]()

## Usage Examples

### Basic Usage

```javascript
import { nanoid } from 'nanoid/non-secure'
const id = nanoid() // => "Uakgb_J5m9g-0JDMbcJqLJ"
```

### Custom Alphabet

```javascript
import { customAlphabet } from 'nanoid/non-secure'
const nanoid = customAlphabet('0123456789abcdef', 10)
const id = nanoid() // => "4f90d13a42"
```

Sources: [non-secure/index.d.ts:7-9](), [non-secure/index.d.ts:40-44]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/nanoid.js](bin/nanoid.js)
- [package.json](package.json)
- [test/bin.test.js](test/bin.test.js)

</details>



This document covers the Command Line Interface (CLI) implementation of Nano ID. The CLI allows users to generate identifiers directly from the terminal. The tool is defined as an ES module located in `bin/nanoid.js` [bin/nanoid.js:1-21]() and is exposed via the `bin` field in `package.json` [package.json:20-20]().

## Overview

The CLI tool provides a wrapper around the secure `nanoid` and `customAlphabet` functions. It supports customizing the ID length and character set through command-line arguments.

### Data Flow and Code Mapping

The following diagram maps the CLI input process to the internal code entities responsible for handling them.

**CLI to Code Entity Mapping**
```mermaid
flowchart TD
    subgraph "Natural Language Space (User Input)"
        input_cmd["$ nanoid --size 10 --alphabet abc"]
        input_ver["$ nanoid --version"]
    end

    subgraph "Code Entity Space (bin/nanoid.js)"
        argv["process.argv"]
        
        subgraph "Logic Branches"
            version_check{"Check -v / --version"}
            help_check{"Check -h / --help"}
            loop["Argument Loop [43-57]"]
        end

        subgraph "Execution"
            fn_nanoid["nanoid(size)"]
            fn_custom["customAlphabet(alphabet, size)"]
        end
    end

    input_cmd --> argv
    input_ver --> argv
    argv --> version_check
    version_check -- "True" --> read_pkg["readFileSync('package.json')"]
    version_check -- "False" --> help_check
    help_check -- "False" --> loop
    loop -- "alphabet provided" --> fn_custom
    loop -- "default" --> fn_nanoid
```
Sources: [bin/nanoid.js:17-21](), [bin/nanoid.js:43-57](), [bin/nanoid.js:59-64]().

## Installation

The CLI is bundled with the `nanoid` package. It can be executed via `npx` or installed globally.

```bash
# Usage via npx
npx nanoid --size 10

# Global installation
npm install -g nanoid
nanoid
```
Sources: [package.json:2-3](), [package.json:20-20]().

## Command Line Options

The CLI utilizes `process.argv` to parse options starting from index 2 [bin/nanoid.js:43-43]().

| Option | Short | Description | Implementation Detail |
| :--- | :--- | :--- | :--- |
| `--size` | `-s` | Generated ID size | Parsed as `Number` [bin/nanoid.js:46-46]() |
| `--alphabet` | `-a` | Alphabet to use | Passed to `customAlphabet` [bin/nanoid.js:60-60]() |
| `--version` | `-v` | Show version number | Reads `version` from `package.json` [bin/nanoid.js:18-19]() |
| `--help` | `-h` | Show help text | Prints usage and examples [bin/nanoid.js:24-38]() |

Sources: [bin/nanoid.js:17-40](), [bin/nanoid.js:45-53]().

## Logic Flow

The CLI implementation handles process lifecycle and output streams (`stdout` and `stderr`).

**Execution Flowchart**
```mermaid
flowchart TD
    Start["Start bin/nanoid.js"] --> ParseFlags["Parse --version / --help"]
    ParseFlags --> LoopArgs["Iterate process.argv [i=2]"]
    
    subgraph "Validation [bin/nanoid.js:48-50]"
        LoopArgs --> SizeCheck{"Is size valid?"}
        SizeCheck -- "No" --> ErrorCall["error('Size must be positive integer')"]
        ErrorCall --> Exit1["process.exit(1)"]
    end

    subgraph "ID Generation [bin/nanoid.js:59-64]"
        SizeCheck -- "Yes" --> AlphaCheck{"Alphabet provided?"}
        AlphaCheck -- "Yes" --> Custom["customAlphabet(alphabet, size)"]
        AlphaCheck -- "No" --> Standard["nanoid(size)"]
    end

    Custom --> Print["print(id)"]
    Standard --> Print
    Print --> Exit0["process.exit()"]
```
Sources: [bin/nanoid.js:8-15](), [bin/nanoid.js:43-57](), [bin/nanoid.js:59-64]().

## Usage Examples

### Standard Generation
Generates a 21-character ID using the default `urlAlphabet`.
```bash
$ nanoid
# Output: V1StGXR8_Z5jdHi6B-myT
```
Sources: [bin/nanoid.js:63-63](), [test/bin.test.js:13-17]().

### Custom Size and Alphabet
The CLI validates that the size is a positive integer [bin/nanoid.js:48-50]().
```bash
$ nanoid --size 10 --alphabet abc
# Output: bcabababca
```
Sources: [bin/nanoid.js:37-38](), [test/bin.test.js:25-31]().

## Error Handling

The CLI defines an `error(msg)` helper that writes to `process.stderr` and terminates the process with exit code `1` [bin/nanoid.js:12-15]().

*   **Unknown Argument**: Triggered if an unrecognized flag is passed [bin/nanoid.js:54-56]().
*   **Invalid Size**: Triggered if `--size` is `NaN`, zero, or negative [bin/nanoid.js:48-50]().

Sources: [bin/nanoid.js:12-15](), [test/bin.test.js:33-49]().

## Testing

The CLI is tested using `node:child_process` and `promisify(child.exec)` to simulate real terminal execution [test/bin.test.js:8-10](). The tests verify:
1.  **Output Format**: Matches regex for `urlAlphabet` and length [test/bin.test.js:16-16]().
2.  **Error States**: Ensures `rejects` is triggered on invalid inputs [test/bin.test.js:33-49]().
3.  **Metadata**: Correctly displays the version from `package.json` [test/bin.test.js:58-62]().

Sources: [test/bin.test.js:1-63]().

---

# Page: Implementation Details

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

# Page: Random Number Generation

# Random Number Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [index.browser.js](index.browser.js)
- [index.js](index.js)
- [non-secure/index.js](non-secure/index.js)
- [test/index.test.js](test/index.test.js)

</details>



This page explains how `nanoid` generates random numbers securely across different environments. The library prioritizes cryptographically secure entropy, uniform distribution through rejection sampling, and performance optimization via chunking and pooling.

## Core Random Generation Strategy

`nanoid` uses the `crypto.getRandomValues` API to obtain entropy. To ensure that every character in the alphabet has an equal probability of being selected (avoiding modulo bias), the library implements a bitmask-based rejection sampling algorithm.

### Architectural Overview

The following diagram maps the natural language concepts of random generation to the specific code entities in `index.js`.

**Diagram: Random Generation Logic Flow**
```mermaid
flowchart TD
    subgraph "Logic Flow (index.js)"
        A["Call nanoid() / customAlphabet()"] --> B["customAlphabet() closure"]
        B --> C{"Check Alphabet"}
        C -->|"Standard/Fast Path"| D["Pool-based Generator"]
        C -->|"Complex/Custom"| E["customRandom()"]
        
        D --> F["fillRandom(buffer)"]
        E --> G["getRandom(step)"]
        
        F --> H["crypto.getRandomValues()"]
        G --> H
        
        H --> I["Apply mask & Rejection Sampling"]
        I --> J["Final ID String"]
    end
```
Sources: [index.js:9-16](), [index.js:29-87](), [index.js:96-174]()

## Secure Entropy Sources

Across all supported environments (Node.js, Browser, React Native), `nanoid` relies on the `crypto.getRandomValues` API.

### Chunking with GET_RANDOM_LIMIT
The `crypto.getRandomValues` API has a hard limit: it rejects requests for more than 65,536 bytes [index.js:5-7](). To handle large ID requests (e.g., `nanoid(100000)`), the library implements a chunking strategy in `fillRandom`.

```javascript
function fillRandom(buffer) {
  let from = 0
  while (from < buffer.length) {
    let to = Math.min(from + GET_RANDOM_LIMIT, buffer.length)
    crypto.getRandomValues(buffer.subarray(from, to))
    from = to
  }
}
```
Sources: [index.js:9-16]()

### Environment Differences
*   **Node.js**: Uses the global `crypto` object (which supports `getRandomValues` in modern versions) [index.js:13]().
*   **Browser**: The `index.browser.js` entrypoint directly calls `crypto.getRandomValues` using `Uint8Array` [index.browser.js:10]().
*   **Non-Secure**: The `non-secure/index.js` variant bypasses these protections and uses `Math.random()`, which is not cryptographically secure [non-secure/index.js:13]().

## Eliminating Modulo Bias

A common mistake in ID generation is using `randomByte % alphabet.length`. If the alphabet length is not a divisor of 256, some characters will appear more frequently than others. `nanoid` solves this using two different strategies depending on the alphabet size.

### 1. Power-of-Two Optimization
If the alphabet size is a power of two (like the default `urlAlphabet` which has 64 characters), a simple bitmask is used. Every bit of entropy is preserved, and no bytes are wasted.
*   **Default Mask**: For the 64-character alphabet, `bytes[i] & 63` is used [index.browser.js:81]().
*   **Custom Power-of-Two**: In `customRandom`, if `safeByteCutoff === 256`, it applies `bytes[i] & mask` [index.js:43-57]().

### 2. Rejection Sampling & safeByteCutoff
For non-power-of-two alphabets, `nanoid` calculates a `safeByteCutoff`. Any random byte equal to or greater than this cutoff is discarded (rejected) and a new byte is requested.

| Concept | Implementation | Purpose |
| :--- | :--- | :--- |
| **safeByteCutoff** | `256 - (256 % alphabet.length)` | Defines the upper bound of "safe" bytes to ensure perfect divisibility [index.js:40](). |
| **Rejection** | `if (bytes[i] < safeByteCutoff)` | Discards bytes that would cause modulo bias [index.js:80](). |
| **Step Calculation** | `Math.ceil((1.6 * 256 * size) / cutoff)` | Calculates how many extra bytes to fetch to account for rejections, minimizing system calls [index.js:68](). |

Sources: [index.js:29-87](), [index.browser.js:12-70]()

## Performance Optimizations

### String Pooling
In `customAlphabet`, `nanoid` pre-generates IDs into a string `pool` to avoid the overhead of repeated string concatenations and cryptographic system calls.

*   **Geometric Growth**: The pool starts at the requested `size` and grows by `size * 16` until it hits `POOL_MAX` (32,768 bytes) [index.js:139-142]().
*   **Fast Path**: If the alphabet contains only single-byte characters (char code <= 255), `nanoid` writes char codes directly to a `Buffer` and converts the whole chunk to a string using `latin1` encoding [index.js:104-115, 169]().

**Diagram: Pool Refill Logic**
```mermaid
sequenceDiagram
    participant U as User Code
    participant G as Generator (customAlphabet)
    participant P as Pool Variable
    participant C as Crypto API

    U->>G: nanoid(size)
    G->>P: Check if poolOffset + size > pool.length
    alt Pool Exhausted
        G->>C: fillRandom(randomBytes)
        Note over G: Perform Rejection Sampling
        G->>P: Update pool (buffer.toString('latin1'))
        G->>G: Reset poolOffset = 0
    end
    G->>U: pool.substring(offset, offset + size)
```
Sources: [index.js:133-174]()

### Input Sanitization
To prevent `valueOf` attacks or pollution of the pool offset, all `size` or `bytes` inputs are coerced to integers using the bitwise OR operator (`bytes |= 0`) [index.js:20, 136](). This ensures the library remains robust against malicious or accidental non-numeric inputs.
Sources: [index.js:20](), [index.js:136](), [test/index.test.js:125-154]()

## Summary of Key Functions

| Function | File | Role |
| :--- | :--- | :--- |
| `fillRandom` | [index.js:9]() | Fills a buffer using `crypto.getRandomValues` while respecting `GET_RANDOM_LIMIT`. |
| `customRandom` | [index.js:29]() | The low-level generator factory that implements rejection sampling. |
| `customAlphabet` | [index.js:96]() | The high-level factory that adds string pooling and `latin1` optimizations. |
| `random` | [index.js:18]() | Direct access to secure bytes without pooling. |

Sources: [index.js:9-177]()

---

# Page: Size Optimization

# Size Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [index.js](index.js)
- [nanoid.js](nanoid.js)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [test/update-prebuild.js](test/update-prebuild.js)

</details>



Nanoid is designed to be the smallest possible secure unique ID generator. As of version 6.0.1, the core `nanoid` function is only 118 bytes (minified and brotli compressed). This is achieved through a combination of algorithmic efficiency, environment-specific optimizations, and aggressive size-limit enforcement.

## Size Constraints and Monitoring

Nanoid enforces strict size limits on all its components using the `size-limit` tool. These constraints act as both documentation and regression prevention, ensuring that code changes don't unexpectedly increase bundle size.

| Component | Size Limit | Description |
|-----------|------------|-------------|
| `nanoid` | 118 B | Main secure ID generator |
| `customAlphabet` | 207 B | Function for custom alphabet IDs |
| `urlAlphabet` | 47 B | Default URL-friendly alphabet |
| `non-secure nanoid` | 93 B | `Math.random()`-based generator |
| `non-secure customAlphabet` | 55 B | Custom alphabet with `Math.random()` |

Sources: [package.json:80-108]()

The size constraints are enforced through automated testing with the `size-limit` package, which is executed as part of the test suite via `pnpm run test:size`.

Sources: [package.json:48](), [package.json:80-108]()

## Core Optimization Techniques

### String Pool Strategy
To avoid the overhead of repeated string concatenations and frequent calls to `crypto.getRandomValues`, `customAlphabet` utilizes a pre-generated string pool. 

1.  **Direct Byte Writing**: Alphabet characters are converted to their `charCodeAt` values in a `Uint8Array` named `charCodes`.
2.  **Single Conversion**: Randomly selected characters are written to a byte buffer, which is then converted to a string once using `buffer.toString('latin1')`.
3.  **Substring Extraction**: Individual IDs are returned using `pool.substring()`, which is significantly faster and uses less code than building strings character-by-character.

Sources: [index.js:113-115](), [index.js:121-132](), [index.js:169-174]()

### Geometric Pool Growth
To ensure that short-lived generators do not pay the memory and CPU cost of a large pool, the pool size grows geometrically.

```mermaid
flowchart TD
    subgraph "Pool Growth Logic"
        Start["Request ID (size)"] --> Check{"poolOffset + size > pool.length?"}
        Check -- "No" --> Extract["pool.substring(offset, offset+size)"]
        Check -- "Yes" --> Calc["target = Math.max(poolNext, size)"]
        Calc --> Grow["poolNext = Math.min(target * 16, POOL_MAX)"]
        Grow --> Fill["Refill Buffer & Convert to 'latin1' String"]
        Fill --> Extract
    end
```

The pool starts at the first requested `size` and grows by a factor of 16 each time it is exhausted, up to a `POOL_MAX` of 32,768 bytes.

Sources: [index.js:94](), [index.js:139-142]()

### Rejection Sampling & Bit Masking
Nanoid uses bit masking to map random bytes to alphabet indexes. For alphabets that are not a power of two, it uses rejection sampling to eliminate modulo bias while maintaining a tiny code footprint.

-   **Mask Calculation**: `let mask = (2 << (31 - Math.clz32((alphabetLen - 1) | 1))) - 1` calculates the smallest bitmask that covers the alphabet length.
-   **Step Calculation**: For non-power-of-two alphabets, it requests `1.6` times more bytes than the target size to handle rejected bytes in a single batch.

Sources: [index.js:119](), [index.js:154-156](), [index.js:161-167]()

## Implementation Mapping

The following diagram maps the conceptual optimization strategies to specific code entities in the `index.js` file.

```mermaid
graph LR
    subgraph "Natural Language Concept"
        A["Secure Chunking"]
        B["Modulo Bias Prevention"]
        C["String Allocation Efficiency"]
        D["Fast Mapping"]
    end

    subgraph "Code Entity Space (index.js)"
        A1["GET_RANDOM_LIMIT"]
        A2["fillRandom()"]
        B1["safeByteCutoff"]
        B2["mask"]
        C1["pool"]
        C2["buffer.toString('latin1')"]
        D1["charCodes"]
    end

    A --- A1
    A --- A2
    B --- B1
    B --- B2
    C --- C1
    C --- C2
    D --- D1
    
    A2 -->|Uses| A1
    C2 -->|Populates| C1
```

Sources: [index.js:7-16](), [index.js:40](), [index.js:113-115](), [index.js:119](), [index.js:129](), [index.js:169]()

## Environment-Specific Entrypoints

Nanoid uses conditional exports to provide the smallest possible code for different environments. 

-   **Browser/React Native**: The `browser` field in `package.json` redirects `index.js` to `index.browser.js`. This version uses the Web Crypto API directly.
-   **Node.js**: The default entrypoint uses Node's `Buffer` and `crypto` modules.
-   **Pre-built Bundle**: For simple `<script>` tag usage, a highly compressed `nanoid.js` is provided (approx. 108 bytes).

```mermaid
graph TD
    subgraph "package.json Exports"
        E["'.' (Root)"]
        NS["'./non-secure'"]
    end

    subgraph "Environment Resolution"
        E -->|Browser/RN| B["index.browser.js"]
        E -->|Node.js| N["index.js"]
        NS -->|Default| NSS["non-secure/index.js"]
    end

    subgraph "Pre-built Asset"
        P["nanoid.js"]
    end
```

Sources: [package.json:23-42](), [nanoid.js:1]()

## Summary of Size vs. Security

| Implementation | Size (B) | Entropy Source | Technique |
| :--- | :--- | :--- | :--- |
| `nanoid` | 118 | `crypto.getRandomValues` | Pre-defined URL alphabet, loop-based |
| `customAlphabet` | 207 | `crypto.getRandomValues` | Geometric pooling, `latin1` conversion |
| `non-secure` | 93 | `Math.random` | Simple loop, no pooling |

Sources: [package.json:80-108](), [index.js:177](), [nanoid.js:1]()

---

# Page: Cross-environment Support

# Cross-environment Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/jsr.yml](.github/workflows/jsr.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [index.browser.js](index.browser.js)
- [jsr.json](jsr.json)
- [nanoid.js](nanoid.js)
- [package.json](package.json)
- [test/update-prebuild.js](test/update-prebuild.js)

</details>



This page explains how `nanoid` provides consistent functionality across different JavaScript environments while adapting to environment-specific capabilities. It leverages modern package features like conditional exports and environment-specific entry points to ensure optimal performance and security.

## Supported Environments

`nanoid` is designed to operate in multiple JavaScript environments with the same API surface, while using different underlying implementations optimized for each platform:

| Environment | Support Type | Entry Point | Random Generator Used |
|-------------|--------------|-------------|----------------------|
| Node.js | Native | `index.js` | `node:crypto` (Web Crypto API) |
| Browsers | Native | `index.browser.js` | `globalThis.crypto.getRandomValues` |
| React Native | Via polyfill | `index.browser.js` | Requires `react-native-get-random-values` |
| Deno / JSR | Via JSR | `index.browser.js` | `globalThis.crypto` |

Sources: [package.json:23-42](), [jsr.json:5-8](), [index.browser.js:10-10]()

## Environment Detection and Resolution

`nanoid` uses the `exports` and `browser` fields in `package.json` to guide bundlers (like Webpack, Rollup, or Vite) and runtimes to the correct implementation.

### Conditional Exports
The library defines specific entry points for different environments in the `exports` map:
- **`browser`**: Points to `index.browser.js` [package.json:33-33]().
- **`react-native`**: Points to `index.browser.js` [package.json:34-34]().
- **`default`**: Points to `index.js` (primarily for Node.js) [package.json:35-35]().

### File Substitution Diagram
The following diagram illustrates how a bundler resolves the `nanoid` import based on the target environment.

**Bundler Resolution Logic**
```mermaid
flowchart TD
    subgraph "Consumer Code"
        import["import { nanoid } from 'nanoid'"]
    end
    
    subgraph "package.json resolution"
        direction TB
        exports{"Check 'exports'"}
        isBrowser{"Target: Browser?"}
        isRN{"Target: React Native?"}
        isNode{"Target: Node.js?"}
    end

    subgraph "Implementation Files"
        browserImpl["index.browser.js<br/>(Uses global crypto)"]
        nodeImpl["index.js<br/>(Uses node:crypto pool)"]
    end

    import --> exports
    exports --> isBrowser
    exports --> isRN
    exports --> isNode

    isBrowser -- "Yes" --> browserImpl
    isRN -- "Yes" --> browserImpl
    isNode -- "Yes" --> nodeImpl
```
Sources: [package.json:30-42](), [index.browser.js:3-4]()

## Node.js Implementation (`index.js`)

In Node.js, `nanoid` optimizes performance by using a **buffer pool** strategy. Secure random calls to the OS are expensive; by requesting a large chunk of entropy at once and consuming it locally, the library significantly reduces system call overhead.

- **`POOL_SIZE_MULTIPLIER`**: Set to `128`, determining the size of the pre-allocated pool [index.js:9-9]().
- **`fillPool(bytes)`**: Manages the `pool` and `poolOffset`. It allocates a new `Uint8Array` when the current pool is exhausted [index.js:13-25]().
- **`random(bytes)`**: The core internal function that fetches bytes from the pool [index.js:27-31]().

Sources: [index.js:7-31]()

## Browser Implementation (`index.browser.js`)

The browser implementation is designed for environments where `globalThis.crypto` is available. Unlike the Node.js version, it does not implement a custom buffer pool, relying instead on the browser's native `getRandomValues` efficiency and minimizing bundle size.

### Key Browser Entities
- **`random`**: A wrapper around `crypto.getRandomValues` [index.browser.js:10-10]().
- **`nanoid`**: A fast, default implementation using `urlAlphabet` and a bitmask (`& 63`) for 0-63 range mapping [index.browser.js:75-84]().
- **`customRandom`**: Implements rejection sampling to avoid modulo bias. It calculates a `safeByteCutoff` to ensure uniform distribution [index.browser.js:12-70]().

**Data Flow: Browser ID Generation**
```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant N as "nanoid()"
    participant C as "crypto.getRandomValues"
    participant A as "urlAlphabet"

    App->>N: call nanoid(size)
    N->>C: request Uint8Array(size)
    C-->>N: return random bytes
    loop size times
        N->>A: lookup index (byte & 63)
    end
    N-->>App: return string ID
```
Sources: [index.browser.js:75-84]()

## Pre-built Bundle (`nanoid.js`)

For users who do not use a bundler and wish to include `nanoid` via a `<script>` tag or a CDN, a minified, standalone version is provided in the package root.

- **File**: `nanoid.js` [nanoid.js:1-1]().
- **Content**: A single-line, highly optimized ESM export that uses the browser's `crypto` API.
- **Alphabet**: Hardcoded as a string constant `a` containing the `urlAlphabet` characters [nanoid.js:1-1]().

Sources: [nanoid.js:1-1](), [CHANGELOG.md:53-53]()

## React Native Support

React Native is supported via the `react-native` field in `package.json`, which redirects to the browser implementation [package.json:27-29]().

**Important**: Because React Native does not provide a native `crypto` global, users must install and import a polyfill (typically `react-native-get-random-values`) before importing `nanoid`. 
Sources: [CHANGELOG.md:71-71](), [CHANGELOG.md:100-100](), [package.json:34-34]()

## JSR Registry Support

`nanoid` is published to the JSR registry as `@sitnik/nanoid`. This entry point is optimized for Deno and modern ESM environments.

- **Configuration**: Managed via `jsr.json` [jsr.json:1-20]().
- **Exports**: Maps the root export directly to `./index.browser.js` [jsr.json:6-6]().
- **Publishing**: Automated via GitHub Actions using `npx jsr publish` [/.github/workflows/jsr.yml:28-28]().

Sources: [jsr.json:1-20](), [/.github/workflows/jsr.yml:1-28](), [CHANGELOG.md:80-80]()

---

# Page: Development and Contribution

# Development and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer.json](.devcontainer.json)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



This page provides guidelines for developers who want to contribute to the `nanoid` library. It covers the development environment setup, testing approaches, project structure, and contribution workflow.

Nanoid maintains a strict focus on minimal bundle size and 100% test coverage. For API details and implementation specifics, refer to [API Reference](#2) and [Implementation Details](#3).

## Setting Up the Development Environment

To start developing with nanoid, you'll need to set up your local environment. The project uses `pnpm` for dependency management and requires a modern Node.js environment.

### Prerequisites

- **Node.js**: Versions `^22`, `^24`, or `>=26` are supported [package.json:109-111]().
- **pnpm**: The project uses `pnpm-lock.yaml` for deterministic builds [pnpm-lock.yaml:1]().

### Development Commands

| Command | Description |
|---------|-------------|
| `pnpm test` | Runs all test suites (lint, versions, size, coverage) [package.json:51](). |
| `pnpm test:lint` | Runs `oxlint` for fast static analysis [package.json:47](). |
| `pnpm test:coverage` | Runs `better-node-test` with a 100% coverage requirement [package.json:46](). |
| `pnpm test:size` | Validates bundle size against limits using `size-limit` [package.json:48](). |
| `pnpm test:versions` | Ensures version consistency across files [package.json:49](). |
| `pnpm start` | Launches a Vite-powered demo for browser testing [package.json:45](). |

Sources: [package.json:43-52](), [package.json:109-111]()

## Project Structure

Nanoid uses a flat structure for core modules to facilitate easy imports and tree-shaking.

### System Mapping: Code Entities to Files

```mermaid
graph TD
    subgraph "Entry Points"
        main["index.js<br>(Node.js Secure)"]
        browser["index.browser.js<br>(Browser/RN Secure)"]
        nonSecure["non-secure/index.js<br>(Non-secure variant)"]
    end
    
    subgraph "Tooling & CLI"
        cli["bin/nanoid.js<br>(CLI entry)"]
        checkVer["test/check-versions.js<br>(Pre-commit check)"]
    end

    subgraph "Definitions"
        dts["index.d.ts<br>(Core Types)"]
        nsDts["non-secure/index.d.ts<br>(Non-secure Types)"]
    end

    main --> cli
    browser -.-> main
```

Sources: [package.json:20-42]()

## Testing and Benchmarks

The project follows a "zero-regression" policy regarding performance and size.

### Testing Strategy
Nanoid uses `better-node-test` (bnt) for unit testing [package.json:29-31](). A key requirement for any contribution is maintaining **100% code coverage**, excluding the test files themselves [package.json:46]().

For detailed information on the testing suites and how to interpret benchmark results, see **[Testing and Benchmarks](#4.1)**.

### Size Constraints
Every PR is checked against strict size limits to prevent bloat. For example, the core `nanoid` export is limited to **118 bytes** [package.json:84]().

| Export | Path | Limit |
|--------|------|-------|
| `nanoid` | `index.js` | 118 B |
| `customAlphabet` | `index.js` | 207 B |
| `non-secure nanoid` | `non-secure/index.js` | 93 B |

Sources: [package.json:80-108](), [package.json:46]()

## Release Process

The release workflow is highly automated, ensuring that versions are consistent across the npm package and the JSR registry.

### Contribution Workflow

```mermaid
flowchart TD
    subgraph "Local Development"
        dev["Modify Code"]
        lint["pnpm test:lint"]
        unit["pnpm test:coverage"]
        size["pnpm test:size"]
    end

    subgraph "Pre-Commit Hooks"
        hook["check-versions.js"]
    end

    subgraph "CI/CD Pipeline"
        gh["GitHub Actions"]
        npm["Publish to npm"]
        jsr["Publish to JSR"]
    end

    dev --> lint --> unit --> size
    size --> hook
    hook --> |"git commit"| gh
    gh --> npm
    gh --> jsr
```

### Version Consistency
A pre-commit hook runs `test/check-versions.js` to ensure that the version in `package.json` matches other metadata files [package.json:77-79]().

For details on how the CI/CD pipeline handles npm provenance and JSR publishing, see **[Release Process](#4.2)**.

Sources: [package.json:77-79](), [package.json:49](), [package.json:3-3]()

## Tooling Configuration

- **Linting**: The project uses `oxlint` for high-performance linting [package.json:63]().
- **Formatting**: Configuration is inherited from `@logux/oxc-configs` [package.json:54]().
- **Environment**: A `.devcontainer.json` is provided for a standardized VS Code development environment [ .devcontainer.json:1-3]().
- **Git Hooks**: Managed via `simple-git-hooks` [package.json:67]().

Sources: [package.json:53-76](), [.devcontainer.json:1-3]()

---

# Page: Testing and Benchmarks

# Testing and Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/benchmark.yml](.github/workflows/benchmark.yml)
- [bin/nanoid.js](bin/nanoid.js)
- [test/benchmark.js](test/benchmark.js)
- [test/bin.test.js](test/bin.test.js)
- [test/check-prebuild.js](test/check-prebuild.js)
- [test/check-versions.js](test/check-versions.js)
- [test/demo/index.html](test/demo/index.html)
- [test/demo/index.js](test/demo/index.js)
- [test/index.test.js](test/index.test.js)
- [test/non-secure.test.js](test/non-secure.test.js)
- [test/pool.test.js](test/pool.test.js)
- [test/prebuild.js](test/prebuild.js)

</details>



This document details the testing strategy and benchmarking methodology used in the `nanoid` library. It explains how the project ensures reliability, proper character distribution, and performance across different environments.

## 1. Testing Strategy

`nanoid` employs a comprehensive testing approach using `node:test` and `node:assert`. The project maintains a strict requirement for 100% code coverage to ensure every branch of the logic, including the internal pooling mechanism, is verified.

```mermaid
flowchart TD
    subgraph "Testing Infrastructure"
        nodeTests["node:test runner"]
        assertLib["node:assert"]
        coverage["c8 coverage tool"]
    end

    subgraph "Test Suites"
        mainSuite["test/index.test.js"]
        nonSecureSuite["test/non-secure.test.js"]
        cliSuite["test/bin.test.js"]
        poolSuite["test/pool.test.js"]
        versionSuite["test/check-versions.js"]
    end

    nodeTests --> mainSuite & nonSecureSuite & cliSuite & poolSuite & versionSuite
    mainSuite --> coverage
```

Sources: [test/index.test.js:1-2]()

### 1.1 Environment Simulation
To verify behavior across environments, the test suite iterates through both `node` and `browser` implementations. For browser testing, the suite mocks the Web Crypto API by defining `global.crypto.getRandomValues` [test/index.test.js:7-30]().

Sources: [test/index.test.js:7-30]()

## 2. Test Suite Components

### 2.1 Core Module Tests (`test/index.test.js`)
This suite validates the primary secure implementation. Key tests include:
*   **Zero Size Handling**: Ensures `nanoid(0)` returns an empty string [test/index.test.js:32-34]().
*   **URL-Friendly IDs**: Validates that IDs only contain characters defined in `urlAlphabet` [test/index.test.js:36-45]().
*   **Large ID Generation**: Tests IDs larger than the default internal pool size (e.g., 70,000 characters) to ensure the chunking logic works [test/index.test.js:59-65]().
*   **Collision Resistance**: Generates 50,000 IDs to ensure no duplicates occur [test/index.test.js:71-78]().
*   **Flat Distribution**: Generates 100,000 IDs and verifies that the character distribution variance is $\le 0.05$ [test/index.test.js:99-122]().
*   **Crypto Error Recovery**: Verifies that the library recovers correctly if `crypto.getRandomValues` throws an error [test/index.test.js:156-174]().

Sources: [test/index.test.js:32-174]()

### 2.2 Non-Secure Variant Tests (`test/non-secure.test.js`)
Validates the `nanoid/non-secure` module which uses `Math.random()`. It mirrors the distribution and collision tests of the secure version but also includes specific checks to ensure it does not hang on negative sizes [test/non-secure.test.js:120-128]().

Sources: [test/non-secure.test.js:5-128]()

### 2.3 CLI Tests (`test/bin.test.js`)
The CLI suite uses `node:child_process` to execute the binary located at `bin/nanoid.js`. It verifies:
*   Standard output format (21 characters, alphanumeric/hyphen/underscore) [test/bin.test.js:13-17]().
*   Argument parsing for `--size` and `--alphabet` [test/bin.test.js:19-31]().
*   Error handling for unknown arguments or invalid sizes [test/bin.test.js:33-49]().

Sources: [test/bin.test.js:10-63]()

### 2.4 Internal Pool Verification (`test/pool.test.js`)
This specialized test focuses on "pool pollution." It calls `nanoid` with varying sizes (1000, 500, then 100) to ensure that large requests followed by smaller ones do not corrupt the internal `pool` or `poolOffset` state [test/pool.test.js:6-20]().

Sources: [test/pool.test.js:6-20]()

## 3. Benchmarking Methodology

The project uses `tinybench` to maintain a competitive performance edge. The benchmark compares `nanoid` against a wide array of competitors including `uuid`, `nope-id`, and `@napi-rs/uuid`.

### 3.1 Benchmark Execution Flow
The benchmark script (`test/benchmark.js`) separates libraries into "Secure" and "Non-secure" categories during reporting to provide a fair comparison of overhead [test/benchmark.js:80-82]().

```mermaid
sequenceDiagram
    participant B as test/benchmark.js
    participant TB as tinybench
    participant Lib as nanoid / competitors
    
    B->>TB: add('nanoid', () => nanoid())
    B->>TB: add('uuid v4', () => uuid4())
    B->>TB: run(warmup: true)
    loop Cycles
        TB->>Lib: Execute generation
        Lib-->>TB: Return ID
    end
    TB-->>B: cycle event (throughput)
    B->>process.stdout: Print ops/sec
```

Sources: [test/benchmark.js:19-87]()

### 3.2 Comparison Targets
The benchmark suite includes:
*   **Secure**: `nanoid`, `customAlphabet`, `crypto.randomUUID`, `uuid v4`, `@napi-rs/uuid`, `uid/secure`, `@lukeed/uuid`, `secure-random-string`, `uid-safe.sync`.
*   **Non-secure**: `nanoid/non-secure`, `uid`, `rndm`, `nope-id`.

Sources: [test/benchmark.js:24-65]()

### 3.3 Automated Performance Tracking
Benchmarks are automatically triggered via GitHub Actions on every tag push and pull request to prevent performance regressions.

Sources: [.github/workflows/benchmark.yml:1-26]()

## 4. Integrity Checks

In addition to functional tests, the repository includes maintenance scripts to ensure consistency:
*   **`test/check-versions.js`**: Ensures `package.json` and `jsr.json` versions are synchronized [test/check-versions.js:12-21]().
*   **`test/check-prebuild.js`**: Validates that the pre-built `nanoid.js` bundle is up-to-date with `index.browser.js` by comparing the file content against a fresh `terser` minification [test/check-prebuild.js:8-21]().

Sources: [test/check-versions.js:12-21](), [test/check-prebuild.js:8-21](), [test/prebuild.js:9-15]()

---

# Page: Release Process

# Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/jsr.yml](.github/workflows/jsr.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.gitignore](.gitignore)
- [.npmignore](.npmignore)
- [CHANGELOG.md](CHANGELOG.md)
- [SECURITY.md](SECURITY.md)
- [jsr.json](jsr.json)

</details>



This document outlines the technical implementation of the creation, versioning, and publication lifecycle for the `nanoid` library. It covers the automated GitHub Actions CI/CD pipeline, npm provenance, JSR integration, and the security policies governing supported versions.

## Versioning Strategy

Nanoid strictly adheres to [Semantic Versioning](http://semver.org/) [CHANGELOG.md:3](). Version numbers follow the `MAJOR.MINOR.PATCH` format, with the current stable branch being `6.x` and long-term support provided for `3.x` [SECURITY.md:8-15]().

### Version Consistency
The project maintains version synchronization across multiple metadata files. The `jsr.json` file must match the current package version to ensure successful publication to the JSR registry [jsr.json:3]().

## Major Version History and Evolution

Nanoid's architecture has evolved through distinct major versions to embrace modern JavaScript standards and security APIs.

| Version | Key Technical Shifts | Node.js Support |
| :--- | :--- | :--- |
| **v6.0** | Performance optimization (4x faster), dropped older Node.js [CHANGELOG.md:11-12]() | 22+ |
| **v5.0** | Transition to Web Crypto API, removed async API [CHANGELOG.md:124-126]() | 18+ |
| **v4.0** | Pure ESM (removed CommonJS), reduced package size [CHANGELOG.md:138-141]() | 14+ |
| **v3.0** | Named exports, TypeScript definitions, CDN bundle [CHANGELOG.md:365-374]() | 10+ |

Sources: [CHANGELOG.md:9-12](), [CHANGELOG.md:122-127](), [CHANGELOG.md:136-142](), [CHANGELOG.md:361-378]()

## CI/CD Pipeline Architecture

The release process is automated via GitHub Actions, triggered by tag creation.

### 1. Continuous Integration (Test Workflow)
Before any release, the `test.yml` workflow ensures code integrity across supported Node.js environments.
- **Full Job**: Runs `pnpm test` on the latest Node.js version [`.github/workflows/test.yml`:11-27]().
- **Matrix Job**: Runs `pnpm bnt` (unit tests) on Node.js 22 and 24 [`.github/workflows/test.yml`:28-50]().

### 2. Automated Release Workflow
Triggered by a push to any tag (`*`) [`.github/workflows/release.yml`:3-5]().

#### Publication Logic (npm)
The `publish` job utilizes `ai/clean-npm-project` to strip unnecessary documentation and comments from the final build to minimize package size [`.github/workflows/release.yml`:17-21](). It then uses `npm stage publish` for staged publication with npm provenance [`.github/workflows/release.yml`:28](), which provides verifiable links between the npm package and the source repository [CHANGELOG.md:32]().

#### GitHub Release Creation
The `release` job automatically copies the relevant section from `CHANGELOG.md` into the GitHub Release notes using `ai/copy-changelog-to-release` [`.github/workflows/release.yml`:30-43]().

### 3. JSR Publication Workflow
A dedicated workflow handles publishing to the JSR registry (`@sitnik/nanoid`) [jsr.json:2]().

```mermaid
graph TD
    subgraph "JSR Publish Logic (.github/workflows/jsr.yml)"
        Start["Push Tag"] --> Check["Check Tag Version"]
        Check --> Condition{"Major > 3?"}
        Condition -- "Yes" --> JSR["npx jsr publish"]
        Condition -- "No" --> End["Skip JSR"]
    end
```

Sources: [`.github/workflows/jsr.yml`:2-29](), [jsr.json:1-20]()

## Release Implementation Flow

The following diagram maps the release automation from the GitHub trigger to the specific tools and code entities involved.

```mermaid
flowchart TD
    Tag["git push --tags"] --> GHA["GitHub Actions"]
    
    subgraph "npm Release (.github/workflows/release.yml)"
        Clean["ai/clean-npm-project"] --> Stage["npm stage publish"]
        Stage --> Prov["npm Provenance"]
    end
    
    subgraph "JSR Release (.github/workflows/jsr.yml)"
        CheckVer["Check version_ok"] --> JSRPub["npx jsr publish"]
    end
    
    subgraph "Metadata & Config"
        JSRConfig["jsr.json"]
        NPMAugment[".npmignore"]
    end

    GHA --> Clean
    GHA --> CheckVer
    JSRPub -.-> JSRConfig
    Stage -.-> NPMAugment
```

Sources: [`.github/workflows/release.yml`:1-30](), [`.github/workflows/jsr.yml`:1-29](), [`.npmignore:1-10](), [jsr.json:1-20]()

## Distribution Channels and Contents

Nanoid optimizes its package contents for each registry to ensure the smallest possible footprint.

### npm Package
Includes all core files, CLI, and type definitions. The `.npmignore` file explicitly excludes development-only files like `tsconfig.json`, `coverage/`, and `pnpm-workspace.yaml` [`.npmignore`:1-10]().

### JSR Registry
The `jsr.json` configuration defines the entry points for modern environments, mapping the root to `index.browser.js` and providing a specific export for the non-secure variant [jsr.json:5-8]().

| Channel | Entry Point | Files Included |
| :--- | :--- | :--- |
| **npm** | `index.js` | Full source, CLI, Types |
| **JSR** | `index.browser.js` | Browser-safe source, Types [jsr.json:6,10-19]() |
| **CDN** | `nanoid.js` | Minified standalone bundle [CHANGELOG.md:372]() |

Sources: [jsr.json:5-19](), [`.npmignore:1-10](), [CHANGELOG.md:372]()

## Security and Maintenance Policy

The project maintains a strict security policy regarding version support:
- **Active Support**: Only the latest version (currently `6.0.x`) and the `3.3.x` branch receive updates [SECURITY.md:8-13]().
- **End of Life**: Support for the `3.x` branch is scheduled to end in late 2026 [SECURITY.md:6]().
- **Vulnerability Reporting**: Managed through Tidelift to coordinate fixes and disclosure [SECURITY.md:17-22]().

Sources: [SECURITY.md:1-22]()

---

# Page: Glossary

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