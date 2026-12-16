<!-- source: DeepWiki mcp.deepwiki.com · repo secrary/Andromeda · page 6 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Andromeda/APK.hpp](Andromeda/APK.hpp)
- [Andromeda/cert.hpp](Andromeda/cert.hpp)
- [Andromeda/dex.hpp](Andromeda/dex.hpp)
- [Andromeda/manifest.hpp](Andromeda/manifest.hpp)
- [Andromeda/utils.hpp](Andromeda/utils.hpp)

</details>



## Purpose and Scope
This page defines the core technical terms, data formats, cryptographic primitives, third-party libraries, and internal abstractions used across the Andromeda codebase. Each entry details its conceptual meaning, role within Android or reverse engineering, and concrete code pointers to where it is parsed, manipulated, or utilized in the Andromeda repository.

---

## Technical Definitions and Code Pointers

### APK (Android Package)
- **Definition**: The file format used by the Android operating system for distribution and installation of mobile apps. It is fundamentally a ZIP archive containing compiled bytecode (`classes.dex`), an encoded manifest (`AndroidManifest.xml`), resources, assets, and cryptographic signatures (`META-INF/`).
- **Code Pointer**: Handled via `andromeda::apk` in `Andromeda/APK.hpp:14-87`, which coordinates unzipping, manifest parsing, certificate inspection, and DEX file discovery.
- **Sources**: `Andromeda/APK.hpp:14-87`

### DEX (Dalvik Executable)
- **Definition**: The executable file format containing bytecode (`.dex`) that runs on the Android Dalvik Virtual Machine or Android Runtime (ART). Multiple DEX files can exist in a single APK (`classes.dex`, `classes2.dex`, etc.).
- **Code Pointer**: Managed via `andromeda::parsed_dex` in `Andromeda/dex.hpp:17-196`, using Google's `slicer` library to parse headers, strings, type IDs, and class definitions.
- **Sources**: `Andromeda/dex.hpp:17-196`

### AXML (Android Binary XML)
- **Definition**: A compiled, binary-encoded version of XML files (such as `AndroidManifest.xml`) used inside APKs to optimize parsing speed and reduce storage size on Android devices.
- **Code Pointer**: Decoded back to plain human-readable XML via `AxmlToXml` inside `andromeda::manifest::decode_manifest` at `Andromeda/manifest.hpp:88-107`, utilizing the vendored `AxmlParser` library (`Andromeda/utils.hpp:14`).
- **Sources**: `Andromeda/manifest.hpp:88-107`, `Andromeda/utils.hpp:14`

### Manifest (`AndroidManifest.xml`)
- **Definition**: A mandatory XML file in every APK that describes the package name, app components (activities, services, receivers, providers), permissions required, hardware features, and the main application entry points.
- **Code Pointer**: Encapsulated by `andromeda::manifest` in `Andromeda/manifest.hpp:12-176`, which parses the decoded XML using `pugixml`.
- **Sources**: `Andromeda/manifest.hpp:12-176`

### Intent-Filter
- **Definition**: An expression in an app's manifest that specifies the types of intents an activity, service, or broadcast receiver can respond to, enabling dynamic component activation.
- **Code Pointer**: Extracted and stored via `andromeda::manifest::emplace_intents` in `Andromeda/manifest.hpp:53-86`, iterating over `<action>` child nodes.
- **Sources**: `Andromeda/manifest.hpp:53-86`

### Activity / Service / Receiver
- **Definition**: The fundamental building blocks of Android applications. An *Activity* represents a single screen with a user interface; a *Service* performs long-running operations in the background; a *Broadcast Receiver* responds to system-wide broadcast announcements.
- **Code Pointer**: Stored as vectors of name-intent pairs in `andromeda::manifest` (`Andromeda/manifest.hpp:112-114`) and populated via `emplace_intents` (`Andromeda/manifest.hpp:53-86`).
- **Sources**: `Andromeda/manifest.hpp:53-86`, `Andromeda/manifest.hpp:112-114`

