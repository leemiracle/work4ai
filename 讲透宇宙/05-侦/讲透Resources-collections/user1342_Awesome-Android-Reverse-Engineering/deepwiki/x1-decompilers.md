<!-- source: DeepWiki mcp.deepwiki.com · repo user1342/Awesome-Android-Reverse-Engineering · extra page Decompilers · fetched 2026-11-16 -->

# Decompilers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/cover.png](assets/cover.png)

</details>



## Purpose and Scope

This page documents all decompiler tools listed in the `Decompilers` section of the curated list ([README.md:109-128]()). It covers the input formats each tool accepts, the type of output it produces (Java source, Smali, pseudo-C, etc.), and whether it is particularly well-regarded.

Decompilation is a step in a broader static analysis workflow. For tools that perform vulnerability scanning or structural analysis without decompiling to source (e.g., QARK, MobSF, AndroBugs), see [Static Analysis Tools](#2.2.1). For runtime instrumentation tools that hook into running processes, see [Dynamic Analysis Tools](#2.2.2).

---

## Android Artifact Chain

Android apps are distributed as APK files — ZIP archives containing compiled Dalvik bytecode (`.dex`), resources, and a manifest. Decompilers operate at various levels of this artifact chain. The diagram below maps the major file formats to the tools that transform them.

**Diagram: Decompiler Entry Points in the Android Artifact Chain**

```mermaid
flowchart LR
    apk["APK (.apk)"]
    dex["DEX (.dex)"]
    jar["JAR (.jar)"]
    elf[".so (ELF native library)"]

    java_src["Java Source (.java)"]
    smali["Smali bytecode (.smali)"]
    pseudo_c["Pseudo-C / Assembly"]
    analysis_obj["Analysis Objects\n(Python / programmatic)"]
    studio_proj["Android Studio Project"]

    apk -->|"JADX, Cfr,\napk2gold, show-java"| java_src
    apk -->|"Apktool, APK Studio,\nAPKLab"| smali
    apk -->|"Ghidra, Radare2,\nJEB Decompiler"| pseudo_c
    apk -->|"Androguard"| analysis_obj
    apk -->|"AndroidProjectCreator"| studio_proj
    dex -->|"d2j-dex2jar\n(DEX2JAR)"| jar
    jar -->|"JD-GUI, Procyon,\nCfr, FernFlower"| java_src
    elf -->|"IDA Pro, Ghidra,\nRadare2, JEB"| pseudo_c
```

Sources: [README.md:109-128]()

---

## Primary Decompilers

The following tools appear in the main `### Decompilers` listing ([README.md:109-118]()). Tools marked ☆ are flagged as well-regarded and up-to-date by the list maintainers.

| Tool | ☆ | Primary Input | Output Type | License | Notes |
|---|---|---|---|---|---|
| JADX | ☆ | APK, DEX, JAR, AAR | Java source | Open-source | GUI (`jadx-gui`) and CLI; most widely referenced Java decompiler in this list |
| Apktool | ☆ | APK | Smali, decoded XML resources | Open-source | Round-trip capable: decodes and recompiles; essential for patching |
| Ghidra | ☆ | DEX, APK (plugin), ELF, PE | Pseudo-C, assembly | Open-source (NSA) | Full SRE framework; scriptable; supports native `.so` analysis |
| Procyon | | JAR, `.class` | Java source | Open-source | Handles modern Java language features |
| Cfr | | APK, JAR, `.class` | Java source | Open-source | Explicit Android APK support noted in README |
| FernFlower | | JAR, `.class` | Java source | Open-source | Analytical decompiler; engine embedded in IntelliJ IDEA / Android Studio |
| DEX2JAR | | DEX | JAR (`.jar`) | Open-source | Conversion step only; typically followed by JD-GUI or another JAR decompiler |
| JD-GUI | | JAR, `.class` | Java source (display) | Open-source | Read-only graphical viewer; no file export of editable source |
| IDA Pro | | ELF, DEX, APK | Pseudo-C, assembly | Commercial | Industry-standard disassembler and debugger; Hex-Rays plugin for pseudo-C |

Sources: [README.md:109-118]()

---

## Additional Decompilers

These tools are listed under the `Additional Decompilers` sub-group in the README ([README.md:119-128]()).

| Tool | ☆ | Primary Input | Output Type | Notes |
|---|---|---|---|---|
| APKLab | ☆ | APK | Smali, Java source | VS Code extension; wraps JADX and Apktool; workflow integration layer |
| JEB Decompiler | | APK, DEX, ELF | Java source, Smali, pseudo-C | Commercial; strong native code and obfuscation handling |
| Radare2 | | APK, DEX, ELF | Assembly, pseudo-C | Open-source; CLI-focused; scripting via `r2pipe` |
| Androguard | | APK, DEX | Python analysis objects | Open-source; primarily a scripting/analysis library |
| AndroidProjectCreator | | APK | Android Studio project | Open-source; wraps other decompilers for IDE import |
| APK Studio | | APK | Smali, decoded resources | Open-source Qt-based IDE wrapping Apktool |
| show-java | | APK, JAR, DEX | Java source | Open-source Android app; multiple decompiler backends |
| apk2gold | | APK | Java source | Open-source; README notes it may be outdated |

Sources: [README.md:119-128]()

---

## Tool Taxonomy

**Diagram: Decompiler Classification by Output Type and Interface**

```mermaid
graph TD
    subgraph Java_Source["Output: Java Source (.java)"]
        JADX["JADX\n(jadx / jadx-gui)"]
        Procyon["Procyon\n(procyon-decompiler)"]
        Cfr["Cfr"]
        FernFlower["FernFlower\n(fernflower.jar)"]
        JDGUI["JD-GUI"]
        JEB_java["JEB Decompiler"]
        apk2gold["apk2gold"]
        showjava["show-java"]
        APC["AndroidProjectCreator"]
    end

    subgraph Smali_Resources["Output: Smali / Decoded Resources (.smali, res/)"]
        Apktool["Apktool\n(apktool)"]
        APKStudio["APK Studio"]
        APKLab["APKLab\n(VS Code Extension)"]
    end

    subgraph Assembly_PseudoC["Output: Assembly / Pseudo-C"]
        Ghidra["Ghidra\n(ghidraRun)"]
        IDAPro["IDA Pro\n(ida / idat)"]
        Radare2["Radare2\n(r2)"]
        JEB_native["JEB Decompiler\n(native mode)"]
    end

    subgraph Intermediate["Output: JAR or Programmatic Objects"]
        DEX2JAR["DEX2JAR\n(d2j-dex2jar)"]
        Androguard["Androguard\n(Python library)"]
    end
```

Sources: [README.md:109-128]()

---

## Input Format Coverage

The table below maps input artifact types to supported tools based on the README descriptions. A ✓ indicates direct support; a `(+)` indicates support via a conversion step or plugin.

| Tool | APK | DEX | JAR / `.class` | ELF `.so` |
|---|---|---|---|---|
| JADX | ✓ | ✓ | ✓ | |
| Apktool | ✓ | | | |
| Ghidra | ✓ `(+plugin)` | ✓ | ✓ | ✓ |
| DEX2JAR (`d2j-dex2jar`) | | ✓ | | |
| JD-GUI | | | ✓ | |
| Procyon | | | ✓ | |
| Cfr | ✓ | | ✓ | |
| FernFlower | | | ✓ | |
| IDA Pro | | ✓ | | ✓ |
| Radare2 | ✓ | ✓ | | ✓ |
| Androguard | ✓ | ✓ | | |
| APKLab | ✓ | | | |
| APK Studio | ✓ | | | |
| show-java | ✓ | ✓ | ✓ | |
| apk2gold | ✓ | | | |
| JEB Decompiler | ✓ | ✓ | ✓ | ✓ |
| AndroidProjectCreator | ✓ | | | |

Sources: [README.md:109-128]()

---

## Common Tool Combinations

Several tools are routinely used in sequence because they cover different parts of the artifact chain:

| Workflow | Tools Involved | Purpose |
|---|---|---|
| APK → Java source (fast) | `jadx-gui` | Single-tool, GUI-based inspection |
| APK → Smali → repackage | `apktool` | Patching, re-signing modified APK |
| DEX → JAR → Java source | `d2j-dex2jar` → `JD-GUI` or `cfr` | Two-step decompilation for class-level viewing |
| APK → all-in-one IDE | `APKLab` (wraps JADX + Apktool) | VS Code integrated workflow |
| APK → native `.so` analysis | `Ghidra` or `IDA Pro` | Reverse engineering JNI or embedded native libraries |
| APK → scriptable analysis | `androguard` (Python) | Automated or bulk analysis pipelines |

Sources: [README.md:109-128]()

---

## Notes on Well-Regarded Tools

The list uses the ☆ symbol to flag resources that are particularly useful and up-to-date. In this section:

- **JADX** ([README.md:110]()) — The most direct path from APK to readable Java source. Active development, supports modern APK formats.
- **Apktool** ([README.md:114]()) — The standard tool for Smali-level inspection and APK patching.
- **Ghidra** ([README.md:118]()) — The recommended open-source option for native library analysis and full binary reversing.
- **APKLab** ([README.md:127]()) — Recommended for those who prefer an IDE-integrated workflow in VS Code.

Sources: [README.md:109-128]()

---

