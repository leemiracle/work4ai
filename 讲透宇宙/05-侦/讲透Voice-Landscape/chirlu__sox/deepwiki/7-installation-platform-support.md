<!-- source: DeepWiki mcp.deepwiki.com · repo chirlu/sox · page 7 Installation & Platform Support · fetched 2026-12-09 -->

# Installation & Platform Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [INSTALL](INSTALL)
- [README.osx](README.osx)
- [README.win32](README.win32)
- [cygbuild](cygbuild)
- [mingwbuild](mingwbuild)
- [osxbuild](osxbuild)
- [src/amr-nb.c](src/amr-nb.c)
- [src/amr-wb.c](src/amr-wb.c)
- [src/amr.h](src/amr.h)

</details>



This document outlines the installation process for SoX (Sound eXchange) across different operating systems and describes platform-specific considerations. SoX supports various operating systems including Linux, BSD, macOS, Windows, and other POSIX-compatible systems.

## Supported Platforms and Architecture

SoX is designed to be cross-platform compatible, with specific build and installation processes for different operating systems.

```mermaid
graph TD
    SoXCore["SoX Core System"] --> POSIX["POSIX Systems"]
    SoXCore --> Windows["Windows Systems"]
    SoXCore --> MacOS["macOS Systems"]
    
    POSIX --> Linux["Linux Distributions"]
    POSIX --> BSD["BSD Variants"]
    POSIX --> Solaris["Solaris"]
    
    Windows --> NativeWin["Native Windows<br>(MinGW)"]
    Windows --> CygwinWin["Cygwin Environment"]
    
    MacOS --> IntelMac["Intel macOS"]
    MacOS --> AppleSilicon["Apple Silicon"]
    
    NativeWin --> mingwbuild["mingwbuild script"]
    CygwinWin --> cygbuild["cygbuild script"]
    MacOS --> osxbuild["osxbuild script"]
```

Sources: [INSTALL:4-8](), [mingwbuild:1-11](), [cygbuild:1-12](), [osxbuild:1-10]()

## Installation Prerequisites

### Required Tools and Environment

For building SoX from source, these tools are required:

- C compiler (gcc or compatible)
- For git sources: GNU autotools (automake >= 1.9, autoconf >= 2.62, autoconf-archive)
- pkg-config (for library detection)

### Optional Libraries

SoX supports numerous audio formats through optional external libraries. These libraries can be installed before compiling SoX to enable additional functionality.

| Library | Purpose | License Type |
|---------|---------|--------------|
| OpencoreAMR-NB/WB | AMR narrow/wide-band support | Apache |
| VisualOn AMR-WB | AMR wide-band support | Apache |
| AO | Audio output | GPL |
| FLAC | Free Lossless Audio Codec | BSD |
| LADSPA | Audio plugins | LGPL + plugins' license |
| Lame MP3 encoder | MP3 encoding | LGPL |
| Twolame MP2 encoder | MP2 encoding | LGPL |
| libltdl | Dynamic library loading | LGPL |
| MAD MP3 decoder | MP3 decoding | GPL |
| Magic | File type detection | BSD |
| Ogg Vorbis | Ogg Vorbis format | BSD |
| Opus | Opus codec | BSD |
| PNG | PNG image support | zlib (BSD-like) |
| Sndfile | Audio file I/O | LGPL |
| WavPack | WavPack format | BSD |

Sources: [INSTALL:13-34]()

## Installation Process

The installation process for SoX follows a standard pattern but has platform-specific variations:

```mermaid
flowchart TD
    Start["Start Installation"] --> Prerequisites["Install Prerequisites"]
    Prerequisites --> SourceAcquisition["Acquire Source Code"]
    SourceAcquisition --> BuildConfiguration["Configure Build System"]
    BuildConfiguration --> Compilation["Compile SoX"]
    Compilation --> Testing["Test Installation"]
    Compilation --> Installation["Install SoX"]
    
    subgraph "Platform-Specific Build Process"
        BuildConfiguration --> POSIXConfig["POSIX: ./configure"]
        BuildConfiguration --> WinConfig["Windows: mingwbuild/cygbuild"]
        BuildConfiguration --> MacConfig["macOS: osxbuild"]
        
        POSIXConfig --> POSIXMake["make && make install"]
        WinConfig --> WinMake["Script handles compilation<br>and packaging"]
        MacConfig --> MacMake["Script handles compilation<br>and packaging"]
    end
    
    POSIXMake --> Installation
    WinMake --> Installation
    MacMake --> Installation
    
    BuildConfiguration -->|"Optional Formats"| FormatConfig["--enable-* flags"]
    BuildConfiguration -->|"Library Location"| LibraryConfig["CPATH, LIBRARY_PATH"]
    FormatConfig --> Compilation
    LibraryConfig --> Compilation
```

