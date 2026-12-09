<!-- source: DeepWiki mcp.deepwiki.com · repo chirlu/sox · page 6 Build System · fetched 2026-12-09 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AUTHORS](AUTHORS)
- [Makefile.am](Makefile.am)
- [configure.ac](configure.ac)
- [src/Makefile.am](src/Makefile.am)
- [src/effects.h](src/effects.h)

</details>



## Overview

The SoX (Sound eXchange) build system manages the compilation, linking, and installation of the SoX command-line utility, the libSoX library, and related components. This document describes the structure and functionality of the build system, including configuration options, dependency management, and the build process.

For information about installing SoX, see [Installation & Platform Support](#7).

Sources: [configure.ac:1-6](), [Makefile.am:1-5]()

## Build System Architecture

SoX uses the GNU Autotools suite (Autoconf, Automake, and Libtool) for its build system. This provides a standard and portable way to configure, build, and install the software across different platforms.

```mermaid
flowchart TD
    subgraph "Input Files"
        ConfigureAC["configure.ac"]
        MakefileAM["Makefile.am"]
        SrcMakefileAM["src/Makefile.am"]
        OptionalFmtsIn["optional-fmts.in"]
    end

    subgraph "Build Tools"
        Autoconf["autoconf"]
        Automake["automake"]
        Libtool["libtool"]
        PKGConfig["pkg-config"]
    end

    subgraph "Generated Files"
        Configure["configure script"]
        MakefileIn["Makefile.in"]
        SrcMakefileIn["src/Makefile.in"]
        Makefile["Makefile"]
        SrcMakefile["src/Makefile"]
    end

    ConfigureAC --> Autoconf
    MakefileAM --> Automake
    SrcMakefileAM --> Automake
    
    Autoconf --> Configure
    Automake --> MakefileIn
    Automake --> SrcMakefileIn
    
    Configure --> Makefile
    Configure --> SrcMakefile
    MakefileIn --> Makefile
    SrcMakefileIn --> SrcMakefile
    
    OptionalFmtsIn --> SrcMakefile
```

Sources: [configure.ac:1-20](), [Makefile.am:1-4](), [src/Makefile.am:1-2]()

### Key Files

The build system consists of several key files:

| File | Purpose |
|------|---------|
| `configure.ac` | Principal input file for Autoconf that defines the package information, dependencies, and configuration options |
| `Makefile.am` | Top-level Automake input file that defines build rules for documentation and installation |
| `src/Makefile.am` | Specific Automake input file for building the SoX application and libsox library |
| `optional-fmts.am` | Generated file for handling optional audio format plugins |
| `m4/*.m4` | Custom Autoconf macros used for configuration checks |

Sources: [configure.ac:12-14](), [Makefile.am:3-6](), [src/Makefile.am:123]()

## Configuration System

The configuration system detects system capabilities, available libraries, and sets up the build environment accordingly.

```mermaid
flowchart LR
    Configure["./configure"]

    subgraph "Platform Detection"
        LibraryChecks["Library Checks"]
        HeaderChecks["Header Checks"]
        CompilerChecks["Compiler Checks"]
        FeatureFlags["Feature Flags"]
    end

    subgraph "Output"
        Makefiles["Makefiles"]
        ConfigHeader["src/soxconfig.h"]
    end

    Configure --> LibraryChecks
    Configure --> HeaderChecks
    Configure --> CompilerChecks
    Configure --> FeatureFlags
    
    LibraryChecks --> Makefiles
    HeaderChecks --> ConfigHeader
    CompilerChecks --> Makefiles
    FeatureFlags --> ConfigHeader
    FeatureFlags --> Makefiles
```

Sources: [configure.ac:26-62]()

### Configuration Options

SoX's configure script provides numerous options to customize the build:

| Option | Purpose |
|--------|---------|
| `--with-distro=name` | Specify the distribution name |
| `--enable-openmp` | Enable/disable OpenMP support for parallel processing |
| `--with-ladspa` | Enable/disable LADSPA plugin support |
| `--enable-formats` | Configure handling of optional audio formats (static/dynamic) |
| `--enable-symlinks` | Control creation of symlinks (soxi, play, rec) |

Additional configuration options are available for each optional format or feature.

Sources: [configure.ac:21-24](), [configure.ac:59-62](), [configure.ac:72-79](), [configure.ac:91-92](), [configure.ac:142-148]()

### Library Dependencies

The configure script checks for required and optional libraries:

```mermaid
flowchart TD
    subgraph "Core Dependencies"
        Libm["Math Library (libm)"]
        Libltdl["libltdl (for plugin loading)"]
    end

    subgraph "Optional Libraries"
        Libmagic["libmagic (file type detection)"]
        Libz["zlib (compression)"]
        Libpng["libpng (spectrogram effect)"]
        Libid3tag["libid3tag (ID3 tag handling)"]
        Libgsm["libgsm (GSM format)"]
    end

    subgraph "Optional Format Libraries"
        AmrLibs["AMR libraries"]
        FlacLib["FLAC library"]
        Mp3Libs["MP3 libraries (MAD, LAME, TWOLAME)"]
        VorbisLibs["Ogg Vorbis libraries"]
        OpusLib["Opus library"]
        SndfileLib["libsndfile"]
        WavpackLib["WavPack library"]
    end

    subgraph "Audio Device Libraries"
        AlsaLib["ALSA library"]
        AoLib["libao"]
        CoreAudio["CoreAudio framework"]
        PulseLib["PulseAudio library"]
        SndioLib["sndio library"]
    end
```

Sources: [configure.ac:50-52](), [configure.ac:71](), [configure.ac:83-87](), [configure.ac:94-134]()

## Build Targets

The build system produces several key outputs:

### Primary Targets

| Target | Description |
|--------|-------------|
| `sox` | The main SoX command-line application |
| `libsox.la` | The core SoX library |
| Format plugins | Dynamically loadable format handlers (when built with `--enable-formats=dyn`) |

Sources: [src/Makefile.am:24-26](), [src/Makefile.am:121]()

### Auxiliary Targets

| Target | Description |
|--------|-------------|
| `soxi` | Symlink to sox for displaying file information |
| `play` | Symlink to sox for playing audio files |
| `rec` | Symlink to sox for recording audio |
| Example programs | Example programs demonstrating libsox usage |

Sources: [src/Makefile.am:25](), [src/Makefile.am:145-148]()

## Format Handlers and Effects Integration

### Format Handler Configuration

Format handlers in SoX can be built in three ways:

1. **Built-in**: Format handlers compiled directly into libsox
2. **Static**: Optional formats statically linked into libsox (using `--enable-formats=yes`)
3. **Dynamic**: Optional formats built as dynamically loadable plugins (using `--enable-formats=dyn`)

```mermaid
flowchart TD
    subgraph "Format Handlers"
        CoreFormats["Core Formats"]
        OptionalStatic["Optional Formats (Static)"]
        OptionalDynamic["Optional Formats (Dynamic)"]
    end

    subgraph "Compile-Time Decisions"
        BuildConfig["Configure Options"]
        LibraryAvailability["Available Libraries"]
    end

    subgraph "Build Products"
        LibSoX["libsox.la"]
        PluginModules["Format Plugin Modules (.la)"]
    end

    BuildConfig --> CoreFormats
    BuildConfig --> OptionalStatic
    BuildConfig --> OptionalDynamic
    
    LibraryAvailability --> OptionalStatic
    LibraryAvailability --> OptionalDynamic
    
    CoreFormats --> LibSoX
    OptionalStatic --> LibSoX
    OptionalDynamic --> PluginModules
```

Sources: [configure.ac:91-92](), [src/Makefile.am:109-123]()

### Effects System Integration

Effects are conditionally compiled based on available libraries:

```mermaid
classDiagram
    class sox_effect_handler_t {
        +name: char*
        +getopts()
        +start()
        +flow()
        +drain()
        +stop()
    }

    class LibsoxEffects {
        +Standard effects
    }

    class ConditionalEffects {
        +PNG-dependent effects
        +LADSPA effects
    }

    sox_effect_handler_t <|-- LibsoxEffects
    sox_effect_handler_t <|-- ConditionalEffects

    class BuildSystem {
        +Check for PNG
        +Check for LADSPA
        +Compile conditional code
    }

    BuildSystem --> ConditionalEffects : enables
```

Sources: [src/effects.h:1-91](), [src/Makefile.am:56-72]()

## Build Process

### Build Steps

The typical build process follows these steps:

1. Generate the configuration script:
   ```
   autoreconf -i
   ```

2. Configure the build:
   ```
   ./configure [options]
   ```

3. Build the software:
   ```
   make
   ```

4. Install:
   ```
   make install
   ```

Sources: [configure.ac:152-164](), [Makefile.am:139-144]()

### Configuration Reports

At the end of the configuration process, the system provides a summary report of the enabled features and formats:

```mermaid
flowchart LR
    Configure["./configure"]
    Report["Configuration Report"]
    
    Configure --> Report
    
    subgraph "Report Sections"
        BuildOptions["Build options"]
        Libraries["Optional libraries"]
        Formats["Optional formats"]
        Devices["Audio devices"]
        OtherOptions["Other options"]
    end
    
    Report --> BuildOptions
    Report --> Libraries
    Report --> Formats
    Report --> Devices
    Report --> OtherOptions
```

Sources: [configure.ac:156-161]()

## Installation

The build system installs the following components:

| Component | Destination |
|-----------|-------------|
| `sox` executable | `$(bindir)` (usually `/usr/local/bin` or `/usr/bin`) |
| `soxi`, `play`, `rec` symlinks | `$(bindir)` |
| `libsox.so` | `$(libdir)` (usually `/usr/local/lib` or `/usr/lib`) |
| Format plugins | `$(pkglibdir)` (usually `/usr/local/lib/sox` or `/usr/lib/sox`) |
| Man pages | `$(mandir)` |
| Header files | `$(includedir)` |

Sources: [src/Makefile.am:150-154](), [Makefile.am:115-123]()

## Extending the Build System

To add new format handlers or effects to SoX:

1. For a new format handler:
   - Add the source files to `src/Makefile.am`
   - Add library detection to `configure.ac` using `SOX_WITH_LIB` or `SOX_FMT_PKG` macros
   - Use the `SOX_FMT_REQ` macro to declare dependencies

2. For a new effect:
   - Add the source files to the effects section in `src/Makefile.am`
   - Add the effect to `src/effects.h`
   - Add any library dependencies to `configure.ac`

Sources: [configure.ac:83-134](), [src/Makefile.am:56-72](), [src/effects.h:16-90]()

## Platform-Specific Features

The build system includes special handling for different platforms:

| Platform | Special Handling |
|----------|-----------------|
| Windows | Uses MinGW for cross-compilation, handles Windows-specific libraries and glob implementation |
| macOS | Handles CoreAudio framework linking |
| Linux/Unix | Configures platform-specific audio devices (ALSA, PulseAudio, OSS) |

For platform-specific installation details, see [Installation & Platform Support](#7).

Sources: [configure.ac:64-69](), [configure.ac:129-139](), [src/Makefile.am:29-32]()

---

