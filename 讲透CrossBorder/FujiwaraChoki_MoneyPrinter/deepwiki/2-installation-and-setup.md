<!-- source: DeepWiki mcp.deepwiki.com · repo FujiwaraChoki/MoneyPrinter · page 2 Installation and Setup · fetched 2026-11-17 -->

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