Sources: [INSTALL:38-58](), [mingwbuild:73-102](), [cygbuild:64-83](), [osxbuild:57-75]()

## POSIX Systems Installation

### Standard Build Process

On POSIX-compatible systems (Linux, BSD, Solaris, etc.), SoX is installed using the standard autotools approach:

1. For git sources:
   ```bash
   autoreconf -i
   ```

2. Configuration and compilation:
   ```bash
   ./configure
   make
   make install
   ```

3. Optional testing:
   ```bash
   make installcheck
   ```

4. Optional documentation:
   ```bash
   make html
   make install-html
   make pdf
   make install-pdf
   ```

Sources: [INSTALL:45-77]()

### Custom Build Options

SoX supports various build options that can be passed to the `configure` script:

- `--with-distro='NAME'`: Identify distribution (for bug reports)
- `--enable-*`: Control optional format support 
- `--with-*`: Control external library usage

Example of enabling dynamic loading of FLAC support:
```bash
./configure --enable-flac=dyn
```

Each optional format can be configured to be loaded statically (default) or dynamically.

Sources: [INSTALL:81-102](), [INSTALL:114-130]()

## Windows Installation

### Building with MinGW

The `mingwbuild` script automates building SoX for Windows using the MinGW cross-compiler:

1. Script handles configuration with appropriate options:
   ```bash
   $CONFIGURE \
     --with-libltdl \
     --enable-dl-lame --enable-dl-mad --enable-dl-amrnb --enable-dl-amrwb \
     LDFLAGS="-L/usr/local/lib" CPPFLAGS=-I/usr/local/include \
     SNDFILE_LIBS="${TMP_SNDFILE_LIBS}"
   ```

2. Compilation and packaging:
   ```bash
   make -s all txt $DOC_TARGETS
   ${STRIP} src/.libs/sox.exe
   ```

3. Creates a zip archive with:
   - sox.exe
   - Required DLLs
   - Documentation files
   - Optional Windows installer via nsiswrapper

Sources: [mingwbuild:73-144]()

### Building with Cygwin

The `cygbuild` script builds a static Windows version using Cygwin:

1. Configuration focuses on static linking:
   ```bash
   ./configure \
     --disable-shared \
     --with-libltdl \
     --enable-dl-lame --enable-dl-mad --enable-dl-amrnb --enable-dl-amrwb \
     CC=gcc CPP=cpp \
     CPPFLAGS=-I/usr/local/include \
     LDFLAGS="-L/usr/local/lib" \
     SNDFILE_LIBS="-lsndfile -lFLAC -lvorbisenc -lvorbisfile -lvorbis -logg"
   ```

2. Creates a Cygwin-based executable with minimal dependencies

Sources: [cygbuild:64-83]()

### Windows-Specific Considerations

- SoX helper applications (`soxi.exe`, `play.exe`, `rec.exe`) are copies of `sox.exe` that change behavior based on executable name
- Required DLLs must be in the same directory as `sox.exe` or in the system PATH
- MP3 support requires additional DLLs (lame-enc.dll, libmp3lame-0.dll, etc.)
- AMR support requires appropriate DLLs (libopencore-amrnb-0.dll, libopencore-amrwb-0.dll)

Sources: [README.win32:7-38](), [README.win32:85-101](), [README.win32:128-155]()

## macOS Installation

### Building on macOS

The `osxbuild` script automates building SoX for macOS:

1. Configuration with appropriate SDK paths:
   ```bash
   ./configure \
     --disable-shared \
     --with-libltdl \
     --enable-dl-lame --enable-dl-mad \
     --enable-dl-amrnb --enable-dl-amrwb \
     CPP=cpp \
     CPPFLAGS="-I/usr/local/10.9/include -I/usr/local/include" \
     CFLAGS="-isysroot ${MacOSXSDK}" \
     LDFLAGS="-L/usr/local/10.9/lib -isysroot ${MacOSXSDK}"
   ```

2. Creates a self-contained binary and a ZIP archive with symlinks for `soxi`, `play`, and `rec`

Sources: [osxbuild:54-75](), [osxbuild:89-123]()

