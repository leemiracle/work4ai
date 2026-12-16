<!-- source: DeepWiki mcp.deepwiki.com · repo toverainc/willow · page 8 Development and Build System · fetched 2026-11-25 -->

# Development and Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-container.yml](.github/workflows/build-container.yml)
- [.github/workflows/build-willow.yml](.github/workflows/build-willow.yml)
- [.github/workflows/code-formatting.yml](.github/workflows/code-formatting.yml)
- [.github/workflows/meta.yml](.github/workflows/meta.yml)
- [main/CMakeLists.txt](main/CMakeLists.txt)

</details>



This document provides an overview of Willow's development environment, build system, and continuous integration pipeline. It covers the CMake-based build configuration, Docker development containers, and GitHub Actions workflows that automate building, testing, and releasing Willow firmware.

For detailed build configuration and CMake setup, see [Build Configuration](#8.1). For information about framework dependencies and third-party libraries, see [Dependency Management](#8.2). For CI/CD workflow details and automation, see [CI/CD Pipeline](#8.3).

## Build System Architecture

Willow uses a CMake-based build system integrated with the ESP-IDF framework. The build system manages component dependencies, handles device-specific configurations, and creates distributable firmware images.

### Build System Overview

```mermaid
graph TB
    subgraph "Development Environment"
        DEV_CONTAINER["Docker Container<br/>ESP-IDF v5.3.3"]
        UTILS_SH["utils.sh<br/>Build automation"]
        IDF_EXPORT["IDF_PATH/export.sh<br/>Environment setup"]
    end
    
    subgraph "Build Configuration"
        CMAKE_MAIN["main/CMakeLists.txt<br/>Component registration"]
        SDKCONFIG["sdkconfig.defaults<br/>Build configuration"]
        PARTITIONS["partitions_willow.csv<br/>Flash layout"]
        DEVICE_CONFIG["Device-specific<br/>CONFIG_*_BOARD"]
    end
    
    subgraph "Build Process"
        IDF_PY["idf.py build<br/>ESP-IDF build tool"]
        CMAKE_BUILD["CMake build system"]
        COMPONENT_DEPS["Component dependencies<br/>audio_*, esp_*, spiffs"]
    end
    
    subgraph "Build Artifacts"
        WILLOW_BIN["willow.bin<br/>OTA firmware"]
        DIST_BIN["willow-dist.bin<br/>Full flash image"]
        SRMODELS["srmodels.bin<br/>Speech recognition"]
        SPIFFS_IMG["SPIFFS image<br/>Configuration files"]
    end
    
    DEV_CONTAINER --> UTILS_SH
    UTILS_SH --> IDF_EXPORT
    IDF_EXPORT --> IDF_PY
    
    CMAKE_MAIN --> CMAKE_BUILD
    SDKCONFIG --> CMAKE_BUILD
    PARTITIONS --> CMAKE_BUILD
    DEVICE_CONFIG --> CMAKE_BUILD
    
    IDF_PY --> CMAKE_BUILD
    CMAKE_BUILD --> COMPONENT_DEPS
    
    CMAKE_BUILD --> WILLOW_BIN
    CMAKE_BUILD --> DIST_BIN
    CMAKE_BUILD --> SRMODELS
    CMAKE_BUILD --> SPIFFS_IMG
```

Sources: [main/CMakeLists.txt:1-47](), [.github/workflows/build-willow.yml:65-75]()

### Component Registration

The main CMake configuration registers the Willow application as an ESP-IDF component with specific source directories and dependencies:

```mermaid
graph LR
    subgraph "Source Directories"
        SRC_MAIN["main/.<br/>Core application"]
        SRC_ENDPOINT["main/endpoint<br/>External integrations"]
        SRC_NET["main/net<br/>Ethernet support"]
    end
    
    subgraph "Component Dependencies"
        ESP_DEPS["ESP-IDF Components<br/>app_update, esp_http_client<br/>esp_websocket_client"]
        AUDIO_DEPS["ESP-ADF Components<br/>audio_board, audio_hal<br/>audio_pipeline, audio_recorder"]
        SYSTEM_DEPS["System Components<br/>spiffs, input_key_service<br/>esp_peripherals"]
    end
    
    subgraph "Build Output"
        COMPONENT_LIB["main.a<br/>Component library"]
        SPIFFS_PART["SPIFFS partition<br/>user configuration"]
    end
    
    SRC_MAIN --> COMPONENT_LIB
    SRC_ENDPOINT --> COMPONENT_LIB
    SRC_NET --> COMPONENT_LIB
    
    ESP_DEPS --> COMPONENT_LIB
    AUDIO_DEPS --> COMPONENT_LIB
    SYSTEM_DEPS --> COMPONENT_LIB
    
    COMPONENT_LIB --> SPIFFS_PART
```

Sources: [main/CMakeLists.txt:5-26](), [main/CMakeLists.txt:28]()

## Development Workflow

The development workflow is streamlined through Docker containers and automation scripts that provide a consistent development environment across different platforms.

### Development Environment Setup

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Docker as "Docker Container"
    participant Utils as "utils.sh"
    participant IDF as "ESP-IDF"
    participant Build as "Build System"
    
    Dev->>Docker: "Start development container"
    Docker->>Docker: "Load ESP-IDF v5.3.3 environment"
    
    Dev->>Utils: "./utils.sh setup"
    Utils->>IDF: "Source IDF_PATH/export.sh"
    IDF->>Utils: "Set environment variables"
    
    Dev->>Utils: "./utils.sh build"
    Utils->>IDF: "idf.py build"
    IDF->>Build: "Execute CMake build"
    Build->>Dev: "Generate firmware binaries"
    
    Dev->>Utils: "./utils.sh dist"
    Utils->>Build: "Create distribution image"
    Build->>Dev: "willow-dist.bin ready"
```

Sources: [.github/workflows/build-willow.yml:66-75](), [Dockerfile]()

### Configuration Validation

The build system includes sanity checks for critical configuration parameters to prevent common deployment issues:

```mermaid
graph TD
    subgraph "Configuration Validation"
        ENV_CHECK["WILLOW_SDKCONFIG_SANITY_CHECKS<br/>Environment variable"]
        WIFI_CHECK["WiFi Configuration<br/>ASCII character validation"]
        PASSPHRASE_LEN["Password Length<br/>8-63 characters"]
        ETHERNET_CHECK["Ethernet Mode<br/>Skip WiFi validation"]
    end
    
    subgraph "Validation Logic"
        ASCII_REGEX["Regex: ^[ -~]+<br/>ASCII printable check"]
        LENGTH_CHECK["Length validation<br/>8 ≤ length ≤ 63"]
        FATAL_ERROR["CMAKE FATAL_ERROR<br/>Build termination"]
    end
    
    ENV_CHECK --> WIFI_CHECK
    WIFI_CHECK --> ASCII_REGEX
    WIFI_CHECK --> LENGTH_CHECK
    ETHERNET_CHECK --> WIFI_CHECK
    
    ASCII_REGEX --> FATAL_ERROR
    LENGTH_CHECK --> FATAL_ERROR
```

Sources: [main/CMakeLists.txt:33-46]()

## CI/CD Pipeline Overview

The continuous integration and deployment pipeline is orchestrated through GitHub Actions workflows that handle container builds, firmware compilation, and release management.

### Workflow Orchestration

```mermaid
graph TB
    subgraph "Trigger Events"
        PUSH_MAIN["Push to main<br/>release branches"]
        PULL_REQUEST["Pull request"]
        TAG_RELEASE["Tag creation"]
    end
    
    subgraph "Meta Workflow"
        META_YML[".github/workflows/meta.yml<br/>Orchestrator workflow"]
        FILE_CHANGES["changed-files detection<br/>container vs image changes"]
        METADATA["Docker metadata<br/>tags and labels"]
    end
    
    subgraph "Parallel Workflows"
        BUILD_CONTAINER[".github/workflows/build-container.yml<br/>Docker image build"]
        BUILD_WILLOW[".github/workflows/build-willow.yml<br/>Firmware build"]
        CODE_FORMAT[".github/workflows/code-formatting.yml<br/>Style checks"]
    end
    
    subgraph "Build Matrix"
        ESP32_S3_BOX["ESP32-S3-BOX<br/>build"]
        ESP32_S3_BOX_3["ESP32-S3-BOX-3<br/>build"]
        ESP32_S3_BOX_LITE["ESP32-S3-BOX-LITE<br/>build"]
    end
    
    PUSH_MAIN --> META_YML
    PULL_REQUEST --> META_YML
    TAG_RELEASE --> META_YML
    
    META_YML --> FILE_CHANGES
    META_YML --> METADATA
    
    FILE_CHANGES --> BUILD_CONTAINER
    FILE_CHANGES --> BUILD_WILLOW
    PULL_REQUEST --> CODE_FORMAT
    
    BUILD_WILLOW --> ESP32_S3_BOX
    BUILD_WILLOW --> ESP32_S3_BOX_3
    BUILD_WILLOW --> ESP32_S3_BOX_LITE
```

Sources: [.github/workflows/meta.yml:1-107](), [.github/workflows/build-willow.yml:16-23]()

### Artifact Generation

The build pipeline generates multiple types of artifacts for different deployment scenarios:

| Artifact Type | Filename Pattern | Purpose | Build Stage |
|---------------|------------------|---------|-------------|
| OTA Firmware | `willow-ota-{DEVICE}.bin` | Over-the-air updates | `cp willow.bin` |
| Distribution Image | `willow-dist.bin` | Full flash programming | `utils.sh dist` |
| Partition Table | `willow-partitions-{DEVICE}` | Flash layout | Build artifacts |
| Speech Models | `srmodels.bin` | Speech recognition data | Component build |
| Checksums | `*.sha256sum.txt` | Integrity verification | Post-build |

Sources: [.github/workflows/build-willow.yml:36-38](), [.github/workflows/build-willow.yml:76-83]()

### Release Management

For tagged releases, the CI system automatically creates GitHub releases with all build artifacts:

```mermaid
graph LR
    subgraph "Release Triggers"
        TAG_PUSH["Git tag push"]
        REF_TYPE["github.ref_type == 'tag'"]
    end
    
    subgraph "Artifact Collection"
        DOWNLOAD_ARTIFACTS["Download all build artifacts"]
        CHECKSUM_MERGE["Merge SHA256 checksums"]
        ARTIFACT_PATTERN["Pattern: willow-dist-*, willow-ota-*"]
    end
    
    subgraph "Release Creation"
        RELEASE_ACTION["ncipollo/release-action"]
        PRERELEASE_CHECK["Prerelease detection<br/>alpha, beta, rc, delete"]
        GITHUB_RELEASE["GitHub Release<br/>with binaries"]
    end
    
    TAG_PUSH --> REF_TYPE
    REF_TYPE --> DOWNLOAD_ARTIFACTS
    DOWNLOAD_ARTIFACTS --> CHECKSUM_MERGE
    CHECKSUM_MERGE --> ARTIFACT_PATTERN
    ARTIFACT_PATTERN --> RELEASE_ACTION
    RELEASE_ACTION --> PRERELEASE_CHECK
    PRERELEASE_CHECK --> GITHUB_RELEASE
```

Sources: [.github/workflows/build-willow.yml:105-133]()

## Build System Integration

The build system integrates multiple ESP-IDF components and manages complex dependencies through CMake configuration and component registration.

### Compiler Configuration

The build system enforces strict compiler settings to maintain code quality:

- **Error Handling**: All warnings treated as errors via `CMAKE_C_FLAGS -Werror`
- **Component Registration**: Uses `idf_component_register()` for proper ESP-IDF integration
- **Conditional Compilation**: Ethernet support enabled via `CONFIG_WILLOW_ETHERNET`

### SPIFFS Integration

The build system automatically creates a SPIFFS partition image for user configuration storage:

```
spiffs_create_partition_image(user ../spiffs/user FLASH_IN_PROJECT)
```

This creates a SPIFFS filesystem image from the `spiffs/user` directory and includes it in the firmware build.

Sources: [main/CMakeLists.txt:28](), [main/CMakeLists.txt:30-31](), [main/CMakeLists.txt:1-3]()

---

