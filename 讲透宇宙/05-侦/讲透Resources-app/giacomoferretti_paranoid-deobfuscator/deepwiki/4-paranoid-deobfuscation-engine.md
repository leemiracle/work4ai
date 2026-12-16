<!-- source: DeepWiki mcp.deepwiki.com · repo giacomoferretti/paranoid-deobfuscator · page 4 Paranoid Deobfuscation Engine · fetched 2026-11-16 -->

# Paranoid Deobfuscation Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [paranoid_deobfuscator/paranoid/__init__.py](paranoid_deobfuscator/paranoid/__init__.py)
- [paranoid_deobfuscator/paranoid/utils.py](paranoid_deobfuscator/paranoid/utils.py)
- [paranoid_deobfuscator/smali/register.py](paranoid_deobfuscator/smali/register.py)

</details>



The `paranoid` subpackage provides the core deobfuscation engine for reversing Paranoid and LSParanoid string obfuscation schemes found in Android DEX/Smali code. It implements a stateful Smali parser, register tracking models, and cryptographic/pseudo-random string reconstruction helpers.

For deep technical details, refer to the child pages:
- [ParanoidSmaliParser](#4.1)
- [String Reconstruction Algorithm](#4.2)
- [Encoding & Signature Constants](#4.3)

Sources: [paranoid_deobfuscator/paranoid/__init__.py:1-60]()

---

## 4.1 ParanoidSmaliParser

The `ParanoidSmaliParser` class manages the state machine used to parse Smali files line-by-line, extracting class metadata, static fields, methods, instruction sequences, and register allocations [paranoid_deobfuscator/paranoid/__init__.py:59-179]. It maintains parsing contexts such as method entry/exit and static initializers (`<clinit>`), and captures calls made to target obfuscation routines.

For complete details on state transitions, instruction handling, and error reporting, see [ParanoidSmaliParser](#4.1).

### Parser Architecture

```mermaid
graph TD
    A["ParanoidSmaliParser"] --> B["_reset_state()"]
    A --> C["get_fully_qualified_class_name()"]
    A --> D["update()"]
    D --> E["SmaliRegisterEncoder"]
    A --> F["ParanoidSmaliParserError"]
```
*Figure 1: ParanoidSmaliParser class structure bridging natural language parsing concepts to code entities.*

Sources: [paranoid_deobfuscator/paranoid/__init__.py:28-179]()

---

## 4.2 String Reconstruction Algorithm

String deobfuscation relies on reversing the chunk-based packing algorithm implemented by the target app. The engine utilizes `DeobfuscatorHelper`, `RandomHelper`, and numeric transformation utilities like `to_int` to handle 32-bit and 64-bit integer arithmetic via `numpy` [paranoid_deobfuscator/paranoid/utils.py:18-78].

For details on the chunk indexing, XorShift random state generation, and decoding steps, see [String Reconstruction Algorithm](#4.2).

### Reconstruction Pipeline

```mermaid
graph LR
    A["utils.to_int()"] --> B["RandomHelper"]
    B --> C["DeobfuscatorHelper"]
    C --> D["ReconstructedString"]
```
*Figure 2: Data flow for integer casting and string reconstruction.*

Sources: [paranoid_deobfuscator/paranoid/utils.py:18-77]()

---

## 4.3 Encoding & Signature Constants

The subpackage handles string escaping rules (such as unicode and Smali character escapes) and identifies obfuscated method signatures using predefined `PARANOID_*` constants. 

For complete documentation on escaping utilities and detection signatures, see [Encoding & Signature Constants](#4.3).

Sources: [paranoid_deobfuscator/paranoid/__init__.py:1-25]()

---

