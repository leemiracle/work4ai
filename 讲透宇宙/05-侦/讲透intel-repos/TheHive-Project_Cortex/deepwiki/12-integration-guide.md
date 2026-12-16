<!-- source: DeepWiki mcp.deepwiki.com · repo TheHive-Project/Cortex · page 12 Integration Guide · fetched 2026-11-19 -->

# Integration Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [code_of_conduct.md](code_of_conduct.md)
- [images/Architecture.png](images/Architecture.png)
- [images/cortex-logo.png](images/cortex-logo.png)
- [version.sbt](version.sbt)
- [www/package.json](www/package.json)

</details>



This guide covers how to integrate Cortex with external platforms and custom applications. Cortex provides a REST API that enables programmatic interaction for job submission, worker management, and result retrieval. This document focuses on integration patterns for TheHive, MISP, and custom API clients.

For detailed API endpoint specifications, see [API Reference](#8). For authentication configuration details, see [Authentication & Security](#7).

---

## Authentication for External Systems

All external integrations must authenticate to Cortex using one of the supported authentication methods. For programmatic access, API key authentication is the recommended approach.

### API Key Authentication

API keys are generated per user and provide scoped access based on the user's organization and role permissions.

**Key Characteristics:**
- Organization-scoped access
- Role-based permissions (read, analyze, orgAdmin, superAdmin)
- Non-expiring tokens (must be rotated manually)
- Passed via `Authorization: Bearer <api-key>` header

**Generating an API Key:**

Users can generate their own API key through the web interface, or administrators can set keys via the API. The key is associated with the user's organization and inherits their role permissions.

Sources: [README.md:1-66](), Architecture diagrams

---

## TheHive Integration

TheHive is the primary consumer of Cortex, using it to analyze observables collected during security investigations. The integration enables bulk analysis of observables with automatic report retrieval.

### Integration Architecture

```mermaid
graph TB
    subgraph "TheHive Instance"
        Case["Case/Alert"]
        Observables["Observables<br/>(IP, file, hash, etc.)"]
        CortexConfig["Cortex Connection<br/>Configuration"]
    end
    
    subgraph "Cortex API Layer"
        JobAPI["/api/job"]
        AnalyzerAPI["/api/analyzer"]
        ReportAPI["/api/job/{id}/report"]
    end
    
    subgraph "Cortex Processing"
        JobSrv["JobSrv"]
        WorkerSrv["WorkerSrv"]
        Runner["Job Runner"]
    end
    
    Case --> Observables
    Observables --> CortexConfig
    CortexConfig -->|"POST /api/job"| JobAPI
    CortexConfig -->|"GET /api/analyzer"| AnalyzerAPI
    
    JobAPI --> JobSrv
    AnalyzerAPI --> WorkerSrv
    JobSrv --> Runner
    
    Runner --> ReportAPI
    ReportAPI -->|"Poll for results"| CortexConfig
    CortexConfig --> Case
```

Sources: Architecture diagrams, [README.md:12-13]()

### Configuration in TheHive

TheHive requires the following configuration to connect to Cortex:

| Parameter | Description | Example |
|-----------|-------------|---------|
| `cortex.url` | Cortex instance URL | `http://cortex:9001` |
| `cortex.key` | API key for authentication | `<user-api-key>` |
| `cortex.wsConfig` | Optional proxy/timeout settings | WebSocket configuration |

**Multi-Instance Support:**

TheHive can be configured to connect to multiple Cortex instances for load balancing or to separate analyzers based on OPSEC requirements (e.g., internal vs. external analyzers).

### Bulk Analysis Workflow

1. **Observable Selection**: User selects one or more observables in TheHive
2. **Analyzer Discovery**: TheHive queries `/api/analyzer` to list available analyzers for the observable datatypes
3. **Job Submission**: TheHive submits bulk jobs via `POST /api/job` (one request per observable-analyzer pair)
4. **Status Polling**: TheHive polls job status via `GET /api/job/{id}`
5. **Report Retrieval**: Once complete, TheHive fetches reports via `GET /api/job/{id}/report`
6. **Template Rendering**: TheHive applies report templates to format Cortex output for analyst consumption

### Job Submission Format

TheHive submits jobs using the standard Cortex job creation endpoint:

```
POST /api/job
Content-Type: application/json
Authorization: Bearer <api-key>

{
  "dataType": "ip",
  "data": "8.8.8.8",
  "tlp": 2,
  "pap": 2,
  "analyzerId": "<analyzer-id>",
  "parameters": {
    "key": "value"
  }
}
```

Sources: [README.md:12-13](), Architecture diagrams

### Report Template Engine

TheHive includes a report template engine that transforms Cortex analyzer output into human-readable formats. Templates can:
- Extract specific fields from the `report.full` JSON
- Format taxonomies and tags
- Display artifacts in structured tables
- Apply conditional logic based on report content

This eliminates the need to write custom parsers for each analyzer's output format.

Sources: [README.md:12-13]()

---

## MISP Integration

MISP (Malware Information Sharing Platform) has bidirectional integration with Cortex, allowing MISP to invoke Cortex analyzers and Cortex to invoke MISP modules as analyzers.

### Bidirectional Integration Model

```mermaid
graph LR
    subgraph "MISP Platform"
        MISPEvent["MISP Event<br/>Attributes"]
        MISPModules["MISP Modules<br/>Expansion/Export"]
        CortexClient["Cortex<br/>Client Config"]
    end
    
    subgraph "Cortex Platform"
        CortexAPI["REST API"]
        AnalyzerCatalog["Analyzer Catalog"]
        MISPAnalyzer["MISP Module<br/>Analyzers"]
        StandardAnalyzers["Standard<br/>Analyzers"]
    end
    
    MISPEvent -->|"Analyze in Cortex"| CortexClient
    CortexClient -->|"POST /api/job"| CortexAPI
    CortexAPI --> StandardAnalyzers
    
    MISPModules -.->|"Registered as"| MISPAnalyzer
    AnalyzerCatalog --> MISPAnalyzer
    MISPAnalyzer -->|"HTTP call"| MISPModules
```

Sources: [README.md:15-18](), Architecture diagrams

### MISP Invokes Cortex Analyzers

MISP can be configured to use Cortex as an analysis backend for event attributes.

**Configuration in MISP:**

| Parameter | Description |
|-----------|-------------|
| `Plugin.Cortex_url` | Cortex instance URL |
| `Plugin.Cortex_authkey` | Cortex API key |
| `Plugin.Cortex_timeout` | Request timeout (seconds) |

**Workflow:**
1. User selects an attribute in MISP (e.g., an IP address)
2. MISP queries Cortex for available analyzers matching the attribute type
3. User selects analyzer(s) to run
4. MISP submits jobs to Cortex via the job API
5. MISP polls for completion and displays results inline

**Attribute Type Mapping:**

| MISP Attribute Type | Cortex Data Type |
|---------------------|------------------|
| `ip-src`, `ip-dst` | `ip` |
| `domain` | `domain` |
| `url` | `url` |
| `md5`, `sha1`, `sha256` | `hash` |
| `filename`, `attachment` | `file` |
| `email-src`, `email-dst` | `mail` |

Sources: [README.md:15-18]()

### Cortex Invokes MISP Modules

Cortex can register MISP expansion modules as analyzers, allowing them to be used like any other Cortex analyzer.

**MISP Module Analyzer Definition:**

MISP modules are registered in the Cortex analyzer catalog with a specific format:

```json
{
  "name": "MISP_<module-name>",
  "version": "1.0",
  "dataTypeList": ["ip", "domain", "hash"],
  "command": "misp-modules-client",
  "baseConfiguration": {
    "misp_url": "http://misp-modules:6666",
    "module": "<module-name>"
  }
}
```

**Module Discovery:**

Cortex can auto-discover available MISP modules by querying the MISP modules API endpoint (`/modules`). Each module's supported input types are mapped to Cortex data types.

**Execution Flow:**

1. Job is submitted to Cortex for a MISP module analyzer
2. Cortex invokes the MISP modules API with the observable data
3. Module processes the data and returns enrichment results
4. Cortex formats the response as a standard Cortex report

Sources: [README.md:17-18](), [CHANGELOG.md:348-355]()

### Configuration Example

**Cortex Configuration for MISP Modules:**

```
misp {
  modules {
    url = "http://misp-modules:6666"
    enabled = true
    timeout = 60
  }
}
```

Sources: [README.md:15-18]()

---

## API Client Examples

This section provides practical examples for integrating custom applications with Cortex using the REST API.

### Authentication Flow

```mermaid
graph LR
    Client["API Client"]
    Auth["Authentication"]
    API["Cortex API"]
    
    Client -->|"1. Obtain API key"| Auth
    Auth -->|"2. API key"| Client
    Client -->|"3. Request with<br/>Authorization header"| API
    API -->|"4. Response"| Client
```

**HTTP Header Format:**

```
Authorization: Bearer <api-key>
Content-Type: application/json
```

Sources: Architecture diagrams

### Common API Operations

#### List Available Analyzers

Query analyzers available for a specific data type:

```http
GET /api/analyzer?dataType=ip
Authorization: Bearer <api-key>
```

**Response:**
```json
[
  {
    "id": "<analyzer-id>",
    "name": "Shodan_Info",
    "version": "2.0",
    "dataTypeList": ["ip"],
    "rate": 1,
    "rateUnit": "Month"
  }
]
```

Sources: Architecture diagrams

#### Submit a Job

Create a new analysis job:

```http
POST /api/job
Authorization: Bearer <api-key>
Content-Type: application/json

{
  "dataType": "ip",
  "data": "1.2.3.4",
  "tlp": 2,
  "pap": 2,
  "analyzerId": "<analyzer-id>",
  "parameters": {
    "force": false
  }
}
```

**Response:**
```json
{
  "id": "<job-id>",
  "workerId": "<worker-id>",
  "status": "Waiting",
  "dataType": "ip",
  "data": "1.2.3.4",
  "createdAt": 1234567890
}
```

Sources: Architecture diagrams, Job Execution Pipeline diagram

#### Check Job Status

Poll job status until completion:

```http
GET /api/job/<job-id>
Authorization: Bearer <api-key>
```

**Response:**
```json
{
  "id": "<job-id>",
  "status": "Success",
  "startDate": 1234567890,
  "endDate": 1234567900
}
```

**Status Values:**
- `Waiting`: Job queued
- `InProgress`: Job executing
- `Success`: Job completed successfully
- `Failure`: Job failed

Sources: Job Execution Pipeline diagram

#### Retrieve Job Report

Fetch analysis results:

```http
GET /api/job/<job-id>/report
Authorization: Bearer <api-key>
```

**Response:**
```json
{
  "summary": {
    "taxonomies": [
      {
        "level": "info",
        "namespace": "Shodan",
        "predicate": "Country",
        "value": "US"
      }
    ]
  },
  "full": {
    "country": "US",
    "city": "Mountain View",
    "org": "Google LLC",
    "ports": [80, 443]
  },
  "artifacts": [
    {
      "dataType": "domain",
      "data": "google.com",
      "tags": ["related"]
    }
  ]
}
```

Sources: Architecture diagrams

#### Bulk Job Status Check

Check status of multiple jobs in a single request:

```http
POST /api/job/_search
Authorization: Bearer <api-key>
Content-Type: application/json

{
  "query": {
    "_in": {
      "_field": "id",
      "_values": ["<job-id-1>", "<job-id-2>", "<job-id-3>"]
    }
  }
}
```

Sources: [CHANGELOG.md:50]()

### Python Client Example

```python
import requests
import time

class CortexClient:
    def __init__(self, url, api_key):
        self.url = url.rstrip('/')
        self.headers = {
            'Authorization': f'Bearer {api_key}',
            'Content-Type': 'application/json'
        }
    
    def list_analyzers(self, data_type):
        """List analyzers for a data type"""
        response = requests.get(
            f'{self.url}/api/analyzer',
            params={'dataType': data_type},
            headers=self.headers
        )
        response.raise_for_status()
        return response.json()
    
    def run_analyzer(self, analyzer_id, data_type, data, tlp=2, pap=2):
        """Submit a job and wait for completion"""
        # Submit job
        job_data = {
            'analyzerId': analyzer_id,
            'dataType': data_type,
            'data': data,
            'tlp': tlp,
            'pap': pap
        }
        response = requests.post(
            f'{self.url}/api/job',
            json=job_data,
            headers=self.headers
        )
        response.raise_for_status()
        job = response.json()
        job_id = job['id']
        
        # Poll for completion
        while True:
            response = requests.get(
                f'{self.url}/api/job/{job_id}',
                headers=self.headers
            )
            response.raise_for_status()
            job = response.json()
            
            if job['status'] in ['Success', 'Failure']:
                break
            
            time.sleep(2)
        
        # Get report
        if job['status'] == 'Success':
            response = requests.get(
                f'{self.url}/api/job/{job_id}/report',
                headers=self.headers
            )
            response.raise_for_status()
            return response.json()
        else:
            raise Exception(f"Job failed: {job.get('errorMessage')}")

# Usage
client = CortexClient('http://cortex:9001', 'your-api-key')
analyzers = client.list_analyzers('ip')
report = client.run_analyzer(analyzers[0]['id'], 'ip', '8.8.8.8')
print(report['summary'])
```

Sources: Architecture diagrams

### Rate Limiting Considerations

Analyzers may have rate limits configured to respect external API quotas. When a rate limit is exceeded, jobs return an error:

```json
{
  "status": "Failure",
  "errorMessage": "Rate limit exceeded for analyzer X (1 per Hour)"
}
```

**Handling Rate Limits:**
- Implement exponential backoff in client code
- Check analyzer rate limits before submission
- Use job caching (`jobCache` parameter) to reuse recent results
- Distribute jobs across multiple Cortex instances if available

Sources: Job Execution Pipeline diagram, [CHANGELOG.md:119]()

### File Upload

For file-based observables, use multipart form data:

```http
POST /api/job
Authorization: Bearer <api-key>
Content-Type: multipart/form-data; boundary=----boundary

------boundary
Content-Disposition: form-data; name="_json"

{
  "dataType": "file",
  "tlp": 2,
  "pap": 2,
  "analyzerId": "<analyzer-id>"
}
------boundary
Content-Disposition: form-data; name="attachment"; filename="sample.exe"
Content-Type: application/octet-stream

<binary file content>
------boundary--
```

Sources: Architecture diagrams, [CHANGELOG.md:176]()

---

## Integration Best Practices

### Connection Pooling

For high-volume integrations, use HTTP connection pooling to reduce overhead:
- Reuse HTTP connections across multiple requests
- Configure appropriate timeout values
- Implement retry logic with exponential backoff

### Job Caching

Leverage Cortex's built-in job caching to avoid redundant analysis:
- Default cache duration is 10 minutes (configurable per analyzer)
- Cached jobs return `fromCache: true` in the response
- Cache key is based on: analyzer ID, data type, data value, and parameters

### Error Handling

Implement robust error handling for common scenarios:

| Status Code | Meaning | Recommended Action |
|-------------|---------|-------------------|
| 401 | Invalid/expired API key | Refresh API key |
| 429 | Rate limit exceeded | Wait and retry with backoff |
| 500 | Internal server error | Log error and retry |
| 503 | Service unavailable | Use fallback Cortex instance |

### Multi-Instance Architecture

For high availability and load distribution:
- Deploy multiple Cortex instances behind a load balancer
- Configure separate instances for internal vs. external analyzers
- Use consistent API keys across instances (if using shared user database)
- Implement client-side failover logic

Sources: [README.md:12-13](), Architecture diagrams

---

## Troubleshooting Integration Issues

### Authentication Failures

**Symptom:** `401 Unauthorized` responses

**Checks:**
1. Verify API key is correctly formatted in Authorization header
2. Confirm user account is active (`status: "Ok"`)
3. Check user has appropriate role permissions
4. Verify user belongs to correct organization

### Job Submission Failures

**Symptom:** `400 Bad Request` or immediate job failure

**Checks:**
1. Verify `dataType` matches analyzer's supported types
2. Confirm analyzer is enabled for the organization
3. Check analyzer configuration has all required parameters
4. Validate TLP/PAP values are within acceptable range (0-3)

### Timeout Issues

**Symptom:** Jobs remain in `InProgress` state indefinitely

**Checks:**
1. Review analyzer timeout configuration
2. Check Docker/Kubernetes runner logs for execution errors
3. Verify network connectivity to external services
4. Confirm job directory has sufficient disk space

Sources: Architecture diagrams, [CHANGELOG.md:54]()

---

## Security Considerations

### API Key Management

- Store API keys securely (environment variables, key management systems)
- Rotate keys periodically
- Use separate keys for different integrations to enable selective revocation
- Monitor API key usage through Cortex audit logs

### Network Security

- Use HTTPS for all Cortex API communication
- Implement network segmentation for sensitive analyzers
- Consider using separate Cortex instances for different trust zones
- Configure firewall rules to restrict Cortex API access

### Data Handling

- Respect TLP (Traffic Light Protocol) markings when sharing results
- Implement data retention policies for job results
- Sanitize sensitive data before submission when possible
- Use PAP (Permissible Actions Protocol) to control automated responses

Sources: Architecture diagrams, Multi-Tenancy Architecture diagram

---

