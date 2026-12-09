<!-- source: DeepWiki mcp.deepwiki.com · repo pachyderm/pachyderm · page 6 Deployment and Configuration · fetched 2026-11-28 -->

# Deployment and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [etc/helm/examples/local-dev-values.yaml](etc/helm/examples/local-dev-values.yaml)
- [etc/helm/pachyderm/Chart.yaml](etc/helm/pachyderm/Chart.yaml)
- [etc/helm/pachyderm/templates/_helpers.tpl](etc/helm/pachyderm/templates/_helpers.tpl)
- [etc/helm/pachyderm/templates/cloudsqlAuthProxy/deployment.yaml](etc/helm/pachyderm/templates/cloudsqlAuthProxy/deployment.yaml)
- [etc/helm/pachyderm/templates/console/deployment.yaml](etc/helm/pachyderm/templates/console/deployment.yaml)
- [etc/helm/pachyderm/templates/console/secret.yaml](etc/helm/pachyderm/templates/console/secret.yaml)
- [etc/helm/pachyderm/templates/console/service.yaml](etc/helm/pachyderm/templates/console/service.yaml)
- [etc/helm/pachyderm/templates/etcd/statefulset.yaml](etc/helm/pachyderm/templates/etcd/statefulset.yaml)
- [etc/helm/pachyderm/templates/pachd/deployment.yaml](etc/helm/pachyderm/templates/pachd/deployment.yaml)
- [etc/helm/pachyderm/templates/pachd/service.yaml](etc/helm/pachyderm/templates/pachd/service.yaml)
- [etc/helm/pachyderm/templates/pgbouncer/deployment.yaml](etc/helm/pachyderm/templates/pgbouncer/deployment.yaml)
- [etc/helm/pachyderm/templates/proxy/deployment.yaml](etc/helm/pachyderm/templates/proxy/deployment.yaml)
- [etc/helm/pachyderm/templates/tests/test-connection.yaml](etc/helm/pachyderm/templates/tests/test-connection.yaml)
- [etc/helm/pachyderm/values.schema.json](etc/helm/pachyderm/values.schema.json)
- [etc/helm/pachyderm/values.yaml](etc/helm/pachyderm/values.yaml)
- [etc/helm/test/local_test.go](etc/helm/test/local_test.go)
- [etc/kubernetes-prometheus/manifests-all.yaml](etc/kubernetes-prometheus/manifests-all.yaml)
- [etc/testing/circle/build.sh](etc/testing/circle/build.sh)
- [etc/testing/circle/deploy_test.sh](etc/testing/circle/deploy_test.sh)
- [etc/testing/circle/helm-values.yaml](etc/testing/circle/helm-values.yaml)
- [etc/testing/circle/install.sh](etc/testing/circle/install.sh)
- [etc/testing/circle/kube_debug.sh](etc/testing/circle/kube_debug.sh)
- [etc/testing/circle/rootless_test.sh](etc/testing/circle/rootless_test.sh)
- [etc/testing/circle/start-minikube.sh](etc/testing/circle/start-minikube.sh)
- [etc/testing/circle/upload_stats.sh](etc/testing/circle/upload_stats.sh)
- [etc/testing/examples.sh](etc/testing/examples.sh)
- [etc/testing/gatekeeper.yaml](etc/testing/gatekeeper.yaml)
- [etc/testing/lint.sh](etc/testing/lint.sh)
- [etc/testing/opa-constraints.yaml](etc/testing/opa-constraints.yaml)
- [etc/testing/opa-policies/limts-and-requests.yaml](etc/testing/opa-policies/limts-and-requests.yaml)
- [etc/testing/opa-policies/required-probes.yaml](etc/testing/opa-policies/required-probes.yaml)

</details>



