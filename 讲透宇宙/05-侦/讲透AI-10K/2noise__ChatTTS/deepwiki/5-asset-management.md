<!-- source: DeepWiki mcp.deepwiki.com · repo 2noise/ChatTTS · page 5 Asset Management · fetched 2026-11-19 -->

# Asset Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/checksum.yml](.github/workflows/checksum.yml)
- [ChatTTS/res/sha256_map.json](ChatTTS/res/sha256_map.json)
- [ChatTTS/utils/dl.py](ChatTTS/utils/dl.py)
- [tools/checksum/tmpl.go](tools/checksum/tmpl.go)

</details>



## Purpose and Scope

This document details how ChatTTS manages model assets - how they are downloaded, verified, stored, and loaded into the system. Asset management is a critical component that ensures the integrity and proper functioning of all models required for text-to-speech synthesis.

This page covers:
- Asset structure and organization
- File integrity verification via SHA256 checksums
- Asset downloading mechanisms
- Cross-platform compatibility

## Asset Structure

ChatTTS requires several model files to function properly. These files are organized in a specific directory structure.

```mermaid
flowchart TD
    Root["ChatTTS Root Directory"] --> AssetDir["asset/"]
    AssetDir --> CoreModels["Core Models"]
    AssetDir --> GPTDir["gpt/"]
    AssetDir --> TokenizerDir["tokenizer/"]
    
    CoreModels --> Decoder["Decoder.safetensors"]
    CoreModels --> DVAE["DVAE.safetensors"]
    CoreModels --> Embed["Embed.safetensors"]
    CoreModels --> Vocos["Vocos.safetensors"]
    
    GPTDir --> GPTConfig["config.json"]
    GPTDir --> GPTModel["model.safetensors"]
    
    TokenizerDir --> TokenMap["special_tokens_map.json"]
    TokenizerDir --> TokenConfig["tokenizer_config.json"]
    TokenizerDir --> Tokenizer["tokenizer.json"]
```

Sources: [tools/checksum/tmpl.go:1-15](), [ChatTTS/utils/dl.py:69-108]()

Each of these files serves a specific purpose in the TTS pipeline:

| Asset File | Purpose |
|------------|---------|
| `Decoder.safetensors` | Audio decoding model |
| `DVAE.safetensors` | Discrete Variational Autoencoder model |
| `Embed.safetensors` | Speaker embedding model |
| `Vocos.safetensors` | Neural vocoder for waveform generation |
| `gpt/config.json` | GPT model configuration |
| `gpt/model.safetensors` | GPT model weights for text-to-audio code generation |
| `tokenizer/*.json` | Text tokenization components |

## Asset Verification System

ChatTTS implements a robust verification system to ensure all asset files are authentic and uncorrupted. This is done through SHA256 hash verification.

```mermaid
flowchart TD
    AssetRequest["Asset Request"] --> CheckExists{"File\nExists?"}
    
    CheckExists -->|"No"| DownloadNeeded["Download Required"]
    CheckExists -->|"Yes"| CalcHash["Calculate SHA256 Hash"]
    
    CalcHash --> CompareHash{"Hash\nMatches?"}
    
    CompareHash -->|"Yes"| AssetValid["Asset Valid"]
    CompareHash -->|"No"| HandleInvalid["Handle Invalid File"]
    
    HandleInvalid --> CreateBackup["Create .bak File"]
    HandleInvalid --> DeleteInvalid["Delete Invalid File"]
    HandleInvalid --> DownloadNeeded
    
    DownloadNeeded --> DownloadProcess["Download Process"]
    DownloadProcess --> CalcHash
```

Sources: [ChatTTS/utils/dl.py:12-43]()

### Hash Verification Process

The asset verification process involves several key functions:

1. `sha256()` - Calculates SHA256 hash using memory-mapped I/O for efficiency
2. `check_model()` - Verifies individual model files against expected hash
3. `check_folder()` - Checks all files in a specific directory
4. `check_all_assets()` - Orchestrates verification of all asset files

When a hash mismatch is detected, the system can:
- Create a backup of the invalid file with `.bak` extension
- Remove the invalid file
- Trigger a re-download of the correct file

The expected hashes are stored in a JSON map:

```mermaid
classDiagram
    class SHA256Map {
        +String sha256_asset_Decoder_safetensors
        +String sha256_asset_DVAE_safetensors
        +String sha256_asset_Embed_safetensors
        +String sha256_asset_Vocos_safetensors
        +String sha256_asset_gpt_config_json
        +String sha256_asset_gpt_model_safetensors
        +String sha256_asset_tokenizer_special_tokens_map_json
        +String sha256_asset_tokenizer_tokenizer_config_json
        +String sha256_asset_tokenizer_tokenizer_json
    }
```

