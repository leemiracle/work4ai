<!-- source: DeepWiki mcp.deepwiki.com · repo vm03/payload_dumper · page 3 Core Architecture · fetched 2026-11-16 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [payload_dumper.py](payload_dumper.py)
- [update_metadata_pb2.py](update_metadata_pb2.py)

</details>



This document provides a technical deep-dive into the internal architecture and design of the payload_dumper system. It covers the system's modular design, data flow patterns, and core processing components that enable extraction of partition images from OTA update payloads.

For information about using the system, see [User Guide](#2). For details about specific implementation components, see [Processing Engine](#3.1) and [Data Structures](#3.2).

## System Overview

The payload_dumper architecture follows a pipeline-based design where OTA payload files are processed through multiple stages to extract individual partition images. The system is built around a single-threaded processing model with strong abstraction layers for input handling and operation execution.

```mermaid
graph TB
    subgraph "Input Layer"
        local_files[LocalFile]
        remote_urls[RemoteURL] 
        zip_archives[ZipArchive]
    end
    
    subgraph "Abstraction Layer"
        open_payload_file["open_payload_file()"]
    end
    
    subgraph "Processing Core"
        main_controller["main()"]
        header_parser["Header Parser"]
        manifest_parser["Manifest Parser"]
        partition_processor["dump_part()"]
        operation_executor["data_for_op()"]
    end
    
    subgraph "Protocol Buffer Layer"
        delta_archive_manifest["DeltaArchiveManifest"]
        partition_update["PartitionUpdate"]
        install_operation["InstallOperation"]
    end
    
    subgraph "Output Layer"
        partition_images["Partition Images"]
    end
    
    local_files --> open_payload_file
    remote_urls --> open_payload_file
    zip_archives --> open_payload_file
    
    open_payload_file --> main_controller
    main_controller --> header_parser
    header_parser --> manifest_parser
    manifest_parser --> delta_archive_manifest
    delta_archive_manifest --> partition_processor
    partition_processor --> operation_executor
    operation_executor --> partition_images
    
    delta_archive_manifest --> partition_update
    partition_update --> install_operation
```

**Sources**: [payload_dumper.py:85-127](), [payload_dumper.py:225-282]()

## Input Abstraction Layer

The system provides a unified interface for handling diverse input sources through the `open_payload_file()` function. This abstraction layer transparently handles local files, remote URLs, and zip archives containing payload files.

```mermaid
flowchart TD
    subgraph "Input Sources"
        local_path["Local File Path"]
        http_url["HTTP/HTTPS URL"]
        s3_url["S3 URL"]
        gs_url["Google Cloud Storage URL"]
        zip_local["Local Zip Archive"]
        zip_remote["Remote Zip Archive"]
    end
    
    subgraph "Detection Logic"
        url_check["URL Detection<br/>startswith('http://', 'https://', 's3://', 'gs://')"]
        zip_check["zipfile.is_zipfile()"]
    end
    
    subgraph "Processing Handlers"
        fsspec_handler["fsspec.filesystem()"]
        zipfile_handler["zipfile.ZipFile()"]
        direct_handler["open(file_path, 'rb')"]
    end
    
    subgraph "Output"
        file_object["File-like Object"]
    end
    
    local_path --> url_check
    http_url --> url_check
    s3_url --> url_check
    gs_url --> url_check
    zip_local --> zip_check
    zip_remote --> zip_check
    
    url_check --> fsspec_handler
    zip_check --> zipfile_handler
    url_check --> direct_handler
    
    fsspec_handler --> file_object
    zipfile_handler --> file_object
    direct_handler --> file_object
```

**Sources**: [payload_dumper.py:85-127]()

## Payload Format and Header Processing

The system processes OTA payloads that follow the ChromeOS Update Engine format. The payload structure consists of a fixed header followed by a Protocol Buffer manifest and the actual partition data.

| Component | Size | Purpose |
|-----------|------|---------|
| Magic Header | 4 bytes | `b'CrAU'` format identifier |
| File Format Version | 8 bytes | Version number (must be 2) |
| Manifest Size | 8 bytes | Size of the manifest in bytes |
| Metadata Signature Size | 4 bytes | Size of metadata signature |
| Manifest | Variable | Protocol Buffer encoded manifest |
| Metadata Signature | Variable | Cryptographic signature |
| Partition Data | Variable | Compressed partition operations |

```mermaid
sequenceDiagram
    participant main as "main()"
    participant payload as "payload_file"
    participant parser as "Header Parser"
    participant manifest as "DeltaArchiveManifest"
    
    main->>payload: Read 4 bytes
    payload-->>main: b'CrAU'
    main->>parser: Verify magic header
    
    main->>payload: Read 8 bytes
    payload-->>main: file_format_version
    main->>parser: Verify version == 2
    
    main->>payload: Read 8 bytes
    payload-->>main: manifest_size
    
    main->>payload: Read 4 bytes
    payload-->>main: metadata_signature_size
    
    main->>payload: Read manifest_size bytes
    payload-->>main: manifest_data
    
    main->>manifest: ParseFromString(manifest_data)
    manifest-->>main: Parsed DeltaArchiveManifest
```

**Sources**: [payload_dumper.py:245-265]()

## Operation Processing Architecture

The core processing logic handles different types of operations that modify partition data. Each operation type represents a different strategy for reconstructing partition blocks.

```mermaid
graph TB
    subgraph "Operation Types"
        replace_ops["REPLACE Operations<br/>REPLACE, REPLACE_XZ, REPLACE_BZ, ZSTD"]
        copy_ops["Copy Operations<br/>SOURCE_COPY"]
        diff_ops["Differential Operations<br/>SOURCE_BSDIFF, BROTLI_BSDIFF"]
        zero_ops["Block Operations<br/>ZERO, DISCARD"]
    end
    
    subgraph "Data Processing"
        compression_layer["Compression Layer<br/>lzma, bz2, brotli, zstandard"]
        binary_diff["Binary Diff Engine<br/>bsdiff4, bsdf2_read_patch"]
        hash_verification["Hash Verification<br/>sha256 checksum"]
    end
    
    subgraph "File Operations"
        source_file["Source File I/O<br/>old_file.seek/read"]
        dest_file["Destination File I/O<br/>out_file.seek/write"]
        temp_buffer["Temporary Buffer<br/>io.BytesIO"]
    end
    
    replace_ops --> compression_layer
    copy_ops --> source_file
    diff_ops --> binary_diff
    zero_ops --> dest_file
    
    compression_layer --> hash_verification
    binary_diff --> temp_buffer
    hash_verification --> dest_file
    temp_buffer --> dest_file
    source_file --> dest_file
```

**Sources**: [payload_dumper.py:129-193]()

## Partition Processing Pipeline

Each partition is processed independently through a standardized pipeline that handles operation sequencing and file management.

```mermaid
flowchart TD
    subgraph "Partition Processing - dump_part()"
        partition_input["PartitionUpdate Object"]
        output_setup["Output File Creation<br/>'{out_dir}/{partition_name}.img'"]
        source_setup["Source File Setup<br/>'{old_dir}/{partition_name}.img'"]
        operation_loop["Operation Processing Loop"]
        cleanup["File Cleanup"]
    end
    
    subgraph "Operation Execution - data_for_op()"
        seek_data["payload_file.seek(data_offset + op.data_offset)"]
        read_data["payload_file.read(op.data_length)"]
        verify_hash["Hash Verification<br/>sha256 checksum"]
        execute_op["Execute Operation by Type"]
        write_output["Write to Output File"]
    end
    
    subgraph "Operation Types"
        replace_direct["REPLACE<br/>Direct write"]
        replace_compressed["REPLACE_XZ/BZ/ZSTD<br/>Decompress then write"]
        source_copy["SOURCE_COPY<br/>Copy from source"]
        binary_diff["BSDIFF Operations<br/>Apply binary patch"]
        zero_fill["ZERO<br/>Fill with zeros"]
    end
    
    partition_input --> output_setup
    output_setup --> source_setup
    source_setup --> operation_loop
    operation_loop --> seek_data
    seek_data --> read_data
    read_data --> verify_hash
    verify_hash --> execute_op
    execute_op --> replace_direct
    execute_op --> replace_compressed
    execute_op --> source_copy
    execute_op --> binary_diff
    execute_op --> zero_fill
    replace_direct --> write_output
    replace_compressed --> write_output
    source_copy --> write_output
    binary_diff --> write_output
    zero_fill --> write_output
    write_output --> operation_loop
    operation_loop --> cleanup
```

**Sources**: [payload_dumper.py:195-223](), [payload_dumper.py:129-193]()

## Protocol Buffer Schema Integration

The system relies heavily on Protocol Buffer definitions for parsing OTA metadata. The schema defines the hierarchical structure of update manifests and operation specifications.

```mermaid
classDiagram
    class DeltaArchiveManifest {
        +uint32 block_size
        +uint64 signatures_offset
        +uint64 signatures_size
        +uint32 minor_version
        +repeated PartitionUpdate partitions
        +int64 max_timestamp
        +DynamicPartitionMetadata dynamic_partition_metadata
        +bool partial_update
    }
    
    class PartitionUpdate {
        +string partition_name
        +bool run_postinstall
        +string postinstall_path
        +string filesystem_type
        +PartitionInfo old_partition_info
        +PartitionInfo new_partition_info
        +repeated InstallOperation operations
    }
    
    class InstallOperation {
        +Type type
        +uint64 data_offset
        +uint64 data_length
        +repeated Extent src_extents
        +uint64 src_length
        +repeated Extent dst_extents
        +uint64 dst_length
        +bytes data_sha256_hash
        +bytes src_sha256_hash
    }
    
    class Extent {
        +uint64 start_block
        +uint64 num_blocks
    }
    
    DeltaArchiveManifest ||--o{ PartitionUpdate
    PartitionUpdate ||--o{ InstallOperation
    InstallOperation ||--o{ Extent
```

**Sources**: [update_metadata_pb2.py:1-71]()

## Error Handling and Data Integrity

The system implements comprehensive error handling and data integrity verification throughout the processing pipeline.

| Verification Type | Implementation | Location |
|------------------|----------------|----------|
| Magic Header | `assert magic == b'CrAU'` | [payload_dumper.py:247]() |
| Format Version | `assert file_format_version == 2` | [payload_dumper.py:250]() |
| Operation Data Hash | `assert hashlib.sha256(data).digest() == op.data_sha256_hash` | [payload_dumper.py:134]() |
| Extent Contiguity | `verify_contiguous(exts)` | [payload_dumper.py:74-83]() |
| Differential Operation Support | Source file existence checks | [payload_dumper.py:155-166]() |

The system uses early termination with specific exit codes for different error conditions:
- Exit code -1: Unsupported operation type
- Exit code -2: SOURCE_COPY without differential support
- Exit code -3: BSDIFF without differential support

**Sources**: [payload_dumper.py:245-250](), [payload_dumper.py:133-134](), [payload_dumper.py:155-166](), [payload_dumper.py:189-191]()

---

