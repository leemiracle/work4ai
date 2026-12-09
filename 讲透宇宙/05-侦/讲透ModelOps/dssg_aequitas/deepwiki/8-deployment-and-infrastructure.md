<!-- source: DeepWiki mcp.deepwiki.com · repo dssg/aequitas · page 8 Deployment and Infrastructure · fetched 2026-11-28 -->

# Deployment and Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ebextensions/options.config](.ebextensions/options.config)
- [.elasticbeanstalk/config.yml](.elasticbeanstalk/config.yml)
- [.envrc.example](.envrc.example)
- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [docs/_sources/30_seconds_webapp.ipynb.txt](docs/_sources/30_seconds_webapp.ipynb.txt)
- [docs/source/30_seconds_webapp.ipynb](docs/source/30_seconds_webapp.ipynb)
- [manage.py](manage.py)
- [serve.py](serve.py)

</details>



This document covers the deployment and infrastructure components of aequitas, including containerization, cloud deployment options, local development setup, and project management tools. It focuses on production deployment strategies and the supporting infrastructure for running aequitas in different environments.

For information about configuration files and runtime settings, see [Configuration and Advanced Usage](#7). For details about the web application interface itself, see [Web Application](#3.2).

## Deployment Options Overview

Aequitas supports multiple deployment strategies to accommodate different use cases and environments:

```mermaid
graph TB
    subgraph "Development Environment"
        LocalDev["Local Development Server<br/>python -m serve"]
        ManageCLI["Management CLI<br/>manage.py"]
    end
    
    subgraph "Containerized Deployment"
        DockerBuild["Docker Build<br/>Dockerfile"]
        DockerContainer["aequitas-dev Container<br/>Port 5000"]
    end
    
    subgraph "Cloud Deployment"
        AWSElasticBeanstalk["AWS Elastic Beanstalk<br/>aequitas-pro environment"]
        EBConfig[".elasticbeanstalk/config.yml"]
        EBExtensions[".ebextensions/options.config"]
    end
    
    subgraph "Package Distribution"
        PyPIRelease["PyPI Package<br/>pip install aequitas"]
        ReleaseManagement["Release Management<br/>Versioning and Upload"]
    end
    
    LocalDev --> DockerContainer
    DockerBuild --> DockerContainer
    ManageCLI --> DockerBuild
    ManageCLI --> AWSElasticBeanstalk
    ManageCLI --> ReleaseManagement
    
    EBConfig --> AWSElasticBeanstalk
    EBExtensions --> AWSElasticBeanstalk
    
    ReleaseManagement --> PyPIRelease
```

**Sources:** [manage.py:1-203](), [serve.py:1-19](), [Dockerfile:1-7](), [.elasticbeanstalk/config.yml:1-18]()

## Local Development Setup

### Development Server

The primary method for local development uses the built-in Flask development server:

| Command | Purpose | Configuration |
|---------|---------|---------------|
| `python -m serve` | Start development server | Uses `serve.py` as entry point |
| `manage web dev` | Alternative development command | Wrapper around `python -m serve` |

The development server configuration is handled by the `serve.py` module:

```mermaid
flowchart LR
    ServeEntry["serve.py"] --> FlaskApp["aequitas_webapp.app"]
    ServeEntry --> ViewsModule["aequitas_webapp.views"]
    
    FlaskApp --> DevServer["Development Server<br/>host=os.getenv('HOST')<br/>default: 127.0.0.1:5000"]
    
    EnvVars["Environment Variables<br/>HOST=0.0.0.0"] -.-> DevServer
```

**Sources:** [serve.py:14-18](), [docs/source/30_seconds_webapp.ipynb:14]()

### Project Management CLI

The `manage.py` script provides comprehensive project management capabilities through the `Aequitas` command structure:

```mermaid
graph TB
    subgraph "Aequitas Management CLI"
        AequitasRoot["Aequitas<br/>LocalRoot"]
        
        Container["Container<br/>Docker management"]
        Web["Web<br/>Webapp management"]
        Release["Release<br/>Package management"]
    end
    
    subgraph "Container Commands"
        ContainerBuild["build<br/>Build Docker image"]
        ContainerCreate["create<br/>Create container"]
        ContainerStart["start<br/>Start container"]
        ContainerStop["stop<br/>Stop container"]
    end
    
    subgraph "Web Commands"
        WebDev["dev<br/>Development server"]
        WebEnv["env<br/>Environment management"]
    end
    
    subgraph "Release Commands"
        ReleaseBump["bump<br/>Version increment"]
        ReleaseBuild["build<br/>Build distribution"]
        ReleaseUpload["upload<br/>PyPI upload"]
    end
    
    AequitasRoot --> Container
    AequitasRoot --> Web
    AequitasRoot --> Release
    
    Container --> ContainerBuild
    Container --> ContainerCreate
    Container --> ContainerStart
    Container --> ContainerStop
    
    Web --> WebDev
    Web --> WebEnv
    
    Release --> ReleaseBump
    Release --> ReleaseBuild
    Release --> ReleaseUpload
```

**Sources:** [manage.py:25-203]()

## Docker Containerization

### Docker Configuration

The Docker setup uses a straightforward configuration optimized for the Python 3.6.6 runtime:

| Component | Configuration | Purpose |
|-----------|---------------|---------|
| Base Image | `python:3.6.6` | Python runtime environment |
| Working Directory | `/aequitas` | Application root |
| Installation Method | `python setup.py install` | Package installation |
| Entry Point | `python serve.py` | Web application startup |
| Exposed Port | 5000 | HTTP service port |

### Container Management Commands

The management CLI provides Docker container lifecycle management:

```mermaid
sequenceDiagram
    participant User
    participant ManageCLI as "manage.py"
    participant Docker
    participant Container as "aequitas-dev"
    
    User->>ManageCLI: manage container build
    ManageCLI->>Docker: docker build -t aequitas
    Docker-->>ManageCLI: Image built
    
    User->>ManageCLI: manage container create
    ManageCLI->>Docker: docker create -p 5000:5000<br/>--name aequitas-dev
    Docker-->>Container: Container created
    
    User->>ManageCLI: manage container start
    ManageCLI->>Container: docker start aequitas-dev
    Container-->>User: Service available on port 5000
    
    User->>ManageCLI: manage container stop
    ManageCLI->>Container: docker stop aequitas-dev
```

**Sources:** [Dockerfile:1-7](), [manage.py:36-72]()

## AWS Elastic Beanstalk Deployment

### Environment Configuration

Aequitas is configured for deployment on AWS Elastic Beanstalk with the following settings:

| Setting | Value | Purpose |
|---------|-------|---------|
| Application Name | `aequitas` | EB application identifier |
| Environment Name | `aequitas-pro` | Production environment |
| Platform | `Python 3.6` | Runtime platform |
| Region | `us-west-2` | AWS deployment region |
| WSGI Path | `serve.py` | Application entry point |

### Environment Settings

The EB deployment includes specific environment configurations:

```mermaid
graph LR
    subgraph "Elastic Beanstalk Configuration"
        AppEnv["Application Environment<br/>LC_ALL=en_US.UTF-8<br/>PYTHON_EGG_CACHE=/tmp/aequitas-pycache"]
        
        Command["Command Configuration<br/>Timeout=1200 seconds"]
        
        Python["Python Container<br/>WSGIPath=serve.py"]
        
        Static["Static Files<br/>/static/ → src/aequitas_webapp/static/"]
    end
    
    EBExtensions[".ebextensions/options.config"] --> AppEnv
    EBExtensions --> Command
    EBExtensions --> Python
    EBExtensions --> Static
```

**Sources:** [.ebextensions/options.config:1-11](), [.elasticbeanstalk/config.yml:1-18]()

### Deployment Management

The management CLI provides EB environment management through the `Web.Env` class:

```mermaid
graph TB
    subgraph "EB Environment Management"
        EnvCommands["Web.Env Commands"]
        
        Console["console<br/>eb console {env_name}"]
        Logs["logs<br/>eb logs {env_name}"]
        SSH["ssh<br/>eb ssh {env_name}"]
        Create["create<br/>eb create -nh -s {env_name}"]
        Deploy["deploy<br/>eb deploy -nh -l {version}"]
    end
    
    EnvCommands --> Console
    EnvCommands --> Logs
    EnvCommands --> SSH
    EnvCommands --> Create
    EnvCommands --> Deploy
    
    AWSProfile["AWS_EB_PROFILE<br/>Environment Variable"] -.-> EnvCommands
```

**Sources:** [manage.py:88-156](), [.envrc.example:9-10]()

## Package Distribution and Release Management

### Release Workflow

The release management system handles version bumping, package building, and PyPI distribution:

```mermaid
flowchart TD
    VersionBump["Release.bump<br/>bumpversion --message {message} {part}"]
    BuildDist["Release.build<br/>python setup.py sdist bdist_wheel"]
    UploadPyPI["Release.upload<br/>twine upload dist/aequitas-*"]
    
    VersionBump --> BuildDist
    BuildDist --> UploadPyPI
    
    BumpTypes["Version Parts<br/>• major<br/>• minor<br/>• patch"] --> VersionBump
    DistFiles["Distribution Files<br/>• Source distribution (sdist)<br/>• Wheel (bdist_wheel)"] --> UploadPyPI
```

### Release Commands

| Command | Function | Parameters |
|---------|----------|------------|
| `manage release bump {part}` | Increment version | `part`: major, minor, patch |
| `manage release build` | Build distributions | Creates sdist and wheel |
| `manage release upload` | Upload to PyPI | Optional version specification |

**Sources:** [manage.py:160-203]()

## Infrastructure Dependencies

### Required Tools and Services

The deployment infrastructure depends on several external tools and services:

| Tool | Purpose | Configuration |
|------|---------|---------------|
| Docker | Containerization | Image: `aequitas`, Container: `aequitas-dev` |
| AWS CLI | Cloud deployment | Profile: configured via `AWS_EB_PROFILE` |
| Elastic Beanstalk CLI | EB management | Application: `aequitas` |
| Twine | PyPI upload | Package: `aequitas` |
| Bumpversion | Version management | Configured bump message template |

### Environment Variables

Critical environment variables for deployment:

```mermaid
graph LR
    subgraph "Development"
        HOST["HOST<br/>Development server bind address"]
    end
    
    subgraph "AWS Deployment"
        AWSProfile["AWS_EB_PROFILE<br/>AWS credentials profile"]
        LCAll["LC_ALL<br/>Locale setting"]
        PythonCache["PYTHON_EGG_CACHE<br/>Python cache directory"]
    end
    
    subgraph "Management"
        PATH["PATH<br/>Management tool access"]
    end
```

**Sources:** [serve.py:17](), [.ebextensions/options.config:3-4](), [.envrc.example:20]()

---

