<!-- source: DeepWiki mcp.deepwiki.com · repo TEN-framework/ten-vad · extra page Java Installation · fetched 2026-11-25 -->

# Java Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/TestTenVad.java](examples/TestTenVad.java)
- [include/TenVad.java](include/TenVad.java)

</details>



## Purpose and Scope

This document covers the installation and setup of TEN VAD for Java applications. It explains how to configure the Java bindings (JNA-based), install required dependencies, and verify the installation across supported platforms (Linux, Windows, macOS, Android).

For usage examples and code patterns, see [Java Examples](#5.2). For complete API documentation, see [Java API Reference](#4.3). For architectural details about the JNA binding layer, see [Java Interface (JNA)](#2.4.3).

---

## Overview of Java Integration

TEN VAD provides Java support through Java Native Access (JNA), which allows Java code to call native C libraries without writing JNI code. The integration consists of two main components:

```mermaid
graph TB
    subgraph "Java Application Layer"
        UserCode["User Application Code"]
        TenVadClass["TenVad class<br/>(include/TenVad.java)"]
        VadResultClass["VadResult inner class"]
    end
    
    subgraph "JNA Bridge Layer"
        JNALib["JNA Library<br/>(jna-5.13.0.jar)"]
        CLibInterface["CLib interface<br/>(Native.load)"]
    end
    
    subgraph "Native Library Layer"
        LinuxLib["libten_vad.so<br/>(Linux x64)"]
        WindowsLib["ten_vad.dll<br/>(Windows x86/x64)"]
        MacOSLib["ten_vad.framework<br/>(macOS)"]
        AndroidLib["libten_vad.so<br/>(Android arm64/v7a)"]
    end
    
    UserCode --> TenVadClass
    TenVadClass --> VadResultClass
    TenVadClass --> CLibInterface
    CLibInterface --> JNALib
    JNALib --> LinuxLib
    JNALib --> WindowsLib
    JNALib --> MacOSLib
    JNALib --> AndroidLib
```

**Diagram: Java Integration Architecture**

The `TenVad` class wraps the native C API through JNA, automatically selecting the correct platform-specific library at runtime.

Sources: [include/TenVad.java:1-103](), [README.md:422-500]()

---

## Prerequisites

### Java Development Kit

TEN VAD requires **Java 8 or higher**. Verify your installation:

```bash
java -version
javac -version
```

Sources: [README.md:427-430]()

### JNA Library Dependency

The Java bindings require the **Java Native Access (JNA)** library. JNA provides the bridge between Java and native C libraries without requiring manual JNI code.

**Required JNA version**: 5.13.0 or compatible

Download JNA from Maven Central:
```bash
wget https://repo1.maven.org/maven2/net/java/dev/jna/jna/5.13.0/jna-5.13.0.jar
```

Or include in your build tool configuration (see [Build Tool Integration](#build-tool-integration) below).

Sources: [README.md:436-437](), [include/TenVad.java:10]()

### Platform-Specific Native Libraries

TEN VAD includes prebuilt native libraries for all supported platforms in the `lib/` directory:

| Platform | Library Path | Architectures | Size |
|----------|--------------|---------------|------|
| Linux | `lib/Linux/x64/libten_vad.so` | x64 | 306KB |
| Windows | `lib/Windows/x86/ten_vad.dll`<br/>`lib/Windows/x64/ten_vad.dll` | x86, x64 | 464KB, 508KB |
| macOS | `lib/macOS/ten_vad.framework/Versions/A/ten_vad` | arm64, x86_64 (Universal) | 731KB |
| Android | `lib/Android/arm64-v8a/libten_vad.so`<br/>`lib/Android/armeabi-v7a/libten_vad.so` | arm64-v8a, armeabi-v7a | 532KB, 373KB |

Sources: [README.md:248-301](), [include/TenVad.java:75-102]()

---

## Platform-Specific Requirements

### Linux

**System Dependency**: `libc++1` library must be installed.

```bash
sudo apt update
sudo apt install libc++1
```

This dependency is required for the C++ standard library used by the native VAD implementation.

Sources: [README.md:330-335](), [README.md:569-574](), [README.md:472-473]()

### Windows

**System Dependency**: Visual C++ Redistributable

Ensure the Visual C++ Redistributable runtime is installed. This is typically included with Windows or can be downloaded from Microsoft.

Sources: [README.md:474]()

### macOS

No additional system dependencies are required for macOS.

Sources: [README.md:475]()

### Android

For Android applications, include the native library in your APK:

1. Place the appropriate `.so` file in your project's `jniLibs` directory:
   - `jniLibs/arm64-v8a/libten_vad.so` (64-bit devices)
   - `jniLibs/armeabi-v7a/libten_vad.so` (32-bit devices)

2. The Android system will automatically load the correct architecture at runtime.

Sources: [README.md:287-292](), [README.md:476]()

---

## Installation Methods

### Method 1: Manual Setup (Git Clone)

This method is recommended for development, testing, or when you need access to examples.

#### Step 1: Clone the Repository

```bash
git clone https://github.com/TEN-framework/ten-vad.git
cd ten-vad
```

Sources: [README.md:238-240]()

#### Step 2: Download JNA Library

```bash
wget https://repo1.maven.org/maven2/net/java/dev/jna/jna/5.13.0/jna-5.13.0.jar
```

Sources: [README.md:436]()

#### Step 3: Compile Java Source Files

From the project root directory:

```bash
javac -encoding UTF-8 -cp jna-5.13.0.jar -d . include/TenVad.java examples/TestTenVad.java
```

This command:
- Uses UTF-8 encoding for source files
- Includes JNA library in classpath (`-cp jna-5.13.0.jar`)
- Outputs compiled classes to current directory (`-d .`)
- Compiles both the library and example code

Sources: [README.md:436-437]()

#### Step 4: Verify Installation

Run the test example from the project root:

```bash
java -cp .:jna-5.13.0.jar TestTenVad examples/s0724-s0730.wav examples/out.txt
```

Or from the examples directory:

```bash
cd examples
java -cp ..:../jna-5.13.0.jar TestTenVad s0724-s0730.wav out.txt
```

If successful, you should see output showing frame-by-frame VAD results written to `out.txt`.

Sources: [README.md:440-444]()

### Method 2: Build Tool Integration

For production applications, integrate TEN VAD as a dependency in your build tool.

#### Maven Configuration

Add the following to your `pom.xml`:

```xml
<dependencies>
    <!-- JNA dependency -->
    <dependency>
        <groupId>net.java.dev.jna</groupId>
        <artifactId>jna</artifactId>
        <version>5.13.0</version>
    </dependency>
</dependencies>

<build>
    <resources>
        <!-- Include native libraries in build -->
        <resource>
            <directory>${project.basedir}/lib</directory>
            <includes>
                <include>**/*.so</include>
                <include>**/*.dll</include>
                <include>**/*.framework/**</include>
            </includes>
        </resource>
    </resources>
</build>
```

#### Gradle Configuration

Add to your `build.gradle`:

```groovy
dependencies {
    implementation 'net.java.dev.jna:jna:5.13.0'
}

// Include native libraries
sourceSets {
    main {
        resources {
            srcDirs = ['lib']
        }
    }
}
```

#### Including TenVad Source

Since TEN VAD is not yet published to Maven Central, include the source files directly:

1. Copy `include/TenVad.java` to your project's source directory (e.g., `src/main/java/com/ten/vad/`)
2. Copy the appropriate native libraries from `lib/` to your resources directory
3. The build tool will package them into your application

Sources: [include/TenVad.java:8]()

---

## Library Loading Mechanism

The `TenVad` class automatically locates and loads the correct native library for the current platform through the `getLibPath()` method.

```mermaid
graph TD
    Start["TenVad constructor called"]
    GetOS["Detect OS name<br/>(System.getProperty)"]
    GetArch["Detect architecture<br/>(os.arch)"]
    FindBase["Search for project root<br/>(lib/ directory)"]
    ConstructPath["Construct library path:<br/>lib/Platform/Arch/library"]
    LoadLib["JNA Native.load()"]
    End["Native library loaded"]
    
    Start --> GetOS
    GetOS --> GetArch
    GetArch --> FindBase
    FindBase --> ConstructPath
    ConstructPath --> LoadLib
    LoadLib --> End
```

**Diagram: Native Library Loading Process**

### Platform Detection Logic

The library path is determined by [include/TenVad.java:75-102]():

1. **Detect Operating System**: Read `os.name` system property
   - Linux: looks for `libten_vad.so` in `lib/Linux/x64/`
   - Windows: looks for `ten_vad.dll` in `lib/Windows/x86/` or `x64/` based on `os.arch`
   - macOS: looks for `ten_vad.framework/Versions/A/ten_vad` in `lib/macOS/`

2. **Locate Project Root**: Starting from the class file location, traverse up the directory tree until a `lib/` directory is found [include/TenVad.java:85-92]()

3. **Fallback**: If library path cannot be determined, returns `"ten_vad"` and relies on system library path [include/TenVad.java:101]()

### Platform-Specific Paths

| Platform | Detection String | Library Path Format |
|----------|------------------|---------------------|
| Linux | `os.name.contains("linux")` | `lib/Linux/x64/libten_vad.so` |
| Windows | `os.name.contains("windows")` | `lib/Windows/{x86\|x64}/ten_vad.dll` |
| macOS | `os.name.contains("mac")` | `lib/macOS/ten_vad.framework/Versions/A/ten_vad` |

Sources: [include/TenVad.java:75-102]()

---

## Key Java Classes and Interfaces

### TenVad Class

The main class providing VAD functionality [include/TenVad.java:15-103]():

```mermaid
classDiagram
    class TenVad {
        -Pointer vadHandle
        -int hopSize
        -float threshold
        +TenVad(int hopSize, float threshold)
        +VadResult process(short[] audioData)
        +void destroy()
        +String getVersion()
        +int getHopSize()
        +float getThreshold()
        -String getLibPath()
    }
    
    class VadResult {
        -float probability
        -int flag
        +float getProbability()
        +int getFlag()
        +boolean isVoiceDetected()
    }
    
    class CLib {
        <<interface>>
        +int ten_vad_create(PointerByReference, int, float)
        +int ten_vad_process(Pointer, short[], int, float[], int[])
        +int ten_vad_destroy(PointerByReference)
        +String ten_vad_get_version()
    }
    
    TenVad --> VadResult : returns
    TenVad --> CLib : uses
    CLib --> "Native Library" : loads
```

**Diagram: TenVad Class Structure**

### CLib Interface

The JNA interface mapping to native C functions [include/TenVad.java:16-22]():

- `ten_vad_create()`: Creates a VAD instance
- `ten_vad_process()`: Processes audio frames
- `ten_vad_destroy()`: Destroys a VAD instance
- `ten_vad_get_version()`: Returns library version string

The interface is loaded via `Native.load(getLibPath(), CLib.class)` which establishes the connection between Java method signatures and native C functions.

### VadResult Inner Class

Encapsulates the output of VAD processing [include/TenVad.java:63-73]():

- `probability`: Float value [0.0-1.0] indicating voice probability
- `flag`: Integer (0 or 1) indicating binary voice detection
- `isVoiceDetected()`: Convenience method returning boolean

Sources: [include/TenVad.java:15-103]()

---

## Verification and Testing

### Basic Compilation Test

Compile the example code to verify setup:

```bash
javac -encoding UTF-8 -cp jna-5.13.0.jar -d . include/TenVad.java examples/TestTenVad.java
```

Expected output: No errors, compiled `.class` files in `com/ten/vad/` directory.

### Run Example Application

The `TestTenVad` example demonstrates file-based processing [examples/TestTenVad.java:26-59]():

```bash
# From project root
java -cp .:jna-5.13.0.jar TestTenVad examples/s0724-s0730.wav examples/out.txt

# Expected output:
# TEN VAD initialized with hop_size=256, threshold=0.5
# Audio format: PCM_SIGNED 16000.0 Hz, 16 bit, mono, 2 bytes/frame, little-endian
# Loaded N audio samples
# Processing M frames...
# [0] 0.123456, 0
# [1] 0.234567, 0
# ...
# Processing completed successfully!
```

### Verify Output

Check that `out.txt` contains frame-by-frame results:

```bash
cat examples/out.txt
# Each line format: [frame_index] probability, flag
# Example:
# [0] 0.003456, 0
# [1] 0.002345, 0
# [150] 0.876543, 1
```

Sources: [examples/TestTenVad.java:26-59](), [README.md:440-444]()

---

## Common Issues and Troubleshooting

### Issue: UnsatisfiedLinkError

**Symptom**: `java.lang.UnsatisfiedLinkError: Unable to load library 'ten_vad'`

**Causes and Solutions**:

1. **Native library not found**
   - Verify `lib/` directory structure is intact
   - Check that library exists for your platform
   - Ensure you're running from project root directory

2. **Missing system dependencies** (Linux)
   ```bash
   sudo apt install libc++1
   ```

3. **Incorrect library path**
   - Verify `getLibPath()` returns correct path for your platform
   - Check `System.getProperty("os.name")` and `System.getProperty("os.arch")` values

### Issue: ClassNotFoundException

**Symptom**: `Error: Could not find or load main class TestTenVad`

**Solution**: Ensure classpath includes both current directory and package structure:
```bash
java -cp .:jna-5.13.0.jar TestTenVad examples/s0724-s0730.wav examples/out.txt
```

### Issue: Wrong Audio Format

**Symptom**: `IllegalArgumentException: Audio sample rate must be 16kHz`

**Solution**: TEN VAD requires specific audio format [examples/TestTenVad.java:72-85]():
- Sample rate: 16kHz
- Bit depth: 16-bit
- Channels: Mono (1 channel)

Convert audio files using ffmpeg:
```bash
ffmpeg -i input.wav -ar 16000 -ac 1 -sample_fmt s16 output.wav
```

### Issue: Frame Size Mismatch

**Symptom**: `IllegalArgumentException: Audio data length must be 256`

**Solution**: Audio frames must match `hopSize` parameter [include/TenVad.java:38-39](). Default is 256 samples (16ms at 16kHz).

Sources: [include/TenVad.java:28-45](), [examples/TestTenVad.java:64-85]()

---

## Next Steps

After successful installation:

1. **Explore Examples**: See [Java Examples](#5.2) for complete usage patterns including:
   - File processing [examples/TestTenVad.java:64-125]()
   - Real-time microphone input [examples/TestTenVad.java:140-183]()

2. **API Documentation**: Review [Java API Reference](#4.3) for detailed method descriptions

3. **Integration**: Integrate TEN VAD into your application following patterns in [examples/TestTenVad.java:1-185]()

4. **Performance Tuning**: Adjust `hopSize` and `threshold` parameters as documented in [Configuration and Tuning](#8.2)

Sources: [README.md:422-500](), [examples/TestTenVad.java:1-185]()

---

