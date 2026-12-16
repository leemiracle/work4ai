<!-- source: DeepWiki mcp.deepwiki.com · repo FujiwaraChoki/MoneyPrinter · page 3 System Architecture · fetched 2026-11-17 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Backend/main.py](Backend/main.py)
- [Frontend/index.html](Frontend/index.html)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

This document explains the overall architecture of the MoneyPrinter system, which automatically generates YouTube Shorts from user-specified topics. It covers the core components, data flow, and interactions between various parts of the system.

For installation instructions, see [Installation and Setup](#2). For detailed usage information, see [Usage Guide](#4).

## High-Level Architecture Overview

MoneyPrinter follows a client-server architecture with a web-based frontend for user interaction and a Flask backend that coordinates the entire video generation process.

### System Architecture Diagram

```mermaid
graph TD
    User["User"] --> Frontend["Frontend Interface"]
    Frontend --> |"HTTP Requests"| Backend["Backend API"]
    
    subgraph "Backend Processing"
        Backend --> ScriptGen["Script Generation (gpt.py)"]
        Backend --> SearchVid["Stock Video Search (search.py)"]
        Backend --> TTSGen["Text-to-Speech (tiktokvoice.py)"]
        Backend --> VideoProc["Video Processing (video.py)"]
        Backend --> SubGen["Subtitle Generation"]
        Backend --> YTUpload["YouTube Upload (youtube.py)"]
    end
    
    subgraph "External Services"
        ScriptGen --> |"Uses"| AI["AI Models (G4F/GPT/Gemini)"]
        SearchVid --> |"Uses"| Pexels["Pexels API"]
        TTSGen --> |"Uses"| TikTok["TikTok Voice API"]
        SubGen --> |"Optional"| AssemblyAI["AssemblyAI"]
        YTUpload --> |"Optional"| YouTube["YouTube API"]
    end
    
    VideoProc --> |"Uses"| ImageMagick["ImageMagick"]
    
    Backend --> Output["Generated Video"]
    Output --> User
```

Sources: [Backend/main.py:11-18](), [Backend/main.py:40-348]()

## Core Components

### Frontend Interface

The frontend is a simple HTML/JavaScript interface where users can specify a video subject and configure various options for video generation.

```mermaid
graph TD
    UI["HTML/CSS Interface (index.html)"] --> JS["JavaScript Logic (app.js)"]
    JS --> REQ["API Requests"]
    
    subgraph "User Input Components"
        VidSubj["videoSubject"] --> UI
        AdvOpt["advancedOptions"] --> UI
        AdvOpt --> AIM["aiModel Selection"]
        AdvOpt --> VOI["voice Selection"]
        AdvOpt --> SUB["subtitlesPosition"]
        AdvOpt --> COL["subtitlesColor"]
        AdvOpt --> THR["threads"]
        AdvOpt --> YTU["youtubeUploadToggle"]
        AdvOpt --> MUS["useMusicToggle"]
    end
    
    REQ --> Gen["/api/generate Endpoint"]
    REQ --> Can["/api/cancel Endpoint"]
```

Sources: [Frontend/index.html:25-218]()

### Backend API

The backend API is built with Flask and exposes two main endpoints:
- `/api/generate` - Processes video generation requests
- `/api/cancel` - Cancels ongoing generation processes

```mermaid
graph TD
    APP["Flask app"] --> GEN["/api/generate Endpoint"]
    APP --> CAN["/api/cancel Endpoint"]
    
    GEN --> ParseReq["Parse request data"]
    ParseReq --> GenScript["generate_script()"]
    GenScript --> SearchTerms["get_search_terms()"]
    SearchTerms --> StockVideos["search_for_stock_videos()"]
    StockVideos --> SaveVids["save_video()"]
    GenScript --> TTSGen["tts()"]
    TTSGen --> SubGen["generate_subtitles()"]
    SaveVids --> CombVids["combine_videos()"]
    SubGen --> FinalVid["generate_video()"]
    CombVids --> FinalVid
    TTSGen --> FinalVid
    FinalVid --> YTOpt{"automateYoutubeUpload?"}
    YTOpt -->|"Yes"| YTUp["upload_video()"]
    YTOpt -->|"No"| Return["Return Response"]
    YTUp --> Return
    
    CAN --> SetFlag["Set GENERATING=False"]
```

Sources: [Backend/main.py:31-32](), [Backend/main.py:42-348]()

## Data Flow

The following diagram illustrates the end-to-end data flow through the MoneyPrinter system:

```mermaid
flowchart TD
    Input["User Input: Video Topic"] --> A["Generate Script"]
    A --> B["Extract Search Terms"]
    B --> C["Search Stock Videos"]
    A --> D["Generate TTS Audio"]
    C --> E["Download Stock Videos"]
    D --> F["Generate Subtitles"]
    E --> G["Combine Videos"]
    F --> H["Final Video Generation"]
    G --> H
    D --> H
    H --> I{"Use Music?"}
    I -->|"Yes"| M["Add Background Music"]
    I -->|"No"| J{"Upload to YouTube?"}
    M --> J
    J -->|"Yes"| K["Upload to YouTube"]
    J -->|"No"| L["Return Final Video Path"]
    K --> L
```

Sources: [Backend/main.py:108-307]()

## Component Interactions

This sequence diagram shows how the different components interact during the video generation process:

```mermaid
sequenceDiagram
    participant User
    participant Frontend
    participant Backend as "Backend (main.py)"
    participant AI as "AI Models (gpt.py)"
    participant Pexels as "Pexels API (search.py)"
    participant TTS as "TikTok Voice (tiktokvoice.py)"
    participant Video as "Video Processing (video.py)"
    participant YouTube as "YouTube API (youtube.py)"
    
    User->>Frontend: Enter video subject
    Frontend->>Backend: POST /api/generate
    
    Backend->>AI: generate_script()
    AI-->>Backend: Return script
    
    Backend->>AI: get_search_terms()
    AI-->>Backend: Return search terms
    
    Backend->>Pexels: search_for_stock_videos()
    Pexels-->>Backend: Return video URLs
    Backend->>Backend: save_video()
    
    Backend->>TTS: tts() for each sentence
    TTS-->>Backend: Return audio files
    
    Backend->>Backend: Combine audio clips
    Backend->>Backend: generate_subtitles()
    
    Backend->>Video: combine_videos()
    Video-->>Backend: Return combined video
    
    Backend->>Video: generate_video()
    Video-->>Backend: Return final video
    
    Backend->>AI: generate_metadata()
    AI-->>Backend: Return title, description, keywords
    
    opt YouTube Upload Enabled
        Backend->>YouTube: upload_video()
        YouTube-->>Backend: Return video URL
    end
    
    opt Use Music Enabled
        Backend->>Backend: Add background music
    end
    
    Backend-->>Frontend: Return status and video path
    Frontend-->>User: Display completion message
```

Sources: [Backend/main.py:42-348]()

## Technical Implementation

### Backend API Implementation

The backend is implemented as a Flask application that handles HTTP requests from the frontend. The main processing logic is in the `/api/generate` endpoint, which coordinates all aspects of video generation.

Key processing steps in the generate endpoint:
1. Parse request JSON data
2. Generate script using selected AI model
3. Extract search terms from the script
4. Search for and download stock videos
5. Generate TTS audio for each sentence in the script
6. Generate subtitles from the audio
7. Combine stock videos to match required duration
8. Generate final video with audio and subtitles
9. Optionally upload to YouTube
10. Return response with video path

Sources: [Backend/main.py:42-338]()

### External Dependencies

The system relies on several external services and libraries:

| Dependency | Purpose | Required | Source |
|------------|---------|----------|--------|
| g4f | Free AI model access | Yes | [requirements.txt:1]() |
| openai | OpenAI API access | No (alternative) | [requirements.txt:20]() |
| google-generativeai | Gemini API access | No (alternative) | [requirements.txt:21]() |
| Pexels API | Stock video retrieval | Yes | [Backend/main.py:136-137]() |
| TikTok Voice API | Text-to-speech | Yes | [Backend/main.py:210]() |
| ImageMagick | Image processing | Yes | [Backend/main.py:28]() |
| moviepy | Video processing | Yes | [requirements.txt:3]() |
| Flask | Backend API | Yes | [requirements.txt:7]() |
| YouTube API | Video upload | No (optional) | [Backend/main.py:247-285]() |

Sources: [requirements.txt:1-21](), [Backend/main.py:25-28]()

### Configuration

The system is configured using environment variables loaded from a `.env` file at the root of the project:

```
TIKTOK_SESSION_ID=your_tiktok_session_id
OPENAI_API_KEY=your_openai_api_key
PEXELS_API_KEY=your_pexels_api_key
IMAGEMAGICK_BINARY=path_to_imagemagick
```

The configuration is loaded and validated at startup:

Sources: [Backend/main.py:5-9](), [Backend/main.py:25-28]()

## Specialized Components

### Script Generation

The script generation component creates scripts for videos using various AI models. It supports four main AI providers:

```mermaid
graph TD
    GenScript["generate_script()"] --> AIModel{"aiModel selection"}
    AIModel -->|"g4f"| G4F["G4F (Free)"]
    AIModel -->|"gpt3.5-turbo"| GPT35["OpenAI GPT-3.5"]
    AIModel -->|"gpt4"| GPT4["OpenAI GPT-4"]
    AIModel -->|"gemini"| Gemini["Google Gemini"]
    
    G4F --> Script["Return Script"]
    GPT35 --> Script
    GPT4 --> Script
    Gemini --> Script
    
    Script --> SearchTerms["get_search_terms()"]
    SearchTerms --> Terms["Return Search Terms"]
```

Sources: [Backend/main.py:108-112]()

### Stock Video Search

The stock video search component finds and downloads relevant stock videos from Pexels:

```mermaid
graph TD
    Search["search_for_stock_videos()"] --> PexAPI["Pexels API Request"]
    PexAPI --> Filter["Filter by Duration (min_dur)"]
    Filter --> URLs["Return Video URLs"]
    
    URLs --> Download["save_video()"]
    Download --> Temp["Save to ../temp/ Directory"]
    Temp --> Paths["Return File Paths"]
```

Sources: [Backend/main.py:135-175]()

### Text-to-Speech and Subtitle Generation

The system converts text to speech and generates subtitles:

```mermaid
graph TD
    Script["Script from AI"] --> Split["Split into Sentences"]
    Split --> Process["Process Each Sentence"]
    Process --> TTSFunc["tts() Function"]
    TTSFunc --> TikTok["TikTok Voice API"]
    TikTok --> AudioFiles["Individual Audio Files"]
    AudioFiles --> Combine["concatenate_audioclips()"]
    Combine --> FinalAudio["Final Audio File"]
    
    FinalAudio --> Subtitles["generate_subtitles()"]
    Subtitles --> SubFile["Subtitles File"]
```

Sources: [Backend/main.py:192-222]()

### Video Processing

The video processing component combines stock videos, audio, and subtitles:

```mermaid
graph TD
    Videos["Stock Video Paths"] --> Combine["combine_videos()"]
    AudioDur["Audio Duration"] --> Combine
    Combine --> Combined["Combined Video File"]
    
    Combined --> Final["generate_video()"]
    AudioPath["Audio File Path"] --> Final
    SubPath["Subtitles Path"] --> Final
    Threads["Thread Count"] --> Final
    Position["Subtitles Position"] --> Final
    Color["Text Color"] --> Final
    
    Final --> FinalVid["Final Video"]
```

Sources: [Backend/main.py:226-235]()

### YouTube Upload

The optional YouTube upload component:

```mermaid
graph TD
    Metadata["generate_metadata()"] --> Check{"automateYoutubeUpload?"}
    Check -->|"Yes"| SecretCheck{"client_secret.json exists?"}
    SecretCheck -->|"No"| Skip["Skip Upload"]
    SecretCheck -->|"Yes"| Upload["upload_video()"]
    Check -->|"No"| Skip
    
    Upload --> Response["YouTube Response"]
```

Sources: [Backend/main.py:247-285]()

## Error Handling and Process Management

MoneyPrinter implements several error handling mechanisms:

1. Environment variable validation at startup
2. Global `GENERATING` flag to manage process state
3. Cancellation endpoint to stop ongoing generation
4. Try-except blocks to handle API failures
5. Cleanup of temporary files

The system also includes a cancellation mechanism that allows users to stop video generation:

Sources: [Backend/main.py:341-348]()

## Conclusion

The MoneyPrinter system architecture employs a modular design that separates concerns into specialized components while maintaining a straightforward data flow. The Flask backend orchestrates the entire process, from script generation to video production, with the frontend providing a simple interface for user interaction.

The system's flexibility comes from its ability to use different AI models and optional features like YouTube uploading, while its core functionality relies on integrations with Pexels for stock videos and TikTok for voice generation.

For more detailed information about the frontend components, see [Frontend Components](#3.1). For detailed documentation on the backend API, see [Backend API](#3.2).

---

