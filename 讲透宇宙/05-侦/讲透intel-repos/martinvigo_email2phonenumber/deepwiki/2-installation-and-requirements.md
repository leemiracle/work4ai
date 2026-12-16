<!-- source: DeepWiki mcp.deepwiki.com · repo martinvigo/email2phonenumber · page 2 Installation and Requirements · fetched 2026-11-19 -->

# Installation and Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This document outlines the installation process, system requirements, and dependencies needed to set up the email2phonenumber OSINT tool. It focuses specifically on preparing your environment to run the tool. For information about using the tool after installation, see [Core Functionality](#4) and [Command-line Interface](#5).

## System Requirements

email2phonenumber is designed to be lightweight and has minimal system requirements:

- Python 3.x
- Internet connection (for both installation and operation)
- Sufficient disk space for NANPA data when using the generate function
- No special hardware requirements

```mermaid
graph TD
    A["System Requirements"]
    A --> B["Python 3.x"]
    A --> C["Internet Connection"]
    A --> D["Disk Space for NANPA Data"]
    
    B --> E["Used for all script operations"]
    C --> F["Required for package installation<br/>and API calls to services"]
    D --> G["Only needed when using<br/>the generate function"]
```

Sources: [README.md:21-27]()

## Dependencies

email2phonenumber relies on several Python libraries to function properly. These dependencies handle HTTP requests, HTML parsing, and other utilities required by the tool.

### Core Dependencies

| Dependency | Purpose |
|------------|---------|
| beautifulsoup4 | HTML parsing and data extraction from websites |
| requests | Making HTTP requests to target services |
| urllib3 | HTTP client used by requests library |
| bs4 | Beautiful Soup package that contains parsers |
| certifi | Provides Mozilla's CA Bundle for SSL certificate validation |
| chardet | Character encoding detection |
| idna | International Domain Name handling |
| soupsieve | CSS selector engine for beautifulsoup4 |

```mermaid
graph TD
    A["email2phonenumber.py"] --> B["Primary Dependencies"]
    B --> C["requests"]
    B --> D["beautifulsoup4"]
    
    C --> E["Secondary Dependencies"]
    E --> F["urllib3"]
    E --> G["certifi"]
    E --> H["chardet"]
    E --> I["idna"]
    
    D --> J["Secondary Dependencies"]
    J --> K["bs4"]
    J --> L["soupsieve"]
    
    C -.-> M["Used for making HTTP requests<br/>to services like eBay, LastPass, etc."]
    D -.-> N["Used for parsing HTML responses<br/>and extracting phone number data"]
```

Sources: [requirements.txt:1-8]()

## Installation Process

Installing email2phonenumber involves cloning the repository and installing its dependencies. The process is straightforward and requires minimal configuration.

### Step 1: Clone the Repository

First, clone the GitHub repository to your local machine:

```bash
git clone https://github.com/martinvigo/email2phonenumber.git
cd email2phonenumber
```

### Step 2: Install Dependencies

The dependencies can be installed using pip, Python's package manager:

```bash
pip3 install -r requirements.txt
```

Alternatively, you can install just the primary dependencies directly:

```bash
pip3 install beautifulsoup4 requests
```

```mermaid
flowchart TD
    A["Start Installation"] --> B["Clone Repository<br/>git clone https://github.com/martinvigo/email2phonenumber.git"]
    B --> C["Navigate to Directory<br/>cd email2phonenumber"]
    C --> D["Install Dependencies<br/>pip3 install -r requirements.txt"]
    D --> E["Verify Installation<br/>python3 email2phonenumber.py -h"]
    E --> F["Installation Complete"]
    
    G["Common Issues"] -.-> H["Missing Python 3.x"]
    G -.-> I["Network connectivity problems"]
    G -.-> J["Permission issues with pip"]
    
    H -.-> K["Install Python 3.x from python.org"]
    I -.-> L["Check internet connection"]
    J -.-> M["Use sudo or virtual environment"]
```

Sources: [README.md:20-27]()

## Environment Setup for Specific Features

Depending on which features of email2phonenumber you plan to use, you may need additional setup:

### Proxy Setup for Bruteforce Mode

When using the bruteforce function, a list of proxies is highly recommended to avoid rate limiting and IP blocks from target services. Create a text file with one proxy per line in the format:

```
http://proxy_ip:port
http://username:password@proxy_ip:port
```

This file path is then provided to the tool using the `-p` option.

### Output Directory for Generate Mode

When using the generate function to create a dictionary of possible phone numbers, ensure you have write permissions to the directory specified with the `-o` option.

```mermaid
graph TD
    subgraph "Module-Specific Requirements"
        A["Scrape Function"] --> D["Basic installation<br/>is sufficient"]
        
        B["Generate Function"] --> E["Requires write access<br/>to output directory"]
        E --> F["Used with -o parameter"]
        
        C["Bruteforce Function"] --> G["Benefits from proxy list"]
        G --> H["Text file with proxies<br/>Used with -p parameter"]
    end
```

Sources: [README.md:35-42]()

## Installation Verification

After installation, you can verify that the tool is properly installed by displaying the help message:

```bash
python3 email2phonenumber.py -h
```

This should display the available commands and options. If you see this output, your installation is successful.

## Troubleshooting

### Common Installation Issues

| Issue | Solution |
|-------|----------|
| ModuleNotFoundError | Run `pip3 install -r requirements.txt` again or install the missing module manually |
| Permission denied when installing packages | Use `sudo pip3 install` or set up a virtual environment |
| SSL Certificate errors | Update your certifi package with `pip3 install --upgrade certifi` |
| Proxy connection errors | Verify your proxy list format and connectivity to the proxies |

### Installing in a Virtual Environment

For isolated installation, you can use a Python virtual environment:

```bash
python3 -m venv email2phone_env
source email2phone_env/bin/activate  # On Windows: email2phone_env\Scripts\activate
pip install -r requirements.txt
```

This creates a self-contained environment that won't affect your system-wide Python installation.

Sources: [README.md:20-42](), [requirements.txt:1-8]()

---

