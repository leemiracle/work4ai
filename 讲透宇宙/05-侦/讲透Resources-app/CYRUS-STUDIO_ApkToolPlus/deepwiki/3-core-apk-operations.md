<!-- source: DeepWiki mcp.deepwiki.com · repo CYRUS-STUDIO/ApkToolPlus · page 3 Core APK Operations · fetched 2026-11-16 -->

# Core APK Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_en.md](README_en.md)
- [app/src/com/linchaolong/apktoolplus/core/ApkToolPlus.java](app/src/com/linchaolong/apktoolplus/core/ApkToolPlus.java)
- [lib.JiaGu/lib.JiaGu.iml](lib.JiaGu/lib.JiaGu.iml)

</details>



This page documents the `ApkToolPlus` class ([app/src/com/linchaolong/apktoolplus/core/ApkToolPlus.java]()) — the central facade that wraps all APK manipulation operations. Every operation in this class delegates to a bundled external tool via command execution or direct API call.

This page covers the method signatures, parameter contracts, tool delegations, and chaining relationships within `ApkToolPlus`. For how the UI layer calls into these methods, see [User Interface](#5). For how `PackageTool` orchestrates these methods in a full SDK injection pipeline, see [SDK Integration Pipeline](#4).

---

## Overview

`ApkToolPlus` is a static-method utility class. It does not maintain instance state. All methods return a `boolean` success indicator or a `File` result. Errors are reported by invoking a `Callback<Exception>` parameter (where provided), and via `e.printStackTrace()`.

The class covers five operation categories:

| Category | Methods |
|---|---|
| APK decode/build | `decompile()`, `recompile()`, `installFramework()` |
| APK signing | `signApk()` (V1), `signApkV2()` (V2), `installApk()` |
| DEX ↔ Smali conversion | `dex2smali()`, `smali2dex()` |
| Class / JAR ↔ DEX conversion | `class2dex()`, `jar2dex()` (two overloads) |
| Multi-step chains | `class2smali()`, `jar2smali()`, `apk2zip()` |

Sources: [app/src/com/linchaolong/apktoolplus/core/ApkToolPlus.java:33-498]()

---

## External Tool Dispatch

**Diagram: ApkToolPlus Method-to-Tool Mapping**

```mermaid
flowchart TD
    subgraph "ApkToolPlus static methods"
        decompile["decompile()"]
        recompile["recompile()"]
        installFw["installFramework()"]
        signApk["signApk()"]
        signApkV2["signApkV2()"]
        installApk["installApk()"]
        dex2smali["dex2smali()"]
        smali2dex["smali2dex()"]
        class2dex["class2dex()"]
        jar2dex_file["jar2dex(File,File)"]
        jar2dex_str["jar2dex(File,String)"]
        dex2jar["dex2jar()"]
        apk2zip["apk2zip()"]
        class2smali["class2smali()"]
        jar2smali["jar2smali()"]
    end

    subgraph "External Tools"
        apktoolJar["apktool.jar\n(brut.apktool.Main via CmdUtils)"]
        jarsigner["jarsigner\n(JDK CLI via CmdUtils)"]
        apksigner["apksigner\n(Android SDK CLI via CmdUtils)"]
        adb["adb\n(Android SDK CLI via CmdUtils)"]
        baksmali["org.jf.baksmali.Baksmali\n(direct API)"]
        smaliBuilder["brut.androlib.src.SmaliBuilder\n(direct API)"]
        dxMain["com.android.dx.command.dexer.Main\n(direct API)"]
        dex2jarCmd["com.googlecode.dex2jar.tools.Dex2jarCmd\n(direct API)"]
        jar2dexCmd["com.googlecode.dex2jar.tools.Jar2Dex\n(direct API)"]
        stdApkCmd["com.googlecode.dex2jar.tools.StdApkCmd\n(direct API)"]
    end

    decompile --> apktoolJar
    recompile --> apktoolJar
    installFw --> apktoolJar
    signApk --> jarsigner
    signApkV2 --> apksigner
    installApk --> adb
    dex2smali --> baksmali
    smali2dex --> smaliBuilder
    class2dex --> dxMain
    jar2dex_str --> dxMain
    jar2dex_file --> jar2dexCmd
    dex2jar --> dex2jarCmd
    apk2zip --> stdApkCmd
    class2smali --> class2dex
    class2smali --> dex2smali
    jar2smali --> class2smali
```

Sources: [app/src/com/linchaolong/apktoolplus/core/ApkToolPlus.java:1-498]()

---

## APK Decode and Rebuild

### `decompile(File apk, File outDir, Callback<Exception> onException)`

Invokes `apktool d` via `runApkTool()`.

- Always passes `--only-main-classes` to skip secondary DEX files.
- Passes `-f` (force overwrite) when an explicit `outDir` is specified.
- Creates `outDir` via `mkdirs()` before invoking apktool.
- Returns `false` and calls `onException.callback(e)` on any failure.

[app/src/com/linchaolong/apktoolplus/core/ApkToolPlus.java:75-93]()

### `recompile(File folder, File outApk, Callback<Exception> onException)`

Invokes `apktool b` on a previously decompiled directory.

- If `outApk` is `null`, uses apktool's default output path.
- Otherwise appends `-o <outApk>`.

[app/src/com/linchaolong/apktoolplus/core/ApkToolPlus.java:103-118]()

### `runApkTool(String[] args)`

Private helper called by both `decompile()` and `recompile()`. It:
1. Calls `AppManager.initApkTool()` to ensure the apktool.jar is present in the runtime directory.
2. Builds a `java -jar apktool.jar <args>` command string.
3. Executes it via `CmdUtils.exec()`.

[app/src/com/linchaolong/apktoolplus/core/ApkToolPlus.java:486-497]()

### `installFramework(File apkToolFile, File frameworkFile)`

Runs `java -jar apktool.jar if <frameworkFile>` via `CmdUtils.exec()`. Used to register a custom framework APK with apktool so it can be referenced during decompilation of apps that depend on it.

[app/src/com/linchaolong/apktoolplus/core/ApkToolPlus.java:478-480]()

---

## APK Signing

### `signApk()` — V1 Signing

Two overloads exist:

| Overload | Output Path |
|---|---|
| `signApk(File apk, KeystoreConfig config)` | Same directory as input, named `<name>_signed.apk` |
| `signApk(File apk, File output, KeystoreConfig config)` | Explicit output path |

**Procedure:**
1. Copies the APK to `copy_<name>.apk`.
2. Strips `META-INF/` from the copy via `ZipUtils.removeFileFromZip()` to prevent multiple-signature issues.
3. Builds a `jarsigner` command with `-digestalg SHA1 -sigalg MD5withRSA`.
4. Executes via `CmdUtils.exec()`.
5. Deletes the temporary copy.

[app/src/com/linchaolong/apktoolplus/core/ApkToolPlus.java:372-420]()

### `signApkV2(File apksigner, File apk, File output, KeystoreConfig config)` — V2 Signing

- Requires an explicit path to the `apksigner` binary (sourced from `Config` / settings UI).
- Follows the same copy-then-sign pattern as `signApk()`.
- Builds: `apksigner sign --ks ... --ks-pass pass:... --ks-key-alias ... --key-pass pass:... --out ...`

[app/src/com/linchaolong/apktoolplus/core/ApkToolPlus.java:431-463]()

### `KeystoreConfig` Fields

Both signing methods take a `KeystoreConfig` object. Its fields used in command construction:

| Field | Used in command |
|---|---|
| `keystorePath` | `-keystore` / `--ks` |
| `keystorePassword` | `-storepass` / `--ks-pass pass:` |
| `alias` | (last arg) / `--ks-key-alias` |
| `aliasPassword` | `-keypass` / `--key-pass pass:` |

### `installApk(File apkFile)`

Runs `adb install "<path>"` via `CmdUtils.exec()`.

[app/src/com/linchaolong/apktoolplus/core/ApkToolPlus.java:482-484]()

---

## Format Conversion

**Diagram: Format Conversion Data Flow**

```mermaid
flowchart LR
    APK[".apk"]
    DEX[".dex"]
    SMALI["smali dir"]
    JAR[".jar"]
    CLASS["classes dir\nor .jar"]
    ZIP[".zip"]

    APK -->|"dex2jar()\nDex2jarCmd.main()"| JAR
    APK -->|"dex2smali()\nBaksmali.disassembleDexFile()"| SMALI
    APK -->|"apk2zip()\nStdApkCmd.main()"| ZIP
    DEX -->|"dex2smali()\nBaksmali.disassembleDexFile()"| SMALI
    DEX -->|"dex2jar()\nDex2jarCmd.main()"| JAR
    SMALI -->|"smali2dex()\nSmaliBuilder.build()"| DEX
    CLASS -->|"class2dex()\ndx dexer.Main.run()"| DEX
    CLASS -->|"class2smali()\nclass2dex then dex2smali"| SMALI
    JAR -->|"jar2dex(File,String)\nclass2dex()"| DEX
    JAR -->|"jar2dex(File,File)\nJar2Dex.main()"| DEX
    JAR -->|"jar2smali()\nclass2smali()"| SMALI
```

Sources: [app/src/com/linchaolong/apktoolplus/core/ApkToolPlus.java:120-363]()

### `dex2smali(File dexFile, File outDir)`

Uses `org.jf.baksmali.Baksmali.disassembleDexFile()` directly (no subprocess). Configures a `BaksmaliOptions` object with:

- `deodex = false`, `debugInfo = true`, `localsDirective = true`, `sequentialLabels = true`
- Job count capped at `min(availableProcessors, 6)`
- Loads the DEX via `DexFileFactory.loadDexContainer()` and selects the `classes.dex` entry from a `MultiDexContainer`

Handles ODEX files by setting `options.inlineResolver` via `InlineMethodResolver`.

[app/src/com/linchaolong/apktoolplus/core/ApkToolPlus.java:174-231]()

### `smali2dex(String smaliDirPath, String dexOutputPath)`

Uses `brut.androlib.src.SmaliBuilder.build(ExtFile, File, int)` directly.

- Deletes any pre-existing output file before building.
- Accepts either a directory or a zip file path as `smaliDirPath`.

[app/src/com/linchaolong/apktoolplus/core/ApkToolPlus.java:291-315]()

### `class2dex(File classesDir, String outputDexPath)`

Uses `com.android.dx.command.dexer.Main` directly via `Arguments`:

```
arguments.outName     = outputDexPath
arguments.strictNameCheck = false
arguments.fileNames   = [classesDir.getPath()]
```

Accepts either a `.jar` file or an unpacked classes directory.

[app/src/com/linchaolong/apktoolplus/core/ApkToolPlus.java:138-165]()

### `jar2dex` — Two Overloads

There are two distinct methods with the same name serving different purposes:

| Signature | Delegates to | Notes |
|---|---|---|
| `jar2dex(File jarFile, String outputDexPath)` | `class2dex()` | Uses dx tool; accepts `.jar` directly |
| `jar2dex(File jarFile, File dexFile)` | `Jar2Dex.main()` | Uses dex2jar suite's converter |

[app/src/com/linchaolong/apktoolplus/core/ApkToolPlus.java:127-129]() and [app/src/com/linchaolong/apktoolplus/core/ApkToolPlus.java:340-346]()

### `dex2jar(File file, File jarFile)`

Calls `Dex2jarCmd.main(file.getPath(), "--output", jarFile.getPath(), "--force")`.

- Accepts either a `.dex` or `.apk` file; the dex2jar library handles APK unwrapping internally.
- `--force` overwrites any existing output file.

[app/src/com/linchaolong/apktoolplus/core/ApkToolPlus.java:323-331]()

### `class2smali(File classesDir, File outDir)` — Two-Step Chain

This is a composite operation implemented as:

1. Create a temporary `temp.dex` in the parent of `classesDir`.
2. Call `class2dex(classesDir, temp.dex)`.
3. Call `dex2smali(temp.dex, outDir)`.
4. Delete `temp.dex`.

[app/src/com/linchaolong/apktoolplus/core/ApkToolPlus.java:256-282]()

### `jar2smali(File jarFile, File outDir)`

Validates that `jarFile` is a file (not a directory), then delegates entirely to `class2smali()`. The JAR is treated as a class container by the dx tool.

[app/src/com/linchaolong/apktoolplus/core/ApkToolPlus.java:240-247]()

### `apk2zip(File apkFile, File zipFile)`

Calls `StdApkCmd.main(apkFile.getPath(), "-o", zipFile.getPath())`. Normalizes an APK into a standards-compliant ZIP.

[app/src/com/linchaolong/apktoolplus/core/ApkToolPlus.java:356-363]()

---

## ClassPath Initialization Helper

### `initClassPath(String[] classpaths)`

Creates a `URLClassLoader` from an array of file paths and sets it as the current thread's context class loader (with the original loader as parent). Returns the new `ClassLoader`.

This is used before operations that need to locate classes at runtime from non-standard locations — for example, when running dx or smali tools against classes that reside outside the standard classpath.

[app/src/com/linchaolong/apktoolplus/core/ApkToolPlus.java:44-65]()

---

## Error Handling Pattern

All methods follow one of two patterns:

**Pattern A — boolean + Callback** (used by `decompile`, `recompile`):
- Wraps body in `try/catch (Exception e)`
- Calls `e.printStackTrace()`
- If `onException != null`, calls `onException.callback(e)`
- Returns `false` on error, `true` on success

**Pattern B — boolean, no callback** (used by conversion methods):
- Validates preconditions early, logs via `LogUtils.w/e`, returns `false`
- No caller-supplied error handler; errors go to stdout/stderr only

**Pattern C — File return** (used by `signApk`, `signApkV2`):
- Throws `RuntimeException` on input validation failure
- Returns the output `File` on success

---

