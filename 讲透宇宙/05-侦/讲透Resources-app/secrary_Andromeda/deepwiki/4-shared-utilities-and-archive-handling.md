<!-- source: DeepWiki mcp.deepwiki.com · repo secrary/Andromeda · page 4 Shared Utilities and Archive Handling · fetched 2026-11-16 -->

# Shared Utilities and Archive Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Andromeda/utils.hpp](Andromeda/utils.hpp)

</details>



The `Andromeda/utils.hpp` [Andromeda/utils.hpp:1-211]() header provides foundational infrastructure used across the entire application. It bridges low-level system interactions—such as binary file I/O and archive extraction—with higher-level string processing and terminal control helpers. 

The utility layer is split conceptually into two main categories:
1. **File and String Utilities**: General-purpose helpers for reading/writing files on disk, tokenizing and stripping strings, performing case-insensitive matching, and clearing the terminal screen.
2. **Archive Handling**: ZIP extraction routines built around the vendored `miniz` library [Andromeda/utils.hpp:13]() to unpack APKs, manage the `_unpacked` directory lifecycle, and filter specific paths like `META-INF`.

For detailed technical breakdowns, see the child pages:
- [File and String Utilities](#4.1)
- [APK Unzipping with miniz](#4.2)

### Utility Infrastructure Architecture

```mermaid
graph TD
    subgraph "Andromeda Subsystems"
        A["AndromedaCore"] --> B["utils::read_file"]
        A --> C["utils::write_file"]
        D["ReplCLI"] --> E["utils::clrscr"]
        F["ApkFacade"] --> G["utils::unzip_file"]
    end

    subgraph "utils namespace [Andromeda/utils.hpp:18-211]"
        B --> H["fopen / fread [Andromeda/utils.hpp:28-46]"]
        C --> I["fwrite [Andromeda/utils.hpp:48-61]"]
        E --> J["printf ANSI [Andromeda/utils.hpp:207-210]"]
        G --> K["miniz mz_zip_reader [Andromeda/utils.hpp:110-173]"]
    end
```
*Sources: [Andromeda/utils.hpp:18-211]*

---

## 4.1 File and String Utilities

The file and string utility set provides robust mechanisms for binary stream handling and string tokenization. Functions like `utils::read_file` [Andromeda/utils.hpp:28-46]() and `utils::read_file_content` [Andromeda/utils.hpp:197-205]() load entire files into memory buffers or strings, while `utils::write_file` [Andromeda/utils.hpp:48-61]() handles safe binary output. 

String operations include whitespace stripping (`utils::strip` [Andromeda/utils.hpp:186-195]()), delimiter-based splitting (`utils::split` [Andromeda/utils.hpp:63-75]()), prefix/suffix checks (`utils::starts_with` / `utils::ends_with` [Andromeda/utils.hpp:77-102]()), and case-insensitive searching (`utils::find_case_insensitive` [Andromeda/utils.hpp:177-184]()). Terminal utilities provide screen refreshing via ANSI escape sequences (`utils::clrscr` [Andromeda/utils.hpp:207-210]()).

For deep-dive documentation, examples, and edge-case behavior, see [File and String Utilities](#4.1).

*Sources: [Andromeda/utils.hpp:20-102], [Andromeda/utils.hpp:177-210]*

---

## 4.2 APK Unzipping with miniz

Archive management centers around `utils::unzip_file` [Andromeda/utils.hpp:105-175](), which initializes a `mz_zip_archive` structure [Andromeda/utils.hpp:110-113]() to inspect and extract contents from target ZIP files (such as Android APK packages). 

The unzipping pipeline handles directory creation for target `_unpacked` workspace folders [Andromeda/utils.hpp:124-129](), directory hierarchy recreation for nested entries [Andromeda/utils.hpp:147-162](), conditional extraction based on a `full_unpack` boolean flag (useful for quick certificate checks by prioritizing `META-INF` parsing) [Andromeda/utils.hpp:105,150-154](), and colored console error logging via `color::color_printf` [Andromeda/utils.hpp:166-168]().

For deep-dive documentation on the extraction pipeline and `miniz` integration, see [APK Unzipping with miniz](#4.2).

*Sources: [Andromeda/utils.hpp:105-175]*

---