### Entry Point
- **Definition**: The starting points of execution for an Android application, comprising the custom `Application` class, the main `Activity` (tagged with `android.intent.action.MAIN`), and declared app components.
- **Code Pointer**: Reported by `andromeda::manifest::dump_entry_points` in `Andromeda/manifest.hpp:189-231`.
- **Sources**: `Andromeda/manifest.hpp:189-231`

### PKCS#7
- **Definition**: Cryptographic Message Syntax Standard used in Android APK signing (`META-INF/*.RSA`, `*.EC`, `*.DSA`) to encapsulate the digital certificate and signature of the app developer.
- **Code Pointer**: Parsed from file streams via OpenSSL's `d2i_PKCS7_fp` in `andromeda::certificate` (`Andromeda/cert.hpp:49`).
- **Sources**: `Andromeda/cert.hpp:49`

### X.509
- **Definition**: A standard format for public key certificates used to verify the authenticity of the code signer in Android APKs.
- **Code Pointer**: Extracted from PKCS#7 structures and inspected via `sk_X509_value` and `X509_get_notAfter` in `andromeda::certificate` (`Andromeda/cert.hpp:66-68`).
- **Sources**: `Andromeda/cert.hpp:66-68`

### BIO
- **Definition**: OpenSSL's Basic I/O abstraction layer that simplifies reading and writing data across memory buffers, files, and sockets.
- **Code Pointer**: Used to capture X.509 certificate details and validity dates into memory buffers via `BIO_new(BIO_s_mem())` in `andromeda::certificate` (`Andromeda/cert.hpp:70-89`).
- **Sources**: `Andromeda/cert.hpp:70-89`

### ASN1_TIME
- **Definition**: An OpenSSL type representing Abstract Syntax Notation One (ASN.1) time types (such as UTCTime and GeneralizedTime) used for certificate issuance and expiration dates.
- **Code Pointer**: Printed and formatted to string buffers using `ASN1_TIME_print` in `andromeda::certificate` (`Andromeda/cert.hpp:78, 85`).
- **Sources**: `Andromeda/cert.hpp:78, 85`

### Slicer
- **Definition**: Google's open-source Android DEX bytecode manipulation and Intermediate Representation (IR) library (`libs/slicer`), used for parsing, modifying, and analyzing DEX files.
- **Code Pointer**: Included across `Andromeda/dex.hpp:6-10` and used via `dex::Reader`, `dex::Reader::CreateFullIr()`, and `dex::Reader::GetIr()` (`Andromeda/dex.hpp:76-77`).
- **Sources**: `Andromeda/dex.hpp:6-10`, `Andromeda/dex.hpp:76-77`

### IR (Intermediate Representation)
- **Definition**: A structured, high-level representation of DEX bytecode generated by `slicer` that simplifies inspecting classes, methods, fields, and instructions without dealing with raw binary offsets.
- **Code Pointer**: Accessed via `dex_reader_->GetIr()` in `andromeda::parsed_dex` (`Andromeda/dex.hpp:77, 114`).
- **Sources**: `Andromeda/dex.hpp:77, 114`

### Descriptor
- **Definition**: A compact string format used in DEX bytecode to represent types, classes, and method signatures (e.g., `Ljava/lang/String;` or `[I`).
- **Code Pointer**: Converted to and from declarations using `dex::DescriptorToDecl` and `name_to_descriptor` in `Andromeda/dex.hpp:26-33, 102`.
- **Sources**: `Andromeda/dex.hpp:26-33, 102`

### miniz
- **Definition**: A lossless, lightweight compression/decompression library compatible with zlib, packed into a single C source/header pair, used by Andromeda for handling ZIP archives and APK extraction.
- **Code Pointer**: Utilized via `mz_zip_reader_init_file` and `mz_zip_reader_extract_to_file` in `utils::unzip_file` (`Andromeda/utils.hpp:13, 113-164`).
- **Sources**: `Andromeda/utils.hpp:13, 113-164`

