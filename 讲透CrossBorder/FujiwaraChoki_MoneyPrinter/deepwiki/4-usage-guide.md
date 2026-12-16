<!-- source: DeepWiki mcp.deepwiki.com · repo FujiwaraChoki/MoneyPrinter · page 4 Usage Guide · fetched 2026-11-17 -->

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

