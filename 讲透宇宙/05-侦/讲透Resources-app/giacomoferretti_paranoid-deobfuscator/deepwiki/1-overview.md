<!-- source: DeepWiki mcp.deepwiki.com · repo giacomoferretti/paranoid-deobfuscator · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [paranoid_deobfuscator/__init__.py](paranoid_deobfuscator/__init__.py)

</details>



paranoid-deobfuscator is a specialized static analysis utility designed to reverse string encryption and obfuscation applied by the [Paranoid](https://github.com/MichaelRocks/paranoid) and [LSParanoid](https://github.com/LSPosed/LSParanoid) obfuscation schemes on Android application binaries [README.md:1-13](). It targets disassembled Smali assembly files, recovering original strings to facilitate reverse engineering and security audits.

---

## 1.1. Purpose & Scope

The primary objective of `paranoid-deobfuscator` is to parse Android Smali code, locate scrambled string chunks and decryption invocations (such as calls to `getString`), reconstruct the original plain-text strings using XorShift-based state tracking, and rewrite the Smali files in-place [README.md:1-13](). 

This page provides a high-level summary of the tool's architecture, problem domain, and repository layout. For concrete setup instructions and step-by-step disassembly/assembly workflows, see [Getting Started & Workflows](#1.1). For an in-depth mathematical and conceptual explanation of how the Paranoid obfuscation scheme operates and how reconstruction is performed, see [How Paranoid Obfuscation Works](#1.2).

Sources: `README.md:1-13`, `paranoid_deobfuscator/__init__.py:15-27`

---

## 1.2. The Paranoid & LSParanoid Obfuscation Problem

Paranoid and LSParanoid are compile-time obfuscators for Android DEX bytecode that target string literals. Instead of storing strings in plaintext within the DEX file, the obfuscator:
1. Extracts all string literals into encrypted chunk arrays.
2. Replaces direct string references with calls to synthetic decryption methods (typically identified by specific signature constants).
3. Utilizes pseudo-random number generators (PRNGs) such as XorShift seeded with runtime or compile-time constants to index and decode string chunks dynamically.

Static analysis tools fail to read these obfuscated binaries because strings appear as meaningless byte arrays or index lookups. `paranoid-deobfuscator` solves this by statically evaluating the decryption routines, computing the chunk indices, and replacing the obfuscated helper invocations back into direct string loading instructions.

```mermaid
graph TD
    ObfuscatedAPK[""Obfuscated APK / DEX""[APK/DEX]] -->| "apktool d / baksmali d" | SmaliDir[""Smali Directory""[Smali Directory]]
    SmaliDir -->| "ParanoidSmaliDeobfuscator" | DeobEngine[""Deobfuscation Engine""[paranoid_deobfuscator.paranoid.parser]]
    DeobEngine -->| "Reconstruct Strings" | CleanSmali[""Deobfuscated Smali""[Clean Smali]]
    CleanSmali -->| "apktool b / smali a" | FinalBinary[""Clean APK / DEX""[Clean Binary]]
```

Sources: `README.md:79-92`

---

## 1.3. Repository Architecture & Layout

The codebase is organized into modular subpackages handling CLI parsing, low-level Smali instruction modeling, and high-level cryptographic/obfuscation state machine resolution.

```mermaid
graph TD
    Root[""Repository Root""[paranoid-deobfuscator]] --> CLI[""CLI Module""[paranoid_deobfuscator.cli]]
    Root --> SmaliPkg[""Smali Parsing Library""[paranoid_deobfuscator.smali]]
    Root --> ParanoidPkg[""Obfuscation Engine""[paranoid_deobfuscator.paranoid]]
    
    CLI -->| "Invokes" | ParanoidPkg
    ParanoidPkg -->| "Uses Models" | SmaliPkg
```

### Module Responsibilities

| Package / Module | Role & Primary Entities |
| :--- | :--- |
| `paranoid_deobfuscator.cli` | Click-based command tree (`deobfuscate` and `helpers`) [README.md:38-77]. |
| `paranoid_deobfuscator.smali` | Instruction parsing regexes (`SmaliInstr*`), class/field/method models, and register state tracking (`SmaliRegister`). |
| `paranoid_deobfuscator.paranoid` | State machine parser (`ParanoidSmaliParser`), string chunk reconstruction algorithms, and encoding signature constants. |

Sources: `README.md:38-77`, `paranoid_deobfuscator/__init__.py:1-27`

---

## 1.4. Related Child Pages

- **[Getting Started & Workflows](#1.1)** — Covers installation via Poetry/pip, APK workflows using `apktool`, DEX workflows using `smali`/`baksmali`, verbose logging flags, and version metadata handling.
- **[How Paranoid Obfuscation Works](#1.2)** — Covers the underlying Paranoid scheme details including string chunks, `getString` ID encoding, XorShift random state generation, chunk bounds (`MAX_CHUNK_LENGTH`), and numpy-backed arithmetic reversal.

Sources: `README.md:1-109`, `paranoid_deobfuscator/__init__.py:1-27`

---

