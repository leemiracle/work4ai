<!-- source: DeepWiki mcp.deepwiki.com · repo apify/crawlee-python · page 10 CLI and Project Templates · fetched 2026-11-17 -->

# CLI and Project Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/crawlee/_cli.py](src/crawlee/_cli.py)
- [src/crawlee/project_template/cookiecutter.json](src/crawlee/project_template/cookiecutter.json)
- [src/crawlee/project_template/hooks/post_gen_project.py](src/crawlee/project_template/hooks/post_gen_project.py)
- [src/crawlee/project_template/hooks/pre_gen_project.py](src/crawlee/project_template/hooks/pre_gen_project.py)
- [src/crawlee/project_template/{{cookiecutter.project_name}}/Dockerfile](src/crawlee/project_template/{{cookiecutter.project_name}}/Dockerfile)
- [src/crawlee/project_template/{{cookiecutter.project_name}}/README.md](src/crawlee/project_template/{{cookiecutter.project_name}}/README.md)
- [src/crawlee/project_template/{{cookiecutter.project_name}}/pyproject.toml](src/crawlee/project_template/{{cookiecutter.project_name}}/pyproject.toml)
- [src/crawlee/project_template/{{cookiecutter.project_name}}/requirements.txt](src/crawlee/project_template/{{cookiecutter.project_name}}/requirements.txt)
- [tests/e2e/conftest.py](tests/e2e/conftest.py)
- [tests/e2e/project_template/test_static_crawlers_templates.py](tests/e2e/project_template/test_static_crawlers_templates.py)
- [tests/e2e/project_template/utils.py](tests/e2e/project_template/utils.py)
- [tests/unit/test_cli.py](tests/unit/test_cli.py)

</details>



This document describes the Crawlee CLI tool and the project template system used to generate new crawler projects. The CLI provides a command-line interface for creating pre-configured projects with different crawler types, HTTP clients, and package managers. The template system uses Cookiecutter to generate project scaffolding with appropriate dependencies, configuration files, and Docker images.

