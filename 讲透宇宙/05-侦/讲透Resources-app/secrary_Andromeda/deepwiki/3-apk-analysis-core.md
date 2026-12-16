<!-- source: DeepWiki mcp.deepwiki.com · repo secrary/Andromeda · page 3 APK Analysis Core · fetched 2026-11-16 -->

# APK Analysis Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Andromeda/APK.hpp](Andromeda/APK.hpp)

</details>



The `andromeda::apk` facade class serves as the central orchestration point for static analysis of Android APK packages within Andromeda. Upon instantiation, it handles archive extraction, coordinates specialized sub-parsers for the application manifest, cryptographic certificates, DEX bytecode, and provides helper interfaces for native library extraction and string/pattern inspection.

Sources: [`Andromeda/APK.hpp:14-87`]()

Title: Andromeda APK Analysis Facade Architecture

```mermaid
graph TD
    A["CLI/REPL Input"] -->|Passes path| B["andromeda::apk (Andromeda/APK.hpp)"]
    B -->|Unzips package| C["utils::unzip_file"]
    B -->|Instantiates| D["andromeda::manifest (Andromeda/manifest.hpp)"]
    B -->|Instantiates| E["andromeda::certificate (Andromeda/cert.hpp)"]
    B -->|Instantiates| F["andromeda::parsed_dex (Andromeda/dex.hpp)"]
    B -->|Enumerates & Hashes| G["get_libs (Andromeda/APK.hpp)"]
    
    subclassDef default stroke:#000,fill:#fff;
```

Sources: [`Andromeda/APK.hpp:14-87`]()

---

## 3.1 Manifest Parsing and Entry Points

The APK manifest subsystem is responsible for decoding binary Android XML (`AXML`) files and extracting application metadata. Through the `andromeda::manifest` wrapper, Andromeda parses package names, requested permissions, application flags such as `debuggable`, and identifies entry-point components including activities, services, and broadcast receivers.

For technical details on binary XML decoding, `pugixml` integration, and entry-point reporting, see [Manifest Parsing and Entry Points](#3.1).

Sources: [`Andromeda/APK.hpp:56-67`]()

---

## 3.2 Certificate Inspection

Andromeda inspects the cryptographic signing material associated with an APK package. The `andromeda::certificate` component locates signature files residing within the `META-INF` directory (such as `.RSA`, `.EC`, or `.DSA` files) and parses PKCS#7 and X.509 structures utilizing OpenSSL BIOS routines to extract validity dates and issuer information.

For details on signature container location and OpenSSL integration, see [Certificate Inspection](#3.2).

Sources: [`Andromeda/APK.hpp:50-52`]()

---

## 3.3 DEX Parsing and Disassembly

DEX parsing forms the core of code analysis in Andromeda. The `andromeda::parsed_dex` wrapper utilizes Google's `slicer` library reader and intermediate representation (IR) to index classes, methods, and the underlying string pool. It supports lazy loading of class IR and method-level disassembly.

For details on DEX structure, slicer integration, and instruction decoding, see [DEX Parsing and Disassembly](#3.3).

Sources: [`Andromeda/APK.hpp:69-84`]()

---

## 3.4 Strings, Patterns and Language Detection

To assist reverse engineers in quickly identifying high-value indicators, Andromeda includes pattern-matching and string-dumping heuristics. The `patterns` subsystem evaluates strings for traits like URLs and email addresses, and detects primary development frameworks such as standard Java, Kotlin, or Xamarin.

For details on string search heuristics and framework detection, see [Strings, Patterns and Language Detection](#3.4).

Sources: [`Andromeda/APK.hpp:8`]()

---

## 3.5 Native Libraries and Hashing

APK packages frequently bundle native shared libraries under the `lib/` directory for various CPU architectures. The `apk::get_libs` member function scans the archive using `miniz`, filters entries matching the native library path prefix, extracts them to disk when requested, and computes SHA-1 hashes using `digestpp`.

Title: Native Library Extraction and Hashing Flow

```mermaid
graph TD
    A["apk::get_libs"] -->|Initializes archive| B["mz_zip_reader_init_file"]
    B -->|Iterates files| C{{"utils::starts_with(file_name, lib/)"}}
    C -->|Yes| D{{"extract == true?"}}
    D -->|Yes & Hash| E["utils::read_file_content"]
    E -->|Computes hash| F["digestpp::sha1"]
    D -->|No/Extract only| G["mz_zip_reader_extract_to_file"]
    C -->|No| H["Skip entry"]
```

Sources: [`Andromeda/APK.hpp:92-187`]()

---

