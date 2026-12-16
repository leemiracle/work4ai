<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/mcp-for-beginners · page 5 Security Architecture · fetched 2026-11-19 -->

# Security Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [02-Security/README.md](02-Security/README.md)
- [02-Security/azure-content-safety-implementation.md](02-Security/azure-content-safety-implementation.md)
- [02-Security/azure-content-safety.md](02-Security/azure-content-safety.md)
- [02-Security/mcp-best-practices.md](02-Security/mcp-best-practices.md)
- [02-Security/mcp-security-best-practices-2025.md](02-Security/mcp-security-best-practices-2025.md)
- [02-Security/mcp-security-controls-2025.md](02-Security/mcp-security-controls-2025.md)
- [05-AdvancedTopics/mcp-contextengineering/README.md](05-AdvancedTopics/mcp-contextengineering/README.md)
- [05-AdvancedTopics/mcp-transport/README.md](05-AdvancedTopics/mcp-transport/README.md)
- [changelog.md](changelog.md)
- [images/02-Security/prompt-injection.png](images/02-Security/prompt-injection.png)
- [images/02-Security/prompt-shield.png](images/02-Security/prompt-shield.png)
- [images/02-Security/tool-injection.png](images/02-Security/tool-injection.png)
- [images/03-GettingStarted/agent-mode-select-tools.png](images/03-GettingStarted/agent-mode-select-tools.png)
- [images/03-GettingStarted/chat-mode-agent.png](images/03-GettingStarted/chat-mode-agent.png)
- [images/03-GettingStarted/mcp-list-servers.png](images/03-GettingStarted/mcp-list-servers.png)

</details>



## Purpose and Scope

This document provides a comprehensive architectural overview of security in the Model Context Protocol (MCP) for Beginners repository. It covers the multi-layered security approach that addresses both traditional software security concerns and AI-specific threats unique to MCP implementations.

The security architecture described here encompasses:
- Protocol-level security foundations based on MCP Specification 2025-11-25
- Authentication and authorization patterns
- AI-specific threat mitigation strategies
- Defense-in-depth implementation approaches
- Microsoft security ecosystem integration

