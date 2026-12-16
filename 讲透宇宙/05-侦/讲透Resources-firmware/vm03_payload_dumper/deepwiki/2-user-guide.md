<!-- source: DeepWiki mcp.deepwiki.com · repo vm03/payload_dumper · page 2 User Guide · fetched 2026-11-16 -->

# User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides comprehensive instructions for using the payload_dumper tool to extract partition images from Android and ChromeOS OTA (Over-The-Air) update payloads. The guide covers installation, configuration, and usage patterns for both full and incremental OTA processing workflows.

For technical details about the internal architecture and processing engine, see [Core Architecture](#3). For deployment and containerization information, see [Deployment](#5).

## Purpose and Scope

The payload_dumper tool processes `payload.bin` files contained within OTA update packages, extracting individual partition images such as `system.img`, `boot.img`, and `vendor.img`. This tool supports both full OTA updates (complete system images) and incremental OTA updates (differential patches requiring base images).

## System Requirements

### Native Python Environment

| Requirement | Specification |
|-------------|---------------|
| Python Version | Python 3.6 or later |
| Package Manager | pip |
| Core Dependencies | Protocol Buffers for Python |

### Hardware Requirements

- Sufficient disk space for extracted images (typically 2-8 GB per partition)
- RAM proportional to payload size (recommended 4GB+ for large payloads)

Sources: [README.md:4-7]()

## Installation Methods

### Method 1: Native Python Installation

#### Step 1: Download Required Files
Download the following files from the repository:
- `payload_dumper.py` - Main processing script
- `update_metadata_pb2.py` - Protocol buffer definitions  
- `requirements.txt` - Python dependencies

#### Step 2: Install Dependencies
```bash
python -m pip install -r requirements.txt
```

#### Step 3: Prepare Input Files
Extract your OTA zip package and place `payload.bin` in the same directory as the downloaded files.

Sources: [README.md:26-31]()

### Method 2: Docker Container (Recommended)

#### Using Pre-built Image
```bash
docker run --rm -v "${PWD}":/data -it vm03/payload_dumper /data/payload.bin --out /data
```

#### Building Local Image
```bash
# Build the container image
docker build -t payload_dumper .

# Execute with volume mount
docker run --rm -v "${PWD}":/data -it payload_dumper /data/payload.bin --out /data
```

Sources: [README.md:10-22]()

## Usage Workflows

### Full OTA Processing Workflow

```mermaid
flowchart TD
    START["User starts with OTA zip package"]
    EXTRACT["Extract payload.bin from OTA zip"]
    SETUP["Setup payload_dumper environment"]
    EXECUTE["Execute: python payload_dumper.py payload.bin"]
    PARSE["payload_dumper.py parses DeltaArchiveManifest"]
    PROCESS["Process REPLACE operations for each partition"]
    OUTPUT["Extract partition images to output/ directory"]
    
    START --> EXTRACT
    EXTRACT --> SETUP
    SETUP --> EXECUTE
    EXECUTE --> PARSE
    PARSE --> PROCESS
    PROCESS --> OUTPUT
```

**Basic Command:**
```bash
python payload_dumper.py payload.bin
```

This command processes a full OTA payload and extracts all partition images to the `output/` directory.

Sources: [README.md:33-36]()

### Incremental OTA Processing Workflow

```mermaid
flowchart TD
    START["User starts with incremental OTA"]
    PREPARE["Prepare old/ directory with base images"]
    COPY["Copy original images: boot.img, system.img, etc."]
    EXECUTE["Execute: python payload_dumper.py --diff payload.bin"]
    PARSE["Parse manifest for SOURCE_COPY and BSDIFF operations"]
    APPLY["Apply differential operations using base images"]
    OUTPUT["Generate updated images in output/ directory"]
    
    START --> PREPARE
    PREPARE --> COPY
    COPY --> EXECUTE
    EXECUTE --> PARSE
    PARSE --> APPLY
    APPLY --> OUTPUT
```

**Preparation Steps:**
1. Create `old/` directory in the working directory
2. Copy base partition images with correct naming: `boot.img`, `system.img`, `vendor.img`, etc.
3. Execute differential processing command

**Differential Command:**
```bash
python payload_dumper.py --diff payload.bin
```

Sources: [README.md:38-42]()

## Command-Line Interface

### Core Function Mapping

```mermaid
graph LR
    CLI["Command Line Arguments"]
    MAIN["main() function"]
    OPEN["open_payload_file()"]
    PARSE["Parse DeltaArchiveManifest"]
    DUMP["dump_part() for each partition"]
    OPERATIONS["data_for_op() operation processing"]
    
    CLI --> MAIN
    MAIN --> OPEN
    OPEN --> PARSE
    PARSE --> DUMP
    DUMP --> OPERATIONS
```

### Argument Structure

| Argument | Purpose | Default |
|----------|---------|---------|
| `payload_file` | Path to payload.bin file | Required |
| `--diff` | Enable incremental processing mode | Disabled |
| `--out` | Output directory for extracted images | `output/` |

Sources: [payload_dumper.py]() (main function)

## Directory Structure and File Organization

### Input Directory Layout
```
project/
├── payload_dumper.py
├── update_metadata_pb2.py
├── requirements.txt
├── payload.bin              # OTA payload file
└── old/                     # Base images for incremental updates
    ├── boot.img
    ├── system.img
    └── vendor.img
```

### Output Directory Layout
```
project/
└── output/                  # Extracted partition images
    ├── boot.img
    ├── system.img
    ├── vendor.img
    ├── recovery.img
    └── [additional partitions].img
```

### Processing Flow by Directory

```mermaid
flowchart LR
    INPUT["Input Files"]
    OLD["old/ directory"]
    PAYLOAD["payload.bin"]
    PROCESSOR["payload_dumper.py"]
    OUTPUT["output/ directory"]
    IMAGES["Partition Images"]
    
    PAYLOAD --> PROCESSOR
    OLD --> PROCESSOR
    INPUT --> PROCESSOR
    PROCESSOR --> OUTPUT
    OUTPUT --> IMAGES
```

Sources: [README.md:29](), [README.md:40]()

## Operation Types and Processing

### Full OTA Operations
- **REPLACE**: Direct partition replacement with optional compression
- **ZERO**: Zero-fill operations for empty blocks
- **DISCARD**: Block discard operations

### Incremental OTA Operations  
- **SOURCE_COPY**: Copy blocks from base image
- **BSDIFF**: Binary differential patches applied to base image
- **Combined Operations**: Chains of operations for complex updates

### Compression Support
The tool automatically handles multiple compression formats:
- Brotli compression
- LZMA/XZ compression  
- Bzip2 compression
- Zstandard compression

Sources: [payload_dumper.py]() (data_for_op function), [requirements.txt]()

## Troubleshooting Common Issues

### Missing Dependencies
**Error:** `ModuleNotFoundError: No module named 'google.protobuf'`
**Solution:** Install required dependencies:
```bash
pip install -r requirements.txt
```

### Incremental OTA Failures
**Error:** Operation requires base image but old/ directory is empty
**Solution:** Ensure base images are properly placed in `old/` directory with correct filenames

### Insufficient Disk Space
**Error:** OSError during image extraction
**Solution:** Verify sufficient disk space (typically 4-10GB required)

### Docker Permission Issues
**Error:** Permission denied accessing mounted volumes
**Solution:** Ensure proper volume mount permissions:
```bash
docker run --rm -v "${PWD}":/data -it --user $(id -u):$(id -g) vm03/payload_dumper /data/payload.bin --out /data
```

Sources: [README.md:6-7](), [README.md:38-42]()

---

