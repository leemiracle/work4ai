<!-- source: DeepWiki mcp.deepwiki.com · repo SteamRE/SteamKit · page 5 Content Delivery · fetched 2026-11-16 -->

# Content Delivery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SteamKit2/SteamKit2/.editorconfig](SteamKit2/SteamKit2/.editorconfig)
- [SteamKit2/SteamKit2/Steam/CDN/Client.cs](SteamKit2/SteamKit2/Steam/CDN/Client.cs)
- [SteamKit2/SteamKit2/Steam/CDN/ClientLancache.cs](SteamKit2/SteamKit2/Steam/CDN/ClientLancache.cs)
- [SteamKit2/SteamKit2/Types/DepotManifest.cs](SteamKit2/SteamKit2/Types/DepotManifest.cs)
- [SteamKit2/SteamKit2/Types/Manifest.cs](SteamKit2/SteamKit2/Types/Manifest.cs)
- [SteamKit2/SteamKit2/Util/Utils.cs](SteamKit2/SteamKit2/Util/Utils.cs)
- [SteamKit2/Tests/CDNClientFacts.cs](SteamKit2/Tests/CDNClientFacts.cs)
- [SteamKit2/Tests/DepotManifestFacts.cs](SteamKit2/Tests/DepotManifestFacts.cs)
- [SteamKit2/Tests/Files/depot_440_1118032470228587934.manifest](SteamKit2/Tests/Files/depot_440_1118032470228587934.manifest)
- [SteamKit2/Tests/Files/depot_440_1118032470228587934_decrypted.manifest](SteamKit2/Tests/Files/depot_440_1118032470228587934_decrypted.manifest)
- [SteamKit2/Tests/Files/depot_440_1118032470228587934_v4.manifest](SteamKit2/Tests/Files/depot_440_1118032470228587934_v4.manifest)

</details>



The Content Delivery system in SteamKit2 provides functionality for downloading game content from Steam's Content Delivery Network (CDN). This includes methods for retrieving depot manifests, downloading content chunks, and managing authentication with CDN servers.

## System Overview

The Content Delivery system consists of several components that work together to download game content from Steam's servers. The `CDN.Client` interacts with the `SteamContent` handler and `ContentServerDirectoryService` to discover servers and authorize downloads.

```mermaid
graph TD
    subgraph "Content Delivery System"
        CDNClient["CDN.Client"]
        Server["CDN.Server"]
        DepotManifest["DepotManifest"]
        ContentServerDirectoryService["ContentServerDirectoryService"]
        SteamContent["SteamContent Handler"]
    end

    subgraph "Authentication Flow"
        SteamContent --> |"Gets auth tokens"| GetCDNAuthToken["GetCDNAuthToken()"]
        SteamApps["SteamApps Handler"] --> |"Gets decryption keys"| GetDepotKey["GetDepotDecryptionKey()"]
    end

    subgraph "Server Discovery"
        ContentServerDirectoryService --> |"Discovers CDN servers"| LoadServers["LoadAsync()"]
        SteamContent --> |"Alternative server discovery"| GetServersForSteamPipe["GetServersForSteamPipe()"]
    end

    subgraph "Content Download"
        CDNClient --> |"Downloads manifests"| DownloadManifest["DownloadManifestAsync()"]
        CDNClient --> |"Downloads chunks"| DownloadChunk["DownloadDepotChunkAsync()"]
        DownloadManifest --> DepotManifest
        DepotManifest --> |"Contains"| ChunkList["List of ChunkData"]
        ChunkList --> DownloadChunk
    end
```

Sources:
- [SteamKit2/SteamKit2/Steam/CDN/Client.cs:19-43]()
- [SteamKit2/SteamKit2/Types/DepotManifest.cs:23-187]()

## Core Components

### CDN Client

The `CDN.Client` class is the main entry point for downloading content from Steam's CDN servers. It utilizes an `HttpClient` provided by the `SteamConfiguration` to perform requests. For details, see [CDN Client](#5.1).

