<!-- source: DeepWiki mcp.deepwiki.com · repo cporter202/API-mega-list · page 9 AI & Intelligence APIs · fetched 2026-11-17 -->

# AI & Intelligence APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents-apis-697/README.md](agents-apis-697/README.md)
- [ai-apis-1208/README.md](ai-apis-1208/README.md)

</details>



## Purpose and Scope

This document covers the AI & Intelligence domain of the API Mega List, which encompasses nearly 2,000 APIs designed for artificial intelligence, machine learning, and autonomous agent operations. The domain is divided into two complementary categories:

- **AI APIs** (1,208 APIs): Tools for content generation, image processing, text analysis, LLM integration, and AI-powered data transformation
- **Agents APIs** (697 APIs): Autonomous systems for data collection, AI-powered research, automated decision-making, and intelligent workflow execution

For web scraping and data extraction tools that don't use AI/ML, see [Automation APIs](#4). For AI-specific integration protocols, see [MCP Servers APIs](#13.3). For business intelligence tools that may use AI features, see [Business Intelligence APIs](#10).

**Sources:** [README.md:1-18](), [ai-apis-1208/README.md:1-10](), [agents-apis-697/README.md:1-10]()

## Category Breakdown

### Overview of AI & Intelligence Categories

```mermaid
graph TB
    subgraph "AI & Intelligence Domain"
        AI["AI APIs<br/>1,208 APIs<br/>Content & Analysis"]
        AGENTS["Agents APIs<br/>697 APIs<br/>Autonomous Systems"]
    end
    
    subgraph "AI API Capabilities"
        AI_CONTENT["Content Generation<br/>Text, Images, Videos"]
        AI_PROCESS["Data Processing<br/>NLP, Vision, Audio"]
        AI_LLM["LLM Integration<br/>GPT, Claude, Gemini"]
        AI_ANALYSIS["Analysis Tools<br/>Sentiment, Classification"]
    end
    
    subgraph "Agent API Capabilities"
        AGENT_AUTO["Autonomous Collection<br/>Smart Scrapers"]
        AGENT_RESEARCH["AI Research<br/>Multi-source Analysis"]
        AGENT_DECIDE["Decision Making<br/>Scoring, Ranking"]
        AGENT_WORKFLOW["Workflow Automation<br/>Task Orchestration"]
    end
    
    AI --> AI_CONTENT
    AI --> AI_PROCESS
    AI --> AI_LLM
    AI --> AI_ANALYSIS
    
    AGENTS --> AGENT_AUTO
    AGENTS --> AGENT_RESEARCH
    AGENTS --> AGENT_DECIDE
    AGENTS --> AGENT_WORKFLOW
    
    CATALOG["API Mega List<br/>10,498 Total APIs"]
    CATALOG --> AI
    CATALOG --> AGENTS
```

**AI APIs vs. Agents APIs:**

| Aspect | AI APIs | Agents APIs |
|--------|---------|-------------|
| **Primary Function** | Direct AI model access and data transformation | Autonomous multi-step workflows with decision-making |
| **Interaction Model** | Request/response, single operation | Goal-oriented, multi-step execution |
| **Common Inputs** | Text prompts, images, structured data | High-level objectives, search criteria |
| **Common Outputs** | Generated content, classifications, embeddings | Aggregated results, ranked recommendations, reports |
| **Example Use Cases** | Image generation, text summarization, translation | Lead qualification, content research, competitor analysis |

**Sources:** [ai-apis-1208/README.md:1-1208](), [agents-apis-697/README.md:1-697]()

### AI APIs Category Detail

The AI APIs category includes 1,208 tools organized by functionality:

