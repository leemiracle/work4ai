<!-- source: DeepWiki mcp.deepwiki.com · repo alufers/mitmproxy2swagger · page 2 Installation and Setup · fetched 2026-11-16 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [docs/export_har_button.png](docs/export_har_button.png)
- [docs/video.mp4](docs/video.mp4)
- [example_outputs/lisek-static.html](example_outputs/lisek-static.html)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)

</details>



This page details the various methods for installing and setting up mitmproxy2swagger on your system. This tool converts captured HTTP traffic (from mitmproxy or HAR files) into OpenAPI specifications, allowing you to automatically document APIs.

For information on how to use the tool after installation, see [Usage Guide](#3).

## Prerequisites

Before installing mitmproxy2swagger, ensure your system meets the following requirements:

- Python 3.10 or higher
- pip package manager (for pip installation)
- Docker (optional, for Docker installation)

Sources: [pyproject.toml:9-10]()

## Installation Methods

### Installation Diagram

```mermaid
flowchart TD
    Start["Start Installation"] --> Decision{"Choose Installation Method"}
    Decision -->|"via pip"| PipInstall["Install via pip"]
    Decision -->|"from source"| SourceInstall["Install from source"]
    Decision -->|"via Docker"| DockerInstall["Install via Docker"]
    
    PipInstall --> PipCommand["pip install mitmproxy2swagger"]
    SourceInstall --> Clone["Clone GitHub Repository"]
    Clone --> Poetry["Install with Poetry"]
    DockerInstall --> DockerBuild["Build Docker Image"]
    
    PipCommand --> EntryPoint["Entry Point: mitmproxy2swagger.mitmproxy2swagger:main"]
    Poetry --> EntryPoint
    DockerBuild --> DockerEntryPoint["ENTRYPOINT [ \"mitmproxy2swagger\" ]"]
    DockerEntryPoint --> EntryPoint
    
    EntryPoint --> End["Installation Complete"]
```

Sources: [README.md:18-32](), [pyproject.toml:34-35](), [Dockerfile:24]()

### Using pip (Recommended)

The simplest way to install mitmproxy2swagger is using pip:

```bash
pip install mitmproxy2swagger
```

Or if you have multiple Python versions installed:

```bash
pip3 install mitmproxy2swagger
```

This installs the package from PyPI and makes the `mitmproxy2swagger` command available in your terminal.

Sources: [README.md:22-25]()

### Manual Installation from Source

For development purposes or to access the latest unreleased features:

1. Clone the repository:
   ```bash
   git clone git@github.com:alufers/mitmproxy2swagger.git
   ```

2. Navigate to the project directory:
   ```bash
   cd mitmproxy2swagger
   ```

3. If you want to develop or contribute, install with Poetry:
   ```bash
   poetry install
   ```

Sources: [README.md:26-30](), [README.md:128-140]()

### Using Docker

mitmproxy2swagger is also available as a Docker container:

1. Build the Docker image:
   ```bash
   git clone git@github.com:alufers/mitmproxy2swagger.git
   cd mitmproxy2swagger
   docker build -t mitmproxy2swagger .
   ```

2. Run the container:
   ```bash
   docker run -it -v $PWD:/app mitmproxy2swagger mitmproxy2swagger [options]
   ```

The Docker container mounts your current directory as `/app`, allowing access to local files.

Sources: [README.md:28-30](), [README.md:64-65](), [Dockerfile:1-24]()

## System Components

### Component Architecture Diagram

```mermaid
flowchart LR
    subgraph "Input Sources"
        InputMITM["mitmproxy Flow Files"]
        InputHAR["HAR Files"]
    end
    
    subgraph "Core Components"
        MitmReader["mitmproxy_capture_reader.py"]
        HarReader["har_capture_reader.py"]
        Converter["mitmproxy2swagger.py"]
        SwaggerUtil["swagger_util.py"]
    end
    
    subgraph "Output"
        OutputYAML["OpenAPI/Swagger YAML"]
    end
    
    InputMITM --> MitmReader
    InputHAR --> HarReader
    MitmReader --> Converter
    HarReader --> Converter
    Converter --> SwaggerUtil
    SwaggerUtil --> Converter
    Converter --> OutputYAML
    
    CLI["CLI Entry Point\nmitmproxy2swagger.mitmproxy2swagger:main"] --> Converter
```

Sources: [pyproject.toml:9-14](), [pyproject.toml:34-35]()

## Dependencies

mitmproxy2swagger has the following dependencies that are automatically installed:

| Dependency | Version | Purpose |
|------------|---------|---------|
| Python     | ≥ 3.10  | Runtime environment |
| mitmproxy  | ≥ 11.0.2 | Reading mitmproxy capture files |
| ruamel.yaml | ≥ 0.17.32, < 0.19.0 | YAML parsing and generation |
| json-stream | ≥ 2.3.2 | JSON stream processing |
| msgpack    | ≥ 1.0.7 | MessagePack format support |

Sources: [pyproject.toml:9-14]()

## Verifying Installation

To verify that mitmproxy2swagger has been installed correctly, run:

```bash
mitmproxy2swagger --help
```

This should display help text showing available options and commands.

## Docker Container Structure

If you're using the Docker installation method, understanding the container architecture may be helpful:

```mermaid
flowchart TD
    subgraph "Docker Container"
        BaseImage["Base Image: Python 3.12 slim-bookworm"]
        PythonEnv["Python Environment with Dependencies"]
        EntryPoint["ENTRYPOINT [ \"mitmproxy2swagger\" ]"]
        
        BaseImage --> PythonEnv
        PythonEnv --> EntryPoint
    end
    
    subgraph "Multi-stage Build Process"
        Builder["Builder Stage"]
        Final["Final Stage"]
        
        Builder -->|"Install dependencies\nBuild wheel package"| Final
        Final -->|"Copy only necessary files"| DockerContainer
    end
    
    DockerContainer --> MountPoint["/app Mount Point\n(Maps to host PWD)"]
    MountPoint --> LocalFiles["Access to Local Files\n(flows, schemas, etc.)"]
    EntryPoint --> Command["Run mitmproxy2swagger command"]
```

Sources: [Dockerfile:1-24]()

## Running mitmproxy2swagger

### Command Line Usage

Once installed, you can run mitmproxy2swagger from the command line:

```bash
mitmproxy2swagger -i <path_to_mitmproxy_flow> -o <path_to_output_schema> -p <api_prefix>
```

### Docker Usage

If using Docker:

```bash
docker run -it -v $PWD:/app mitmproxy2swagger mitmproxy2swagger -i <path_to_mitmproxy_flow> -o <path_to_output_schema> -p <api_prefix>
```

The Docker image is configured with an entry point that automatically runs the mitmproxy2swagger command.

Sources: [README.md:62-65](), [README.md:100-103](), [Dockerfile:24]()

## Development Setup

If you're contributing to mitmproxy2swagger, the project uses:

- Poetry for dependency management
- pre-commit for code formatting and linting
- pytest for unit testing

To set up a development environment:

```bash
poetry install
pre-commit install
```

To run tests:

```bash
poetry run pytest
```

For more details on the development workflow, see [Development Workflow](#5).

Sources: [README.md:128-158](), [pyproject.toml:17-28]()

## Troubleshooting

### Common Issues

1. **Python Version Errors**: Ensure you have Python 3.10 or higher installed.
   ```bash
   python --version
   ```

2. **Dependency Conflicts**: In case of conflicts, consider using a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install mitmproxy2swagger
   ```

3. **Permission Issues**: If you encounter permission errors on Linux or macOS:
   ```bash
   pip install --user mitmproxy2swagger
   ```

### HAR File Support

The tool supports both mitmproxy flow files and HAR files exported from browser DevTools. If you're using HAR files, the tool will automatically detect the format.

Sources: [README.md:112-121]()

## Next Steps

After successful installation, proceed to the [Usage Guide](#3) to learn how to use mitmproxy2swagger for converting captured traffic to OpenAPI specifications, including the [Two-Pass Workflow](#3.1) that makes the tool especially powerful.

---

