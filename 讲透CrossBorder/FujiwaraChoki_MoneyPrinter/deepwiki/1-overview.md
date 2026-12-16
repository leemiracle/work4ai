<!-- source: DeepWiki mcp.deepwiki.com · repo FujiwaraChoki/MoneyPrinter · page 1 Overview · fetched 2026-11-17 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Local.md](Local.md)
- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



MoneyPrinter is an automated YouTube Shorts generation system that creates complete, ready-to-upload videos based on user-specified topics. This page provides a high-level overview of the system's purpose, architecture, and core functionality. For detailed installation instructions, see [Installation and Setup](#2).

## Purpose

MoneyPrinter aims to automate and streamline the creation of YouTube Shorts content by handling all aspects of video production:

1. Script generation using AI models
2. Stock video acquisition based on content themes
3. Text-to-speech audio generation
4. Video processing and assembly with subtitles
5. Optional automatic uploading to YouTube

The system is designed to minimize manual effort in the content creation process while producing engaging short-form videos.

Sources: [README.md:9-9]()

## System Architecture

MoneyPrinter follows a client-server architecture with a clear separation between frontend and backend components.

```mermaid
graph TD
    subgraph "User Interface"
        Client["Frontend HTML/JS"]
    end

    subgraph "Server Components"
        Flask["Flask API Server"]
        ScriptGen["Script Generator\n(gpt.py)"]
        VideoSearch["Stock Video Search\n(search.py)"]
        TTS["Text-to-Speech\n(tiktokvoice.py)"]
        VideoProc["Video Processor\n(video.py)"]
        YTUpload["YouTube Uploader\n(youtube.py)"]
    end

    subgraph "External Services"
        AI["AI Models\n(OpenAI/GPT-4/G4F/Gemini)"]
        PexelsAPI["Pexels API"]
        TikTokAPI["TikTok Voice API"]
        YouTubeAPI["YouTube API"]
        AssemblyAI["AssemblyAI\n(Optional for subtitles)"]
    end

    Client -->|"HTTP Requests"| Flask
    Flask --> ScriptGen
    Flask --> VideoSearch
    Flask --> TTS
    Flask --> VideoProc
    Flask --> YTUpload

    ScriptGen -->|"Uses"| AI
    VideoSearch -->|"Searches"| PexelsAPI
    TTS -->|"Generates audio"| TikTokAPI
    YTUpload -->|"Uploads videos"| YouTubeAPI
    VideoProc -->|"Optional subtitle generation"| AssemblyAI
```

Sources: [README.md:9-9](), [requirements.txt:1-22](), [Local.md:9-46]()

## Core Components

MoneyPrinter consists of several key components that work together to generate videos:

### Frontend Interface

A simple HTML/JavaScript interface that allows users to:
- Specify a video topic
- Set generation parameters
- Trigger the video creation process
- View generation status

### Backend API

A Flask-based API server that coordinates the entire video generation process:

| Component | File | Purpose |
|-----------|------|---------|
| Script Generator | gpt.py | Creates video scripts using AI models |
| Stock Video Search | search.py | Finds and downloads relevant stock videos |
| Text-to-Speech | tiktokvoice.py | Converts script to spoken audio |
| Video Processor | video.py | Assembles videos, audio, and subtitles |
| YouTube Uploader | youtube.py | Handles automatic video uploading |

Sources: [requirements.txt:3-6](), [Local.md:26-31]()

## Data Flow

The following diagram illustrates the end-to-end process of generating a video:

```mermaid
flowchart TD
    Start["User enters topic"] --> GenerateScript["Generate Script\n(gpt.py)"]
    GenerateScript --> SearchKeywords["Extract Search Keywords\n(gpt.py)"]
    SearchKeywords --> SearchVideos["Search Stock Videos\n(search.py)"]
    GenerateScript --> GenerateAudio["Generate TTS Audio\n(tiktokvoice.py)"]
    SearchVideos --> DownloadVideos["Download Stock Videos"]
    GenerateAudio --> OptionalSubtitles["Generate Subtitles\n(Optional - AssemblyAI)"]
    DownloadVideos --> ProcessVideo["Process Video\n(video.py)"]
    GenerateAudio --> ProcessVideo
    OptionalSubtitles --> ProcessVideo
    ProcessVideo --> FinalVideo["Create Final Video"]
    FinalVideo --> UploadDecision{"Upload to YouTube?"}
    UploadDecision -->|"Yes"| YouTubeUpload["Upload to YouTube\n(youtube.py)"]
    UploadDecision -->|"No"| LocalOutput["Local Output File"]
    YouTubeUpload --> Complete["Process Complete"]
    LocalOutput --> Complete
```

Sources: [Local.md:38-46]()

## Technology Stack

MoneyPrinter is built using the following key technologies:

### Core Dependencies
- Python 3.11+ as the primary programming language
- Flask and Flask-CORS for the backend API
- MoviePy for video processing
- Requests for API interactions
- G4F (and optionally OpenAI or Google Gemini) for AI script generation

### External Services
- Pexels API: Stock video footage
- TikTok Voice API: Text-to-speech conversion
- ImageMagick: Required for video processing
- YouTube API (optional): For automatic uploading
- AssemblyAI (optional): For enhanced subtitle generation

Sources: [requirements.txt:1-22](), [Local.md:11-13](), [README.md:25-31]()

## System Requirements

To run MoneyPrinter effectively, users need:

1. Python 3.11 or newer
2. ImageMagick installed on the system
3. API keys for required external services
4. Sufficient disk space for video processing
5. Internet connection for accessing external APIs

For detailed setup instructions, including environment variables configuration, see the [Installation and Setup](#2) page.

Sources: [Local.md:11-11](), [README.md:25-31]()

## Usage Example

A typical workflow for using MoneyPrinter:

1. User accesses the frontend interface via web browser
2. User enters a topic for the video (e.g., "The impact of artificial intelligence")
3. System generates a script about the topic using AI
4. System searches for and downloads relevant stock videos
5. System converts the script to audio using text-to-speech
6. System processes all components into a final video with subtitles
7. User receives the completed video, ready for sharing or uploading

This process happens automatically with minimal user intervention beyond the initial topic specification.

Sources: [Local.md:38-46]()

---

