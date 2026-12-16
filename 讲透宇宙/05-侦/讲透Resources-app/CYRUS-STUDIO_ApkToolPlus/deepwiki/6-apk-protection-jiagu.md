<!-- source: DeepWiki mcp.deepwiki.com · repo CYRUS-STUDIO/ApkToolPlus · page 6 APK Protection (JiaGu) · fetched 2026-11-16 -->

# APK Protection (JiaGu)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app.Builder/src/com/linchaolong/apktoolplus/builder/task/UpdateJiaGuTask.java](app.Builder/src/com/linchaolong/apktoolplus/builder/task/UpdateJiaGuTask.java)
- [app/src/com/linchaolong/apktoolplus/core/jiagu/jiagu.zip](app/src/com/linchaolong/apktoolplus/core/jiagu/jiagu.zip)
- [lib.JiaGu/project.properties](lib.JiaGu/project.properties)
- [lib.JiaGu/src/com/linchaolong/apktoolplus/jiagu/utils/DexProtector.java](lib.JiaGu/src/com/linchaolong/apktoolplus/jiagu/utils/DexProtector.java)
- [lib.JiaGu/src/com/linchaolong/apktoolplus/jiagu/utils/IOUtils.java](lib.JiaGu/src/com/linchaolong/apktoolplus/jiagu/utils/IOUtils.java)
- [lib.Utils/libs/dx.jar](lib.Utils/libs/dx.jar)
- [lib.Utils/libs/json-simple-1.1.jar](lib.Utils/libs/json-simple-1.1.jar)

</details>



This page covers the purpose, structure, and integration of the `lib.JiaGu` module — the APK protection ("加固", jiāgù) subsystem of ApkToolPlus. It describes what protection goals the module pursues, how `jiagu.zip` is structured and produced, and how the module is wired into the main application.

