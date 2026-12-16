<!-- source: DeepWiki mcp.deepwiki.com · repo hiroi-sora/Umi-OCR · page 7 Release History · fetched 2026-11-19 -->

# Release History

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGE_LOG.md](CHANGE_LOG.md)
- [UmiOCR-data/about.json](UmiOCR-data/about.json)
- [UmiOCR-data/py_src/imports/umi_about.py](UmiOCR-data/py_src/imports/umi_about.py)
- [UmiOCR-data/py_src/run.py](UmiOCR-data/py_src/run.py)
- [UmiOCR-data/qt_res/images/Umi-OCR_logo_full.png](UmiOCR-data/qt_res/images/Umi-OCR_logo_full.png)
- [UmiOCR-data/qt_res/qml/TabPages/Navigation/Navigation.qml](UmiOCR-data/qt_res/qml/TabPages/Navigation/Navigation.qml)
- [UmiOCR-data/qt_res/qml/Widgets/MarkdownView.qml](UmiOCR-data/qt_res/qml/Widgets/MarkdownView.qml)
- [docs/README_CLI.md](docs/README_CLI.md)
- [docs/http/api_doc.md](docs/http/api_doc.md)

</details>



This page documents the evolution of Umi-OCR through its different versions, highlighting key features, improvements, and platform support added in each release. For information about building and deploying your own version, see [Building and Deploying](#6.2).

## Version Overview

Umi-OCR follows semantic versioning with the format `major.minor.patch[-prerelease.number]`. The project has evolved through two major version series:

- **Version 2.x (Current)**: Modern modular architecture with expanded capabilities
- **Version 1.x (Legacy)**: Initial release series with core OCR functionality

The project started in March 2022 with version 1.0.0 and has continuously expanded its features and platform support since then.

Sources: [CHANGE_LOG.md:1-334](UmiOCR-data/about.json:1-149), [UmiOCR-data/py_src/imports/umi_about.py:55-113]()

## Version Timeline

```mermaid
timeline
    title "Umi-OCR Version Timeline"
    
    section 2.x Series
        2024-03-26 : v2.1.5 : Logging system<br>Flexible UI layouts<br>Russian and Tamil localization
        2024-01-15 : v2.0.2 : UI and output refinements
        2023-12-08 : v2.0.1 : Redesigned HTTP API<br>Enhanced CLI
        2023-11-19 : v2.0.0 : Complete architecture redesign<br>Plugin system
    
    section 1.x Series
        2023-10-10 : v1.3.7 : Win7 x64 support
        2023-06-20 : v1.3.5 : External tool integration
        2023-04-26 : v1.3.4 : Screenshot preview<br>1-year anniversary
        2023-03-19 : v1.3.3 : Command-line mode
        2022-09-29 : v1.3.0 : Screen capture<br>System tray<br>Text processing
        2022-03-28 : v1.0.0 : Initial release
```

Sources: [CHANGE_LOG.md:233-334](), [CHANGE_LOG.md:127-232]()

## Version Relationship Structure

```mermaid
graph TD
    subgraph "Versioning"
        v2["Version 2.x"]
        v1["Version 1.x"]
        
        v2 --> v21["v2.1.x Series"]
        v2 --> v20["v2.0.x Series"]
        
        v21 --> v215["v2.1.5 (current)"]
        v21 --> v214["v2.1.4"]
        v21 --> v213["v2.1.3"]
        v21 --> v212["v2.1.2"]
        v21 --> v211["v2.1.1"]
        v21 --> v210["v2.1.0"]
        
        v20 --> v202["v2.0.2"]
        v20 --> v201["v2.0.1"]
        v20 --> v200["v2.0.0"]
        
        v1 --> v13["v1.3.x Series"]
        v13 --> v137["v1.3.7"]
        v13 --> v136["v1.3.6"]
        v13 --> v135["v1.3.5"]
        v13 --> v134["v1.3.4"]
        v13 --> v133["v1.3.3"]
        v13 --> v132["v1.3.2"]
        v13 --> v131["v1.3.1"]
        v13 --> v130["v1.3.0"]
        
        v1 --> v10["v1.0.0 (Initial)"]
    end
```

Sources: [CHANGE_LOG.md:21-232]()

## Major Versions and Key Features

### Version 2.1.x Series

#### v2.1.5 (March 2025)

The latest release with significant enhancements:

- **Logging system**: Runtime logs viewable in command-line and saved to `UmiOCR-data/logs`
- **Flexible UI layouts**: Most tabs can manually switch between left/right and top/bottom dual-column modes
- **Keyboard shortcuts**: Added Esc key to hide main window
- **QR code improvements**: Auto-refresh when parameters are changed
- **Command-line**: Added `--reload` command to reload configuration files
- **Bug fixes**: PDF document processing improvements and UI refinements
- **Third-party dependencies**: Updated Windows version libraries
- **Internationalization**: Added Russian and Tamil language support

Sources: [CHANGE_LOG.md:23-41]()

#### v2.1.4 (August 2024)

- Fixed engine output issues
- Added Portuguese language support
- PaddleOCR plugin improvements including memory usage optimization
- Linux version compatibility improvements

Sources: [CHANGE_LOG.md:44-58]()

#### v2.1.3 (July 2024)

A significant release for platform expansion:

- **Linux support**: First version with Linux platform compatibility
- **Docker deployment**: Added support for containerized deployment
- **HTTP document recognition API**: Extended the API for document processing
- **Bug fixes and optimizations**: Improved document processing and layout parsing

Sources: [CHANGE_LOG.md:59-68]()

#### v2.1.2 (June 2024)

- **Task management**: Added pause/resume for batch tasks
- **Document features**: Support for single-layer plain text PDF output
- **HTTP API enhancements**: Added ignored region parameters and QR code preprocessing
- **Command-line improvements**: Added automatic screenshot with specified screen area
- **Performance improvements**: Better handling of large document batches

Sources: [CHANGE_LOG.md:69-82]()

#### v2.1.1 (March 2024)

- **Document processing**: Added page range controls for ignored areas
- **Command-line improvements**: Support for multiple input paths
- **New interfaces**: QR code recognition and generation via CLI and HTTP API
- **UI improvements**: Optimized fold/unfold behavior in dual panels

Sources: [CHANGE_LOG.md:83-100]()

#### v2.1.0 (February 2024)

- **Document recognition**: Added support for PDF, EPUB, and MOBI formats
- **UI improvements**: Option to hide tray icon and repeat last screenshot area
- **Text processing**: Updated text layout analysis engine

Sources: [CHANGE_LOG.md:101-111]()

### Version 2.0.x Series

#### v2.0.2 (January 2024)

- UI and settings refinements
- Text output format improvements
- Renderer compatibility improvements

Sources: [CHANGE_LOG.md:112-127]()

#### v2.0.1 (December 2023)

- **HTTP API**: Redesigned OCR interface with simplified parameter handling
- **Command-line**: Added `-->` and `-->>` for file output
- **Text encoding**: Optimized for better cross-application compatibility

Sources: [CHANGE_LOG.md:128-139]()

#### v2.0.0 (November 2023)

This major release represented a complete architecture redesign:

- **Plugin system**: Modular architecture for easier extension
- **QR code functionality**: Recognition and generation of QR codes and barcodes
- **Modern UI**: Theme switching (light/dark) and customizable tab system
- **Screenshot improvements**: Text overlay and better multi-monitor support
- **HTTP and CLI interfaces**: Enhanced programmatic access
- **Internationalization**: Multi-language UI support

Sources: [CHANGE_LOG.md:140-232]()

### Version 1.x Series

The 1.x series established the core functionality of Umi-OCR:

- **v1.3.7** (October 2023): Win7 x64 compatibility for Paddle engine
- **v1.3.6** (September 2023): Advanced paragraph merging options
- **v1.3.5** (June 2023): External tool integration via keypresses
- **v1.3.4** (April 2023): Screenshot preview and positioning improvements (1-year anniversary)
- **v1.3.3** (March 2023): Command-line interface and notification window
- **v1.3.2** (December 2022): Startup options and output format improvements
- **v1.3.1** (November 2022): Keyboard shortcut system rewrite and startup improvements
- **v1.3.0** (September 2022): Screen capture, system tray, and text post-processing
- **v1.0.0** (March 2022): Initial release, described as "Where the dream begins"

Sources: [CHANGE_LOG.md:233-334]()

## Feature Evolution

### Core OCR Capabilities

```mermaid
graph TD
    subgraph "OCR Engine Evolution"
        v10["v1.0.0 (2022-03)"]
        v13["v1.3.0 (2022-09)"]
        v135["v1.3.5 (2023-06)"]
        v20["v2.0.0 (2023-11)"]
        v213["v2.1.3 (2024-07)"]
        
        v10 --> |"Initial OCR"| v13
        v13 --> |"Text block post-processing"| v135
        v135 --> |"Engine process persistence"| v20
        v20 --> |"Plugin architecture"| v213
        v213 --> |"Cross-platform support"| current["Current"]
    end
```

Sources: [CHANGE_LOG.md:295-302](), [CHANGE_LOG.md:283-293](), [CHANGE_LOG.md:243-249](), [CHANGE_LOG.md:159-172](), [CHANGE_LOG.md:59-68]()

### User Interface Evolution

```mermaid
graph TD
    subgraph "UI Component Evolution"
        v10["v1.0.0"]
        v130["v1.3.0 (2022-09)"]
        v134["v1.3.4 (2023-04)"]
        v20["v2.0.0 (2023-11)"]
        v215["v2.1.5 (2025-03)"]
        
        v10 --> |"Basic UI"| v130
        v130 --> |"System tray + Screenshot"| v134
        v134 --> |"Screenshot preview"| v20
        v20 --> |"Theme switching + Customizable tabs"| v215
        v215 --> |"Flexible layouts + Logging"| current["Current"]
    end
```

Sources: [CHANGE_LOG.md:333-334](), [CHANGE_LOG.md:283-293](), [CHANGE_LOG.md:250-256](), [CHANGE_LOG.md:176-214](), [CHANGE_LOG.md:23-41]()

### Interface Expansion

```mermaid
graph LR
    subgraph "Interface Evolution"
        GUI["GUI Interface (v1.0)"]
        CLI["Command Line (v1.3.3)"]
        HTTP["HTTP API (v2.0)"]
        
        GUI --> |"Added in v1.3.3\n(2023-03)"| CLI
        GUI --> |"Enhanced in v2.0\n(2023-11)"| HTTP
        
        CLI --> |"Enhanced in v2.1.1\n(2024-03)"| CLIEnhanced["CLI with File Output"]
        HTTP --> |"Doc API in v2.1.3\n(2024-07)"| HTTPDoc["HTTP Document API"]
    end
```

Sources: [CHANGE_LOG.md:257-262](), [CHANGE_LOG.md:176-178](), [CHANGE_LOG.md:83-90](), [CHANGE_LOG.md:59-68]()

### Document Processing Support

```mermaid
graph TD
    subgraph "Document Support Evolution"
        v210["v2.1.0 (2024-02)"]
        v212["v2.1.2 (2024-06)"]
        v213["v2.1.3 (2024-07)"]
        
        v210 --> |"Added PDF/EPUB/MOBI support"| v212
        v212 --> |"Added single-layer PDF output"| v213
        v213 --> |"Added HTTP document API"| current["Current"]
    end
```

Sources: [CHANGE_LOG.md:101-111](), [CHANGE_LOG.md:69-82](), [CHANGE_LOG.md:59-68]()

### QR Code Functionality

```mermaid
graph TD
    subgraph "QR Code Feature Evolution"
        v20Dev["v2.0.0 dev (2023-10)"]
        v20["v2.0.0 (2023-11)"]
        v211["v2.1.1 (2024-03)"]
        v215["v2.1.5 (2025-03)"]
        
        v20Dev --> |"QR code recognition page"| v20
        v20 --> |"QR code generation"| v211
        v211 --> |"CLI and HTTP API for QR codes"| v215
        v215 --> |"Auto-refresh QR generation"| current["Current"]
    end
```

Sources: [CHANGE_LOG.md:176-191](), [CHANGE_LOG.md:148-160](), [CHANGE_LOG.md:83-90](), [CHANGE_LOG.md:23-41]()

## Platform Support Evolution

```mermaid
graph TD
    subgraph "Platform Support Timeline"
        win["Windows Support"]
        win7["Windows 7 Support"]
        linux["Linux Support"]
        docker["Docker Support"]
        
        v10["v1.0.0 (2022-03)"] --> |"Initial Windows support"| win
        v137["v1.3.7 (2023-10)"] --> |"Added Win7 x64 for Paddle"| win7
        v213["v2.1.3 (2024-07)"] --> |"Added Linux platform"| linux
        v213 --> |"Added container support"| docker
    end
```

Sources: [CHANGE_LOG.md:333-334](), [CHANGE_LOG.md:235-237](), [CHANGE_LOG.md:59-68]()

## Internationalization Evolution

The project has gradually expanded language support:

```mermaid
graph TD
    subgraph "Language Support Timeline"
        v20Dev["v2.0.0 dev (2023-09)"] --> |"Initial i18n support"| en["English"]
        v20Dev --> zh["Chinese (Simplified)"]
        v20 --> |"Human-reviewed"| zhTrad["Chinese (Traditional)"]
        v214["v2.1.4 (2024-08)"] --> |"Added"| pt["Portuguese"]
        v215["v2.1.5 (2025-03)"] --> |"Added"| ru["Russian"]
        v215 --> |"Added"| ta["Tamil"]
    end
```

Sources: [CHANGE_LOG.md:217-219](), [CHANGE_LOG.md:159-160](), [CHANGE_LOG.md:49-50](), [CHANGE_LOG.md:41](), [UmiOCR-data/about.json:29-147]()

## Version Numbering System

Umi-OCR uses semantic versioning with the following components:

| Component | Purpose | Example |
|-----------|---------|---------|
| major     | Significant architecture changes | 2 in 2.1.5 |
| minor     | Feature additions | 1 in 2.1.5 |
| patch     | Bug fixes and small improvements | 5 in 2.1.5 |
| prerelease | Development/beta versions | "dev" in 2.0.0-dev |
| prereleaseNumber | Sequence for prereleases | 0 in 2.0.0-dev.0 |

The version information is stored in `about.json` and processed by the `umi_about.py` module to generate the full version string.

Sources: [UmiOCR-data/about.json:1-10](), [UmiOCR-data/py_src/imports/umi_about.py:55-75]()

## Branch Organization

The project uses Git branches for version management:

- `main`: Current development branch, may contain unstable features
- `dev`: Development testing branch
- `release/x.y.z`: Stable release branches (e.g., `release/2.1.4`)

For studying or development purposes, it's recommended to use release branches rather than main or dev branches.

Sources: [CHANGE_LOG.md:1-17]()

## Running Different Versions

To run a specific version of Umi-OCR, you can:

1. Fork the desired branch to your own account and clone your repository
2. Use Git to clone a specific branch:
   ```
   git clone --single-branch --branch [branch-name] https://github.com/hiroi-sora/Umi-OCR.git
   ```
3. Download a ZIP package of the specific branch from the repository

Branch names follow the pattern `release/x.y.z` for stable releases.

Sources: [CHANGE_LOG.md:1-17]()

## Documentation and Interface Evolution

The program's documentation and interfaces have evolved alongside its functionality:

- Command-line interface documentation expanded in v2.1.5 with the addition of the `--reload` command
- HTTP API documentation has been significantly expanded with the addition of document processing APIs in v2.1.3
- The welcome screen and navigation system became more sophisticated in v2.0, with better organization of features

Sources: [docs/README_CLI.md:20-30](), [docs/http/api_doc.md:1-451](), [UmiOCR-data/qt_res/qml/TabPages/Navigation/Navigation.qml:1-135]()