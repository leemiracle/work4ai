<!-- source: DeepWiki mcp.deepwiki.com · repo bigbigmdm/IMSProg · page 6 Build System and CI/CD · fetched 2026-11-16 -->

# Build System and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/codespell.yml](.github/workflows/codespell.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [IMSProg_database_update/CMakeLists.txt](IMSProg_database_update/CMakeLists.txt)
- [IMSProg_database_update/img/IMSProg_database_update.png](IMSProg_database_update/img/IMSProg_database_update.png)
- [IMSProg_editor/CMakeLists.txt](IMSProg_editor/CMakeLists.txt)
- [IMSProg_programmer/CMakeLists.txt](IMSProg_programmer/CMakeLists.txt)

</details>



This section provides a high-level overview of the infrastructure used to compile, package, and validate the IMSProg suite. The project utilizes a modular **CMake** build system to manage its three primary components and leverages **GitHub Actions** for automated cross-platform quality assurance and artifact generation.

## Build System Architecture

IMSProg employs a hierarchical CMake structure. A top-level `CMakeLists.txt` acts as the entry point, orchestrating the build of the three sub-projects through `add_subdirectory` calls [CMakeLists.txt:1-6]().

### Component Breakdown
| Project | Directory | Binary Name | Role |
| :--- | :--- | :--- | :--- |
| **Programmer** | `IMSProg_programmer/` | `IMSProg` | Main hardware interface and SPI/I2C/MicroWire logic. |
| **Editor** | `IMSProg_editor/` | `IMSProg_editor` | Binary database record management. |
| **Updater** | `IMSProg_database_update/` | `IMSProg_database_update` | Network-based database synchronization. |

### Core Build Logic
The build system is designed for flexibility across Linux and macOS:
*   **Qt Compatibility:** The system automatically detects and supports both **Qt5** and **Qt6**, with a fallback mechanism if the newer version is missing [IMSProg_programmer/CMakeLists.txt:86-109]().
*   **Dependency Management:** It uses `pkg-config` to locate and link critical hardware libraries, specifically `libusb-1.0` and `libftdi1` [IMSProg_programmer/CMakeLists.txt:12-14]().
*   **Localization:** It integrates `LinguistTools` to compile `.ts` translation source files into binary `.qm` files during the build process [IMSProg_programmer/CMakeLists.txt:148-154]().
*   **Platform Defaults:** It intelligently sets install prefixes, defaulting to `/usr` on Linux and `/usr/local` on macOS, while handling specific Homebrew paths for Qt on Darwin systems [IMSProg_programmer/CMakeLists.txt:23-47]().

