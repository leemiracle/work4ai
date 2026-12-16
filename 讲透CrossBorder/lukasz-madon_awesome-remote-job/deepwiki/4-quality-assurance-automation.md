<!-- source: DeepWiki mcp.deepwiki.com · repo lukasz-madon/awesome-remote-job · page 4 Quality Assurance & Automation · fetched 2026-11-17 -->

# Quality Assurance & Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/check.yml](.github/workflows/check.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



## Purpose and Scope

This document covers the automated systems that maintain quality and integrity across the 500+ external links in the Awesome Remote Job repository. The quality assurance infrastructure consists of continuous integration workflows, automated link validation, and dead link management policies that ensure the curated list remains reliable and up-to-date.

For information about manual contribution guidelines and review processes, see [Submission Guidelines](#3.1). For details on the broader community maintenance approach, see [Maintenance & Operations](#5).

## System Architecture

The quality assurance system operates through a multi-layered approach combining automated validation with policy-driven maintenance:

### QA System Overview

```mermaid
graph TB
    subgraph "GitHub_Actions_Ecosystem"
        GHA["GitHub Actions Platform"]
        WF["check.yml Workflow"]
        RUBY["Ruby 2.6 Runtime"]
    end
    
    subgraph "Validation_Pipeline"
        AB["awesome_bot Tool"]
        README["README.md Links"]
        RESULTS["Validation Results"]
    end
    
    subgraph "Policy_Framework"
        DLP["Dead Link Policy"]
        CONTRIB["CONTRIBUTING.md Guidelines"]
        REMOVAL["Automated Removal"]
    end
    
    subgraph "Triggers"
        PUSH["Push Events"]
        PR["Pull Request Events"]
        BRANCHES["All Branches"]
    end
    
    PUSH --> WF
    PR --> WF
    BRANCHES --> WF
    
    WF --> RUBY
    RUBY --> AB
    AB --> README
    README --> RESULTS
    
    RESULTS --> DLP
    DLP --> CONTRIB
    CONTRIB --> REMOVAL
    
    style WF fill:#e1f5fe
    style AB fill:#f3e5f5
    style DLP fill:#fff3e0
```

Sources: [.github/workflows/check.yml:1-24](), [CONTRIBUTING.md:28-31]()

## GitHub Actions Workflow Implementation

The automated quality assurance system runs through a GitHub Actions workflow defined in `check.yml`:

### Workflow Configuration

```mermaid
sequenceDiagram
    participant DEV as "Developer"
    participant GH as "GitHub"
    participant WF as "check.yml"
    participant RUBY as "Ruby 2.6"
    participant AB as "awesome_bot"
    participant README as "README.md"
    
    DEV->>GH: "Push to any branch"
    DEV->>GH: "Create pull request"
    GH->>WF: "Trigger workflow"
    WF->>RUBY: "Set up Ruby 2.6 environment"
    RUBY->>AB: "gem install awesome_bot"
    AB->>README: "Scan all links"
    README->>AB: "Return link status"
    AB->>WF: "Report results"
    WF->>GH: "Pass/Fail status"
    GH->>DEV: "Build status notification"
```

Sources: [.github/workflows/check.yml:4-7](), [.github/workflows/check.yml:14-24]()

The workflow triggers on both push events and pull requests across all branches, ensuring comprehensive coverage of changes.

### Runtime Environment

| Component | Configuration | Source |
|-----------|---------------|--------|
| Operating System | `ubuntu-latest` | [.github/workflows/check.yml:12]() |
| Ruby Version | `2.6` | [.github/workflows/check.yml:19]() |
| Validation Tool | `awesome_bot` | [.github/workflows/check.yml:22]() |
| Target File | `README.md` | [.github/workflows/check.yml:23]() |

## awesome_bot Integration

The `awesome_bot` tool serves as the core validation engine with specific configuration for the remote work ecosystem:

### Command Line Configuration

```bash
awesome_bot README.md --allow-ssl -a 301,302,307,308,429,502,403 -w xbmc/xbmc,swiftui/fruta,shift.infinite.red,skipthedrive.com
```

### Configuration Parameters

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `--allow-ssl` | enabled | Permits HTTPS links validation |
| `-a 301,302,307,308,429,502,403` | HTTP status codes | Treats specified codes as acceptable |
| `-w` | whitelist entries | Excludes known problematic domains |

Sources: [.github/workflows/check.yml:23]()

### Status Code Tolerance

The system accepts multiple HTTP status codes as valid responses:

```mermaid
graph LR
    subgraph "Accepted_Status_Codes"
        S301["301 - Moved Permanently"]
        S302["302 - Found"]
        S307["307 - Temporary Redirect"]
        S308["308 - Permanent Redirect"]
        S429["429 - Too Many Requests"]
        S502["502 - Bad Gateway"]
        S403["403 - Forbidden"]
    end
    
    subgraph "Whitelisted_Domains"
        W1["xbmc/xbmc"]
        W2["swiftui/fruta"]
        W3["shift.infinite.red"]
        W4["skipthedrive.com"]
    end
    
    subgraph "Validation_Result"
        PASS["Link Validation Passes"]
    end
    
    S301 --> PASS
    S302 --> PASS
    S307 --> PASS
    S308 --> PASS
    S429 --> PASS
    S502 --> PASS
    S403 --> PASS
    
    W1 --> PASS
    W2 --> PASS
    W3 --> PASS
    W4 --> PASS
```

Sources: [.github/workflows/check.yml:23]()

## Dead Link Management Policy

The repository implements a proactive dead link management system as defined in the contribution guidelines:

### Policy Framework

The dead link policy operates on three core principles:

1. **Automated Detection**: All links are validated using `awesome_bot`
2. **Automatic Removal**: Dead links are removed to maintain list quality
3. **Re-addition Welcome**: Contributors can submit PRs to restore valid links

### Policy Implementation

```mermaid
flowchart TD
    subgraph "Detection_Phase"
        AB_SCAN["awesome_bot scans README.md"]
        DEAD_FOUND["Dead links identified"]
    end
    
    subgraph "Removal_Phase"
        MAINT_REVIEW["Maintainer review"]
        REMOVE_LINK["Remove dead links"]
        UPDATE_README["Update README.md"]
    end
    
    subgraph "Recovery_Phase"
        CONTRIB_PR["Contributor submits PR"]
        LINK_RESTORED["Link restored if valid"]
        NEW_VALIDATION["New validation cycle"]
    end
    
    AB_SCAN --> DEAD_FOUND
    DEAD_FOUND --> MAINT_REVIEW
    MAINT_REVIEW --> REMOVE_LINK
    REMOVE_LINK --> UPDATE_README
    
    UPDATE_README --> CONTRIB_PR
    CONTRIB_PR --> LINK_RESTORED
    LINK_RESTORED --> NEW_VALIDATION
    NEW_VALIDATION --> AB_SCAN
```

Sources: [CONTRIBUTING.md:28-31]()

## Quality Gates and Validation

The system implements multiple validation layers to ensure link quality:

### Validation Criteria

| Validation Type | Implementation | Failure Action |
|-----------------|----------------|----------------|
| Link Accessibility | `awesome_bot` HTTP checks | Mark as dead |
| SSL Certificate | `--allow-ssl` flag | Accept HTTPS |
| Status Code Tolerance | `-a` parameter | Accept redirects |
| Domain Whitelisting | `-w` parameter | Skip problematic domains |

### Continuous Integration Flow

```mermaid
graph TB
    subgraph "CI_Pipeline"
        TRIGGER["Push/PR Trigger"]
        CHECKOUT["actions/checkout@v3"]
        RUBY_SETUP["ruby/setup-ruby@v1"]
        GEM_INSTALL["gem install awesome_bot"]
        VALIDATION["awesome_bot validation"]
        RESULT["Pass/Fail Result"]
    end
    
    subgraph "Quality_Gates"
        LINK_CHECK["Link Accessibility"]
        SSL_CHECK["SSL Certificate Validation"]
        STATUS_CHECK["HTTP Status Code Check"]
        WHITELIST_CHECK["Domain Whitelist Check"]
    end
    
    TRIGGER --> CHECKOUT
    CHECKOUT --> RUBY_SETUP
    RUBY_SETUP --> GEM_INSTALL
    GEM_INSTALL --> VALIDATION
    
    VALIDATION --> LINK_CHECK
    VALIDATION --> SSL_CHECK
    VALIDATION --> STATUS_CHECK
    VALIDATION --> WHITELIST_CHECK
    
    LINK_CHECK --> RESULT
    SSL_CHECK --> RESULT
    STATUS_CHECK --> RESULT
    WHITELIST_CHECK --> RESULT
```

Sources: [.github/workflows/check.yml:14-24]()

## Error Handling and Tolerance

The system balances strict quality control with practical tolerance for common web infrastructure issues:

### Tolerance Mechanisms

- **Redirects**: Accepts 301, 302, 307, 308 status codes for sites that have moved
- **Rate Limiting**: Accepts 429 status codes for sites with request limits
- **Temporary Issues**: Accepts 502 status codes for temporary server problems
- **Access Restrictions**: Accepts 403 status codes for sites with access controls

### Maintenance Efficiency

The automated approach serves multiple purposes:
- **Time Savings**: Eliminates manual link checking for maintainers
- **Consistency**: Applies uniform validation criteria across all links
- **Reliability**: Ensures users encounter working links
- **Scalability**: Handles 500+ links without manual overhead

Sources: [CONTRIBUTING.md:30](), [.github/workflows/check.yml:23]()

This quality assurance system enables the repository to maintain high standards across its extensive collection of remote work resources while minimizing maintenance overhead through intelligent automation and clear policies.

---