This document provides detailed information on deploying and configuring Pachyderm across various environments. It covers Helm-based deployment options, configuration parameters, storage backend choices, cloud provider-specific settings, and post-deployment steps. For information on using the deployed system, see [Key Concepts](#1.1).

## Deployment Architecture

The following diagram illustrates the components deployed in a typical Pachyderm cluster and how they relate to each other:

```mermaid
graph TD
    Client["Client Applications"] -->|"Uses"| PachCTL["pachctl CLI"]
    PachCTL -->|"API Requests"| PachdServer["pachd Server"]

    subgraph "Kubernetes Cluster"
        PachdServer -->|"Uses"| ETCD["etcd StatefulSet"]
        PachdServer -->|"Uses"| PostgreSQL["PostgreSQL StatefulSet"]
        PachdServer -->|"Uses"| PGBouncer["PG Bouncer Deployment"]
        
        ConsoleUI["Console Deployment"] -->|"API Requests"| PachdServer
        
        PachydermProxy["Pachyderm Proxy"] -->|"Routes to"| PachdServer
        PachydermProxy -->|"Routes to"| ConsoleUI
        
        subgraph "Services"
            PachdService["pachd Service"] -->|"Exposes"| PachdServer
            ETCDService["etcd Service"] -->|"Exposes"| ETCD
            PGBouncerService["pg-bouncer Service"] -->|"Exposes"| PGBouncer
            ConsoleService["console Service"] -->|"Exposes"| ConsoleUI
            ProxyService["pachyderm-proxy Service"] -->|"Exposes"| PachydermProxy
        end
    end

    subgraph "Storage"
        PachdServer -->|"Writes to"| ObjectStorage["Object Storage"]
        ObjectStorage -->|"Can be"| S3Storage["S3 Storage"]
        ObjectStorage -->|"Can be"| GCSStorage["GCS Storage"]
        ObjectStorage -->|"Can be"| AzureStorage["Azure Blob Storage"]
        ObjectStorage -->|"Can be"| LocalStorage["Local Storage"]
    end
```

Sources: [etc/helm/pachyderm/Chart.yaml](), [etc/helm/pachyderm/values.yaml](), [etc/helm/pachyderm/templates/pachd/deployment.yaml](), [etc/helm/pachyderm/templates/etcd/statefulset.yaml](), [etc/helm/pachyderm/templates/pgbouncer/deployment.yaml](), [etc/helm/pachyderm/templates/console/deployment.yaml]()

## Deployment Methods

### Helm Chart Deployment

The primary and recommended method to deploy Pachyderm is using the Helm chart located in the repository. This method provides extensive customization options through the values.yaml file.

Basic installation with default settings:

```bash
helm install pachyderm etc/helm/pachyderm --set deployTarget=<target>
```

Where `<target>` must be one of: `LOCAL`, `GOOGLE`, `AMAZON`, `MICROSOFT`, or `CUSTOM`.

For more complex configurations, create a custom values file:

```bash
helm install pachyderm etc/helm/pachyderm -f my-values.yaml
```

### Local Development Deployment

For local development and testing, Pachyderm provides convenience commands in the Makefile:

```bash
make launch-dev
```

This command deploys Pachyderm to a local Kubernetes cluster with development-friendly settings. It uses the values file in [etc/helm/examples/local-dev-values.yaml:1-33]().

Sources: [Makefile:172-178]()

## Configuration Options

### Helm Configuration Flow

The following diagram illustrates how configuration from the `values.yaml` file flows to the deployed Kubernetes resources:

```mermaid
graph TD
    ValuesYAML["values.yaml"] -->|"Applied to"| HelmChart["Helm Chart"]
    HelmChart -->|"Creates"| K8sResources["Kubernetes Resources"]

    subgraph "Main Configuration Sections"
        ValuesYAML --> DeployTarget["deployTarget (Storage Type)"]
        ValuesYAML --> GlobalConfig["global (PostgreSQL, Image Settings)"]
        ValuesYAML --> PachdConfig["pachd (Main Server Config)"]
        ValuesYAML --> ETCDConfig["etcd (Metadata Storage)"]
        ValuesYAML --> ConsoleConfig["console (Web UI)"]
        ValuesYAML --> IngressConfig["ingress (External Access)"]
    end

    DeployTarget -->|"Determines"| StorageBackend["Storage Backend"]
    GlobalConfig -->|"Configures"| PGSettings["PostgreSQL Settings"]
    GlobalConfig -->|"Configures"| ImageSettings["Image Registry Settings"]
    
    PachdConfig -->|"Creates"| PachdDeployment["pachd Deployment"]
    PachdConfig -->|"Creates"| PachdService["pachd Service"]
    PachdConfig -->|"Sets"| ResourceLimits["Resource Limits"]
    PachdConfig -->|"Sets"| StorageDetails["Storage Details"]
    
    ETCDConfig -->|"Creates"| ETCDStatefulSet["etcd StatefulSet"]
    ETCDConfig -->|"Creates"| ETCDService["etcd Service"]
    
    ConsoleConfig -->|"Creates"| ConsoleDeployment["Console Deployment"]
    ConsoleConfig -->|"Creates"| ConsoleService["Console Service"]
    
    IngressConfig -->|"Creates"| IngressResource["Ingress Resource"]
```

Sources: [etc/helm/pachyderm/values.yaml](), [etc/helm/pachyderm/values.schema.json](), [etc/helm/pachyderm/templates/_helpers.tpl]()

### Storage Configuration

The most important configuration setting is the `deployTarget`, which determines the storage backend used by Pachyderm. This is processed by the helper function `pachyderm.storageBackend` in [etc/helm/pachyderm/templates/_helpers.tpl:7-24]().

```mermaid
graph TD
    DeployTarget["deployTarget Setting"] -->|"Determines"| StorageBackend["Storage Backend"]
    
    StorageBackend -->|"Option 1"| LOCAL["LOCAL"]
    StorageBackend -->|"Option 2"| AMAZON["AMAZON (S3)"]
    StorageBackend -->|"Option 3"| GOOGLE["GOOGLE (GCS)"]
    StorageBackend -->|"Option 4"| MICROSOFT["MICROSOFT (Azure)"]
    StorageBackend -->|"Option 5"| CUSTOM["CUSTOM"]

    LOCAL -->|"Requires"| HostPathConfig["pachd.storage.local.hostPath"]
    
    AMAZON -->|"Requires"| S3Config["pachd.storage.amazon.*"]
    S3Config -->|"Setting"| S3Bucket["bucket"]
    S3Config -->|"Setting"| S3Region["region"]
    S3Config -->|"Setting"| S3Creds["id & secret"]
    
    GOOGLE -->|"Requires"| GCSConfig["pachd.storage.google.*"]
    GCSConfig -->|"Setting"| GCSBucket["bucket"]
    GCSConfig -->|"Setting"| GCSCred["cred (Service Account JSON)"]
    
    MICROSOFT -->|"Requires"| AzureConfig["pachd.storage.microsoft.*"]
    AzureConfig -->|"Setting"| AzureContainer["container"]
    AzureConfig -->|"Setting"| AzureCreds["id & secret"]
    
    CUSTOM -->|"Requires"| StorageURLConfig["pachd.storage.storageURL"]
```

Sources: [etc/helm/pachyderm/values.yaml:7-8](), [etc/helm/pachyderm/templates/pachd/deployment.yaml:53-56](), [etc/helm/pachyderm/templates/pachd/deployment.yaml:105-118]()

#### Storage Configuration Examples

Below are examples of storage configuration for different environments:

##### Local Storage (Development)

```yaml
deployTarget: LOCAL
pachd:
  storage:
    local:
      hostPath: /var/pachyderm-data
```

##### Amazon S3

```yaml
deployTarget: AMAZON
pachd:
  storage:
    storageURL: s3://my-bucket?region=us-west-2
    amazon:
      bucket: my-bucket
      region: us-west-2
      id: AKIAIOSFODNN7EXAMPLE
      secret: wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY
```

##### Google Cloud Storage

```yaml
deployTarget: GOOGLE
pachd:
  storage:
    google:
      bucket: my-gcs-bucket
```

##### Azure Blob Storage

```yaml
deployTarget: MICROSOFT
pachd:
  storage:
    microsoft:
      container: my-container
      id: my-account-name
      secret: my-account-key
```

### PostgreSQL Configuration

PostgreSQL settings are configured in the `global.postgresql` section of values.yaml:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `postgresqlUsername` | Username for PostgreSQL | `pachyderm` |
| `postgresqlPassword` | Password for PostgreSQL user | `insecure-user-password` |
| `postgresqlDatabase` | Database name | `pachyderm` |
| `postgresqlHost` | PostgreSQL hostname | `postgres` |
| `postgresqlPort` | PostgreSQL port | `5432` |
| `postgresqlSSL` | SSL mode for PostgreSQL connections | `prefer` |

Sources: [etc/helm/pachyderm/values.yaml:9-44](), [etc/helm/pachyderm/templates/pachd/deployment.yaml:61-82](), [etc/helm/pachyderm/templates/pgbouncer/deployment.yaml]()

### ETCD Configuration

ETCD is configured in the `etcd` section:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `dynamicNodes` | Number of ETCD replicas | `1` |
| `storageClass` | Kubernetes storage class | `""` |
| `storageSize` | Size of storage volumes | `10Gi` |
| `resources.requests` | Resource requests | `{}` |
| `resources.limits` | Resource limits | `{}` |

Sources: [etc/helm/pachyderm/values.yaml:571-620](), [etc/helm/pachyderm/templates/etcd/statefulset.yaml]()

### Console (Web UI) Configuration

The Console UI is configured in the `console` section:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `enabled` | Enable/disable Console | `true` |
| `image.repository` | Console image repository | `pachyderm/haberdashery` |
| `image.tag` | Console image tag | `Chart.AppVersion` |
| `service.type` | Service type | `ClusterIP` |
| `config.oauthClientID` | OAuth client ID | `console` |

Sources: [etc/helm/pachyderm/values.yaml:523-563](), [etc/helm/pachyderm/templates/console/deployment.yaml](), [etc/helm/pachyderm/templates/console/service.yaml]()

### Authentication and Authorization

To enable authentication:

```yaml
pachd:
  activateAuth: true
  oauthClientID: "pachd"
```

For more advanced authentication including external identity providers, see [Authentication](#5.1).

Sources: [etc/helm/pachyderm/templates/pachd/deployment.yaml:231-287]()

### Ingress Configuration

To expose Pachyderm externally with an ingress:

```yaml
ingress:
  enabled: true
  host: "pachd.example.com"
  tls:
    enabled: true
    secretName: "pachd-tls-cert"
```

Sources: [etc/helm/pachyderm/values.yaml:621-638]()

## Deployment Patterns

Common deployment patterns for different environments:

```mermaid
graph TD
    subgraph "Local Development"
        LocalK8s["Minikube/Kind"] --> LocalDeploy["Helm with LOCAL target"]
        LocalDeploy --> MinioDeploy["Minio for Object Storage"]
        LocalDeploy --> LocalPG["Local PostgreSQL"]
        LocalDeploy --> LocalETCD["Local etcd"]
    end
    
    subgraph "AWS Production"
        EKS["Amazon EKS"] --> AWSHelmDeploy["Helm with AMAZON target"]
        AWSHelmDeploy --> S3Storage["S3 Bucket"]
        AWSHelmDeploy --> RDSOption["Amazon RDS PostgreSQL"]
        AWSHelmDeploy --> EKSLoadBalancer["ELB/ALB for Ingress"]
    end
    
    subgraph "GCP Production"
        GKE["Google GKE"] --> GCPHelmDeploy["Helm with GOOGLE target"]
        GCPHelmDeploy --> GCSStorage["GCS Bucket"]
        GCPHelmDeploy --> CloudSQLOption["Cloud SQL PostgreSQL"]
        GCPHelmDeploy --> GCPIngress["GCP Load Balancer"]
    end
    
    subgraph "Azure Production"
        AKS["Azure AKS"] --> AzureHelmDeploy["Helm with MICROSOFT target"]
        AzureHelmDeploy --> AzureBlobStorage["Azure Blob Storage"]
        AzureHelmDeploy --> AzureDBOption["Azure Database for PostgreSQL"]
        AzureHelmDeploy --> AzureLoadBalancer["Azure Load Balancer"]
    end
```

### Cloud Provider-Specific Configurations

#### AWS (EKS) Deployment

```yaml
deployTarget: AMAZON
pachd:
  storage:
    amazon:
      bucket: my-pachyderm-data
      region: us-west-2
  service:
    type: LoadBalancer
etcd:
  storageClass: "gp2"  # AWS EBS storage class
  storageSize: 500Gi   # Recommended size for AWS
```

The Makefile provides helper commands for setting up AWS resources:
```bash
make amazon-cluster
```

Sources: [Makefile:340-360]()

#### Google Cloud (GKE) Deployment

```yaml
deployTarget: GOOGLE
pachd:
  storage:
    google:
      bucket: my-pachyderm-data
  service:
    type: LoadBalancer
etcd:
  storageClass: "standard"  # GCE Persistent Disk
  storageSize: 50Gi         # Recommended for GCP
```

The Makefile provides helper commands for setting up GCP resources:
```bash
make google-cluster
```

Sources: [Makefile:340-348]()

#### Azure (AKS) Deployment

```yaml
deployTarget: MICROSOFT
pachd:
  storage:
    microsoft:
      container: my-pachyderm-container
  service:
    type: LoadBalancer
etcd:
  storageClass: "managed-premium"  # Azure Disk
  storageSize: 256Gi               # Recommended for Azure
```

The Makefile provides helper commands for setting up Azure resources:
```bash
make microsoft-cluster
```

Sources: [Makefile:376-381]()

## Advanced Configuration

### Resource Requirements

Set resource requirements for components:

```yaml
pachd:
  resources:
    requests:
      cpu: "2"
      memory: "4G"
    limits:
      cpu: "4"
      memory: "8G"
etcd:
  resources:
    requests:
      cpu: "1"
      memory: "2G"
    limits:
      cpu: "2"
      memory: "4G"
```

### TLS Configuration

Enable TLS for secure communication:

```yaml
pachd:
  tls:
    enabled: true
    secretName: "pachd-tls-cert"
```

### Cloud SQL Auth Proxy

For Google Cloud SQL:

```yaml
cloudsqlAuthProxy:
  enabled: true
  connectionName: "my-project:us-central1:my-postgres-instance"
  port: 5432
  iamLogin: false
```

Sources: [etc/helm/pachyderm/templates/cloudsqlAuthProxy/deployment.yaml]()

### Integration with HPE Determined

Pachyderm can be integrated with HPE Determined for machine learning:

```yaml
determined:
  enabled: true
  detVersion: "0.38.0"
  integrations:
    pachyderm:
      address: "grpc://pachd.default.svc.cluster.local:30650"
```

Sources: [etc/helm/pachyderm/values.yaml:64-496]()

## Post-Deployment Steps

### Verifying the Deployment

After deploying Pachyderm, verify the installation:

1. Check that all pods are running:
   ```bash
   kubectl get pods
   ```

2. Configure the `pachctl` CLI:
   ```bash
   # For LoadBalancer service type
   pachctl config update context <context-name> --pachd-address=<external-ip>:650
   
   # For NodePort service type
   pachctl config update context <context-name> --pachd-address=<node-ip>:30650
   ```

3. Verify that you can communicate with the cluster:
   ```bash
   pachctl version
   ```

### Troubleshooting

Common troubleshooting steps:

1. Check pod logs:
   ```bash
   kubectl logs -l app=pachd
   kubectl logs -l app=etcd
   ```

2. Validate Helm configuration:
   ```bash
   helm get values pachyderm
   ```

3. Check PersistentVolume status:
   ```bash
   kubectl get pv,pvc
   ```

4. Debug networking issues:
   ```bash
   kubectl get services
   kubectl describe service pachd
   ```

Sources: [etc/testing/circle/kube_debug.sh]()

## Summary

Pachyderm's deployment and configuration system is built around Kubernetes and Helm, offering flexibility for various environments from local development to large-scale cloud deployments. The key considerations for a successful deployment are:

1. Selecting the appropriate storage backend for your environment
2. Sizing the resources correctly for your workload
3. Configuring networking and access based on your requirements
4. Setting up authentication and authorization if needed

For additional details on using the deployed Pachyderm system, refer to subsequent sections on the Pachyderm File System ([PFS](#3)) and Pipeline Processing System ([PPS](#4)).

---