```mermaid
graph LR
    subgraph "AI APIs - 1,208 Total"
        CONTENT["Content Creation<br/>Text, Image, Video<br/>Audio Generation"]
        NLP["Natural Language<br/>Processing<br/>Translation, Summarization"]
        VISION["Computer Vision<br/>Image Analysis<br/>OCR, Face Detection"]
        LLM["LLM Integration<br/>ChatGPT, Claude<br/>Gemini, Mistral"]
        DOCUMENT["Document Processing<br/>PDF, DOCX, HTML<br/>Extraction & Analysis"]
        AUDIO["Audio Processing<br/>Transcription<br/>Voice Synthesis"]
    end
    
    CONTENT -->|"ai-content-writer<br/>ai-art-generator<br/>ai-banner-generator"| EXAMPLES1["Example Actors"]
    NLP -->|"ai-text-summarizer<br/>ai-translator<br/>ai-content-detector"| EXAMPLES2["Example Actors"]
    VISION -->|"analyze-image<br/>face-swap<br/>ai-vision-scraper"| EXAMPLES3["Example Actors"]
    LLM -->|"extended-gpt-scraper<br/>gemini-ai-scraper<br/>chatgpt-prompt-actor"| EXAMPLES4["Example Actors"]
```

**Common patterns in AI APIs:**
- **Text-to-X generation**: Text prompts converted to images, videos, audio, or documents
- **Data transformation**: Unstructured content converted to structured formats
- **Analysis & classification**: Content categorization, sentiment analysis, entity extraction
- **Enhancement**: Image upscaling, content optimization, quality improvement
- **Integration wrappers**: Standardized access to third-party AI services (OpenAI, Anthropic, Google)

**Sources:** [ai-apis-1208/README.md:11-1208]()

### Agents APIs Category Detail

The Agents APIs category includes 697 autonomous workflow systems:

```mermaid
graph LR
    subgraph "Agents APIs - 697 Total"
        RESEARCH["Research Agents<br/>Company Analysis<br/>Market Intelligence"]
        LEAD["Lead Generation<br/>Qualification<br/>Scoring & Ranking"]
        CONTENT_AGENT["Content Agents<br/>Multi-source<br/>Aggregation"]
        MONITOR["Monitoring Agents<br/>News Tracking<br/>Trend Detection"]
        DECISION["Decision Agents<br/>Recommendation<br/>Optimization"]
    end
    
    RESEARCH -->|"ai-company-researcher<br/>competitive-intelligence-agent<br/>company-research-analysis-agent"| EXAMPLES1["Example Actors"]
    LEAD -->|"ai-lead-qualifier<br/>ai-product-recommendation-agent<br/>decision-maker-extractor"| EXAMPLES2["Example Actors"]
    CONTENT_AGENT -->|"ai-newsletter-agent<br/>content-blueprint-ai<br/>ai-content-curator"| EXAMPLES3["Example Actors"]
    MONITOR -->|"ai-finance-monitoring-agent<br/>ai-hype-tracker<br/>funding-intel"| EXAMPLES4["Example Actors"]
```

**Common patterns in Agent APIs:**
- **Multi-stage processing**: Agents execute multiple steps (search → scrape → analyze → rank)
- **Context accumulation**: Results from earlier steps inform later decisions
- **Quality scoring**: AI-powered ranking and filtering of results
- **Report generation**: Structured output with analysis and recommendations
- **Autonomous refinement**: Agents adjust strategies based on intermediate results

**Sources:** [agents-apis-697/README.md:11-697]()

## Documentation Structure

### File Organization

```mermaid
graph TB
    ROOT["Repository Root"]
    
    subgraph "AI & Intelligence Categories"
        AI_DIR["ai-apis-1208/"]
        AGENTS_DIR["agents-apis-697/"]
    end
    
    subgraph "AI APIs Directory"
        AI_README["README.md<br/>1,208 API listings<br/>Markdown table format"]
    end
    
    subgraph "Agents APIs Directory"
        AGENTS_README["README.md<br/>697 API listings<br/>Markdown table format"]
    end
    
    subgraph "Generation System"
        ACTORS_JSON["apify_actors.json<br/>Raw API metadata<br/>10,577 actors"]
        GEN_SCRIPT["generate_readme_clean.js<br/>Category assignment<br/>Markdown generation"]
    end
    
    ROOT --> AI_DIR
    ROOT --> AGENTS_DIR
    ROOT --> ACTORS_JSON
    ROOT --> GEN_SCRIPT
    
    AI_DIR --> AI_README
    AGENTS_DIR --> AGENTS_README
    
    ACTORS_JSON -->|"Filter by category"| GEN_SCRIPT
    GEN_SCRIPT -->|"Generate"| AI_README
    GEN_SCRIPT -->|"Generate"| AGENTS_README
```

