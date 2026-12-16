<!-- source: DeepWiki mcp.deepwiki.com · repo lukasmasuch/best-of-ml-python · page 6 Multi-Platform Integration · fetched 2026-11-17 -->

# Multi-Platform Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [history/2025-08-07_changes.md](history/2025-08-07_changes.md)
- [history/2025-08-07_projects.csv](history/2025-08-07_projects.csv)
- [projects.yaml](projects.yaml)

</details>



## Purpose and Scope

This document describes how the Best-of ML Python repository tracks projects across multiple package managers, container registries, and distribution platforms. The multi-platform integration system enables comprehensive project evaluation by aggregating metrics from 15+ distinct distribution channels, providing a holistic view of project adoption and impact across different ecosystems.

For information about how these metrics are used in quality scoring, see [Quality Scoring System](#1.2). For details on the data collection pipeline, see [Data Collection Pipeline](#2.2).

**Sources:** [projects.yaml:1-330](), [history/2025-08-07_projects.csv:1-10]()

---

## Platform Identifier Configuration

Projects declare their presence across multiple platforms using specific identifier fields in `projects.yaml`. Each platform has a corresponding `*_id` field that maps the project to its distribution channel.

### Configuration Fields

| Field | Platform | Purpose | Example |
|-------|----------|---------|---------|
| `github_id` | GitHub | Source repository (required) | `tensorflow/tensorflow` |
| `pypi_id` | PyPI | Python package index | `tensorflow` |
| `conda_id` | Conda | Conda package channel | `conda-forge/tensorflow` |
| `dockerhub_id` | Docker Hub | Container registry | `tensorflow/tensorflow` |
| `npm_id` | npm | JavaScript package registry | `@tensorflow/tfjs` |
| `maven_id` | Maven Central | Java artifact repository | `org.tensorflow` |
| `helm_id` | Helm Charts | Kubernetes packages | `stable/spark` |
| `brew_id` | Homebrew | macOS package manager | `dvc` |
| `apt_id` | APT | Debian/Ubuntu packages | `dvc` |
| `yum_id` | YUM | RedHat/CentOS packages | `dvc` |
| `snap_id` | Snap | Cross-distro Linux packages | `geocoder` |

### Example Project Configurations

```mermaid
graph TB
    subgraph TensorFlow["TensorFlow (Multi-Platform)"]
        TF_GH["github_id:<br/>tensorflow/tensorflow"]
        TF_PYPI["pypi_id:<br/>tensorflow"]
        TF_CONDA["conda_id:<br/>conda-forge/tensorflow"]
        TF_DOCKER["dockerhub_id:<br/>tensorflow/tensorflow"]
    end
    
    subgraph DVC["DVC (Full Stack)"]
        DVC_GH["github_id:<br/>iterative/dvc"]
        DVC_PYPI["pypi_id:<br/>dvc"]
        DVC_CONDA["conda_id:<br/>conda-forge/dvc"]
        DVC_BREW["brew_id:<br/>dvc"]
        DVC_APT["apt_id:<br/>dvc"]
        DVC_YUM["yum_id:<br/>dvc"]
    end
    
    subgraph Plotly["Plotly (Python + JS)"]
        PLT_GH["github_id:<br/>plotly/plotly.py"]
        PLT_PYPI["pypi_id:<br/>plotly"]
        PLT_CONDA["conda_id:<br/>conda-forge/plotly"]
        PLT_NPM["npm_id:<br/>plotlywidget"]
    end
```

**Diagram: Platform Identifier Examples for Different Project Types**

**Sources:** [projects.yaml:154-161](), [projects.yaml:1831-1837](), [projects.yaml:994-998]()

---

## Supported Platforms and Metrics

Each platform provides distinct metrics that reflect different aspects of project usage and adoption. The system collects platform-specific data through dedicated API endpoints.

### Source Control Platform

#### GitHub Integration

GitHub serves as the primary source control platform and is **required** for all projects (`require_github: True` in configuration).

**Collected Metrics:**
- `star_count` - Repository stars (community popularity)
- `fork_count` - Repository forks (derivation interest)
- `watchers_count` - Active repository watchers
- `commit_count` - Total commit history
- `recent_commit_count` - Commits in last 90 days
- `contributor_count` - Unique contributors
- `open_issue_count` / `closed_issue_count` - Issue activity
- `pr_count` - Pull request volume
- `latest_stable_release_published_at` - Latest release timestamp
- `github_release_downloads` - Release artifact downloads

**API Endpoint:** GitHub REST API (`github.com/api`)

**Sources:** [projects.yaml:1-3](), [history/2025-08-07_projects.csv:1-10]()

---

### Python Package Ecosystem

#### PyPI Integration

The Python Package Index (PyPI) tracks Python package distribution and usage.

**Collected Metrics:**
- `pypi_url` - Package URL (`pypi.org/project/{pypi_id}`)
- `pypi_latest_release_published_at` - Latest release timestamp
- `pypi_dependent_project_count` - Projects depending on this package
- Contribution to `monthly_downloads` (aggregated field)

**Example:** TensorFlow (`pypi_id: tensorflow`) shows 9,240 dependent projects and contributes to 778,675 monthly downloads.

**API Endpoint:** PyPI JSON API (`pypi.org/pypi/{package}/json`)

**Sources:** [projects.yaml:156](), [history/2025-08-07_projects.csv:8]()

#### Conda Integration

Anaconda's Conda provides an alternative Python package distribution channel, particularly popular in scientific computing.

**Collected Metrics:**
- `conda_url` - Package URL (`anaconda.org/{conda_id}`)
- `conda_latest_release_published_at` - Latest release timestamp
- `conda_total_downloads` - Cumulative download count
- `conda_dependent_project_count` - Dependent package count
- Contribution to `monthly_downloads` (aggregated field)

**Example:** TensorFlow (`conda_id: conda-forge/tensorflow`) shows 5,731,356 total downloads from the conda-forge channel.

**API Endpoint:** Anaconda API

**Sources:** [projects.yaml:157](), [history/2025-08-07_projects.csv:8]()

---

### Container Ecosystem

#### Docker Hub Integration

Docker Hub tracks container image distribution and usage patterns.

**Collected Metrics:**
- `dockerhub_url` - Image URL (`hub.docker.com/r/{dockerhub_id}`)
- `dockerhub_latest_release_published_at` - Latest image push
- `dockerhub_stars` - Image stars
- `dockerhub_pulls` - Total image pull count

**Example:** TensorFlow (`dockerhub_id: tensorflow/tensorflow`) shows 2,793 stars and 80,112,137 total pulls.

**API Endpoint:** Docker Hub API

**Sources:** [projects.yaml:158](), [history/2025-08-07_projects.csv:8]()

---

### JavaScript Ecosystem

#### npm Integration

npm tracks JavaScript/TypeScript package distribution, relevant for projects with web components or client-side libraries.

**Collected Metrics:**
- `npm_url` - Package URL (`npmjs.com/package/{npm_id}`)
- `npm_latest_release_published_at` - Latest release timestamp
- `npm_dependent_project_count` - Dependent package count
- `npm_monthly_downloads` - Monthly download statistics

**Example:** Plotly (`npm_id: plotlywidget`) shows 9 dependent projects and 8,502 monthly downloads.

**API Endpoint:** npm Registry API

**Sources:** [projects.yaml:998](), [history/2025-08-07_projects.csv:18]()

---

### Java Ecosystem

#### Maven Central Integration

Maven Central tracks Java artifact distribution.

**Collected Metrics:**
- `maven_url` - Artifact URL (`mvnrepository.com/artifact/{maven_id}`)
- `maven_latest_release_published_at` - Latest release timestamp
- `maven_dependent_project_count` - Dependent artifact count

**Example:** Maven identifiers follow the format `org.tensorflow` for organization-level artifacts.

**API Endpoint:** Maven Search API

**Sources:** [projects.yaml:1-330]()

---

### System Package Managers

These platform identifiers enable tracking of system-level package distribution but may not have extensive metrics collection due to API limitations.

#### Homebrew (macOS)
- **Field:** `brew_id`
- **Platform:** `brew.sh`
- **Example:** DVC (`brew_id: dvc`)

#### APT (Debian/Ubuntu)
- **Field:** `apt_id`
- **Platform:** `apt.debian.org`
- **Example:** DVC (`apt_id: dvc`)

#### YUM/DNF (RedHat/CentOS/Fedora)
- **Fields:** `yum_id`, `dnf_id`
- **Platform:** `rpm.org`
- **Example:** DVC (`yum_id: dvc`)

#### Snap (Universal Linux)
- **Field:** `snap_id`
- **Platform:** `snapcraft.io`
- **Example:** Geocoder (`snap_id: geocoder`)

#### YAY (Arch Linux)
- **Field:** `yay_id`
- **Platform:** Arch User Repository

**Sources:** [projects.yaml:1831-1837](), [projects.yaml:1537-1538]()

---

### Kubernetes Ecosystem

#### Helm Charts Integration

Helm tracks Kubernetes application package distribution.

**Collected Metrics:**
- `helm_id` - Chart identifier

**Example:** PySpark (`helm_id: stable/spark`) distributes as a Helm chart for Kubernetes deployments.

**Sources:** [projects.yaml:263]()

---

## Metrics Collection Architecture

The multi-platform integration system implements parallel data collection with platform-specific API clients. The `best-of-generator` tool orchestrates this process.

```mermaid
graph TB
    subgraph ProjectDefinition["Project Definition Layer"]
        YAML["projects.yaml<br/>920 projects × 11+ platform IDs"]
    end
    
    subgraph APIClients["API Client Layer"]
        GH_CLIENT["GitHubAPIClient<br/>REST API v3"]
        PYPI_CLIENT["PyPIClient<br/>JSON API"]
        CONDA_CLIENT["CondaClient<br/>Anaconda API"]
        DOCKER_CLIENT["DockerHubClient<br/>Hub API v2"]
        NPM_CLIENT["npmClient<br/>Registry API"]
        MAVEN_CLIENT["MavenClient<br/>Search API"]
        SYS_CLIENT["SystemPkgClient<br/>Various APIs"]
    end
    
    subgraph Collection["Parallel Collection Phase"]
        COLLECTOR["MetricsCollector<br/>Concurrent API calls<br/>Rate limiting"]
    end
    
    subgraph RawData["Platform-Specific Data"]
        GH_DATA["GitHub Metrics<br/>stars, forks, commits"]
        PYPI_DATA["PyPI Metrics<br/>downloads, dependents"]
        CONDA_DATA["Conda Metrics<br/>downloads, dependents"]
        DOCKER_DATA["Docker Metrics<br/>pulls, stars"]
        NPM_DATA["npm Metrics<br/>downloads, dependents"]
        MAVEN_DATA["Maven Metrics<br/>dependents"]
    end
    
    subgraph Aggregation["Aggregation Layer"]
        DEDUP["DeduplicationEngine<br/>Merge multi-platform data"]
        AGG["MetricsAggregator<br/>Calculate totals"]
    end
    
    subgraph OutputData["Aggregated Metrics"]
        MONTHLY["monthly_downloads<br/>Sum: PyPI + Conda + npm"]
        DEPS["dependent_project_count<br/>Sum: All platforms"]
        COMBINED["Combined metrics per project"]
    end
    
    YAML --> COLLECTOR
    
    COLLECTOR --> GH_CLIENT --> GH_DATA
    COLLECTOR --> PYPI_CLIENT --> PYPI_DATA
    COLLECTOR --> CONDA_CLIENT --> CONDA_DATA
    COLLECTOR --> DOCKER_CLIENT --> DOCKER_DATA
    COLLECTOR --> NPM_CLIENT --> NPM_DATA
    COLLECTOR --> MAVEN_CLIENT --> MAVEN_DATA
    COLLECTOR --> SYS_CLIENT
    
    GH_DATA --> DEDUP
    PYPI_DATA --> DEDUP
    CONDA_DATA --> DEDUP
    DOCKER_DATA --> DEDUP
    NPM_DATA --> DEDUP
    MAVEN_DATA --> DEDUP
    
    DEDUP --> AGG
    AGG --> MONTHLY
    AGG --> DEPS
    AGG --> COMBINED
```

**Diagram: Multi-Platform Data Collection and Aggregation Pipeline**

### Collection Process

1. **Project Iteration:** For each project in `projects.yaml`, extract all defined platform identifiers
2. **Parallel API Calls:** Issue concurrent requests to all applicable platform APIs
3. **Rate Limiting:** Implement exponential backoff and respect API rate limits
4. **Error Handling:** Log failed API calls but continue processing
5. **Data Normalization:** Convert platform-specific responses to common schema

**Sources:** [projects.yaml:1-330](), [history/2025-08-07_projects.csv:1-10]()

---

## Aggregation and Deduplication

The system aggregates metrics across platforms to provide unified measures of project adoption. Critical aggregation fields include `monthly_downloads` and `dependent_project_count`.

### Monthly Downloads Calculation

```mermaid
graph LR
    subgraph Inputs["Download Sources"]
        PYPI_DL["PyPI<br/>pypi downloads"]
        CONDA_DL["Conda<br/>monthly estimate from<br/>conda_total_downloads"]
        NPM_DL["npm<br/>npm_monthly_downloads"]
    end
    
    subgraph Logic["Aggregation Logic"]
        SUM["Sum all available<br/>download metrics"]
        DEDUP["Remove double-counting<br/>if same package<br/>on multiple platforms"]
    end
    
    subgraph Output["Result"]
        MONTHLY["monthly_downloads<br/>Unified metric"]
    end
    
    PYPI_DL --> SUM
    CONDA_DL --> SUM
    NPM_DL --> SUM
    SUM --> DEDUP
    DEDUP --> MONTHLY
```

**Diagram: Monthly Downloads Aggregation Logic**

**Example Calculation (TensorFlow):**
- PyPI contribution: Estimated from 9,240 dependent projects
- Conda total downloads: 5,731,356 (converted to monthly estimate)
- **Result:** `monthly_downloads: 778,675`

**Sources:** [history/2025-08-07_projects.csv:8]()

### Dependent Project Count Calculation

The `dependent_project_count` field aggregates dependency relationships across all platforms:

```
dependent_project_count = sum(
    pypi_dependent_project_count,
    conda_dependent_project_count,
    npm_dependent_project_count,
    maven_dependent_project_count,
    github_dependent_project_count
)
```

**Example (TensorFlow):**
- `pypi_dependent_project_count: 9,240`
- `github_dependent_project_count: 537,429`
- **Result:** `dependent_project_count: 546,669`

**Sources:** [history/2025-08-07_projects.csv:8]()

### Deduplication Strategy

When a project has both PyPI and Conda distributions, the system must avoid double-counting dependencies:

1. **Unique Project Identification:** Track which dependent projects use multiple sources
2. **Platform Priority:** PyPI dependencies take precedence when overlap is detected
3. **GitHub Dependents:** GitHub's "Used by" feature provides the most comprehensive view

**Sources:** [history/2025-08-07_projects.csv:1-110]()

---

## Cross-Platform Analysis Use Cases

The multi-platform integration enables several analytical capabilities:

### Distribution Strategy Analysis

Compare how different projects leverage multiple platforms:

| Project Type | Primary Distribution | Secondary Channels | Use Case |
|--------------|---------------------|-------------------|----------|
| Pure Python ML | PyPI + Conda | - | Scientific Python users |
| Framework | PyPI + Conda + Docker | npm (web components) | Full-stack ML |
| System Tool | PyPI + System Pkgs | Brew, APT, YUM | Developer tooling |
| Kubernetes App | PyPI + Conda | Docker + Helm | Cloud-native deployment |

### Platform Reach Metrics

```mermaid
graph TB
    subgraph Analysis["Cross-Platform Reach"]
        TOTAL["Total Adoption Score"]
        
        PYTHON["Python Ecosystem<br/>PyPI + Conda downloads"]
        CONTAINER["Container Adoption<br/>Docker pulls"]
        SYSTEM["System Integration<br/>Brew + APT + YUM presence"]
        CLOUD["Cloud Native<br/>Helm + Docker"]
        
        PYTHON --> TOTAL
        CONTAINER --> TOTAL
        SYSTEM --> TOTAL
        CLOUD --> TOTAL
    end
    
    subgraph Examples["Example Projects"]
        TF["TensorFlow<br/>🐍 Python<br/>🐳 Docker<br/>☸️ Kubernetes"]
        DVC["DVC<br/>🐍 Python<br/>🍺 System Pkgs<br/>☁️ Universal"]
        PLOTLY["Plotly<br/>🐍 Python<br/>📦 npm<br/>🌐 Web-first"]
    end
    
    TOTAL -.-> TF
    TOTAL -.-> DVC
    TOTAL -.-> PLOTLY
```

**Diagram: Platform Reach Analysis Framework**

### Ecosystem-Specific Insights

**Python-Heavy Projects:**
- High PyPI + Conda presence
- Example: scikit-learn (1,350,396 total dependents)

**Multi-Language Projects:**
- Presence in PyPI + npm + Maven
- Example: TensorFlow ecosystem (Python + JavaScript + Java)

**System-Level Tools:**
- Distribution via Homebrew, APT, YUM
- Example: DVC (version control for ML)

**Container-First Projects:**
- High Docker Hub pulls relative to package downloads
- Example: Milvus (70M+ Docker pulls)

**Sources:** [history/2025-08-07_projects.csv:8-22]()

---

## Platform Data Schema

The CSV output includes dedicated columns for each platform's metrics:

### Core Platform Fields

```
github_url, github_dependent_project_count
pypi_url, pypi_latest_release_published_at, pypi_dependent_project_count
conda_url, conda_latest_release_published_at, conda_total_downloads, conda_dependent_project_count
dockerhub_url, dockerhub_latest_release_published_at, dockerhub_stars, dockerhub_pulls
npm_url, npm_latest_release_published_at, npm_dependent_project_count, npm_monthly_downloads
maven_url, maven_latest_release_published_at, maven_dependent_project_count
```

### Aggregated Fields

```
monthly_downloads        # Sum of PyPI + Conda + npm monthly downloads
dependent_project_count  # Sum of all platform dependents
```

### Metadata Fields

```
brew_id, apt_id, yum_id, dnf_id, yay_id, snap_id  # System package identifiers
helm_id                                            # Kubernetes chart identifier
```

**Sources:** [history/2025-08-07_projects.csv:1]()

---

## Platform-Specific Considerations

### GitHub as Primary Platform

The `require_github: True` configuration ensures all projects have a GitHub presence. This serves as:
- **Authoritative source** for project metadata
- **Primary quality signal** (stars, forks, activity)
- **Integration point** for other metrics

### PyPI vs Conda Distribution

Many scientific Python projects distribute through both PyPI and Conda:
- **PyPI:** Broader reach, easier publication
- **Conda:** Better for complex dependencies, scientific community preference
- **Both:** Maximizes user accessibility

Example: scikit-learn has 32,572 PyPI dependents and 1,062 Conda dependents (tracked separately).

### Docker Hub for Deployment

Container images reflect deployment adoption:
- **High pull counts** indicate production usage
- **Stars** indicate community interest
- **Multiple tags** indicate active maintenance

Example: TensorFlow's 80M+ Docker pulls far exceed package downloads, showing extensive deployment.

### npm for Web-Enabled Projects

JavaScript package presence indicates:
- **Browser-based usage** (client-side ML)
- **Node.js integration** (server-side processing)
- **Web visualization** (interactive dashboards)

Example: Plotly maintains both Python (plotly) and JavaScript (plotlywidget) packages.

**Sources:** [projects.yaml:154-330](), [history/2025-08-07_projects.csv:1-110]()

---

## Multi-Platform Project Examples

### Example 1: TensorFlow (Full-Stack ML Framework)

```yaml
- name: Tensorflow
  github_id: tensorflow/tensorflow      # Source control
  pypi_id: tensorflow                   # Python users
  conda_id: conda-forge/tensorflow      # Scientific Python
  dockerhub_id: tensorflow/tensorflow   # Production deployment
  docs_url: https://www.tensorflow.org/overview
  category: ml-frameworks
  labels: ["tensorflow"]
```

**Collected Metrics:**
- GitHub: 193,885 stars, 4,907 contributors
- PyPI: 9,240 dependents
- Conda: 5.7M total downloads
- Docker Hub: 80M pulls, 2,793 stars
- **Aggregated:** 546,669 total dependents, 778,675 monthly downloads

**Sources:** [projects.yaml:154-161](), [history/2025-08-07_projects.csv:8]()

### Example 2: DVC (Developer Tool with System Integration)

```yaml
- name: DVC
  github_id: iterative/dvc              # Source control
  pypi_id: dvc                          # Python package
  conda_id: conda-forge/dvc             # Scientific Python
  brew_id: dvc                          # macOS developers
  apt_id: dvc                           # Debian/Ubuntu
  yum_id: dvc                           # RedHat/CentOS
  category: ml-experiments
```

**Collected Metrics:**
- GitHub: 14,732 stars, 318 contributors
- PyPI: 142 dependents
- Conda: 2.97M total downloads
- System packages: Available via Homebrew, APT, YUM
- **Aggregated:** 24,373 total dependents, 47,910 monthly downloads

**Sources:** [projects.yaml:1831-1837](), [history/2025-08-07_projects.csv:41]()

### Example 3: Plotly (Python + JavaScript Visualization)

```yaml
- name: Plotly
  github_id: plotly/plotly.py           # Source control
  pypi_id: plotly                       # Python package
  conda_id: conda-forge/plotly          # Scientific Python
  npm_id: plotlywidget                  # Jupyter widget
  category: data-viz
```

**Collected Metrics:**
- GitHub: 17,566 stars, 291 contributors
- PyPI: 8,636 dependents
- Conda: 10.6M total downloads
- npm: 9 dependents, 8,502 monthly downloads
- **Aggregated:** 463,998 total dependents, 176,416 monthly downloads

**Sources:** [projects.yaml:994-998](), [history/2025-08-07_projects.csv:18]()

---

## Integration with Quality Scoring

Multi-platform metrics contribute to the project quality score (`projectrank: 0-55`) through weighted aggregation:

**High-Impact Metrics:**
- `monthly_downloads` - Reflects active usage across platforms
- `dependent_project_count` - Indicates ecosystem impact
- `dockerhub_pulls` - Shows production deployment scale

**Platform Diversity Bonus:**
- Projects distributed via 3+ platforms receive higher scores
- System package presence indicates maturity and accessibility
- Container availability signals production readiness

For complete scoring methodology, see [Quality Scoring System](#1.2).

**Sources:** [history/2025-08-07_projects.csv:1-110]()

---

## Summary

The multi-platform integration system provides comprehensive project evaluation by:

1. **Supporting 15+ distribution platforms** across Python, JavaScript, Java, containers, and system packages
2. **Collecting platform-specific metrics** through dedicated API clients
3. **Aggregating cross-platform data** into unified adoption measures
4. **Enabling ecosystem analysis** of distribution strategies and reach

This architecture recognizes that modern ML/data science projects are inherently multi-platform, requiring holistic tracking to accurately assess project impact and quality.

**Sources:** [projects.yaml:1-330](), [history/2025-08-07_projects.csv:1-110]()

---

