<!-- source: DeepWiki mcp.deepwiki.com · repo projectdiscovery/nuclei-templates · page 4 Technology Detection System · fetched 2026-11-19 -->

# Technology Detection System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [http/cves/2022/CVE-2022-28033.yaml](http/cves/2022/CVE-2022-28033.yaml)
- [http/cves/2022/CVE-2022-31260.yaml](http/cves/2022/CVE-2022-31260.yaml)
- [http/cves/2023/CVE-2023-49494.yaml](http/cves/2023/CVE-2023-49494.yaml)
- [http/cves/2024/CVE-2024-1380.yaml](http/cves/2024/CVE-2024-1380.yaml)
- [http/cves/2024/CVE-2024-6420.yaml](http/cves/2024/CVE-2024-6420.yaml)
- [http/cves/2024/CVE-2024-8963.yaml](http/cves/2024/CVE-2024-8963.yaml)
- [http/exposed-panels/actifio-panel.yaml](http/exposed-panels/actifio-panel.yaml)
- [http/exposed-panels/adapt-panel.yaml](http/exposed-panels/adapt-panel.yaml)
- [http/exposed-panels/aethra-panel.yaml](http/exposed-panels/aethra-panel.yaml)
- [http/exposed-panels/cyberpanel-panel.yaml](http/exposed-panels/cyberpanel-panel.yaml)
- [http/exposed-panels/deepmail-panel.yaml](http/exposed-panels/deepmail-panel.yaml)
- [http/exposed-panels/gitea-login.yaml](http/exposed-panels/gitea-login.yaml)
- [http/exposed-panels/hyperplanning-panel.yaml](http/exposed-panels/hyperplanning-panel.yaml)
- [http/exposed-panels/pronote-panel.yaml](http/exposed-panels/pronote-panel.yaml)
- [http/exposed-panels/quest-panel.yaml](http/exposed-panels/quest-panel.yaml)
- [http/exposed-panels/skeepers-panel.yaml](http/exposed-panels/skeepers-panel.yaml)
- [http/iot/ip-webcam.yaml](http/iot/ip-webcam.yaml)
- [http/miscellaneous/azure-blob-core-detect.yaml](http/miscellaneous/azure-blob-core-detect.yaml)
- [http/misconfiguration/atlantis-dashboard.yaml](http/misconfiguration/atlantis-dashboard.yaml)
- [http/misconfiguration/gitea-public-signup.yaml](http/misconfiguration/gitea-public-signup.yaml)
- [http/misconfiguration/https-to-http-redirect.yaml](http/misconfiguration/https-to-http-redirect.yaml)
- [http/technologies/appdynamics-rum-detect.yaml](http/technologies/appdynamics-rum-detect.yaml)
- [http/technologies/bigip-config-utility-detect.yaml](http/technologies/bigip-config-utility-detect.yaml)
- [http/technologies/favicon-detect.yaml](http/technologies/favicon-detect.yaml)
- [http/technologies/fingerprinthub-web-fingerprints.yaml](http/technologies/fingerprinthub-web-fingerprints.yaml)
- [http/technologies/gitea-detect.yaml](http/technologies/gitea-detect.yaml)
- [http/technologies/hubble-detect.yaml](http/technologies/hubble-detect.yaml)
- [http/technologies/tech-detect.yaml](http/technologies/tech-detect.yaml)

</details>



## Purpose and Scope

The Technology Detection System is a multi-method fingerprinting framework designed to identify web technologies, frameworks, and services running on target systems **before** vulnerability testing. This detection phase enables the security scanner to tailor assessments by selecting the most relevant vulnerability templates based on the discovered technology stack.

The system uses three primary detection approaches:
1. **Favicon hash matching**, leveraging the MurmurHash3 (mmh3) algorithm and base64 encoding, covering over 1,000 technology signatures.
2. **Body content and header pattern matching**, using regex and word matching techniques, integrating Wappalyzer and FingerprintHub databases with 3,000+ technology signatures.
3. **WordPress plugin version detection**, which enumerates installed plugins and parses their readme files to monitor over 84 plugins with automated daily updates.