Both category README files follow the same structure:
- Header with category name and back-link to main catalog
- Count of APIs in the category
- Markdown table with two columns: "API Name" and "Description"
- Each row contains an API name (with Apify platform link) and description

**Sources:** [ai-apis-1208/README.md:1-10](), [agents-apis-697/README.md:1-10](), [generate_readme_clean.js]()

### Category Assignment Logic

The documentation generation system categorizes APIs based on metadata from the Apify platform:

```mermaid
sequenceDiagram
    participant JSON as apify_actors.json
    participant GEN as generate_readme_clean.js
    participant AI_CAT as ai-apis-1208/
    participant AGENT_CAT as agents-apis-697/

    JSON->>GEN: Load 10,577 actors
    GEN->>GEN: Filter test actors
    
    loop For each actor
        GEN->>GEN: Check actor.categories[]
        alt Contains "AI"
            GEN->>AI_CAT: Add to AI APIs list
        else Contains "AGENTS"
            GEN->>AGENT_CAT: Add to Agents APIs list
        end
    end
    
    GEN->>AI_CAT: Generate README.md<br/>Sort alphabetically<br/>Format as table
    GEN->>AGENT_CAT: Generate README.md<br/>Sort alphabetically<br/>Format as table
    
    Note over GEN,AGENT_CAT: Actors can appear in<br/>multiple categories
```

**Key categorization criteria:**
- APIs are assigned based on `categories` array in actor metadata
- AI category includes: content generation, NLP, computer vision, LLM integration
- Agents category includes: autonomous workflows, multi-step analysis, decision systems
- Actors can appear in both categories if they have hybrid functionality

**Sources:** [generate_readme_clean.js](), [apify_actors.json]()

## Common Capabilities and Patterns

### AI API Capability Matrix

```mermaid
graph TB
    subgraph "Input Types"
        IN_TEXT["Text/Prompts"]
        IN_IMAGE["Images"]
        IN_DOC["Documents"]
        IN_AUDIO["Audio/Video"]
        IN_URL["URLs/Web Pages"]
    end
    
    subgraph "Processing Types"
        PROC_GEN["Generation"]
        PROC_ANALYSIS["Analysis"]
        PROC_TRANSFORM["Transformation"]
        PROC_EXTRACT["Extraction"]
    end
    
    subgraph "Output Types"
        OUT_TEXT["Generated Text"]
        OUT_IMAGE["Generated Images"]
        OUT_DATA["Structured Data"]
        OUT_REPORT["Reports/Documents"]
        OUT_MEDIA["Audio/Video"]
    end
    
    IN_TEXT --> PROC_GEN
    IN_TEXT --> PROC_ANALYSIS
    IN_IMAGE --> PROC_ANALYSIS
    IN_IMAGE --> PROC_TRANSFORM
    IN_DOC --> PROC_EXTRACT
    IN_AUDIO --> PROC_EXTRACT
    IN_URL --> PROC_EXTRACT
    
    PROC_GEN --> OUT_TEXT
    PROC_GEN --> OUT_IMAGE
    PROC_GEN --> OUT_MEDIA
    PROC_ANALYSIS --> OUT_DATA
    PROC_TRANSFORM --> OUT_IMAGE
    PROC_EXTRACT --> OUT_DATA
    PROC_EXTRACT --> OUT_TEXT
```

**Examples by capability:**

| Capability | Input | Processing | Output | Example Actors |
|------------|-------|------------|--------|----------------|
| **Content Generation** | Text prompt | LLM generation | Articles, posts, emails | `ai-content-writer`, `linkedin-posts-generator`, `email-campaign-creator` |
| **Image Creation** | Text prompt | Diffusion models | Images, graphics | `ai-art-generator`, `ai-banner-generator`, `craiyon-ai-image-creator` |
| **Document Analysis** | PDF/DOCX files | NLP extraction | Structured data | `ai-document-assistant`, `pdf-to-markdown`, `doc-to-markdown` |
| **Text Analysis** | Text content | Classification/NER | Labels, entities, sentiment | `ai-text-analyzer`, `ai-content-detector`, `sentiment-analyzer` |
| **Vision Processing** | Images | Computer vision | Descriptions, objects, faces | `analyze-image`, `face-recognition-api`, `ai-vision-scraper` |
| **Audio Transcription** | Audio/video files | Speech-to-text | Transcripts, subtitles | `audio-transcriber`, `youtube-transcript-scraper`, `tiktok-video-transcriber` |