For a detailed treatment of the runtime DEX decryption and ClassLoader-replacement logic, see [DEX Encryption and Dynamic Loading](#6.1). For the Ant build task that produces the `jiagu.zip` artifact, see [JiaGu Build and Update Pipeline](#6.2).

---

## Purpose

`lib.JiaGu` implements client-side APK hardening. Its stated goals are:

- **DEX encryption** — the protected application's original DEX file is encrypted and stored; it is decrypted at runtime rather than read directly by the Android class loader.
- **Anti-reverse engineering** — by withholding a plain-text DEX file, static analysis tools (dex2jar, jadx, etc.) cannot directly decompile the application.
- **Secondary-packaging prevention** — the native decryption key is embedded in a `.so` library, making repacking without the correct native binary non-functional.

The module is an Android library project (`lib.JiaGu/project.properties`) targeting `android-24`, and its compiled + obfuscated output is distributed as a zip archive (`jiagu.zip`) embedded inside the main `ApkToolPlus.jar`.

---

## Module Relationships

**Module Dependency Diagram**

```mermaid
graph TD
    app["app\n(main module)"]
    builder["app.Builder\n(Ant build module)"]
    libJiaGu["lib.JiaGu\n(Android library)"]
    jiaguZip["jiagu.zip\n(archive artifact)"]

    libJiaGu -->|"compiled + proguarded\nby UpdateJiaGuTask"| jiaguZip
    jiaguZip -->|"embedded in\napp resources"| app
    builder -->|"produces"| jiaguZip
    app -->|"reads at runtime"| jiaguZip
```

Sources: [app.Builder/src/com/linchaolong/apktoolplus/builder/task/UpdateJiaGuTask.java:1-120](), [lib.JiaGu/project.properties:1-18]()

---

## Contents of `jiagu.zip`

`jiagu.zip` is created by `UpdateJiaGuTask.updateJiaGuZip()` and contains exactly two top-level entries:

| Entry | Description |
|---|---|
| `smali/` | Smali source converted from the proguard-obfuscated `jiagu_proguard.jar` |
| `libs/` | Native `.so` files for supported ABIs (e.g. `armeabi`, `armeabi-v7a`, `x86`) |

The smali directory holds the protection bootstrap code that will be merged into a target APK during the protection process. The native `.so` files provide the `ApkToolPlus.decrypt()` JNI method used by `DexProtector`.

**jiagu.zip Internal Structure**

```mermaid
graph TD
    root["jiagu.zip"]
    smali["smali/\n(from jiagu_proguard.jar)"]
    libs["libs/"]
    armeabi["armeabi/\n*.so"]
    armeabiv7a["armeabi-v7a/\n*.so"]
    x86["x86/\n*.so"]

    root --> smali
    root --> libs
    libs --> armeabi
    libs --> armeabiv7a
    libs --> x86
```

Sources: [app.Builder/src/com/linchaolong/apktoolplus/builder/task/UpdateJiaGuTask.java:82-115]()

---

## Key Source Files

| File | Class | Role |
|---|---|---|
| `lib.JiaGu/src/com/linchaolong/apktoolplus/jiagu/utils/DexProtector.java` | `DexProtector` | Runtime DEX decryption and ClassLoader injection |
| `lib.JiaGu/src/com/linchaolong/apktoolplus/jiagu/utils/IOUtils.java` | `IOUtils` | Stream close helper |
| `app.Builder/src/com/linchaolong/apktoolplus/builder/task/UpdateJiaGuTask.java` | `UpdateJiaGuTask` | Ant task: compiles lib.JiaGu → produces jiagu.zip |

The `DynamicDexClassLoder` class (referenced in `DexProtector` at [lib.JiaGu/src/com/linchaolong/apktoolplus/jiagu/utils/DexProtector.java:151-158]()) is also part of `lib.JiaGu` and provides in-memory DEX loading.

---

## Runtime Protection Flow

At runtime inside a protected APK, the protection bootstrap (injected as smali) instantiates `DexProtector` and uses it to decrypt and load the original DEX.

**Runtime DEX Protection Sequence**

```mermaid
sequenceDiagram
    participant App as "Protected App (boot)"
    participant DP as "DexProtector"
    participant AT as "android.app.ActivityThread"
    participant LA as "android.app.LoadedApk"
    participant N as "ApkToolPlus.decrypt() (native)"
    participant CL as "DexClassLoader /\nDynamicDexClassLoder"

    App->>DP: "new DexProtector(context)"
    DP->>AT: "reflect: currentActivityThread()"
    DP->>AT: "reflect: mPackages field"
    DP->>LA: "obtain LoadedApk WeakReference"

    App->>DP: "loadEncryptDex(inputStream)"
    DP->>N: "ApkToolPlus.decrypt(encryptedBytes)"
    N-->>DP: "plaintext DEX bytes"
    DP->>CL: "new DexClassLoader(decryptedFile, ...)"
    DP->>LA: "reflect: set mClassLoader = newClassLoader"
    CL-->>App: "ClassLoader active for app classes"
```

Sources: [lib.JiaGu/src/com/linchaolong/apktoolplus/jiagu/utils/DexProtector.java:29-115]()

---

## Build and Distribution Pipeline

The `UpdateJiaGuTask` Ant task (`app.Builder` module) is responsible for producing `jiagu.zip` from the `lib.JiaGu` source. Its `execute()` method delegates to `updateJiaGuZip()`.

**UpdateJiaGuTask Build Pipeline**

```mermaid
flowchart TD
    A["lib.JiaGu project\n(source)"]
    B["ant compile\n(via build.xml)"]
    C["bin/jiagu_proguard.jar\n(proguard-obfuscated)"]
    D["ApkToolPlus.jar2smali()\n→ bin/smali/"]
    E["libs/ directories\n(filter: *.so files only)"]
    F["ZipUtils.zip(\nsmali + libs\n→ jiagu.zip)"]
    G["outFileList[0]\n(primary jiagu.zip)"]
    H["outFileList[1..n]\n(distribution copies)"]

    A --> B --> C --> D
    A --> E
    D --> F
    E --> F
    F --> G
    G -->|"FileHelper.copyFile()"| H
```

Sources: [app.Builder/src/com/linchaolong/apktoolplus/builder/task/UpdateJiaGuTask.java:50-118]()

The `outFileList` is configured by the Ant build script. The first entry is the canonical output path; any additional entries receive copies for distribution (e.g., embedded into the `app` module resources directory).

The constant `JiaGu.JIAGU_ZIP` (referenced via `UpdateJiaGuTask.JIAGU_ZIP` at [app.Builder/src/com/linchaolong/apktoolplus/builder/task/UpdateJiaGuTask.java:20]()) defines the archive file name shared between the build task and the runtime loader.

---

## Integration into the Main App

The main `app` module reads `jiagu.zip` at runtime via the `JiaGu` class (package `com.linchaolong.apktoolplus.core.jiagu`). This class exposes the protection functionality to the UI and to `PackageTool`. During a protect operation, the contents of `jiagu.zip` — the smali bootstrap code and native libraries — are merged into the target APK's decompiled directory before recompilation.

This means the JiaGu system operates in two distinct phases:

| Phase | Location | Action |
|---|---|---|
| **Build time** | `app.Builder` / `UpdateJiaGuTask` | Compile lib.JiaGu → jiagu.zip |
| **Tool runtime** | `app` / `JiaGu` core class | Extract jiagu.zip → inject into target APK |
| **Protected APK runtime** | Inside the target device | `DexProtector` decrypts and loads original DEX |

For the detailed mechanics of each phase, see [DEX Encryption and Dynamic Loading](#6.1) and [JiaGu Build and Update Pipeline](#6.2).

---

