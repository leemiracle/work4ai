<!-- source: DeepWiki mcp.deepwiki.com · repo kaixindelele/ChatPaper · page 2 Installation and Setup · fetched 2026-11-19 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [readme_en.md](readme_en.md)
- [requirements.txt](requirements.txt)
- [source/tutorial/reading_papers.md](source/tutorial/reading_papers.md)
- [start.sh](start.sh)

</details>



This page provides comprehensive instructions for installing and configuring the ChatPaper system on various platforms. It covers requirements, deployment options, and necessary configuration steps to get the system up and running.

For information about how to use the system after installation, see [Usage Guides](#4), and for troubleshooting installation issues, see [Installation and Configuration Issues](#7.2).

## Requirements

Before installing ChatPaper, ensure your system meets the following requirements:

| Component | Requirement |
|-----------|-------------|
| Python | Version 3.9 recommended (other versions may work but aren't guaranteed) |
| OpenAI API Key | Required for all ChatGPT integrations |
| Internet Connection | Required for downloading papers and accessing OpenAI API |
| Proxy | May be needed in some regions (especially China) to access OpenAI services |

ChatPaper relies on several Python libraries, which will be installed during setup:

```
arxiv==1.4.3
PyMuPDF==1.22.3
requests==2.31.0
tiktoken==0.4.0
tenacity==8.2.2
pybase64==1.2.3
Pillow==9.4.0
openai==0.27.8
```

Plus additional libraries for web interfaces, parsing, and documentation.

Sources: [requirements.txt:1-20]()

## Deployment Options

ChatPaper offers several deployment options to suit different needs and environments. The following diagram illustrates these options:

### Deployment Architecture Overview

```mermaid
graph TD
    User((User)) --> |Option 1| CLI["Command Line Interface"]
    User --> |Option 2| Web["Web Interface (Flask)"]
    User --> |Option 3| Docker["Docker Container"]
    User --> |Option 4| HF["HuggingFace Spaces"]
    
    subgraph "Local Environment"
        CLI --> |Runs| Scripts["Python Scripts"]
        Web --> |Hosts| Scripts
        Scripts --> |Uses| Components["chat_paper.py, chat_arxiv.py, etc."]
    end
    
    subgraph "Containerized Environment"
        Docker --> |Runs| Scripts2["Python Scripts in Container"]
        Docker --> |Includes| Grobid["GROBID Service"]
        Scripts2 --> |Uses| Components2["chat_paper.py, chat_arxiv.py, etc."]
    end
    
    subgraph "Cloud Environment"
        HF --> |Hosts| Scripts3["Python Scripts in Cloud"]
        Scripts3 --> |Uses| Components3["chat_paper.py, chat_arxiv.py, etc."]
    end
    
    Components --> |Requires| APIKey1["OpenAI API Key (apikey.ini)"]
    Components2 --> |Requires| APIKey2["OpenAI API Key (docker-compose env)"]
    Components3 --> |Requires| APIKey3["OpenAI API Key (HuggingFace secrets)"]
```

Sources: [readme_en.md:54-153](), [source/tutorial/reading_papers.md:12-190]()

### Local Python Script Deployment

This is the simplest method to get started with ChatPaper:

1. Clone the repository:
   ```bash
   git clone https://github.com/kaixindelele/ChatPaper.git
   cd ChatPaper
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Fill in your OpenAI API key in `apikey.ini`:
   ```ini
   OPENAI_API_KEYS = [sk-1234567890abcdefg] # input your API key here
   ```

4. Run the script with your desired parameters:
   ```bash
   python chat_paper.py --query "chatgpt robot" --filter_keys "chatgpt robot" --max_results 1 --language en
   ```

Sources: [readme_en.md:54-84](), [source/tutorial/reading_papers.md:3-90]()

### Flask Web Server Deployment

To deploy ChatPaper as a web service with Flask:

1. Set up a virtual environment (recommended):
   ```bash
   pip install virtualenv
   virtualenv venv
   
   # For Linux/Mac:
   source venv/bin/activate
   
   # For Windows:
   .\venv\Scripts\activate.bat
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Configure your OpenAI API key in `apikey.ini`

4. Start the Flask server:
   ```bash
   python app.py
   ```

5. Access the web interface at:
   ```
   http://127.0.0.1:5000/
   # or
   http://127.0.0.1:5000/index
   ```

Sources: [readme_en.md:86-128](), [source/tutorial/reading_papers.md:104-153]()

### Docker Deployment

For containerized deployment with Docker:

1. Install Docker and Docker Compose following the official documentation
   
2. Place the `docker-compose.yaml` file in a suitable directory

3. Replace the OpenAI API key in the `docker-compose.yaml` file:
   ```yaml
   environment:
     - OPENAI_KEY=sk-xxxxxxxxxxxxxxxxxxxxxxxx # Your key here
   ```

4. Run Docker Compose:
   ```bash
   docker-compose up -d
   ```

5. Access the web interface at:
   ```
   http://127.0.0.1:28460/
   ```

The Docker deployment includes a GROBID service for PDF parsing, automatically set up during container creation.

Sources: [readme_en.md:131-149](), [Dockerfile:1-56](), [start.sh:1-6](), [source/tutorial/reading_papers.md:156-179]()

### HuggingFace Spaces Deployment

To deploy ChatPaper on HuggingFace Spaces:

1. Create a HuggingFace account and log in
   
2. Visit the ChatPaper main repository on HuggingFace: `https://huggingface.co/spaces/wangrongsheng/ChatPaper`
   
3. Click "Duplicate this space"
   
4. Choose visibility (Private or Public)
   
5. For private deployment, you can modify the API key directly in the code
   
6. Click "Duplicate Space" to complete the deployment

Sources: [source/tutorial/reading_papers.md:181-190]()

## Configuration

ChatPaper requires configuration of API keys and may need other settings depending on your environment. The following diagram illustrates the configuration process and flow:

### Configuration Flow and Components

```mermaid
graph TD
    Start["Start Setup"] --> LocalOrDocker{"Deployment Type?"}
    
    LocalOrDocker -->|"Local/Flask"| ApiKeyFile["Edit apikey.ini file"]
    ApiKeyFile --> FormatApiKey["Format: OPENAI_API_KEYS = [sk-your-key-here]"]
    
    LocalOrDocker -->|"Docker"| DockerCompose["Edit docker-compose.yaml"]
    DockerCompose --> DockerEnv["Set environment variable: OPENAI_KEY=sk-your-key-here"]
    
    LocalOrDocker -->|"HuggingFace"| HFOptions{"Public or Private?"}
    HFOptions -->|"Private"| HFCode["Edit API key in app.py"]
    HFOptions -->|"Public"| HFEnter["Enter key in interface"]
    
    FormatApiKey --> ProxyCheck{"Need Proxy?"}
    DockerEnv --> ProxyCheck
    HFCode --> Done["Configuration Complete"]
    HFEnter --> Done
    
    ProxyCheck -->|"Yes"| SetProxy["Configure system proxy"]
    ProxyCheck -->|"No"| Done
    SetProxy --> Done
```

Sources: [readme_en.md:60-62](), [source/tutorial/reading_papers.md:3-10]()

### API Key Configuration

The OpenAI API key is required for all ChatPaper functions. Configure it according to your deployment method:

1. **Local/Flask deployment**: Edit the `apikey.ini` file in the project root:
   ```ini
   OPENAI_API_KEYS = [sk-your-openai-api-key-here]
   ```

2. **Docker deployment**: Set the API key in the `docker-compose.yaml` file:
   ```yaml
   environment:
     - OPENAI_KEY=sk-your-openai-api-key-here
   ```

3. **HuggingFace Spaces**: 
   - For private spaces, you can hardcode the key in the app.py file
   - For public spaces, enter the key in the web interface

### Proxy Configuration

If you're in a region with restricted access to OpenAI API (such as China), you'll need to set up a global proxy. This should be configured at the system level before running ChatPaper.

Sources: [readme_en.md:62]()

### Directory Structure

ChatPaper generates and uses several directories that will be created automatically:

| Directory | Purpose |
|-----------|---------|
| `./pdf_files` | Stores downloaded PDF papers |
| `./export` | Stores generated paper summaries |
| `./response_file` | Stores responses to reviews |

For Docker deployments, these directories are stored in Docker volumes, typically located at `/var/lib/docker/volumes/`.

Sources: [source/tutorial/reading_papers.md:56-56](), [source/tutorial/reading_papers.md:179-179]()

## Verification of Installation

After installation, you can verify the setup with a simple test:

```bash
python chat_paper.py --query "chatgpt robot" --max_results 1 --language en
```

If successful, you should see output indicating that the system is searching for papers, downloading them, and generating summaries. The summary will be saved in the `./export` directory.

Sources: [readme_en.md:68-72](), [source/tutorial/reading_papers.md:54-56]()

---