**Sources:** [ai-apis-1208/README.md:11-1208]()

### Agent Workflow Patterns

Agent APIs follow autonomous, multi-step execution patterns:

```mermaid
stateDiagram-v2
    [*] --> Input
    Input --> Discovery: User query/criteria
    Discovery --> Collection: Search & identify sources
    Collection --> Enrichment: Scrape detailed data
    Enrichment --> Analysis: AI-powered evaluation
    Analysis --> Ranking: Score & prioritize
    Ranking --> Reporting: Generate structured output
    Reporting --> [*]
    
    note right of Discovery
        Agent searches multiple sources
        Examples: Google, LinkedIn, news sites
    end note
    
    note right of Analysis
        LLM-powered analysis
        Sentiment, relevance, quality scoring
    end note
    
    note right of Reporting
        Multi-format output
        JSON, PDF, HTML, Markdown
    end note
```

**Common agent workflow stages:**

1. **Input Processing**: Parse user query, extract criteria, set parameters
2. **Discovery**: Identify relevant data sources and search strategies
3. **Collection**: Execute searches, scrape data from multiple sources
4. **Enrichment**: Gather additional details (emails, contacts, social profiles)
5. **Analysis**: Apply AI models for classification, sentiment, quality assessment
6. **Ranking**: Score results by relevance, quality, or custom criteria
7. **Reporting**: Generate structured output with insights and recommendations

**Example agent workflows:**

| Agent Type | Discovery | Collection | Analysis | Output |
|------------|-----------|------------|----------|--------|
| **Company Research** | Google search + LinkedIn | Company websites, news, funding data | AI-powered SWOT, competitive positioning | Comprehensive company report |
| **Lead Generation** | LinkedIn, Google Maps | Contact details, business info | Lead scoring (A-F), qualification | Ranked lead list with scores |
| **Job Search** | LinkedIn Jobs, Indeed | Job listings, company data | Resume matching, relevance scoring | Prioritized job opportunities |
| **Content Curation** | RSS feeds, social media | Articles, posts, trends | Topic extraction, sentiment analysis | Newsletter or report |
| **Product Research** | E-commerce sites, reviews | Product details, pricing, ratings | Quality scoring, comparison | Product recommendations |

**Sources:** [agents-apis-697/README.md:11-697]()

## Integration Patterns

### LLM Provider Integration

AI APIs in the catalog integrate with major LLM providers:

```mermaid
graph TB
    subgraph "API Actors"
        GPT_ACTORS["OpenAI Integration<br/>extended-gpt-scraper<br/>chatgpt-prompt-actor<br/>dall-e-2-image-generation"]
        CLAUDE_ACTORS["Anthropic Integration<br/>ai-web-agent<br/>claude-based-agents"]
        GEMINI_ACTORS["Google Integration<br/>gemini-ai-scraper<br/>google-search-enhancer"]
        MISTRAL_ACTORS["Mistral Integration<br/>ai-powered-scraper<br/>findify-best"]
    end
    
    subgraph "LLM Providers"
        OPENAI["OpenAI API<br/>GPT-4, GPT-3.5<br/>DALL-E, Whisper"]
        ANTHROPIC["Anthropic API<br/>Claude 3.5<br/>Claude 3 Opus"]
        GOOGLE["Google AI<br/>Gemini Pro<br/>Gemini Vision"]
        MISTRAL["Mistral AI<br/>Mistral Large<br/>Mistral Small"]
    end
    
    GPT_ACTORS -->|"API Key"| OPENAI
    CLAUDE_ACTORS -->|"API Key"| ANTHROPIC
    GEMINI_ACTORS -->|"API Key"| GOOGLE
    MISTRAL_ACTORS -->|"API Key"| MISTRAL
    
    OPENAI -->|"Responses"| GPT_ACTORS
    ANTHROPIC -->|"Responses"| CLAUDE_ACTORS
    GOOGLE -->|"Responses"| GEMINI_ACTORS
    MISTRAL -->|"Responses"| MISTRAL_ACTORS
```

