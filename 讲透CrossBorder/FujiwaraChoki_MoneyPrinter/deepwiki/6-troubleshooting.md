<!-- source: DeepWiki mcp.deepwiki.com · repo FujiwaraChoki/MoneyPrinter · page 6 Troubleshooting · fetched 2026-11-17 -->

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