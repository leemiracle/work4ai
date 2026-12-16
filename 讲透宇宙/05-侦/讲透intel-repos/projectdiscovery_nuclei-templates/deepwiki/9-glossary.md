<!-- source: DeepWiki mcp.deepwiki.com · repo projectdiscovery/nuclei-templates · page 9 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/README.tmpl](.github/scripts/README.tmpl)
- [.github/scripts/README_CN.tmpl](.github/scripts/README_CN.tmpl)
- [.github/scripts/README_JA.tmpl](.github/scripts/README_JA.tmpl)
- [.github/scripts/README_KR.tmpl](.github/scripts/README_KR.tmpl)
- [.github/scripts/count-kev-stats.py](.github/scripts/count-kev-stats.py)
- [.github/scripts/update-readme.py](.github/scripts/update-readme.py)
- [.new-additions](.new-additions)
- [PULL_REQUEST_TEMPLATE.md](PULL_REQUEST_TEMPLATE.md)
- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [README_JA.md](README_JA.md)
- [README_KR.md](README_KR.md)
- [TEMPLATES-STATS.json](TEMPLATES-STATS.json)
- [TEMPLATES-STATS.md](TEMPLATES-STATS.md)
- [TOP-10.md](TOP-10.md)
- [cves.json](cves.json)
- [cves.json-checksum.txt](cves.json-checksum.txt)
- [file/logs/aspnet-framework-exceptions.yaml](file/logs/aspnet-framework-exceptions.yaml)
- [file/logs/nodejs-framework-exceptions.yaml](file/logs/nodejs-framework-exceptions.yaml)
- [helpers/wordlists/wordpress-plugins.txt](helpers/wordlists/wordpress-plugins.txt)
- [helpers/wordlists/wordpress-themes.txt](helpers/wordlists/wordpress-themes.txt)
- [http/credential-stuffing/README.md](http/credential-stuffing/README.md)
- [http/cves/2020/CVE-2020-13700.yaml](http/cves/2020/CVE-2020-13700.yaml)
- [http/cves/2023/CVE-2023-38992.yaml](http/cves/2023/CVE-2023-38992.yaml)
- [http/cves/2024/CVE-2024-23167.yaml](http/cves/2024/CVE-2024-23167.yaml)
- [http/cves/2024/CVE-2024-41667.yaml](http/cves/2024/CVE-2024-41667.yaml)
- [http/technologies/wordpress/plugins/advanced-custom-fields.yaml](http/technologies/wordpress/plugins/advanced-custom-fields.yaml)
- [http/technologies/wordpress/plugins/burst-statistics.yaml](http/technologies/wordpress/plugins/burst-statistics.yaml)
- [http/vulnerabilities/other/fumengyun-sqli.yaml](http/vulnerabilities/other/fumengyun-sqli.yaml)
- [http/vulnerabilities/yonyou/yonyou-nc-lfi.yaml](http/vulnerabilities/yonyou/yonyou-nc-lfi.yaml)
- [javascript/enumeration/minecraft-enum.yaml](javascript/enumeration/minecraft-enum.yaml)
- [network/detection/esmtp-detect.yaml](network/detection/esmtp-detect.yaml)
- [network/detection/exim-detect.yaml](network/detection/exim-detect.yaml)
- [network/detection/imap-detect.yaml](network/detection/imap-detect.yaml)
- [network/detection/totemomail-smtp-detect.yaml](network/detection/totemomail-smtp-detect.yaml)
- [network/detection/unauth-java-message-broker-detect.yaml](network/detection/unauth-java-message-broker-detect.yaml)
- [templates-checksum.txt](templates-checksum.txt)

</details>



This glossary defines the technical terms, YAML fields, and domain-specific jargon used within the `nuclei-templates` repository. It serves as a reference for onboarding engineers to understand the structure of templates and the logic behind the scanning engine.

## 1. Core Template Concepts

Templates are YAML files that define how the Nuclei engine interacts with a target. Each template is identified by a unique `id` and contains an `info` block for metadata.

### Template YAML Structure
*   **id**: A unique, kebab-case identifier for the template [http/vulnerabilities/yonyou/yonyou-nc-lfi.yaml:1-1]().
*   **info**: A mandatory block containing descriptive metadata [http/vulnerabilities/yonyou/yonyou-nc-lfi.yaml:3-20]().
    *   **name**: Human-readable title of the check.
    *   **author**: GitHub username(s) of the contributors.
    *   **severity**: The impact level (critical, high, medium, low, info) [TEMPLATES-STATS.md:3-8]().
    *   **classification**: Contains `cve-id`, `cwe-id`, and `cvss-score` [cves.json:1-5]().
    *   **tags**: Comma-separated strings used for filtering scans (e.g., `cve`, `rce`, `wordpress`) [TEMPLATES-STATS.json:1-1]().

### Protocol Types
Nuclei supports multiple protocol engines, each defined by a top-level key in the YAML:
*   **http**: For web-based requests (GET, POST, etc.) [http/vulnerabilities/yonyou/yonyou-nc-lfi.yaml:22-22]().
*   **network**: For TCP/UDP raw socket interactions [network/detection/unauth-java-message-broker-detect.yaml:14-14]().
*   **file**: For static analysis of local files or logs [file/logs/nodejs-framework-exceptions.yaml:13-13]().
*   **javascript**: For complex logic executed via a JS runtime [javascript/cves/2026/CVE-2026-0257.yaml:78-78]().
*   **cloud**: For auditing cloud infrastructure (AWS, Azure, GCP) [cloud/aws/acm/acm-cert-expired.yaml:15-15]().

