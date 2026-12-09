<!-- source: DeepWiki mcp.deepwiki.com · repo projectnessie/nessie · page 3 Deployment Guide · fetched 2026-11-28 -->

# Deployment Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/README.md](api/README.md)
- [docker/all-in-one/docker-compose.yml](docker/all-in-one/docker-compose.yml)
- [docker/authn-authelia/docker-compose.yml](docker/authn-authelia/docker-compose.yml)
- [docker/authn-keycloak/docker-compose.yml](docker/authn-keycloak/docker-compose.yml)
- [docker/catalog-auth-s3-otel/docker-compose.yml](docker/catalog-auth-s3-otel/docker-compose.yml)
- [docker/catalog-auth-s3/docker-compose.yml](docker/catalog-auth-s3/docker-compose.yml)
- [docker/catalog-nginx-https/docker-compose.yml](docker/catalog-nginx-https/docker-compose.yml)
- [docker/cli/docker-compose.yml](docker/cli/docker-compose.yml)
- [docker/dynamodb/docker-compose.yml](docker/dynamodb/docker-compose.yml)
- [docker/in_memory/docker-compose.yml](docker/in_memory/docker-compose.yml)
- [docker/mongodb/docker-compose.yml](docker/mongodb/docker-compose.yml)
- [docker/telemetry/docker-compose.yml](docker/telemetry/docker-compose.yml)
- [events/quarkus/src/test/resources/application.properties](events/quarkus/src/test/resources/application.properties)
- [helm/nessie/ci/inmemory-values.yaml](helm/nessie/ci/inmemory-values.yaml)
- [helm/nessie/ci/rocksdb-values.yaml](helm/nessie/ci/rocksdb-values.yaml)
- [helm/nessie/templates/NOTES.txt](helm/nessie/templates/NOTES.txt)
- [helm/nessie/templates/_helpers.tpl](helm/nessie/templates/_helpers.tpl)
- [helm/nessie/templates/configmap.yaml](helm/nessie/templates/configmap.yaml)
- [helm/nessie/templates/deployment.yaml](helm/nessie/templates/deployment.yaml)
- [helm/nessie/templates/hpa.yaml](helm/nessie/templates/hpa.yaml)
- [helm/nessie/templates/ingress.yaml](helm/nessie/templates/ingress.yaml)
- [helm/nessie/templates/service.yaml](helm/nessie/templates/service.yaml)
- [helm/nessie/templates/serviceaccount.yaml](helm/nessie/templates/serviceaccount.yaml)
- [helm/nessie/templates/servicemonitor.yaml](helm/nessie/templates/servicemonitor.yaml)
- [helm/nessie/templates/storage.yaml](helm/nessie/templates/storage.yaml)
- [helm/nessie/templates/tests/test-connection.yaml](helm/nessie/templates/tests/test-connection.yaml)
- [helm/nessie/tests/configmap_test.yaml](helm/nessie/tests/configmap_test.yaml)
- [helm/nessie/values.yaml](helm/nessie/values.yaml)
- [servers/quarkus-server/src/main/resources/application.properties](servers/quarkus-server/src/main/resources/application.properties)
- [site/docs/develop/rest.md](site/docs/develop/rest.md)
- [site/docs/downloads/index.md](site/docs/downloads/index.md)
- [site/docs/guides/ui.md](site/docs/guides/ui.md)
- [site/docs/img/uidemo.gif](site/docs/img/uidemo.gif)
- [site/docs/stylesheets/extra.css](site/docs/stylesheets/extra.css)
- [site/in-dev/configuration.md](site/in-dev/configuration.md)
- [site/in-dev/index-release.md](site/in-dev/index-release.md)
- [site/in-dev/index.md](site/in-dev/index.md)
- [testing/azurite-container/src/main/resources/org/projectnessie/testing/azurite/Dockerfile-azurite-version](testing/azurite-container/src/main/resources/org/projectnessie/testing/azurite/Dockerfile-azurite-version)
- [testing/minio-container/src/main/resources/org/projectnessie/minio/Dockerfile-minio-version](testing/minio-container/src/main/resources/org/projectnessie/minio/Dockerfile-minio-version)
- [testing/nessie-container/src/main/resources/org/projectnessie/testing/nessie/Dockerfile-nessie-version](testing/nessie-container/src/main/resources/org/projectnessie/testing/nessie/Dockerfile-nessie-version)