**Common integration patterns:**
- **API Key Management**: Users provide their own API keys via input configuration
- **Prompt Engineering**: Actors include optimized prompts for specific tasks
- **Response Parsing**: Structured extraction from LLM outputs (JSON, markdown)
- **Error Handling**: Retry logic for rate limits and API errors
- **Cost Optimization**: Model selection based on task complexity (GPT-4 vs GPT-3.5)

**Sources:** [ai-apis-1208/README.md:96-120](), [ai-apis-1208/README.md:161-165]()

### Data Pipeline Integration

AI & Intelligence APIs integrate with the broader Apify ecosystem:

```mermaid
graph LR
    subgraph "Data Sources"
        SCRAPER["Web Scrapers<br/>Social Media APIs<br/>E-commerce APIs"]
        DATASET["Apify Datasets<br/>Key-Value Stores"]
    end
    
    subgraph "AI Processing"
        AI_API["AI APIs<br/>Analysis<br/>Transformation"]
        AGENT["Agent APIs<br/>Multi-step<br/>Workflows"]
    end
    
    subgraph "Data Sinks"
        STORAGE["Apify Storage<br/>Datasets<br/>Key-Value Stores"]
        EXPORT["Export Formats<br/>JSON, CSV, Excel<br/>PDF, Markdown"]
        INTEGRATIONS["Integrations<br/>Webhooks<br/>External APIs"]
    end
    
    SCRAPER -->|"Raw data"| AI_API
    SCRAPER -->|"Raw data"| AGENT
    DATASET -->|"Stored data"| AI_API
    DATASET -->|"Stored data"| AGENT
    
    AI_API -->|"Enriched data"| STORAGE
    AGENT -->|"Analysis results"| STORAGE
    
    STORAGE --> EXPORT
    STORAGE --> INTEGRATIONS
```

**Common pipeline patterns:**

1. **Scrape → Analyze**: Web scraper collects data → AI API analyzes sentiment/topics
2. **Scrape → Enrich → Export**: Data collection → AI enrichment → CRM integration
3. **Agent → Report**: Autonomous research → Structured report generation
4. **Monitor → Alert**: Continuous monitoring → AI-powered anomaly detection → Notifications
5. **Batch Processing**: Dataset input → Bulk AI processing → Enriched dataset output

**Sources:** [ai-apis-1208/README.md:284](), [agents-apis-697/README.md:78-93]()

## Use Cases

### Content Creation and Marketing

**AI-powered content generation workflow:**

```mermaid
graph TB
    INPUT["Marketing Brief<br/>Target Audience<br/>Brand Guidelines"]
    
    subgraph "Content Generation"
        RESEARCH["ai-company-researcher<br/>Competitor Analysis"]
        TOPIC["ai-content-topic-generator<br/>Topic Discovery"]
        WRITER["ai-content-writer<br/>Article Generation"]
        SOCIAL["linkedin-posts-generator<br/>Social Content"]
        EMAIL["email-campaign-creator<br/>Email Templates"]
    end
    
    subgraph "Visual Content"
        IMAGE["ai-art-generator<br/>Graphics Creation"]
        BANNER["ai-banner-generator<br/>Ad Banners"]
        LOGO["ai-logo-generator<br/>Brand Assets"]
    end
    
    OUTPUT["Multi-channel<br/>Content Package"]
    
    INPUT --> RESEARCH
    RESEARCH --> TOPIC
    TOPIC --> WRITER
    WRITER --> SOCIAL
    WRITER --> EMAIL
    INPUT --> IMAGE
    INPUT --> BANNER
    INPUT --> LOGO
    
    SOCIAL --> OUTPUT
    EMAIL --> OUTPUT
    IMAGE --> OUTPUT
    BANNER --> OUTPUT
    LOGO --> OUTPUT
```

**Example actors:**
- `ai-content-writer`: Researches topics and generates long-form articles
- `linkedin-posts-generator`: Creates engaging LinkedIn content with hashtags
- `email-campaign-creator`: Generates marketing emails with CTAs
- `ai-banner-generator`: Creates professional marketing banners

