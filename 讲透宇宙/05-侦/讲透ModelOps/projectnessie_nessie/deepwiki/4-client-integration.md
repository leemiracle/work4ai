<!-- source: DeepWiki mcp.deepwiki.com · repo projectnessie/nessie · page 4 Client Integration · fetched 2026-11-28 -->

# Client Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [api/client/src/intTest/java/org/projectnessie/client/auth/oauth2/ITOAuth2ClientKeycloak.java](api/client/src/intTest/java/org/projectnessie/client/auth/oauth2/ITOAuth2ClientKeycloak.java)
- [api/client/src/main/java/org/projectnessie/client/NessieConfigConstants.java](api/client/src/main/java/org/projectnessie/client/NessieConfigConstants.java)
- [api/client/src/main/java/org/projectnessie/client/auth/oauth2/AbstractFlow.java](api/client/src/main/java/org/projectnessie/client/auth/oauth2/AbstractFlow.java)
- [api/client/src/main/java/org/projectnessie/client/auth/oauth2/AccessToken.java](api/client/src/main/java/org/projectnessie/client/auth/oauth2/AccessToken.java)
- [api/client/src/main/java/org/projectnessie/client/auth/oauth2/AuthorizationCodeFlow.java](api/client/src/main/java/org/projectnessie/client/auth/oauth2/AuthorizationCodeFlow.java)
- [api/client/src/main/java/org/projectnessie/client/auth/oauth2/DeviceCodeFlow.java](api/client/src/main/java/org/projectnessie/client/auth/oauth2/DeviceCodeFlow.java)
- [api/client/src/main/java/org/projectnessie/client/auth/oauth2/OAuth2AuthenticatorConfig.java](api/client/src/main/java/org/projectnessie/client/auth/oauth2/OAuth2AuthenticatorConfig.java)
- [api/client/src/main/java/org/projectnessie/client/auth/oauth2/OAuth2Client.java](api/client/src/main/java/org/projectnessie/client/auth/oauth2/OAuth2Client.java)
- [api/client/src/main/java/org/projectnessie/client/auth/oauth2/OAuth2ClientConfig.java](api/client/src/main/java/org/projectnessie/client/auth/oauth2/OAuth2ClientConfig.java)
- [api/client/src/main/java/org/projectnessie/client/auth/oauth2/OAuth2Utils.java](api/client/src/main/java/org/projectnessie/client/auth/oauth2/OAuth2Utils.java)
- [api/client/src/main/java/org/projectnessie/client/auth/oauth2/RefreshToken.java](api/client/src/main/java/org/projectnessie/client/auth/oauth2/RefreshToken.java)
- [api/client/src/main/java/org/projectnessie/client/auth/oauth2/RefreshTokensFlow.java](api/client/src/main/java/org/projectnessie/client/auth/oauth2/RefreshTokensFlow.java)
- [api/client/src/main/java/org/projectnessie/client/auth/oauth2/TokenExchangeConfig.java](api/client/src/main/java/org/projectnessie/client/auth/oauth2/TokenExchangeConfig.java)
- [api/client/src/main/java/org/projectnessie/client/auth/oauth2/TokenExchangeFlow.java](api/client/src/main/java/org/projectnessie/client/auth/oauth2/TokenExchangeFlow.java)
- [api/client/src/main/java/org/projectnessie/client/auth/oauth2/TypedToken.java](api/client/src/main/java/org/projectnessie/client/auth/oauth2/TypedToken.java)
- [api/client/src/main/java/org/projectnessie/client/http/impl/UriBuilder.java](api/client/src/main/java/org/projectnessie/client/http/impl/UriBuilder.java)
- [api/client/src/test/java/org/projectnessie/client/auth/oauth2/TestOAuth2Client.java](api/client/src/test/java/org/projectnessie/client/auth/oauth2/TestOAuth2Client.java)
- [api/client/src/test/java/org/projectnessie/client/auth/oauth2/TestOAuth2ClientConfig.java](api/client/src/test/java/org/projectnessie/client/auth/oauth2/TestOAuth2ClientConfig.java)
- [api/client/src/test/java/org/projectnessie/client/auth/oauth2/TestOAuth2Utils.java](api/client/src/test/java/org/projectnessie/client/auth/oauth2/TestOAuth2Utils.java)
- [helm/nessie/Chart.yaml](helm/nessie/Chart.yaml)
- [helm/nessie/README.md](helm/nessie/README.md)
- [servers/quarkus-server/README.md](servers/quarkus-server/README.md)
- [site/docs/blog/index.md](site/docs/blog/index.md)
- [site/docs/community.md](site/docs/community.md)
- [site/docs/guides/index.md](site/docs/guides/index.md)
- [site/docs/guides/introduction.md](site/docs/guides/introduction.md)
- [site/docs/guides/keycloak.md](site/docs/guides/keycloak.md)
- [site/docs/guides/spark-s3.md](site/docs/guides/spark-s3.md)
- [site/docs/guides/try-nessie.md](site/docs/guides/try-nessie.md)
- [site/docs/iceberg/iceberg.md](site/docs/iceberg/iceberg.md)
- [site/docs/iceberg/trino.md](site/docs/iceberg/trino.md)
- [site/docs/img/nessie-banner-black.png](site/docs/img/nessie-banner-black.png)
- [site/docs/img/nessie-banner-blue.png](site/docs/img/nessie-banner-blue.png)
- [site/docs/img/nessie-git.png](site/docs/img/nessie-git.png)
- [site/docs/img/nessie-gnarly.png](site/docs/img/nessie-gnarly.png)
- [site/docs/img/nessie-look-left.png](site/docs/img/nessie-look-left.png)
- [site/docs/img/nessie-look-right.png](site/docs/img/nessie-look-right.png)
- [site/docs/img/nessie-look.png](site/docs/img/nessie-look.png)
- [site/docs/img/nessie-smile.png](site/docs/img/nessie-smile.png)
- [site/docs/index.md](site/docs/index.md)
- [site/docs/releases.md](site/docs/releases.md)
- [site/docs/server-upgrade.md](site/docs/server-upgrade.md)
- [site/mkdocs.yml](site/mkdocs.yml)
- [site/nav.yml](site/nav.yml)
- [site/overrides/home.html](site/overrides/home.html)
- [site/overrides/main2.html](site/overrides/main2.html)
- [site/overrides/partials/footer.html](site/overrides/partials/footer.html)
- [site/requirements.txt](site/requirements.txt)
- [tools/content-generator/README.md](tools/content-generator/README.md)
- [version.txt](version.txt)