### pugixml
- **Definition**: A light-weight, fast C++ XML processing library featuring XPath support and a DOM-like interface, used for querying and parsing Android manifests.
- **Code Pointer**: Loaded and queried via `pugi::xml_document` and `pugi::xml_node` in `andromeda::manifest` (`Andromeda/manifest.hpp:8, 127-141`).
- **Sources**: `Andromeda/manifest.hpp:8, 127-141`

### linenoise
- **Definition**: A minimal, self-contained readline replacement providing command-line history, multi-line editing, and tab-completion.
- **Code Pointer**: Drives the interactive REPL command prompt loop (referenced in high-level architecture; see project layout).
- **Sources**: `Andromeda/APK.hpp:1-513`

### digestpp
- **Definition**: A header-only C++ cryptographic hash library providing template-based hashing algorithms (MD5, SHA-1, SHA-256, etc.).
- **Code Pointer**: Used to compute SHA-1 checksums of extracted native libraries via `digestpp::sha1()` in `andromeda::apk::get_libs` (`Andromeda/APK.hpp:10, 171`).
- **Sources**: `Andromeda/APK.hpp:10, 171`

### unzip_path
- **Definition**: The temporary directory path created on disk where Andromeda extracts the contents of a target APK during analysis.
- **Code Pointer**: Stored as a string member `std::string unzip_path` in `andromeda::apk` (`Andromeda/APK.hpp:21`) and populated in the constructor (`Andromeda/APK.hpp:32`).
- **Sources**: `Andromeda/APK.hpp:21, 32`

### Interesting Strings
- **Definition**: Heuristically flagged strings extracted from DEX constant pools that match patterns of interest, such as URLs, email addresses, IP addresses, or API keys.
- **Code Pointer**: Extracted via `andromeda::parsed_dex::get_strings` (`Andromeda/dex.hpp:72-90`) and analyzed by pattern-matching utilities (`Andromeda/APK.hpp:8`).
- **Sources**: `Andromeda/APK.hpp:8`, `Andromeda/dex.hpp:72-90`

### Debuggable
- **Definition**: An attribute (`android:debuggable="true"`) in the manifest application element that indicates whether an app can be attached to a debugger, presenting a notable security risk in production releases.
- **Code Pointer**: Checked and stored in `andromeda::manifest::debuggable` (`Andromeda/manifest.hpp:116, 130-136`).
- **Sources**: `Andromeda/manifest.hpp:116, 130-136`

### Xamarin
- **Definition**: A cross-platform framework enabling .NET mobile app development for Android, which leaves distinct structural signatures (such as specific bundled assemblies and Mono runtime libraries) inside APKs.
- **Code Pointer**: Detected through file enumeration and string heuristics across unpacked APK assets (`Andromeda/APK.hpp:92-187`).
- **Sources**: `Andromeda/APK.hpp:92-187`

---

## Architecture to Code Entity Mapping

The following diagram illustrates how high-level analysis concepts map to Andromeda's C++ classes and subsystems.

```mermaid
graph TD
    subgraph NaturalLanguage["Concept Space"]
        A["APK Archive"] --> B["Manifest (AXML)"]
        A --> C["Certificate (.RSA/.EC)"]
        A --> D["DEX Bytecode"]
        A --> E["Native Libraries"]
    end

    subgraph CodeSpace["Code Entity Space"]
        B --> F["andromeda::manifest (manifest.hpp)"]
        C --> G["andromeda::certificate (cert.hpp)"]
        D --> H["andromeda::parsed_dex (dex.hpp)"]
        E --> I["andromeda::apk::get_libs (APK.hpp)"]
        F --> J["pugi::xml_document & AxmlToXml"]
        G --> K["OpenSSL BIO & d2i_PKCS7_fp"]
        H --> L["slicer dex::Reader & DexDissasembler"]
    end

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Sources: `Andromeda/APK.hpp:14-187`, `Andromeda/manifest.hpp:12-176`, `Andromeda/cert.hpp:13-121`, `Andromeda/dex.hpp:17-196`*