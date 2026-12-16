<!-- source: DeepWiki mcp.deepwiki.com · repo CheckPointSW/Karta · page 5 Library Fingerprints (src/libs) · fetched 2026-11-16 -->

# Library Fingerprints (src/libs)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/libs/__init__.py](src/libs/__init__.py)
- [src/libs/icu.py](src/libs/icu.py)
- [src/libs/lib_factory.py](src/libs/lib_factory.py)
- [src/libs/libjpeg.py](src/libs/libjpeg.py)
- [src/libs/libvpx.py](src/libs/libvpx.py)

</details>



The `src/libs` package implements Karta's library identification and version fingerprinting architecture [src/libs/__init__.py:1-19](). It provides a extensible framework of "Seekers" that inspect binary strings and metadata to detect the presence of open-source and closed-source libraries, determine their exact versions, and supply initialization handles to the matching engine.

---

## Seeker Template & Factory

Karta uses an abstract base class pattern combined with a dynamic registration factory to manage library identifiers. The `Seeker` base class defines the standard interface that every library module must implement, including methods for searching binary strings (`searchLib`) and extracting version identifiers (`identifyVersions`).

To make a library discoverable by the Karta identifier workflow, individual seeker classes register themselves with the global library factory via `lib_factory.registerLibrary()` [src/libs/lib_factory.py:7-16] or the `Seeker.register()` helper. The factory maintains a mapping from unique library names to their corresponding initialization handles [src/libs/lib_factory.py:5-24]().

```mermaid
graph TD
    sub51["Seeker Architecture"]
    sub51 --> Factory[""libraries_factory" [src/libs/lib_factory.py:5]"]
    sub51 --> Base[""Seeker" Base Class [src/libs/__init__.py:1]"]
    Base --> Subclasses[""icuSeeker" / "LibJPEGSeeker" [src/libs/icu.py:3, src/libs/libjpeg.py:4]"]
    Subclasses -->|Register| Factory
```

For detailed specifications on the base API, method overrides, and lookup mechanisms, see [Seeker Template & Factory](#5.1).

*Sources:* [src/libs/__init__.py:1-2](), [src/libs/lib_factory.py:1-24]()

---

## Supported Open-Source Libraries

The `src/libs` directory houses a comprehensive catalog of seekers tailored to popular open-source libraries, such as `libpng`, `zlib`, `openssl`, `libxml2`, `icu`, `libjpeg`, and `libvpx` [src/libs/__init__.py:4-17](). Each seeker employs library-specific heuristics—such as searching for distinctive copyright strings, anchor paths, configuration markers, or formatting patterns within the binary's string table—to locate library instances and parse their version strings.

For example, `icuSeeker` scans for the presence of `"ICU_TIMEZONE_FILES_DIR"` and evaluates neighboring strings for version patterns [src/libs/icu.py:19-38](), while `libvpxSeeker` checks for decoder prefix markers like `"WebM Project VP8 Decoder v"` [src/libs/libvpx.py:9-34]().

```mermaid
graph TD
    sub52["Open-Source Catalog"]
    sub52 --> ICU[""icuSeeker" [src/libs/icu.py:3]"]
    sub52 --> JPEG[""LibJPEGSeeker" [src/libs/libjpeg.py:4]"]
    sub52 --> VPX[""libvpxSeeker" [src/libs/libvpx.py:3]"]
    ICU -->|Matches| StrICU[""ICU_TIMEZONE_FILES_DIR" [src/libs/icu.py:19]"]
    JPEG -->|Matches| StrJPEG["", Thomas G. Lane, Guido Vollbeding [src/libs/libjpeg.py:10]"]
    VPX -->|Matches| StrVPX[""WebM Project VP8 Decoder v" [src/libs/libvpx.py:9]"]
```

For a complete catalog of supported libraries, detection heuristics, and version parsing strategies, see [Supported Open-Source Libraries](#5.2).

*Sources:* [src/libs/__init__.py:4-17](), [src/libs/icu.py:3-61](), [src/libs/libjpeg.py:4-69](), [src/libs/libvpx.py:3-62]()

---

## Closed-Source Libraries & Adding New Ones

In addition to open-source components, Karta supports specialized handling for proprietary or closed-source libraries through dedicated seekers like the Treck TCP/IP stack seeker (`treck`) [src/libs/__init__.py:18-19](). Because closed-source libraries lack easily accessible source code trees or standard configuration scripts, fingerprinting them often relies on structural byte patterns, unique error strings, or control-flow signatures.

Developers can extend Karta by writing custom seekers that inherit from `Seeker`, implementing the required search and version identification methods, and registering them with the library factory.

For guidance on implementing closed-source detectors, documentation guidelines, and step-by-step instructions for adding a new library, see [Closed-Source Libraries & Adding New Ones](#5.3).

*Sources:* [src/libs/__init__.py:18-19]()

---

