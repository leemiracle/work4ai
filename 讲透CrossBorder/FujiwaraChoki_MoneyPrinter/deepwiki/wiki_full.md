# Page: Overview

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

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [Dockerfile](Dockerfile)
- [EnvironmentVariables.md](EnvironmentVariables.md)
- [Local.md](Local.md)
- [README.md](README.md)
- [docker-compose.yml](docker-compose.yml)

</details>



This guide provides comprehensive instructions for installing and configuring the MoneyPrinter system, an automated YouTube Shorts generation tool. The guide covers both local and Docker-based deployment methods along with the necessary environment configuration.

For information about using the system after installation, see [Usage Guide](#4). For details about system architecture, see [System Architecture](#3).

## Prerequisites

Before installing MoneyPrinter, ensure your system meets the following requirements:

* **Python**: Version 3.11 or higher
* **ImageMagick**: Latest stable version
* **API Access**:
  * Pexels API key (for stock videos)
  * TikTok session ID (for text-to-speech)
  * Optional: OpenAI API key, Google Gemini API key, AssemblyAI API key

```mermaid
graph TD
    subgraph "System Requirements"
        A["Python 3.11+"] --> MoneyPrinter
        B["ImageMagick"] --> MoneyPrinter
        C["Internet Access"] --> MoneyPrinter
        D["API Keys"] --> MoneyPrinter
    end
    
    subgraph "API Requirements"
        D --> E["Required APIs"]
        D --> F["Optional APIs"]
        
        E --> G["Pexels API"]
        E --> H["TikTok Session ID"]
        
        F --> I["OpenAI API"]
        F --> J["Google Gemini API"]
        F --> K["AssemblyAI API"]
    end
    
    classDef required stroke-width:2px;
    classDef optional stroke-width:1px;
    
    class A,B,C,E,G,H required;
    class F,I,J,K optional;
```

Sources: [README.md:19-44](), [EnvironmentVariables.md:1-20](), [Local.md:9-13]()

## Installation Methods

MoneyPrinter can be installed using either a local installation or Docker. Choose the method that best suits your needs.

### Local Installation

Follow these steps for a local installation:

1. **Clone the repository**:
   ```bash
   git clone https://github.com/FujiwaraChoki/MoneyPrinter.git
   cd MoneyPrinter
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment variables**:
   ```bash
   cp .env.example .env
   # Edit .env with your API keys and configuration
   ```

Sources: [Local.md:9-36]()

### Docker Installation

For Docker-based deployment:

1. **Clone the repository**:
   ```bash
   git clone https://github.com/FujiwaraChoki/MoneyPrinter.git
   cd MoneyPrinter
   ```

2. **Configure environment variables**:
   ```bash
   cp .env.example .env
   # Edit .env with your API keys and configuration
   ```

3. **Build and run Docker containers**:
   ```bash
   docker-compose up -d
   ```

The Docker setup uses the provided `Dockerfile` and `docker-compose.yml` to create two containers:
- Frontend container (running on port 8001)
- Backend container (running on port 8080)

```mermaid
flowchart TD
    User["User"] --> Frontend["Frontend Container\n(Port 8001)"]
    Frontend --> Backend["Backend Container\n(Port 8080)"]
    Backend --> Services["External Services\n(APIs)"]
    
    subgraph "Docker Host"
        Frontend
        Backend
    end
    
    subgraph "Volume Mounts"
        Backend --> V1["./files:/temp"]
        Backend --> V2["./Backend:/app/backend"]
        Backend --> V3["./fonts:/app/fonts"]
        Frontend --> V4["./Frontend:/app/frontend"]
    end
```

Sources: [docker-compose.yml:1-38](), [Dockerfile:1-23]()

## Environment Configuration

MoneyPrinter requires several environment variables to be configured before use. These variables are stored in the `.env` file.

### Required Environment Variables

| Variable | Description | How to Obtain |
|----------|-------------|---------------|
| `TIKTOK_SESSION_ID` | Your TikTok session identifier | Log into TikTok in a browser and copy the value of the `sessionid` cookie |
| `IMAGEMAGICK_BINARY` | Path to the ImageMagick executable | Install ImageMagick from [imagemagick.org](https://imagemagick.org/script/download.php) and provide the path to the executable |
| `PEXELS_API_KEY` | API key for fetching stock videos | Register at [Pexels API](https://www.pexels.com/api/) |

### Optional Environment Variables

| Variable | Description | How to Obtain |
|----------|-------------|---------------|
| `OPENAI_API_KEY` | API key for OpenAI models | Get from [OpenAI platform](https://platform.openai.com/api-keys) |
| `GOOGLE_API_KEY` | API key for Google Gemini Pro | Generate at [Google AI Studio](https://makersuite.google.com/app/apikey) |
| `ASSEMBLY_AI_API_KEY` | API key for subtitle generation | Obtain from [AssemblyAI](https://www.assemblyai.com/app/) |

Example `.env` file:

```
# Required API Keys
TIKTOK_SESSION_ID="your_tiktok_session_id"
IMAGEMAGICK_BINARY="C:\\Program Files\\ImageMagick-7.1.0-Q16\\magick.exe"
PEXELS_API_KEY="your_pexels_api_key"

# Optional API Keys
OPENAI_API_KEY="your_openai_api_key"
ASSEMBLY_AI_API_KEY="your_assemblyai_api_key"
GOOGLE_API_KEY="your_google_api_key"
```

**Note**: For Windows users, use double backslashes (`\\`) in the `IMAGEMAGICK_BINARY` path.

Sources: [.env.example:1-33](), [EnvironmentVariables.md:1-20](), [README.md:21-33]()

## Running the Application

After installation and configuration, you can run the MoneyPrinter application.

### Local Deployment

1. **Start the backend server**:
   ```bash
   cd Backend
   python main.py
   ```
   This will start the backend server on port 8080.

2. **Start the frontend server**:
   ```bash
   cd ../Frontend
   python -m http.server 3000
   ```
   This will start a simple HTTP server on port 3000.

3. **Access the application**:
   Open your browser and navigate to `http://localhost:3000`

### Docker Deployment

If you used Docker for installation, the application should already be running:

- Frontend is accessible at `http://localhost:8001`
- Backend API is running at `http://localhost:8080`

### Verifying Setup

To verify that your installation is working correctly:

1. Open the frontend in your browser
2. Enter a topic in the input field
3. Click "Generate"
4. The system should begin processing and eventually produce a video

If there are any issues, check the console output for error messages.

Sources: [Local.md:38-46]()

## Additional Configuration

### Music Configuration

To use custom music in your videos:

1. **Method 1**: Add MP3 files to the `Songs` folder.
   
2. **Method 2**: Create a ZIP file with your MP3 files and upload it to a file-sharing service.
   - Recommended service: [Filebin](https://filebin.net)
   - When generating a video, provide the direct download URL to the ZIP file

Sources: [Local.md:47-53]()

### Font Configuration

To use custom fonts:

1. Add your font files to the `fonts/` directory
2. Modify line 124 in `Backend/video.py` to specify your preferred font

Sources: [Local.md:55-57]()

### YouTube Upload Configuration

MoneyPrinter supports automatic uploading of generated videos to YouTube:

1. **Create a Google Cloud Platform project**:
   - Go to [Google Cloud Console](https://console.cloud.google.com/)
   - Create a new project

2. **Enable YouTube API**:
   - Enable the YouTube v3 API in your project
   - URL: [GCP API Library](https://console.cloud.google.com/apis/library/youtube.googleapis.com)

3. **Configure OAuth consent screen**:
   - Add your YouTube account as a tester
   - Enable the following scopes:
     ```
     https://www.googleapis.com/auth/youtube
     https://www.googleapis.com/auth/youtube.upload
     https://www.googleapis.com/auth/youtubepartner
     ```

4. **Download credentials**:
   - Obtain `client_secret.json` from your project
   - Place it in the `Backend/` directory

When you use the YouTube upload feature, you'll be prompted to authenticate. This creates a `main.py-oauth2.json` file for persisting authentication. Delete this file if you need to re-authenticate with a different account.

**Note**: Videos are uploaded as private by default. To change this, modify the `privacyStatus` parameter in `main.py` to "public" or "unlisted".

```mermaid
sequenceDiagram
    participant User
    participant MoneyPrinter
    participant YouTube as "YouTube API"
    participant GCP as "Google Cloud Platform"
    
    User->>GCP: 1. Create project
    User->>GCP: 2. Enable YouTube v3 API
    User->>GCP: 3. Configure OAuth consent screen
    GCP-->>User: 4. Download client_secret.json
    User->>MoneyPrinter: 5. Place client_secret.json in Backend/
    
    User->>MoneyPrinter: 6. Generate video & select Upload
    MoneyPrinter->>User: 7. Request authentication
    User->>MoneyPrinter: 8. Provide authentication
    MoneyPrinter->>YouTube: 9. Upload video
    YouTube-->>MoneyPrinter: 10. Return video URL
    MoneyPrinter-->>User: 11. Display completion status
```

Sources: [Local.md:59-83]()

## Troubleshooting

### Common Issues

1. **ImageMagick binary not detected**:
   - Ensure the path in your `.env` file is correct
   - Use double backslashes (`\\`) in Windows paths
   - Example: `IMAGEMAGICK_BINARY="C:\\Program Files\\ImageMagick-7.1.0-Q16\\magick.exe"`

2. **Issues installing `playsound`**:
   ```bash
   pip install -U wheel
   pip install -U playsound
   ```

3. **TikTok Session ID issues**:
   - Make sure you've obtained the correct session ID from your browser cookies
   - The session might expire; if so, you'll need to obtain a new one

4. **Problems with YouTube uploads**:
   - Ensure your API is properly verified
   - Check that you've enabled all required scopes
   - Videos uploaded via unverified API services may be locked as private and cannot be appealed

For additional help, join the [community Discord](https://dsc.gg/fuji-community) or create an issue on GitHub.

Sources: [README.md:19-44](), [Local.md:59-83]()

---

# Page: System Architecture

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

# Page: Frontend Components

# Frontend Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Frontend/app.js](Frontend/app.js)
- [Frontend/index.html](Frontend/index.html)

</details>



This page documents the frontend interface of the MoneyPrinter system, detailing the user interface components and client-side logic that allow users to interact with the video generation functionality. For information about the backend API that processes these requests, see [Backend API](#3.2).

## Overview

The frontend of MoneyPrinter is a simple, lightweight interface built with HTML, CSS (using Tailwind CSS), and JavaScript. It provides a form-based UI where users can input video parameters and submit generation requests to the backend server.

```mermaid
graph TD
    subgraph "Frontend Architecture"
        UI["HTML Structure<br>(index.html)"] -->|"includes"| JS["JavaScript Logic<br>(app.js)"]
        UI -->|"uses"| CSS["Tailwind CSS<br>(CDN)"]
        JS -->|"sends requests to"| API["Backend API<br>(localhost:8080)"]
    end
```

Sources: [Frontend/index.html:1-239](), [Frontend/app.js:1-169]()

## User Interface Components

The frontend UI consists of the following key components:

1. **Main Input Field**: A text area for entering the video subject
2. **Advanced Options Panel**: Initially hidden, reveals additional configuration options
3. **Control Buttons**: "Generate" button to start video creation and "Cancel" button to abort processing

```mermaid
graph TD
    subgraph "User Interface Structure"
        MainInput["Main Input<br>(videoSubject)"]
        AdvancedToggle["Advanced Options Toggle"]
        
        subgraph "Advanced Options Panel"
            AIModel["AI Model Selection"]
            Voice["Voice Selection"]
            SubtitlesPosition["Subtitles Position"]
            SubtitlesColor["Subtitles Color"]
            ZipURL["Custom Zip URL"]
            Threads["Thread Count"]
            ParagraphNum["Paragraph Number"]
            CustomPrompt["Custom Prompt"]
            Toggles["Feature Toggles<br>(YouTube, Music, Reuse)"]
        end
        
        GenButton["Generate Button"]
        CancelButton["Cancel Button"]
        
        AdvancedToggle -->|"toggles visibility of"| AdvancedOptions
    end
```

Sources: [Frontend/index.html:18-220]()

### Main Form Elements

| Component | HTML Element | Purpose | Code Reference |
|-----------|--------------|---------|---------------|
| Video Subject | Textarea | Primary input for the video topic | [Frontend/index.html:27-34]() |
| Advanced Options Toggle | Button | Shows/hides advanced settings | [Frontend/index.html:35-37]() |
| AI Model | Select | Chooses which AI model to use for script generation | [Frontend/index.html:42-52]() |
| Voice | Select | Selects the TTS voice for narration | [Frontend/index.html:53-100]() |
| Subtitles Position | Select | Sets position of subtitles in the video | [Frontend/index.html:101-116]() |
| Subtitles Color | Select | Sets color of subtitle text | [Frontend/index.html:117-130]() |
| Custom Prompt | Textarea | Optional replacement for default AI prompt | [Frontend/index.html:163-171]() |
| Generate Button | Button | Initiates video generation process | [Frontend/index.html:206-211]() |
| Cancel Button | Button | Cancels ongoing generation | [Frontend/index.html:212-217]() |

Sources: [Frontend/index.html:18-220]()

## Frontend-Backend Communication

The frontend communicates with the backend through two main API endpoints:

1. `/api/generate` - Sends video generation parameters and starts the process
2. `/api/cancel` - Cancels an ongoing generation process

```mermaid
sequenceDiagram
    participant "User" as User
    participant "Frontend (app.js)" as Frontend
    participant "Backend API" as Backend
    
    User->>Frontend: Enters video subject and options
    User->>Frontend: Clicks "Generate" button
    
    Frontend->>Frontend: "generateVideo()" function called
    Frontend->>Frontend: Collect all form values
    Frontend->>Backend: POST request to "/api/generate"
    
    alt Successful Generation
        Backend-->>Frontend: JSON response with status
        Frontend-->>User: Display success message
    else Error
        Backend-->>Frontend: Error response
        Frontend-->>User: Display error alert
    end
    
    opt Cancel Generation
        User->>Frontend: Clicks "Cancel" button
        Frontend->>Frontend: "cancelGeneration()" function called
        Frontend->>Backend: POST request to "/api/cancel"
        Backend-->>Frontend: Cancellation confirmation
        Frontend-->>User: Display cancellation message
    end
```

Sources: [Frontend/app.js:25-115]()

### Request Payload Structure

When the user submits the form, the frontend collects all input values and constructs a JSON payload with the following structure:

```javascript
{
  videoSubject: "User entered topic",
  aiModel: "Selected AI model (g4f, gpt3.5-turbo, etc.)",
  voice: "Selected TTS voice",
  paragraphNumber: "Number of paragraphs",
  automateYoutubeUpload: true/false,
  useMusic: true/false,
  zipUrl: "Optional custom ZIP URL",
  threads: "Number of processing threads",
  subtitlesPosition: "position,alignment",
  customPrompt: "Optional custom prompt text",
  color: "Subtitle color hex code"
}
```

Sources: [Frontend/app.js:79-91]()

## Event Handling

The frontend JavaScript implements several event handlers to manage user interactions:

```mermaid
graph TD
    subgraph "Event Handling System"
        click["User Interaction"] -->|"triggers"| handlers["Event Handlers"]
        
        subgraph "Event Handlers"
            toggleHandler["advancedOptionsToggle<br>click handler"]
            genHandler["generateButton<br>click handler"]
            cancelHandler["cancelButton<br>click handler"]
            enterHandler["videoSubject<br>keyup handler"]
            changeHandlers["Form fields<br>change handlers"]
        end
        
        handlers -->|"execute"| functions["Functions"]
        
        subgraph "Functions"
            toggleFn["Toggle Advanced Options"]
            genFn["generateVideo()"]
            cancelFn["cancelGeneration()"]
            saveFn["Save to localStorage"]
        end
    end
```

Sources: [Frontend/app.js:14-124](), [Frontend/app.js:137-168]()

### Key Event Handlers

1. **Advanced Options Toggle**: Toggles visibility of advanced options panel
   ```javascript
   advancedOptionsToggle.addEventListener("click", () => {
     // Toggle text and visibility
   });
   ```

2. **Generate Button**: Initiates video generation
   ```javascript
   generateButton.addEventListener("click", generateVideo);
   ```

3. **Cancel Button**: Aborts ongoing generation
   ```javascript
   cancelButton.addEventListener("click", cancelGeneration);
   ```

4. **Enter Key in Subject Field**: Alternative way to start generation
   ```javascript
   videoSubject.addEventListener("keyup", (event) => {
     if (event.key === "Enter") {
       generateVideo();
     }
   });
   ```

Sources: [Frontend/app.js:14-124]()

## User Preference Management

The frontend implements a feature to remember user preferences using browser localStorage:

```mermaid
graph TD
    subgraph "User Preference System"
        formChange["Form Value Changes"] -->|"triggers"| saveEvent["Change Event Handler"]
        saveEvent -->|"calls"| saveStorage["Save to localStorage"]
        
        pageLoad["Page Load"] -->|"triggers"| loadEvent["DOMContentLoaded Handler"]
        loadEvent -->|"calls"| loadStorage["Load from localStorage"]
        loadStorage -->|"populates"| formFields["Form Fields"]
        
        reuseToggle["Reuse Choices Toggle"] -->|"controls"| loadStorage
    end
```

Sources: [Frontend/app.js:126-168]()

### Saved Preferences

The system saves the following user preferences:
- Selected AI model
- Selected voice
- Number of paragraphs
- Video subject
- Custom ZIP URL
- Custom prompt
- Thread count
- Subtitles position and color
- Toggle states (YouTube upload, music, reuse choices)

These preferences are only restored on page load if the "Reuse Choices" option was previously enabled.

Sources: [Frontend/app.js:137-168]()

## UI State Management

The frontend manages different UI states during the video generation process:

1. **Initial State**: Generate button visible, Cancel button hidden
2. **Generation In Progress**: Generate button hidden/disabled, Cancel button visible
3. **Generation Complete/Cancelled**: Reset to initial state

```mermaid
stateDiagram-v2
    [*] --> Initial
    
    state Initial {
        "Generate Button: Visible"
        "Cancel Button: Hidden"
        "Form: Enabled"
    }
    
    Initial --> Processing: "Click Generate"
    
    state Processing {
        "Generate Button: Hidden"
        "Cancel Button: Visible"
        "Form: Disabled"
    }
    
    Processing --> Initial: "Generation Complete"
    Processing --> Initial: "Click Cancel"
```

Sources: [Frontend/app.js:52-62](), [Frontend/app.js:102-114]()

## Component Relationship to Codebase

This diagram shows how the frontend components directly map to the actual code entities:

```mermaid
graph TD
    subgraph "Frontend Code Structure"
        index["index.html<br>HTML Structure"] -->|"references"| app["app.js<br>JavaScript Logic"]
        
        subgraph "DOM Elements"
            videoSubject["#videoSubject<br>Input Element"]
            aiModel["#aiModel<br>Select Element"]
            voice["#voice<br>Select Element"]
            generateBtn["#generateButton<br>Button Element"]
            cancelBtn["#cancelButton<br>Button Element"]
            advOptions["#advancedOptions<br>Container Element"]
        end
        
        subgraph "JavaScript Functions"
            genVideo["generateVideo()<br>Main Request Function"]
            cancelGen["cancelGeneration()<br>Cancel Function"]
            toggleFn["advancedOptionsToggle<br>Click Handler"]
            loadPref["DOMContentLoaded<br>Load Preferences"]
        end
        
        app -->|"selects"| videoSubject
        app -->|"selects"| aiModel
        app -->|"selects"| voice
        app -->|"selects"| generateBtn
        app -->|"selects"| cancelBtn
        app -->|"selects"| advOptions
        
        app -->|"defines"| genVideo
        app -->|"defines"| cancelGen
        app -->|"defines"| toggleFn
        app -->|"defines"| loadPref
        
        generateBtn -->|"triggers"| genVideo
        cancelBtn -->|"triggers"| cancelGen
    end
```

Sources: [Frontend/index.html:1-239](), [Frontend/app.js:1-169]()

---

# Page: Backend API

# Backend API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Backend/main.py](Backend/main.py)

</details>



## Purpose and Scope

This document provides a detailed description of the backend API for the MoneyPrinter system. The backend API serves as the bridge between the frontend user interface (see [Frontend Components](#3.1)) and the core video generation functionality. It handles client requests, orchestrates the video generation process, and returns the final results.

The API is implemented as a Flask server that exposes endpoints for video generation and process cancellation. It integrates with various components including script generation, stock video search, text-to-speech conversion, and video processing to produce the final output.

## API Overview

The MoneyPrinter backend API is a RESTful service that communicates with the frontend via HTTP. It is built using Flask and includes CORS support to allow cross-origin requests.

```mermaid
flowchart TD
    subgraph "Backend API"
        direction TB
        Flask["Flask Server (main.py)"]
        Generate["/api/generate Endpoint"]
        Cancel["/api/cancel Endpoint"]
        
        Flask --> Generate
        Flask --> Cancel
    end
    
    subgraph "Core Services"
        Script["Script Generation (gpt.py)"]
        Search["Stock Video Search (search.py)"]
        TTS["Text-to-Speech (tiktokvoice.py)"]
        Video["Video Processing (video.py)"]
        YouTube["YouTube Upload (youtube.py)"]
    end
    
    Frontend["Frontend UI"] --> Generate
    Frontend --> Cancel
    
    Generate --> Script
    Generate --> Search
    Generate --> TTS
    Generate --> Video
    Generate --> YouTube
    
    Cancel -.-> |"Stops"| Generate
```

Sources: [Backend/main.py:30-33](), [Backend/main.py:41-48](), [Backend/main.py:341-348]()

## Server Configuration

The Flask server is configured with the following parameters:

| Parameter | Value | Description |
|-----------|-------|-------------|
| Host | 0.0.0.0 | Listens on all available network interfaces |
| Port | 8080 | Server port number |
| Debug | True | Enables debug mode for development |
| CORS | Enabled | Allows cross-origin requests |

Sources: [Backend/main.py:30-36](), [Backend/main.py:353-354]()

## API Endpoints

### 1. Generate Video Endpoint

**Route:** `/api/generate`  
**Method:** POST  
**Purpose:** Initiates and manages the entire video generation process

#### Request Format

The endpoint accepts a JSON payload with the following parameters:

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| videoSubject | string | Yes | Main topic for the video |
| paragraphNumber | integer | No | Number of paragraphs in script (default: 1) |
| aiModel | string | Yes | AI model to use for script generation |
| threads | integer | No | Number of threads for video processing (default: 2) |
| subtitlesPosition | string | No | Position of subtitles in the video |
| color | string | No | Color of subtitle text (default: "#FFFF00") |
| useMusic | boolean | No | Whether to add background music (default: false) |
| automateYoutubeUpload | boolean | No | Whether to upload to YouTube (default: false) |
| zipUrl | string | No | URL to download background music |
| voice | string | Yes | TikTok voice ID to use for text-to-speech |
| customPrompt | string | Yes | Custom prompt for the AI model |

Sources: [Backend/main.py:54-61](), [Backend/main.py:62-78]()

#### Processing Flow

The video generation process follows these steps:

```mermaid
sequenceDiagram
    participant Client as "Frontend Client"
    participant API as "/api/generate Endpoint"
    participant Script as "Script Generator"
    participant Search as "Search Term Generator"
    participant Video as "Stock Video Searcher"
    participant TTS as "TTS Generator"
    participant Subtitles as "Subtitle Generator"
    participant Processing as "Video Processor"
    participant YT as "YouTube Uploader"

    Client->>API: POST /api/generate with parameters
    API->>API: Set GENERATING flag to true
    API->>API: Clean temporary directories
    API->>Script: Generate script from subject
    Script-->>API: Return script
    API->>Search: Generate search terms
    Search-->>API: Return search terms
    API->>Video: Search for stock videos
    Video-->>API: Return video URLs
    API->>API: Download stock videos
    API->>TTS: Generate TTS for each sentence
    TTS-->>API: Return audio clips
    API->>API: Combine audio clips
    API->>Subtitles: Generate subtitles
    Subtitles-->>API: Return subtitles
    API->>Processing: Combine videos, audio, and subtitles
    Processing-->>API: Return final video path
    
    opt automate_youtube_upload is true
        API->>YT: Upload video to YouTube
        YT-->>API: Return upload status
    end
    
    opt useMusic is true
        API->>API: Add background music
    end
    
    API->>API: Set GENERATING flag to false
    API-->>Client: Return success response with video path
```

Sources: [Backend/main.py:42-329]()

#### Key Processing Steps

1. **Initial Setup**: Set the GENERATING flag to true and clean temporary directories
   ```python
   GENERATING = True
   clean_dir("../temp/")
   clean_dir("../subtitles/")
   ```

2. **Script Generation**: Generate a script based on the video subject
   ```python
   script = generate_script(data["videoSubject"], paragraph_number, ai_model, voice, data["customPrompt"])
   ```

3. **Search Terms**: Generate search terms for stock videos
   ```python
   search_terms = get_search_terms(data["videoSubject"], AMOUNT_OF_STOCK_VIDEOS, script, ai_model)
   ```

4. **Stock Video Search**: Search for and download stock videos using the Pexels API
   ```python
   found_urls = search_for_stock_videos(search_term, os.getenv("PEXELS_API_KEY"), it, min_dur)
   saved_video_path = save_video(video_url)
   ```

5. **Text-to-Speech**: Convert the script sentences to speech using TikTok's TTS API
   ```python
   tts(sentence, voice, filename=current_tts_path)
   ```

6. **Subtitle Generation**: Generate subtitles for the video
   ```python
   subtitles_path = generate_subtitles(audio_path=tts_path, sentences=sentences, audio_clips=paths, voice=voice_prefix)
   ```

7. **Video Generation**: Combine stock videos, audio, and subtitles
   ```python
   combined_video_path = combine_videos(video_paths, temp_audio.duration, 5, n_threads or 2)
   final_video_path = generate_video(combined_video_path, tts_path, subtitles_path, n_threads or 2, subtitles_position, text_color or "#FFFF00")
   ```

8. **YouTube Upload** (Optional): Upload the video to YouTube if requested
   ```python
   video_response = upload_video(
       video_path=video_metadata['video_path'],
       title=video_metadata['title'],
       description=video_metadata['description'],
       category=video_metadata['category'],
       keywords=video_metadata['keywords'],
       privacy_status=video_metadata['privacyStatus']
   )
   ```

9. **Background Music** (Optional): Add background music if requested
   ```python
   song_path = choose_random_song()
   song_clip = AudioFileClip(song_path).set_fps(44100)
   song_clip = song_clip.volumex(0.1).set_fps(44100)
   comp_audio = CompositeAudioClip([original_audio, song_clip])
   ```

Sources: [Backend/main.py:45-307]()

#### Response Format

**Success Response:**
```json
{
    "status": "success",
    "message": "Video generated! See MoneyPrinter/output.mp4 for result.",
    "data": "output.mp4"
}
```

**Error Response:**
```json
{
    "status": "error",
    "message": "Could not retrieve stock videos: [error message]",
    "data": []
}
```

Sources: [Backend/main.py:323-338]()

### 2. Cancel Generation Endpoint

**Route:** `/api/cancel`  
**Method:** POST  
**Purpose:** Cancels an ongoing video generation process

#### Processing

This endpoint sets the global `GENERATING` flag to `false`, which is checked at various points in the generation process to determine if processing should continue.

```mermaid
flowchart LR
    Client["Frontend Client"] --> |"POST /api/cancel"| API["Cancel API Endpoint"]
    API --> |"Set GENERATING = false"| Flag["Global Flag"]
    Flag --> |"Checked by"| Generate["Generate Process"]
    Generate --> |"Exit if GENERATING = false"| End["Process Terminated"]
```

Sources: [Backend/main.py:341-348]()

#### Response Format

```json
{
    "status": "success",
    "message": "Cancelled video generation."
}
```

Sources: [Backend/main.py:348]()

## Error Handling

The backend API implements error handling to manage exceptions that may occur during the video generation process. The `/api/generate` endpoint is wrapped in a try-except block that catches all exceptions and returns an error response to the client.

In addition, the API performs various validations throughout the generation process:

1. **Environment Variables**: Checks if required environment variables are set
2. **Stock Video Availability**: Verifies that stock videos were found and downloaded successfully
3. **YouTube Upload**: Checks if client_secret.json exists before attempting YouTube upload

```mermaid
flowchart TD
    Start["Request Processing"] --> Try["Try Block"]
    Try --> |"Exception"| Catch["Exception Handler"]
    Catch --> ErrorResponse["Return Error Response"]
    
    Try --> Check1["Check Environment Variables"]
    Check1 --> |"Missing"| ErrorResponse
    
    Try --> Check2["Check Stock Videos"]
    Check2 --> |"None Found"| ErrorResponse
    
    Try --> Check3["Check YouTube Upload Requirements"]
    Check3 --> |"Missing client_secret.json"| Skip["Skip YouTube Upload"]
    
    Try --> Success["Return Success Response"]
```

Sources: [Backend/main.py:330-338](), [Backend/main.py:145-153](), [Backend/main.py:250-256]()

## Integration with Other Components

The backend API integrates with several core components of the MoneyPrinter system to generate videos:

```mermaid
flowchart TD
    API["Backend API (main.py)"]
    
    subgraph "Core Components"
        GPT["Script Generation (gpt.py)"]
        Search["Stock Video Search (search.py)"]
        TTS["Text-to-Speech (tiktokvoice.py)"]
        Video["Video Processing (video.py)"]
        YT["YouTube Upload (youtube.py)"]
        Utils["Utilities (utils.py)"]
    end
    
    subgraph "External Services"
        PEXELS["Pexels API"]
        TIKTOK["TikTok Voice API"]
        AIMODELS["AI Models (GPT/G4F/Gemini)"]
        YOUTUBE["YouTube API"]
    end
    
    API --> GPT
    API --> Search
    API --> TTS
    API --> Video
    API --> YT
    API --> Utils
    
    GPT --> AIMODELS
    Search --> PEXELS
    TTS --> TIKTOK
    YT --> YOUTUBE
```

Sources: [Backend/main.py:1-19](), [Backend/main.py:107-108](), [Backend/main.py:135-137](), [Backend/main.py:210](), [Backend/main.py:231](), [Backend/main.py:274-281]()

### Key Dependencies

| Component | File | Purpose |
|-----------|------|---------|
| Script Generation | gpt.py | Generates video scripts using AI models |
| Stock Video Search | search.py | Searches for and downloads stock videos |
| Text-to-Speech | tiktokvoice.py | Converts text to speech using TikTok's API |
| Video Processing | video.py | Processes and combines videos, audio, and subtitles |
| YouTube Upload | youtube.py | Uploads videos to YouTube |
| Utilities | utils.py | Provides utility functions for the API |

Sources: [Backend/main.py:1-19]()

## Implementation Details

The API is implemented in the `main.py` file, which serves as the entry point for the backend server. The server is created using Flask and configured to listen on all available network interfaces (0.0.0.0) on port 8080.

```python
app = Flask(__name__)
CORS(app)

HOST = "0.0.0.0"
PORT = 8080
```

The main logic of the API is contained in the route handler functions for the `/api/generate` and `/api/cancel` endpoints. These functions orchestrate the video generation process by calling various utility functions and modules.

A global `GENERATING` flag is used to track the status of the generation process and allow for cancellation.

Sources: [Backend/main.py:30-36](), [Backend/main.py:38]()

---

# Page: Script Generation

# Script Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Backend/gpt.py](Backend/gpt.py)

</details>



This document details the script generation process within the MoneyPrinter system - a critical first step in the automated YouTube Shorts creation pipeline. The script generation component takes a user-specified topic and uses AI models to produce compelling scripts for YouTube Shorts videos.

For information about how these scripts are used in the video creation process, see [Video Processing Pipeline](#3.5).

## Overview

The script generation system leverages various AI models to create tailored scripts based on user input. It supports multiple AI providers, handles custom prompts, and generates not only the main script content but also related search terms for stock video retrieval and video metadata.

```mermaid
graph TD
    subgraph "Script Generation System"
        Input["User Input<br>(Video Topic)"] --> GenerateScript["generate_script()"]
        GenerateScript --> Script["Generated Script"]
        Script --> SearchTerms["get_search_terms()"]
        Script --> Metadata["generate_metadata()"]
        SearchTerms --> StockVideoSearch["Stock Video Terms<br>(For Pexels Search)"]
        Metadata --> VideoMeta["Video Metadata<br>(Title, Description, Keywords)"]
    end

    subgraph "AI Providers"
        GenerateScript --> AISelector["AI Model Selection"]
        AISelector --> G4F["G4F<br>(Free GPT)"]
        AISelector --> OpenAI["OpenAI<br>(GPT-3.5/GPT-4)"]
        AISelector --> Gemini["Google Gemini"]
    end

    Script --> NextSteps["Next Steps in Pipeline<br>(TTS & Video Processing)"]
```

Sources: [Backend/gpt.py:23-67](), [Backend/gpt.py:69-156](), [Backend/gpt.py:159-231](), [Backend/gpt.py:234-268]()

## Core Functionality

The script generation module provides three main functions:

1. **Script Generation**: Creates the main narrative content for the video
2. **Search Term Generation**: Produces relevant search terms for finding stock footage
3. **Metadata Generation**: Creates YouTube-optimized titles, descriptions, and keywords

### Script Generation Process

```mermaid
sequenceDiagram
    participant User
    participant System as MoneyPrinter System
    participant AIModel as AI Model (G4F/OpenAI/Gemini)
    
    User->>System: Provide video topic
    User->>System: Select paragraph count
    User->>System: Choose AI model
    User->>System: Select voice language
    User->>System: Optional: Provide custom prompt
    
    System->>System: Build prompt template
    System->>AIModel: Send prompt with parameters
    AIModel->>System: Return generated text
    
    System->>System: Clean response (remove markdown, etc.)
    System->>System: Split into paragraphs
    System->>System: Select specified paragraph count
    
    System->>User: Return final script
```

Sources: [Backend/gpt.py:69-156]()

## Implementation Details

### AI Model Integration

The system supports three AI providers through the `generate_response()` function:

| AI Provider | Model Names | Environment Variable | Notes |
|-------------|-------------|---------------------|-------|
| G4F (Free) | "g4f" | None required | Uses Client architecture with You provider |
| OpenAI | "gpt3.5-turbo", "gpt4" | OPENAI_API_KEY | Uses official OpenAI API |
| Google | "gemmini" | GOOGLE_API_KEY | Uses Google GenerativeAI API |

Sources: [Backend/gpt.py:23-67]()

### Script Generation Function

The `generate_script()` function is the main entry point for script creation:

```mermaid
graph TD
    Start["generate_script()"] --> CheckPrompt{"Custom Prompt<br>Provided?"}
    
    CheckPrompt -->|"Yes"| UseCustom["Use custom prompt"]
    CheckPrompt -->|"No"| UseDefault["Use default prompt"]
    
    UseCustom --> AddParams["Add parameters:<br>- Video subject<br>- Paragraph count<br>- Language"]
    UseDefault --> AddParams
    
    AddParams --> CallAI["Call generate_response()<br>with AI model"]
    
    CallAI --> ProcessResponse["Process response:<br>1. Clean script<br>2. Remove markdown<br>3. Split into paragraphs<br>4. Select paragraph count"]
    
    ProcessResponse --> Return["Return final script"]
```

The function handles:
- Custom vs. default prompt selection
- Adding parameters to the prompt
- Cleaning and formatting the AI response
- Paragraph selection according to user specifications

Sources: [Backend/gpt.py:69-156]()

### Search Term Generation

The `get_search_terms()` function creates search terms for stock video retrieval:

```mermaid
graph TD
    Start["get_search_terms()"] --> BuildPrompt["Build prompt with:<br>- Video subject<br>- Term count<br>- Script context"]
    
    BuildPrompt --> CallAI["Call generate_response()<br>with AI model"]
    CallAI --> ParseJSON["Parse response as JSON"]
    
    ParseJSON -->|"Success"| ReturnTerms["Return search terms as list"]
    ParseJSON -->|"Failure"| CleanResponse["Attempt to clean malformed response"]
    
    CleanResponse -->|"Success"| ReturnTerms
    CleanResponse -->|"Failure"| ReturnEmpty["Return empty list"]
```

Key features:
- Generates JSON-formatted search terms
- Uses video script for context
- Includes error handling for malformed AI responses
- Each term focuses on the main video subject

Sources: [Backend/gpt.py:159-231]()

### Metadata Generation

The `generate_metadata()` function creates YouTube-optimized metadata:

```mermaid
graph TD
    Start["generate_metadata()"] --> TitlePrompt["Build title prompt"]
    TitlePrompt --> GenerateTitle["Generate catchy, SEO-friendly title"]
    
    GenerateTitle --> DescPrompt["Build description prompt<br>using script context"]
    DescPrompt --> GenerateDesc["Generate engaging description"]
    
    GenerateDesc --> Keywords["Generate keywords<br>via get_search_terms()"]
    
    Keywords --> ReturnAll["Return tuple:<br>(title, description, keywords)"]
```

Sources: [Backend/gpt.py:234-268]()

## Prompt Engineering

The system uses carefully crafted prompts to guide AI models in generating appropriate content. The default script generation prompt includes:

- Instructions to avoid markdown formatting
- Language specification
- Paragraph count requirements
- Guidance to avoid unnecessary introductions
- Instruction to write in the specified language

Here's a simplified representation of the default prompt structure:

```mermaid
graph TD
    subgraph "Default Prompt Structure"
        Instructions["Instructions and Constraints"] --> TaskDefinition["Generate script for video"]
        TaskDefinition --> OutputFormat["Output format requirements"]
        OutputFormat --> StyleGuidance["Style guidance"]
        StyleGuidance --> FormatRules["Formatting rules"]
        FormatRules --> Parameters["Dynamic Parameters:<br>- Subject<br>- Paragraph count<br>- Language"]
    end
```

Sources: [Backend/gpt.py:92-123]()

## Integration with Overall System

The script generation component serves as the foundation for the entire video creation pipeline:

```mermaid
graph TD
    UserInput["User Input<br>(Video Topic)"] --> ScriptGen["Script Generation<br>generate_script()"]
    
    ScriptGen --> Script["Final Script"]
    ScriptGen --> SearchTerms["Search Terms<br>get_search_terms()"]
    ScriptGen --> Metadata["Video Metadata<br>generate_metadata()"]
    
    Script --> TTS["Text-to-Speech<br>Generation"]
    SearchTerms --> StockVideo["Stock Video<br>Search/Download"]
    
    TTS --> VideoProcess["Video<br>Processing"]
    StockVideo --> VideoProcess
    
    VideoProcess --> FinalVideo["Final Video"]
    Metadata --> YTUpload["YouTube Upload"]
    FinalVideo --> YTUpload
```

Sources: [Backend/gpt.py:69-156](), [Backend/gpt.py:159-231](), [Backend/gpt.py:234-268]()

## Error Handling

The script generation system includes several error handling mechanisms:

1. **AI Model Selection**: Validates that the selected AI model is supported
2. **Response Cleaning**: Removes unwanted formatting and markdown
3. **JSON Parsing**: Handles malformed JSON responses when extracting search terms
4. **Empty Response Detection**: Checks if AI returned empty content

These error handling mechanisms ensure the system can recover from common issues and provide meaningful feedback.

Sources: [Backend/gpt.py:64-65](), [Backend/gpt.py:132-155](), [Backend/gpt.py:205-224]()

## Usage Example

The script generation module is typically called by the backend API when processing a video generation request. The flow typically follows these steps:

1. User submits a video topic through the frontend
2. Backend calls `generate_script()` with the topic and user preferences
3. The generated script is passed to the TTS module
4. Backend calls `get_search_terms()` to find relevant stock footage
5. If YouTube upload is enabled, `generate_metadata()` creates the necessary metadata

Sources: [Backend/gpt.py:69-156](), [Backend/gpt.py:159-231](), [Backend/gpt.py:234-268]()

## Technical Considerations

- **API Keys**: OpenAI and Google Gemini integration require valid API keys in the .env file
- **G4F Fallback**: The system can use G4F as a free alternative when API keys aren't available
- **Language Support**: The script generation supports multiple languages through the voice parameter
- **Customization**: Users can provide their own prompts for complete control over script generation

Sources: [Backend/gpt.py:14-20](), [Backend/gpt.py:38-66](), [Backend/gpt.py:94-123]()

---

# Page: Stock Video Search

# Stock Video Search

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Backend/search.py](Backend/search.py)

</details>



## Purpose and Scope

This document details the Stock Video Search component of the MoneyPrinter system, which is responsible for finding and retrieving relevant stock videos from Pexels based on search terms derived from the generated script. The component serves as a bridge between script generation and video processing in the automated YouTube Shorts creation pipeline. For information about how these videos are processed and combined, see [Video Processing Pipeline](#3.5).

## Overview

The Stock Video Search component queries the Pexels API to find high-quality stock videos that match the specified search terms. It filters results based on minimum duration requirements and selects the highest resolution version of each video for download.

```mermaid
flowchart LR
    subgraph "MoneyPrinter System"
        A["Script Generation"] --> B["Extract Search Terms"]
        B --> C["Stock Video Search"]
        C --> D["Video Processing"]
    end
    
    subgraph "External Services" 
        E["Pexels API"]
    end
    
    C <-->|"API Requests/Responses"| E
```

Sources: [Backend/search.py:6-66]()

## Implementation

The Stock Video Search functionality is implemented in the `search_for_stock_videos` function within the `search.py` file. This function:

1. Constructs and sends a request to the Pexels API
2. Processes the API response to extract video information
3. Filters videos based on minimum duration
4. Selects the highest resolution version of each video
5. Returns a list of video URLs

```mermaid
sequenceDiagram
    participant MP as "MoneyPrinter Backend"
    participant SF as "search_for_stock_videos()"
    participant PA as "Pexels API"
    
    MP->>SF: Call with query, api_key, it, min_dur
    SF->>SF: Build API request headers
    SF->>SF: Construct query URL
    SF->>PA: Send GET request
    PA-->>SF: Return JSON response
    SF->>SF: Parse response
    SF->>SF: Filter videos by duration
    SF->>SF: Select highest resolution for each video
    SF-->>MP: Return list of video URLs
```

Sources: [Backend/search.py:6-66]()

## Function Details

### `search_for_stock_videos`

**Function signature:**
```python
def search_for_stock_videos(query: str, api_key: str, it: int, min_dur: int) -> List[str]
```

**Parameters:**
- `query`: The search term to find relevant stock videos
- `api_key`: Pexels API authorization key
- `it`: Number of videos to retrieve per search term
- `min_dur`: Minimum duration (in seconds) for videos to be included

**Return value:**
- A list of URLs pointing to the selected stock videos

Sources: [Backend/search.py:6-16]()

## Process Flow

The Stock Video Search process follows these steps:

1. **API Authentication**: The function builds request headers with the Pexels API key for authentication.
2. **Search Query Construction**: A URL is constructed with the search query and number of results to retrieve.
3. **API Request**: The function sends a GET request to the Pexels search endpoint.
4. **Response Processing**: The JSON response is parsed to extract video information.
5. **Video Filtering**: Videos shorter than the minimum duration are filtered out.
6. **Resolution Selection**: For each video, the function examines all available formats and selects the one with the highest resolution.
7. **URL Collection**: Valid video URLs are collected into a list.
8. **Result Reporting**: The function reports how many videos were found for each search term.

```mermaid
flowchart TD
    A["Input: query, api_key, it, min_dur"] --> B["Build API Headers"]
    B --> C["Construct Search URL"]
    C --> D["Send GET Request to Pexels API"]
    D --> E["Parse JSON Response"]
    E --> F["Loop Through Videos"]
    F --> G{"Duration ≥ min_dur?"}
    G -->|"No"| F
    G -->|"Yes"| H["Extract Video Files"]
    H --> I["Loop Through File Formats"]
    I --> J{"Is Valid URL?"}
    J -->|"No"| I
    J -->|"Yes"| K{"Higher Resolution?"}
    K -->|"No"| I
    K -->|"Yes"| L["Save URL & Resolution"]
    L --> M{"All Formats Checked?"}
    M -->|"No"| I
    M -->|"Yes"| N{"URL Found?"}
    N -->|"No"| F
    N -->|"Yes"| O["Add URL to Results"]
    O --> P{"All Videos Checked?"}
    P -->|"No"| F
    P -->|"Yes"| Q["Return Video URLs"]
```

Sources: [Backend/search.py:18-66]()

## Pexels API Integration

The component integrates with the Pexels API to search for stock videos. The API endpoint used is:

```
https://api.pexels.com/videos/search
```

The request includes:
- A query parameter for the search term
- The number of results per page (`per_page`)
- Authorization header with the Pexels API key

The response is a JSON object containing an array of video objects, each with metadata and available file formats.

Sources: [Backend/search.py:18-30]()

## Video Selection Logic

The component implements a selection algorithm to choose the highest quality video from the search results:

1. **Duration Filtering**: Videos shorter than the specified minimum duration are skipped
   ```python
   if response["videos"][i]["duration"] < min_dur:
       continue
   ```

2. **Quality Selection**: For each video, the component loops through all available file formats and selects the one with the highest resolution (width × height)
   ```python
   if (video["width"]*video["height"]) > video_res:
       temp_video_url = video["link"]
       video_res = video["width"]*video["height"]
   ```

3. **URL Validation**: Only URLs containing `.com/video-files` are considered valid for downloading

Sources: [Backend/search.py:33-57]()

## Error Handling

The component implements basic error handling to manage cases where:
- No videos are found for a search term
- The API response is not in the expected format
- Other exceptions occur during processing

When errors occur, the function prints a colored error message and continues operation where possible.

Sources: [Backend/search.py:58-60]()

## Integration with the MoneyPrinter System

The Stock Video Search component is called after script generation and search term extraction. The retrieved video URLs are passed to the Video Processing component, which downloads and assembles them into the final video.

| System Component | Input to Stock Video Search | Output from Stock Video Search |
|------------------|-----------------------------|---------------------------------|
| Script Generation | Generates the search terms | - |
| Stock Video Search | Receives search terms | Produces list of video URLs |
| Video Processing | - | Receives list of video URLs for download |

Sources: [Backend/search.py:6-66]()

---

# Page: Video Processing Pipeline

# Video Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Backend/tiktokvoice.py](Backend/tiktokvoice.py)
- [Backend/utils.py](Backend/utils.py)
- [Backend/video.py](Backend/video.py)

</details>



## Purpose and Scope

This document describes the video processing pipeline of the MoneyPrinter system, which is responsible for transforming raw inputs (scripts, stock videos, and audio) into the final YouTube Shorts video. The pipeline handles video downloading, combination, subtitle generation, and final video assembly with synchronized audio and text.

For information about script generation, see [Script Generation](#3.3), and for details on how stock videos are searched and retrieved, see [Stock Video Search](#3.4).

## Pipeline Overview

The video processing pipeline is a critical component that ties together several other subsystems to produce the final video output. It consists of several stages that transform raw inputs into a polished, ready-to-upload YouTube Short.

```mermaid
flowchart TD
    subgraph "Inputs"
        A["Stock Video URLs"]
        B["Script Text"]
        C["Voice Selection"]
    end

    subgraph "Processing"
        D["Video Downloading"]
        E["Video Combination"]
        F["Text-to-Speech"]
        G["Subtitle Generation"]
        H["Final Video Assembly"]
    end

    subgraph "Output"
        I["Completed Video"]
    end

    A --> D
    D --> E
    B --> F
    F --> G
    F --> H
    B --> G
    E --> H
    G --> H
    H --> I
```

Sources: [Backend/video.py:21-37](), [Backend/video.py:146-205](), [Backend/video.py:208-248](), [Backend/tiktokvoice.py:121-207]()

## Video Processing Components

The pipeline consists of several key functional components that work together to create the final video:

```mermaid
classDiagram
    class "save_video()" {
        Download videos from URLs
        Save to temporary directory
    }
    
    class "combine_videos()" {
        Merge multiple stock videos
        Resize to vertical format
        Crop and standardize dimensions
        Create seamless video background
    }
    
    class "generate_subtitles()" {
        Create SRT subtitle file
        Use AssemblyAI or local generation
        Equalize subtitles for readability
    }
    
    class "generate_video()" {
        Composite video with subtitles
        Add TTS audio
        Create final output file
    }
    
    class "tts()" {
        Convert script to speech
        Support multiple voices
        Handle long text via chunking
    }
    
    "save_video()" --> "combine_videos()"
    "tts()" --> "generate_subtitles()"
    "combine_videos()" --> "generate_video()"
    "generate_subtitles()" --> "generate_video()"
    "tts()" --> "generate_video()"
```

Sources: [Backend/video.py:21-37](), [Backend/video.py:146-205](), [Backend/video.py:208-248](), [Backend/video.py:40-144](), [Backend/tiktokvoice.py:121-207]()

## Video Preparation Process

### 1. Video Downloading

The pipeline begins by downloading stock videos from their source URLs using the `save_video()` function. Each video is assigned a unique UUID and saved to a temporary directory.

```mermaid
sequenceDiagram
    participant "Pipeline" as P
    participant "save_video()" as SV
    participant "Network" as N
    participant "FileSystem" as FS
    
    P->>SV: video_url, directory
    SV->>N: HTTP GET request
    N-->>SV: video content
    SV->>SV: Generate UUID
    SV->>FS: Write file to temp directory
    SV-->>P: Return video_path
```

Sources: [Backend/video.py:21-37]()

### 2. Video Combination

Multiple stock videos are combined into a continuous video stream using the `combine_videos()` function. This process involves:

1. Calculating required duration for each clip
2. Processing each video clip:
   - Removing audio
   - Adjusting clip duration
   - Setting frame rate to 30 FPS
   - Standardizing dimensions (1080×1920 for vertical format)
3. Concatenating all clips into a single video file

The function handles aspect ratio differences by cropping videos to maintain a 9:16 ratio (0.5625) which is optimal for YouTube Shorts.

```mermaid
flowchart TD
    A["Input: video_paths, max_duration, max_clip_duration, threads"] --> B["Calculate required clip duration"]
    B --> C["For each video path"]
    C --> D["Load video and remove audio"]
    D --> E["Adjust clip duration"]
    E --> F["Set framerate to 30 FPS"]
    F --> G["Crop to 9:16 aspect ratio"]
    G --> H["Resize to 1080×1920"]
    H --> I["Add to clips list"]
    I --> J{{"More videos?"}}
    J -->|"Yes"| C
    J -->|"No"| K["Concatenate all clips"]
    K --> L["Write final combined video"]
    L --> M["Return combined video path"]
```

Sources: [Backend/video.py:146-205]()

## Subtitle Generation

The system supports two methods for generating subtitles:

1. **AssemblyAI Integration**: Uses speech recognition to generate accurately timed subtitles from the audio file
2. **Local Generation**: Creates subtitles based on the original script and timing of audio clips

The `generate_subtitles()` function serves as the entry point, deciding which method to use based on whether an AssemblyAI API key is configured.

```mermaid
flowchart TD
    A["generate_subtitles()"] --> B{"AssemblyAI API Key available?"}
    
    B -->|"Yes"| C["__generate_subtitles_assemblyai()"]
    B -->|"No"| D["__generate_subtitles_locally()"]
    
    C --> E["Use AssemblyAI to transcribe audio"]
    E --> F["Return SRT format subtitles"]
    
    D --> G["Calculate timing for each sentence"]
    G --> H["Create SRT format manually"]
    
    F --> I["Save subtitles to file"]
    H --> I
    
    I --> J["Equalize subtitles with srt_equalizer"]
    J --> K["Return subtitles_path"]
```

The system also applies subtitle equalization to ensure that subtitles are readable and properly formatted, limiting the maximum number of characters per line.

Sources: [Backend/video.py:40-143]()

## Final Video Generation

The final step in the pipeline is combining all elements—the background video, text-to-speech audio, and subtitles—into a cohesive output video using the `generate_video()` function.

```mermaid
sequenceDiagram
    participant "Pipeline" as P
    participant "generate_video()" as GV
    participant "TextClip" as TC
    participant "SubtitlesClip" as SC
    participant "VideoFileClip" as VFC
    participant "AudioFileClip" as AFC
    participant "CompositeVideoClip" as CVC
    
    P->>GV: combined_video_path, tts_path, subtitles_path, threads, subtitles_position, text_color
    GV->>TC: Create text generator with styling
    GV->>SC: Create subtitles clip
    GV->>VFC: Load combined video
    GV->>CVC: Composite video with subtitles
    GV->>AFC: Load TTS audio
    GV->>CVC: Set audio track
    GV->>CVC: Write final output video
    GV-->>P: Return output path
```

Key aspects of the final video generation:

1. **Text Styling**: Configurable text color and stroke effects for subtitle visibility
2. **Subtitle Positioning**: Adjustable vertical and horizontal placement
3. **Composite Creation**: Layering subtitles over the background video
4. **Audio Integration**: Adding the generated TTS audio track

The function leverages the MoviePy library to handle the video composition and rendering.

Sources: [Backend/video.py:208-248]()

## Text-to-Speech Integration

The video processing pipeline integrates with the TikTok Voice TTS system through the `tts()` function in `tiktokvoice.py`. This function:

1. Verifies service availability
2. Validates voice selection from available options
3. Processes text (splitting long text into chunks if needed)
4. Generates audio via API calls
5. Saves the resulting audio file

For long scripts, the system uses multi-threading to process text chunks in parallel, then concatenates the resulting audio fragments.

```mermaid
flowchart TD
    A["tts()"] --> B["Check TTS service availability"]
    B --> C{"Is service available?"}
    
    C -->|"No"| D["Try alternate endpoint"]
    D --> C
    
    C -->|"Yes"| E{"Text length < 300 chars?"}
    
    E -->|"Yes"| F["Generate audio in single request"]
    
    E -->|"No"| G["Split text into chunks"]
    G --> H["Create thread for each chunk"]
    H --> I["Generate audio for each chunk"]
    I --> J["Join all threads"]
    J --> K["Concatenate audio data"]
    
    F --> L["Save audio file"]
    K --> L
    
    L --> M["Return"]
```

Sources: [Backend/tiktokvoice.py:121-207]()

## Pipeline Data Flow

The complete data flow through the video processing pipeline illustrates how different components interact to transform inputs into the final video:

```mermaid
flowchart TD
    subgraph "Input"
        A1["Script Text"] 
        A2["Stock Video URLs"]
        A3["Voice Selection"]
        A4["Configuration Options"]
    end
    
    subgraph "Video Processing"
        B1["save_video()"]
        B2["tts()"]
        B3["combine_videos()"]
        B4["generate_subtitles()"]
        B5["generate_video()"]
    end
    
    subgraph "File System"
        C1["Temporary Video Files"]
        C2["TTS Audio File"]
        C3["Combined Video File"]
        C4["SRT Subtitle File"]
        C5["Output Video File"]
    end
    
    A2 --> B1
    B1 --> C1
    
    A1 --> B2
    A3 --> B2
    B2 --> C2
    
    C1 --> B3
    A4 --> B3
    B3 --> C3
    
    C2 --> B4
    A1 --> B4
    A3 --> B4
    B4 --> C4
    
    C3 --> B5
    C2 --> B5
    C4 --> B5
    A4 --> B5
    B5 --> C5
```

Sources: [Backend/video.py:21-37](), [Backend/video.py:105-143](), [Backend/video.py:146-205](), [Backend/video.py:208-248](), [Backend/tiktokvoice.py:121-207]()

## Technical Specifications and Constraints

The video processing pipeline has several technical specifications and constraints:

| Parameter | Value | Description |
|-----------|-------|-------------|
| Video Resolution | 1080×1920 | Standard vertical format for YouTube Shorts |
| Aspect Ratio | 9:16 (0.5625) | Maintained throughout processing |
| Frame Rate | 30 FPS | Standard for smooth playback |
| Subtitle Format | SRT | Industry standard subtitle format |
| TTS Text Limit | 300 chars | Maximum length per TTS API call |
| Subtitle Style | Configurable | Font, size, color, stroke width and position |

Sources: [Backend/video.py:146-205](), [Backend/video.py:208-248](), [Backend/tiktokvoice.py:74-75]()

## Integration with Other Components

The video processing pipeline interfaces with other MoneyPrinter components:

1. **Script Generation**: Receives the generated script text as input for TTS and subtitle generation
2. **Stock Video Search**: Receives URLs to stock videos that form the visual background
3. **YouTube Upload**: Provides the final video for optional upload to YouTube

For detailed information on these components, see [Script Generation](#3.3), [Stock Video Search](#3.4), and [YouTube Integration](#3.6).

Sources: [Backend/video.py:105-143](), [Backend/video.py:21-37]()

---

# Page: YouTube Integration

# YouTube Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Backend/youtube.py](Backend/youtube.py)

</details>



## Purpose and Scope

This document details the YouTube integration functionality within the MoneyPrinter system, which enables automatic uploading of generated videos to YouTube. The integration is an optional component that activates when proper API credentials are provided. For information about the overall video processing pipeline, see [Video Processing Pipeline](#3.5).

## Overview

The YouTube integration module provides a streamlined way to upload generated videos directly to YouTube without manual intervention. This component connects to the YouTube Data API v3 using OAuth 2.0 authentication and handles the entire upload process including retries and error handling.

```mermaid
graph TD
    subgraph "MoneyPrinter System"
        VidGen["Video Generation"]
        YTInt["YouTube Integration Module"]
    end
    
    subgraph "External Services"
        YTAPI["YouTube Data API v3"]
    end
    
    VidGen -->|"Generated Video File"| YTInt
    YTInt -->|"OAuth 2.0 Authentication"| YTAPI
    YTInt -->|"Upload Video"| YTAPI
    YTAPI -->|"Video ID & Status"| YTInt
    
    classDef system stroke:#333,stroke-width:2px;
    classDef external stroke:#333,stroke-width:1px;
    
    class VidGen,YTInt system;
    class YTAPI external;
```

Sources: [Backend/youtube.py:1-199]()

## Authentication Process

The YouTube integration uses OAuth 2.0 for secure authentication with the YouTube API. This process requires setup of API credentials through the Google Cloud Console.

```mermaid
sequenceDiagram
    participant App as "MoneyPrinter App"
    participant Auth as "get_authenticated_service()"
    participant Storage as "OAuth Storage"
    participant Flow as "OAuth Flow"
    participant YT as "YouTube API"
    
    App->>Auth: Request authentication
    Auth->>Storage: Check for stored credentials
    
    alt Credentials exist and valid
        Storage-->>Auth: Return valid credentials
    else Credentials missing or invalid
        Auth->>Flow: Initialize OAuth flow
        Flow->>App: Prompt user for authentication
        App-->>Flow: User completes authentication
        Flow->>Storage: Store new credentials
        Flow-->>Auth: Return new credentials
    end
    
    Auth->>YT: Build YouTube service with credentials
    YT-->>App: Return authenticated service
```

Sources: [Backend/youtube.py:63-82]()

## Authentication Setup Requirements

The integration requires specific files for authentication:

1. **Client Secrets File**: `client_secret.json` - Contains OAuth 2.0 credentials
2. **OAuth Token Storage**: `main.py-oauth2.json` - Stores authentication tokens

Both files are listed in `.gitignore` for security reasons:

| File | Purpose | How to Obtain |
|------|---------|--------------|
| `client_secret.json` | Contains API credentials | Google Cloud Console |
| `main.py-oauth2.json` | Stores OAuth tokens | Generated during first authentication |

Sources: [.gitignore:14-15](), [Backend/youtube.py:32]()

## YouTube Upload Process

The upload process involves several steps, from preparing the upload request to handling the actual file transfer with retry logic.

```mermaid
flowchart TD
    A["upload_video()"] --> B["get_authenticated_service()"]
    B --> C["Retrieve channel ID"]
    C --> D["initialize_upload()"]
    D --> E["Prepare video metadata"]
    E --> F["Create media upload request"]
    F --> G["resumable_upload()"]
    
    subgraph "Error Handling"
        G --> H{Error occurred?}
        H -->|Yes| I{Retriable error?}
        I -->|Yes| J["Exponential backoff"]
        J --> G
        I -->|No| K["Raise exception"]
        H -->|No| L["Return response"]
    end
    
    L --> M["Return video response"]
```

Sources: [Backend/youtube.py:163-198](), [Backend/youtube.py:84-121](), [Backend/youtube.py:123-162]()

## Key Components

### YouTube Service Authentication

The `get_authenticated_service()` function handles OAuth 2.0 authentication with the YouTube API:

```mermaid
graph TD
    A["get_authenticated_service()"] --> B["Create OAuth flow from client_secret.json"]
    B --> C["Check for existing credentials"]
    C --> D{"Credentials valid?"}
    D -->|Yes| E["Create YouTube service with credentials"]
    D -->|No| F["Run OAuth flow to get new credentials"]
    F --> E
    E --> G["Return authenticated YouTube service"]
```

Sources: [Backend/youtube.py:63-82]()

### Video Upload Initialization

The `initialize_upload()` function prepares and initiates the video upload:

```mermaid
graph TD
    A["initialize_upload()"] --> B["Process keywords to tags"]
    B --> C["Create video metadata body"]
    C --> D["Create videos.insert request"]
    D --> E["Call resumable_upload with request"]
    E --> F["Return upload response"]
```

Sources: [Backend/youtube.py:84-121]()

### Resumable Upload Process

The `resumable_upload()` function implements chunked uploading with retry logic:

```mermaid
graph TD
    A["resumable_upload()"] --> B["Initialize response and error tracking"]
    B --> C["Attempt to upload next chunk"]
    C --> D{"Upload successful?"}
    D -->|Yes| E["Return response with video ID"]
    D -->|No| F{"Retriable error?"}
    F -->|Yes| G["Calculate backoff time"]
    G --> H["Sleep and retry"]
    H --> C
    F -->|No| I["Raise exception"]
```

Sources: [Backend/youtube.py:123-162]()

## Usage

The primary entry point is the `upload_video()` function which accepts the following parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| video_path | string | Path to the video file to upload |
| title | string | Title for the YouTube video |
| description | string | Description for the YouTube video |
| category | string | YouTube category ID (numeric) |
| keywords | string | Comma-separated keywords for the video |
| privacy_status | string | Privacy setting: "public", "private", or "unlisted" |

Example function call (from Python):

```python
response = upload_video(
    video_path="output/final_video.mp4",
    title="My Auto-Generated Video",
    description="This video was created with MoneyPrinter",
    category="22",  # People & Blogs category
    keywords="moneyprinter,auto-generated,shorts",
    privacy_status="unlisted"
)
```

Sources: [Backend/youtube.py:163-198]()

## OAuth Scopes

The integration requests the following permission scopes:

1. `https://www.googleapis.com/auth/youtube.upload` - For video uploading
2. `https://www.googleapis.com/auth/youtube` - For general YouTube account access
3. `https://www.googleapis.com/auth/youtubepartner` - For partner features

Sources: [Backend/youtube.py:36-39]()

## Error Handling

The integration implements sophisticated error handling:

1. **Retryable Errors**:
   - HTTP errors with status codes 500, 502, 503, 504
   - Network-related errors (HttpLib2Error, IOError, ServerNotFoundError)

2. **Exponential Backoff**:
   - Maximum of 10 retry attempts
   - Wait time increases exponentially between retries
   - Random jitter to prevent synchronized retries

3. **Authentication Errors**:
   - Special handling for 401 and 403 errors
   - Attempts to refresh credentials when authentication fails

Sources: [Backend/youtube.py:17-27](), [Backend/youtube.py:123-162](), [Backend/youtube.py:183-198]()

## YouTube API Integration Architecture

```mermaid
graph TD
    subgraph "YouTube Integration Module"
        upload["upload_video()"]
        auth["get_authenticated_service()"]
        init["initialize_upload()"]
        resume["resumable_upload()"]
    end
    
    subgraph "Authentication"
        flow["flow_from_clientsecrets()"]
        storage["Storage()"]
        creds["credentials"]
        build["build() YouTube Service"]
    end
    
    subgraph "YouTube API"
        channels["channels().list()"]
        videos["videos().insert()"]
        next_chunk["next_chunk()"]
    end
    
    upload --> auth
    upload --> channels
    upload --> init
    
    auth --> flow
    auth --> storage
    auth --> creds
    auth --> build
    
    init --> videos
    init --> resume
    
    resume --> next_chunk
```

Sources: [Backend/youtube.py:1-199]()

## System Context

In the broader MoneyPrinter system, the YouTube integration is the final optional step in the video generation pipeline:

```mermaid
graph LR
    subgraph "MoneyPrinter Process Flow"
        A["Script Generation"]
        B["Stock Video Search"]
        C["Text-to-Speech"]
        D["Video Processing"]
        E["YouTube Upload"]
    end
    
    A --> B
    B --> D
    C --> D
    D --> E
    
    subgraph "upload_video() Function"
        E1["Authenticate"]
        E2["Prepare Metadata"]
        E3["Initialize Upload"]
        E4["Chunked Upload"]
        E5["Handle Errors"]
    end
    
    E --> E1
    E1 --> E2
    E2 --> E3
    E3 --> E4
    E4 --> E5
```

Sources: [Backend/youtube.py:163-198]()

## Troubleshooting

Common issues and solutions for YouTube integration:

| Issue | Possible Cause | Solution |
|-------|---------------|----------|
| Missing Client Secrets | `client_secret.json` not present | Create project in Google Cloud Console and download OAuth credentials |
| Authentication Failures | Expired or invalid tokens | Delete `main.py-oauth2.json` to trigger reauthentication |
| Upload Quota Exceeded | YouTube API daily quota limits | Wait for quota reset or use a different Google account |
| Upload Failures | Network issues or server errors | The system will automatically retry; check network connection |
| "Video is too large" errors | Video exceeds YouTube limits | Reduce video resolution or duration |

Sources: [Backend/youtube.py:44-58](), [Backend/youtube.py:183-198]()

---

# Page: Usage Guide

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Frontend/index.html](Frontend/index.html)
- [Local.md](Local.md)
- [README.md](README.md)

</details>



This guide explains how to use the MoneyPrinter system to generate YouTube Shorts videos automatically. It covers the basic usage flow as well as advanced configuration options. For installation instructions, see [Installation and Setup](#2), and for technical details about the system architecture, see [System Architecture](#3).

## Getting Started

MoneyPrinter provides a simple web interface for generating YouTube Shorts. The basic workflow involves:

1. Entering a video topic
2. Configuring optional settings
3. Generating the video
4. Accessing the final output

```mermaid
flowchart TD
    A["Access Web Interface"] --> B["Enter Video Topic"]
    B --> C["Configure Options (Optional)"]
    C --> D["Click 'Generate' Button"]
    D --> E["Wait for Processing"]
    E --> F["Access Final Video"]
    
    style A stroke-width:2px
    style F stroke-width:2px
```

Sources: [Frontend/index.html:27-33](), [Local.md:38-46]()

## Basic Interface

The web interface consists of these main components:

1. **Subject Field** - Required input where you specify your video topic
2. **Advanced Options** - Expandable section with additional settings
3. **Generate Button** - Initiates the video creation process
4. **Cancel Button** - Appears during generation to abort the process

```mermaid
graph TD
    subgraph "MoneyPrinter Interface"
        A["Subject Field"] --> B["Generate Button"]
        C["Advanced Options Toggle"] --> D["Advanced Options Panel"]
        D --> B
        B --> E["Processing State"]
        E --> F["Cancel Button"]
        E --> G["Final Video"]
    end
```

Sources: [Frontend/index.html:25-217]()

## Video Subject Input

The subject field is where you specify the topic of your YouTube Short. This is the only required input for generating a video.

- Enter a clear, specific topic in the text area
- More detailed topics generally produce better results
- The AI will use this input to generate a script about the topic

Example inputs:
- "The history of cryptocurrency and its impact on modern banking"
- "How artificial intelligence is changing the job market"
- "Top 5 tourist destinations in Japan"

Sources: [Frontend/index.html:27-34](), [Local.md:42]()

## Advanced Configuration Options

To access advanced options, click the "Show Advanced Options" button below the subject field.

```mermaid
graph TD
    subgraph "Advanced Options"
        A["AI Model"] --> K["g4f, GPT-3.5, GPT-4, Gemini"]
        B["Voice"] --> L["Multiple TikTok Voice Options"]
        C["Subtitles Position"] --> M["Position Options"]
        D["Subtitles Color"] --> N["Color Options"]
        E["ZIP URL"] --> O["Custom Music ZIP"]
        F["Threads"] --> P["Processing Threads"]
        G["Paragraph Number"] --> Q["Script Length"]
        H["Custom Prompt"] --> R["AI Prompt Override"]
        I["Upload to YouTube"] --> S["YouTube Integration"]
        J["Use Music"] --> T["Background Music Toggle"]
    end
```

Sources: [Frontend/index.html:35-204]()

### Available Configuration Options

| Option | Description | Default Value | Notes |
|--------|-------------|---------------|-------|
| AI Model | Model used for script generation | g4f (Free) | Other options require API keys |
| Voice | Text-to-speech voice | Ghost Face | Multiple languages available |
| Subtitles Position | Placement on screen | Center - Top | Various positions available |
| Subtitles Color | Color of text | Yellow | Multiple colors available |
| ZIP URL | URL to custom music ZIP | Empty | For custom background music |
| Threads | Number of processing threads | 2 | Higher values may improve performance |
| Paragraph Number | Number of script paragraphs | 1 | Controls video length |
| Custom Prompt | Override default AI prompt | Empty | For customized AI instructions |
| Upload to YouTube | Enable auto-uploading | Off | Requires additional setup |
| Use Music | Add background music | Off | Uses random music from library |
| Reuse Choices | Remember settings | Off | Persists your configuration |

Sources: [Frontend/index.html:42-204](), [Local.md:47-57]()

### AI Models

MoneyPrinter supports multiple AI models for script generation:

- **g4f** (Free) - Default option that requires no API key
- **GPT-3.5 Turbo** - Requires OpenAI API key
- **GPT-4** - Requires OpenAI API key with GPT-4 access
- **Gemini Pro** - Requires Google Gemini API key

For information on configuring API keys, see [External Service Configuration](#5).

Sources: [Frontend/index.html:42-52]()

### Voice Options

The system uses TikTok's text-to-speech API with numerous voice options across different languages and styles. Some popular options include:

- Character voices (Ghost Face, Chewbacca, C3PO, Stitch)
- Regional English accents (AU, UK, US)
- Multiple languages (French, German, Spanish, Portuguese, Japanese, etc.)
- Special styles (Narrator, Wacky, Peaceful)

The voice selection affects the overall tone and feel of your video.

Sources: [Frontend/index.html:53-99](), [README.md:21-23]()

### Subtitle Configuration

You can customize how subtitles appear in your video:

- **Position**: Choose from 7 different placement options (top, bottom, center, etc.)
- **Color**: Select from 6 color options (Yellow, Orange, Red, Blue, White, Black)

These settings help ensure your subtitles are clearly visible against your background videos.

Sources: [Frontend/index.html:101-129]()

### Music Options

To add background music to your video:

1. Enable the "Use Music" option
2. Optionally provide a custom ZIP URL containing MP3 files

If no custom ZIP is provided, MoneyPrinter will use music from its built-in library.

To use your own music collection:
1. Compress your MP3 files into a ZIP file
2. Upload to a service like Filebin
3. Provide the direct download URL in the ZIP URL field

You can also add MP3 files directly to the `Songs` folder in the MoneyPrinter directory.

Sources: [Frontend/index.html:183-192](), [Local.md:47-52]()

### Custom Prompts

For advanced users, you can override the default AI prompt:

1. Expand the advanced options panel
2. Enter your custom prompt in the text area
3. Your prompt will replace the default instructions given to the AI

This allows precise control over how the AI generates your script.

Sources: [Frontend/index.html:163-171]()

## Generating Videos

Once you've entered your subject and configured any desired options:

1. Click the "Generate" button
2. The system will show a loading indicator as it processes your request
3. During processing, a "Cancel" button will appear if you need to abort
4. When complete, you'll be notified and can access your video

The generated video will be available at `MoneyPrinter/output.mp4` in your installation directory.

```mermaid
sequenceDiagram
    participant User
    participant Frontend
    participant Backend
    participant AI as "AI Model"
    participant Pexels as "Pexels API"
    participant TTS as "TikTok TTS"
    
    User->>Frontend: Enter video subject
    User->>Frontend: Configure options
    User->>Frontend: Click "Generate"
    Frontend->>Backend: Send generation request
    Backend->>AI: Generate script
    AI-->>Backend: Return script
    Backend->>Pexels: Search for stock videos
    Pexels-->>Backend: Return video URLs
    Backend->>TTS: Generate speech from script
    TTS-->>Backend: Return audio files
    Backend->>Backend: Process video
    Backend-->>Frontend: Return completion status
    Frontend-->>User: Show completion message
```

Sources: [Frontend/index.html:206-217](), [Local.md:42-45]()

## YouTube Integration

MoneyPrinter can automatically upload your generated videos to YouTube. This requires additional configuration:

### Setup Process

```mermaid
flowchart TD
    A["Create Google Cloud Platform Project"] --> B["Enable YouTube v3 API"]
    B --> C["Create OAuth Consent Screen"]
    C --> D["Add Required API Scopes"]
    D --> E["Download client_secret.json"]
    E --> F["Add File to Backend/ Directory"]
    F --> G["Enable YouTube Upload Toggle"]
    G --> H["Generate Video"]
    H --> I["Complete Authentication When Prompted"]
```

To configure YouTube uploading:

1. Create a project in Google Cloud Platform
2. Enable the YouTube v3 API for your project
3. Create an OAuth consent screen
4. Add yourself (your YouTube account) as a test user
5. Enable the following scopes:
   - `https://www.googleapis.com/auth/youtube`
   - `https://www.googleapis.com/auth/youtube.upload`
   - `https://www.googleapis.com/auth/youtubepartner`
6. Download the `client_secret.json` file
7. Add the file to the `Backend/` directory
8. Check the "Upload to YouTube" option in the frontend

When you generate a video with YouTube upload enabled, you'll be prompted to authenticate with your Google account. This creates a `main.py-oauth2.json` file that stores your authentication for future uploads.

**Note**: Videos are uploaded as private by default. You may need to verify your API to avoid having videos locked as private.

Sources: [Local.md:59-83]()

## Troubleshooting

If you encounter issues using MoneyPrinter, check these common problems:

### TikTok Session ID Issues

The TikTok voice feature requires a valid session ID. To obtain this:
1. Log into TikTok in your browser
2. Copy the value of the `sessionid` cookie
3. Add it to your `.env` file

Sources: [README.md:21-23]()

### ImageMagick Detection Issues

If ImageMagick isn't being detected:
1. Check that the path in your `.env` file is correct
2. Use double backslashes in Windows paths: `C:\\Program Files\\ImageMagick-7.1.0-Q16\\magick.exe`

Sources: [README.md:25-33]()

### Playsound Installation Issues

If you have trouble installing the `playsound` dependency:
```bash
pip install -U wheel
pip install -U playsound
```

Sources: [README.md:35-42]()

For additional troubleshooting, see [Troubleshooting](#6) or join the Discord community for support.

---

# Page: Basic Video Generation

# Basic Video Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Frontend/app.js](Frontend/app.js)
- [Frontend/index.html](Frontend/index.html)
- [Local.md](Local.md)
- [README.md](README.md)

</details>



## Purpose and Scope

This document explains the basic process of generating videos using MoneyPrinter with minimal configuration. It covers the essential workflow from entering a video topic to receiving the final output video. For advanced customization options, see [Advanced Options](#4.2).

## User Interface for Basic Generation

The MoneyPrinter interface requires only two actions for basic video generation:

1. Enter a video subject (topic) in the text area
2. Click the "Generate" button

```mermaid
graph TD
    subgraph "Frontend Interface"
        A["videoSubject textarea"] --> B["generateButton"]
        B -- "Click Event" --> C["generateVideo() function"]
    end
    
    subgraph "API Communication"
        C -- "fetch()" --> D["POST /api/generate"]
        D -- "JSON payload" --> E["Backend Processing"]
        E -- "Response" --> F["Alert with completion message"]
    end
    
    subgraph "Output"
        E --> G["output.mp4 file in root directory"]
    end
```

Sources: [Frontend/index.html:26-39](), [Frontend/app.js:53-115]()

## Video Generation Pipeline

When a basic generation request is initiated, the system executes this pipeline:

```mermaid
flowchart TD
    subgraph "Frontend"
        A["User Input: videoSubject"] --> B["API Request via generateVideo()"]
    end
    
    subgraph "Backend Processing"
        B --> C["Script Generation"]
        C --> D["Search Term Extraction"]
        D --> E["Stock Video Search"]
        C --> F["Text-to-Speech Generation"]
        E --> G["Video Download"]
        F --> H["Audio Processing"]
        G --> I["Video Processing"]
        H --> I
        I --> J["Subtitle Addition"]
        J --> K["Final Video Assembly"]
    end
    
    subgraph "External Services"
        C -- "Uses" --> L["AI Model (g4f by default)"]
        E -- "Uses" --> M["Pexels API"]
        F -- "Uses" --> N["TikTok Voice API"]
    end
    
    K --> O["output.mp4"]
```

Sources: [Frontend/app.js:53-115](), [Local.md:38-46]()

## Core Parameters

For basic video generation, the system requires only one parameter:

| Parameter | Description | Source | Required |
|-----------|-------------|--------|----------|
| videoSubject | Topic for the video content | User input | Yes |

All other parameters use system defaults:
- AI Model: g4f (free)
- Voice: Default voice (determined by system)
- Subtitles: Yellow, centered at bottom
- No YouTube upload (manual upload required)

Sources: [Frontend/app.js:63-91](), [Frontend/index.html:28-34]()

## Generation Process Details

The generation process follows these technical steps:

1. **Frontend Request**: The user-provided topic is sent as a JSON payload to the backend API endpoint
2. **Script Generation**: The backend generates a short script about the topic using the default AI model
3. **Search Term Extraction**: Key terms are extracted from the script to use as search queries
4. **Stock Video Search**: The Pexels API is queried to find relevant stock videos
5. **Video Download**: Selected stock videos are downloaded to the local system
6. **Text-to-Speech Conversion**: The script is converted to audio using the TikTok Voice API
7. **Video Processing**: Videos, audio, and subtitles are combined using MoviePy
8. **Final Output**: The completed video is saved to the root directory

Sources: [Frontend/app.js:76-101](), [Local.md:38-46]()

## Expected Output

After successful generation (typically 2-5 minutes), the system produces:

- An alert in the frontend interface indicating completion
- A video file (`output.mp4`) in the root directory containing:
  - Relevant stock footage
  - AI-generated narration
  - Synchronized subtitles

The output video is formatted in portrait orientation, suitable for YouTube Shorts, with a default resolution of 1080x1920 pixels.

Sources: [Frontend/app.js:102-110](), [Local.md:45]()

## Basic Usage Steps

1. Navigate to the MoneyPrinter frontend (typically http://localhost:3000)
2. Enter your desired video topic in the "Subject" text area
3. Click the "Generate" button
4. Wait for the generation process to complete (indicated by an alert)
5. Find your video at `MoneyPrinter/output.mp4`

Sources: [Local.md:38-46]()

## Basic Troubleshooting

If video generation fails:

- Check your internet connection
- Verify API keys in the `.env` file are correctly set
- Ensure external services (Pexels, TikTok) are accessible
- Check that ImageMagick is properly installed and configured
- For detailed troubleshooting, see [Troubleshooting](#6)

Sources: [README.md:19-44](), [Local.md:38-46]()

---

# Page: Advanced Options

# Advanced Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Backend/main.py](Backend/main.py)
- [Frontend/app.js](Frontend/app.js)
- [Frontend/index.html](Frontend/index.html)

</details>



## Purpose and Scope

This document details the advanced configuration options available in the MoneyPrinter system that allow users to customize the video generation process beyond basic settings. These options provide fine-grained control over AI models, voice selection, visual styling, performance parameters, and output handling. For basic video generation with default settings, see [Basic Video Generation](#4.1).

## Overview of Advanced Options

Advanced options in MoneyPrinter can be accessed by clicking the "Show Advanced Options" button in the user interface. These options control various aspects of the video generation pipeline, from script creation to final output.

```mermaid
flowchart TD
    subgraph "Advanced Options Categories"
        A["AI Model Options"]
        B["Voice Selection"]
        C["Visual Customization"]
        D["Performance Settings"]
        E["Content Generation"]
        F["Output Options"]
        G["Persistence"]
    end
    
    A --> |"affects"| Script["Script Generation"]
    B --> |"affects"| Audio["TTS Generation"]
    C --> |"affects"| Visual["Video Appearance"]
    D --> |"affects"| Processing["Processing Speed"]
    E --> |"affects"| Content["Content Length & Style"]
    F --> |"affects"| Distribution["Final Distribution"]
    G --> |"affects"| UserExperience["User Experience"]
    
    Script --> VideoGeneration["Final Video Generation"]
    Audio --> VideoGeneration
    Visual --> VideoGeneration
    Processing --> VideoGeneration
    Content --> VideoGeneration
    VideoGeneration --> Distribution
```

Sources: [Frontend/index.html:36-205](), [Backend/main.py:42-338]()

## AI Model Selection

MoneyPrinter supports multiple AI models for script generation. Different models offer varying capabilities in terms of script quality, generation speed, and cost.

| Model | Description | Cost | API Key Required |
|-------|-------------|------|------------------|
| g4f (Free) | Uses free AI model providers | Free | No |
| OpenAI GPT-3.5 | More reliable, moderate quality | Paid | Yes (OpenAI) |
| OpenAI GPT-4 | Highest quality, slower generation | Paid | Yes (OpenAI) |
| Gemini Pro | Google's AI model, good balance | Paid | Yes (Google) |

The AI model selection directly impacts script generation, search term extraction, and metadata generation for YouTube uploads.

Sources: [Frontend/index.html:42-52](), [Backend/main.py:108-112](), [Backend/main.py:237]()

## Voice and Audio Options

### Voice Selection

MoneyPrinter offers extensive voice options for text-to-speech conversion, utilizing the TikTok voice API.

```mermaid
graph TD
    subgraph "Voice Categories"
        Character["Character Voices"]
        English["English Variations"]
        International["International Languages"]
        Style["Voice Styles"]
    end
    
    Character --> |"includes"| C1["Ghost Face, Chewbacca, C3PO, 
                             Stitch, Stormtrooper, Rocket"]
    
    English --> |"includes"| E1["US Female/Male
                             UK Male
                             AU Female/Male"]
    
    International --> |"includes"| I1["French, German, Spanish,
                                   Portuguese, Indonesian,
                                   Japanese, Korean"]
    
    Style --> |"includes"| S1["narrator, wacky, peaceful,
                            alto, tenor"]
    
    C1 --> TTS["TikTok Voice API"]
    E1 --> TTS
    I1 --> TTS
    S1 --> TTS
    
    TTS --> Audio["Audio Generation"]
```

The voice selection affects both the audio output and potentially the script generation, as some voice options may have language constraints. Voice selection is processed in [Backend/main.py:97-104]() and used for TTS generation in [Backend/main.py:210]().

### Background Music

Users can toggle background music integration with the "Use Music" option. When enabled, the system:

1. Downloads music from a specified ZIP URL (or uses default)
2. Selects a random song
3. Adds the song to the video at 10% volume

Sources: [Frontend/index.html:184-192](), [Backend/main.py:62-78](), [Backend/main.py:287-304]()

## Visual Customization

### Subtitle Positioning

MoneyPrinter allows precise control over subtitle placement in the generated video:

| Position Option | Description |
|-----------------|-------------|
| Center - Top | Centered horizontally, aligned to top |
| Center - Bottom | Centered horizontally, aligned to bottom |
| Center - Center | Centered both horizontally and vertically |
| Left - Center | Left-aligned, centered vertically |
| Left - Bottom | Left-aligned, aligned to bottom |
| Right - Center | Right-aligned, centered vertically |
| Right - Bottom | Right-aligned, aligned to bottom |

### Subtitle Color

The text color of subtitles can be customized with these preset options:

| Color | Hex Code |
|-------|----------|
| Yellow (Default) | #FFFF00 |
| Orange | #f4a261 |
| Red | #e63946 |
| Blue | #1d3557 |
| White | #fff |
| Black | #03071e |

Both subtitle position and color are sent to the backend and applied during the final video generation process.

Sources: [Frontend/index.html:101-130](), [Backend/main.py:59-60](), [Backend/main.py:231]()

## Performance Options

### Thread Count

Users can specify the number of threads to use for video processing. Higher thread counts can improve performance on multi-core systems but may cause stability issues on systems with limited resources. The default value is 2 threads.

This setting affects two key processing steps:
1. Video combination: [Backend/main.py:227]()
2. Final video generation: [Backend/main.py:231]()
3. Final video export: [Backend/main.py:304]()

Sources: [Frontend/index.html:140-150](), [Backend/main.py:58]()

## Content Generation Options

### Paragraph Count

The paragraph number setting controls how many paragraphs the generated script will contain. This directly affects video length, with more paragraphs resulting in longer videos. The default value is 1 paragraph.

### Custom Prompt

Users can provide a custom prompt to override the default script generation prompt. This gives advanced users precise control over the script's style, tone, and content structure.

```mermaid
sequenceDiagram
    participant User
    participant Frontend
    participant Backend
    participant AI as "AI Model"
    
    User->>Frontend: Enter custom prompt
    User->>Frontend: Select paragraph count
    Frontend->>Backend: Send parameters
    Backend->>AI: Generate script with custom 
                  prompt and paragraph count
    AI-->>Backend: Return customized script
    Backend-->>Frontend: Process video with 
                       custom content
    Frontend-->>User: Display completed video
```

Sources: [Frontend/index.html:151-171](), [Backend/main.py:56-57](), [Backend/main.py:84](), [Backend/main.py:108]()

## Output Options

### YouTube Upload

When the "Upload to YouTube" option is enabled, MoneyPrinter will automatically upload the generated video to YouTube after completion. This requires:

1. A valid `client_secret.json` file in the Backend directory
2. Proper YouTube API configuration

The system generates metadata (title, description, keywords) based on the video subject and script, then uploads the video with "private" visibility by default.

Sources: [Frontend/index.html:172-183](), [Backend/main.py:66](), [Backend/main.py:247-285]()

## Persistence Options

The "Reuse Choices" toggle allows users to save their advanced option selections between sessions. When enabled:

1. All form values are saved to the browser's localStorage
2. Values are automatically loaded when the page is reopened
3. Settings persist across browser sessions

This feature is implemented in [Frontend/app.js:126-168]() and handles both toggle switches and form field values.

## Advanced Options Data Flow

The following diagram illustrates how advanced options flow through the MoneyPrinter system from frontend to final output:

```mermaid
graph TD
    subgraph "Frontend Interface"
        UI["HTML Form Elements"]
        JS["JavaScript Data Collection"]
    end
    
    subgraph "Backend Processing"
        API["generate Endpoint"]
        Script["Script Generation"]
        Video["Video Processing"]
        Audio["Audio Generation"]
        Output["Output Handling"]
    end
    
    UI --> |"user input"| JS
    JS --> |"/api/generate POST"| API
    
    API --> |"aiModel, customPrompt,
              paragraphNumber"| Script
    API --> |"voice"| Audio
    API --> |"threads, 
              subtitlesPosition,
              color"| Video
    API --> |"useMusic,
              automateYoutubeUpload"| Output
    
    Script --> Video
    Audio --> Video
    Video --> Output
```

Sources: [Frontend/app.js:79-91](), [Backend/main.py:42-338]()

## Advanced Options Selection Guide

When deciding which advanced options to use, consider the following guidelines:

| Goal | Recommended Settings |
|------|----------------------|
| Fastest generation | AI Model: g4f, Paragraphs: 1, Threads: Maximum available |
| Highest quality | AI Model: GPT-4, Paragraphs: 2-3, Voice: Standard voices |
| Maximum comedy | AI Model: GPT-3.5/GPT-4, Voice: Character voices (Stitch, etc.) |
| Professional videos | Voice: narrator/standard, Subtitle Position: Bottom, Music: Enabled |
| Automated workflow | YouTube Upload: Enabled, Reuse Choices: Enabled |
| Creative control | Custom Prompt: Enabled with detailed instructions |

Sources: [Frontend/index.html:38-205](), [Backend/main.py:42-338]()

---

# Page: External Service Configuration

# External Service Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [EnvironmentVariables.md](EnvironmentVariables.md)

</details>



This document explains how to configure and utilize the external services required and optionally used by the MoneyPrinter system. MoneyPrinter relies on several third-party APIs and tools to generate YouTube Shorts, each requiring specific credentials or binary paths to function properly.

## Overview of External Service Dependencies

MoneyPrinter integrates with multiple external services to perform various functions in the video generation pipeline. These services are divided into required and optional categories.

```mermaid
flowchart TD
    subgraph "MoneyPrinter System"
        Core["MoneyPrinter Core"]
    end

    subgraph "Required Services"
        TikTok["TikTok Voice API"]
        Pexels["Pexels API"]
        ImageMagick["ImageMagick Binary"]
    end

    subgraph "Optional Services"
        OpenAI["OpenAI API"]
        Gemini["Google Gemini API"]
        AssemblyAI["AssemblyAI API"]
        YouTube["YouTube API"]
    end

    Core -->|"Text-to-Speech"| TikTok
    Core -->|"Stock Video Search"| Pexels
    Core -->|"Image Processing"| ImageMagick
    
    Core -.->|"Script Generation (Optional)"| OpenAI
    Core -.->|"Script Generation (Optional)"| Gemini
    Core -.->|"Subtitle Generation (Optional)"| AssemblyAI
    Core -.->|"Video Upload (Optional)"| YouTube
```

Sources: [.env.example:3-18](), [EnvironmentVariables.md:3-19]()

## Required External Services

### TikTok Voice API

The TikTok Voice API is used to generate text-to-speech audio for video narration. This service requires a valid TikTok session ID.

#### Configuration Steps:

1. Log in to your TikTok account in a web browser
2. Open browser developer tools (F12 or right-click > Inspect)
3. Navigate to the Application/Storage tab
4. Find Cookies for the TikTok domain
5. Copy the value of the `sessionid` cookie
6. Set this value as the `TIKTOK_SESSION_ID` environment variable

Sources: [.env.example:6-8](), [EnvironmentVariables.md:5]()

### ImageMagick

ImageMagick is used for image processing operations during video creation. You need to provide the path to the ImageMagick binary.

#### Configuration Steps:

1. Download ImageMagick from the [official website](https://imagemagick.org/script/download.php)
2. Install ImageMagick on your system
3. Locate the ImageMagick binary file path (e.g., `C:\Program Files\ImageMagick-7.1.1-Q16-HDRI\magick.exe`)
4. Set this path as the `IMAGEMAGICK_BINARY` environment variable

Sources: [.env.example:10-12](), [EnvironmentVariables.md:7]()

### Pexels API

The Pexels API is used to search for and download stock videos that match the generated script keywords.

#### Configuration Steps:

1. Visit [Pexels API](https://www.pexels.com/api/) and register for an account
2. Apply for an API key
3. Once approved, copy your API key
4. Set this key as the `PEXELS_API_KEY` environment variable

Sources: [.env.example:14-16](), [EnvironmentVariables.md:9]()

## Optional External Services

### OpenAI API

The OpenAI API can be used for script generation using models like GPT-4. Without this API key, the system will fall back to using the G4F library or other available models.

#### Configuration Steps:

1. Visit [OpenAI API](https://platform.openai.com/api-keys) and create an account
2. Generate a new API key
3. Set this key as the `OPENAI_API_KEY` environment variable

Sources: [.env.example:21-23](), [EnvironmentVariables.md:13]()

### Google Gemini API

The Google Gemini API provides an alternative AI model for script generation.

#### Configuration Steps:

1. Visit [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Generate a new API key
3. Set this key as the `GOOGLE_API_KEY` environment variable

Sources: [.env.example:29-31](), [EnvironmentVariables.md:15]()

### AssemblyAI API

AssemblyAI can be used for more accurate subtitle generation. Without this API key, the system will generate subtitles based on the script text.

#### Configuration Steps:

1. Sign up at [AssemblyAI](https://www.assemblyai.com/)
2. Obtain your API key from the dashboard
3. Set this key as the `ASSEMBLY_AI_API_KEY` environment variable

Sources: [.env.example:25-27](), [EnvironmentVariables.md:17]()

## Environment Variables Setup

MoneyPrinter uses environment variables to securely store API keys and configuration values. These can be set in a `.env` file in the root directory of the project.

```mermaid
graph TD
    subgraph "Configuration Flow"
        Start["Start Setup"] --> EnvFile[".env File Creation"]
        EnvFile --> RequiredKeys["Add Required API Keys<br>TIKTOK_SESSION_ID<br>IMAGEMAGICK_BINARY<br>PEXELS_API_KEY"]
        RequiredKeys --> OptionalKeys["Add Optional API Keys<br>OPENAI_API_KEY<br>GOOGLE_API_KEY<br>ASSEMBLY_AI_API_KEY"]
        OptionalKeys --> Verify["Verify Configuration"]
        Verify --> Done["Setup Complete"]
    end
```

### Example .env File

Create a `.env` file in the root directory with the following structure:

```
TIKTOK_SESSION_ID="your_tiktok_session_id"
IMAGEMAGICK_BINARY="path/to/imagemagick/binary"
PEXELS_API_KEY="your_pexels_api_key"

# Optional keys
OPENAI_API_KEY="your_openai_api_key"
ASSEMBLY_AI_API_KEY="your_assemblyai_api_key"
GOOGLE_API_KEY="your_google_api_key"
```

Sources: [.env.example:1-33]()

## Service Integration Within MoneyPrinter

The following diagram illustrates how each external service integrates with specific components of the MoneyPrinter system:

```mermaid
flowchart TD
    subgraph "MoneyPrinter Components"
        ScriptGen["gpt.py<br>(Script Generation)"]
        VideoSearch["search.py<br>(Stock Video Search)"]
        TTS["tiktokvoice.py<br>(Text-to-Speech)"]
        VideoProcss["video.py<br>(Video Processing)"]
        SubGen["Subtitle Generation"]
    end

    subgraph "External Services"
        OpenAI["OpenAI API"]
        Gemini["Google Gemini API"]
        G4F["G4F Library"]
        Pexels["Pexels API"]
        TikTokAPI["TikTok Voice API"]
        IMagick["ImageMagick"]
        AssemblyAI["AssemblyAI API"]
    end

    ScriptGen -->|"Uses with OPENAI_API_KEY"| OpenAI
    ScriptGen -->|"Uses with GOOGLE_API_KEY"| Gemini
    ScriptGen -->|"Fallback without API keys"| G4F
    
    VideoSearch -->|"Uses with PEXELS_API_KEY"| Pexels
    
    TTS -->|"Uses with TIKTOK_SESSION_ID"| TikTokAPI
    
    VideoProcss -->|"Uses with IMAGEMAGICK_BINARY"| IMagick
    
    SubGen -->|"Uses with ASSEMBLY_AI_API_KEY"| AssemblyAI
    SubGen -->|"Fallback without API key"| ScriptGen
```

Sources: [.env.example:3-31](), [EnvironmentVariables.md:3-17]()

## Service Authentication Methods

The following table summarizes how MoneyPrinter authenticates with each external service:

| Service | Authentication Method | Environment Variable | Required? |
|---------|------------------------|---------------------|-----------|
| TikTok Voice API | Session Cookie | `TIKTOK_SESSION_ID` | Yes |
| Pexels API | API Key | `PEXELS_API_KEY` | Yes |
| ImageMagick | Binary Path | `IMAGEMAGICK_BINARY` | Yes |
| OpenAI API | API Key | `OPENAI_API_KEY` | No |
| Google Gemini API | API Key | `GOOGLE_API_KEY` | No |
| AssemblyAI API | API Key | `ASSEMBLY_AI_API_KEY` | No |

Sources: [.env.example:3-31](), [EnvironmentVariables.md:3-17]()

## Troubleshooting Service Connections

If you encounter issues with external services, try these troubleshooting steps:

1. **Verify API key validity**: Ensure all provided API keys are current and properly formatted
2. **Check TikTok session ID**: TikTok session IDs expire periodically, requiring you to obtain a new one
3. **Verify ImageMagick path**: Ensure the binary path is correctly specified and the software is properly installed
4. **API quotas and limits**: Check if you've exceeded the rate limits or quotas for any of the APIs
5. **Network connectivity**: Ensure your system can connect to external APIs without firewall or proxy restrictions

If an optional service fails, MoneyPrinter will typically fall back to alternative methods or skip the optional feature.

---

# Page: Troubleshooting

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [Backend/utils.py](Backend/utils.py)
- [Local.md](Local.md)
- [README.md](README.md)

</details>



This document provides solutions to common issues and errors encountered when using the MoneyPrinter system. For installation instructions, see [Installation and Setup](#2), and for usage information, see [Usage Guide](#4).

## Table of Common Issues

The following table summarizes the most frequently encountered issues with MoneyPrinter:

| Issue Type | Common Symptoms | Section Reference |
|------------|-----------------|-------------------|
| Environment Setup Issues | Missing API keys, ImageMagick errors | [Environment Setup Issues](#environment-setup-issues) |
| External Service Connectivity | API rate limits, authentication failures | [External Service Issues](#external-service-connectivity-issues) |
| Video Generation Failures | Missing assets, processing errors | [Video Generation Issues](#video-generation-pipeline-issues) |
| System Integration Problems | Frontend-backend communication errors | [System Integration Issues](#system-integration-issues) |
| Performance Issues | Slow processing, timeouts | [Performance Optimization](#performance-optimization) |

## Error Resolution Workflow

The following diagram illustrates the recommended approach to troubleshooting MoneyPrinter issues:

```mermaid
flowchart TD
    Start["Issue Encountered"] --> Check["Check Console/Logs"]
    Check --> A{"Issue Type?"}
    
    A -->|"Environment"| B["Check .env File"]
    A -->|"External API"| C["Verify API Keys/Limits"]
    A -->|"Video Processing"| D["Check Dependencies"]
    A -->|"System"| E["Check Connection/Ports"]
    
    B --> B1{"Issue Resolved?"}
    C --> C1{"Issue Resolved?"}
    D --> D1{"Issue Resolved?"}
    E --> E1{"Issue Resolved?"}
    
    B1 -->|"No"| F["Check Documentation FAQ"]
    C1 -->|"No"| F
    D1 -->|"No"| F
    E1 -->|"No"| F
    
    F --> G{"Issue Resolved?"}
    G -->|"No"| H["Join Discord Community"]
    G -->|"Yes"| End["Issue Resolved"]
    
    B1 -->|"Yes"| End
    C1 -->|"Yes"| End
    D1 -->|"Yes"| End
    E1 -->|"Yes"| End
    
    H --> End
```

Sources: [README.md:13-13](), [Backend/utils.py:11-13]()

## Environment Setup Issues

### Missing or Invalid Environment Variables

If the application fails to start or encounters API errors, check that all required environment variables are properly set in your `.env` file.

```mermaid
flowchart TD
    Start["Environment Variable Error"] --> Check["Check Error Message"]
    Check --> Lookup["Lookup Variable in .env.example"]
    Lookup --> A{"Variable Present?"}
    A -->|"No"| B["Add Variable to .env"]
    A -->|"Yes"| C{"Value Empty?"}
    C -->|"Yes"| D["Add Correct Value"]
    C -->|"No"| E["Check Value Format"]
    B --> Restart["Restart Application"]
    D --> Restart
    E --> Restart
```

The application performs an environment variable check at startup and will exit with an error if required variables are missing:

```
Error: The following environment variables are missing: PEXELS_API_KEY, TIKTOK_SESSION_ID, IMAGEMAGICK_BINARY
Please consult 'EnvironmentVariables.md' for instructions on how to set them.
```

Required environment variables include:
- `PEXELS_API_KEY`
- `TIKTOK_SESSION_ID`
- `IMAGEMAGICK_BINARY`

Sources: [Backend/utils.py:96-117](), [.env.example:3-16]()

### ImageMagick Path Issues

One of the most common issues is incorrect ImageMagick binary path configuration.

**Problem**: Error messages related to ImageMagick not being found or failing to execute.

**Solution**: 
1. Ensure ImageMagick is properly installed
2. Set the correct path in your `.env` file using double backslashes on Windows
   ```
   IMAGEMAGICK_BINARY="C:\\Program Files\\ImageMagick-7.1.0-Q16\\magick.exe"
   ```

Sources: [README.md:25-33]()

### Python Dependency Installation Issues

**Problem**: Errors when installing dependencies, particularly with packages like `playsound`.

**Solution**:
1. Upgrade wheel before installation:
   ```bash
   pip install -U wheel
   pip install -U playsound
   ```
2. Ensure you're using Python 3.11 as recommended

Sources: [README.md:35-42](), [Local.md:11-11]()

## External Service Connectivity Issues

### TikTok Session ID Problems

**Problem**: Text-to-speech generation fails with authentication errors.

**Solution**:
1. Obtain a fresh TikTok session ID by logging into TikTok in your browser
2. Copy the value of the `sessionid` cookie
3. Update the `TIKTOK_SESSION_ID` value in your `.env` file

Note that TikTok session IDs may expire periodically and need to be refreshed.

Sources: [README.md:21-23](), [.env.example:7-8]()

### Pexels API Rate Limiting

**Problem**: Stock video search fails with API rate limit errors.

**Solution**:
1. Check your current Pexels API usage on the Pexels API dashboard
2. If rate-limited, wait before making additional requests
3. Consider upgrading your Pexels API plan if you need higher limits

Sources: [.env.example:14-16]()

### AI Model Connection Issues

**Problem**: Script generation fails with errors connecting to AI models.

**Solution**:
- For OpenAI API errors:
  1. Verify your API key is correct in `.env`
  2. Check your OpenAI account for quota or billing issues
  
- For G4F/free models:
  1. Try a different AI provider in the frontend options
  2. Some free models may be temporarily unavailable due to provider changes

Sources: [.env.example:22-23](), [.env.example:29-31]()

### YouTube Upload Authentication Problems

**Problem**: YouTube upload fails with authentication errors.

**Cause and Solution**:

```mermaid
flowchart TD
    Start["YouTube Upload Error"] --> A{"Error Type?"}
    
    A -->|"Authentication"| B["Check client_secret.json"]
    A -->|"API Limits"| C["Check API Quotas"]
    A -->|"Permission"| D["Check OAuth Scopes"]
    A -->|"Video Locked"| E["Video Privacy Issue"]
    
    B --> B1["Recreate Google Cloud Project"]
    B1 --> B2["Enable YouTube API v3"]
    B2 --> B3["Setup OAuth Consent Screen"]
    
    C --> C1["Wait for Quota Reset"]
    
    D --> D1["Add Required Scopes"]
    D1 --> D2["Delete main.py-oauth2.json"]
    D2 --> D3["Re-authenticate"]
    
    E --> E1["Upload Video Manually"]
    E1 --> E2["Verify API Service"]
```

Common YouTube API issues include:
1. Missing or incorrect OAuth setup
2. Missing YouTube API v3 enablement
3. Missing required scopes:
   ```
   'https://www.googleapis.com/auth/youtube'
   'https://www.googleapis.com/auth/youtube.upload'
   'https://www.googleapis.com/auth/youtubepartner'
   ```
4. Videos uploaded via unverified API services may be locked as private

Sources: [Local.md:59-83]()

## Video Generation Pipeline Issues

### Stock Video Download Failures

**Problem**: Stock videos fail to download or are corrupted.

**Solution**:
1. Check your internet connection
2. Verify your Pexels API key is valid
3. Try a different search term that may return more results
4. If specific videos consistently fail, they may be temporarily unavailable from Pexels

### Text-to-Speech Generation Issues

**Problem**: Audio generation fails or produces corrupted audio files.

**Solution**:
1. Verify your TikTok session ID is current
2. Try a different voice selection in the frontend
3. Check if the script text contains unsupported characters
4. For longer scripts, try breaking them into smaller segments

### Video Processing Errors

**Problem**: Final video generation fails with processing errors.

**Solution**:
1. Check that all intermediate files (videos, audio) were successfully generated
2. Ensure ImageMagick is properly installed and configured
3. Check system resources (disk space, memory)
4. Try processing with a shorter script or fewer stock videos

```mermaid
flowchart TD
    Start["Video Processing Error"] --> Files["Check Intermediate Files"]
    Files --> A{"Files Present?"}
    
    A -->|"No"| B["Check Earlier Pipeline Steps"]
    A -->|"Yes"| C["Check ImageMagick"]
    
    B --> B1["Review Logs for Earlier Errors"]
    C --> C1{"ImageMagick Working?"}
    
    C1 -->|"No"| D["Fix ImageMagick Path"]
    C1 -->|"Yes"| E["Check System Resources"]
    
    D --> Retry["Retry Video Generation"]
    E --> E1{"Sufficient Resources?"}
    
    E1 -->|"No"| F["Free Disk Space/Memory"]
    E1 -->|"Yes"| G["Simplify Video Requirements"]
    
    F --> Retry
    G --> Retry
```

Sources: [README.md:26-33]()

## System Integration Issues

### Frontend-Backend Communication Problems

**Problem**: Frontend cannot connect to the backend API.

**Solution**:
1. Ensure the backend server is running at the expected address/port
2. Check for CORS issues in browser console
3. Verify there are no firewalls blocking the connection
4. Try running both frontend and backend on the specified ports:
   ```bash
   # Backend
   cd Backend
   python main.py
   
   # Frontend
   cd ../Frontend
   python -m http.server 3000
   ```

Sources: [Local.md:25-32]()

### Directory Structure Issues

**Problem**: File not found errors when generating videos.

**Solution**:
1. Verify the required directories exist:
   - `Songs/` for music files
   - `fonts/` for custom fonts
   - Temporary directories for intermediate files
2. Check file permissions to ensure the application can read/write to these directories
3. If directories are missing, they should be created automatically, but you can manually create them if needed

```mermaid
flowchart TD
    Start["File Not Found Error"] --> A{"Directory Type?"}
    
    A -->|"Songs"| B["Check Songs Directory"]
    A -->|"Fonts"| C["Check Fonts Directory"]
    A -->|"Temp Files"| D["Check Temp Directories"]
    
    B --> B1{"Directory Exists?"}
    C --> C1{"Directory Exists?"}
    D --> D1{"Directory Exists?"}
    
    B1 -->|"No"| B2["Create Songs Directory"]
    C1 -->|"No"| C2["Create Fonts Directory"]
    D1 -->|"No"| D2["Run utils.clean_dir()"]
    
    B1 -->|"Yes"| B3["Check File Permissions"]
    C1 -->|"Yes"| C3["Check File Permissions"]
    D1 -->|"Yes"| D3["Empty Directory Contents"]
```

The application includes utility functions to manage directories. If you encounter file not found errors, check the relevant directory structure:

Sources: [Backend/utils.py:16-38](), [Local.md:57-57]()

## Performance Optimization

If you're experiencing slow performance:

1. **Script Complexity**: Shorter scripts generate faster
2. **Stock Video Selection**: Using fewer videos reduces processing time
3. **AI Model Selection**: Some AI models respond faster than others
4. **Hardware Resources**: 
   - Video processing is CPU and memory intensive
   - SSD storage can significantly improve processing speed
5. **Background Processes**: Close other resource-intensive applications

## Advanced Troubleshooting

### Application Logs Analysis

For persistent issues, check application logs:

1. Look for error messages in the console output
2. The application uses Python's logging module with logging level set to INFO
3. For more detailed logs, you can modify the logging level in [Backend/utils.py:12-12]()

### Community Support

If you've tried the solutions in this guide without success:

1. Check the project's README for the latest information
2. Search for existing issues on the GitHub repository
3. Join the Discord community for help: [dsc.gg/fuji-community](https://dsc.gg/fuji-community)

Sources: [README.md:13-13]()

### Cleaning Temporary Files

If you suspect corrupted temporary files are causing issues:

1. Use the `clean_dir()` utility function to clear directories
2. Delete the output video and try generating again
3. In extreme cases, you can reset by clearing all temporary directories:
   ```python
   from Backend.utils import clean_dir
   clean_dir("path/to/temp/directory")
   ```

Sources: [Backend/utils.py:16-38]()

## Issue Resolution Flowchart

The following flowchart summarizes the general troubleshooting approach for MoneyPrinter:

```mermaid
flowchart TD
    Start["Issue Detected"] --> Identify["Identify Issue Category"]
    
    Identify --> A{"Issue Category"}
    
    A -->|"Environment"| Env["Environment Setup"]
    A -->|"External Service"| Ext["API Connection"]
    A -->|"Video Generation"| Vid["Video Pipeline"]
    A -->|"System"| Sys["System Integration"]
    A -->|"Performance"| Perf["Performance"]
    
    Env --> EnvFix["Fix .env Variables"]
    Ext --> ApiCheck["Verify API Keys/Status"]
    Vid --> PipeCheck["Check Pipeline Steps"]
    Sys --> ConCheck["Verify Connections"]
    Perf --> OptCheck["Optimize Resources"]
    
    EnvFix --> Resolved{"Issue Resolved?"}
    ApiCheck --> Resolved
    PipeCheck --> Resolved
    ConCheck --> Resolved
    OptCheck --> Resolved
    
    Resolved -->|"Yes"| End["Continue Using MoneyPrinter"]
    Resolved -->|"No"| Community["Seek Community Help"]
    
    Community --> End
```

This structured approach to troubleshooting should resolve most issues encountered when using the MoneyPrinter system. If you encounter persistent problems not covered in this guide, please consult the Discord community for additional assistance.

Sources: [README.md:13-13](), [Backend/utils.py:11-13]()