</details>



This guide provides comprehensive instructions for deploying Project Nessie in various environments. It covers Docker containers, Kubernetes with Helm, standalone JAR deployment, and explains key configuration options for each method. For information about storage backend configuration specifically, see [Storage Backends](#2.2).

## Overview of Deployment Options

Project Nessie can be deployed in several ways, each suited for different environments and use cases:

```mermaid
flowchart TB
    subgraph "Deployment Options"
        direction TB
        Docker["Docker Deployment"]
        K8s["Kubernetes Deployment"]
        Standalone["Standalone JAR"]
        
        Docker --> Compose["Docker Compose"]
        Docker --> SingleContainer["Single Container"]
        
        K8s --> Helm["Helm Chart"]
        
        subgraph "Storage Backends"
            InMem["In-Memory"]
            RocksDB["RocksDB"]
            Postgres["PostgreSQL/JDBC"]
            Mongo["MongoDB"]
            DynamoDB["DynamoDB"]
            Cassandra["Cassandra"]
            BigTable["BigTable"]
        end
        
        subgraph "Authentication"
            NoAuth["No Authentication"]
            Keycloak["Keycloak"]
            Authelia["Authelia"]
            Generic["Generic OIDC"]
        end
        
        Docker --> Storage1["Storage Selection"]
        K8s --> Storage2["Storage Selection"]
        Standalone --> Storage3["Storage Selection"]
        
        Storage1 & Storage2 & Storage3 --> "Storage Backends"
        
        Docker & K8s & Standalone --> Auth["Authentication Selection"]
        Auth --> "Authentication"
    end
```

Sources:
- [helm/nessie/values.yaml]()
- [docker/in_memory/docker-compose.yml]()
- [docker/all-in-one/docker-compose.yml]()
- [docker/catalog-auth-s3-otel/docker-compose.yml]()

## System Requirements

Before deploying Nessie, ensure your environment meets these requirements:

| Component | Requirement |
|-----------|-------------|
| Java      | Minimum Java 17, Java 21 recommended |
| CPU       | Minimum 4 CPUs, 8 CPUs recommended |
| Memory    | Minimum 4 GB RAM, 8 GB RAM recommended |
| Operating Systems | Linux (production), macOS (development), Windows (not supported) |

Sources:
- [site/in-dev/configuration.md:41-62]()
- [site/docs/downloads/index.md:62-63]()

## Docker Deployment

Docker is the simplest way to deploy Nessie, providing pre-configured images for various scenarios.

### Single Container Deployment

For a quick in-memory deployment:

```bash
docker run -p 19120:19120 -p 9000:9000 ghcr.io/projectnessie/nessie:0.104.1
```

The Nessie server exposes:
- Port 19120: API endpoint for client communications
- Port 9000: Management port for metrics and health checks

### Docker Compose Deployment

Nessie provides several Docker Compose examples for common deployment scenarios:

```mermaid
flowchart LR
    subgraph "Docker Compose Examples"
        direction TB
        All["All-in-One
        Comprehensive demo with Postgres, 
        Keycloak, Spark, CLI"]
        
        CatS3Auth["Catalog + S3 + Auth
        S3 catalog with Keycloak auth"]
        
        CLI["CLI Example
        Simple CLI integration"]
        
        HTTPS["NGINX HTTPS
        Secure TLS setup"]
        
        Backends["Storage Backends
        MongoDB, DynamoDB, etc."]
        
        Tel["Telemetry
        Jaeger tracing setup"]
    end
    
    Client["Client Applications"] --> All
    Client --> CatS3Auth
    Client --> CLI
    Client --> HTTPS
    Client --> Backends
    Client --> Tel
```

Sources:
- [docker/all-in-one/docker-compose.yml]()
- [docker/catalog-auth-s3-otel/docker-compose.yml]()
- [docker/cli/docker-compose.yml]()
- [docker/catalog-auth-s3/docker-compose.yml]()
- [docker/catalog-nginx-https/docker-compose.yml]()
- [docker/mongodb/docker-compose.yml]()
- [docker/dynamodb/docker-compose.yml]()
- [docker/telemetry/docker-compose.yml]()

#### Basic In-Memory Example

```bash
# Create a docker-compose.yml file
cat > docker-compose.yml << 'EOF'
version: '3'
services:
  nessie:
    image: ghcr.io/projectnessie/nessie:0.104.1
    ports:
      - "19120:19120"
      - "9000:9000"
    environment:
      - nessie.version.store.type=IN_MEMORY
EOF

# Start Nessie
docker-compose up
```

Sources:
- [docker/in_memory/docker-compose.yml]()

#### Authentication with Keycloak

```bash
# Create a docker-compose.yml file with Keycloak for authentication
cat > docker-compose.yml << 'EOF'
version: '3'
services:
  nessie:
    image: ghcr.io/projectnessie/nessie:0.104.1
    ports:
      - "19120:19120"
      - "9000:9000"
    depends_on:
      keycloak:
        condition: service_healthy
    environment:
      NESSIE_VERSION_STORE_TYPE: IN_MEMORY
      NESSIE_SERVER_AUTHENTICATION_ENABLED: true
      QUARKUS_OIDC_AUTH_SERVER_URL: http://keycloak:8080/realms/iceberg
      QUARKUS_OIDC_CLIENT_ID: client1
      QUARKUS_OIDC_TOKEN_ISSUER: http://127.0.0.1:8080/realms/iceberg
  
  keycloak:
    image: quay.io/keycloak/keycloak:26.2.4
    ports:
      - "8080:8080"
    environment:
      KC_BOOTSTRAP_ADMIN_USERNAME: admin
      KC_BOOTSTRAP_ADMIN_PASSWORD: admin
    volumes:
      - ./config:/opt/keycloak/data/import
    command: [
      "start-dev",
      "--features=token-exchange",
      "--import-realm",
      "--health-enabled=true"
    ]
EOF

# Start Nessie with Keycloak
docker-compose up
```

Sources:
- [docker/authn-keycloak/docker-compose.yml]()

#### Complete Data Lake Setup

For a comprehensive setup with S3 object storage, authentication, and observability:

```bash
# Use the catalog-auth-s3-otel example
docker-compose -f docker/catalog-auth-s3-otel/docker-compose.yml up
```

This setup includes:
- Nessie server with catalog service
- MinIO (S3-compatible object storage)
- Keycloak for authentication
- Jaeger for tracing
- Prometheus for metrics
- Grafana for dashboards

Sources:
- [docker/catalog-auth-s3-otel/docker-compose.yml]()
- [docker/all-in-one/docker-compose.yml]()

### Docker Configuration Options

Configure Nessie in Docker using environment variables:

```bash
docker run -p 19120:19120 \
  --env NESSIE_VERSION_STORE_TYPE=JDBC \
  --env QUARKUS_DATASOURCE_POSTGRESQL_JDBC_URL="jdbc:postgresql://host.com:5432/db" \
  --env QUARKUS_DATASOURCE_POSTGRESQL_USERNAME="postgres" \
  --env QUARKUS_DATASOURCE_POSTGRESQL_PASSWORD="postgres" \
  ghcr.io/projectnessie/nessie
```

Note: Environment variable names are derived from the property names by converting to uppercase and replacing dots with underscores. For example, `nessie.version.store.type` becomes `NESSIE_VERSION_STORE_TYPE`.

Sources:
- [site/in-dev/configuration.md:12-38]()

## Kubernetes Deployment with Helm

Nessie provides a Helm chart for deploying on Kubernetes clusters.

### Installing the Helm Chart

```bash
# Add the Nessie Helm repository
helm repo add nessie https://charts.projectnessie.org/
helm repo update

# Install Nessie with default settings
helm install my-nessie nessie/nessie

# Install Nessie with custom values
helm install my-nessie nessie/nessie -f my-values.yaml
```

### Helm Chart Structure

```mermaid
flowchart TD
    subgraph "Helm Chart Components"
        Deployment["deployment.yaml
        Main Nessie server pod"]
        
        ConfigMap["configmap.yaml
        Configuration properties"]
        
        Service["service.yaml
        Kubernetes services"]
        
        Storage["storage.yaml
        PVCs for RocksDB/logs"]
        
        Ingress["ingress.yaml
        External access"]
        
        SA["serviceaccount.yaml
        Service account"]
        
        HPA["hpa.yaml
        Autoscaling"]
        
        SM["servicemonitor.yaml
        Prometheus integration"]
    end
    
    Values["values.yaml
    Configuration options"] --> ConfigMap
    Values --> Deployment
    Values --> Service
    Values --> Storage
    Values --> Ingress
    Values --> SA
    Values --> HPA
    Values --> SM
    
    ConfigMap --> Deployment
    SA --> Deployment
    Storage --> Deployment
    
    Deployment --> Service
    Service --> Ingress
    Deployment --> HPA
    Service --> SM
```

Sources:
- [helm/nessie/templates/deployment.yaml]()
- [helm/nessie/templates/configmap.yaml]()
- [helm/nessie/templates/service.yaml]()
- [helm/nessie/templates/storage.yaml]()
- [helm/nessie/templates/ingress.yaml]()
- [helm/nessie/templates/serviceaccount.yaml]()
- [helm/nessie/templates/hpa.yaml]()
- [helm/nessie/templates/servicemonitor.yaml]()

### Key Helm Chart Configuration Options

Below are the most important configuration options in `values.yaml`:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `replicaCount` | Number of Nessie server replicas | `1` |
| `versionStoreType` | Backend storage type (IN_MEMORY, ROCKSDB, JDBC2, MONGODB2, etc.) | `IN_MEMORY` |
| `image.repository` | Nessie server image repository | `ghcr.io/projectnessie/nessie` |
| `image.tag` | Nessie server image tag | Chart version |
| `service.type` | Kubernetes service type | `ClusterIP` |
| `ingress.enabled` | Enable Kubernetes ingress | `false` |
| `persistence.enabled` | Enable persistent storage (for RocksDB) | `false` |
| `catalog.enabled` | Enable catalog service | `false` |
| `catalog.iceberg.defaultWarehouse` | Default warehouse name for catalog | `""` |
| `authentication.enabled` | Enable authentication | `false` |
| `metrics.enabled` | Enable metrics collection | `true` |
| `tracing.enabled` | Enable distributed tracing | `false` |

For storage-specific configuration, refer to the respective sections in the `values.yaml` file:
- `rocksdb` - RocksDB settings
- `jdbc` - JDBC (PostgreSQL, MySQL, etc.) settings
- `mongodb` - MongoDB settings
- `dynamodb` - DynamoDB settings
- `cassandra` - Cassandra settings
- `bigtable` - Google BigTable settings

Sources:
- [helm/nessie/values.yaml]()
- [helm/nessie/ci/inmemory-values.yaml]()
- [helm/nessie/ci/rocksdb-values.yaml]()

### Example Helm Values File

```yaml
# Example values.yaml for PostgreSQL backend with catalog service
versionStoreType: JDBC2
replicaCount: 2

jdbc:
  jdbcUrl: jdbc:postgresql://postgres-svc:5432/nessie
  secret:
    name: nessie-db-creds
    username: username
    password: password

catalog:
  enabled: true
  iceberg:
    defaultWarehouse: warehouse1
    warehouses:
    - name: warehouse1
      location: s3://my-bucket/warehouse
  
  storage:
    s3:
      defaultOptions:
        region: us-west-2
        authType: STATIC
        accessKeySecret:
          name: nessie-s3-creds
          awsAccessKeyId: aws_access_key_id
          awsSecretAccessKey: aws_secret_access_key

authentication:
  enabled: true
  oidcAuthServerUrl: https://keycloak.example.com/realms/nessie
  oidcClientId: nessie-server

metrics:
  enabled: true
  tags:
    service: nessie
    environment: production
```

Sources:
- [helm/nessie/values.yaml]()

## Standalone JAR Deployment

For environments without containers, deploy Nessie as a standalone JAR:

```bash
# Download the Nessie server JAR
curl -L -o nessie-quarkus-0.104.1-runner.jar \
  https://github.com/projectnessie/nessie/releases/download/nessie-0.104.1/nessie-quarkus-0.104.1-runner.jar

# Start Nessie with default settings (in-memory backend)
java -jar nessie-quarkus-0.104.1-runner.jar

# Start Nessie with PostgreSQL backend
java -Dnessie.version.store.type=JDBC2 \
  -Dnessie.version.store.persist.jdbc.datasource=postgresql \
  -Dquarkus.datasource.postgresql.jdbc.url=jdbc:postgresql://localhost:5432/nessie \
  -Dquarkus.datasource.postgresql.username=postgres \
  -Dquarkus.datasource.postgresql.password=postgres \
  -jar nessie-quarkus-0.104.1-runner.jar
```

Sources:
- [site/docs/downloads/index.md:62-68]()
- [servers/quarkus-server/src/main/resources/application.properties]()

## Configuration Reference

Nessie's configuration is controlled through properties that can be set via:
- Environment variables in Docker/Kubernetes
- System properties when running the JAR
- `application.properties` file

### Core Configuration Options

| Property | Description | Default |
|----------|-------------|---------|
| `nessie.version.store.type` | Version store backend type | `IN_MEMORY` |
| `nessie.server.default-branch` | Default branch name | `main` |
| `quarkus.http.port` | API port | `19120` |
| `quarkus.management.port` | Management port | `9000` |
| `nessie.server.authentication.enabled` | Enable authentication | `false` |
| `nessie.server.authorization.enabled` | Enable authorization | `false` |

### Authentication Configuration

| Property | Description | Default |
|----------|-------------|---------|
| `quarkus.oidc.auth-server-url` | OIDC server URL | |
| `quarkus.oidc.client-id` | OIDC client ID | |
| `quarkus.oidc.credentials.secret` | OIDC client secret | |
| `quarkus.oidc.token.issuer` | OIDC token issuer | |

### Catalog Service Configuration

| Property | Description | Default |
|----------|-------------|---------|
| `nessie.catalog.default-warehouse` | Default warehouse name | |
| `nessie.catalog.warehouses.<name>.location` | Warehouse location URI | |
| `nessie.catalog.service.s3.default-options.*` | S3 settings | |
| `nessie.catalog.service.gcs.default-options.*` | GCS settings | |
| `nessie.catalog.service.adls.default-options.*` | ADLS settings | |

Sources:
- [servers/quarkus-server/src/main/resources/application.properties]()

## Monitoring and Observability

Nessie provides comprehensive monitoring and observability features:

```mermaid
flowchart TD
    subgraph "Observability Components"
        direction TB
        Metrics["Metrics
        Prometheus Endpoint
        /q/metrics"]
        
        Health["Health Checks
        Readiness & Liveness
        /q/health"]
        
        Logging["Logging
        Console & File"]
        
        Tracing["Distributed Tracing
        OpenTelemetry/Jaeger"]
        
        Events["Events System
        Catalog Events"]
    end
    
    Prometheus["Prometheus"] --> Metrics
    Grafana["Grafana"] --> Prometheus
    
    K8s["Kubernetes"] --> Health
    
    Jaeger["Jaeger"] --> Tracing
    
    Processor["Event Processor"] --> Events
```

### Metrics

Nessie exposes Prometheus metrics at `/q/metrics` on the management port (default: 9000). Enable metrics with:

```yaml
# In Helm values.yaml
metrics:
  enabled: true
  tags:
    service: nessie
    environment: production
```

### Logging

Configure logging with:

```yaml
# In Helm values.yaml
log:
  level: INFO
  console:
    enabled: true
    json: false
    format: "%d{yyyy-MM-dd HH:mm:ss,SSS} %-5p [%c{3.}] (%t) %s%e%n"
  file:
    enabled: true
    json: false
    fileName: nessie.log
    rotation:
      maxFileSize: 100Mi
      maxBackupIndex: 5
```

### Tracing

Enable distributed tracing with:

```yaml
# In Helm values.yaml
tracing:
  enabled: true
  endpoint: http://jaeger:4317
  sample: all  # all, none, or a ratio like 0.1
  attributes:
    service.name: nessie
```

Sources:
- [docker/catalog-auth-s3-otel/docker-compose.yml]()
- [docker/telemetry/docker-compose.yml]()
- [helm/nessie/values.yaml]()

## Security Configuration

### Authentication Setup

Nessie supports OpenID Connect (OIDC) for authentication. Examples of supported providers:

1. **Keycloak**:
```yaml
# In Docker Compose
environment:
  - nessie.server.authentication.enabled=true
  - quarkus.oidc.auth-server-url=http://keycloak:8080/realms/iceberg
  - quarkus.oidc.client-id=client1
  - quarkus.oidc.token.issuer=http://127.0.0.1:8080/realms/iceberg
```

2. **Authelia**:
```yaml
# In Docker Compose
environment:
  NESSIE_SERVER_AUTHENTICATION_ENABLED: true
  QUARKUS_OIDC_AUTH_SERVER_URL: http://authelia:9091
  QUARKUS_OIDC_CLIENT_ID: nessie-client
  QUARKUS_OIDC_CREDENTIALS_SECRET: s3cr3t
```

Sources:
- [docker/authn-keycloak/docker-compose.yml]()
- [docker/authn-authelia/docker-compose.yml]()

### Authorization Rules

Nessie provides fine-grained authorization with CEL (Common Expression Language) rules:

```yaml
# In Docker Compose
environment:
  - nessie.server.authorization.enabled=true
  - nessie.server.authorization.rules.client1=role=='service-account-client1'
  - nessie.server.authorization.rules.client2=role=='service-account-client2' && !path.startsWith('sales')
  - nessie.server.authorization.rules.client3=role=='service-account-client3' && !path.startsWith('eng')
```

Available variables in rule expressions:
- `op`: Operation type (e.g., `VIEW_REFERENCE`, `COMMIT_CHANGE_AGAINST_REFERENCE`)
- `role`: User's role
- `ref`: Branch/tag name
- `path`: Content key path

Sources:
- [docker/catalog-auth-s3-otel/docker-compose.yml:104-111]()
- [servers/quarkus-server/src/main/resources/application.properties:138-178]()

### Secrets Management

Nessie supports various ways to manage secrets:

1. **Environment Variables**: Directly in container environments
2. **Java Keystore**: For standalone deployments
3. **External Secrets Managers**:
   - Hashicorp Vault
   - AWS Secrets Manager
   - Google Cloud Secret Manager
   - Azure Key Vault

Example with Vault:

```properties
# Reference secrets with URN notation
nessie.catalog.service.s3.default-options.access-key=urn:nessie-secret:vault:secret/nessie-secrets/s3
```

Sources:
- [servers/quarkus-server/src/main/resources/application.properties:22-65]()
- [helm/nessie/values.yaml:373-389]()

## Troubleshooting

Common issues and solutions:

| Issue | Solution |
|-------|----------|
| Server won't start | Check Java version (minimum Java 17), verify OS compatibility |
| Connection refused | Ensure ports 19120 and 9000 are accessible |
| Authentication failure | Verify OIDC configuration, check token issuer URL |
| Database connection error | Check database credentials and connection string |
| Out of memory | Increase JVM heap size with `-Xmx` option |

Health check endpoints:
- `/q/health/live`: Liveness check
- `/q/health/ready`: Readiness check
- `/q/metrics`: Prometheus metrics

Sources:
- [docker/catalog-auth-s3-otel/docker-compose.yml:112-116]()
- [helm/nessie/templates/deployment.yaml:132-152]()

---

