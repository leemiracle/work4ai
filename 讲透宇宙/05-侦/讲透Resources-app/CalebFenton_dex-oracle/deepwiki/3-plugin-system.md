<!-- source: DeepWiki mcp.deepwiki.com · repo CalebFenton/dex-oracle · page 3 Plugin System · fetched 2026-11-16 -->

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/dex-oracle/plugin.rb](lib/dex-oracle/plugin.rb)

</details>



The plugin system provides the modular pattern-matching and deobfuscation framework for `dex-oracle`. At its core, the `Plugin` base class manages dynamic plugin discovery, batch execution preparation, and output application back into Smali files. Concrete plugins inherit from `Plugin` to target specific obfuscation patterns (such as Dexguard, reflection wrappers, and custom string decryption routines). 

For detailed information on individual child topics, refer to the following child pages:
- [Plugin Base Class & CommonRegex](#3.1)
- [Undexguard Plugin](#3.2)
- [Unreflector & String Decryptor Plugins](#3.3)
- [Indexed Lookup & Bitwise Plugins](#3.4)

Sources: [lib/dex-oracle/plugin.rb:1-93]()

---

## 3.1. Plugin Base Class & CommonRegex

The `Plugin` class [lib/dex-oracle/plugin.rb:1-93]() defines the interface and shared utility methods for all deobfuscation modules. It includes dynamic discovery via `plugin_classes` [lib/dex-oracle/plugin.rb:17-27]() which scans the `lib/dex-oracle/plugins/` directory and instantiates them through `init_plugins` [lib/dex-oracle/plugin.rb:29-31]().

It also provides `CommonRegex` [lib/dex-oracle/plugin.rb:2-9]() containing frequently used Smali instruction patterns (like `CONST_NUMBER`, `CONST_STRING`, and `MOVE_RESULT_OBJECT`), and batch application helpers `apply_batch` [lib/dex-oracle/plugin.rb:45-51]() and `apply_outputs` [lib/dex-oracle/plugin.rb:55-87]() which drive target execution and rewrite Smali method bodies using `dumb_replace` [lib/dex-oracle/plugin.rb:89-92]().

For details, see [Plugin Base Class & CommonRegex](#3.1).

Sources: [lib/dex-oracle/plugin.rb:1-93]()

---

## 3.2. Undexguard Plugin

The Undexguard plugin targets strings and byte arrays obfuscated by Dexguard protection schemes. It identifies patterns involving 1-integer and 3-integer method lookups, byte decryption routines, and staged multi-byte decryption executed dynamically on the device.

For details, see [Undexguard Plugin](#3.2).

Sources: [lib/dex-oracle/plugin.rb:1-93]()

---

## 3.3. Unreflector & String Decryptor Plugins

These plugins strip away Java reflection indirection and standard string/byte decryption wrappers. By matching reflective method invocation patterns (`Class.forName`, `Method.invoke`, etc.) or custom decryption helper methods, they evaluate the reflection targets live and replace them with direct method calls and plain-text strings.

For details, see [Unreflector & String Decryptor Plugins](#3.3).

Sources: [lib/dex-oracle/plugin.rb:1-93]()

---

## 3.4. Indexed Lookup & Bitwise Plugins

Indexed lookup and bitwise anti-skid plugins handle obfuscators that store encrypted strings or classes in arrays accessed via integer indices, or apply bitwise obfuscation (XOR, bit shifting) to numerical constants and control flows.

For details, see [Indexed Lookup & Bitwise Plugins](#3.4).

Sources: [lib/dex-oracle/plugin.rb:1-93]()

---

## Plugin Discovery and Initialization Architecture

```mermaid
graph TD
    DirScan["Dir.glob lib/dex-oracle/plugins/*.rb"] --> Req["Kernel.const_get"]
    Req --> Filter["Object.constants subclass check"]
    Filter --> Collect["Plugin.plugin_classes"]
    Collect --> Inst["Plugin.init_plugins(driver, smali_files, methods)"]
     Inst --> ClassInst["p.new(driver, smali_files, methods)"]
```
*Figure 3.1: Code entity relationships during dynamic plugin discovery and instantiation.*

Sources: [lib/dex-oracle/plugin.rb:17-31]()

---

## Batch Execution and Output Application Flow

```mermaid
graph TD
    BatchIn["Plugin.apply_batch(driver, method_to_target_to_contexts, modifier, filter)"] --> Flatten["Extract all_batches targets"]
    Flatten --> RunBatch["driver.run_batch(all_batches)"]
    RunBatch --> OutMap["target_id_to_output hash"]
    OutMap --> ApplyOut["Plugin.apply_outputs(target_id_to_output, ...)"]
    ApplyOut --> FilterCheck["filter.call(original, output, out_reg)"]
    FilterCheck --> ModCall["modifier.call(original, output, out_reg)"]
    ModCall --> Replace["Plugin.dumb_replace(method.body, original, modification)"]
    Replace --> SetMod["method.modified = true"]
```
*Figure 3.2: Execution pipeline bridging batch target resolution to Smali code modification via `apply_batch` and `apply_outputs`.*

Sources: [lib/dex-oracle/plugin.rb:45-92]()

---

