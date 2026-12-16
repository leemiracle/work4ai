<!-- source: DeepWiki mcp.deepwiki.com · repo Security-Onion-Solutions/securityonion · page 8 SOC Web Interface · fetched 2026-11-19 -->

# SOC Web Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [salt/soc/config.sls](salt/soc/config.sls)
- [salt/soc/defaults.yaml](salt/soc/defaults.yaml)
- [salt/soc/enabled.sls](salt/soc/enabled.sls)
- [salt/soc/files/soc/detections_custom_repo_template_readme.jinja](salt/soc/files/soc/detections_custom_repo_template_readme.jinja)
- [salt/soc/files/soc/so-detections-backup.py](salt/soc/files/soc/so-detections-backup.py)
- [salt/soc/files/soc/so-detections-backup_test.py](salt/soc/files/soc/so-detections-backup_test.py)
- [salt/soc/merged.map.jinja](salt/soc/merged.map.jinja)
- [salt/soc/soc_soc.yaml](salt/soc/soc_soc.yaml)
- [salt/suricata/files/so_extraction.rules](salt/suricata/files/so_extraction.rules)
- [salt/suricata/files/so_filters.rules](salt/suricata/files/so_filters.rules)

</details>



The Security Onion Console (SOC) web interface is the primary user interface for Security Onion. It provides a centralized web-based dashboard for accessing security data, managing alerts, hunting for threats, and configuring the Security Onion system. This document describes the architecture, components, and configuration options of the SOC web interface.

## Architecture Overview

The SOC web interface is served through NGINX which acts as a reverse proxy. The interface communicates with various backend services including Elasticsearch, Salt, Kratos (authentication), and Kibana to provide a comprehensive security monitoring platform.

### Component Architecture

```mermaid
graph TD
    User["Browser Client"] --> NGINX["NGINX Reverse Proxy"]
    NGINX --> SOC_Server["SOC Web Server (port 9822)"]
    NGINX --> Kratos["Kratos Authentication"]
    NGINX --> Kibana["Kibana Dashboards"]
    NGINX --> Navigator["ATT&CK Navigator"]
    NGINX --> CyberChef["CyberChef Tool"]
    
    SOC_Server --> ElasticAPI["Elasticsearch API"]
    SOC_Server --> SaltAPI["Salt API"]
    
    subgraph "SOC Features"
        SOC_Server --> Hunt["Hunt Interface"]
        SOC_Server --> Alerts["Alert Management"]
        SOC_Server --> Cases["Case Management"]
        SOC_Server --> Config["Configuration UI"]
        SOC_Server --> Detections["Detection Rules"]
    end
    
    ElasticAPI --> SecurityData["Security Event Data"]
```

Sources:
- `salt/nginx/etc/nginx.conf:184-212`
- `salt/nginx/enabled.sls:105-168`
- `salt/soc/merged.map.jinja:1-118`

### Network Flow

```mermaid
sequenceDiagram
    participant User as Browser
    participant NGINX as NGINX Reverse Proxy
    participant Auth as Kratos Auth
    participant SOC as SOC Web Server
    participant ES as Elasticsearch
    
    User->>NGINX: HTTPS Request
    NGINX->>Auth: Auth Request (/auth/sessions/whoami)
    
    alt Not Authenticated
        Auth->>NGINX: 401 Unauthorized
        NGINX->>User: Redirect to Login
        User->>NGINX: Submit Credentials
        NGINX->>Auth: Forward Auth Request
        Auth->>NGINX: Set Session Cookie
    end
    
    Auth->>NGINX: User ID
    NGINX->>SOC: Forward Request with User ID Header
    
    alt API Request
        SOC->>ES: Query Data
        ES->>SOC: Return Results
    end
    
    SOC->>NGINX: Response
    NGINX->>User: Render Web Interface
```

Sources:
- `salt/nginx/etc/nginx.conf:198-211`
- `salt/nginx/etc/nginx.conf:214-238`

## Authentication and Authorization

