<!-- source: DeepWiki mcp.deepwiki.com · repo punkpeye/awesome-mcp-servers · extra page Biology & Medicine · fetched 2026-11-19 -->

# Biology & Medicine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-ja.md](README-ja.md)
- [README-zh.md](README-zh.md)
- [README.md](README.md)

</details>



## Purpose and Scope

This section documents MCP servers that provide AI models with access to biomedical and bioinformatics resources. These servers enable natural language interaction with genomics databases, clinical trial registries, healthcare interoperability standards, medical literature, and personal health data. The servers transform complex biomedical APIs and datasets into tool calls that AI assistants can invoke to answer questions about genetics, diseases, drug interactions, clinical data, and longevity research.

For general search capabilities across academic papers including biomedical literature, see [Search & Data Extraction](#3.5.2). For data analysis and visualization of biological datasets, see [Data Science Tools](#3.4).

## Server Categories

The Biology & Medicine domain encompasses four primary server categories, each addressing distinct aspects of biomedical data access:

### Genomics & Bioinformatics Servers

These servers provide programmatic access to genomic databases and computational biology tools:

- `onekgp-mcp`: Interfaces with the 1000 Genomes Project dataset for population genetics queries
- `ucsc-genome-mcp`: Accesses UCSC Genome Browser API for genome assemblies and chromosome data
- `biothings-mcp`: Aggregates multiple bioinformatics APIs (genes, variants, drugs, taxonomy)
- `gget-mcp`: Wraps the `gget` Python library for streamlined genomics queries

**Genomics Server Architecture**

```mermaid
graph TB
    subgraph "AI Client Layer"
        Claude["Claude Desktop"]
        GenAI["Generic MCP Client"]
    end
    
    subgraph "MCP Server Layer"
        OnekGP["onekgp-mcp<br/>(Java)"]
        UCSCGenome["ucsc-genome-mcp<br/>(Python)"]
        BioThings["biothings-mcp<br/>(Python)"]
        GGet["gget-mcp<br/>(Python)"]
    end
    
    subgraph "External Data Sources"
        OneKG["1000 Genomes Project<br/>API"]
        UCSC["UCSC Genome Browser<br/>REST API"]
        BioThingsAPI["BioThings APIs<br/>(MyGene, MyVariant)"]
        GGetLib["gget Library<br/>(NCBI, Ensembl)"]
    end
    
    Claude --> OnekGP
    GenAI --> UCSCGenome
    GenAI --> BioThings
    GenAI --> GGet
    
    OnekGP --> OneKG
    UCSCGenome --> UCSC
    BioThings --> BioThingsAPI
    GGet --> GGetLib
```

Sources: [README.md:195-209]()

### Clinical & Healthcare Standards Servers

These servers implement healthcare interoperability standards and electronic health record (EHR) access:

- `fhir-mcp-server` (two implementations: `the-momentum` and `wso2`): Fast Healthcare Interoperability Resources (FHIR) API integration with SMART-on-FHIR authentication
- `omop_mcp`: Maps clinical terminology to OMOP Common Data Model concepts using LLMs
- `medical-mcp`: Provides access to medical information databases, drug interactions, and clinical guidelines

**FHIR Integration Pattern**

```mermaid
graph LR
    subgraph "MCP Client"
        AI["AI Assistant"]
    end
    
    subgraph "MCP Server Layer"
        FHIRServer1["the-momentum/<br/>fhir-mcp-server"]
        FHIRServer2["wso2/<br/>fhir-mcp-server"]
    end
    
    subgraph "Authentication"
        SMART["SMART-on-FHIR<br/>OAuth2"]
    end
    
    subgraph "FHIR Server"
        FHIREndpoint["FHIR REST API"]
        Resources["Resources:<br/>Patient, Observation,<br/>Condition, Medication"]
    end
    
    AI -->|"Natural language query"| FHIRServer1
    AI -->|"Natural language query"| FHIRServer2
    FHIRServer1 --> SMART
    FHIRServer2 --> SMART
    SMART --> FHIREndpoint
    FHIREndpoint --> Resources
```

Sources: [README.md:204-206]()

### Biomedical Research & Literature Servers

These servers connect AI models to scientific literature and clinical research databases:

- `biomcp`: Integrates PubMed, ClinicalTrials.gov, and MyVariant.info for comprehensive biomedical research access
- `opengenes-mcp`: Official OpenGenes project server for aging and longevity research queries
- `synergy-age-mcp`: Official SynergyAge database for synergistic and antagonistic genetic interactions in longevity

**Biomedical Research Data Flow**

```mermaid
sequenceDiagram
    participant AI as AI Assistant
    participant BiomCP as biomcp Server
    participant PubMed as PubMed API
    participant ClinTrials as ClinicalTrials.gov API
    participant MyVariant as MyVariant.info API
    
    AI->>BiomCP: Search for disease research
    BiomCP->>PubMed: Query articles
    PubMed-->>BiomCP: Article metadata + abstracts
    BiomCP->>ClinTrials: Search active trials
    ClinTrials-->>BiomCP: Trial information
    BiomCP->>MyVariant: Query genetic variants
    MyVariant-->>BiomCP: Variant annotations
    BiomCP-->>AI: Aggregated results
```

Sources: [README.md:198-203]()

### Personal Health Data Servers

These servers provide access to individual health tracking data:

- `apple-health-mcp-server`: Exports and analyzes data from Apple Health with built-in analytics
- Personal health tracking integration with privacy-first local access

## Implementation Technologies

### Language Distribution

| Language | Servers | Examples |
|----------|---------|----------|
| Python | 8 | `biomcp`, `gget-mcp`, `fhir-mcp-server`, `biothings-mcp`, `omop_mcp` |
| Java | 1 | `onekgp-mcp` |
| TypeScript | 1 | `medical-mcp` |

Sources: [README.md:195-209]()

### Deployment Scopes

The Biology & Medicine servers follow distinct deployment patterns based on data sensitivity:

**Cloud-Based Servers** (☁️): Query public biomedical databases and APIs
- `biomcp`, `biothings-mcp`, `opengenes-mcp`, `synergy-age-mcp`
- Access public research data without local installation requirements

**Local-First Servers** (🏠): Process sensitive health data locally
- `apple-health-mcp-server`, `omop_mcp`, `fhir-mcp-server`
- Maintain patient privacy by keeping data on local systems

**Hybrid Servers** (☁️ 🏠): Support both cloud APIs and local data processing
- `gget-mcp`, `biothings-mcp`, `fhir-mcp-server`
- Enable flexible deployment based on security requirements

## Common Integration Patterns

### Tool-Based API Wrapper Pattern

Most biology servers implement a consistent pattern for wrapping biomedical APIs:

```mermaid
graph TD
    subgraph "Tool Definition Layer"
        SearchTool["search_pubmed tool"]
        QueryTool["query_variants tool"]
        TrialsTool["search_trials tool"]
    end
    
    subgraph "Transformation Layer"
        Parser["Parse AI Parameters"]
        Builder["Build API Query"]
        Formatter["Format Response"]
    end
    
    subgraph "External API Layer"
        PubMedAPI["PubMed E-utilities"]
        VariantAPI["MyVariant.info"]
        TrialsAPI["ClinicalTrials.gov"]
    end
    
    SearchTool --> Parser
    QueryTool --> Parser
    TrialsTool --> Parser
    
    Parser --> Builder
    Builder --> PubMedAPI
    Builder --> VariantAPI
    Builder --> TrialsAPI
    
    PubMedAPI --> Formatter
    VariantAPI --> Formatter
    TrialsAPI --> Formatter
```

This pattern enables natural language queries like "Find recent trials for Alzheimer's disease" to be translated into structured API calls.

Sources: [README.md:198]()

### FHIR Resource Access Pattern

FHIR servers implement standardized healthcare resource access:

```mermaid
graph TB
    subgraph "MCP Tools"
        SearchPatients["search_patients"]
        ReadObservation["read_observation"]
        CreateCondition["create_condition"]
        UpdateMedication["update_medication"]
    end
    
    subgraph "FHIR Operations"
        Search["FHIR Search"]
        Read["FHIR Read"]
        Create["FHIR Create"]
        Update["FHIR Update"]
    end
    
    subgraph "FHIR Resources"
        Patient["Patient"]
        Observation["Observation"]
        Condition["Condition"]
        Medication["Medication"]
    end
    
    SearchPatients --> Search
    ReadObservation --> Read
    CreateCondition --> Create
    UpdateMedication --> Update
    
    Search --> Patient
    Read --> Observation
    Create --> Condition
    Update --> Medication
```

Both `the-momentum/fhir-mcp-server` and `wso2/fhir-mcp-server` implement this pattern with SMART-on-FHIR authentication.

Sources: [README.md:204-206]()

## Security and Privacy Considerations

### Authentication Mechanisms

Biology & Medicine servers implement multiple authentication strategies based on data sensitivity:

| Server | Auth Method | Rationale |
|--------|-------------|-----------|
| `fhir-mcp-server` | SMART-on-FHIR OAuth2 | Healthcare standard for EHR access |
| `biomcp` | API keys | Rate limiting for public research APIs |
| `apple-health-mcp-server` | Local file access | Privacy-first for personal health data |
| `omop_mcp` | LLM-based mapping | No external authentication required |

### Data Privacy Patterns

**Local-First Health Data** (🏠):
- `apple-health-mcp-server` processes exported Apple Health data without cloud transmission
- Data remains on user's device throughout analysis
- Analytics computed locally using Python data science libraries

**Query-Only Public Data** (☁️):
- `biomcp`, `biothings-mcp` query public databases with no personal data transmission
- Read-only access prevents data modification
- API rate limiting prevents abuse

**HIPAA-Compliant Integration** (☁️ 🏠):
- `fhir-mcp-server` supports SMART-on-FHIR for compliant healthcare data access
- OAuth2 scopes limit access to authorized resources
- Audit logging tracks all data access

Sources: [README.md:204-208]()

## Longevity Research Specialization

The repository includes official MCP servers from the longevity-genie project:

**Longevity Research Server Ecosystem**

```mermaid
graph TB
    subgraph "longevity-genie Project"
        OpenGenes["opengenes-mcp<br/>(Official 🎖️)"]
        SynergyAge["synergy-age-mcp<br/>(Official 🎖️)"]
        BioThings["biothings-mcp"]
        GGet["gget-mcp"]
    end
    
    subgraph "Data Sources"
        OpenGenesDB["OpenGenes Database<br/>Aging & Longevity Genes"]
        SynergyDB["SynergyAge Database<br/>Genetic Interactions"]
        BioThingsAPIs["BioThings APIs<br/>Genes, Variants, Drugs"]
        NCBIEnsembl["NCBI, Ensembl<br/>Genomic Data"]
    end
    
    OpenGenes --> OpenGenesDB
    SynergyAge --> SynergyDB
    BioThings --> BioThingsAPIs
    GGet --> NCBIEnsembl
```

These servers enable AI assistants to:
- Query databases of genes associated with aging and lifespan extension
- Analyze synergistic and antagonistic gene interactions
- Cross-reference with broader genomic databases
- Support aging research hypothesis generation

Sources: [README.md:201-203]()

## Clinical Terminology Standardization

The `omop_mcp` server provides a unique capability: LLM-powered mapping of clinical terminology to OMOP CDM concepts.

**OMOP Concept Mapping Flow**

```mermaid
sequenceDiagram
    participant AI as AI Assistant
    participant OMOP as omop_mcp Server
    participant LLM as LLM Engine
    participant Vocab as OMOP Vocabulary
    
    AI->>OMOP: Map "heart attack" to standard concept
    OMOP->>LLM: Request concept mapping
    LLM->>Vocab: Query OMOP vocabulary
    Vocab-->>LLM: Candidate concepts
    LLM->>LLM: Semantic matching
    LLM-->>OMOP: Concept ID + metadata
    OMOP-->>AI: OMOP concept: 4329847<br/>"Myocardial infarction"
```

This enables:
- Converting natural language medical terms to standardized OMOP concepts
- Healthcare data interoperability across systems
- Consistent terminology for clinical data analysis

Sources: [README.md:208]()

## Use Case Examples

### Genomics Research Query

An AI assistant using `biomcp` and `biothings-mcp` can answer: "What genetic variants are associated with BRCA1 mutations and what clinical trials are recruiting?"

**Query Flow**:
1. `biothings-mcp` queries MyVariant.info for BRCA1 variants
2. `biomcp` searches ClinicalTrials.gov for active BRCA1 trials
3. `biomcp` retrieves relevant PubMed literature
4. Results aggregated and presented in natural language

### Patient History Analysis

Using `fhir-mcp-server`, an AI can query: "Summarize this patient's diabetes management over the last year."

**FHIR Resource Access**:
1. Search Patient resources by identifier
2. Read Observation resources (glucose levels)
3. Read Medication resources (diabetes drugs)
4. Read Condition resources (diabetes diagnosis)
5. Synthesize temporal analysis

### Personal Health Insights

With `apple-health-mcp-server`, queries like "How has my sleep quality correlated with exercise?" become possible:

**Local Data Analysis**:
1. Export Apple Health data to local filesystem
2. Server loads sleep and activity data
3. Built-in analytics compute correlations
4. Results presented with statistical significance

Sources: [README.md:198-209]()

## Platform Support

Biology & Medicine servers demonstrate broad platform compatibility:

| Platform | Supported Servers | Notes |
|----------|-------------------|-------|
| macOS 🍎 | `apple-health-mcp-server` | Apple Health exclusive |
| Windows 🪟 | `biomcp`, `fhir-mcp-server`, `omop_mcp` | Standard Python/Java support |
| Linux 🐧 | All servers | Preferred for server deployments |

The majority of servers are platform-agnostic, with only `apple-health-mcp-server` requiring macOS due to its dependency on Apple's Health app data format.

Sources: [README.md:207]()

## Future Directions

The Biology & Medicine server category represents one of the most specialized domains in the MCP ecosystem. Trends indicate expansion toward:

- **Multi-omics Integration**: Combining genomics, proteomics, and metabolomics data
- **Real-time Clinical Decision Support**: FHIR servers with embedded clinical guidelines
- **Federated Learning**: Privacy-preserving analysis across distributed health datasets
- **Wearable Device Integration**: Beyond Apple Health to Fitbit, Garmin, Oura Ring
- **Drug Discovery Workflows**: Integration with chemical databases and molecular modeling tools

The official involvement of projects like `longevity-genie` (🎖️) signals growing adoption of MCP for serious biomedical research applications beyond consumer use cases.

Sources: [README.md:195-209]()

---