**Sources:** [http/vulnerabilities/yonyou/yonyou-nc-lfi.yaml:1-38](), [TEMPLATES-STATS.md:1-15](), [network/detection/unauth-java-message-broker-detect.yaml:1-33]()

---

## 2. Matchers and Extractors

These are the primary mechanisms for determining if a vulnerability exists or for pulling data from a response.

### Matcher Types
Matchers evaluate the output of a request against specific criteria.
*   **word**: Matches specific strings in the response [network/detection/unauth-java-message-broker-detect.yaml:23-28]().
*   **regex**: Matches patterns using regular expressions [file/logs/nodejs-framework-exceptions.yaml:18-32]().
*   **dsl**: Domain Specific Language for complex logic (e.g., `status_code == 200 && contains(body, "admin")`) [http/vulnerabilities/yonyou/yonyou-nc-lfi.yaml:32-37]().
*   **status**: Matches specific HTTP response codes.

### Extractor Types
Extractors capture and display specific parts of the response in the terminal output.
*   **regex**: Captures groups from a response [network/detection/unauth-java-message-broker-detect.yaml:30-32]().
*   **json**: Extracts values from JSON responses.
*   **xpath**: Extracts data from XML/HTML documents.

### Logic Entities: Request to Matcher Flow
The following diagram illustrates how a template request results in a match or extraction.

**Data Flow: Response Processing**
```mermaid
graph TD
    subgraph "Nuclei Engine"
        A["Protocol Engine (HTTP/Network/File)"] --> B["Response Object"]
        B --> C["Matcher Execution"]
        B --> D["Extractor Execution"]
        
        subgraph "Matchers"
            C1["Word Matcher"]
            C2["Regex Matcher"]
            C3["DSL Matcher"]
        end
        
        subgraph "Extractors"
            D1["Regex Extractor"]
            D2["JSON Extractor"]
        end
        
        C --> C1
        C --> C2
        C --> C3
        
        D --> D1
        D --> D2
        
        C1 & C2 & C3 --> E{"Condition Met?"}
        E -- "Yes" --> F["Vulnerability Found Alert"]
        D1 & D2 --> G["Output Metadata"]
    end
```
**Sources:** [http/vulnerabilities/yonyou/yonyou-nc-lfi.yaml:31-37](), [network/detection/unauth-java-message-broker-detect.yaml:22-32](), [file/logs/nodejs-framework-exceptions.yaml:17-32]()

---

## 3. Specialized Terms & Jargon

*   **KEV (Known Exploited Vulnerabilities)**: Templates targeting vulnerabilities identified by CISA or VulnCheck as being actively exploited in the wild [README.md:41-51]().
*   **OAST (Out-of-Band Application Security Testing)**: Templates that require an external interaction server (like Interactsh) to detect vulnerabilities like Blind SSRF or RCE [TEMPLATES-STATS.json:1-1]().
*   **Workflow**: A YAML file that orchestrates the execution of multiple templates in a specific order (e.g., detect technology -> run specific CVEs) [workflows/phpldapadmin-workflow.yaml:79-79]().
*   **Fingerprint**: A template designed to identify a specific technology (CMS, Framework, OS) rather than a vulnerability [http/technologies/wordpress/plugins/advanced-custom-fields.yaml]().
*   **Digest**: A cryptographic signature appended to templates to ensure integrity and prevent unauthorized modifications [file/logs/nodejs-framework-exceptions.yaml:33-33]().
*   **Exposed Panel**: A category of templates detecting administrative login interfaces that should not be public [http/exposed-panels/baserow-login-panel.yaml:59-59]().

---

## 4. System Mapping: YAML to Code Entities

This diagram maps YAML field names to the conceptual logic they trigger within the repository's ecosystem.

**Mapping: Template Definition to Engine Action**
```mermaid
graph LR
    subgraph "YAML Field (Natural Language)"
        ID["id: 'cve-2024-xxxx'"]
        TAGS["tags: 'rce, cve'"]
        RAW["http: - raw: [...]"]
        MATCH["matchers: - type: dsl"]
        INFO["info: severity: high"]
    end

    subgraph "Code Entity Space (Nuclei Implementation)"
        ID_EXEC["Template ID Indexer"]
        TAG_FILTER["Tag-Based Selection Engine"]
        HTTP_CLIENT["Raw HTTP Request Builder"]
        DSL_EVAL["DSL Expression Evaluator"]
        ALERT_GEN["Severity-Weighted Reporter"]
    end

    ID --> ID_EXEC
    TAGS --> TAG_FILTER
    RAW --> HTTP_CLIENT
    MATCH --> DSL_EVAL
    INFO --> ALERT_GEN
```
**Sources:** [http/vulnerabilities/yonyou/yonyou-nc-lfi.yaml:1-38](), [TEMPLATES-STATS.json:1-1](), [cves.json:1-10]()

---

## 5. Metadata and Statistics Files

*   **TEMPLATES-STATS.json/md**: Automatically generated files providing a breakdown of templates by tag, author, directory, and severity [TEMPLATES-STATS.md:1-20]().
*   **cves.json**: A compiled database of all CVE-related templates, used for external integrations and tracking coverage [cves.json:1-10]().
*   **templates-checksum.txt**: A list of SHA-1 hashes for every file in the repository to maintain the integrity of the template library [templates-checksum.txt:1-10]().

**Sources:** [TEMPLATES-STATS.json:1-1](), [cves.json:1-20](), [templates-checksum.txt:1-15]()