```mermaid
classDiagram
    class Client {
        -HttpClient httpClient
        +static TimeSpan RequestTimeout
        +static TimeSpan ResponseBodyTimeout
        +static bool UseLancacheServer
        +Client(SteamClient steamClient)
        +DownloadManifestAsync()
        +DownloadDepotChunkAsync()
    }
```

The client handles:
- **Manifest Downloads**: Retrieves the `DepotManifest` containing file and chunk metadata [SteamKit2/SteamKit2/Steam/CDN/Client.cs:70-173]().
- **Chunk Downloads**: Retrieves individual content chunks, supporting decryption and decompression [SteamKit2/SteamKit2/Steam/CDN/Client.cs:203-328]().
- **Compression Support**: Handles Zstd and LZMA compressed content.

Sources:
- [SteamKit2/SteamKit2/Steam/CDN/Client.cs:19-51]()

### Depot Manifests and Chunks

The `DepotManifest` class represents the metadata for a specific version of a depot. It organizes content into `FileData` and `ChunkData` objects. For details, see [Depot Manifests and Chunks](#5.2).

| Class | Purpose | Key Members |
| :--- | :--- | :--- |
| `DepotManifest` | Root manifest container | `DepotID`, `ManifestGID`, `Files` |
| `FileData` | Metadata for a single file | `FileName`, `TotalSize`, `Chunks` |
| `ChunkData` | Metadata for a file fragment | `ChunkID` (SHA-1), `Checksum` (Adler32), `CompressedLength` |

Manifests support both modern Protobuf-based formats and legacy binary formats (v4) [SteamKit2/SteamKit2/Types/Manifest.cs:85-164](). Filenames within these manifests are often encrypted and require a depot-specific key to decrypt [SteamKit2/SteamKit2/Types/DepotManifest.cs:162-162]().

Sources:
- [SteamKit2/SteamKit2/Types/DepotManifest.cs:23-155]()
- [SteamKit2/SteamKit2/Types/Manifest.cs:17-82]()

## Content Delivery Process

The high-level workflow for retrieving content involves:

1.  **Server Discovery**: Using `ContentServerDirectoryService` or `SteamContent` to find valid `CDN.Server` endpoints.
2.  **Authorization**: Fetching a `CDNAuthToken` for the specific depot and host.
3.  **Manifest Retrieval**: Calling `DownloadManifestAsync` to get the list of files and their constituent chunks [SteamKit2/SteamKit2/Steam/CDN/Client.cs:70-86]().
4.  **Content Retrieval**: Iterating through `ChunkData` and calling `DownloadDepotChunkAsync` to fill local buffers [SteamKit2/SteamKit2/Steam/CDN/Client.cs:203-221]().

### Lancache Support

SteamKit2 includes specialized support for **Lancache**, allowing the client to route downloads through a local network cache if detected [SteamKit2/SteamKit2/Steam/CDN/ClientLancache.cs:20-45](). It identifies Lancache instances by checking if `lancache.steamcontent.com` resolves to a private IP address (RFC1918) [SteamKit2/SteamKit2/Steam/CDN/ClientLancache.cs:52-85]().

Sources:
- [SteamKit2/SteamKit2/Steam/CDN/ClientLancache.cs:15-45]()
- [SteamKit2/Tests/CDNClientFacts.cs:122-147]()

## Error Handling and Validation

The system performs extensive validation during the delivery process:
- **Checksum Verification**: Validates downloaded chunks against the Adler32 checksum stored in the manifest [SteamKit2/SteamKit2/Types/DepotManifest.cs:45-45]().
- **Size Validation**: Ensures the downloaded manifest size matches the `Content-Length` header [SteamKit2/SteamKit2/Steam/CDN/Client.cs:128-131]().
- **Timeout Management**: Uses `RequestTimeout` (default 10s) and `ResponseBodyTimeout` (default 60s) to prevent hanging requests [SteamKit2/SteamKit2/Steam/CDN/Client.cs:25-30]().

Sources:
- [SteamKit2/SteamKit2/Steam/CDN/Client.cs:88-100]()
- [SteamKit2/Tests/CDNClientFacts.cs:16-31]()

---

