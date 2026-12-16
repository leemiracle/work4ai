<!-- source: DeepWiki mcp.deepwiki.com · repo user1342/Awesome-Android-Reverse-Engineering · extra page Static Analysis Tools · fetched 2026-11-16 -->

# Static Analysis Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/cover.png](assets/cover.png)

</details>



## Purpose and Scope

This page documents all tools listed under the **Static Analysis Tools** sub-section of the Tools category in the Awesome Android Reverse Engineering README. Static analysis tools examine Android artifacts — APK files, DEX bytecode, Smali code, ARM binaries, and firmware images — without executing them.

For tools that operate on a running process at runtime, see Dynamic Analysis Tools ([2.2.2](#2.2.2)). For tools that reconstruct Java or Smali source from compiled artifacts, see Decompilers ([2.2.3](#2.2.3)). For tools focused specifically on malware detection and classification, see Malware Analysis Tools ([2.2.4](#2.2.4)).

---

## Tool Overview

The static analysis section in the README ([README.md:70-87]()) is split into two groups:

- **General Static Analysis** — 11 tools covering vulnerability scanning, dependency visualization, ARM disassembly, firmware unpacking, path constraint analysis, and tamper-detection inspection.
- **De-Obfuscation** — a named sub-category with 4 tools for reversing code obfuscation in DEX/Smali artifacts.

---

## General Static Analysis Tools

| Tool | ☆ | Primary Function | Artifact Input |
|---|---|---|---|
| QARK (`linkedin/qark`) | | Automated vulnerability scanning | APK / source project |
| Quark Engine (`quark-engine/quark-engine`) | | Script-driven mobile security research APIs | APK / DEX |
| MobSF (`MobSF/Mobile-Security-Framework-MobSF`) | | Static + dynamic app security testing | APK |
| AndroBugs Framework (`AndroBugs/AndroBugs_Framework`) | | Security issue scanning | APK |
| imjtool (`newandroidbook.com/tools/imjtool.html`) | ☆ | Firmware image unpacking | Vendor firmware image |
| Android Studio (`developer.android.com/studio`) | | IDE-based code navigation of decompiled apps | Decompiled source |
| APK Dependency Graph (`alexzaitsev/apk-dependency-graph`) | ☆ | Class dependency graph visualization | APK |
| disarm (`newandroidbook.com/tools/disarm.html`) | | ARM-64 instruction parsing | Native binary |
| COVA (`secure-software-engineering/COVA`) | | Path constraint computation via API tracking | APK / source |
| DIS\{integrity\} (`user1342/DISintegrity`) | | Root, integrity, and tamper detection analysis | APK |
| Dexcalibur (`FrenchYeti/dexcalibur`) | | Automated analysis and hook generation | APK |

Sources: [README.md:71-81]()

---

## Functional Taxonomy

**Diagram: Static Analysis Tools — Functional Groups and Repository Identifiers**

```mermaid
graph TD
  root["README.md §Static Analysis Tools"]

  root --> VulnScan["Vulnerability Scanning"]
  root --> BinaryAnalysis["Binary / Disassembly"]
  root --> DependencyViz["Dependency Visualization"]
  root --> PathAnalysis["Path Constraint Analysis"]
  root --> TamperDetect["Tamper / Integrity Detection"]
  root --> FirmwareUnpack["Firmware Unpacking"]
  root --> IDEAnalysis["IDE-assisted Analysis"]
  root --> DeObfusc["De-Obfuscation\n(sub-category)"]

  VulnScan --> QARK["QARK\nlinkedin/qark"]
  VulnScan --> QuarkEngine["Quark Engine\nquark-engine/quark-engine"]
  VulnScan --> MobSF["MobSF\nMobSF/Mobile-Security-Framework-MobSF"]
  VulnScan --> AndroBugs["AndroBugs Framework\nAndroBugs/AndroBugs_Framework"]

  BinaryAnalysis --> disarm["disarm\nnewandroidbook.com/tools/disarm.html"]

  DependencyViz --> APKDepGraph["APK Dependency Graph\nalexzaitsev/apk-dependency-graph"]
  DependencyViz --> Dexcalibur["Dexcalibur\nFrenchYeti/dexcalibur"]

  PathAnalysis --> COVA["COVA\nsecure-software-engineering/COVA"]

  TamperDetect --> DISintegrity["DIS{integrity}\nuser1342/DISintegrity"]

  FirmwareUnpack --> imjtool["imjtool\nnewandroidbook.com/tools/imjtool.html"]

  IDEAnalysis --> AndroidStudio["Android Studio\ndeveloper.android.com/studio"]

  DeObfusc --> ObfuDEScate["Obfu[DE]scate\nuser1342/Obfu-DE-Scate"]
  DeObfusc --> TinySmali["TinySmaliEmulator\namoulu/TinySmaliEmulator"]
  DeObfusc --> simplify["simplify\nCalebFenton/simplify"]
  DeObfusc --> deoptfuscator["deoptfuscator\nGyoonus/deoptfuscator"]
```

Sources: [README.md:70-87]()

---

## Artifact Input Map

**Diagram: Tools Mapped to Primary Input Artifact**

```mermaid
graph LR
  subgraph "APK"
    QARK["QARK\nlinkedin/qark"]
    MobSF["MobSF\nMobSF/Mobile-Security-Framework-MobSF"]
    AndroBugs["AndroBugs Framework\nAndroBugs/AndroBugs_Framework"]
    APKDepGraph["APK Dependency Graph\nalexzaitsev/apk-dependency-graph"]
    DISintegrity["DIS{integrity}\nuser1342/DISintegrity"]
    Dexcalibur["Dexcalibur\nFrenchYeti/dexcalibur"]
  end

  subgraph "APK or DEX"
    QuarkEngine["Quark Engine\nquark-engine/quark-engine"]
    COVA["COVA\nsecure-software-engineering/COVA"]
    ObfuDEScate["Obfu[DE]scate\nuser1342/Obfu-DE-Scate"]
    deoptfuscator["deoptfuscator\nGyoonus/deoptfuscator"]
  end

  subgraph "Smali or DEX"
    TinySmali["TinySmaliEmulator\namoulu/TinySmaliEmulator"]
    simplify["simplify\nCalebFenton/simplify"]
  end

  subgraph "Native Binary or Firmware"
    imjtool["imjtool\nnewandroidbook.com"]
    disarm["disarm\nnewandroidbook.com"]
  end

  subgraph "Decompiled Source"
    AndroidStudio["Android Studio\ndeveloper.android.com"]
  end
```

Sources: [README.md:70-87]()

---

## Per-Tool Details

### QARK

QARK (Quick Android Review Kit) performs automated static analysis of Android APKs or source projects, scanning for common Android security issues such as insecure `Intent` handling, exposed components in `AndroidManifest.xml`, weak cryptography, and insecure data storage.

- **Input:** APK or Android source project directory
- **Output:** HTML/text vulnerability report
- **Repository:** `linkedin/qark`

Sources: [README.md:71]()

---

### Quark Engine

Quark Engine exposes its analysis primitives as **Quark Script APIs**, enabling researchers to chain together operations such as method call detection, data-flow tracing, and behavior labeling into custom scripts. This makes it more of a programmable analysis platform than a fixed-rule scanner.

- **Input:** APK / DEX
- **Output:** Script-driven JSON or console results
- **Repository:** `quark-engine/quark-engine`

Sources: [README.md:72]()

---

### MobSF (Mobile Security Framework)

MobSF provides a web-based UI for both static and dynamic analysis of Android (and iOS) apps. In its static mode it decompiles the APK, inspects the manifest, analyzes code for security patterns, and produces a scored report. Its dynamic analysis capabilities are covered under page [2.2.2](#2.2.2).

- **Input:** APK (static mode)
- **Output:** Scored security report via web UI
- **Repository:** `MobSF/Mobile-Security-Framework-MobSF`

Sources: [README.md:73]()

---

### AndroBugs Framework

AndroBugs statically scans an APK against a predefined rule set of known Android security weaknesses. Findings are categorized by severity and written to a structured text report. It requires no runtime environment on a device.

- **Input:** APK
- **Output:** Structured severity-ranked vulnerability report
- **Repository:** `AndroBugs/AndroBugs_Framework`

Sources: [README.md:74]()

---

### imjtool ☆

`imjtool` is a command-line firmware unpacking utility from *newandroidbook.com*. It handles images from a range of Android device vendors and container formats. Because it enables inspection of firmware contents without running them, it is categorized here as a static analysis tool.

- **Input:** Vendor firmware image (various formats)
- **Output:** Extracted filesystem or partition contents
- **Source:** `newandroidbook.com/tools/imjtool.html`

Sources: [README.md:75]()

---

### Android Studio

Android Studio, Google's official IDE, is listed here as a static analysis aid: once an APK has been decompiled (e.g., with JADX or Apktool — see page [2.2.3](#2.2.3)), Android Studio can be used to browse, search, and cross-reference the recovered source code.

- **Input:** Decompiled Java / Kotlin source
- **Output:** Interactive IDE-based code navigation
- **Source:** `developer.android.com/studio`

Sources: [README.md:76]()

---

### APK Dependency Graph ☆

APK Dependency Graph generates a visual class-level dependency graph from an APK. This is useful for quickly mapping application architecture, identifying central classes, and finding entry points before performing deeper manual analysis.

- **Input:** APK
- **Output:** Interactive dependency graph visualization
- **Repository:** `alexzaitsev/apk-dependency-graph`

Sources: [README.md:77]()

---

### disarm

`disarm` is a command-line tool from *newandroidbook.com* for parsing and annotating ARM-64 instructions. It can be applied directly to extracted native `.so` libraries from APKs, providing a lightweight alternative to a full disassembler for quick inspection.

- **Input:** ARM-64 binary / raw instruction stream
- **Output:** Annotated instruction listing
- **Source:** `newandroidbook.com/tools/disarm.html`

Sources: [README.md:78]()

---

### COVA

COVA (COndition-Value Analysis) computes logical path constraints in an Android app based on user-specified APIs. It answers questions such as "under what conditions is this API called?" — useful for understanding how security gates (e.g., certificate pinning checks, root detection) are enforced.

- **Input:** APK / annotated source
- **Output:** Path constraint formulas (SMT-style)
- **Repository:** `secure-software-engineering/COVA`

Sources: [README.md:79]()

---

### DIS\{integrity\}

`user1342/DISintegrity` inspects APKs to surface the root detection, integrity verification, and tamper detection mechanisms embedded in the app. It identifies where and how an app protects itself against analysis environments, making it a useful reconnaissance tool before attempting a bypass.

- **Input:** APK
- **Output:** Report of detected integrity/tamper-detection code patterns
- **Repository:** `user1342/DISintegrity`

Sources: [README.md:80]()

---

### Dexcalibur

Dexcalibur scans an APK's DEX content to automatically generate Frida hook scripts for methods of interest. While it produces hooks for use in dynamic analysis (see page [2.2.2](#2.2.2)), the scanning and script-generation phase is a static process applied to the APK before any execution.

- **Input:** APK
- **Output:** Auto-generated Frida hook scripts; call-graph visualization
- **Repository:** `FrenchYeti/dexcalibur`

Sources: [README.md:81]()

---

## De-Obfuscation Sub-Category

The README defines De-Obfuscation as an explicit sub-section under Static Analysis ([README.md:83-87]()). These four tools each target a different class of obfuscation technique applied to Android DEX/Smali code.

| Tool | Obfuscation Type Targeted | Core Technique |
|---|---|---|
| Obfu[DE]scate (`user1342/Obfu-DE-Scate`) | Name obfuscation (ProGuard / R8 / DexGuard) | Fuzzy comparison of signatures and string constants across APK versions |
| TinySmaliEmulator (`amoulu/TinySmaliEmulator`) | String encryption | Smali bytecode emulation to execute decryption routines and recover plaintext |
| simplify (`CalebFenton/simplify`) | General DEX obfuscation | Android virtual machine execution reduces DEX to a simplified, canonical form |
| deoptfuscator (`Gyoonus/deoptfuscator`) | Control-flow obfuscation (opaque predicates) | Control-flow graph normalization to remove artificial branch structures |

The obfuscation tools that *produce* this type of obfuscation (ProGuard, R8, DexGuard) are documented at page [2.5](#2.5).

Sources: [README.md:83-87]()

---

## De-Obfuscation Artifact Flow

**Diagram: De-Obfuscation Tool Chain — Inputs, Tools, and Outputs**

```mermaid
flowchart TD
  APK["APK file\n(obfuscated)"]
  DEX["DEX / Smali bytecode"]

  APK -->|"unpack"| DEX

  DEX -->|"name obfuscation\ne.g. ProGuard output"| ObfuDEScate["Obfu[DE]scate\nuser1342/Obfu-DE-Scate"]
  DEX -->|"encrypted strings\nin Smali methods"| TinySmali["TinySmaliEmulator\namoulu/TinySmaliEmulator"]
  DEX -->|"general obfuscation\ndead code / junk"| simplify["simplify\nCalebFenton/simplify"]
  DEX -->|"control-flow obfuscation\nopaque predicates"| deoptfuscator["deoptfuscator\nGyoonus/deoptfuscator"]

  ObfuDEScate --> IdentMap["Identifier name mapping\n(readable class/method names)"]
  TinySmali --> PlainStrings["Decrypted string constants"]
  simplify --> SimplifiedDEX["Simplified canonical DEX"]
  deoptfuscator --> NormalizedDEX["Normalized control-flow DEX"]
```

Sources: [README.md:83-87]()

---

## Relationship to Adjacent Tool Categories

Static analysis tools are most useful when combined with tools from the sections listed below.

| Adjacent Category | Relationship |
|---|---|
| Decompilers ([2.2.3](#2.2.3)) | JADX, Apktool, etc. convert APK/DEX to readable source that static analysis tools then inspect |
| Dynamic Analysis ([2.2.2](#2.2.2)) | MobSF has a dynamic mode; Dexcalibur generates hooks consumed by Frida at runtime |
| Malware Analysis ([2.2.4](#2.2.4)) | AndroBugs and Quark Engine overlap in capability; dedicated ML-based malware tools are listed there |
| Obfuscation & Anti-Reversing ([2.5](#2.5)) | De-obfuscation tools here directly counteract ProGuard, R8, and DexGuard output documented in 2.5 |

Sources: [README.md:68-132]()

---

