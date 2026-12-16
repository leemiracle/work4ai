<!-- source: DeepWiki mcp.deepwiki.com · repo wux1an/wxapkg · page 3 wechat Package: Core Unpacking Engine · fetched 2026-11-16 -->

# wechat Package: Core Unpacking Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wechat/core.go](wechat/core.go)
- [wechat/util.go](wechat/util.go)

</details>



The `wechat` Go package serves as the core backend engine for discovering, decrypting, parsing, and unpacking WeChat Mini Program `.wxapkg` files. It coordinates the entire extraction pipeline, interfacing with platform-specific system paths and translating binary package structures into readable source code.

For detailed information on specific subsystems, refer to the child sections linked below.

```mermaid
flowchart TB
    subgraph "Core Unpacking Engine (wechat package)"
        direction TB
        A["WxapkgItem\nwechat/core.go:36-53"] --> B["Unpacker\nwechat/core.go:90-97"]
        C["UnpackOptions\nwechat/core.go:27-34"] --> B
        B --> D["analyzeAll()\nwechat/core.go:135-165"]
        D --> E["decryptWxapkgFile()\nwechat/util.go:55-79"]
        D --> F["analyze()\nwechat/core.go:175-254"]
    end
    
    G["Platform Path Scan\nwechat/core.go:79-86"] -.-> A

    Sources: [wechat/core.go:27-97](), [wechat/util.go:55-79]()
```

## Decryption Process

Encrypted `.wxapkg` files utilized by WeChat feature specific magic headers and require key derivation based on the mini program's unique identifier (`wxid`). The engine detects whether a package is encrypted by checking for specific byte markers (`0xBE` and `0xED`) [wechat/core.go:167-173]() and applies a derived key combination of PBKDF2, AES-CBC, and XOR transformations [wechat/util.go:55-79]().

For details, see [Decryption Process](#3.1).

Sources: [wechat/core.go:167-173](), [wechat/util.go:55-79]()

## Unpacking Process

Once decryption is complete (or if the file is already plain text), the `Unpacker` orchestrates the parsing lifecycle [wechat/core.go:90-107](). This involves initializing paths [wechat/core.go:109-133](), analyzing headers and index tables [wechat/core.go:175-254](), avoiding filename collisions via deduplication [wechat/core.go:223-236](), and guarding against path traversal vulnerabilities [wechat/core.go:243-245]().

For details, see [Unpacking Process](#3.2).

Sources: [wechat/core.go:90-254]()

## Code Beautification

To make extracted assets readable, the engine provides optional code beautification capabilities controlled via `UnpackOptions` flags [wechat/core.go:27-34](). These routines format JavaScript, HTML, and JSON files during or after extraction.

For details, see [Code Beautification](#3.3).

Sources: [wechat/core.go:27-34]()

## Platform-Specific Path Detection

The package abstracts host operating systems through the `platform` interface [wechat/core.go:84-86]() to automatically locate default WeChat data and mini program directories on Windows, macOS, and other operating systems, returning results wrapped in `PathScanResult` [wechat/core.go:79-82]().

For details, see [Platform-Specific Path Detection](#3.4).

Sources: [wechat/core.go:79-86]()

---