The SOC web interface uses Kratos for authentication and session management. The authentication flow is handled through NGINX, which acts as a reverse proxy between users and the authentication service.

### Authentication Flow

1. When a user attempts to access a protected resource, NGINX sends an authentication request to Kratos
2. If the user is not authenticated, they are redirected to the login page
3. After successful authentication, Kratos sets a session cookie
4. NGINX includes the user ID in requests to the SOC server
5. The SOC server uses the user ID to enforce authorization rules

The system can be configured to require Two-Factor Authentication (2FA) using Time-based One-Time Passwords (TOTP) by enabling the `forceUserOtp` setting.

Sources:
- `salt/nginx/etc/nginx.conf:198-211`
- `salt/nginx/etc/nginx.conf:214-238`
- `salt/soc/soc_soc.yaml:113-116`

### Security Features

The NGINX configuration includes several security features:

- TLS 1.2 and 1.3 support with strong cipher suites
- Security headers (Content-Security-Policy, X-Frame-Options, etc.)
- Rate limiting for login attempts to prevent brute force attacks

```
Rate Limiting Configuration:
- Burst: 12 requests
- Rate: 20 requests per minute
```

Sources:
- `salt/nginx/etc/nginx.conf:92-106`
- `salt/nginx/etc/nginx.conf:175-182`
- `salt/nginx/soc_nginx.yaml:34-41`

## Key Components

### Hunt Interface

The Hunt Interface is the core analysis tool in the SOC web interface, allowing analysts to search, filter, and analyze security events.

```mermaid
graph TD
    Hunt["Hunt Interface"] --> Query["Query Builder"]
    Hunt --> Results["Results Display"]
    Hunt --> GroupBy["Group By Function"]
    Hunt --> Actions["Event Actions"]
    
    Query --> ElasticSearch["Elasticsearch Query"]
    Results --> EventDetails["Event Details View"]
    GroupBy --> Aggregations["Elasticsearch Aggregations"]
    Actions --> PCAP["PCAP Viewer"]
    Actions --> CyberChef["CyberChef Analysis"]
    Actions --> VirusTotal["VirusTotal Lookup"]
    Actions --> Google["Google Search"]
    Actions --> Process["Process Tree Analysis"]
```

The Hunt Interface has configurable settings for:
- Items displayed per page
- Maximum events fetched per search
- Default time range
- Event fields to display for each event type

Sources:
- `salt/soc/defaults.yaml:7-101`
- `salt/soc/soc_soc.yaml:497-510`

### Alert Management

The Alert Management interface displays security alerts generated by detection rules (Sigma, Suricata, etc.). It provides features for:

- Viewing and filtering alerts
- Acknowledging and escalating alerts
- Adding alerts to cases
- Pivoting to the Hunt Interface for deeper analysis

Sources:
- `salt/soc/soc_soc.yaml:136-229`

### Case Management

The Case Management system allows analysts to create and track security incidents. Features include:

- Creating cases with title, description, and priority
- Adding events and alerts to cases
- Attaching observables (IPs, domains, hashes, etc.)
- Tracking case status and assignment

The case management system can be configured to use either the built-in SOC case management or Elastic Cases by modifying the `casesEnabled` setting.

Sources:
- `salt/soc/merged.map.jinja:19-36`
- `salt/soc/soc_soc.yaml:306-308`

### Configuration Interface

The Configuration Interface provides a UI for managing Security Onion settings. It communicates with the Salt API to apply configuration changes to the system.

Sources:
- `salt/soc/soc_soc.yaml:350-359`

## Event Actions

The SOC web interface supports a variety of actions that can be performed on events. These actions are configurable and can include:

