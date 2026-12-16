<!-- source: DeepWiki mcp.deepwiki.com · repo Evil0ctal/AndroidReverse101 · page 4 Android Internals Deep Dives · fetched 2026-11-16 -->

# Android Internals Deep Dives

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



**Purpose**: This section provides comprehensive technical deep-dives into Android's internal architecture and low-level mechanisms. These topics form the foundational knowledge required for effective Android reverse engineering, covering runtime execution models, process lifecycle, security enforcement, data storage, and assembly-level programming. 

**Scope**: The material covered includes Dalvik VM vs ART Runtime ([4.1](#4.1)), Android Process Management ([4.2](#4.2)), Android Permission System ([4.3](#4.3)), Android Application Storage Architecture ([4.4](#4.4)), and ARM Assembly Programming ([4.5](#4.5)). These topics correspond to Days 10-15 of the Stage 1 curriculum. For practical application of these concepts, see Stage 2: APK Reverse Engineering Basics ([2.2](#2.2)). For the complete learning progression, see Learning Curriculum ([2](#2)).

---

## Overview of Android Internal Systems

Android's internal architecture consists of multiple interconnected layers, each critical for reverse engineering analysis. Understanding these systems enables precise manipulation of application behavior, security bypass, and vulnerability discovery.

### Core System Architecture

```mermaid
graph TB
    subgraph "Application Layer"
        APK["APK Package<br/>/data/app/"]
        DEX["DEX Bytecode<br/>classes.dex"]
        Native["Native Libraries<br/>lib/armeabi-v7a/"]
    end
    
    subgraph "Runtime Layer"
        ART["ART Runtime<br/>Android 5.0+"]
        Dalvik["Dalvik VM<br/>Android 4.4-"]
        DexOpt["dex2oat<br/>AOT Compilation"]
        OAT["OAT Files<br/>/data/dalvik-cache/"]
    end
    
    subgraph "Process Management Layer"
        Zygote["Zygote Process<br/>init.zygote"]
        SystemServer["System Server<br/>AMS, PMS, WMS"]
        AppProcess["App Process<br/>app_process"]
        LMK["Low Memory Killer<br/>OOM Adjuster"]
    end
    
    subgraph "Security Layer"
        Permissions["Permission System<br/>AndroidManifest.xml"]
        SELinux["SELinux<br/>MAC Enforcement"]
        Sandbox["App Sandbox<br/>/data/data/pkg/"]
    end
    
    subgraph "Storage Layer"
        InternalStorage["/data/data/pkg/files/"]
        SharedPrefs["/data/data/pkg/shared_prefs/"]
        SQLiteDB["/data/data/pkg/databases/"]
        ExternalStorage["/sdcard/Android/data/pkg/"]
    end
    
    subgraph "Native Layer"
        ARM32["ARMv7 Instructions<br/>32-bit"]
        ARM64["ARMv8 Instructions<br/>64-bit"]
        JNI["JNI Bridge<br/>Java_*"]
        SO["ELF Shared Objects<br/>.so files"]
    end
    
    APK --> DEX
    APK --> Native
    DEX --> ART
    DEX --> Dalvik
    ART --> DexOpt
    DexOpt --> OAT
    
    Zygote --> SystemServer
    Zygote --> AppProcess
    SystemServer --> LMK
    
    AppProcess --> ART
    AppProcess --> Permissions
    AppProcess --> Sandbox
    
    Sandbox --> InternalStorage
    Sandbox --> SharedPrefs
    Sandbox --> SQLiteDB
    Sandbox --> ExternalStorage
    
    Native --> ARM32
    Native --> ARM64
    Native --> JNI
    Native --> SO
    
    ART -.executes.-> Native
    Permissions -.enforces.-> SELinux
```

**Sources**: 
- [README.md:17-42]() (Stage 1 curriculum structure)
- [README.md:31]() (Day 10: Dalvik vs ART Runtime)
- [README.md:32]() (Day 11: Android Process Management)
- [README.md:33]() (Day 12: Android Permission Mechanism)
- [README.md:34]() (Day 13: Android APP Directory Structure)

---

## Runtime Execution Models

Android applications execute through two distinct runtime environments: **Dalvik VM** (legacy) and **ART Runtime** (modern). Understanding these execution models is critical for reverse engineering because they determine DEX bytecode structure, compilation artifacts, and hooking strategies.

### Dalvik vs ART Comparison

| Aspect | Dalvik VM | ART Runtime |
|--------|-----------|-------------|
| **Android Version** | Android 4.4 and earlier | Android 5.0+ |
| **Execution Mode** | JIT (Just-In-Time) | AOT (Ahead-Of-Time) |
| **Bytecode Format** | DEX (Dalvik Executable) | DEX → OAT |
| **Compilation Time** | Runtime interpretation + selective JIT | Installation-time full AOT |
| **Memory Efficiency** | Lower (interpreted overhead) | Higher (native code) |
| **Startup Performance** | Slower (runtime compilation) | Faster (pre-compiled) |
| **Disk Space** | Lower (no pre-compiled code) | Higher (OAT files in `/data/dalvik-cache/`) |
| **Reverse Engineering** | Direct DEX analysis | Requires OAT unpacking |
| **Debugging Tools** | `baksmali`, `smali` | `oatdump`, `dexdump` |

### Execution Flow Diagram

```mermaid
graph LR
    subgraph "Dalvik Execution"
        JavaCode1["Java/Kotlin<br/>Source Code"]
        DEX1["classes.dex<br/>DEX Bytecode"]
        DalvikVM["Dalvik VM<br/>Interpreter + JIT"]
        NativeCode1["ARM Machine Code<br/>JIT Compiled"]
    end
    
    subgraph "ART Execution"
        JavaCode2["Java/Kotlin<br/>Source Code"]
        DEX2["classes.dex<br/>DEX Bytecode"]
        Dex2Oat["dex2oat<br/>AOT Compiler"]
        OATFile["*.oat<br/>ELF Format"]
        ARTRuntime["ART Runtime<br/>Direct Execution"]
    end
    
    JavaCode1 --> DEX1
    DEX1 --> DalvikVM
    DalvikVM --> NativeCode1
    
    JavaCode2 --> DEX2
    DEX2 --> Dex2Oat
    Dex2Oat --> OATFile
    OATFile --> ARTRuntime
```

**Key Reverse Engineering Implications**:

- **Dalvik**: DEX files are directly interpretable. Tools like `baksmali` can decompile to Smali assembly. Dynamic hooking with Frida targets DEX methods directly.
- **ART**: DEX files are compiled to OAT format at installation. Requires additional steps to extract and analyze native code. Tools like `oatdump` inspect OAT structure.

**Sources**: 
- [README.md:31]() (Day 10: Dalvik vs ART Runtime reference)

---

## Process Lifecycle and Management

Android's process management system, centered around the **Zygote process**, is fundamental to understanding application startup, memory management, and security isolation. Reverse engineers must understand this architecture to properly attach debuggers, inject code, and analyze runtime behavior.

### Zygote Process Architecture

```mermaid
graph TD
    Init["init<br/>PID 1"]
    
    Init --> Zygote["zygote<br/>App Process Template"]
    Init --> SystemServer["system_server<br/>Core Services"]
    
    Zygote --> Preload["Preloaded Resources<br/>Framework Classes<br/>System Libraries"]
    
    Zygote --> AppProcess1["App Process 1<br/>com.example.app1"]
    Zygote --> AppProcess2["App Process 2<br/>com.example.app2"]
    Zygote --> AppProcess3["App Process 3<br/>com.example.app3"]
    
    SystemServer --> AMS["ActivityManagerService<br/>Process Management"]
    SystemServer --> PMS["PackageManagerService<br/>Package Installation"]
    SystemServer --> WMS["WindowManagerService<br/>Display Management"]
    
    AMS --> OOMAdj["OOM Adjuster<br/>Process Priority"]
    AMS --> LMK["Low Memory Killer<br/>Process Termination"]
    
    AppProcess1 --> Sandbox1["/data/data/com.example.app1/"]
    AppProcess2 --> Sandbox2["/data/data/com.example.app2/"]
    AppProcess3 --> Sandbox3["/data/data/com.example.app3/"]
```

### Process Priority Levels

| Priority Level | OOM Adj Value | Description | Kill Likelihood |
|----------------|---------------|-------------|-----------------|
| **Foreground** | 0 | Currently interacting with user | Very Low |
| **Visible** | 100 | Visible but not foreground | Low |
| **Service** | 300-500 | Running background service | Medium |
| **Cached (Empty)** | 900+ | Not running active components | High |

**Reverse Engineering Commands**:

```bash
# View all running processes
adb shell ps | grep <package_name>

# Get process priority (OOM adj)
adb shell cat /proc/<PID>/oom_adj

# Attach Frida to process
frida -U -n <package_name>

# Monitor process lifecycle
adb logcat | grep ActivityManager
```

**Sources**: 
- [README.md:32]() (Day 11: Android Process Management reference)

---

## Permission System Architecture

Android's permission system implements multi-layered access control through manifest declarations, runtime checks, and SELinux enforcement. Understanding permission mechanisms is critical for bypassing security restrictions and analyzing application attack surfaces.

### Permission Classification

```mermaid
graph TB
    Permissions["Android Permissions"]
    
    Permissions --> Normal["Normal Permissions<br/>Auto-granted at install"]
    Permissions --> Dangerous["Dangerous Permissions<br/>Runtime user approval"]
    Permissions --> Signature["Signature Permissions<br/>Same developer signature"]
    Permissions --> Special["Special Permissions<br/>System-level access"]
    
    Normal --> NormalExamples["INTERNET<br/>ACCESS_NETWORK_STATE<br/>VIBRATE"]
    
    Dangerous --> DangerousGroups["Permission Groups"]
    DangerousGroups --> Camera["CAMERA"]
    DangerousGroups --> Location["ACCESS_FINE_LOCATION<br/>ACCESS_COARSE_LOCATION"]
    DangerousGroups --> Storage["READ_EXTERNAL_STORAGE<br/>WRITE_EXTERNAL_STORAGE"]
    DangerousGroups --> Contacts["READ_CONTACTS<br/>WRITE_CONTACTS"]
    
    Signature --> SignatureExamples["BIND_VPN_SERVICE<br/>BIND_ACCESSIBILITY_SERVICE"]
    
    Special --> SpecialExamples["SYSTEM_ALERT_WINDOW<br/>WRITE_SETTINGS<br/>REQUEST_INSTALL_PACKAGES"]
```

### Permission Request Flow

```mermaid
sequenceDiagram
    participant App
    participant AndroidManifest["AndroidManifest.xml"]
    participant PMS["PackageManagerService"]
    participant AMS["ActivityManagerService"]
    participant User
    
    App->>AndroidManifest: Declare permission<br/>&lt;uses-permission&gt;
    AndroidManifest->>PMS: Parse at install time
    
    alt Normal Permission
        PMS->>PMS: Auto-grant
    else Dangerous Permission
        App->>AMS: requestPermissions()
        AMS->>User: Show permission dialog
        User->>AMS: Grant/Deny
        AMS->>App: onRequestPermissionsResult()
    end
    
    App->>PMS: checkSelfPermission()
    PMS->>App: PERMISSION_GRANTED/DENIED
```

### Permission Bypass Techniques

| Technique | Tool | Target | Difficulty |
|-----------|------|--------|------------|
| **Manifest Modification** | APKTool | `AndroidManifest.xml` | Low |
| **Runtime Hook** | Frida/Xposed | `checkSelfPermission()` | Medium |
| **SELinux Policy Patch** | Custom ROM | `sepolicy` | High |
| **Process Injection** | Frida | System processes | High |

**Example Frida Hook for Permission Bypass**:

```javascript
// Hook checkSelfPermission to always return GRANTED
Java.perform(function() {
    var Context = Java.use("android.content.Context");
    Context.checkSelfPermission.implementation = function(permission) {
        console.log("[+] checkSelfPermission called for: " + permission);
        return 0; // PackageManager.PERMISSION_GRANTED
    };
});
```

**Sources**: 
- [README.md:33]() (Day 12: Android Permission Mechanism reference)

---

## Storage Architecture and Data Persistence

Android applications store data in multiple locations with varying security boundaries. Understanding storage architecture is essential for data extraction, configuration manipulation, and vulnerability discovery.

### Application Storage Hierarchy

```mermaid
graph TB
    AppStorage["Application Storage"]
    
    AppStorage --> InternalPrivate["/data/data/pkg/<br/>Internal Private Storage"]
    AppStorage --> ExternalShared["/sdcard/Android/data/pkg/<br/>External Shared Storage"]
    
    InternalPrivate --> Files["/files/<br/>Application Files"]
    InternalPrivate --> Cache["/cache/<br/>Temporary Cache"]
    InternalPrivate --> SharedPrefs["/shared_prefs/<br/>XML Key-Value Store"]
    InternalPrivate --> Databases["/databases/<br/>SQLite Databases"]
    InternalPrivate --> CodeCache["/code_cache/<br/>Compiled Code"]
    InternalPrivate --> Lib["/lib/<br/>Native Libraries"]
    
    Files --> FilesContent["User documents<br/>Downloaded data<br/>Logs"]
    
    SharedPrefs --> PrefsContent["*.xml<br/>Preferences<br/>Settings<br/>Tokens"]
    
    Databases --> DBContent["*.db<br/>User data<br/>Application state<br/>Cached content"]
    
    ExternalShared --> ExternalFiles["/files/<br/>Public Files"]
    ExternalShared --> ExternalCache["/cache/<br/>Public Cache"]
```

### Storage Access Control

| Storage Location | Path Pattern | Permissions | Root Required | ADB Access |
|------------------|--------------|-------------|---------------|------------|
| **Internal Files** | `/data/data/pkg/files/` | App UID only | Yes | Yes (with run-as) |
| **Shared Preferences** | `/data/data/pkg/shared_prefs/` | App UID only | Yes | Yes (with run-as) |
| **SQLite Databases** | `/data/data/pkg/databases/` | App UID only | Yes | Yes (with run-as) |
| **External Storage** | `/sdcard/Android/data/pkg/` | Public read (varies) | No | Yes |

### Data Extraction Commands

```bash
# Extract entire app data directory (requires root)
adb shell su -c "tar -czf /sdcard/app_data.tar.gz /data/data/com.example.app/"
adb pull /sdcard/app_data.tar.gz

# Extract specific database (non-root, debuggable app)
adb shell run-as com.example.app cat databases/app.db > app.db

# View SharedPreferences
adb shell run-as com.example.app cat shared_prefs/settings.xml

# SQLite database analysis
adb shell
su
sqlite3 /data/data/com.example.app/databases/app.db
.tables
.schema table_name
SELECT * FROM table_name;
```

**Sources**: 
- [README.md:34]() (Day 13: Android APP Directory Structure reference)

---

## ARM Assembly and Native Code Analysis

Android applications frequently use native code (`.so` libraries) for performance-critical operations and security-sensitive logic. Understanding ARM assembly is essential for analyzing JNI methods, bypassing native protections, and reverse engineering cryptographic implementations.

### ARM Architecture Overview

```mermaid
graph LR
    subgraph "ARM32 (ARMv7)"
        Registers32["Registers<br/>R0-R12: General<br/>R13/SP: Stack Pointer<br/>R14/LR: Link Register<br/>R15/PC: Program Counter"]
        
        Instructions32["Common Instructions<br/>MOV: Move data<br/>ADD/SUB: Arithmetic<br/>LDR/STR: Load/Store<br/>BL/BX: Branch/Call"]
    end
    
    subgraph "ARM64 (ARMv8)"
        Registers64["Registers<br/>X0-X30: 64-bit<br/>W0-W30: 32-bit<br/>SP: Stack Pointer<br/>LR: Link Register<br/>PC: Program Counter"]
        
        Instructions64["Common Instructions<br/>MOV: Move data<br/>ADD/SUB: Arithmetic<br/>LDR/STR: Load/Store<br/>BL/BR: Branch/Call"]
    end
    
    JavaLayer["Java/Kotlin Layer<br/>DEX Bytecode"]
    JNI["JNI Interface<br/>Java_*_native()"]
    
    JavaLayer --> JNI
    JNI --> ARM32
    JNI --> ARM64
```

### ARM Instruction Reference Table

| Instruction | Syntax | Purpose | Example |
|-------------|--------|---------|---------|
| **MOV** | `MOV Rd, Op2` | Move data to register | `MOV R0, #0x10` |
| **ADD** | `ADD Rd, Rn, Op2` | Addition | `ADD R0, R1, R2` |
| **SUB** | `SUB Rd, Rn, Op2` | Subtraction | `SUB R0, R1, #5` |
| **LDR** | `LDR Rd, [Rn]` | Load from memory | `LDR R0, [R1]` |
| **STR** | `STR Rd, [Rn]` | Store to memory | `STR R0, [R1]` |
| **BL** | `BL label` | Branch with link (call) | `BL function` |
| **BX** | `BX Rn` | Branch and exchange | `BX LR` (return) |
| **CMP** | `CMP Rn, Op2` | Compare (sets flags) | `CMP R0, #0` |
| **B.EQ** | `B.EQ label` | Branch if equal | `B.EQ skip` |

### Native Code Analysis Workflow

```mermaid
graph TD
    SO["libname.so<br/>Native Library"]
    
    SO --> StaticAnalysis["Static Analysis"]
    SO --> DynamicAnalysis["Dynamic Analysis"]
    
    StaticAnalysis --> ReadELF["readelf<br/>ELF header analysis"]
    StaticAnalysis --> IDA["IDA Pro/Ghidra<br/>Disassembly"]
    StaticAnalysis --> Strings["strings<br/>Extract literals"]
    
    DynamicAnalysis --> Frida["Frida<br/>Interceptor.attach()"]
    DynamicAnalysis --> GDB["GDB/LLDB<br/>Breakpoint debugging"]
    DynamicAnalysis --> Strace["strace<br/>System call trace"]
    
    ReadELF --> Exports["Exported Functions<br/>JNI_OnLoad<br/>Java_*"]
    IDA --> DecompiledC["Decompiled C Code<br/>Function logic"]
    Frida --> RuntimeHook["Runtime Hooking<br/>Argument/Return modification"]
    GDB --> MemoryDump["Memory Inspection<br/>Register values"]
```

### JNI Method Naming Convention

JNI methods follow strict naming: `Java_<package>_<class>_<method>`

**Example**:
```c
// Native method declaration in Java
package com.example.app;
public native String decrypt(String encryptedData);

// Corresponding JNI implementation in C/C++
JNIEXPORT jstring JNICALL
Java_com_example_app_MainActivity_decrypt(JNIEnv *env, jobject thiz, jstring encrypted_data) {
    // Implementation
}
```

**Frida Hook for Native Function**:

```javascript
// Hook native function
Interceptor.attach(Module.findExportByName("libnative.so", "Java_com_example_app_MainActivity_decrypt"), {
    onEnter: function(args) {
        console.log("[+] decrypt() called");
        console.log("    Encrypted: " + Java.vm.getEnv().getStringUtfChars(args[2], null).readCString());
    },
    onLeave: function(retval) {
        var result = Java.vm.getEnv().getStringUtfChars(retval, null).readCString();
        console.log("    Decrypted: " + result);
    }
});
```

**Sources**: 
- [README.md:27-29]() (Day 6-8: ARM assembly and function calling)
- [README.md:36]() (Day 15: ARM Assembly Experiment reference)

---

## Knowledge Integration Map

The Android internal systems covered in this section form an interconnected knowledge graph. Mastery of one area enhances understanding of others.

```mermaid
graph TB
    Runtime["Runtime Execution<br/>Dalvik/ART<br/>Section 4.1"]
    
    Process["Process Management<br/>Zygote/System Server<br/>Section 4.2"]
    
    Permissions["Permission System<br/>Manifest/SELinux<br/>Section 4.3"]
    
    Storage["Storage Architecture<br/>/data/data/<br/>Section 4.4"]
    
    Assembly["ARM Assembly<br/>Native Code<br/>Section 4.5"]
    
    Runtime -.compiles to.-> Assembly
    Runtime -.executes in.-> Process
    
    Process -.enforces.-> Permissions
    Process -.isolates.-> Storage
    
    Permissions -.protects.-> Storage
    
    Assembly -.accesses.-> Storage
    Assembly -.runs in.-> Process
    
    Stage2["Stage 2 Application<br/>APK Reverse Basics<br/>Section 2.2"]
    
    Runtime --> Stage2
    Process --> Stage2
    Permissions --> Stage2
    Storage --> Stage2
    Assembly --> Stage2
```

### Topic Dependencies for Reverse Engineering Tasks

| Task | Required Knowledge | Relevant Sections |
|------|-------------------|-------------------|
| **Hook Java Methods** | Runtime execution model, process attachment | [4.1](#4.1), [4.2](#4.2) |
| **Bypass Permission Checks** | Permission system, Frida hooking | [4.3](#4.3), [4.1](#4.1) |
| **Extract Encrypted Data** | Storage architecture, ADB access | [4.4](#4.4), [4.2](#4.2) |
| **Reverse Native Crypto** | ARM assembly, JNI analysis | [4.5](#4.5), [4.1](#4.1) |
| **Unpack Protected APK** | ART compilation, OAT format | [4.1](#4.1), [4.5](#4.5) |
| **Analyze Process Memory** | Process management, memory layout | [4.2](#4.2), [4.5](#4.5) |

**Sources**: 
- [README.md:17-42]() (Stage 1 curriculum overview)
- [README.md:45-71]() (Stage 2 curriculum showing application)

---

## Curriculum Integration

These Android internals topics form the foundation for the progression through the 100-day curriculum:

**Stage 1 Foundation (Days 10-15)**: Deep-dive material in this section
- Day 10: [Dalvik vs ART Runtime](#4.1)
- Day 11: [Android Process Management](#4.2)
- Day 12: [Android Permission Mechanism](#4.3)
- Day 13: [Android APP Directory Structure](#4.4)
- Day 15: [ARM Assembly Experiment](#4.5)

**Stage 2 Application (Days 21-50)**: Practical application of internals knowledge
- Day 22: Decompile APK (requires runtime understanding)
- Day 24-25: Smali Language (requires DEX/ART knowledge)
- Day 28-29: Frida Hooking (requires process/runtime knowledge)
- Day 30: JNI Analysis (requires ARM assembly knowledge)
- Day 32: Crack VIP (applies permission/storage knowledge)

**Stage 3 Mastery (Days 51-100)**: Advanced synthesis
- Day 60: CTF Challenges (combines all internals knowledge)
- Day 70: Vulnerability Discovery (deep system understanding)
- Day 100: Complete APP Reverse (full stack mastery)

For detailed curriculum progression, see [Learning Curriculum](#2). For hands-on application of these concepts, see [Crackme Challenges](#3).

**Sources**: 
- [README.md:17-82]() (Complete curriculum structure)

---