</details>



This page documents how external applications can integrate with Nessie through its various client libraries and APIs. Project Nessie provides multiple integration options to accommodate different use cases, programming languages, and frameworks. For information about server deployment, see [Deployment Guide](#3).

## Overview of Client Integration Options

Nessie offers multiple integration paths based on your technology stack and requirements:

1. **REST APIs**: Direct HTTP interaction with Nessie's APIs
   - Nessie REST API - Nessie's native version control API
   - Iceberg REST API - Standard Iceberg catalog operations with Nessie version control

2. **Client Libraries**: Language-specific wrappers around the APIs
   - Java Client
   - Python Client
   - CLI Tool

3. **Framework Integrations**: Native support for data processing tools
   - Apache Spark
   - Apache Iceberg
   - Apache Flink
   - Trino

```mermaid
graph TD
    subgraph "Client Applications"
        SparkApp["Apache Spark Application"]
        FlinkApp["Apache Flink Application"]
        TrinoApp["Trino"]
        PythonApp["Python Application"]
        JavaApp["Java Application"]
        CLITool["Nessie CLI"]
    end

    subgraph "Client Integration Layer"
        SparkCatalog["NessieCatalog"]
        IcebergAPI["Iceberg API"]
        JavaClient["Nessie Java Client"]
        PythonClient["Nessie Python Client"]
        NessieREST["Nessie REST API"]
        IcebergREST["Iceberg REST API"]
    end

    subgraph "Nessie Server"
        NessieCore["Nessie Core Services"]
        AuthService["Authentication/Authorization"]
        VersionStore["Version Store"]
        CatalogService["Catalog Service"]
    end

    SparkApp --> SparkCatalog
    SparkCatalog --> JavaClient
    SparkCatalog --> IcebergAPI
    
    FlinkApp --> IcebergAPI
    IcebergAPI --> JavaClient
    
    TrinoApp --> IcebergAPI
    
    PythonApp --> PythonClient
    PythonClient --> NessieREST
    
    JavaApp --> JavaClient
    JavaClient --> NessieREST
    
    CLITool --> NessieREST
    CLITool --> IcebergREST

    NessieREST --> NessieCore
    IcebergREST --> CatalogService
    
    NessieCore --> AuthService
    NessieCore --> VersionStore
    CatalogService --> VersionStore
```

Sources: 
- [README.md:47-53](https://github.com/projectnessie/nessie/blob/main/README.md)
- [site/mkdocs.yml:85-113](https://github.com/projectnessie/nessie/blob/main/site/mkdocs.yml)
- Project architecture diagrams from the prompt

## Client Libraries

### Java Client

The Java client is the primary library for interacting with Nessie from JVM-based languages. It provides a programmatic interface to all Nessie operations, including version control (branches, tags, commits) and content operations.

The Java client includes:
- Full support for Nessie REST API operations
- Authentication mechanisms (Bearer tokens, OAuth2)
- Iceberg integration
- Exception handling
- Configurable HTTP client behaviors

```mermaid
classDiagram
    class NessieClient {
        +getReference(String)
        +getAllReferences()
        +createReference()
        +deleteReference()
        +commitMultiple()
        +getCommitLog()
        +getContent()
        +mergeRefIntoBranch()
        +assignTag()
    }
    
    class NessieApiV2 {
        +getReference()
        +listReferences()
        +createReference()
        +deleteReference()
        +commit()
        +getCommitLog()
        +getEntries()
        +mergeRefIntoBranch()
    }
    
    class OAuth2Authenticator {
        +authenticate()
        +close()
        +copy()
    }
    
    class OAuth2Client {
        -fetchNewTokens()
        -refreshTokens()
        -maybeImpersonate()
    }
    
    NessieClient --> NessieApiV2
    NessieClient --> OAuth2Authenticator
    OAuth2Authenticator <|-- OAuth2Client
```

Sources:
- [api/client/src/main/java/org/projectnessie/client/auth/oauth2/OAuth2Client.java](https://github.com/projectnessie/nessie/blob/main/api/client/src/main/java/org/projectnessie/client/auth/oauth2/OAuth2Client.java)
- [api/client/src/main/java/org/projectnessie/client/NessieConfigConstants.java](https://github.com/projectnessie/nessie/blob/main/api/client/src/main/java/org/projectnessie/client/NessieConfigConstants.java)

### Python Client

Nessie provides a Python client for interacting with Nessie from Python applications. The Python client is published as `pynessie` on PyPI.

### Command Line Interface (CLI)

Nessie provides a CLI tool for interacting with Nessie servers from the command line. The CLI is available as a standalone JAR and as a Docker image.

```bash
# Using the CLI Docker image
docker run -it ghcr.io/projectnessie/nessie-cli
```

The CLI supports SQL-ish syntax with commands for repository management, content operations, and more.

Sources:
- [README.md:41-45](https://github.com/projectnessie/nessie/blob/main/README.md)
- [CHANGELOG.md:683-690](https://github.com/projectnessie/nessie/blob/main/CHANGELOG.md)

## Authentication

Nessie supports multiple authentication mechanisms for clients:

### Anonymous Authentication

By default, Nessie servers run with authentication disabled, and all requests are processed under the "anonymous" user identity.

### Bearer Token Authentication

Nessie supports bearer tokens and uses OpenID Connect for validation. To use bearer token authentication:

```java
NessieClientBuilder clientBuilder = NessieClient.builder()
    .withUri(URI.create("http://localhost:19120/api/v1"))
    .withAuthentication(
        BearerAuthenticationProvider.create("your-token-here"));
```

### OAuth2 Authentication

Nessie client supports OAuth2 authentication with various grant types:

1. **Client Credentials**: For server-to-server authentication
2. **Password**: For applications with username/password input
3. **Authorization Code**: For interactive web-based authentication
4. **Device Code**: For devices with limited input capabilities
5. **Token Exchange**: For impersonation scenarios

```mermaid
sequenceDiagram
    participant Client as "Nessie Client"
    participant OAuth as "OAuth2 Provider"
    participant Server as "Nessie Server"
    
    alt Client Credentials Grant
        Client->>OAuth: Request token with client_id/client_secret
        OAuth-->>Client: Access token + refresh token
    else Password Grant
        Client->>OAuth: Request token with username/password
        OAuth-->>Client: Access token + refresh token
    else Authorization Code Grant
        Client->>Client: Start local web server
        Client->>+OAuth: Authorization request
        OAuth-->>User: Authentication page
        User->>OAuth: Enter credentials
        OAuth-->>Client: Authorization code
        Client->>OAuth: Exchange code for token
        OAuth-->>Client: Access token + refresh token
        Client->>-Client: Stop local web server
    else Device Code Grant
        Client->>OAuth: Request device code
        OAuth-->>Client: User code + verification URL
        Client-->>User: Display code and URL
        User->>OAuth: Enter code at URL
        Client->>OAuth: Poll for token
        OAuth-->>Client: Access token + refresh token
    end
    
    Client->>Server: API request with bearer token
    Server->>Server: Validate token
    Server-->>Client: API response
    
    Note over Client,Server: Token refresh when needed
    Client->>OAuth: Refresh token request
    OAuth-->>Client: New access token
```

OAuth2 configuration can be specified programmatically or via configuration properties:

```java
// Configuration via properties
Map<String, String> config = new HashMap<>();
config.put("nessie.uri", "http://localhost:19120/api/v1");
config.put("nessie.authentication.oauth2.client-id", "my-client");
config.put("nessie.authentication.oauth2.client-secret", "my-secret");
config.put("nessie.authentication.oauth2.issuer-url", "https://auth.example.com/");
config.put("nessie.authentication.oauth2.grant-type", "client_credentials");

// Create client using config
NessieClient client = NessieClient.builder().fromConfig(config::get).build();
```

Sources:
- [README.md:57-81](https://github.com/projectnessie/nessie/blob/main/README.md)
- [api/client/src/main/java/org/projectnessie/client/auth/oauth2/OAuth2Client.java:38-332](https://github.com/projectnessie/nessie/blob/main/api/client/src/main/java/org/projectnessie/client/auth/oauth2/OAuth2Client.java)
- [api/client/src/main/java/org/projectnessie/client/auth/oauth2/OAuth2ClientConfig.java](https://github.com/projectnessie/nessie/blob/main/api/client/src/main/java/org/projectnessie/client/auth/oauth2/OAuth2ClientConfig.java)
- [site/docs/guides/keycloak.md](https://github.com/projectnessie/nessie/blob/main/site/docs/guides/keycloak.md)

## Framework Integrations

### Apache Spark Integration

Nessie integrates with Apache Spark through Iceberg, providing Git-like versioning capabilities to Spark tables. The `NessieCatalog` implementation connects Spark to Nessie.

Configuration example:

```
--packages org.apache.iceberg:iceberg-spark-runtime-3.5_2.12:1.5.0
--conf spark.sql.extensions=org.apache.iceberg.spark.extensions.IcebergSparkSessionExtensions
--conf spark.sql.catalog.nessie=org.apache.iceberg.spark.SparkCatalog
--conf spark.sql.catalog.nessie.catalog-impl=org.apache.iceberg.nessie.NessieCatalog
--conf spark.sql.catalog.nessie.uri=http://localhost:19120/api/v1
--conf spark.sql.catalog.nessie.ref=main
--conf spark.sql.catalog.nessie.authentication.type=BEARER
--conf spark.sql.catalog.nessie.authentication.token=your-token-here
```

Sources:
- [site/docs/guides/spark-s3.md:37-55](https://github.com/projectnessie/nessie/blob/main/site/docs/guides/spark-s3.md)

### Object Storage Integration

Nessie can integrate with various object storage systems for storing table data:

1. **Amazon S3**: Using AWS SDK for Java
2. **Azure Data Lake Storage (ADLS)**: Using Azure Storage SDK
3. **Google Cloud Storage (GCS)**: Using Google Cloud Storage SDK

For S3, configuration example:

```
--conf spark.sql.catalog.nessie.warehouse=s3://your-bucket
--conf spark.sql.catalog.nessie.io-impl=org.apache.iceberg.aws.s3.S3FileIO
--conf spark.sql.catalog.nessie.s3.endpoint=https://s3.amazonaws.com
```

Sources:
- [site/docs/guides/spark-s3.md:26-37](https://github.com/projectnessie/nessie/blob/main/site/docs/guides/spark-s3.md)
- [helm/nessie/README.md:127-225](https://github.com/projectnessie/nessie/blob/main/helm/nessie/README.md)

## Iceberg REST Integration

As of Nessie 0.90.0+, Nessie includes built-in support for the Iceberg REST Catalog API, allowing any client that can communicate with an Iceberg REST Catalog to work with Nessie.

```mermaid
graph TD
    subgraph "Clients"
        IcebergJava["Iceberg Java Client"]
        PyIceberg["PyIceberg Client"]
        SparkIceberg["Spark + Iceberg"]
        TrinoIceberg["Trino + Iceberg"]
    end
    
    subgraph "Nessie Server"
        IcebergREST["Iceberg REST API"]
        NessieCore["Nessie Core"]
        CatalogService["Catalog Service"]
        Storage["Object Storage"]
        
        IcebergREST --> NessieCore
        IcebergREST --> CatalogService
        CatalogService --> Storage
    end
    
    IcebergJava --> IcebergREST
    PyIceberg --> IcebergREST
    SparkIceberg --> IcebergREST
    TrinoIceberg --> IcebergREST
    
    subgraph "Object Storage"
        S3["Amazon S3"]
        ADLS["Azure Data Lake"]
        GCS["Google Cloud Storage"]
    end
    
    Storage --> S3
    Storage --> ADLS
    Storage --> GCS
```

Key features of the Iceberg REST integration:
- Supports all standard Iceberg operations (create table, load table, commit, etc.)
- Works with any client that supports Iceberg REST
- Automatically integrates with Nessie's version control
- Supports S3 request signing and vended credentials
- Adds time-travel capabilities to Iceberg REST

Sources:
- [CHANGELOG.md:631-661](https://github.com/projectnessie/nessie/blob/main/CHANGELOG.md)
- [site/docs/guides/try-nessie.md:1-7](https://github.com/projectnessie/nessie/blob/main/site/docs/guides/try-nessie.md)

## Authentication Configuration

### Client Authentication Settings

The Java client supports extensive configuration options for authentication, particularly for OAuth2:

| Configuration Property | Description |
|------------------------|-------------|
| `nessie.authentication.token` | Bearer token for direct authentication |
| `nessie.authentication.oauth2.client-id` | OAuth2 client ID |
| `nessie.authentication.oauth2.client-secret` | OAuth2 client secret |
| `nessie.authentication.oauth2.issuer-url` | OAuth2 issuer URL for discovery |
| `nessie.authentication.oauth2.token-endpoint` | Direct token endpoint URL |
| `nessie.authentication.oauth2.grant-type` | OAuth2 grant type (client_credentials, password, authorization_code, device_code) |
| `nessie.authentication.oauth2.username` | Username for password grant |
| `nessie.authentication.oauth2.password` | Password for password grant |
| `nessie.authentication.oauth2.extra-params` | Extra parameters for token requests |
| `nessie.authentication.oauth2.refresh-safety-window` | How long before token expiry to refresh |
| `nessie.authentication.oauth2.impersonation.enabled` | Enable token exchange impersonation |

Sources:
- [api/client/src/main/java/org/projectnessie/client/NessieConfigConstants.java:16-332](https://github.com/projectnessie/nessie/blob/main/api/client/src/main/java/org/projectnessie/client/NessieConfigConstants.java)
- [api/client/src/main/java/org/projectnessie/client/auth/oauth2/OAuth2AuthenticatorConfig.java:80-180](https://github.com/projectnessie/nessie/blob/main/api/client/src/main/java/org/projectnessie/client/auth/oauth2/OAuth2AuthenticatorConfig.java)

## Docker-based Client Examples

Nessie provides Docker images for client tools:

```bash
# Run the CLI
docker run -it ghcr.io/projectnessie/nessie-cli

# Connect to a Nessie server
> CONNECT TO 'http://host.docker.internal:19120/api/v2';

# View remote references
> REMOTE SHOW;
```

Sources:
- [README.md:33-36](https://github.com/projectnessie/nessie/blob/main/README.md)
- [CHANGELOG.md:587-589](https://github.com/projectnessie/nessie/blob/main/CHANGELOG.md)

## Compatibility

Nessie client libraries and integrations maintain compatibility with specific versions of related tools:

| Nessie version | Iceberg version | Spark version | Flink version | Trino version |
|----------------|-----------------|---------------|---------------|---------------|
| 0.104.1        | 1.5.0           | 3.3.x, 3.4.x, 3.5.x | 1.16.x, 1.17.x, 1.18.x | 419 |

Sources:
- [README.md:103-109](https://github.com/projectnessie/nessie/blob/main/README.md)

## Conclusion

Project Nessie provides multiple integration options to fit diverse client environments, from direct API access to framework-specific integrations. The authentication mechanisms, particularly OAuth2, offer a secure and flexible approach to identity management across these integration points.

For more detailed information on specific integrations, refer to the following pages:
- [REST API](#4.1)
- [Java Client](#4.2)
- [Spark Integration](#4.3)
- [Python Client and Demos](#4.4)

---