Sources: [ChatTTS/res/sha256_map.json:1-13](), [ChatTTS/utils/dl.py:19-43]()

## Asset Download System

When assets are missing or corrupted, ChatTTS provides a download system to retrieve the correct files.

```mermaid
flowchart TD
    Start["download_all_assets()"] --> DetectPlatform["Detect OS & Architecture"]
    DetectPlatform --> DownloadTool["Download RVC-Models-Downloader"]
    
    DownloadTool --> PrimarySource{"Primary Source\nAvailable?"}
    
    PrimarySource -->|"Yes"| PrimaryDownload["Download from GitHub"]
    PrimarySource -->|"No"| FallbackDownload["Download from Fallback Server"]
    
    PrimaryDownload & FallbackDownload --> ExtractTool["Extract Downloader Tool"]
    ExtractTool --> ExecuteTool["Execute Downloader\nto Fetch Assets"]
    
    subgraph "Archive Handling"
        direction TB
        ArchiveType{"Archive Type?"}
        ArchiveType -->|".tar.gz"| ExtractTarGz["Extract .tar.gz"]
        ArchiveType -->|".zip"| ExtractZip["Extract .zip"]
    end
```

Sources: [ChatTTS/utils/dl.py:114-222]()

### Download Process

The asset download process follows these steps:

1. Detect the operating system and CPU architecture
2. Download the appropriate version of the RVC-Models-Downloader tool
3. Extract the tool and set appropriate permissions
4. Execute the tool to download all ChatTTS assets
5. In case of primary source failure, fall back to alternate sources

The system supports various archive formats:
- `.tar.gz` files (typically for Linux/macOS)
- `.zip` files (typically for Windows)

### Cross-Platform Support

The download system has built-in support for various platforms:

| Architecture | Platform Support |
|--------------|------------------|
| arm64/aarch64 | ARM-based devices (Apple Silicon, ARM Linux) |
| x86/i386/i686 | 32-bit x86 systems |
| x86_64/amd64 | 64-bit x86 systems |
| Windows | Uses .zip archives and .exe executable |
| Linux/macOS | Uses .tar.gz archives with executable permissions |

Sources: [ChatTTS/utils/dl.py:154-177]()

## GitHub Workflow for Checksum Management

ChatTTS maintains the integrity of its asset verification system through an automated GitHub workflow.

```mermaid
flowchart TD
    Trigger["Manual Workflow Trigger"] --> Setup["Setup Go Environment"]
    Setup --> DownloadTool["Run RVC-Models-Downloader"]
    DownloadTool --> CalculateChecksums["Calculate SHA256 Checksums"]
    CalculateChecksums --> CommitChanges["Commit Changes"]
    CommitChanges --> CreatePR["Create Pull Request"]
```

Sources: [.github/workflows/checksum.yml:1-44]()

This workflow:
1. Downloads all model assets using the RVC-Models-Downloader tool
2. Calculates SHA256 checksums for all assets
3. Updates the SHA256 map in the repository
4. Creates a pull request with the updated checksums

This ensures that the expected checksums in the codebase always match the latest official model files.

## Integration with ChatTTS Core

The asset management system integrates with the core ChatTTS system as follows:

```mermaid
sequenceDiagram
    participant User as "User"
    participant Chat as "ChatTTS.Chat"
    participant AssetManager as "Asset Management"
    participant Models as "Models"
    
    User->>Chat: Initialize
    Chat->>AssetManager: check_all_assets()
    
    alt Assets Valid
        AssetManager->>Chat: Assets Verified
        Chat->>Models: Load Models
        Models->>Chat: Models Ready
        Chat->>User: ChatTTS Ready
    else Assets Invalid or Missing
        AssetManager->>AssetManager: download_all_assets()
        AssetManager->>Chat: Assets Downloaded
        Chat->>Models: Load Models
        Models->>Chat: Models Ready
        Chat->>User: ChatTTS Ready
    end
    
    User->>Chat: Perform TTS
    Chat->>Models: Access Models
    Models->>Chat: Generate Speech
    Chat->>User: Audio Output
```

Sources: [ChatTTS/utils/dl.py:66-111]()

When the ChatTTS system initializes, it first checks if all required assets are present and valid. If any assets are missing or corrupted, the system automatically downloads the correct files before proceeding with model loading.

## Best Practices

For developers working with ChatTTS, here are some best practices for asset management:

1. **Never modify model files directly** - This will cause checksum verification failures.
2. **Use the built-in verification system** - Call `check_all_assets()` before attempting to load models.
3. **Keep backups of custom models** - If using custom models, maintain backups as the verification system may replace them.
4. **Clean up .bak files** - These are created when invalid files are detected and can be safely removed once proper files are in place.

---