For information about the development workflow and code quality tools used within Crawlee itself, see [Development Workflow](#9). For details on CI/CD pipelines that test and deploy these templates, see [CI/CD Pipeline](#11).

## CLI Command Structure

The Crawlee CLI is registered as a console script entry point in the package distribution:

```mermaid
graph TB
    User["User Terminal"]
    CLI["crawlee command<br/>[pyproject.toml:92]"]
    CLIModule["crawlee._cli:cli<br/>Entry Point Function"]
    Cookiecutter["cookiecutter.main.cookiecutter<br/>Template Engine"]
    TemplateDir["src/crawlee/project_template/<br/>Template Directory"]
    OutputProject["Generated Project<br/>Directory"]
    
    User --> CLI
    CLI --> CLIModule
    CLIModule --> Cookiecutter
    CLIModule --> TemplateDir
    Cookiecutter --> TemplateDir
    Cookiecutter --> OutputProject
```

**Sources:** [pyproject.toml:91-92](), [tests/e2e/project_template/test_static_crawlers_templates.py:58-71]()

The CLI command is defined as a script entry point that maps the `crawlee` command to the `crawlee._cli:cli` function. The CLI interacts with the Cookiecutter library to generate projects from templates.

For details on the `crawlee` CLI and its `create` command, see [crawlee CLI](#10.1).

## Template System Architecture

The template system uses Cookiecutter with Jinja2 templating to generate project files conditionally based on user parameters:

```mermaid
graph TB
    CookiecutterJSON["cookiecutter.json<br/>Template Configuration"]
    
    subgraph "Template Files"
        MainTemplate["templates/main.py<br/>Base Template"]
        PlaywrightMain["templates/main_playwright*.py<br/>Crawler-Specific"]
        RoutesTemplate["templates/routes*.py<br/>Handler Templates"]
        DockerfileTemplate["Dockerfile<br/>Container Config"]
        PyprojectTemplate["pyproject.toml<br/>Dependencies"]
        RequirementsTemplate["requirements.txt<br/>Pip Dependencies"]
    end
    
    subgraph "Generated Project Structure"
        GenMain["{{package_name}}/main.py"]
        GenRoutes["{{package_name}}/routes.py"]
        GenDockerfile["Dockerfile"]
        GenPyproject["pyproject.toml"]
        GenReq["requirements.txt"]
    end
    
    CookiecutterJSON --> MainTemplate
    CookiecutterJSON --> PlaywrightMain
    CookiecutterJSON --> RoutesTemplate
    CookiecutterJSON --> DockerfileTemplate
    CookiecutterJSON --> PyprojectTemplate
    CookiecutterJSON --> RequirementsTemplate
    
    MainTemplate --> GenMain
    RoutesTemplate --> GenRoutes
    DockerfileTemplate --> GenDockerfile
    PyprojectTemplate --> GenPyproject
    RequirementsTemplate --> GenReq
```

**Sources:** [src/crawlee/project_template/cookiecutter.json](), [src/crawlee/project_template/{{cookiecutter.project_name}}/{{cookiecutter.__package_name}}/main.py]()

The template system uses Jinja2's custom line statement prefix `# %` (configured in [src/crawlee/project_template/cookiecutter.json:11-13]()) to enable template logic that looks like Python comments. This allows template files to remain valid Python files for syntax highlighting while containing Jinja2 directives.

For a detailed breakdown of the generated project layout and Jinja template files, see [Project Template Structure](#10.2).

## Template Parameters

The `cookiecutter.json` file defines all available template parameters and their valid options:

| Parameter | Options | Default | Description |
|-----------|---------|---------|-------------|
| `project_name` | Any string | `"crawlee-python-project"` | Name of the generated project |
| `crawler_type` | `beautifulsoup`, `parsel`, `adaptive-beautifulsoup`, `adaptive-parsel`, `playwright`, `playwright-camoufox`, `playwright-chrome`, `playwright-firefox`, `playwright-webkit`, `stagehand` | `beautifulsoup` | Type of crawler to generate |
| `http_client` | `impit`, `httpx`, `curl-impersonate` | `impit` | HTTP client library to use |
| `package_manager` | `poetry`, `pip`, `uv` | `poetry` | Package manager for dependency management |
| `enable_apify_integration` | `true`, `false` | `false` | Whether to include Apify Actor integration |
| `install_project` | `true`, `false` | `true` | Whether to install dependencies after generation |
| `start_url` | Any URL string | `"https://crawlee.dev"` | Initial URL for the crawler |

**Computed Parameters:**

- `__package_name`: Automatically derived from `project_name` by converting to lowercase and replacing hyphens with underscores: `{{ cookiecutter.project_name|lower|replace('-', '_') }}`
- `__crawler_type`: Normalized crawler type name: `{{ cookiecutter.crawler_type|lower|replace('-', '_') }}`

**Sources:** [src/crawlee/project_template/cookiecutter.json:1-15]()

## Crawler Type to Template Mapping

The template system selects appropriate base templates and Docker images based on the `crawler_type` parameter:

```mermaid
graph LR
    subgraph "Crawler Types"
        BS["beautifulsoup"]
        Parsel["parsel"]
        AdaptiveBS["adaptive-beautifulsoup"]
        AdaptiveParsel["adaptive-parsel"]
        PW["playwright"]
        PWCam["playwright-camoufox"]
        PWChrome["playwright-chrome"]
        PWFirefox["playwright-firefox"]
        PWWebkit["playwright-webkit"]
        Stagehand["stagehand"]
    end
    
    subgraph "Main Template Files"
        MainBS["main_beautifulsoup.py"]
        MainParsel["main_parsel.py"]
        MainAdaptiveBS["main_adaptive_beautifulsoup.py"]
        MainAdaptiveParsel["main_adaptive_parsel.py"]
        MainPW["main_playwright.py"]
        MainPWChrome["main_playwright_chrome.py"]
        MainPWFirefox["main_playwright_firefox.py"]
        MainPWWebkit["main_playwright_webkit.py"]
        MainStagehand["main_stagehand.py"]
    end
    
    subgraph "Docker Base Images"
        DockerPython["apify/actor-python:3.13"]
        DockerPW["apify/actor-python-playwright:3.13"]
        DockerPWCam["apify/actor-python-playwright-camoufox:3.13"]
        DockerPWChrome["apify/actor-python-playwright-chrome:3.13"]
        DockerPWFirefox["apify/actor-python-playwright-firefox:3.13"]
        DockerPWWebkit["apify/actor-python-playwright-webkit:3.13"]
    end
    
    BS --> MainBS
    BS --> DockerPython
    
    Parsel --> MainParsel
    Parsel --> DockerPython

    AdaptiveBS --> MainAdaptiveBS
    AdaptiveBS --> DockerPW

    AdaptiveParsel --> MainAdaptiveParsel
    AdaptiveParsel --> DockerPW
    
    PW --> MainPW
    PW --> DockerPW
    
    PWCam --> MainPW
    PWCam --> DockerPWCam
    
    PWChrome --> MainPWChrome
    PWChrome --> DockerPWChrome
    
    PWFirefox --> MainPWFirefox
    PWFirefox --> DockerPWFirefox
    
    PWWebkit --> MainPWWebkit
    PWWebkit --> DockerPWWebkit

    Stagehand --> MainStagehand
    Stagehand --> DockerPW
```

**Sources:** [src/crawlee/project_template/{{cookiecutter.project_name}}/Dockerfile:4-27](), [src/crawlee/project_template/{{cookiecutter.project_name}}/{{cookiecutter.__package_name}}/main.py:1]()

The template includes specialized Docker images for each Playwright browser variant ([src/crawlee/project_template/{{cookiecutter.project_name}}/Dockerfile:4-27]()), with the `playwright-camoufox` variant requiring additional runtime setup ([src/crawlee/project_template/{{cookiecutter.project_name}}/Dockerfile:103-105]()).

## Generated Project Structure

A generated project follows this directory layout:

```mermaid
graph TB
    Root["{{project_name}}/<br/>Project Root"]
    
    Package["{{package_name}}/<br/>Python Package"]
    Init["__init__.py"]
    Main["main.py<br/>Entry Point"]
    Routes["routes.py<br/>Request Handlers"]
    
    Dockerfile["Dockerfile<br/>Container Definition"]
    Pyproject["pyproject.toml<br/>Project Metadata"]
    Requirements["requirements.txt<br/>(pip only)"]
    UVLock["uv.lock<br/>(uv only)"]
    PoetryLock["poetry.lock<br/>(poetry only)"]
    Readme["README.md"]
    
    Root --> Package
    Root --> Dockerfile
    Root --> Pyproject
    Root --> Requirements
    Root --> UVLock
    Root --> PoetryLock
    Root --> Readme
    
    Package --> Init
    Package --> Main
    Package --> Routes
```

**Sources:** [tests/e2e/project_template/test_static_crawlers_templates.py:58-71]()

### Main Entry Point Template

The `main.py` file is generated using template inheritance. The base template ([src/crawlee/project_template/templates/main.py:1-53]()) defines the overall structure with blocks that crawler-specific templates extend:

**Template Blocks:**
- `import`: Crawler class imports
- `http_client_instantiation`: HTTP client configuration
- `pre_main`: Optional setup code before main function
- `instantiation`: Crawler instantiation code

**Conditional Structure:**
```python
# Apify integration (optional)
if enable_apify_integration:
    from apify import Actor
    async with Actor:
        # Crawler code indented
```

**Sources:** [src/crawlee/project_template/templates/main.py:1-53]()

### Routes Template Selection

The `routes.py` file is selected based on crawler type using Jinja2 include directives:

```jinja2
{% if cookiecutter.crawler_type.startswith('playwright') %}
{% include 'routes_playwright.py' %}
{% else %}
{% include 'routes_%s.py' % cookiecutter.__crawler_type %}
{% endif %}
```

**Sources:** [src/crawlee/project_template/{{cookiecutter.project_name}}/{{cookiecutter.__package_name}}/routes.py:1-5]()

## Package Manager Support

The template system generates different dependency files and Docker build instructions based on the `package_manager` parameter:

### Poetry Configuration

**Generated Files:**
- `pyproject.toml` with `[tool.poetry]` section
- `poetry.lock` (created during installation)

**Docker Build Steps ([src/crawlee/project_template/{{cookiecutter.project_name}}/Dockerfile:33-54]()):**
1. Install Poetry and `poetry-plugin-export`
2. Copy `pyproject.toml` and `poetry.lock`
3. Export to requirements.txt format
4. Replace Playwright version with pre-installed version
5. Install using pip with `--no-dependencies` flag

### UV Configuration

**Generated Files:**
- `pyproject.toml` with standard format
- `uv.lock` (created during installation)

**Docker Build Steps ([src/crawlee/project_template/{{cookiecutter.project_name}}/Dockerfile:56-71]()):**
1. Install UV package manager
2. Set `UV_PROJECT_ENVIRONMENT="/usr/local"`
3. Copy `pyproject.toml` and `uv.lock`
4. Detect if Playwright is pre-installed
5. Run `uv sync` with conditional Playwright exclusion

### Pip Configuration

**Generated Files:**
- `requirements.txt` with pinned dependencies

**Docker Build Steps ([src/crawlee/project_template/{{cookiecutter.project_name}}/Dockerfile:73-90]()):**
1. Copy `requirements.txt`
2. Replace Playwright version with pre-installed version
3. Install directly with pip

**Sources:** [src/crawlee/project_template/{{cookiecutter.project_name}}/Dockerfile:33-90]()

## Dependency Configuration

The template generates dependency specifications differently for each package manager:

### PyProject.toml Format

The `pyproject.toml` template ([src/crawlee/project_template/{{cookiecutter.project_name}}/pyproject.toml:1-31]()) uses Jinja2 to build the `extras` list:

```jinja2
{% if cookiecutter.crawler_type.startswith('adaptive-') %}
{% set extras = ['adaptive-crawler', 'beautifulsoup', 'parsel'] %}
{% elif cookiecutter.crawler_type.startswith('playwright') %}
{% set extras = ['playwright'] %}
{% elif cookiecutter.crawler_type == 'stagehand' %}
{% set extras = ['stagehand'] %}
{% else %}
{% set extras = [cookiecutter.crawler_type] %}
{% endif %}
{% if cookiecutter.http_client in ('httpx', 'curl-impersonate') %}
{% do extras.append(cookiecutter.http_client) %}
{% endif %}
```

Then outputs: `crawlee[{{ extras|join(',') }}]`

**Additional Dependencies:**
- `camoufox[geoip]~=0.5.6` if crawler_type is `playwright-camoufox`
- `apify` if `enable_apify_integration` is true

### Requirements.txt Format

The `requirements.txt` template ([src/crawlee/project_template/{{cookiecutter.project_name}}/requirements.txt:1-19]()) uses similar logic but outputs in requirements.txt format:

```
crawlee[playwright,httpx]
apify
camoufox[geoip]~=0.5.6
```

**Sources:** [src/crawlee/project_template/{{cookiecutter.project_name}}/pyproject.toml:1-31](), [src/crawlee/project_template/{{cookiecutter.project_name}}/requirements.txt:1-19]()

## Docker Image Selection

The Dockerfile template conditionally selects base images using Jinja2 conditionals:

```mermaid
graph TB
    CrawlerType{"crawler_type"}
    
    PlaywrightBase["apify/actor-python-playwright:3.13"]
    CamoufoxBase["apify/actor-python-playwright-camoufox:3.13"]
    ChromeBase["apify/actor-python-playwright-chrome:3.13"]
    FirefoxBase["apify/actor-python-playwright-firefox:3.13"]
    WebkitBase["apify/actor-python-playwright-webkit:3.13"]
    PythonBase["apify/actor-python:3.13"]
    
    CrawlerType -->|"playwright"| PlaywrightBase
    CrawlerType -->|"adaptive-beautifulsoup"| PlaywrightBase
    CrawlerType -->|"adaptive-parsel"| PlaywrightBase
    CrawlerType -->|"stagehand"| PlaywrightBase
    CrawlerType -->|"playwright-camoufox"| CamoufoxBase
    CrawlerType -->|"playwright-chrome"| ChromeBase
    CrawlerType -->|"playwright-firefox"| FirefoxBase
    CrawlerType -->|"playwright-webkit"| WebkitBase
    CrawlerType -->|"beautifulsoup/parsel"| PythonBase
```

**Special Handling:**

For `playwright-camoufox`, the Dockerfile includes an additional step to fetch Camoufox browser files:
```dockerfile
# Fetch camoufox files that are always needed when using camoufox.
RUN python -m camoufox fetch
```

**Sources:** [src/crawlee/project_template/{{cookiecutter.project_name}}/Dockerfile:1-109]()

## HTTP Client Configuration

The template system generates HTTP client instantiation code based on the `http_client` parameter:

```mermaid
graph TB
    HTTPClient{"http_client parameter"}
    
    ImpitImport["from crawlee.http_clients import ImpitHttpClient"]
    HttpxImport["from crawlee.http_clients import HttpxHttpClient"]
    CurlImport["from crawlee.http_clients import CurlImpersonateHttpClient"]
    
    ImpitInst["http_client=ImpitHttpClient()"]
    HttpxInst["http_client=HttpxHttpClient()"]
    CurlInst["http_client=CurlImpersonateHttpClient()"]
    
    HTTPClient -->|"impit"| ImpitImport
    HTTPClient -->|"httpx"| HttpxImport
    HTTPClient -->|"curl-impersonate"| CurlImport
    
    ImpitImport --> ImpitInst
    HttpxImport --> HttpxInst
    CurlImport --> CurlInst
```

The HTTP client is passed to the crawler constructor in the generated code:

```python
crawler = BeautifulSoupCrawler(
    request_handler=router,
    max_requests_per_crawl=10,
    http_client=ImpitHttpClient(),  # Generated based on parameter
)
```

**Sources:** [src/crawlee/project_template/templates/main.py:6-25]()

## E2E Template Testing

The template system is tested end-to-end by generating projects with all parameter combinations and deploying them to Apify:

```mermaid
graph TB
    TestParam["Test Parameters<br/>42 combinations"]
    
    subgraph "Parameter Matrix"
        CT["crawler_type: 10 options"]
        HC["http_client: 3 options"]
        PM["package_manager: 3 options"]
    end
    
    Generate["cookiecutter()<br/>Generate Project"]
    PatchWheel["patch_crawlee_version_in_project()<br/>Use Local Build"]
    ApifyLogin["apify login"]
    ApifyInit["apify init -y"]
    ApifyPush["apify push<br/>Build & Deploy"]
    ApifyRun["actor.start()<br/>Run on Platform"]
    Validate["Validate Output<br/>≥10 requests"]
    
    TestParam --> CT
    TestParam --> HC
    TestParam --> PM
    
    CT --> Generate
    HC --> Generate
    PM --> Generate
    
    Generate --> PatchWheel
    PatchWheel --> ApifyLogin
    ApifyLogin --> ApifyInit
    ApifyInit --> ApifyPush
    ApifyPush --> ApifyRun
    ApifyRun --> Validate
```

**Test Execution ([tests/e2e/project_template/test_static_crawlers_templates.py:47-122]()):**

1. Generate project with `cookiecutter()`
2. Patch Crawlee version to use local wheel build
3. Execute Apify CLI commands: `login`, `init`, `push`
4. Start actor run with 8192 MB memory
5. Wait for completion and validate:
   - Status is `SUCCEEDED`
   - Logs contain stop reason message
   - At least 10 requests were processed

**Sources:** [tests/e2e/project_template/test_static_crawlers_templates.py:19-122](), [tests/e2e/conftest.py:30-64]()

## Template Parameterization Summary

The following table shows how parameters combine to generate different project configurations:

| Crawler Type | HTTP Clients | Package Managers | Docker Base Image | Total Combinations |
|--------------|--------------|------------------|-------------------|-------------------|
| beautifulsoup | impit, httpx, curl-impersonate | pip, uv, poetry | apify/actor-python:3.13 | 9 |
| parsel | impit, httpx, curl-impersonate | pip, uv, poetry | apify/actor-python:3.13 | 9 |
| adaptive-beautifulsoup | impit, httpx, curl-impersonate | pip, uv, poetry | apify/actor-python-playwright:3.13 | 9 |
| adaptive-parsel | impit, httpx, curl-impersonate | pip, uv, poetry | apify/actor-python-playwright:3.13 | 9 |
| playwright | impit, httpx, curl-impersonate | pip, uv, poetry | apify/actor-python-playwright:3.13 | 9 |
| playwright-camoufox | impit, httpx, curl-impersonate | pip, uv, poetry | apify/actor-python-playwright-camoufox:3.13 | 9 |
| playwright-chrome | impit, httpx, curl-impersonate | pip, uv, poetry | apify/actor-python-playwright-chrome:3.13 | 9 |
| playwright-firefox | impit, httpx, curl-impersonate | pip, uv, poetry | apify/actor-python-playwright-firefox:3.13 | 9 |
| playwright-webkit | impit, httpx, curl-impersonate | pip, uv, poetry | apify/actor-python-playwright-webkit:3.13 | 9 |
| stagehand | impit, httpx, curl-impersonate | pip, uv, poetry | apify/actor-python-playwright:3.13 | 9 |

**Total Valid Combinations:** 90 (10 crawler types × 3 HTTP clients × 3 package managers)

However, the E2E tests run 42 combinations based on pytest parametrization with specific test markers ([tests/e2e/project_template/test_static_crawlers_templates.py:19-46]()).

**Sources:** [tests/e2e/project_template/test_static_crawlers_templates.py:19-53](), [src/crawlee/project_template/cookiecutter.json:2-8]()

---

