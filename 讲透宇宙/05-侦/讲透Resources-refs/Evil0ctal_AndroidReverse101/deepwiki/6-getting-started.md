<!-- source: DeepWiki mcp.deepwiki.com · repo Evil0ctal/AndroidReverse101 · page 6 Getting Started · fetched 2026-11-16 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.idea/AndroidReverse101.iml](.idea/AndroidReverse101.iml)
- [.idea/misc.xml](.idea/misc.xml)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This document provides setup instructions for the AndroidReverse101 learning environment, including repository structure, development environment configuration, IDE setup, and tool installation. For curriculum content and learning paths, see [Learning Curriculum](#2). For practical challenges, see [Crackme Challenges](#3). For detailed tool usage guides, see [Tools and Ecosystem](#5).

---

## Purpose and Scope

The AndroidReverse101 repository is structured as a self-contained learning environment combining theoretical curriculum documentation with practical challenge files. This page covers:

- **Repository structure**: Understanding the folder organization and file locations
- **Development environment**: Python SDK configuration and IDE setup
- **Tool installation**: Installing the reverse engineering toolchain
- **Environment verification**: Confirming proper setup before beginning the curriculum

This guide assumes basic command-line proficiency. Advanced tool usage and reverse engineering techniques are covered in subsequent curriculum stages.

**Sources**: [README.md:1-196]()

---

## Repository Structure

The repository follows a three-layer organization: curriculum documentation, practical challenges, and project configuration.

```mermaid
graph TB
    Root["AndroidReverse101/<br/>(Repository Root)"]
    
    Root --> Curriculum["AndroidReverse101/<br/>(Curriculum Directory)"]
    Root --> Crackmes["Crackmes/<br/>(Challenge Files)"]
    Root --> Config["Project Configuration"]
    Root --> Docs["README.md<br/>LICENSE"]
    
    Curriculum --> Stage1["第一阶段_计算机基础_逆向概论/<br/>(Stage 1: Day 1-20)"]
    Curriculum --> Stage2["第二阶段_APK逆向基础/<br/>(Stage 2: Day 21-50)"]
    Curriculum --> Stage3["第三阶段_高级逆向_CTF挑战/<br/>(Stage 3: Day 51-100)"]
    
    Stage1 --> Day01["Day_1_什么是逆向工程.md"]
    Stage1 --> Day10["Day_10_Dalvik_vs._ART_运行时.md"]
    Stage1 --> Day15["Day_15_手写_ARM_汇编代码_实验.md"]
    Stage1 --> Day20["Day_20_CTF_逆向挑战_初级.md"]
    
    Stage2 --> Day21["Day_21_APK_文件结构解析.md"]
    Stage2 --> Day28["Day_28_使用_Frida_Hook_Java_方法.md"]
    Stage2 --> Day33["Day_33_绕过_SSL_Pinning.md"]
    Stage2 --> Day41["Day_41_解密加固_APK_初级.md"]
    
    Stage3 --> Day60["Day_60_深入分析_CTF_逆向挑战.md"]
    Stage3 --> Day70["Day_70_逆向挖掘_0Day_漏洞.md"]
    Stage3 --> Day100["Day_100_终极挑战_逆向一个完整_APP.md"]
    
    Crackmes --> Android["Android/"]
    Android --> Level01["Level_01/<br/>UnCrackable-Level1.apk<br/>README.md"]
    Android --> Level02["Level_02/<br/>UnCrackable-Level2.apk<br/>README.md"]
    Android --> Level03["Level_03/<br/>UnCrackable-Level3.apk"]
    Android --> Level04["Level_04/<br/>r2pay-v0.9.apk<br/>r2pay-v1.0.apk"]
    
    Config --> IdeaDir[".idea/<br/>(IDE Configuration)"]
    Config --> GitIgnore[".gitignore"]
    
    IdeaDir --> IML["AndroidReverse101.iml<br/>(Python Module)"]
    IdeaDir --> Misc["misc.xml<br/>(SDK Settings)"]
```

### Directory Layout

| Directory | Purpose | Key Files |
|-----------|---------|-----------|
| `AndroidReverse101/第一阶段_计算机基础_逆向概论/` | Stage 1 curriculum (Day 1-20) | 20 Markdown files covering foundational concepts |
| `AndroidReverse101/第二阶段_APK逆向基础/` | Stage 2 curriculum (Day 21-50) | 21 Markdown files covering APK analysis techniques |
| `AndroidReverse101/第三阶段_高级逆向_CTF挑战/` | Stage 3 curriculum (Day 51-100) | Advanced topics and CTF challenges |
| `Crackmes/Android/Level_01/` | Basic challenge | `UnCrackable-Level1.apk`, solution guide |
| `Crackmes/Android/Level_02/` | Intermediate challenge | `UnCrackable-Level2.apk`, solution guide |
| `Crackmes/Android/Level_03/` | Advanced challenge | `UnCrackable-Level3.apk` |
| `Crackmes/Android/Level_04/` | Expert challenge | `r2pay-v0.9.apk`, `r2pay-v1.0.apk` |
| `.idea/` | IDE configuration | PyCharm/IntelliJ project settings |

**Sources**: [README.md:17-81]()

---

## Prerequisites

### System Requirements

| Component | Requirement | Notes |
|-----------|-------------|-------|
| **Operating System** | Windows 10+, macOS 10.14+, or Linux | Ubuntu 20.04+ recommended for Linux |
| **Python** | 3.11 or 3.12 | Version specified in `.idea/AndroidReverse101.iml` |
| **RAM** | 8GB minimum, 16GB recommended | Required for running Android emulators and IDA Pro |
| **Storage** | 50GB+ free space | Tools, SDKs, and APK samples |
| **JDK** | OpenJDK 11 or higher | Required for `apktool` and Android tools |
| **Android SDK** | Platform Tools 33+ | `adb`, `aapt`, `zipalign` |

### Knowledge Prerequisites

Users should have basic understanding of:
- Command-line terminal usage
- File system navigation
- Basic programming concepts (variables, functions, control flow)
- Markdown syntax (for reading curriculum)

No prior reverse engineering experience is required - the curriculum starts from fundamentals.

**Sources**: [README.md:8-13](), [.idea/AndroidReverse101.iml:7](), [.idea/misc.xml:6]()

---

## Python Development Environment

### Python SDK Installation

The repository uses Python 3.11 or 3.12 as configured in the IDE project files.

```mermaid
graph LR
    Python["Python 3.11/3.12<br/>Installation"]
    
    Python --> VirtualEnv["Virtual Environment<br/>.venv/"]
    Python --> ProjectSDK["Project SDK<br/>Configuration"]
    
    VirtualEnv --> Dependencies["Python Dependencies<br/>(if any)"]
    ProjectSDK --> IDEConfig[".idea/AndroidReverse101.iml<br/>.idea/misc.xml"]
    
    IDEConfig --> BlackFormatter["Black Formatter<br/>(Code Style)"]
```

#### Installation Steps

**macOS/Linux:**
```bash
# Install Python 3.11 or 3.12
# macOS with Homebrew:
brew install python@3.11

# Ubuntu/Debian:
sudo apt update
sudo apt install python3.11 python3.11-venv

# Create virtual environment
cd AndroidReverse101
python3.11 -m venv .venv

# Activate virtual environment
source .venv/bin/activate
```

**Windows:**
```powershell
# Download Python 3.11 from python.org and install
# Or use winget:
winget install Python.Python.3.11

# Create virtual environment
cd AndroidReverse101
python -m venv .venv

# Activate virtual environment
.venv\Scripts\activate
```

**Sources**: [.idea/AndroidReverse101.iml:4-9](), [.idea/misc.xml:3-6](), [.gitignore:131-137]()

---

## IDE Configuration

### PyCharm / IntelliJ IDEA Setup

The repository includes pre-configured IDE settings in the `.idea/` directory.

```mermaid
graph TB
    IDERoot[".idea/<br/>(IDE Configuration Directory)"]
    
    IDERoot --> ModuleFile["AndroidReverse101.iml<br/>(Python Module Definition)"]
    IDERoot --> MiscFile["misc.xml<br/>(SDK and Tools)"]
    
    ModuleFile --> ContentRoot["Content Root<br/>file://$MODULE_DIR$"]
    ModuleFile --> ExcludedFolder["Excluded: .venv/<br/>(Virtual Environment)"]
    ModuleFile --> SDK["Python SDK<br/>Python 3.11 (AndroidReverse101)"]
    
    MiscFile --> BlackComponent["Black Formatter<br/>Python 3.12 SDK"]
    MiscFile --> ProjectSDK["ProjectRootManager<br/>Python 3.12 SDK"]
```

#### Opening the Project

1. **Launch PyCharm or IntelliJ IDEA**
   - PyCharm Community Edition or Professional
   - IntelliJ IDEA Ultimate (with Python plugin)

2. **Open Project**
   - File → Open
   - Navigate to `AndroidReverse101` directory
   - Click "Open"

3. **Configure Python Interpreter**
   - Settings/Preferences → Project: AndroidReverse101 → Python Interpreter
   - Select the `.venv` virtual environment
   - If not detected, click "Add Interpreter" → "Existing Environment"
   - Point to `.venv/bin/python` (macOS/Linux) or `.venv\Scripts\python.exe` (Windows)

4. **Verify Configuration**
   - The IDE should recognize the project as a Python module
   - `.venv` directory should appear grayed out (excluded)
   - Python SDK version should show 3.11 or 3.12

#### IDE Settings Reference

The configuration files specify:

| File | Configuration | Purpose |
|------|---------------|---------|
| `.idea/AndroidReverse101.iml` | Module type: `PYTHON_MODULE` | Defines project as Python module |
| `.idea/AndroidReverse101.iml` | Content root: `$MODULE_DIR$` | Sets project root directory |
| `.idea/AndroidReverse101.iml` | Excluded: `.venv` | Prevents indexing of virtual environment |
| `.idea/AndroidReverse101.iml` | JDK: `Python 3.11 (AndroidReverse101)` | Python interpreter for project |
| `.idea/misc.xml` | Black SDK: `Python 3.12` | Code formatter configuration |
| `.idea/misc.xml` | ProjectRootManager: `Python 3.12` | Project-level Python SDK |

**Sources**: [.idea/AndroidReverse101.iml:1-10](), [.idea/misc.xml:1-7]()

---

## Reverse Engineering Toolchain Installation

The curriculum requires a comprehensive toolchain spanning static analysis, dynamic instrumentation, network interception, and debugging tools.

### Tool Installation Overview

```mermaid
graph TB
    Toolchain["Reverse Engineering Toolchain"]
    
    Toolchain --> StaticTools["Static Analysis Tools"]
    Toolchain --> DynamicTools["Dynamic Analysis Tools"]
    Toolchain --> NetworkTools["Network Analysis Tools"]
    Toolchain --> PlatformTools["Android Platform Tools"]
    Toolchain --> Debuggers["Native Debuggers"]
    
    StaticTools --> jadx["jadx<br/>(Java Decompiler)"]
    StaticTools --> apktool["apktool<br/>(Resource Unpacker)"]
    StaticTools --> dex2jar["dex2jar<br/>(DEX to JAR)"]
    StaticTools --> IDA["IDA Pro / Ghidra<br/>(Disassembler)"]
    
    DynamicTools --> Frida["Frida<br/>(Dynamic Instrumentation)"]
    DynamicTools --> Xposed["Xposed Framework<br/>(System Hooks)"]
    DynamicTools --> DroidBox["DroidBox<br/>(Sandbox)"]
    
    NetworkTools --> Burp["Burp Suite<br/>(HTTP Proxy)"]
    NetworkTools --> Charles["Charles Proxy<br/>(Traffic Monitor)"]
    NetworkTools --> Wireshark["Wireshark<br/>(Packet Analyzer)"]
    NetworkTools --> reqable["reqable<br/>(API Inspector)"]
    
    PlatformTools --> ADB["adb<br/>(Android Debug Bridge)"]
    PlatformTools --> aapt["aapt<br/>(Asset Packaging Tool)"]
    PlatformTools --> zipalign["zipalign<br/>(APK Optimizer)"]
    
    Debuggers --> LLDB["LLDB<br/>(Native Debugger)"]
    Debuggers --> GDB["GDB<br/>(GNU Debugger)"]
```

### Core Tool Installation

#### 1. Static Analysis Tools

**jadx - Java Decompiler**
```bash
# macOS
brew install jadx

# Linux
wget https://github.com/skylot/jadx/releases/latest/download/jadx-1.5.0.zip
unzip jadx-1.5.0.zip -d jadx
sudo mv jadx /opt/
sudo ln -s /opt/jadx/bin/jadx /usr/local/bin/jadx

# Windows
# Download from https://github.com/skylot/jadx/releases
# Extract and add to PATH
```

**apktool - APK Resource Decompiler**
```bash
# macOS
brew install apktool

# Linux/Windows
# Download from https://ibotpeaches.github.io/Apktool/
wget https://raw.githubusercontent.com/iBotPeaches/Apktool/master/scripts/linux/apktool
wget https://bitbucket.org/iBotPeaches/apktool/downloads/apktool_2.9.3.jar
chmod +x apktool
sudo mv apktool apktool_2.9.3.jar /usr/local/bin/
```

**IDA Pro / Ghidra - Binary Disassemblers**
- **IDA Pro**: Commercial license required - https://hex-rays.com/ida-pro/
- **Ghidra**: Free NSA tool - https://ghidra-sre.org/

**Curriculum Usage**: Day 16 (反汇编工具介绍), Day 22 (如何反编译 APK)

#### 2. Dynamic Analysis Tools

**Frida - Dynamic Instrumentation**
```bash
# Install Frida CLI
pip install frida-tools

# Verify installation
frida --version

# Install Frida server on Android device (match version with CLI)
# Download from https://github.com/frida/frida/releases
adb push frida-server-16.1.4-android-arm64 /data/local/tmp/frida-server
adb shell "chmod 755 /data/local/tmp/frida-server"
adb shell "/data/local/tmp/frida-server &"
```

**Xposed Framework - System-level Hooks**
- Requires rooted Android device
- Download Xposed Installer APK
- Installation varies by Android version (LSPosed for Android 8+)
- Documentation: https://xposed.info/

**Curriculum Usage**: Day 28-29 (使用 Frida Hook Java 方法), Day 31 (Xposed 入门)

#### 3. Network Analysis Tools

**Burp Suite - HTTP Proxy**
```bash
# Download Community Edition from https://portswigger.net/burp/communitydownload

# macOS
brew install --cask burp-suite

# Linux
# Extract downloaded JAR and run
java -jar burpsuite_community_v2023.10.jar
```

**Certificate Configuration for Android**:
1. Export Burp CA certificate
2. Convert to Android format: `openssl x509 -inform DER -in cacert.der -out cacert.pem`
3. Get hash: `openssl x509 -inform PEM -subject_hash_old -in cacert.pem | head -1`
4. Rename: `mv cacert.pem <hash>.0`
5. Push to device: `adb push <hash>.0 /system/etc/security/cacerts/`

**Wireshark - Packet Analyzer**
```bash
# macOS
brew install --cask wireshark

# Linux
sudo apt install wireshark

# Windows
# Download from https://www.wireshark.org/download.html
```

**Curriculum Usage**: Day 33 (绕过 SSL Pinning), Day 36 (分析 WebSocket & API 请求)

#### 4. Android Platform Tools

**Android SDK Platform Tools**
```bash
# macOS
brew install --cask android-platform-tools

# Linux
# Download from https://developer.android.com/studio/releases/platform-tools
wget https://dl.google.com/android/repository/platform-tools-latest-linux.zip
unzip platform-tools-latest-linux.zip
sudo mv platform-tools /opt/
echo 'export PATH=$PATH:/opt/platform-tools' >> ~/.bashrc
source ~/.bashrc

# Verify installation
adb version
```

**Required Components**:
- `adb` (Android Debug Bridge)
- `aapt` (Android Asset Packaging Tool)
- `zipalign` (APK alignment tool)

#### 5. Native Debuggers

**LLDB/GDB for Native Debugging**
```bash
# macOS (LLDB included with Xcode)
xcode-select --install

# Linux (GDB)
sudo apt install gdb gdb-multiarch

# Android NDK (includes LLDB)
# Download from https://developer.android.com/ndk/downloads
```

**Curriculum Usage**: Day 18 (如何调试 Native 层), Day 30 (逆向 JNI 和 Native 方法)

**Sources**: [README.md:111-119]()

---

## Tool Verification and Testing

### Environment Verification Matrix

After installation, verify all tools are accessible:

| Tool | Command | Expected Output | Curriculum First Use |
|------|---------|-----------------|---------------------|
| `jadx` | `jadx --version` | Version number | Day 22 |
| `apktool` | `apktool --version` | Version number | Day 22 |
| `frida` | `frida --version` | Version number | Day 28 |
| `adb` | `adb version` | Version and build info | Day 11 |
| `aapt` | `aapt version` | Version info | Day 21 |
| `java` | `java -version` | Java version (11+) | Day 22 |
| `python` | `python --version` | Python 3.11 or 3.12 | Day 1 |

### Quick Test Procedure

```mermaid
graph LR
    Start["Environment Setup Complete"]
    
    Start --> Test1["Test Static Tools:<br/>jadx, apktool"]
    Test1 --> Test2["Test Dynamic Tools:<br/>Frida, adb"]
    Test2 --> Test3["Test Network Tools:<br/>Burp Suite"]
    Test3 --> Test4["Test Python Environment:<br/>SDK, IDE"]
    
    Test1 --> Fail1["Install Missing Tools"]
    Test2 --> Fail2["Configure Android Device"]
    Test3 --> Fail3["Configure CA Certificate"]
    Test4 --> Fail4["Configure Python SDK"]
    
    Fail1 --> Test1
    Fail2 --> Test2
    Fail3 --> Test3
    Fail4 --> Test4
    
    Test4 --> Ready["Ready to Start Day 1"]
```

#### Testing Static Analysis Tools

```bash
# Test jadx with Level 01 Crackme
jadx Crackmes/Android/Level_01/UnCrackable-Level1.apk -d output/

# Test apktool
apktool d Crackmes/Android/Level_01/UnCrackable-Level1.apk -o output_apktool/

# Verify DEX files are extracted
ls output/resources/*.dex
```

#### Testing Dynamic Analysis Tools

```bash
# Connect Android device/emulator
adb devices

# Test Frida connection
frida-ps -U

# Test Frida on a running app
frida -U -f com.android.settings --no-pause
```

#### Testing Network Analysis Tools

1. Start Burp Suite
2. Configure proxy listener (default: 127.0.0.1:8080)
3. Test with curl:
   ```bash
   curl -x http://127.0.0.1:8080 http://example.com
   ```
4. Verify request appears in Burp Suite HTTP History

**Sources**: [README.md:111-119]()

---

## Android Device Configuration

### Device Setup for Reverse Engineering

```mermaid
graph TB
    Device["Android Device<br/>(Physical or Emulator)"]
    
    Device --> RootAccess["Root Access<br/>(Required for Advanced Topics)"]
    Device --> USB["USB Debugging<br/>(Developer Options)"]
    Device --> Network["Network Configuration<br/>(Proxy Settings)"]
    
    RootAccess --> Magisk["Magisk<br/>(Root Manager)"]
    RootAccess --> SystemPartition["/system Partition<br/>(Write Access)"]
    
    USB --> ADBConnection["adb devices<br/>(Connection)"]
    ADBConnection --> Shell["adb shell<br/>(Command Access)"]
    ADBConnection --> Install["adb install<br/>(APK Installation)"]
    ADBConnection --> Push["adb push/pull<br/>(File Transfer)"]
    
    Network --> ProxyCert["CA Certificate<br/>(Burp Suite)"]
    Network --> ProxySettings["Wi-Fi Proxy<br/>(Manual Configuration)"]
    
    Magisk --> FridaServer["Frida Server<br/>(Persistent Install)"]
    Magisk --> XposedFramework["Xposed/LSPosed<br/>(System Hooks)"]
```

### Recommended Android Setup

**For Beginners (Non-rooted)**:
- Android Emulator (Android Studio AVD)
- Suitable for: Day 1-20, basic APK analysis
- Limitations: No Xposed, limited Frida capabilities

**For Intermediate (Rooted)**:
- Rooted physical device (Pixel, OnePlus) or rooted emulator
- Suitable for: Day 21-50, full Frida and Xposed access
- Required for: SSL pinning bypass, system-level hooks

**For Advanced (Custom ROM)**:
- LineageOS or custom ROM with SELinux permissive
- Suitable for: Day 51-100, advanced challenges
- Required for: Deep system modifications, Level 03-04 Crackmes

### USB Debugging Configuration

```bash
# Enable Developer Options on device:
# Settings → About Phone → Tap "Build Number" 7 times

# Enable USB Debugging:
# Settings → Developer Options → USB Debugging → Enable

# Verify connection
adb devices
# Output: List of devices attached
# <device_id>    device

# Test shell access
adb shell whoami
# Output: shell (or root if rooted)
```

**Sources**: [README.md:19-41]()

---

## Next Steps

After completing the environment setup:

### Learning Path

| Stage | Description | Start Here |
|-------|-------------|------------|
| **Stage 1** | Computer Foundations & Reverse Concepts | [Stage 1: Foundations](#2.1) |
| **Stage 2** | APK Reverse Engineering Basics | [Stage 2: APK Reverse](#2.2) |
| **Stage 3** | Advanced Reverse & CTF Challenges | [Stage 3: Advanced](#2.3) |

### First Day Curriculum

Begin with **Day 1: 什么是逆向工程？** (What is Reverse Engineering?)

Location: `AndroidReverse101/第一阶段_计算机基础_逆向概论/Day_1_什么是逆向工程.md`

This introductory lesson covers:
- Real-world vs. software reverse engineering
- Application scenarios for reverse engineering
- Ethical and legal considerations
- Android-specific reverse engineering landscape

### Challenge Progression

| Level | Challenge | Prerequisites | Curriculum Stage |
|-------|-----------|---------------|------------------|
| ⭐ | [UnCrackable-Level1](#3.1) | Day 1-25 | Stage 1-2 Basics |
| ⭐⭐ | [UnCrackable-Level2](#3.2) | Day 26-30 | Stage 2 Native Analysis |
| ⭐⭐⭐ | [UnCrackable-Level3](#3.3) | Day 31-41 | Stage 2 Obfuscation |
| ⭐⭐⭐⭐ | [r2pay Payment App](#3.4) | Day 51-70 | Stage 3 Advanced |

### Additional Resources

- **Tool Documentation**: See [Tools and Ecosystem](#5) for detailed usage guides
- **Android Internals**: See [Android Internals Deep Dives](#4) for system architecture
- **Community Support**: Join forums listed in [README.md:130-145]()

**Sources**: [README.md:17-96]()

---

## Troubleshooting Common Issues

### Python SDK Issues

**Problem**: IDE cannot find Python interpreter
```
Solution:
1. Verify virtual environment exists: ls .venv/
2. Recreate if missing: python3.11 -m venv .venv
3. Configure in IDE: Settings → Python Interpreter → Add → Existing
4. Select .venv/bin/python
```

### Tool Installation Issues

**Problem**: `jadx` command not found
```
Solution (macOS):
brew install jadx

Solution (Linux):
Check PATH includes tool directory
echo $PATH
Add to ~/.bashrc: export PATH=$PATH:/path/to/jadx/bin
source ~/.bashrc
```

### ADB Connection Issues

**Problem**: Device not detected by `adb`
```
Solution:
1. Check USB debugging enabled on device
2. Verify USB connection mode is File Transfer/MTP
3. Revoke USB debugging authorizations (device settings)
4. Restart adb server: adb kill-server && adb start-server
5. Check device appears: adb devices
```

### Frida Connection Issues

**Problem**: Frida cannot connect to device
```
Solution:
1. Verify frida-server running on device:
   adb shell ps | grep frida
2. Restart frida-server:
   adb shell killall frida-server
   adb shell /data/local/tmp/frida-server &
3. Check version match:
   frida --version (host)
   adb shell /data/local/tmp/frida-server --version
4. Versions must match exactly
```

### Certificate Installation Issues

**Problem**: Burp Suite certificate not trusted on Android 7+
```
Solution:
Android 7+ requires system-level certificates
1. Root device
2. Push certificate to /system/etc/security/cacerts/
3. Set correct permissions: chmod 644
4. Reboot device
Alternative: Use Android 6 emulator for testing
```

**Sources**: [README.md:111-119](), [.idea/AndroidReverse101.iml:1-10](), [.idea/misc.xml:1-7]()