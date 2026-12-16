<!-- source: DeepWiki mcp.deepwiki.com · repo airbus-cert/minusone · page 4 PowerShell Deobfuscation Subsystem · fetched 2026-11-16 -->

# PowerShell Deobfuscation Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/src/ps/backend.rs](core/src/ps/backend.rs)
- [core/src/ps/mod.rs](core/src/ps/mod.rs)

</details>



The PowerShell deobfuscation subsystem (`core/src/ps`) provides an inferred-type deobfuscation engine for PowerShell scripts using `tree-sitter-powershell` [core/src/ps/mod.rs:26]. It parses scripts into ASTs, applies specialized rule passes to resolve variables, strings, integers, crypto objects, and cmdlets, and reconstructs clean, readable PowerShell code.

Sources: [core/src/ps/mod.rs:1-26]()

---

## Architecture Overview & Subsystem Components

The PowerShell subsystem integrates with the language-agnostic core engine via `PowershellBackend`, implementing parsing, AST reduction, linting, and trace recording [core/src/ps/backend.rs:11-136].

```mermaid
graph TD
    subcode["Code Entity Space"]
    SRC["Raw PowerShell Source"] -->|build_powershell_tree_for_storage| PARSE["Tree<HashMapStorage<Powershell>>"]
    PARSE -->|apply_mut_with_strategy| RULES["PowershellDefaultRuleSet"]
    RULES -->|PowershellStrategy| RED["Reduced AST"]
    RED -->|Linter & CleanEngine| OUT["Cleaned PowerShell Code"]

    classDef default stroke:#333,fill:none;
```
Sources: [core/src/ps/backend.rs:66-78]()

---

## 4.1. PowerShell Value Model and Backend

The core state of the PowerShell interpreter is modeled by the `Powershell` enum, which tracks raw values (`Value::Num`, `Value::Str`, `Value::Bool`), loops, arrays, hash maps, types, byte streams, and crypto states [core/src/ps/mod.rs:59-131]. The `PowershellBackend` struct bridges this language representation to the generic `DeobfuscationBackend` and `CleanBackend` traits [core/src/ps/backend.rs:11-136].

For details, see [PowerShell Value Model and Backend](#4.1).

Sources: [core/src/ps/mod.rs:59-131](), [core/src/ps/backend.rs:11-136]()

---

## 4.2. PowerShell Expression Rules

Expression evaluation rules handle atomic and compound operations including string concatenation, integer arithmetic, type casting, comparisons, array parsing, range operators (`..`), and index access (`AccessString`) [core/src/ps/mod.rs:166-191]. These rules iteratively evaluate nodes and propagate inferred values across the AST.

For details, see [PowerShell Expression Rules](#4.2).

Sources: [core/src/ps/mod.rs:166-191]()

---

## 4.3. PowerShell Control Flow and Variables

Variable propagation and control flow simulation are handled by dedicated rule modules. This includes static variable resolution (`StaticVar`), `foreach` loops via `PSItem` iteration (`PSItemInferrator`), switch statements, and array expressions [core/src/ps/mod.rs:178-184].

For details, see [PowerShell Control Flow and Variables](#4.3).

Sources: [core/src/ps/mod.rs:178-184]()

---

## 4.4. Cmdlets, Crypto, Compression and Encoding

PowerShell scripts frequently obfuscate payloads using Base64 encoding, compression streams, and cryptographic primitives. The subsystem includes modules for resolving standard and wildcarded cmdlets (`WildcardCmdlet`), AES encryption states (`AesType`, `AesTransformFinalBlock`), stream readers, and .NET text encodings [core/src/ps/mod.rs:165-198].

For details, see [Cmdlets, Crypto, Compression and Encoding](#4.4).

Sources: [core/src/ps/mod.rs:165-198]()

---

## 4.5. PowerShell Linter and Printer

Once reduction passes complete, the `Linter` view reconstructs source text from the reduced AST [core/src/ps/backend.rs:102-112]. Unused variable removal is handled by `CleanEngine` and `RemoveUnusedVar` [core/src/ps/backend.rs:124-135], and execution steps can be tracked via `PsStepper` for debugging or visualization [core/src/ps/backend.rs:46-56].

For details, see [PowerShell Linter and Printer](#4.5).

Sources: [core/src/ps/backend.rs:46-56](), [core/src/ps/backend.rs:102-135]()

---

## Pipeline Execution Flow

```mermaid
graph TD
    PSB["PowershellBackend"] -->|remove_extra| PRE["Remove Comments & Extra"]
    PRE -->|build_deob_tree| TREE["Tree Storage"]
    TREE -->|deobfuscate_tree| RED["PowershellDefaultRuleSet Rules"]
    RED -->|lint_tree| LINT["Linter & Dead Code Removal"]
    LINT -->|Output| FINAL["Deobfuscated Script"]

    classDef default stroke:#333,fill:none;
```
Sources: [core/src/ps/backend.rs:59-117]()

---

