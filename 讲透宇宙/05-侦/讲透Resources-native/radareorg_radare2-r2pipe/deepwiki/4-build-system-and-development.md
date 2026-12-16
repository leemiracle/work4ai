<!-- source: DeepWiki mcp.deepwiki.com · repo radareorg/radare2-r2pipe · page 4 Build System and Development · fetched 2026-11-16 -->

# Build System and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile.acr](Makefile.acr)
- [autogen.sh](autogen.sh)
- [configure](configure)
- [configure.acr](configure.acr)

</details>



This document covers the build system architecture, configuration process, and development workflows for the radare2-r2pipe multi-language binding repository. The build system is based on ACR (Auto Configuration Replacement) and provides cross-platform compilation support for all language implementations.

For information about testing infrastructure and continuous integration, see [Testing and Quality Assurance](#6). For language-specific build configurations, see [Language Implementations](#3).

## ACR Build System Overview

The radare2-r2pipe repository uses ACR (Auto Configuration Replacement) v2.1.4 as its primary build system. ACR is a lightweight alternative to GNU autotools that generates configuration scripts and makefiles from template files.

### Build System Architecture

```mermaid
graph TD
    subgraph "ACR Template System"
        CONFIGURE_ACR["configure.acr<br/>Main Configuration Template"]
        MAKEFILE_ACR["Makefile.acr<br/>Build Template"]
        AUTOGEN["autogen.sh<br/>Generation Script"]
    end
    
    subgraph "Generated Build Files"
        CONFIGURE_SCRIPT["configure<br/>Generated Configuration Script"]
        MAKEFILE["Makefile<br/>Generated Build File"]
    end
    
    subgraph "ACR Core Functions"
        GUESS_OS["guess_os()<br/>Platform Detection"]
        SPLIT_HOST["split_host()<br/>Target Parsing"]
        PARSE_OPTIONS["parse_options()<br/>Argument Processing"]
        CREATE_ENVIRON["create_environ()<br/>Environment Setup"]
    end
    
    subgraph "Configuration Variables"
        PREFIX_VAR["PREFIX<br/>/usr/local"]
        VPATH_VAR["VPATH<br/>Source Directory"]
        BUILD_HOST_TARGET["BUILD, HOST, TARGET<br/>Platform Triplets"]
        ENVWORDS["ENVWORDS<br/>Substitution Variables"]
    end
    
    AUTOGEN --> CONFIGURE_ACR
    CONFIGURE_ACR --> CONFIGURE_SCRIPT
    MAKEFILE_ACR --> MAKEFILE
    
    CONFIGURE_SCRIPT --> GUESS_OS
    CONFIGURE_SCRIPT --> SPLIT_HOST
    CONFIGURE_SCRIPT --> PARSE_OPTIONS
    CONFIGURE_SCRIPT --> CREATE_ENVIRON
    
    CREATE_ENVIRON --> PREFIX_VAR
    CREATE_ENVIRON --> VPATH_VAR
    CREATE_ENVIRON --> BUILD_HOST_TARGET
    CREATE_ENVIRON --> ENVWORDS
```

Sources: [configure.acr:1-7](), [autogen.sh:1-28](), [configure:63-75](), [configure:88-116](), [configure:194-274]()

### Project Configuration

The build system defines core project metadata and build parameters through ACR templates:

| Configuration Item | Value | Source Location |
|-------------------|--------|-----------------|
| Package Name | `radare2-r2pipe` | [configure.acr:1]() |
| Version | `5.9.0` | [configure.acr:2]() |
| Contact | `pancake <pancake@nopcode.org>` | [configure.acr:3]() |
| Subdirectories | `./Makefile` | [configure.acr:5]() |
| Report Variables | `PREFIX` | [configure.acr:7]() |

Sources: [configure.acr:1-7](), [configure:115]()

## Configuration Process

### Platform Detection and Cross-compilation

The build system supports comprehensive platform detection and cross-compilation through the `guess_os()` function and host/target parsing:

```mermaid
graph TB
    subgraph "Platform Detection Flow"
        START["./configure"]
        DETECT_OS["guess_os()<br/>uname -m, uname -s"]
        WSL_CHECK["WSL Detection<br/>grep Microsoft/WSL"]
        GNU_CHECK["GNU Tools Check<br/>uname --help"]
        CPU_NORM["CPU Normalization<br/>ppc → powerpc"]
    end
    
    subgraph "Host Configuration"
        BUILD_SET["BUILD = guess_os()"]
        HOST_SET["HOST = BUILD (default)"]
        TARGET_SET["TARGET = HOST (default)"]
        CROSSBUILD_FLAG["CROSSBUILD = 0|1"]
    end
    
    subgraph "Directory Structure"
        PREFIX_DEFAULT["PREFIX = /usr/local"]
        BINDIR_VAR["BINDIR = PREFIX/bin"]
        LIBDIR_VAR["LIBDIR = PREFIX/lib"]
        DATADIR_VAR["DATADIR = PREFIX/share"]
        DOCDIR_VAR["DOCDIR = PREFIX/share/doc/radare2-r2pipe"]
    end
    
    START --> DETECT_OS
    DETECT_OS --> WSL_CHECK
    WSL_CHECK --> GNU_CHECK
    GNU_CHECK --> CPU_NORM
    
    CPU_NORM --> BUILD_SET
    BUILD_SET --> HOST_SET
    HOST_SET --> TARGET_SET
    TARGET_SET --> CROSSBUILD_FLAG
    
    CROSSBUILD_FLAG --> PREFIX_DEFAULT
    PREFIX_DEFAULT --> BINDIR_VAR
    PREFIX_DEFAULT --> LIBDIR_VAR
    PREFIX_DEFAULT --> DATADIR_VAR
    PREFIX_DEFAULT --> DOCDIR_VAR
```

Sources: [configure:63-75](), [configure:81-83](), [configure:88-116](), [configure:225-231]()

### Configuration Options

The build system accepts standard GNU autotools-compatible configuration options:

| Option Category | Examples | Function |
|----------------|----------|----------|
| Installation Paths | `--prefix`, `--bindir`, `--libdir` | [parse_options:232-269]() |
| Cross-compilation | `--build`, `--host`, `--target` | [parse_options:225-231]() |
| Help and Version | `--help`, `--version`, `--quiet` | [parse_options:206-214]() |
| System Configuration | `--sysconfdir`, `--localstatedir` | [parse_options:248-257]() |

Sources: [configure:118-165](), [configure:194-274]()

## Template Processing and File Generation

### ACR Template Substitution

The configuration process uses sophisticated template substitution to generate final build files:

```mermaid
graph LR
    subgraph "Template Variables"
        ENVWORDS_LIST["ENVWORDS<br/>288 substitution variables"]
        VAR_VALUES["Variable Values<br/>PREFIX, VPATH, VERSION, etc."]
    end
    
    subgraph "Substitution Engine"
        SED_FLAGS["SEDFLAGS<br/>sed expressions"]
        TEMPLATE_LOOP["Template Processing Loop<br/>for A in ENVWORDS"]
        VAR_ESCAPE["Variable Escaping<br/>comma → \\\,"]
    end
    
    subgraph "File Generation"
        ACR_FILES["*.acr Template Files"]
        TMP_FILES["*.tmp Intermediate Files"]
        FINAL_FILES["Final Build Files"]
    end
    
    subgraph "Conditional Processing"
        MARK_CHECK["##VAR## Markers"]
        AWK_FILTER["AWK Conditional Filter"]
        ZERO_VALUE_HIDE["Hide FALSE (0) Values"]
    end
    
    ENVWORDS_LIST --> TEMPLATE_LOOP
    VAR_VALUES --> VAR_ESCAPE
    VAR_ESCAPE --> SED_FLAGS
    
    ACR_FILES --> TMP_FILES
    SED_FLAGS --> TMP_FILES
    
    TMP_FILES --> MARK_CHECK
    MARK_CHECK --> AWK_FILTER
    AWK_FILTER --> ZERO_VALUE_HIDE
    ZERO_VALUE_HIDE --> FINAL_FILES
```

Sources: [configure:288-289](), [configure:303-314](), [configure:315-344](), [configure:332-341]()

### Build Generation Script

The `autogen.sh` script automates the build system generation process:

```mermaid
graph TD
    subgraph "autogen.sh Workflow"
        START_AUTO["./autogen.sh"]
        CHECK_R2PM["r2pm -h check"]
        INSTALL_ACR["r2pm -i acr"]
        RUN_ACR_R2PM["r2pm -r acr -p"]
        RUN_ACR_DIRECT["acr -p"]
        RUN_CONFIGURE["./configure $*"]
    end
    
    subgraph "ACR Installation Methods"
        R2PM_METHOD["r2pm Package Manager<br/>Preferred Method"]
        DIRECT_METHOD["Direct acr Command<br/>Fallback Method"]
    end
    
    subgraph "Generated Files"
        CONFIGURE_OUT["configure script"]
        MAKEFILE_OUT["Makefile"]
    end
    
    START_AUTO --> CHECK_R2PM
    CHECK_R2PM -->|Success| INSTALL_ACR
    CHECK_R2PM -->|Failure| RUN_ACR_DIRECT
    
    INSTALL_ACR --> RUN_ACR_R2PM
    RUN_ACR_R2PM --> RUN_CONFIGURE
    RUN_ACR_DIRECT --> RUN_CONFIGURE
    
    RUN_ACR_R2PM --> CONFIGURE_OUT
    RUN_ACR_R2PM --> MAKEFILE_OUT
    RUN_ACR_DIRECT --> CONFIGURE_OUT
    RUN_ACR_DIRECT --> MAKEFILE_OUT
    
    R2PM_METHOD --> RUN_ACR_R2PM
    DIRECT_METHOD --> RUN_ACR_DIRECT
```

Sources: [autogen.sh:9-27](), [autogen.sh:1-8]()

## Development Workflow and Distribution

### Multi-language Build Coordination

The top-level Makefile coordinates builds across all language implementations:

```mermaid
graph TB
    subgraph "Build Targets"
        ALL_TARGET["all:<br/>Nothing to do"]
        CLEAN_TARGET["clean:<br/>Language-specific cleanup"]
        DIST_TARGET["dist:<br/>Distribution creation"]
        SYNC_TARGET["sync:<br/>Remote repository sync"]
    end
    
    subgraph "Remote Repositories"
        REMOTE_LIST["REMOTE = ocaml go rust erlang"]
        ORIGIN_FILE["ORIGIN file<br/>Repository source"]
        REMOTE_CLONE["git clone operations"]
    end
    
    subgraph "Distribution Process"
        DISTDIR["DISTDIR = radare2-r2pipe-$(VERSION)"]
        GIT_CLONE["git clone . $(DISTDIR)"]
        RSYNC_MAKE["$(MAKE) -C $(DISTDIR) rsync"]
        TAR_CREATE["tar czvf $(DISTDIR).tar.gz"]
    end
    
    subgraph "Cleanup Operations"
        MAKE_CLEAN["for a in */Makefile; do $(MAKE) -C $$a"]
        NODE_MODULES_CLEAN["rm -rf */node_modules"]
    end
    
    ALL_TARGET --> CLEAN_TARGET
    CLEAN_TARGET --> MAKE_CLEAN
    CLEAN_TARGET --> NODE_MODULES_CLEAN
    
    DIST_TARGET --> DISTDIR
    DISTDIR --> GIT_CLONE
    GIT_CLONE --> RSYNC_MAKE
    RSYNC_MAKE --> TAR_CREATE
    
    SYNC_TARGET --> REMOTE_LIST
    REMOTE_LIST --> ORIGIN_FILE
    ORIGIN_FILE --> REMOTE_CLONE
```

Sources: [Makefile.acr:3-4](), [Makefile.acr:7-12](), [Makefile.acr:14-19](), [Makefile.acr:21-30]()

### Cross-platform Installation Support

The build system provides comprehensive installation directory configuration:

| Directory Variable | Default Value | Configuration Flag |
|-------------------|---------------|-------------------|
| `PREFIX` | `/usr/local` | `--prefix` |
| `BINDIR` | `${SPREFIX}/bin` | `--bindir` |
| `LIBDIR` | `${SPREFIX}/lib` | `--libdir` |
| `INCLUDEDIR` | `${SPREFIX}/include` | `--includedir` |
| `DATADIR` | `${SPREFIX}/share` | `--datadir` |
| `DOCDIR` | `${DATADIR}/doc/radare2-r2pipe` | `--docdir` |
| `MANDIR` | `${DATADIR}/man` | `--mandir` |
| `SYSCONFDIR` | `${SPREFIX}/etc` | `--sysconfdir` |

Sources: [configure:89-103](), [configure:136-155]()

The build system automatically detects installation tools and sets appropriate variables for cross-platform compatibility:

- `INSTALL`: Prefers `ginstall` over `install` when available [configure:104-107]()
- `INSTALL_PROGRAM`, `INSTALL_DATA`, `INSTALL_LIB`: Platform-specific installation modes [configure:108-114]()
- Library path handling: Uses `-Wl,-install_name,` on Darwin, `-Wl,-R` elsewhere [configure:199-203]()

Sources: [configure:104-114](), [configure:199-203]()

---