Detection outputs are normalized as technology tags (e.g., `tech:spring-boot`, `tech:wordpress`) that orchestrate downstream workflows and vulnerability template executions. For deeper insight into vulnerability integration, see [Vulnerability Database System](#3). Workflow stitching of detection and exploitation is elaborated in [Security Workflows](#5).

---

## System Architecture

### Detection Pipeline Overview

The system operates a parallel detection phase prior to scanning, independently running multiple detection templates that identify technologies and assign tags consumed by subsequent vulnerability tests and workflows.

```mermaid
graph TB
    Target["Target URL<br/>{{BaseURL}}"]
    
    subgraph Detection["Technology Detection Phase"]
        FavIcon["Favicon Detection<br/>favicon-detect.yaml<br/>1000+ hash signatures"]
        TechDetect["Pattern Matching<br/>tech-detect.yaml<br/>Wappalyzer-based"]
        FingerHub["FingerprintHub<br/>fingerprinthub-web-fingerprints.yaml<br/>3000+ signatures"]
        WPDetect["WordPress Plugin Detection<br/>wordpress-detect.yaml<br/>Automated updates"]
    end
    
    subgraph Results["Detection Results"]
        Tags["Technology Tags<br/>tech:jira<br/>tech:spring-boot<br/>tech:wordpress"]
    end
    
    subgraph Workflows["Workflow Execution"]
        WF["Security Workflows<br/>jira-workflow.yaml<br/>spring-boot-workflow.yaml"]
        VulnTemplates["Vulnerability Templates<br/>CVE, misconfig, plugin exploits"]
    end
    
    Target --> FavIcon
    Target --> TechDetect
    Target --> FingerHub
    Target --> WPDetect
    
    FavIcon --> Tags
    TechDetect --> Tags
    FingerHub --> Tags
    WPDetect --> Tags
    
    Tags --> WF
    Tags --> VulnTemplates
    
    WF --> VulnTemplates
```

**Characteristics:**
- Each detection template runs independently and concurrently.
- Results aggregate into a unified tag set used for filtering vulnerability templates.
- Workflows leverage tags to orchestrate sequential scans and exploits.

**Sources:** [http/technologies/favicon-detect.yaml:1-1500](), [http/technologies/tech-detect.yaml:1-1000](), [http/technologies/fingerprinthub-web-fingerprints.yaml:1-700](), [workflows/weblogic-workflow.yaml:1-11]()

---

## Detection Method 1: Favicon Hash Matching

### MurmurHash3 (mmh3) Algorithm & base64_py Encoding

This method identifies technologies by hashing favicon files, exploiting the uniqueness of favicon images for fingerprinting. The process:

1. Request `/favicon.ico` (also `/images/favicon.ico` as fallback).
2. Base64 encode the response body using Python base64 encoding (`base64_py`).
3. Compute a MurmurHash3 (mmh3) 32-bit hash on the base64 string.
4. Match the hash against a precompiled hash-to-technology signature database.

**Example Matcher Extract:**

```yaml
matchers:
  - type: dsl
    name: "spring-boot"
    dsl:
      - "status_code==200 && (\"116323821\" == mmh3(base64_py(body)))"
```

### Detection Sample Patterns by Category

| Category              | Example Technologies               | Sample Hashes           | Location in Code                    |
|-----------------------|----------------------------------|------------------------|-----------------------------------|
| Application Servers   | Spring Boot, Apache Tomcat, WebLogic  | 116323821, -297069493, -266008933 | [favicon-detect.yaml:68-70]()       |
| Collaboration Tools    | Atlassian Jira, Slack, Confluence  | 855273746, 99395752, -305179312 | [favicon-detect.yaml:104-116]()     |
| Cloud Platforms        | OpenStack, Proxmox               | 786533217, 213144638    | [favicon-detect.yaml:33-35]()       |
| Network Devices        | Ubiquiti AirOS, Cisco Meraki    | -697231354, 163842882   | [favicon-detect.yaml:289-291]()     |
| Control Panels         | Plesk, cPanel, Webmin           | -134375033, 1993518473, 1453890729| [favicon-detect.yaml:324-326]()    |

### Request Behavior

- Two paths attempted: `/favicon.ico` and `/images/favicon.ico`.
- Host redirects are followed up to 2 times (`host-redirects: true`, `max-redirects: 2`).
- The first hash match stops further probing (`stop-at-first-match: true`).

```yaml
http:
  - method: GET
    path:
      - "{{BaseURL}}/favicon.ico"
      - "{{BaseURL}}/images/favicon.ico"
    stop-at-first-match: true
    host-redirects: true
    max-redirects: 2
```

```mermaid
graph LR
    Request["HTTP GET /favicon.ico"]
    Response["Favicon binary (PNG/ICO)"]
    Encode["base64_py encode (Python base64)"]
    Hash["MurmurHash3 (mmh3) hash"]
    Match["Match known hash => Technology"]
    
    Request --> Response
    Response --> Encode
    Encode --> Hash
    Hash --> Match
```

**Sources:** [http/technologies/favicon-detect.yaml:1-1500]()

---

## Detection Method 2: Pattern Matching and Fingerprinting

### Wappalyzer-Based Detection (`tech-detect.yaml`)

Implements regex and word matchers based on Wappalyzer's technology signatures. It analyzes HTML body content and HTTP headers for unique markers like script tags, meta attributes, footer notes, and JavaScript variables.

**Detection Categories:**
- CMS: WordPress, Jira, XenForo, Vanilla Forums
- JavaScript Frameworks: Angular, React, Vue.js, Next.js
- Servers: Apache, Nginx, IIS
- Libraries: jQuery, Bootstrap, Highcharts

```mermaid
graph TB
    Request_["HTTP GET {{BaseURL}}"]
    Regex["Regex Matchers<br/>Meta tags, script, HTML comments"]
    Word["Word Matchers<br/>Powered by strings, copyrights"]
    Technologies["Detected Technologies"]
    
    Request_ --> Regex
    Request_ --> Word
    Regex --> Technologies
    Word --> Technologies
```

**Example Regex Pattern (Angular detection):**
```yaml
- type: regex
  name: angular
  regex:
    - <[^>]+ ng-version="([\d.]+)"
  condition: or
  part: body
```

**Example Word Matcher (Jira detection):**
```yaml
- type: word
  name: atlassian-jira
  words:
    - "Project Management Software"
    - "atlassian.com/software/jira"
  condition: and
  part: body
```

### FingerprintHub Extended Detection (`fingerprinthub-web-fingerprints.yaml`)

Augments technology coverage with over 3000 signatures, focusing on Asian and Chinese enterprise technologies by matching specific text strings and conditions in response bodies and headers.

**Example AND condition matcher for 360 Enterprise Security:**
```yaml
- type: word
  condition: and
  name: 360-enterprise-security
  words:
    - 360entinst
    - 关于全网部署360私有云的通知
```

This reduces false positives by requiring multiple independent indicators.

```mermaid
graph TB
    ResponseBody["HTTP Response Body"]
    Header["HTTP Response Headers"]
    WappalyzerMatchers["Wappalyzer regex/word matchers"]
    FingerprintHubMatchers["FingerprintHub word matchers"]
    TechTags["Aggregated Technology Tags"]
    
    ResponseBody --> WappalyzerMatchers
    Header --> WappalyzerMatchers
    ResponseBody --> FingerprintHubMatchers
    Header --> FingerprintHubMatchers
    
    WappalyzerMatchers --> TechTags
    FingerprintHubMatchers --> TechTags
```

**Sources:** [http/technologies/tech-detect.yaml:1-1000](), [http/technologies/fingerprinthub-web-fingerprints.yaml:1-700]()

---

## Detection Method 3: WordPress Plugin Enumeration

### Overview and Version Tracking

WordPress plugin detection templates enumerate plugins by requesting plugin paths (usually `/wp-content/plugins/<plugin-name>/readme.txt`) and parsing plugin-specific content for presence and version.

- Over 84 popular plugins are tracked.
- A daily scraper GitHub Action queries the WordPress.org plugin repository for version updates.
- Detected versions enable precision vulnerability matching in CVE templates.

**Readme.txt Version Extraction Example:**

```
=== Plugin Name ===
Contributors: author
Tags: ...
Requires at least: 5.0
Tested up to: 6.4
Stable tag: 1.2.3
```

Detection templates parse the `Stable tag:` field to identify installed versions.

### Data Flow Diagram

```mermaid
graph LR
    Scraper["wordpress-plugins-update GitHub Action<br/>Runs daily"]
    WPAPI["WordPress.org Plugin Directory API"]
    VersionFiles["helpers/wordpress/plugin-versions.txt"]
    WPDetection["wordpress-detect.yaml<br/>Plugin presence/version detection"]
    PluginVuln["Vulnerability Templates<br/>Plugin-specific exploits"]
    
    Scraper --> WPAPI
    WPAPI --> VersionFiles
    VersionFiles --> WPDetection
    VersionFiles --> PluginVuln
```

**Sources:** [http/cves/2024/CVE-2024-1380.yaml:1-45](), [http/cves/2024/CVE-2024-6420.yaml:1-62]()

---

## Integration with Vulnerability Scanning

### Tag-Based Template Execution Filtering

Technology detection produces tags that act as gatekeepers for exhaustion of vulnerability and workflow templates. This prevents extraneous scanning against unrelated targets.

**Tag Propagation Workflow:**

```mermaid
graph TB
    subgraph DetectionPhase["Detection Phase"]
        FavIcon["favicon-detect.yaml<br/>Detects Spring Boot"]
        TechDetect["tech-detect.yaml<br/>Detects Jira"]
    end
    
    subgraph Tags["Aggregated Tags"]
        Tags["tags:<br/>tech,spring-boot,<br/>jira,atlassian"]
    end
    
    subgraph TemplateSelection["Template Selection"]
        Filter["Nuclei Engine: Tag Filter"]
        SpringCVEs["Spring Boot CVE Templates<br/>tags: cve,spring-boot"]
        JiraWorkflow["Jira Workflow<br/>tags: jira,workflow"]
        Misconfigs["Misconfiguration Templates<br/>tags: misconfig"]
    end
    
    subgraph ExecutionResults["Execution Results"]
        CVEReport["CVE-2024-XXXX<br/>Spring Boot RCE"]
        JiraReport["Jira Panel Default Creds"]
    end
    
    FavIcon --> Tags
    TechDetect --> Tags
    
    Tags --> Filter
    Filter --> SpringCVEs
    Filter --> JiraWorkflow
    Filter --> Misconfigs
    
    SpringCVEs --> CVEReport
    JiraWorkflow --> JiraReport
```

**Example:** WebLogic security workflow triggers only after `tech:weblogic` detection succeeds:

```yaml
workflows:
  - template: http/technologies/weblogic-detect.yaml
    subtemplates:
      - tags: weblogic
```

**Sources:** [workflows/weblogic-workflow.yaml:1-11]()

---

## Detection Template Metadata Standards

Detection templates standardize metadata fields for consistency and external system integration.

```yaml
info:
  name: "Technology Name - Detect"
  author: "contributor1,contributor2"
  severity: info
  description: |
    Brief explanation of the detection
  reference:
    - https://official-doc-url
    - https://github.com/projectdiscovery
  metadata:
    verified: true
    max-request: 1
    shodan-query: 'http.title:"Technology Name"'
    fofa-query: 'title="Technology Name"'
  tags: tech,technology-name,detect
```

| Field         | Purpose                                  | Example                       |
|---------------|------------------------------------------|-------------------------------|
| `severity`    | Must be `info` to signify detection only | `info`                        |
| `verified`    | Indicates testing/validation status       | `true`                       |
| `max-request` | Rate limiting for detection template      | `1` or `2`                   |
| `shodan-query`| Shodan dork for quick reconnaissance      | `http.title:"Gitea"`         |
| `tags`        | Technology and detection category tags    | `tech,gitea,detect`          |

**Shodan and FOFA queries** embedded in metadata assist in external discovery and validation.

**Sources:** [http/technologies/gitea-detect.yaml:1-15](), [http/iot/ip-webcam.yaml:12](), [http/technologies/nperf-server-detect.yaml:14]() 

---

## Detection Output and Extractors

### Metadata Extraction

Extractors within detection templates capture detailed info such as version numbers or configuration from responses:

```yaml
extractors:
  - type: regex
    part: body
    group: 1
    regex:
      - "Powered by Gitea Version: ([\\d.]+)"
      - 'theme-gitea-auto.css\\?v=([0-9a-z+-.~]+)'
```

Other extractor types include:

| Type   | Use Case                        |
|--------|--------------------------------|
| `regex`| Matching HTML or text patterns  |
| `kval` | Extracting HTTP header values   |
| `json` | Parsing JSON response fields    |

Example extracting a version from HTTP headers:

```yaml
extractors:
  - type: regex
    part: header
    group: 1
    regex:
      - '(?i)Server:\s+HYPERPLANNING\s+([0-9.\s\-]+)'
```

**Sources:** [http/technologies/gitea-detect.yaml:36-43](), [http/exposed-panels/hyperplanning-panel.yaml:32-35]()

---

## Detection Performance Optimization

- Templates use **stop-at-first-match** to halt redundant requests when a match is found.
- **Redirects are followed**, but capped at 2 to avoid loops.
- Matchers are optimized with logical operators (`or`, `and`) to balance speed and accuracy.
  
Example:

```yaml
stop-at-first-match: true
host-redirects: true
max-redirects: 2
matchers-condition: or
```

| Template                             | Max Requests | Paths Checked | Redirect Support |
|------------------------------------|--------------|---------------|------------------|
| favicon-detect.yaml                 | 2            | 2             | Yes              |
| tech-detect.yaml                   | 1            | 1             | Yes              |
| fingerprinthub-web-fingerprints.yaml | 1            | 1             | Yes              |
| gitea-detect.yaml                  | 1            | 1             | No               |

**Sources:** [http/technologies/favicon-detect.yaml:14-25](), [http/technologies/tech-detect.yaml:7-17](), [http/technologies/fingerprinthub-web-fingerprints.yaml:12-22]()

---

## Detection System Extension Points

### Adding New Favicon Hashes

Steps to add new favicon-based detection:

1. Obtain the favicon binary.
2. Generate a base64-encoded string using Python's `base64.encodebytes`.
3. Compute mmh3 32-bit hash on the base64 string.
4. Add the hash as a matcher in `favicon-detect.yaml`:

```yaml
- type: dsl
  name: "new-tech"
  dsl:
    - 'status_code==200 && ("HASH_VALUE" == mmh3(base64_py(body)))'
```

### Adding New Pattern Matchers

To add a new regex or word-based technology signature:

1. Identify unique strings, HTML comments, or meta tags in target responses.
2. Insert matchers in either `tech-detect.yaml` or `fingerprinthub-web-fingerprints.yaml` like so:

```yaml
- type: regex
  name: "new-tech"
  regex:
    - 'UniquePatternWithVersion ([\\d.]+)'
  condition: or
  part: body
```

### Adding WordPress Plugin Detection

1. Identify the plugin slug from WordPress.org.
2. Create detection templates requesting:

```yaml
path:
  - "{{BaseURL}}/wp-content/plugins/plugin-slug/readme.txt"
matchers:
  - type: word
    words:
      - "=== Plugin Name ==="
      - "Stable tag:"
    condition: and
```
3. Update the daily scraper for version tracking.

**Sources:** [http/technologies/favicon-detect.yaml:26-35](), [http/technologies/tech-detect.yaml:20-35](), [http/cves/2024/CVE-2024-1380.yaml:24-27]()

---

## Detection Accuracy and False Positives

### Strategies to Reduce False Positives

- **Multi-condition matching**: Require all indicators to match simultaneously (`condition: and`).
- **Status code checks**: Confirm HTTP 200 responses before trusting content.
- **Negative matching**: Exclude content with disqualifying strings.
- **Part-specific matching**: Restrict matchers to headers or bodies to reduce noise.

Example:

```yaml
- type: word
  condition: and
  name: "360-enterprise-security"
  words:
    - 360entinst
    - 关于全网部署360私有云的通知
```

### Confidence Levels by Matcher Type

| Matcher Type        | Confidence | Rationale                                 |
|---------------------|------------|-------------------------------------------|
| Favicon hash (mmh3) | Very High  | Unique hash with minimal collision risk  |
| Multi-AND patterns  | High       | Multiple independent confirmations       |
| Single regex        | Medium     | May have false matches                    |
| Generic word match  | Low        | Common words could appear in unrelated content |

**Sources:** [http/technologies/fingerprinthub-web-fingerprints.yaml:80-85](), [http/misconfiguration/gitea-public-signup.yaml:28-43]()

---

## Summary

The Technology Detection System orchestrates a multi-layered approach to discovering and fingerprinting web technologies, significantly enhancing the precision and relevance of subsequent vulnerability scanning:

- **Favicon Detection:** Utilizes mmh3 hashing on base64-encoded favicons to uniquely identify 1000+ technologies.
- **Pattern Matching:** Employs regex and word matchers from Wappalyzer and FingerprintHub datasets, scanning 3000+ technology signatures.
- **WordPress Plugin Enumeration:** Tracks 84+ plugins with automated daily version scraping for precise vulnerability correlation.

Detection results emit technology tags that enable targeted workflow orchestration and vulnerability template execution, optimizing scan coverage and minimizing false positives.

Efficiency is enforced through request capping, redirect handling, and matcher conditional logic. Detection templates strictly use `severity: info` to separate technology identification from vulnerability reporting.

This structured, extensible system supports rapid expansion and integrates tightly with the vulnerability and workflow subsystems, forming a foundational component of nuclei-templates' scanning architecture.

**Sources:**  
[http/technologies/favicon-detect.yaml:1-1500](),  
[http/technologies/tech-detect.yaml:1-1000](),  
[http/technologies/fingerprinthub-web-fingerprints.yaml:1-700](),  
[workflows/weblogic-workflow.yaml:1-11]()

---