### macOS-Specific Considerations

- Binary is built as a statically linked executable for maximum compatibility
- MP3 support requires additional libraries (libmp3lame.dylib, libmad.dylib)
- AMR support requires appropriate libraries (libopencore-amrnb.dylib, libopencore-amrwb.dylib)

Sources: [README.osx:7-13](), [README.osx:53-88](), [README.osx:89-111]()

## Optional Format Support

### Dynamic Format Loading

SoX supports dynamic loading of format handlers at runtime, which is especially useful for licensing and distribution reasons:

```
./configure --enable-[format]=dyn
```

This creates modules that SoX loads at runtime if available, allowing distribution of SoX without including potentially restricted format handlers.

Sources: [INSTALL:114-130]()

### MP3 Support

MP3 support in SoX requires external libraries that aren't included due to patent restrictions:

- For encoding: Lame MP3 encoder library
- For decoding: MAD MP3 decoder library

Implementation in code:
- Detection via dynamic loading in [src/mp3.c]()
- Loading libraries at runtime with `libltdl`

Sources: [README.win32:85-127](), [README.osx:53-88]()

### AMR-NB/AMR-WB Support

AMR support also requires external libraries:

- For AMR-NB: OpenCore AMR-NB library
- For AMR-WB: OpenCore AMR-WB or VisualOn AMR-WB libraries

Implementation in code:
- Dynamic library loading in [src/amr-nb.c:48-88]() and [src/amr-wb.c:48-113]()
- Format handlers defined in [src/amr.h:20-335]()

```c
// AMR-NB OpenCore library detection
#ifdef DL_OPENCORE_AMRNB
  #define AMR_FUNC  LSX_DLENTRY_DYNAMIC
#else
  #define AMR_FUNC  LSX_DLENTRY_STATIC
#endif
```

Sources: [src/amr-nb.c:18-23](), [src/amr-wb.c:18-23](), [README.win32:128-155](), [README.osx:89-111]()

### LADSPA Plugin Support

SoX supports LADSPA (Linux Audio Developer's Simple Plugin API) plugins:

- Plugin loading controlled by `LADSPA_PATH` environment variable
- Available on all platforms, though plugin availability varies

Sources: [README.win32:156-167](), [README.osx:118-129]()

## Testing Installation

To verify a successful installation:

1. Basic command test:
   ```bash
   sox --version
   ```

2. File conversion test:
   ```bash
   sox monkey.wav monkey.xxx
   ```

3. Playback test (if supported):
   ```bash
   ./play monkey.xxx
   # or
   ./sox monkey.xxx -d
   ```

Sources: [INSTALL:132-173]()

## Compatibility and Integration

The SoX installation system is designed to adapt to different environments while maintaining core functionality:

```mermaid
graph TD
    ConfigureAC["configure.ac"] -->|"autoconf"| ConfigureScript["configure script"]
    MakefileAM["Makefile.am"] -->|"automake"| MakefileIN["Makefile.in"]
    
    ConfigureScript -->|"processes"| MakefileIN
    ConfigureScript -->|"detects libraries"| FormatDetection["Format Detection"]
    
    FormatDetection --> EnabledFormats["Enabled Formats"]
    FormatDetection --> DisabledFormats["Disabled Formats"]
    
    EnabledFormats --> StaticFormats["Static Format Handlers<br>(linked into SoX)"]
    EnabledFormats --> DynamicFormats["Dynamic Format Handlers<br>(loaded at runtime)"]
    
    ConfigureScript --> PlatformSpecific["Platform-Specific Code"]
    
    PlatformSpecific --> POSIX_Code["POSIX Platform Code"]
    PlatformSpecific --> Windows_Code["Windows Platform Code"]
    PlatformSpecific --> MacOS_Code["macOS Platform Code"]
```

Sources: [INSTALL:4-8](), [INSTALL:114-130]()

## Troubleshooting

Common installation issues:

1. Missing libraries:
   - Ensure required libraries are installed
   - Check library paths with `CPATH` and `LIBRARY_PATH`

2. Runtime library loading errors:
   - For dynamic formats, ensure libraries are in correct paths
   - Windows: Place DLLs in same directory as sox.exe
   - macOS/Linux: Set appropriate library path variables

3. Format not recognized:
   - Check if format support was compiled in
   - For dynamic formats, verify libraries are available

Sources: [INSTALL:103-112](), [README.win32:85-127](), [README.osx:53-88]()

---

