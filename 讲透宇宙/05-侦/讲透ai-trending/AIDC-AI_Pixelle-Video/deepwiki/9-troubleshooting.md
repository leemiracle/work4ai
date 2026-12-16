<!-- source: DeepWiki mcp.deepwiki.com · repo AIDC-AI/Pixelle-Video · page 9 Troubleshooting · fetched 2026-11-19 -->

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/FAQ.md](docs/FAQ.md)
- [docs/FAQ_CN.md](docs/FAQ_CN.md)
- [docs/en/development/contributing.md](docs/en/development/contributing.md)
- [docs/en/faq.md](docs/en/faq.md)
- [docs/en/gallery/index.md](docs/en/gallery/index.md)
- [docs/en/troubleshooting.md](docs/en/troubleshooting.md)
- [docs/zh/development/contributing.md](docs/zh/development/contributing.md)
- [docs/zh/faq.md](docs/zh/faq.md)
- [docs/zh/gallery/index.md](docs/zh/gallery/index.md)
- [docs/zh/troubleshooting.md](docs/zh/troubleshooting.md)

</details>



This page provides diagnostic procedures and solutions for common issues encountered when installing, configuring, and using Pixelle-Video. For configuration basics and initial setup, see [Configuration Basics](#2.3). For detailed subsystem architecture that may help diagnose issues, see [Architecture](#3).

## Problem Categories

Pixelle-Video issues typically fall into four categories:

1.  **Installation Issues** - Problems during Docker, Windows portable, or source installation
2.  **Configuration Issues** - LLM, ComfyUI, or service connection problems
3.  **Video Generation Issues** - Failures during the generation pipeline
4.  **Performance Issues** - Slow generation or resource exhaustion

---

## Installation Issues

This section covers common problems encountered during the installation of Pixelle-Video, including dependency issues, missing executables, and platform-specific setup challenges. For details, see [Installation Issues](#9.1).

### Dependency Installation Failed

If you encounter issues with dependency installation, especially when using `uv`, you can try cleaning the cache and reinstalling.

```bash
# Clean cache
uv cache clean

# Reinstall
uv sync
```
Sources: [docs/en/troubleshooting.md:9-17](), [docs/zh/troubleshooting.md:9-17]()

### Missing Chrome Executable

If you see an error message like "Could not find a Chrome executable...", it means that the system lacks the Chrome browser core, which is required for features dependent on browser rendering.

**Solution**: Download and install Google Chrome browser.
Sources: [docs/FAQ.md:47-50](), [docs/FAQ_CN.md:49-52]()

---

## Configuration Issues

This section addresses problems related to configuring external services like LLMs and ComfyUI, as well as general invalid settings. For details, see [Configuration Issues](#9.2).

### ComfyUI Connection Failed

If Pixelle-Video cannot connect to ComfyUI, check the following:

1.  **ComfyUI Status**: Ensure your ComfyUI instance is running.
2.  **URL Configuration**: Verify that the `comfyui_url` in your `config.yaml` or environment variables is correct (e.g., `http://127.0.0.1:8188`).
3.  **Network/Firewall**: Check for network connectivity issues or firewall blocks.
4.  **Test Connection**: Use the "Test Connection" button in the Web UI or manually access the ComfyUI address in a browser.
Sources: [docs/en/faq.md:70-75](), [docs/zh/faq.md:69-75](), [docs/en/troubleshooting.md:23-34](), [docs/zh/troubleshooting.md:23-34]()

### LLM API Call Failed

Problems with LLM API calls often stem from incorrect credentials or network issues.

1.  **API Key**: Verify that your `api_key` is correct and has sufficient balance.
2.  **Base URL**: Ensure the `base_url` for your LLM provider is accurate (no extra spaces or incorrect suffixes).
3.  **Model Name**: Check if the `model_name` is spelled correctly.
4.  **Network Connection**: Confirm your network connection is stable.
Sources: [docs/FAQ.md:40-46](), [docs/FAQ_CN.md:42-48](), [docs/en/faq.md:76-81](), [docs/zh/faq.md:76-81](), [docs/en/troubleshooting.md:36-48](), [docs/zh/troubleshooting.md:36-48]()

---

## Video Generation Issues

This section covers failures that occur during the video generation pipeline, including issues with templates, media generation (images, TTS), and overall pipeline execution. For details, see [Video Generation Issues](#9.3).

### TTS (Text-to-Speech) Errors

The default Edge-TTS service can be unstable due to network fluctuations.

**Solution**:
*   Check your network connection.
*   It is recommended to switch to **ComfyUI TTS** workflows (select workflows with the `tts_` prefix) for higher stability.
Sources: [docs/FAQ.md:34-39](), [docs/FAQ_CN.md:36-41]()

### Video Generation Failed

If video generation fails, consider these common causes:

1.  **Workflow File**: Ensure the ComfyUI workflow file is not corrupted and exists in the expected location.
2.  **Models**: Confirm that ComfyUI has downloaded all required models for the selected workflow.
3.  **Resources**: Check for sufficient disk space and memory on your system.
Sources: [docs/en/troubleshooting.md:53-64](), [docs/zh/troubleshooting.md:53-64]()

### Generated Videos Location

All generated videos are automatically saved in the `output/` folder within the project directory. The interface will display the video duration, file size, number of shots, and a download link upon completion.
Sources: [docs/FAQ.md:51-53](), [docs/FAQ_CN.md:54-56]()

---

## Performance Optimization

This section provides guidance on optimizing video generation speed, managing resource consumption, and tuning Pixelle-Video for different workloads. For details, see [Performance Optimization](#9.4).

### Slow Generation Speed

If video generation is slow, consider these optimization tips:

1.  **ComfyUI Location**: Use a local ComfyUI instance instead of a cloud service for faster processing.
2.  **Scene Count**: Reduce the number of scenes in your video.
3.  **LLM Choice**: Use a faster LLM (e.g., Qianwen or `gpt-3.5-turbo`).
4.  **Network**: Check your network connection for stability.
Sources: [docs/en/troubleshooting.md:82-90](), [docs/zh/troubleshooting.md:82-90]()

### Cost Optimization

The cost of video generation varies based on the services used:

*   **Completely Free**: Using Ollama + Local ComfyUI.
*   **Recommended**: Qianwen + Local ComfyUI is typically very low cost (approx. $0.01-0.05 per video).
*   **Cloud Solution**: OpenAI + RunningHub will incur higher costs.
Sources: [docs/en/faq.md:61-65](), [docs/zh/faq.md:60-64]()

---

## Diagnostic Tools and Logging

### Enable Debug Logging

To get more detailed output for troubleshooting, set the `LOGURU_LEVEL` environment variable to `DEBUG` before running Pixelle-Video.

```bash
export LOGURU_LEVEL=DEBUG
uv run streamlit run web/app.py
```

In Docker, you can set this in your `docker-compose.yml`:

```yaml
services:
  web:
    environment:
      - LOGURU_LEVEL=DEBUG
```

### Inspect Docker Logs

If you are running Pixelle-Video with Docker, you can view the logs for individual services or all services:

```bash
# View all logs
docker-compose logs -f

# View specific service
docker-compose logs -f web
docker-compose logs -f api

# View last 100 lines
docker-compose logs --tail=100 web
```

### Log Files

Log files are located in the project root directory:
*   `api_server.log` - Logs for the API service.
*   `test_output.log` - Logs from test runs.
Sources: [docs/en/troubleshooting.md:104-108](), [docs/zh/troubleshooting.md:103-107]()

---

## Getting Help

If this troubleshooting guide does not resolve your issue:

1.  **Check Logs**: Enable debug logging and examine output.
2.  **Search Issues**: Look for similar problems in [GitHub Issues](https://github.com/AIDC-AI/Pixelle-Video/issues).
3.  **Create Issue**: Provide:
    *   Error message and stack trace
    *   Deployment method (Docker/Windows/Source)
    *   Configuration (with sensitive keys removed)
    *   Steps to reproduce
4.  **Consult Documentation**: See [full documentation site](https://aidc-ai.github.io/Pixelle-Video).

For architecture and subsystem details that may help diagnose complex issues, see:
*   [System Architecture Overview](#3.1)
*   [Core Services](#3.2)
*   [Video Generation Pipelines](#3.3)

---