For detailed configuration options, dependency lists, and installation targets, see **[CMake Build Configuration](#6.1)**.

---

## CI/CD and Automation

The project uses GitHub Actions to ensure code quality and provide ready-to-use binaries for multiple operating systems.

### Build Workflow Entity Mapping
The following diagram maps the CI/CD pipeline stages to the specific code entities and tools involved in the process.

**Diagram: CI/CD Pipeline to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Triggers [.github/workflows/build.yml]"
        A["git push/pull_request"] --> B["build.yml"]
    end

    subgraph "Quality Control"
        B --> C["codespell.yml"]
        C --> D["codespell-project/actions-codespell"]
    end

    subgraph "Linux Pipeline [Ubuntu/Fedora]"
        B --> E["cmake -S . -B build/"]
        E --> F["cpack -G DEB"]
        E --> G["rpmbuild -ba"]
        F --> H["dist-deb/imsprog-*.deb"]
        G --> I["RPMS/*.rpm"]
    end

    subgraph "macOS Pipeline [macOS-15]"
        B --> J["cmake -DCMAKE_OSX_ARCHITECTURES=arm64"]
        J --> K["macdeployqt"]
        K --> L["hdiutil create IMSProg.dmg"]
    end

    H -- "Artifacts" --> M["GitHub Releases/Actions"]
    I -- "Artifacts" --> M
    L -- "Artifacts" --> M
```
*Sources: [.github/workflows/build.yml:1-125](), [.github/workflows/codespell.yml:1-17]()*

### Automation Features
*   **Multi-Distro Testing:** The `amd64` job runs a matrix build across Ubuntu 22.04, 24.04, and 26.04 to verify compatibility with different Qt and system library versions [.github/workflows/build.yml:24-44]().
*   **Packaging:** 
    *   **Debian/Ubuntu:** Uses `cpack` to generate `.deb` packages with automatic shared library dependency detection [.github/workflows/build.yml:71-83]().
    *   **Fedora:** Utilizes `spectool` and `rpmbuild` against the project's `.spec` file to create RPMs [.github/workflows/build.yml:94-113]().
    *   **macOS:** Bundles all three `.app` units into a single `.dmg` using `macdeployqt` and `hdiutil` [.github/workflows/build.yml:148-179]().
*   **Linting:** A dedicated `codespell` workflow checks for typos in the source code, ignoring specific technical acronyms like `DOUT` and `WEL` [.github/workflows/codespell.yml:11-17]().

For details on workflow triggers, matrix configurations, and packaging scripts, see **[GitHub Actions Workflows and Packaging](#6.2)**.

---

## Build System Data Flow

This diagram illustrates how the CMake system processes source files and assets to produce the final installed environment.

**Diagram: Build System Data Flow**
```mermaid
graph LR
    subgraph "Source Inputs"
        SRC["*.cpp / *.c"]
        HDR["*.h"]
        UI["*.ui"]
        TS["*.ts (Translations)"]
    end

    subgraph "CMake Processing [IMSProg_programmer/CMakeLists.txt]"
        MOC["AUTOMOC / AUTOUIC"]
        LTools["qt_add_translation"]
        Pkg["pkg_check_modules"]
    end

    subgraph "Output Artifacts"
        BIN["Executables (IMSProg, etc.)"]
        QM["*.qm (Binary Translations)"]
        MAN["*.1.gz (Man Pages)"]
        UDEV["99-imsprog.rules"]
    end

    SRC --> MOC
    UI --> MOC
    TS --> LTools
    Pkg --> BIN
    MOC --> BIN
    LTools --> QM
    
    BIN --> INST["/usr/bin"]
    QM --> INST_DATA["/usr/share/imsprog"]
    MAN --> INST_MAN["/usr/share/man"]
```
*Sources: [IMSProg_programmer/CMakeLists.txt:6-8](), [IMSProg_programmer/CMakeLists.txt:148-156](), [IMSProg_programmer/CMakeLists.txt:238-255]()*

### Key Installation Paths
The build system populates the following system directories (on Linux):
*   **Binaries:** `${CMAKE_INSTALL_BINDIR}` (e.g., `/usr/bin`) [IMSProg_programmer/CMakeLists.txt:238]().
*   **Translations & Data:** `${CMAKE_INSTALL_DATAROOTDIR}/imsprog` (e.g., `/usr/share/imsprog`) [IMSProg_programmer/CMakeLists.txt:249]().
*   **Hardware Access:** `/usr/lib/udev/rules.d` for the `99-imsprog.rules` file [IMSProg_programmer/CMakeLists.txt:255]().
*   **Desktop Integration:** `/usr/share/applications` for `.desktop` files and `/usr/share/metainfo` for AppStream data [IMSProg_editor/CMakeLists.txt:139-147]().

---
**Sources:**
*   [CMakeLists.txt:1-6]()
*   [.github/workflows/build.yml:1-179]()
*   [.github/workflows/codespell.yml:1-17]()
*   [IMSProg_programmer/CMakeLists.txt:1-255]()
*   [IMSProg_editor/CMakeLists.txt:1-147]()
*   [IMSProg_database_update/CMakeLists.txt:1-148]()

---

