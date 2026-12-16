<!-- source: DeepWiki mcp.deepwiki.com · repo danielmiessler/Fabric · page 5 Content Processing Tools · fetched 2026-11-19 -->

# Content Processing Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/cli/cli.go](internal/cli/cli.go)
- [internal/cli/initialization.go](internal/cli/initialization.go)
- [internal/cli/tools.go](internal/cli/tools.go)
- [internal/tools/patterns_loader.go](internal/tools/patterns_loader.go)
- [internal/tools/patterns_loader_test.go](internal/tools/patterns_loader_test.go)
- [internal/tools/youtube/timestamp_test.go](internal/tools/youtube/timestamp_test.go)
- [internal/tools/youtube/youtube.go](internal/tools/youtube/youtube.go)

</details>



Fabric's content processing tools extract and transform non-text inputs into markdown text before AI model invocation. These tools operate as pre-processing plugins that populate the user message with extracted content from YouTube videos, web pages, audio files, PDFs, and Spotify podcasts.

Each tool is implemented as a plugin extending `plugins.PluginBase` [internal/tools/youtube/youtube.go:70-74]() and registered on the core registry architecture.

> **Related Pages:** AI model selection and chat processing ([Chat Processing and Message Flow](#4.7)), CLI flags ([Basic Usage and Flags](#2.1)), output handling ([Output Options and Notifications](#2.3)).

---

## Available Tools

| Tool | CLI Flags | Code Entry Point | External Dependencies |
|---|---|---|---|
| YouTube transcript/comments/metadata | `-y`, `--youtube`, `--transcript`, `--transcript-with-timestamps`, `--comments`, `--metadata`, `--playlist`, `--yt-dlp-args` | [internal/tools/youtube/youtube.go:68-82]() | `yt-dlp` binary, YouTube Data API v3 (optional for comments/metadata) |
| Web scraping (URL) | `-u`, `--scrape_url` | [internal/cli/tools.go:62-88]() | Jina AI API |
| Web search (question) | `-q`, `--scrape_question` | [internal/cli/tools.go:62-88]() | Jina AI API |
| Web search (Serply) | `--serply` | [internal/cli/tools.go:90-106]() | Serply API |
| Web search (Firecrawl) | `--firecrawl` | [internal/cli/tools.go:108-124]() | Firecrawl API |
| HTML readability filter | `--readability` | [internal/cli/cli.go:90-96]() | `go-readability` library via `converter.HtmlReadability` |
| Audio/video transcription | `--transcribe-file`, `--transcribe-model`, `--split-media-file` | [internal/cli/cli.go:82-88]() | OpenAI Whisper API, `ffmpeg` (for files >25MB) |
| Spotify episode metadata | `--spotify` | [internal/cli/tools.go:126-144]() | Spotify Web API (OAuth2) |
| PDF to Markdown (Web UI) | File attachment in web interface | `web/src/lib/services/PdfConversionService.ts:1-50` | `@firecrawl/pdf-inspector-wasm` |

**Child Pages:**

- **[YouTube Integration](#5.1)** — Document YouTube transcript extraction, comment fetching, metadata retrieval, playlist processing using `yt-dlp`, and visual text extraction via FFmpeg and Tesseract OCR (`GrabVisual`). For details, see [YouTube Integration](#5.1).
- **[Web Scraping and Readability](#5.2)** — Document web scraping capabilities via Jina AI (`r.jina.ai`), Serply and Firecrawl search, HTML readability conversion using `go-readability`, and the `--scrape_url` flag. For details, see [Web Scraping and Readability](#5.2).
- **[PDF Processing](#5.3)** — Document PDF to Markdown conversion using the `@firecrawl/pdf-inspector-wasm` WASM worker in the web UI. Covers `PdfConversionService`, PDF type classification (`TextBased`, `Scanned`, `ImageBased`, `Mixed`), and worker crash recovery. For details, see [PDF Processing](#5.3).
- **[Audio and Video Transcription](#5.4)** — Document audio/video transcription using OpenAI Whisper API with automatic file splitting for large files via `ffmpeg`. Covers available models like `whisper-1`, `gpt-4o-transcribe`, and `gpt-4o-mini-transcribe`. For details, see [Audio and Video Transcription](#5.4).
- **[Spotify Integration](#5.5)** — Document Spotify integration for podcast and episode metadata retrieval using OAuth2 Client Credentials flow. For details, see [Spotify Integration](#5.5).

Sources: [internal/tools/youtube/youtube.go:68-82](), [internal/cli/tools.go:13-147]()

---

## CLI Pre-processing Pipeline

Content tools execute during the pre-processing phase in `Cli()` before the message is sent to the AI vendor. The CLI orchestrates YouTube, Jina, Serply, Firecrawl, and Spotify extractors, while transcription and HTML readability are handled directly in the CLI flow [internal/cli/tools.go:13-147]().

### Content Tool Execution Flow (Natural Language to Code Space)

```mermaid
flowchart TB
    subgraph NaturalLanguageInputs["Natural Language Flags and Inputs"]
        YTFlag["--youtube URL"]
        WebFlag["--scrape_url URL"]
        SearchFlag["--scrape_question query"]
        SerplyFlag["--serply query"]
        FirecrawlFlag["--firecrawl query"]
        AudioFlag["--transcribe-file path"]
        HTMLFlag["--readability + HTML"]
        SpotifyFlag["--spotify URL"]
    end

    subgraph CodeOrchestrator["Code Execution Entities"]
        TranscriptCall["cli.handleTranscription"]
        ReadabilityCall["converter.HtmlReadability"]
        ToolsCall["cli.handleToolProcessing"]
    end

    subgraph ToolMethods["Plugin Service Methods"]
        YouTubeProcess["processYoutubeVideo"]
        JinaScrape["Jina.ScrapeURL"]
        SerplySearch["Serply.Search"]
        FirecrawlSearch["Firecrawl.Search"]
        SpotifyGrabMetadata["Spotify.GrabMetadataForURL"]
    end

    subgraph FinalOutput["Message Assembly"]
        MessageTools["messageTools string"]
        FinalMessage["currentFlags.Message"]
    end

    AudioFlag --> TranscriptCall
    HTMLFlag --> ReadabilityCall
    YTFlag --> ToolsCall
    WebFlag --> ToolsCall
    SearchFlag --> ToolsCall
    SerplyFlag --> ToolsCall
    FirecrawlFlag --> ToolsCall
    SpotifyFlag --> ToolsCall

    TranscriptCall --> FinalMessage
    ReadabilityCall --> FinalMessage
    ToolsCall --> YouTubeProcess
    ToolsCall --> JinaScrape
    ToolsCall --> SerplySearch
    ToolsCall --> FirecrawlSearch
    ToolsCall --> SpotifyGrabMetadata
    
    YouTubeProcess --> MessageTools
    JinaScrape --> MessageTools
    SerplySearch --> MessageTools
    FirecrawlSearch --> MessageTools
    SpotifyGrabMetadata --> MessageTools
    
    MessageTools --> FinalMessage
```

Sources: [internal/cli/tools.go:13-147](), [internal/tools/youtube/youtube.go:141-147]()

---

## Tool Implementation Map

This diagram maps natural language feature names and CLI flags to their Go struct types and method implementations in the codebase, bridging natural language space to code entity space.

### Content Tool Code Entities Architecture

```mermaid
graph TB
    subgraph NaturalLanguageMapping["Feature Request Mapping"]
        NLYouTube["YouTube Feature Flags"]
        NLSerply["Serply Search Flag"]
        NLAudio["Audio Transcription Flag"]
        NLSpotify["Spotify Metadata Flag"]
    end

    subgraph YouTubeTool["internal/tools/youtube/youtube.go"]
        YouTubeStruct["youtube.YouTube struct"]
        GetVideoOrPlaylistId["GetVideoOrPlaylistId"]
        GrabTranscriptWithArgs["GrabTranscriptWithArgs"]
        GrabVisual["GrabVisual"]
        tryMethodYtDlp["tryMethodYtDlp"]
        GrabComments["GrabComments"]
        GrabMetadata["GrabMetadata"]
    end

    subgraph SerplyTool["internal/tools/serply/serply.go"]
        SerplyClient["serply.Client struct"]
        SerplySearch["Search"]
    end

    subgraph AudioTranscription["internal/plugins/ai/openai/openai_audio.go"]
        TranscribeFile["TranscribeFile"]
        splitAudioFile["splitAudioFile"]
        MaxAudioFileSize["MaxAudioFileSize"]
    end

    subgraph SpotifyTool["internal/tools/spotify/spotify.go"]
        SpotifyStruct["spotify.Spotify struct"]
        GrabMetadataForURL["GrabMetadataForURL"]
        ShowMetadata["ShowMetadata struct"]
        EpisodeMetadata["EpisodeMetadata struct"]
    end

    subgraph CLIOrchestration["internal/cli/"]
        handleToolProcessing["handleToolProcessing"]
        processYoutubeVideo["processYoutubeVideo"]
    end

    NLYouTube --> handleToolProcessing
    NLSerply --> handleToolProcessing
    NLAudio --> handleToolProcessing
    NLSpotify --> handleToolProcessing

    handleToolProcessing --> YouTubeStruct
    handleToolProcessing --> SerplyClient
    handleToolProcessing --> SpotifyStruct
    
    YouTubeStruct --> GetVideoOrPlaylistId
    processYoutubeVideo --> GrabTranscriptWithArgs
    processYoutubeVideo --> GrabVisual
    GrabTranscriptWithArgs --> tryMethodYtDlp
    processYoutubeVideo --> GrabComments
    processYoutubeVideo --> GrabMetadata
    
    SerplyClient --> SerplySearch

    TranscribeFile --> MaxAudioFileSize
    TranscribeFile --> splitAudioFile

    SpotifyStruct --> GrabMetadataForURL
    GrabMetadataForURL --> ShowMetadata
    GrabMetadataForURL --> EpisodeMetadata
```

Sources: [internal/tools/youtube/youtube.go:68-93](), [internal/cli/tools.go:13-147]()

---

## Tool Overviews and Child Page Links

### 5.1 YouTube Integration
Fabric extracts transcripts, comments, metadata, and visual text from YouTube videos and playlists using `yt-dlp` and the YouTube Data API v3. The `YouTube` struct [internal/tools/youtube/youtube.go:84-93]() manages the API key and `yt-dlp` arguments. Key functions include `GrabTranscript` [internal/tools/youtube/youtube.go:153-155]() for transcript extraction and video information retrieval. For detailed documentation on subtitle parsing, VTT cleaning, and OCR visual frame extraction, see [YouTube Integration](#5.1).

Sources: [internal/tools/youtube/youtube.go:1-179]()

### 5.2 Web Scraping and Readability
Web pages are scraped and cleaned via Jina AI (`r.jina.ai`), Serply, Firecrawl, or converted locally using `go-readability` through flags like `--scrape_url`, `--serply`, `--firecrawl`, and `--readability`. The `handleToolProcessing` function [internal/cli/tools.go:13-147]() orchestrates the scraping and search logic. For details on scraping behavior and response handling, see [Web Scraping and Readability](#5.2).

Sources: [internal/cli/tools.go:62-88]()

### 5.3 PDF Processing
PDF documents in the web UI are parsed and converted to Markdown using the `@firecrawl/pdf-inspector-wasm` WASM worker, categorizing layout types into text-based, scanned, or mixed structures. This functionality is primarily handled within the web frontend. For details, see [PDF Processing](#5.3).

Sources: [internal/cli/tools.go:13-147]()

### 5.4 Audio and Video Transcription
Media files are transcribed via the OpenAI Whisper API with automatic file segmentation via `ffmpeg` for files exceeding the 25MB limit. The transcription pipeline handles parsing and chunking large audio files. For details, see [Audio and Video Transcription](#5.4).

Sources: [internal/cli/tools.go:13-147]()

### 5.5 Spotify Integration
Podcast show and episode metadata are retrieved via the Spotify Web API using the OAuth2 Client Credentials flow. The `Spotify` struct manages authentication and API calls, with `GrabMetadataForURL` being the primary entry point for metadata retrieval. For details, see [Spotify Integration](#5.5).

Sources: [internal/cli/tools.go:126-144]()

---