**Sources:** [ai-apis-1208/README.md:111-115](), [ai-apis-1208/README.md:102]()

### Lead Generation and Sales Intelligence

**Agent-powered lead qualification pipeline:**

```mermaid
graph TB
    SEARCH["Search Criteria<br/>Industry, Location<br/>Company Size"]
    
    subgraph "Lead Discovery"
        MAPS["google-maps-ai-lead-generator<br/>Local Business Search"]
        LINKEDIN["linkedin-leads-finder<br/>Professional Profiles"]
        APOLLO["Apollo API Alternative<br/>Contact Discovery"]
    end
    
    subgraph "Enrichment"
        COMPANY["ai-company-researcher-agent<br/>Company Analysis"]
        CONTACTS["decision-maker-extractor<br/>Contact Details"]
        EMAIL["ai-lead-qualifier<br/>Email Validation"]
    end
    
    subgraph "Qualification"
        SCORE["Lead Scoring<br/>A+ to F Rating"]
        RANK["Prioritization<br/>Best Fit Analysis"]
    end
    
    OUTPUT["Qualified Leads<br/>Scored & Ranked<br/>Ready for Outreach"]
    
    SEARCH --> MAPS
    SEARCH --> LINKEDIN
    SEARCH --> APOLLO
    
    MAPS --> COMPANY
    LINKEDIN --> COMPANY
    APOLLO --> COMPANY
    
    COMPANY --> CONTACTS
    CONTACTS --> EMAIL
    EMAIL --> SCORE
    SCORE --> RANK
    RANK --> OUTPUT
```

**Example actors:**
- `ai-company-researcher-agent`: Gathers company intelligence (financials, products, team)
- `ai-lead-qualifier`: Analyzes company fit and generates lead scores
- `decision-maker-extractor`: Identifies and extracts decision-maker contacts
- `google-maps-ai-lead-generator`: Extracts verified emails from local businesses

**Sources:** [agents-apis-697/README.md:12-15](), [agents-apis-697/README.md:78-79](), [agents-apis-697/README.md:117-128]()

### Market Research and Competitive Intelligence

**Multi-source intelligence gathering:**

```mermaid
graph TB
    QUERY["Research Query<br/>Company/Market/Product"]
    
    subgraph "Data Collection"
        NEWS["News Scrapers<br/>Industry Updates"]
        SOCIAL["Social Media<br/>Sentiment & Trends"]
        FINANCIAL["Financial Data<br/>Stocks, Funding"]
        REVIEWS["Review Sites<br/>Customer Feedback"]
    end
    
    subgraph "AI Analysis"
        SENTIMENT["Sentiment Analysis<br/>Positive/Negative/Neutral"]
        TRENDS["Trend Detection<br/>Emerging Patterns"]
        COMPETITIVE["competitive-intelligence-agent<br/>Gap Analysis"]
        SWOT["swot-business-analysis-tool<br/>Strategic Insights"]
    end
    
    REPORT["Intelligence Report<br/>Insights & Recommendations"]
    
    QUERY --> NEWS
    QUERY --> SOCIAL
    QUERY --> FINANCIAL
    QUERY --> REVIEWS
    
    NEWS --> SENTIMENT
    SOCIAL --> SENTIMENT
    FINANCIAL --> TRENDS
    REVIEWS --> SENTIMENT
    
    SENTIMENT --> COMPETITIVE
    TRENDS --> COMPETITIVE
    COMPETITIVE --> SWOT
    SWOT --> REPORT
```

**Example actors:**
- `competitive-intelligence-agent`: Analyzes competitors across Google Maps and social media
- `swot-business-analysis-tool`: Generates comprehensive SWOT analysis
- `ai-finance-monitoring-agent`: Tracks and analyzes financial markets
- `ai-hype-tracker`: Monitors trending topics and technologies

**Sources:** [agents-apis-697/README.md:32-33](), [agents-apis-697/README.md:83](), [agents-apis-697/README.md:188]()

### Data Processing and Enrichment

**Bulk data transformation pipeline:**