| Action Name | Description | Icon | Function |
|-------------|-------------|------|----------|
| Hunt | Search for related events | fa-crosshairs | Open Hunt interface with a query for the selected value |
| Add to Case | Add event to a case | fa-briefcase | Open dialog to add to existing case or create new case |
| Correlate | Find related events by ID | fa-magnifying-glass-arrow-right | Search for events with matching IDs |
| PCAP | View packet capture | fa-stream | Fetch and display PCAP data |
| CyberChef | Analyze data with CyberChef | fa-bread-slice | Send data to CyberChef for analysis |
| Google | Search Google | fab fa-google | Open Google search for the selected value |
| VirusTotal | Look up in VirusTotal | fa-external-link-alt | Search VirusTotal for the selected value |
| Process Info | View process details | fa-person-running | Search for events related to a process |

Actions can be configured in the SOC settings, and custom actions can be added as needed.

Sources:
- `salt/soc/defaults.yaml:7-101`
- `salt/soc/soc_soc.yaml:62-92`

## Event Fields Configuration

The SOC web interface has configurable event fields for different event types. This allows administrators to specify which fields are displayed for each type of security event.

For example, DNS events display the following fields by default:
- Timestamp
- Event dataset
- Source IP and port
- Destination IP and port
- Network transport
- DNS query name and type
- DNS response code
- Unique identifiers

This configuration is extensively defined in the defaults.yaml file, with over 100 different event types specified.

Sources:
- `salt/soc/defaults.yaml:105-846`

## Customization Options

The SOC web interface supports several customization options:

### Login Banner
A custom markdown-formatted message can be displayed on the login page using the `banner__md` configuration.

Sources:
- `salt/soc/soc_soc.yaml:12-18`

### Overview Page
The overview page can be customized with markdown-formatted content using the `motd__md` configuration.

Sources:
- `salt/soc/soc_soc.yaml:19-25`

### Custom JavaScript
Custom JavaScript code can be added to extend the UI behavior using the `custom__js` configuration.

Sources:
- `salt/soc/soc_soc.yaml:26-32`

### Custom Roles
Role and permission mappings can be customized through the `custom_roles` configuration.

Sources:
- `salt/soc/soc_soc.yaml:33-39`

## Integration with External Tools

The SOC web interface integrates with several external tools:

### CyberChef
CyberChef is integrated for data analysis and manipulation. Users can send event data directly to CyberChef for processing.

Sources:
- `salt/nginx/etc/nginx.conf:271-280`
- `salt/soc/defaults.yaml:45-50`

### ATT&CK Navigator
The MITRE ATT&CK Navigator is integrated to map security events to the MITRE ATT&CK framework. This integration helps analysts understand the tactics and techniques used in security incidents.

Sources:
- `salt/nginx/etc/nginx.conf:282-291`
- `salt/nginx/files/navigator_config.json:1-90`

### Kibana
Kibana provides advanced data visualization and dashboards. The SOC web interface includes integration with Kibana for accessing these features.

Sources:
- `salt/nginx/etc/nginx.conf:342-358`

## Performance and Scaling

The SOC web interface includes several features to optimize performance:

- Configurable API timeout values
- Cache duration settings
- Limiting the number of events fetched per search
- Asynchronous processing for large operations

For operations that affect large numbers of events (exceeding the `asyncThreshold` value), the system performs updates in the background to prevent UI timeouts.

Sources:
- `salt/soc/soc_soc.yaml:309-332`
- `salt/soc/soc_soc.yaml:464-481`

## Deployment Architecture

The SOC web interface is deployed as a Docker container named `so-nginx` running on the manager node. The NGINX configuration proxies requests to the SOC server and other services based on the URL path.

In a distributed deployment, NGINX also handles cross-node communication, forwarding requests to the appropriate services based on their location in the grid.

Sources:
- `salt/nginx/enabled.sls:105-168`
- `salt/nginx/etc/nginx.conf:1-406`

## Conclusion

The SOC web interface provides a comprehensive platform for security monitoring, analysis, and response. Its modular architecture, extensive configuration options, and integration with external tools make it a powerful solution for security operations centers. Administrators can customize the interface to match their organization's needs and workflows, while analysts can use its features to efficiently detect and respond to security incidents.

---

