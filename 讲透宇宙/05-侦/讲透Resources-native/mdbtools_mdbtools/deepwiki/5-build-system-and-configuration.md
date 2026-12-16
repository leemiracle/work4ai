<!-- source: DeepWiki mcp.deepwiki.com · repo mdbtools/mdbtools · page 5 Build System and Configuration · fetched 2026-11-16 -->

# Build System and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.gitignore](.gitignore)
- [Makefile.am](Makefile.am)
- [NEWS](NEWS)
- [configure.ac](configure.ac)
- [include/Makefile.am](include/Makefile.am)
- [include/mdbtools.h.in](include/mdbtools.h.in)
- [m4/ax_tls.m4](m4/ax_tls.m4)
- [test_script.sh](test_script.sh)
- [test_sql.sh](test_sql.sh)

</details>



This page covers the MdbTools build system architecture, configuration options, dependency management, and cross-platform support. The build system uses GNU Autotools (autoconf/automake) with extensive feature detection and conditional compilation.

For information about specific configuration options and their effects, see [Configuration Options](#5.1). For testing infrastructure and continuous integration setup, see [Testing and CI/CD](#5.2).

## Build System Overview

MdbTools uses a traditional autotools-based build system with sophisticated feature detection. The build process generates multiple libraries and executables based on available dependencies and configuration options.

```mermaid
graph TD
    subgraph "Input Files"
        CONFIGURE_AC["configure.ac<br/>Main Configuration"]
        MAKEFILE_AM["Makefile.am<br/>Build Rules"]
        MDBTOOLS_H_IN["mdbtools.h.in<br/>Header Template"]
        M4_MACROS["m4/ Directory<br/>Custom Macros"]
    end
    
    subgraph "Build Process"
        AUTORECONF["autoreconf -i -f<br/>Generate Build Scripts"]
        CONFIGURE["./configure<br/>Feature Detection"]
        MAKE["make<br/>Compilation"]
    end
    
    subgraph "Generated Files"
        CONFIGURE_SCRIPT["configure<br/>Generated Script"]
        MAKEFILES["Makefile<br/>Generated Rules"]
        MDBTOOLS_H["mdbtools.h<br/>Configured Header"]
        PKGCONFIG["*.pc Files<br/>pkg-config Data"]
    end
    
    subgraph "Output Libraries"
        LIBMDB["libmdb.so<br/>Core Library"]
        LIBMDBSQL["libmdbsql.so<br/>SQL Engine"]
        LIBMDBODBC["libmdbodbc.so<br/>ODBC Driver"]
    end
    
    subgraph "Output Utilities"
        MDB_EXPORT["mdb-export"]
        MDB_SCHEMA["mdb-schema"] 
        MDB_TABLES["mdb-tables"]
        MDB_SQL["mdb-sql"]
        OTHER_UTILS["Other mdb-* tools"]
    end
    
    CONFIGURE_AC --> AUTORECONF
    MAKEFILE_AM --> AUTORECONF
    M4_MACROS --> AUTORECONF
    
    AUTORECONF --> CONFIGURE_SCRIPT
    CONFIGURE_SCRIPT --> CONFIGURE
    CONFIGURE --> MAKEFILES
    CONFIGURE --> MDBTOOLS_H
    CONFIGURE --> PKGCONFIG
    
    MDBTOOLS_H_IN --> MDBTOOLS_H
    MAKEFILES --> MAKE
    
    MAKE --> LIBMDB
    MAKE --> LIBMDBSQL
    MAKE --> LIBMDBODBC
    MAKE --> MDB_EXPORT
    MAKE --> MDB_SCHEMA
    MAKE --> MDB_TABLES
    MAKE --> MDB_SQL
    MAKE --> OTHER_UTILS
```

Sources: [configure.ac:1-333](), [Makefile.am:1-13](), [include/mdbtools.h.in:1-683]()

## Feature Detection and Dependencies

The build system performs extensive feature detection to enable or disable components based on available dependencies. The configuration logic handles multiple optional features with graceful fallbacks.

```mermaid
graph TD
    subgraph "Core Dependencies"
        CC["C Compiler<br/>gcc/clang"]
        TLS_SUPPORT["Thread-Local Storage<br/>Required"]
        LIBTOOL["libtool<br/>Library Building"]
    end
    
    subgraph "SQL Engine Dependencies"
        FLEX["flex<br/>Lexical Analyzer"]
        BISON["bison ≥3.0<br/>Parser Generator"]
        SQL_CONDITIONAL{"SQL Engine<br/>Enabled?"}
    end
    
    subgraph "ODBC Dependencies"
        UNIXODBC["unixODBC<br/>--with-unixodbc"]
        IODBC["iODBC<br/>--with-iodbc"]
        ODBC_CONDITIONAL{"ODBC Driver<br/>Enabled?"}
    end
    
    subgraph "Optional Dependencies"
        GLIB["GLib ≥2.68<br/>--enable-glib"]
        ICONV["iconv<br/>--enable-iconv"]
        READLINE["GNU Readline<br/>Interactive Input"]
        GAWK["GNU awk<br/>Man Page Generation"]
    end
    
    subgraph "Fallback Implementations"
        FAKEGLIB["mdbfakeglib<br/>GLib Replacement"]
        LOCALE_FUNCS["wcstombs_l<br/>Character Conversion"]
    end
    
    FLEX --> SQL_CONDITIONAL
    BISON --> SQL_CONDITIONAL
    SQL_CONDITIONAL -->|"No"| ODBC_CONDITIONAL
    SQL_CONDITIONAL -->|"Yes"| ODBC_CONDITIONAL
    
    UNIXODBC --> ODBC_CONDITIONAL
    IODBC --> ODBC_CONDITIONAL
    
    GLIB -->|"Not Found"| FAKEGLIB
    ICONV -->|"Disabled"| LOCALE_FUNCS
```

Sources: [configure.ac:55-83](), [configure.ac:147-209](), [configure.ac:222-237](), [configure.ac:92-107]()

## Major Configuration Options

The build system supports numerous configuration options that control feature availability and library dependencies:

| Option | Purpose | Default | Dependencies |
|--------|---------|---------|--------------|
| `--enable-sql` / `--disable-sql` | SQL query engine | Enabled if flex+bison available | flex, bison ≥3.0 |
| `--with-unixodbc=PATH` | Build ODBC driver with unixODBC | Disabled | unixODBC, SQL engine |
| `--with-iodbc=PATH` | Build ODBC driver with iODBC | Disabled | iODBC, SQL engine |
| `--enable-glib` / `--disable-glib` | Use GLib data structures | Enabled if available | GLib ≥2.68 |
| `--enable-iconv` / `--disable-iconv` | Character encoding conversion | Enabled | iconv library |
| `--enable-fuzz-testing` | Fuzzing test targets | Disabled | Clang ≥6 with -fsanitize=fuzzer |
| `--enable-man` / `--disable-man` | Generate man pages | Enabled | GNU awk |
| `--with-bash-completion-dir` | Bash completion scripts | Enabled | bash-completion package |
| `--enable-as-needed` / `--disable-as-needed` | Link-time optimization | Enabled | GNU ld |

Sources: [configure.ac:55-83](), [configure.ac:147-209](), [configure.ac:222-237](), [configure.ac:92-107](), [configure.ac:109-123](), [configure.ac:261-269](), [configure.ac:275-290](), [configure.ac:130-145]()

## Generated Libraries and Components

The build system produces different sets of libraries and executables based on configuration. The conditional compilation is handled through automake conditionals.

```mermaid
graph LR
    subgraph "Always Built"
        LIBMDB_CORE["libmdb.so<br/>Core MDB Access<br/>mdb_open, mdb_read_catalog"]
        UTILITIES_BASIC["Basic Utilities<br/>mdb-export, mdb-tables<br/>mdb-schema, mdb-ver"]
    end
    
    subgraph "SQL Conditional"
        SQL_CONDITION{"SQL=true"}
        LIBMDBSQL["libmdbsql.so<br/>SQL Engine<br/>Generated from lexer.l/parser.y"]
        MDB_SQL_TOOL["mdb-sql<br/>Interactive SQL Shell"]
        LEXER_C["lexer.c<br/>Generated by flex"]
        PARSER_C["parser.c/parser.h<br/>Generated by bison"]
    end
    
    subgraph "ODBC Conditional"
        ODBC_CONDITION{"HAVE_ODBC=true"}
        LIBMDBODBC["libmdbodbc.so<br/>ASCII ODBC Driver"]
        LIBMDBODBCW["libmdbodbcW.so<br/>Unicode ODBC Driver"]
        ODBC_UNITTEST["unittest<br/>ODBC Test Program"]
    end
    
    subgraph "GLib Conditional"
        GLIB_CONDITION{"FAKE_GLIB=false"}
        GLIB_LINK["Link with GLib"]
        FAKE_GLIB_INCLUDE["Include mdbfakeglib.h"]
    end
    
    SQL_CONDITION -->|"Yes"| LIBMDBSQL
    SQL_CONDITION -->|"Yes"| MDB_SQL_TOOL
    SQL_CONDITION -->|"Yes"| LEXER_C
    SQL_CONDITION -->|"Yes"| PARSER_C
    
    ODBC_CONDITION -->|"Yes"| LIBMDBODBC
    ODBC_CONDITION -->|"Yes"| LIBMDBODBCW
    ODBC_CONDITION -->|"Yes"| ODBC_UNITTEST
    
    GLIB_CONDITION -->|"No"| FAKE_GLIB_INCLUDE
    GLIB_CONDITION -->|"Yes"| GLIB_LINK
```

Sources: [configure.ac:77-83](), [configure.ac:195-209](), [configure.ac:237](), [.gitignore:32-58]()

## Header Generation and API Configuration

The build system generates a platform-specific `mdbtools.h` header at configure time, replacing the template variables with detected feature availability:

```mermaid
graph TD
    subgraph "Template Processing"
        TEMPLATE["mdbtools.h.in<br/>Template Header"]
        SUBSTITUTIONS["Configure Substitutions<br/>@HAVE_ICONV_H@<br/>@HAVE_XLOCALE_H@<br/>@GLIB_INCLUDE_HEADER@<br/>@LOCALE_T@"]
        GENERATED["mdbtools.h<br/>Generated Header"]
    end
    
    subgraph "Feature Macros"
        ICONV_MACRO["MDBTOOLS_H_HAVE_ICONV_H<br/>0 or 1"]
        XLOCALE_MACRO["MDBTOOLS_H_HAVE_XLOCALE_H<br/>0 or 1"] 
        GLIB_HEADER["Include glib.h or<br/>mdbfakeglib.h"]
        LOCALE_TYPE["mdb_locale_t typedef<br/>locale_t or _locale_t"]
    end
    
    subgraph "Conditional Includes"
        ICONV_INCLUDE["#if MDBTOOLS_H_HAVE_ICONV_H<br/>#include <iconv.h><br/>#endif"]
        XLOCALE_INCLUDE["#if MDBTOOLS_H_HAVE_XLOCALE_H<br/>#include <xlocale.h><br/>#endif"]
    end
    
    TEMPLATE --> SUBSTITUTIONS
    SUBSTITUTIONS --> GENERATED
    GENERATED --> ICONV_MACRO
    GENERATED --> XLOCALE_MACRO
    GENERATED --> GLIB_HEADER
    GENERATED --> LOCALE_TYPE
    GENERATED --> ICONV_INCLUDE
    GENERATED --> XLOCALE_INCLUDE
```

Sources: [include/mdbtools.h.in:21-23](), [include/mdbtools.h.in:34-42](), [include/mdbtools.h.in:78](), [configure.ac:240-252]()

## Cross-Platform Build Support

The build system handles platform-specific differences through feature detection and conditional compilation:

| Platform | Special Handling | File References |
|----------|------------------|-----------------|
| Windows/MinGW | `-no-undefined` linker flag, `_spawnv` definition | [configure.ac:89]() |
| macOS | Homebrew paths for bison, gettext m4 macros | [.github/workflows/build.yml:65-70]() |
| Linux | Standard unixODBC paths, GNU-specific features | [.github/workflows/build.yml:26]() |
| Big-endian | Runtime byte order detection in MDB format constants | [NEWS:67]() |

The CI/CD system tests multiple configurations across platforms:

```mermaid
graph TD
    subgraph "GitHub Actions Matrix"
        LINUX_MATRIX["Linux (Ubuntu)<br/>gcc, clang, gcc-11, gcc-12<br/>×2 iconv options<br/>×2 glib options"]
        MACOS_UNIXODBC["macOS + unixODBC<br/>clang, gcc<br/>×2 iconv/glib options"]
        MACOS_IODBC["macOS + iODBC<br/>clang, gcc<br/>×2 glib options"]
        WINDOWS_MSYS2["Windows (MSYS2)<br/>gcc<br/>×2 iconv/glib options"]
    end
    
    subgraph "Test Execution"
        CLI_TESTS["CLI Tools Test<br/>test_script.sh"]
        SQL_TESTS["SQL Engine Test<br/>test_sql.sh"]
        ODBC_TESTS["ODBC Driver Test<br/>unittest"]
        PKG_CONFIG_TESTS["pkg-config Tests<br/>libmdb, libmdbsql"]
    end
    
    LINUX_MATRIX --> CLI_TESTS
    LINUX_MATRIX --> SQL_TESTS  
    LINUX_MATRIX --> ODBC_TESTS
    LINUX_MATRIX --> PKG_CONFIG_TESTS
    
    MACOS_UNIXODBC --> CLI_TESTS
    MACOS_UNIXODBC --> SQL_TESTS
    MACOS_UNIXODBC --> ODBC_TESTS
    
    MACOS_IODBC --> ODBC_TESTS
    
    WINDOWS_MSYS2 --> CLI_TESTS
    WINDOWS_MSYS2 --> SQL_TESTS
```

Sources: [.github/workflows/build.yml:8-156](), [test_script.sh:1-132](), [test_sql.sh:1-6]()

## pkg-config Integration

The build system generates pkg-config files for library discovery and linking:

| File | Library | Generated When | Key Variables |
|------|---------|----------------|---------------|
| `libmdb.pc` | Core library | Always | Includes GLib flags if enabled |
| `libmdbsql.pc` | SQL engine | SQL feature enabled | Depends on libmdb |

The pkg-config files include appropriate `--cflags` and `--libs` information, with conditional GLib support flags automatically included when the library was built with GLib support.

Sources: [Makefile.am:8-12](), [NEWS:31-33](), [NEWS:142]()

---