```mermaid
graph LR
    subgraph "Input Data"
        RAW["Raw Dataset<br/>Scraped Data<br/>CSV/JSON"]
    end
    
    subgraph "AI Processing"
        CLASSIFY["ai-text-classifier<br/>Categorization"]
        SENTIMENT["Text Analysis<br/>Sentiment Extraction"]
        ENRICH["Data Enrichment<br/>Missing Field Fill"]
        TRANSLATE["Translation<br/>Multi-language"]
        SUMMARIZE["Summarization<br/>Key Points"]
    end
    
    subgraph "Output"
        CLEAN["Enriched Dataset<br/>Structured & Labeled"]
        EXPORT["Export Formats<br/>JSON, CSV, Excel"]
    end
    
    RAW --> CLASSIFY
    RAW --> SENTIMENT
    RAW --> ENRICH
    RAW --> TRANSLATE
    RAW --> SUMMARIZE
    
    CLASSIFY --> CLEAN
    SENTIMENT --> CLEAN
    ENRICH --> CLEAN
    TRANSLATE --> CLEAN
    SUMMARIZE --> CLEAN
    
    CLEAN --> EXPORT
```

**Example actors:**
- `apify-result-ai-text-classifier`: Bulk text classification with custom labels
- `ai-content-processor`: Summarization, sentiment, NER, and translation
- `ai-training-data-enricher`: Validates and enriches ML training datasets
- `address-normalizer`: Fixes and standardizes address data with AI

**Sources:** [ai-apis-1208/README.md:132](), [ai-apis-1208/README.md:112](), [ai-apis-1208/README.md:157](), [ai-apis-1208/README.md:88]()

### Document Processing and Knowledge Management

**Intelligent document processing:**

```mermaid
graph TB
    DOCS["Documents<br/>PDF, DOCX, HTML<br/>Images, Videos"]
    
    subgraph "Extraction"
        OCR["Text Extraction<br/>OCR & Parsing"]
        AUDIO["audio-transcriber<br/>Speech-to-Text"]
        VISION["Image Analysis<br/>Object Detection"]
    end
    
    subgraph "Transformation"
        MARKDOWN["doc-to-markdown<br/>Format Conversion"]
        STRUCTURE["Structured Data<br/>Tables, Lists, Metadata"]
    end
    
    subgraph "AI Processing"
        SUMMARY["ai-text-summarizer<br/>Key Points"]
        QA["ai-document-assistant<br/>Q&A System"]
        SEARCH["Semantic Search<br/>Vector Embeddings"]
    end
    
    OUTPUT["Knowledge Base<br/>Searchable & Queryable"]
    
    DOCS --> OCR
    DOCS --> AUDIO
    DOCS --> VISION
    
    OCR --> MARKDOWN
    AUDIO --> MARKDOWN
    VISION --> STRUCTURE
    
    MARKDOWN --> SUMMARY
    MARKDOWN --> QA
    STRUCTURE --> SEARCH
    
    SUMMARY --> OUTPUT
    QA --> OUTPUT
    SEARCH --> OUTPUT
```

**Example actors:**
- `doc-to-markdown`: Converts documents to clean markdown format
- `ai-document-assistant`: Answers questions from uploaded documents
- `audio-transcriber`: Transcribes audio/video files using OpenAI Whisper
- `extractor-from-pdf-url`: Extracts text and tables from PDFs

**Sources:** [ai-apis-1208/README.md:357](), [ai-apis-1208/README.md:82](), [ai-apis-1208/README.md:218](), [ai-apis-1208/README.md:250]()

---

**Document Summary:** This page documents the AI & Intelligence domain of the API Mega List, covering 1,905 total APIs split between AI APIs (1,208) for direct AI model access and data transformation, and Agents APIs (697) for autonomous multi-step workflows. The categories are organized as markdown tables in `ai-apis-1208/README.md` and `agents-apis-697/README.md`, generated automatically by `generate_readme_clean.js` from the `apify_actors.json` metadata file. Common use cases include content creation, lead generation, market research, data enrichment, and document processing, with APIs integrating major LLM providers (OpenAI, Anthropic, Google, Mistral) and the broader Apify data pipeline ecosystem.

---

