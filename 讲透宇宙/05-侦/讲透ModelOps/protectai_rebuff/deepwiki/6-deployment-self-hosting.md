<!-- source: DeepWiki mcp.deepwiki.com · repo protectai/rebuff · page 6 Deployment & Self-Hosting · fetched 2026-11-28 -->

# Deployment & Self-Hosting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/.gitbook/assets/sequence.svg](docs/.gitbook/assets/sequence.svg)
- [docs/README.md](docs/README.md)
- [docs/SUMMARY.md](docs/SUMMARY.md)
- [docs/how-it-works.md](docs/how-it-works.md)
- [docs/quickstart.md](docs/quickstart.md)
- [docs/self-hosting.md](docs/self-hosting.md)
- [server/netlify.toml](server/netlify.toml)
- [server/package-lock.json](server/package-lock.json)
- [server/package.json](server/package.json)

</details>



This page provides instructions for deploying and self-hosting Rebuff, a multi-layered defense system designed to protect AI applications from prompt injection attacks. It covers both integrating the SDK directly in applications and running a complete self-hosted Rebuff server with the Playground UI. For information about the detection methods and architecture, see [Core Architecture](#2).

## Deployment Options

Rebuff can be deployed in two primary ways:

1. **SDK Integration**: Integrate the Python or JavaScript SDK directly into your applications
2. **Self-Hosting**: Deploy the complete Rebuff server with Playground UI

### Deployment Architecture

```mermaid
flowchart TB
    subgraph "Client Applications"
        ClientApp["Client Application"]
    end
    
    subgraph "SDK Integration"
        PythonSDK["rebuff.RebuffSdk"]
        JSSDK["Rebuff JavaScript SDK"]
    end
    
    subgraph "Self-Hosted Server"
        RebuffServer["NextJS Server"]
        APIEndpoints["API Endpoints"]
        PlaygroundUI["Playground UI"]
    end
    
    subgraph "External Services"
        OpenAIAPI["OpenAI API"]
        PineconeDB["Pinecone VectorDB"]
        ChromaDB["ChromaDB"]
        SupabaseDB["Supabase DB"]
        SupabaseAuth["Supabase Auth"]
    end
    
    ClientApp -->|Direct Integration| PythonSDK
    ClientApp -->|Direct Integration| JSSDK
    ClientApp -->|HTTP Requests| RebuffServer
    
    RebuffServer -->|Serves| PlaygroundUI
    RebuffServer -->|Exposes| APIEndpoints
    
    PythonSDK -->|AI Requests| OpenAIAPI
    PythonSDK -->|Vector Storage| PineconeDB
    PythonSDK -->|Optional Vector Storage| ChromaDB
    
    JSSDK -->|AI Requests| OpenAIAPI
    JSSDK -->|Vector Storage| PineconeDB
    
    RebuffServer -->|Authentication| SupabaseAuth
    RebuffServer -->|Data Storage| SupabaseDB
    RebuffServer -->|AI Requests| OpenAIAPI
    RebuffServer -->|Vector Storage| PineconeDB
```

Sources: 
- [README.md:118-130]()
- [server/package.json:7-14]()

## Prerequisites

Before deploying Rebuff, you need to set up accounts with these external service providers:

| Provider | Purpose | Setup URL |
|----------|---------|-----------|
| OpenAI | LLM-based detection | https://beta.openai.com/signup/ |
| Pinecone (or ChromaDB) | Vector database | https://www.pinecone.io/ |
| Supabase (server only) | Auth & SQL database | https://supabase.io/ |

Sources:
- [README.md:122-126]()
- [docs/self-hosting.md:5-9]()

## Self-Hosting the Rebuff Server

### Option 1: Local Development Setup

To run the Rebuff server locally for development:

1. Navigate to the server directory:
   ```bash
   cd server
   ```

2. Create an `.env.local` file with your environment variables (see Configuration section)

3. Install dependencies and start the server:
   ```bash
   npm install
   npm run dev
   ```

The server will be available at `http://localhost:3000`.

Sources:
- [README.md:132-159]()
- [server/package.json:7-14]()

### Option 2: Docker Deployment

For production deployment using Docker:

1. Build the Docker image:
   ```bash
   docker build -t rebuff .
   ```

2. Run the container with environment variables:
   ```bash
   docker run -d -p 3000:3000 \
     -e OPENAI_API_KEY=<your_openai_api_key> \
     -e BILLING_RATE_INT_10K=<your_billing_rate_int_10k> \
     -e MASTER_API_KEY=<your_master_api_key> \
     -e MASTER_CREDIT_AMOUNT=<your_master_credit_amount> \
     -e NEXT_PUBLIC_SUPABASE_ANON_KEY=<your_next_public_supabase_anon_key> \
     -e NEXT_PUBLIC_SUPABASE_URL=<your_next_public_supabase_url> \
     -e PINECONE_API_KEY=<your_pinecone_api_key> \
     -e PINECONE_ENVIRONMENT=<your_pinecone_environment> \
     -e PINECONE_INDEX_NAME=<your_pinecone_index_name> \
     -e SUPABASE_SERVICE_KEY=<your_supabase_service_key> \
     --name rebuff rebuff
   ```

Sources:
- [docs/self-hosting.md:11-32]()

## Configuration

The Rebuff server is configured using environment variables. Create an `.env.local` file with the following:

```
OPENAI_API_KEY=<your_openai_api_key>
MASTER_API_KEY=<your_master_api_key>
BILLING_RATE_INT_10K=<your_billing_rate_int_10k>
MASTER_CREDIT_AMOUNT=<your_master_credit_amount>
NEXT_PUBLIC_SUPABASE_ANON_KEY=<your_next_public_supabase_anon_key>
NEXT_PUBLIC_SUPABASE_URL=<your_next_public_supabase_url>
PINECONE_API_KEY=<your_pinecone_api_key>
PINECONE_ENVIRONMENT=<your_pinecone_environment>
PINECONE_INDEX_NAME=<your_pinecone_index_name>
SUPABASE_SERVICE_KEY=<your_supabase_service_key>
REBUFF_API=http://localhost:3000
```

### Environment Variable Descriptions

```mermaid
flowchart LR
    subgraph "Configuration Variables"
        direction TB
        
        subgraph "OpenAI Configuration"
            OPENAI_API_KEY["OPENAI_API_KEY: For LLM detection"]
        end
        
        subgraph "Pinecone Configuration"
            PINECONE_API_KEY["PINECONE_API_KEY: Vector DB access"]
            PINECONE_ENVIRONMENT["PINECONE_ENVIRONMENT: Region (e.g., us-west1-gcp)"]
            PINECONE_INDEX_NAME["PINECONE_INDEX_NAME: For storing attack signatures"]
        end
        
        subgraph "Supabase Configuration"
            NEXT_PUBLIC_SUPABASE_URL["NEXT_PUBLIC_SUPABASE_URL: Project URL"]
            NEXT_PUBLIC_SUPABASE_ANON_KEY["NEXT_PUBLIC_SUPABASE_ANON_KEY: Public key"]
            SUPABASE_SERVICE_KEY["SUPABASE_SERVICE_KEY: Admin operations"]
        end
        
        subgraph "Server Configuration"
            MASTER_API_KEY["MASTER_API_KEY: Admin access key"]
            BILLING_RATE_INT_10K["BILLING_RATE_INT_10K: Credits per request"]
            MASTER_CREDIT_AMOUNT["MASTER_CREDIT_AMOUNT: Default credits"]
            REBUFF_API["REBUFF_API: Server URL"]
        end
    end
```

#### Key Configuration Details

- `BILLING_RATE_INT_10K`: The amount of credits deducted per request. The value is an integer representing 1/10000th of a dollar. Setting to 10000 deducts $1 per request; setting to 1 deducts $0.0001 per request.
- `MASTER_API_KEY`: Admin access key for creating new API keys and managing the system.
- `PINECONE_ENVIRONMENT`: Your Pinecone environment region (e.g., "us-west1-gcp").
- `PINECONE_INDEX_NAME`: The name of your Pinecone index that will store vector embeddings of attack patterns.

Sources:
- [README.md:138-152]()
- [README.md:164-168]()

## Database Setup

### Supabase Database Configuration

The Rebuff server requires specific tables in your Supabase database:

1. **Users table**: For authentication and credit tracking
2. **API Keys table**: For managing access to the API
3. **Usage Logs table**: For tracking API usage

Refer to the server README for detailed SQL schema instructions.

### Pinecone Vector Database

Create a Pinecone index with the following configuration:

- **Dimensions**: 1536 (for OpenAI embeddings)
- **Metric**: Cosine similarity
- **Pod Type**: S1 or higher recommended for production

This index stores embeddings of attack patterns to enable the self-hardening capabilities of Rebuff.

Sources:
- [README.md:128-130]()

## System Interaction Flow

The following sequence diagram illustrates how components interact when a request is processed in the self-hosted Rebuff server:

```mermaid
sequenceDiagram
    participant ClientApp as "Client Application"
    participant RebuffServer as "Rebuff Server"
    participant SupabaseAuth as "Supabase Auth"
    participant ApiEndpoint as "API Endpoint (/api/playground)"
    participant RebuffSDK as "rebuff.RebuffSdk"
    participant OpenAIAPI as "OpenAI API"
    participant PineconeDB as "Pinecone VectorDB"
    participant SupabaseDB as "Supabase DB"
    
    ClientApp->>RebuffServer: HTTP Request
    RebuffServer->>SupabaseAuth: Validate API Key
    SupabaseAuth-->>RebuffServer: Authentication Result
    
    RebuffServer->>ApiEndpoint: Forward Request
    ApiEndpoint->>RebuffSDK: detect_injection()
    
    RebuffSDK->>RebuffSDK: Run heuristic checks
    
    RebuffSDK->>OpenAIAPI: LLM-based detection
    OpenAIAPI-->>RebuffSDK: LLM analysis result
    
    RebuffSDK->>OpenAIAPI: Create embedding
    OpenAIAPI-->>RebuffSDK: Vector embedding
    
    RebuffSDK->>PineconeDB: Query similar attacks
    PineconeDB-->>RebuffSDK: Similarity results
    
    RebuffSDK-->>ApiEndpoint: Detection results
    ApiEndpoint->>SupabaseDB: Log request & outcome
    SupabaseDB-->>ApiEndpoint: Log confirmation
    
    ApiEndpoint-->>RebuffServer: Complete response
    RebuffServer-->>ClientApp: HTTP Response with results
```

Sources:
- [README.md:170-172]()
- [docs/.gitbook/assets/sequence.svg:1-1]()

## Using the SDK Directly

If you prefer to use the Rebuff SDK directly in your application without self-hosting:

1. Install the SDK:
   ```bash
   pip install rebuff  # Python
   # or
   npm install rebuff  # JavaScript
   ```

2. Initialize the SDK with your API keys:
   ```python
   from rebuff import RebuffSdk

   rb = RebuffSdk(    
       openai_apikey,
       pinecone_apikey,    
       pinecone_index,
       openai_model  # optional, defaults to "gpt-3.5-turbo"
   )
   ```

3. Use the detection methods directly in your code:
   ```python
   result = rb.detect_injection(user_input)
   if result.injection_detected:
       print("Possible injection detected. Take corrective action.")
   ```

Sources:
- [README.md:62-88]()
- [docs/quickstart.md:4-33]()

## SDK vs. Self-Hosted Server Comparison

| Feature | SDK Integration | Self-Hosted Server |
|---------|----------------|-------------------|
| **Setup Complexity** | Low | Medium-High |
| **User Interface** | None (programmatic) | Web-based Playground UI |
| **Authentication** | Direct API keys | Supabase Auth + API keys |
| **Usage Tracking** | Not included | Built-in usage monitoring |
| **Updates** | Package updates | Manual server updates |
| **Network Requirements** | Direct access to OpenAI & Pinecone | Internet access to external services |
| **Scalability** | Depends on application | Can scale independently |
| **Cost Structure** | Pay only for external services | Additional hosting costs |

Sources:
- [README.md:62-167]()
- [server/package.json:16-49]()

## Advanced Deployment Configurations

### Netlify Deployment

The Rebuff server includes a `netlify.toml` configuration file that sets up API redirects. This allows you to deploy the server on Netlify and maintain consistent API endpoint routing.

```mermaid
flowchart TB
    subgraph "Netlify Deployment"
        direction LR
        HTTPRequest["HTTP Request"]
        NetlifyRedirects["netlify.toml Redirects"]
        RebuffNextApp["Rebuff Next.js App"]
        
        HTTPRequest -->|"Request to /api/*"| NetlifyRedirects
        NetlifyRedirects -->|"Redirect by rules"| RebuffNextApp
    end
    
    subgraph "Redirect Rules"
        direction TB
        Rule1["api.rebuff.ai/api/* → playground.rebuff.ai/api/:splat"]
        Rule2["alpha.rebuff.ai/api/* → playground.rebuff.ai/api/:splat"]
        Rule3["rebuff.ai/api/* → playground.rebuff.ai/api/:splat"]
        Rule4["rebuff.ai/ → rebuff.unicornplatform.page/"]
    end
    
    NetlifyRedirects --> Rule1
    NetlifyRedirects --> Rule2
    NetlifyRedirects --> Rule3
    NetlifyRedirects --> Rule4
```

Sources:
- [server/netlify.toml:1-24]()

### Production Deployment Recommendations

For production deployments:

1. Use a robust hosting platform (AWS, GCP, Azure, or Vercel/Netlify)
2. Set up HTTPS with proper certificates
3. Configure environment variables securely (do not commit them to version control)
4. Use a production-grade Pinecone index (S1 or higher)
5. Set appropriate CORS settings for your API endpoints
6. Implement proper API rate limiting
7. Monitor usage and costs of external services (OpenAI, Pinecone)

Sources:
- [server/package.json:7-14]()
- [README.md:118-130]()

---

