<!-- source: DeepWiki mcp.deepwiki.com · repo toverainc/willow · page 2 Getting Started · fetched 2026-11-25 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [speech_commands/generate_commands.py](speech_commands/generate_commands.py)
- [utils.sh](utils.sh)

</details>



This document provides a comprehensive guide for setting up the Willow development environment and performing basic build and deployment operations. It covers the containerized development workflow, essential build commands, and device flashing procedures required to get Willow running on ESP32-S3 hardware.

For detailed information about build system configuration and dependency management, see [Build Configuration](#8.1). For runtime configuration and device customization, see [Configuration System](#2.3).

## Development Workflow Overview

Willow uses a containerized development approach with Docker to ensure consistent build environments across different host systems. The entire development workflow is orchestrated through the `utils.sh` script, which provides unified commands for building, flashing, and managing the firmware.

### Development Environment Architecture

```mermaid
graph TB
    subgraph "Host System"
        HOST_REPO["Repository Clone<br/>willow/"]
        HOST_UTILS["utils.sh<br/>Host Commands"]
        HOST_SERIAL["Serial Port<br/>/dev/ttyACM0"]
    end
    
    subgraph "Docker Container"
        CONTAINER["willow:latest<br/>ESP-IDF v5.3.3"]
        CONTAINER_UTILS["utils.sh<br/>Container Commands"]
        BUILD_SYS["idf.py<br/>Build System"]
        DEPS["Dependencies<br/>esp-adf, esp-sr"]
    end
    
    subgraph "Target Device"
        ESP32["ESP32-S3<br/>Hardware"]
        FLASH_MEM["Flash Memory<br/>16MB"]
        PARTITIONS["Partitions<br/>bootloader, app, spiffs, nvs"]
    end
    
    HOST_REPO --> CONTAINER
    HOST_UTILS --> CONTAINER_UTILS
    CONTAINER_UTILS --> BUILD_SYS
    BUILD_SYS --> DEPS
    
    HOST_SERIAL --> ESP32
    CONTAINER --> HOST_SERIAL
    ESP32 --> FLASH_MEM
    FLASH_MEM --> PARTITIONS
```

Sources: [utils.sh:1-388](), [Dockerfile:1-36]()

## Environment Setup Process

The development environment setup follows a two-stage process: Docker container preparation and dependency installation within the container.

### Container and Dependency Setup

```mermaid
sequenceDiagram
    participant DEV as "Developer"
    participant HOST as "Host System"
    participant DOCKER as "Docker Engine"
    participant CONTAINER as "willow:latest"
    participant DEPS as "Dependencies"
    
    DEV->>HOST: "./utils.sh docker-build"
    HOST->>DOCKER: "docker build -t willow:latest ."
    DOCKER->>CONTAINER: "Create container with ESP-IDF v5.3.3"
    
    DEV->>HOST: "./utils.sh docker"
    HOST->>DOCKER: "docker run willow:latest"
    DOCKER->>CONTAINER: "Start interactive session"
    
    DEV->>CONTAINER: "./utils.sh install"
    CONTAINER->>DEPS: "git clone esp-adf"
    CONTAINER->>DEPS: "git checkout v2.7"
    CONTAINER->>DEPS: "git submodule update esp-adf-libs"
    CONTAINER->>CONTAINER: "idf.py set-target esp32s3"
    
    CONTAINER->>DEV: "Setup complete"
```

Sources: [utils.sh:230-237](), [utils.sh:309-313](), [utils.sh:145-160](), [Dockerfile:31-34]()

## Build and Deployment Pipeline

The build process involves several stages: configuration, compilation, and firmware generation. The deployment process handles device preparation, flashing, and serial monitoring.

### Build Process Flow

```mermaid
graph LR
    subgraph "Configuration Stage"
        SDKCONFIG["sdkconfig<br/>Build Configuration"]
        MENUCONFIG["idf.py menuconfig<br/>Configuration UI"]
    end
    
    subgraph "Build Stage"
        BUILD_CMD["utils.sh build<br/>Main Build Command"]
        SPEECH_GEN["generate_speech_commands()<br/>MultiNet Commands"]
        IDF_BUILD["idf.py build<br/>ESP-IDF Compilation"]
    end
    
    subgraph "Output Artifacts"
        ELF_FILE["willow.elf<br/>Executable"]
        BIN_FILES["Partition Binaries<br/>bootloader.bin, app.bin"]
        FLASH_ARGS["flash_args<br/>Flashing Parameters"]
        DIST_BIN["willow-dist.bin<br/>Combined Image"]
    end
    
    SDKCONFIG --> BUILD_CMD
    MENUCONFIG --> SDKCONFIG
    BUILD_CMD --> SPEECH_GEN
    BUILD_CMD --> IDF_BUILD
    IDF_BUILD --> ELF_FILE
    IDF_BUILD --> BIN_FILES
    IDF_BUILD --> FLASH_ARGS
    BIN_FILES --> DIST_BIN
```

Sources: [utils.sh:217-228](), [utils.sh:120-129](), [utils.sh:187-194](), [speech_commands/generate_commands.py:1-112]()

## Essential Commands

The `utils.sh` script provides a comprehensive set of commands for different development tasks. Commands are categorized by whether they run on the host system or within the Docker container.

### Command Categories

| Command Category | Location | Purpose | Key Commands |
|------------------|----------|---------|--------------|
| Container Management | Host | Docker operations | `docker-build`, `docker` |
| Environment Setup | Container | Dependencies and configuration | `install`, `config`, `reinstall` |
| Build Operations | Container | Compilation and artifact generation | `build`, `clean`, `fullclean`, `dist` |
| Device Operations | Host | Flashing and monitoring | `erase-flash`, `flash`, `monitor` |
| Development Tools | Both | Debugging and utilities | `clang-format`, `addr2line`, `torture` |

Sources: [utils.sh:197-388]()

### Device Flashing Workflow

```mermaid
sequenceDiagram
    participant DEV as "Developer"
    participant HOST as "Host utils.sh"
    participant ESPTOOL as "esptool.py"
    participant DEVICE as "ESP32-S3"
    participant SERIAL as "Serial Monitor"
    
    DEV->>HOST: "PORT=/dev/ttyACM0 ./utils.sh erase-flash"
    HOST->>ESPTOOL: "esptool.py --chip esp32s3 erase_flash"
    ESPTOOL->>DEVICE: "Erase flash memory"
    HOST->>HOST: "add_flag('erase-flash')"
    
    DEV->>HOST: "PORT=/dev/ttyACM0 ./utils.sh flash"
    HOST->>HOST: "check_flag('erase-flash')"
    HOST->>ESPTOOL: "esptool.py write_flash @flash_args"
    ESPTOOL->>DEVICE: "Write firmware partitions"
    HOST->>SERIAL: "tio -b 2000000 /dev/ttyACM0"
    SERIAL->>DEV: "Device boot logs and console"
```

Sources: [utils.sh:283-289](), [utils.sh:239-249](), [utils.sh:84-86]()

## Configuration System Integration

The build system integrates multiple configuration sources to customize Willow for specific deployments and hardware configurations.

### Configuration Sources and Build Integration

```mermaid
graph TB
    subgraph "Configuration Inputs"
        KCONFIG["Kconfig Files<br/>ESP-IDF Configuration"]
        SDKCONFIG_FILE["sdkconfig<br/>Build-time Settings"]
        ENV_FILE[".env<br/>Local Overrides"]
        RUNTIME_JSON["willow.json<br/>Runtime Configuration"]
    end
    
    subgraph "Build-time Processing"
        UTILS_SH["utils.sh<br/>Build Orchestrator"]
        CONFIG_EXTRACT["Configuration Extraction<br/>grep CONFIG_* sdkconfig"]
        NVS_GEN["generate_nvs()<br/>NVS Partition Creation"]
        SPEECH_GEN["generate_speech_commands()<br/>MultiNet Commands"]
    end
    
    subgraph "Build Outputs"
        NVS_CSV["nvs.csv<br/>Key-Value Configuration"]
        NVS_BIN["nvs.bin<br/>NVS Partition"]
        COMMANDS_TXT["commands_en.txt<br/>Speech Commands"]
        GENERATED_H["generated_cmd_multinet.h<br/>Command Headers"]
    end
    
    SDKCONFIG_FILE --> CONFIG_EXTRACT
    ENV_FILE --> UTILS_SH
    KCONFIG --> SDKCONFIG_FILE
    
    CONFIG_EXTRACT --> NVS_GEN
    RUNTIME_JSON --> SPEECH_GEN
    
    NVS_GEN --> NVS_CSV
    NVS_CSV --> NVS_BIN
    SPEECH_GEN --> COMMANDS_TXT
    SPEECH_GEN --> GENERATED_H
```

Sources: [utils.sh:131-143](), [utils.sh:33-37](), [speech_commands/generate_commands.py:19-29](), [speech_commands/generate_commands.py:64-77]()

## Development Environment Variables

Key environment variables control the build and deployment process. These can be set in the shell environment or in a local `.env` file for persistent configuration.

### Core Environment Variables

| Variable | Default Value | Purpose | Usage Context |
|----------|---------------|---------|---------------|
| `WILLOW_PATH` | Auto-detected | Repository root directory | All operations |
| `PLATFORM` | `esp32s3` | Target ESP32 chip family | Build and flash operations |
| `FLASH_BAUD` | `2000000` | Serial flash baud rate | Device flashing |
| `CONSOLE_BAUD` | `2000000` | Serial console baud rate | Device monitoring |
| `DOCKER_IMAGE` | `willow:latest` | Docker container image name | Container operations |
| `ADF_PATH` | `$WILLOW_PATH/deps/esp-adf` | ESP Audio Development Framework path | Build dependencies |
| `PORT` | Not set | Serial device path (e.g., `/dev/ttyACM0`) | Device operations |

Sources: [utils.sh:4-16](), [utils.sh:33-37](), [utils.sh:42-60]()

## Quick Start Procedure

For developers new to Willow, follow this sequence to get a working development environment:

1. **Clone and prepare repository:**
   ```bash
   git clone https://github.com/toverainc/willow.git
   cd willow
   ```

2. **Build development container:**
   ```bash
   ./utils.sh docker-build
   ```

3. **Enter container and install dependencies:**
   ```bash
   ./utils.sh docker
   ./utils.sh install
   ```

4. **Configure for your environment:**
   ```bash
   ./utils.sh config
   # Navigate to Willow Configuration section in menuconfig
   ```

5. **Build firmware:**
   ```bash
   ./utils.sh build
   ```

6. **Flash to device (from host):**
   ```bash
   exit  # Exit container
   PORT=/dev/ttyACM0 ./utils.sh erase-flash
   PORT=/dev/ttyACM0 ./utils.sh flash
   ```

Sources: [utils.sh:309-313](), [utils.sh:199-203](), [utils.sh:217-228](), [utils.sh:283-289](), [utils.sh:239-249]()

---