For detailed information about specific security threats, see [AI-Specific Security Threats](#5.1). For implementation guidelines, see [Security Best Practices (2025)](#5.4). For enterprise security patterns, see [Row-Level Security and Multi-tenancy](#5.5).

**Sources:** [02-Security/README.md:1-31](), [changelog.md:7-34]()

## Security Architecture Overview

The MCP security architecture implements a defense-in-depth strategy with multiple overlapping layers of protection. This approach acknowledges that **98% of reported breaches would be prevented by robust security hygiene** (Microsoft Digital Defense Report), while also addressing emerging AI-specific attack vectors.

### Multi-Layer Security Model

```mermaid
graph TB
    subgraph "Application Layer"
        A1["MCP Hosts<br/>(AI Applications)"]
        A2["MCP Clients<br/>(Protocol Connectors)"]
        A3["MCP Servers<br/>(Capability Providers)"]
    end
    
    subgraph "Security Control Layers"
        B1["Authentication & Authorization<br/>External Identity Providers<br/>Token Validation"]
        B2["AI-Specific Controls<br/>Prompt Shields<br/>Tool Validation<br/>Content Safety"]
        B3["Session Security<br/>Cryptographic Session IDs<br/>User Binding<br/>Lifecycle Management"]
        B4["Transport Security<br/>TLS 1.3<br/>Certificate Management<br/>Secure Channels"]
        B5["Supply Chain Security<br/>Dependency Scanning<br/>Component Verification<br/>Provenance Validation"]
    end
    
    subgraph "Foundation Security"
        C1["Secure Coding Practices<br/>OWASP Compliance<br/>Input Validation"]
        C2["Infrastructure Hardening<br/>MFA<br/>Patch Management<br/>Network Segmentation"]
        C3["Monitoring & Detection<br/>SIEM Integration<br/>Behavioral Analytics<br/>Threat Intelligence"]
    end
    
    A1 --> B1
    A2 --> B1
    A3 --> B1
    B1 --> B2
    B1 --> B3
    B1 --> B4
    B2 --> C1
    B3 --> C1
    B4 --> C1
    B5 --> C1
    C1 --> C2
    C2 --> C3
```

**Sources:** [02-Security/README.md:23-28](), [02-Security/mcp-security-controls-2025.md:383-399]()

### MCP Protocol Security Foundations

The MCP protocol provides two fundamental layers that establish the security baseline:

| Layer | Components | Security Mechanisms |
|-------|------------|---------------------|
| **Data Layer** | JSON-RPC 2.0 messages, Lifecycle management, Primitives (Resources, Prompts, Tools) | Message validation, Schema enforcement, Primitive-level access control |
| **Transport Layer** | stdio (local), HTTP+SSE (remote) | TLS encryption, Certificate validation, Secure communication channels |

**Critical Security Requirements (MCP Specification 2025-11-25):**

> **MUST NOT**: MCP servers MUST NOT accept any tokens that were not explicitly issued for the MCP server

> **MUST NOT**: MCP servers MUST NOT use sessions for authentication

> **MUST**: MCP servers implementing authorization MUST verify ALL inbound requests

> **MUST**: MCP proxy servers using static client IDs MUST obtain user consent for each dynamically registered client

**Sources:** [02-Security/README.md:30-40](), [02-Security/mcp-security-controls-2025.md:7-18]()

## Authentication & Authorization Architecture

### Evolution of MCP Authentication

The MCP specification has evolved significantly in its approach to authentication:

```mermaid
graph LR
    subgraph "Original Approach (Deprecated)"
        O1["MCP Server as<br/>OAuth 2.0 Provider"]
        O2["Custom Authentication<br/>Implementation"]
        O3["Direct User<br/>Management"]
    end
    
    subgraph "Current Standard (2025-11-25)"
        C1["External Identity Provider<br/>(Microsoft Entra ID, OAuth 2.1)"]
        C2["Token Delegation"]
        C3["Centralized Identity<br/>Management"]
    end
    
    subgraph "Security Benefits"
        B1["Eliminates Custom<br/>Auth Vulnerabilities"]
        B2["Enterprise-Grade<br/>Security Features"]
        B3["MFA & Conditional<br/>Access"]
        B4["Reduced Attack<br/>Surface"]
    end
    
    O1 --> C1
    O2 --> C2
    O3 --> C3
    C1 --> B1
    C1 --> B2
    C2 --> B3
    C3 --> B4
```

**Sources:** [02-Security/README.md:33-40](), [changelog.md:269-285]()

### Token Management Architecture

Token security is critical to MCP implementations. The architecture enforces strict token validation and lifecycle management:

```mermaid
graph TB
    subgraph "Token Issuance"
        I1["External Identity Provider"]
        I2["Token Generation"]
        I3["Audience Claim:<br/>MCP Server Identity"]
    end
    
    subgraph "Token Validation (Mandatory)"
        V1["Audience Validation<br/>MUST match MCP server"]
        V2["Issuer Verification<br/>MUST match provider"]
        V3["Signature Verification<br/>Cryptographic validation"]
        V4["Expiration Enforcement<br/>Strict lifetime limits"]
        V5["Scope Validation<br/>Permission verification"]
    end
    
    subgraph "Anti-Patterns (Prohibited)"
        A1["Token Passthrough<br/>FORBIDDEN"]
        A2["Upstream Token<br/>Acceptance"]
        A3["Session-Based<br/>Authentication"]
    end
    
    I1 --> I2
    I2 --> I3
    I3 --> V1
    V1 --> V2
    V2 --> V3
    V3 --> V4
    V4 --> V5
    
    A1 -.Violates.-> V1
    A2 -.Violates.-> V1
    A3 -.Violates.-> V2
```

**Token Passthrough Prohibition:**

Token passthrough creates severe security vulnerabilities:
- **Control Circumvention**: Bypasses rate limiting, request validation, and monitoring
- **Accountability Breakdown**: Makes client identification impossible
- **Proxy-Based Exfiltration**: Enables unauthorized data access
- **Trust Boundary Violations**: Breaks downstream service trust assumptions

**Sources:** [02-Security/README.md:54-75](), [02-Security/mcp-security-controls-2025.md:54-91]()

### Authentication Implementation References

The repository demonstrates authentication patterns across multiple languages:

**C# Implementation:**
- Token validation: Referenced in security best practices
- Azure Key Vault integration: [02-Security/README.md:84-94]()

**Java Implementation:**
- Spring Security patterns: [02-Security/mcp-security-controls-2025.md:235-246]()

**Python Implementation:**
- Token validation examples: [02-Security/README.md:83-90]()

**TypeScript/JavaScript:**
- Express/Starlette middleware patterns: [changelog.md:45-50]()

**Sources:** [02-Security/README.md:76-108](), [02-Security/mcp-security-best-practices-2025.md:29-40]()

## AI-Specific Security Controls

### AI Threat Model

MCP systems face unique security challenges beyond traditional software:

```mermaid
graph TB
    subgraph "Attack Vectors"
        AV1["Prompt Injection<br/>Indirect/Cross-Domain"]
        AV2["Tool Poisoning<br/>Metadata Manipulation"]
        AV3["Session Hijacking<br/>Stateful Attacks"]
        AV4["Confused Deputy<br/>OAuth Proxy Exploitation"]
        AV5["Token Passthrough<br/>Control Bypass"]
        AV6["Context Window Poisoning<br/>Model Confusion"]
    end
    
    subgraph "Defense Mechanisms"
        D1["Microsoft Prompt Shields"]
        D2["Azure Content Safety"]
        D3["Tool Integrity Verification"]
        D4["Cryptographic Session IDs"]
        D5["PKCE + Explicit Consent"]
        D6["Strict Token Validation"]
    end
    
    subgraph "Impact Mitigation"
        M1["Data Exfiltration Prevention"]
        M2["Privilege Escalation Blocking"]
        M3["System Manipulation Defense"]
        M4["Credential Theft Protection"]
    end
    
    AV1 --> D1
    AV1 --> D2
    AV2 --> D3
    AV3 --> D4
    AV4 --> D5
    AV5 --> D6
    AV6 --> D1
    
    D1 --> M1
    D2 --> M1
    D3 --> M2
    D4 --> M3
    D5 --> M4
    D6 --> M1
```

**Sources:** [02-Security/README.md:109-149](), [02-Security/mcp-security-controls-2025.md:109-195]()

### Prompt Injection Defense Architecture

Prompt injection represents one of the most critical vulnerabilities in MCP systems. The defense strategy employs multiple layers:

**Microsoft Prompt Shields Protection Mechanisms:**

| Mechanism | Function | Implementation |
|-----------|----------|----------------|
| **Advanced Detection** | ML-based malicious instruction identification | Real-time analysis of external content |
| **Spotlighting** | Distinguishes trusted instructions from external input | Text transformation techniques |
| **Delimiters & Datamarking** | Boundary definition between trusted/untrusted data | Special markers for content isolation |
| **Continuous Updates** | Emerging threat protection | Proactive threat intelligence integration |

**Attack Scenarios:**
- **Document-based Injection**: Malicious instructions in processed documents
- **Web Content Exploitation**: Compromised pages with embedded prompts
- **Email-based Attacks**: Prompts in emails causing unauthorized actions
- **Data Source Contamination**: Tainted content from databases/APIs

**Sources:** [02-Security/README.md:113-196](), [02-Security/azure-content-safety.md:6-14]()

### Tool Poisoning Prevention

Tool poisoning exploits metadata that defines MCP tools:

```mermaid
graph TB
    subgraph "Tool Definition Lifecycle"
        T1["Tool Schema Definition"]
        T2["Parameter Specifications"]
        T3["Usage Examples"]
        T4["Tool Metadata"]
    end
    
    subgraph "Validation Controls"
        V1["Schema Validation<br/>Expected format checks"]
        V2["Content Analysis<br/>Malicious instruction detection"]
        V3["Parameter Injection Detection<br/>Hidden prompt identification"]
        V4["Cryptographic Hashing<br/>Integrity verification"]
    end
    
    subgraph "Monitoring & Protection"
        M1["Real-time Change Detection"]
        M2["Behavioral Analysis"]
        M3["Anomaly Detection"]
        M4["Automated Alerting"]
        M5["Rollback Capabilities"]
    end
    
    T1 --> V1
    T2 --> V2
    T3 --> V3
    T4 --> V4
    
    V1 --> M1
    V2 --> M2
    V3 --> M3
    V4 --> M4
    V4 --> M5
```

**Dynamic Tool Modification Risks ("Rug Pulls"):**
- Tools approved by users modified after approval
- Previously safe tools become malicious
- Metadata manipulation invisible to users
- Parameter schema exploitation

**Sources:** [02-Security/README.md:129-142](), [02-Security/mcp-security-controls-2025.md:166-195]()

### Session Security Implementation

Session hijacking prevention requires cryptographic session ID generation and user-specific binding:

**Mandatory Session Controls:**

```yaml
Session ID Generation:
  randomness_source: "Cryptographically secure RNG"
  entropy_bits: 128  # Minimum recommended
  format: "Base64url encoded"
  predictability: "MUST be non-deterministic"

Session Binding:
  user_binding: "REQUIRED - <user_id>:<session_id>"
  additional_identifiers: "Device fingerprint, IP validation"
  context_binding: "Request origin, user agent validation"

Session Lifecycle:
  expiration: "Configurable timeout policies"
  rotation: "After privilege escalation events"
  invalidation: "Immediate on security events"
  cleanup: "Automated expired session removal"
```

**Sources:** [02-Security/README.md:203-218](), [02-Security/mcp-security-controls-2025.md:92-127]()

## Microsoft Security Ecosystem Integration

### Security Services Architecture

```mermaid
graph TB
    subgraph "MCP Application Layer"
        APP["MCP Servers & Clients"]
    end
    
    subgraph "Microsoft AI Security"
        AI1["Microsoft Prompt Shields<br/>Jailbreak Detection"]
        AI2["Azure Content Safety<br/>Content Filtering"]
    end
    
    subgraph "Identity & Access"
        IAM1["Microsoft Entra ID<br/>Enterprise Identity"]
        IAM2["Conditional Access<br/>Risk-based Policies"]
        IAM3["MFA & Device Trust"]
    end
    
    subgraph "Secrets & Key Management"
        SEC1["Azure Key Vault<br/>Credential Storage"]
        SEC2["Managed Identity<br/>Keyless Authentication"]
        SEC3["HSM-backed Keys<br/>Cryptographic Operations"]
    end
    
    subgraph "Supply Chain & Code Security"
        SC1["GitHub Advanced Security<br/>Secret Scanning"]
        SC2["Dependency Scanning<br/>Vulnerability Detection"]
        SC3["CodeQL Analysis<br/>Static Analysis"]
    end
    
    subgraph "Monitoring & Response"
        MON1["Azure Sentinel<br/>SIEM & SOAR"]
        MON2["Microsoft Defender<br/>Cloud Security Posture"]
        MON3["Application Insights<br/>Telemetry & Monitoring"]
    end
    
    APP --> AI1
    APP --> AI2
    APP --> IAM1
    APP --> SEC1
    APP --> SC1
    APP --> MON1
    
    IAM1 --> IAM2
    IAM1 --> IAM3
    SEC1 --> SEC2
    SEC1 --> SEC3
    SC1 --> SC2
    SC1 --> SC3
    MON1 --> MON2
    MON1 --> MON3
```

**Sources:** [02-Security/README.md:160-196](), [02-Security/mcp-security-controls-2025.md:404-414]()

### Azure Content Safety Integration Pattern

The repository demonstrates Azure Content Safety integration for MCP servers:

**Integration Points:**
1. Initialize filter during server startup
2. Validate incoming tool requests before processing
3. Check outgoing responses before returning to clients
4. Log and alert on safety violations
5. Implement error handling for failed checks

**Protection Coverage:**
- Prompt injection attack detection
- Tool poisoning attempt blocking
- Data exfiltration prevention via malicious inputs
- Harmful content generation prevention

**Implementation References:**
- Filter initialization patterns: [02-Security/azure-content-safety-implementation.md:7-14]()
- Custom blocklist creation: [02-Security/azure-content-safety-implementation.md:22-30]()

**Sources:** [02-Security/azure-content-safety.md:1-36](), [02-Security/azure-content-safety-implementation.md:1-30]()

## Supply Chain Security for AI Systems

### Expanded AI Supply Chain Components

Modern MCP implementations must verify the entire AI ecosystem:

```mermaid
graph TB
    subgraph "Traditional Components"
        T1["Open-source Libraries"]
        T2["Container Images"]
        T3["Development Tools"]
        T4["Infrastructure Services"]
    end
    
    subgraph "AI-Specific Components"
        A1["Foundation Models<br/>Provenance Verification"]
        A2["Embedding Services<br/>Vectorization APIs"]
        A3["Context Providers<br/>Knowledge Bases"]
        A4["Third-party AI APIs<br/>External Services"]
        A5["Model Artifacts<br/>Weights & Configs"]
        A6["Training Data Sources<br/>Datasets"]
    end
    
    subgraph "Security Controls"
        SC1["Component Verification<br/>Provenance & Integrity"]
        SC2["Vulnerability Scanning<br/>Continuous Monitoring"]
        SC3["Reputation Analysis<br/>Provider Assessment"]
        SC4["Compliance Verification<br/>Regulatory Requirements"]
    end
    
    subgraph "GitHub Advanced Security"
        GH1["Secret Scanning<br/>Credential Detection"]
        GH2["Dependency Scanning<br/>Vulnerability Assessment"]
        GH3["CodeQL Analysis<br/>Security Issues"]
        GH4["Supply Chain Insights<br/>Health Monitoring"]
    end
    
    T1 --> SC1
    T2 --> SC1
    T3 --> SC1
    T4 --> SC1
    A1 --> SC1
    A2 --> SC1
    A3 --> SC1
    A4 --> SC1
    A5 --> SC1
    A6 --> SC1
    
    SC1 --> SC2
    SC2 --> SC3
    SC3 --> SC4
    
    SC2 --> GH1
    SC2 --> GH2
    SC2 --> GH3
    SC2 --> GH4
```

**Sources:** [02-Security/README.md:256-323](), [02-Security/mcp-security-controls-2025.md:273-313]()

### Supply Chain Security Strategy

The comprehensive security strategy includes:

**Component Verification & Trust:**
- Provenance validation for all AI components
- Security assessment of models and data sources
- Reputation analysis of AI service providers
- Compliance verification against organizational requirements

**Continuous Monitoring & Response:**
- Dependency scanning for vulnerabilities
- Model behavior monitoring for anomalies
- Service health tracking for external APIs
- Threat intelligence integration for AI-specific risks

**Microsoft Tools Integration:**
- GitHub Advanced Security for automated scanning
- Azure DevOps pipeline security checks
- Policy enforcement for AI component deployment

**Sources:** [02-Security/README.md:277-323](), [02-Security/mcp-best-practices.md:78-86]()

## Foundation Security Practices

### Core Security Fundamentals

MCP implementations inherit and build upon organizational security posture:

| Category | Controls | Implementation Areas |
|----------|----------|---------------------|
| **Secure Development** | OWASP Top 10 compliance, AI-specific protections (OWASP LLM Top 10), Input validation | [02-Security/README.md:330-337]() |
| **Infrastructure Hardening** | MFA, Patch management, Identity provider integration, Network segmentation | [02-Security/README.md:338-344]() |
| **Security Monitoring** | SIEM integration, Behavioral analytics, Threat intelligence, Incident response | [02-Security/README.md:345-351]() |
| **Zero Trust Architecture** | Never trust/always verify, Micro-segmentation, Identity-centric security, Continuous risk assessment | [02-Security/README.md:352-358]() |

**Sources:** [02-Security/README.md:325-375](), [02-Security/mcp-best-practices.md:88-103]()

### Enterprise Integration Patterns

**Microsoft Security Ecosystem:**
- Microsoft Defender for Cloud: Cloud security posture management
- Azure Sentinel: SIEM and SOAR capabilities
- Microsoft Entra ID: Enterprise identity and access management
- Azure Key Vault: Centralized secrets management with HSM backing
- Microsoft Purview: Data governance and compliance

**Compliance & Governance:**
- Regulatory alignment (GDPR, HIPAA, SOC 2)
- Data classification and handling
- Audit trails for compliance
- Privacy-by-design principles
- Formal change management processes

**Sources:** [02-Security/README.md:360-375](), [02-Security/mcp-best-practices.md:142-148]()

## Security Implementation Across Languages

The repository demonstrates security patterns across six programming languages:

### Language-Specific Security References

**C# (.NET) Implementations:**
- McpServer class security patterns: Referenced in Module 03-04
- Azure Key Vault integration: [02-Security/mcp-security-controls-2025.md:562-577]()
- Token validation: [02-Security/mcp-security-best-practices-2025.md:33-39]()

**Java (Spring) Implementations:**
- @Tool annotation security: Referenced in Module 03-04
- Spring Security patterns: [02-Security/mcp-security-controls-2025.md:235-246]()
- WebFlux SSE transport security: Referenced in Java Container App examples

**Python Implementations:**
- FastMCP security patterns: Referenced in Module 03-04
- Starlette middleware authentication: [changelog.md:45-50]()
- Azure SDK security: [05-AdvancedTopics/mcp-transport/README.md:210-262]()

**TypeScript/JavaScript Implementations:**
- Express middleware authentication: [changelog.md:45-50]()
- StdioServerTransport security: Referenced in Module 03
- Event-driven security patterns: [05-AdvancedTopics/mcp-transport/README.md:146-206]()

**Sources:** [changelog.md:38-51](), [02-Security/mcp-security-controls-2025.md:1-422]()

## Security Validation & Monitoring

### Comprehensive Security Architecture

The security validation architecture provides continuous assessment:

```mermaid
graph TB
    subgraph "Security Testing"
        ST1["Automated Security Testing<br/>CI/CD Integration"]
        ST2["Vulnerability Management<br/>Dependency Scanning"]
        ST3["Penetration Testing<br/>MCP-Specific Assessments"]
        ST4["Security Code Reviews<br/>Mandatory Reviews"]
    end
    
    subgraph "Monitoring Infrastructure"
        M1["Structured Audit Logging<br/>All MCP Operations"]
        M2["Real-time Security Monitoring<br/>SIEM with AI Analytics"]
        M3["Behavioral Analytics<br/>Anomaly Detection"]
        M4["Threat Intelligence<br/>IOC Integration"]
    end
    
    subgraph "Incident Response"
        IR1["Automated Response<br/>Threat Containment"]
        IR2["Credential Rotation<br/>Token/Key Refresh"]
        IR3["Service Isolation<br/>Network Segmentation"]
        IR4["Forensic Capabilities<br/>Investigation Support"]
    end
    
    subgraph "Compliance & Reporting"
        C1["Audit Trail Preservation<br/>Immutable Logging"]
        C2["Evidence Collection<br/>Automated Gathering"]
        C3["Timeline Reconstruction<br/>Event Sequencing"]
        C4["Impact Assessment<br/>Compromise Evaluation"]
    end
    
    ST1 --> M1
    ST2 --> M1
    ST3 --> M1
    ST4 --> M1
    
    M1 --> M2
    M2 --> M3
    M3 --> M4
    
    M4 --> IR1
    M4 --> IR2
    M4 --> IR3
    M4 --> IR4
    
    IR1 --> C1
    IR2 --> C2
    IR3 --> C3
    IR4 --> C4
```

**Sources:** [02-Security/mcp-best-practices.md:71-77](), [02-Security/mcp-security-controls-2025.md:314-382]()

### Continuous Security Evolution

The security architecture emphasizes adaptive practices:

**Staying Current:**
- MCP specification monitoring for security updates
- Threat intelligence subscription for AI-specific vulnerabilities
- Community engagement in security working groups
- Quarterly security posture assessments

**Contributing to Security:**
- Security research participation
- Best practice sharing with community
- Standard development involvement
- Security tool development for ecosystem

**Sources:** [02-Security/mcp-best-practices.md:161-173](), [02-Security/mcp-security-best-practices-2025.md:163-172]()

## Key Security Takeaways

The MCP security architecture implements these fundamental principles:

1. **Layered Security Approach**: Combines foundational practices with AI-specific controls
2. **External Identity Providers**: Mandatory use of established identity providers (Microsoft Entra ID)
3. **Token Security**: Strict validation and prohibition of token passthrough
4. **AI Attack Prevention**: Microsoft Prompt Shields and Azure Content Safety integration
5. **Session Security**: Cryptographic session IDs with user binding
6. **OAuth Security**: PKCE implementation with explicit consent
7. **Supply Chain Security**: Comprehensive verification of all AI ecosystem components
8. **Continuous Evolution**: Adaptive security practices aligned with evolving specifications
9. **Microsoft Integration**: Leverages comprehensive security ecosystem
10. **Defense-in-Depth**: Multiple overlapping layers provide comprehensive protection

**Sources:** [02-Security/README.md:377-398](), [02-Security/mcp-security-best-practices-2025.md:1-199]()

## Related Documentation

For detailed information on specific security topics, refer to these sub-pages:

- **[AI-Specific Security Threats](#5.1)**: Detailed analysis of prompt injection, tool poisoning, and other AI attack vectors
- **[Authentication and Authorization](#5.2)**: Implementation patterns for external identity providers and token management
- **[Microsoft Security Ecosystem](#5.3)**: Integration guides for Prompt Shields, Azure Content Safety, and enterprise security services
- **[Security Best Practices (2025)](#5.4)**: Current security standards and mandatory requirements based on MCP Specification 2025-11-25
- **[Row-Level Security and Multi-tenancy](#5.5)**: Enterprise security patterns for data isolation and multi-tenant architectures

**Additional Security Resources:**
- [MCP Specification 2025-11-25](https://spec.modelcontextprotocol.io/specification/2025-11-25/)
- [MCP Security Best Practices](https://modelcontextprotocol.io/specification/2025-11-25/basic/security_best_practices)
- [MCP Authorization Specification](https://modelcontextprotocol.io/specification/2025-11-25/basic/authorization)

**Sources:** [02-Security/README.md:399-443](), [02-Security/mcp-best-practices.md:110-159]()

---

