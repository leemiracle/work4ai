<!-- source: DeepWiki mcp.deepwiki.com · repo Security-Onion-Solutions/securityonion · page 5 Docker Environment · fetched 2026-11-19 -->

# Docker Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pillar/top.sls](pillar/top.sls)
- [salt/_modules/telegraf.py](salt/_modules/telegraf.py)
- [salt/allowed_states.map.jinja](salt/allowed_states.map.jinja)
- [salt/common/init.sls](salt/common/init.sls)
- [salt/common/soup_scripts.sls](salt/common/soup_scripts.sls)
- [salt/common/tools/sbin/so-common](salt/common/tools/sbin/so-common)
- [salt/common/tools/sbin/so-image-common](salt/common/tools/sbin/so-image-common)
- [salt/manager/init.sls](salt/manager/init.sls)
- [salt/manager/tools/sbin/soup](salt/manager/tools/sbin/soup)
- [salt/strelka/backend/config.sls](salt/strelka/backend/config.sls)
- [salt/strelka/backend/disabled.sls](salt/strelka/backend/disabled.sls)
- [salt/strelka/backend/files/backend.yaml.jinja](salt/strelka/backend/files/backend.yaml.jinja)
- [salt/strelka/backend/files/logging.yaml.jinja](salt/strelka/backend/files/logging.yaml.jinja)
- [salt/strelka/backend/files/passwords.dat.jinja](salt/strelka/backend/files/passwords.dat.jinja)
- [salt/strelka/backend/files/taste/taste.yara](salt/strelka/backend/files/taste/taste.yara)
- [salt/strelka/backend/init.sls](salt/strelka/backend/init.sls)
- [salt/strelka/backend/sostatus.sls](salt/strelka/backend/sostatus.sls)
- [salt/top.sls](salt/top.sls)
- [setup/so-functions](setup/so-functions)
- [setup/so-setup](setup/so-setup)
- [setup/so-variables](setup/so-variables)
- [setup/so-whiptail](setup/so-whiptail)

</details>



## Purpose and Scope

This document describes Security Onion's Docker-based container infrastructure, including the local registry architecture, image verification process, container deployment mechanisms, and volume management. For information about specific containerized services, see their respective state documentation. For orchestration of containers via Salt, see [Configuration Management (Salt)](#3).

---

## Overview

Security Onion runs all services as Docker containers managed through Salt states. The system maintains a local Docker registry on manager nodes to serve images to distributed deployments and airgap installations. All images are cryptographically verified before deployment.

**Key Components:**
- **Local Registry**: Hostname-based registry at port 5000
- **Image Source**: GitHub Container Registry (`ghcr.io/security-onion-solutions`)
- **Verification**: GPG signature validation for all images
- **Deployment**: Salt state-driven container lifecycle management
- **Storage**: Standardized volume bindings for configuration and data

**Sources:** [salt/common/tools/sbin/so-image-common:11-12](), [setup/so-functions:988-1007]()

---

## Docker Registry Architecture

```mermaid
graph TB
    subgraph "External Sources"
        GHCR["ghcr.io/security-onion-solutions"]
        SIGSERVER["sigs.securityonion.net"]
        KEYSOURCE["GitHub KEYS file"]
    end
    
    subgraph "Manager Node"
        DOWNLOAD["Image Download Process"]
        VERIFY["GPG Signature Verification"]
        LOCALREG["Local Docker Registry<br/>hostname:5000"]
        REGSTORE["/nsm/docker-registry/docker/"]
        REGCONTAINER["so-dockerregistry container"]
    end
    
    subgraph "Grid Nodes"
        SENSOR["Sensor Nodes"]
        SEARCH["Search Nodes"]
        HEAVY["Heavy Nodes"]
        FLEET["Fleet Nodes"]
    end
    
    GHCR -->|"docker pull"| DOWNLOAD
    SIGSERVER -->|".sig files"| VERIFY
    KEYSOURCE -->|"Public Key"| VERIFY
    DOWNLOAD --> VERIFY
    VERIFY -->|"docker tag"| LOCALREG
    VERIFY -->|"docker push"| LOCALREG
    LOCALREG --> REGCONTAINER
    REGCONTAINER --> REGSTORE
    
    LOCALREG -->|"Pull images"| SENSOR
    LOCALREG -->|"Pull images"| SEARCH
    LOCALREG -->|"Pull images"| HEAVY
    LOCALREG -->|"Pull images"| FLEET
```

### Registry Seeding

During installation, the manager node establishes the local registry through `docker_seed_registry()`:

1. **Extract Pre-staged Images** (ISO/airgap): If `/nsm/docker-registry/docker/registry.tar` exists, extract to registry directory
2. **Download Images** (network): Call `update_docker_containers()` with `netinstall` type
3. **Registry Container**: Deploy `so-dockerregistry` container via `registry` Salt state

The registry serves as the single source of truth for all container images in the deployment.

**Sources:** [setup/so-functions:988-1007](), [setup/so-setup:792-796]()

---

## Container Images and Versioning

### Image Naming Convention

```
hostname:5000/security-onion-solutions/so-<service>:<version>[-<suffix>]
```

**Components:**
- `hostname:5000`: Local registry endpoint
- `security-onion-solutions`: Organization namespace
- `so-<service>`: Service-specific container name
- `<version>`: Security Onion version or Elasticsearch version
- `<suffix>`: Optional tag suffix (e.g., for airgap)

### Container Inventory by Node Type

```mermaid
graph LR
    subgraph "Container Lists"
        IMPORT["Import Node Containers"]
        STANDARD["Standard Node Containers"]
    end
    
    subgraph "Import Node (so-import)"
        I1["so-elasticsearch"]
        I2["so-kibana"]
        I3["so-kratos"]
        I4["so-nginx"]
        I5["so-pcaptools"]
        I6["so-suricata"]
        I7["so-zeek"]
        I8["so-elastic-agent"]
    end
    
    subgraph "Standard Nodes"
        S1["so-elastalert"]
        S2["so-kafka"]
        S3["so-logstash"]
        S4["so-redis"]
        S5["so-strelka-backend"]
        S6["so-strelka-manager"]
        S7["+ Import containers"]
    end
    
    IMPORT --> I1
    IMPORT --> I2
    IMPORT --> I3
    IMPORT --> I4
    IMPORT --> I5
    IMPORT --> I6
    IMPORT --> I7
    IMPORT --> I8
    
    STANDARD --> S1
    STANDARD --> S2
    STANDARD --> S3
    STANDARD --> S4
    STANDARD --> S5
    STANDARD --> S6
    STANDARD --> S7
```

The `container_list()` function in `so-image-common` defines different container sets based on node role. Import nodes receive a minimal set (13 containers), while standard deployments include the full stack (18 containers).

**Elasticsearch Version Handling:**

Certain containers (`so-elasticsearch`) use version tags derived from `salt/elasticsearch/defaults.yaml` rather than the Security Onion version. The `update_docker_containers()` function compares versions and uses the highest:

```python
# Pseudo-code representation of version logic
if container in IMAGES_USING_ES_VERSION:
    v1 = extract_version_from("/tmp/sogh/securityonion/salt/elasticsearch/defaults.yaml")
    v2 = extract_version_from("/opt/so/saltstack/default/salt/elasticsearch/defaults.yaml")
    version = compare_es_versions(v1, v2)
else:
    version = SECURITY_ONION_VERSION
```

**Sources:** [salt/common/tools/sbin/so-image-common:14-81](), [salt/common/tools/sbin/so-image-common:143-164]()

---

## Image Verification and Security

### GPG Signature Verification Flow

```mermaid
sequenceDiagram
    participant DL as Docker Pull
    participant INS as Docker Inspect
    participant SIG as Signature Download
    participant GPG as GPG Verification
    participant TAG as Tag & Push
    participant REG as Local Registry
    
    DL->>DL: docker pull ghcr.io/...
    INS->>INS: docker inspect image
    INS->>INS: Extract RepoDigests, Created, RootFS.Layers
    INS->>INS: Write to /root/sosigs/image.txt
    SIG->>SIG: curl sigs.securityonion.net/.../image.sig
    SIG->>SIG: Save to /root/sosigs/image.sig
    GPG->>GPG: gpg --verify image.sig image.txt
    alt Verification Success
        TAG->>TAG: docker tag to hostname:5000/...
        TAG->>REG: docker push to local registry
    else Verification Failure
        GPG->>GPG: Exit with error
    end
```

### Verification Implementation

The `update_docker_containers()` function implements cryptographic verification:

1. **Key Import**: Import GPG keys from `https://raw.githubusercontent.com/Security-Onion-Solutions/securityonion/master/KEYS`
2. **Image Inspection**: Extract container metadata including `RepoDigests`, `Created` timestamp, and `RootFS.Layers`
3. **Signature Download**: Retrieve `.sig` file from `https://sigs.securityonion.net/<version>/<image>.sig`
4. **Verification**: Execute `gpg --verify` against extracted metadata
5. **Rejection**: Exit immediately if verification fails

**Signature Storage:**
- Temporary directory: `/root/sosigs/`
- Per-image files: `<image-name>.txt` (metadata), `<image-name>.sig` (signature)

**User Agent Telemetry:**

During download, curl sends telemetry in the User-Agent header:
```
<CURLTYPE>/<CURRENTVERSION>/<OS>/<kernel-version>
```

Where `CURLTYPE` is typically `soup`, `netinstall`, or `airgap`.

**Sources:** [salt/common/tools/sbin/so-image-common:116-201]()

---

## Container Deployment via Salt

### State-Based Deployment

Each service has a three-tier Salt state structure:

```mermaid
graph TD
    INIT["service/init.sls"]
    ENABLED["service/enabled.sls"]
    DISABLED["service/disabled.sls"]
    CONFIG["service/config.sls"]
    SOSTATUS["service/sostatus.sls"]
    
    INIT -->|"if service.enabled"| ENABLED
    INIT -->|"else"| DISABLED
    ENABLED --> CONFIG
    ENABLED --> SOSTATUS
    ENABLED --> CONTAINER["docker_container.running"]
    DISABLED --> REMOVE["docker_container.absent"]
    
    CONFIG -->|"file.managed"| CONFFILES["/opt/so/conf/service/"]
    SOSTATUS -->|"file.append"| STATUSCONF["/opt/so/conf/so-status/so-status.conf"]
```

**Example: Strelka Backend Deployment**

The `strelka.backend` state demonstrates the standard pattern:

- **init.sls**: Conditionally includes `enabled.sls` or `disabled.sls` based on pillar value `STRELKAMERGED.backend.enabled`
- **enabled.sls**: Declares `docker_container.running` with volume bindings and network settings
- **disabled.sls**: Declares `docker_container.absent` and comments out status tracking
- **config.sls**: Manages configuration files at `/opt/so/conf/strelka/backend/`
- **sostatus.sls**: Appends container name to `/opt/so/conf/so-status/so-status.conf`

**Container State Declaration Pattern:**

```sls
so-<service>:
  docker_container.running:
    - image: {{ MANAGER }}:5000/{{ IMAGE }}
    - hostname: <service>
    - environment:
      - ENV_VAR=value
    - binds:
      - /opt/so/conf/<service>:/etc/<service>:ro
      - /opt/so/log/<service>:/var/log/<service>:rw
      - /nsm/<data>:/data:rw
    - network_mode: host
    - auto_remove: True
    - watch:
      - file: /opt/so/conf/<service>/*
```

**Sources:** [salt/strelka/backend/init.sls:1-14](), [salt/strelka/backend/config.sls:1-59](), [salt/strelka/backend/sostatus.sls:1-22]()

### Top File Orchestration

The `salt/top.sls` file maps containers to node roles:

| Node Role | Docker States Applied |
|-----------|----------------------|
| `*_eval` | `docker`, `docker_clean` |
| `*_manager` | `docker`, `docker_clean`, `registry` |
| `*_sensor` | `docker`, `docker_clean` |
| `*_heavynode` | `docker`, `docker_clean` |
| `*_searchnode` | `docker`, `docker_clean` |

The `docker` state is universally applied to all nodes with correct Salt version, while `registry` state only applies to manager nodes.

**Sources:** [salt/top.sls:46-47](), [salt/top.sls:59-60]()

---

## Volume Management

### Standard Volume Bindings

All containers follow a consistent volume binding pattern:

```mermaid
graph LR
    subgraph "Host Filesystem"
        CONF["/opt/so/conf/&lt;service&gt;/"]
        LOG["/opt/so/log/&lt;service&gt;/"]
        NSM["/nsm/&lt;data-type&gt;/"]
    end
    
    subgraph "Container Filesystem"
        CCONF["/etc/&lt;service&gt;/"]
        CLOG["/var/log/&lt;service&gt;/"]
        CDATA["/data/"]
    end
    
    CONF -->|"Read-Only"| CCONF
    LOG -->|"Read-Write"| CLOG
    NSM -->|"Read-Write"| CDATA
    
    style CONF fill:#f9f9f9
    style LOG fill:#f9f9f9
    style NSM fill:#f9f9f9
```

### Directory Creation During Setup

The `common` state ensures base directories exist with proper ownership:

```yaml
Directory: /opt/so/conf
  Owner: socore (939)
  Group: socore (939)
  Mode: 770

Directory: /opt/so/log
  Owner: root (0)
  Group: root (0)
  Mode: 755

Directory: /opt/so/state
  Owner: socore (939)
  Group: socore (939)
```

**Registry Data Volume:**

The Docker registry container uses persistent storage at `/nsm/docker-registry/docker/` to maintain the image cache across container restarts.

**Sources:** [salt/common/init.sls:43-71](), [setup/so-functions:988-1007]()

---

## Container Lifecycle Management

### Automated Status Monitoring

```mermaid
graph TD
    CRON["Cron: so-status (every minute)"]
    SCRIPT["/usr/sbin/so-status -j"]
    STATUSLOG["/opt/so/log/sostatus/status.log"]
    STATUSCONF["/opt/so/conf/so-status/so-status.conf"]
    
    CRON --> SCRIPT
    SCRIPT --> STATUSCONF
    STATUSCONF -->|"Read container list"| SCRIPT
    SCRIPT -->|"docker ps check"| CONTAINERS["Running Containers"]
    SCRIPT --> STATUSLOG
    
    style STATUSLOG fill:#f9f9f9
    style STATUSCONF fill:#f9f9f9
```

The `/opt/so/conf/so-status/so-status.conf` file maintains the authoritative list of containers that should be monitored. Each service's `sostatus.sls` state appends its container name to this file.

**Status Check Cron:**
```
*/1 * * * * /usr/sbin/so-status -j > /opt/so/log/sostatus/status.log 2>&1
```

**Sources:** [salt/common/init.sls:50-60](), [salt/common/init.sls:209-218]()

### Container Cleanup

The `docker_clean` state runs periodic cleanup via `docker system prune`:

```bash
docker system prune -a -f --volumes
```

This removes:
- Stopped containers
- Unused networks
- Dangling images
- Unused volumes

**Sources:** [salt/manager/tools/sbin/soup:307-311]()

### Update Process During soup

When `soup` runs to update Security Onion:

1. **Stop Highstate**: Disable automatic Salt highstate execution
2. **Update Scripts**: Copy new `so-common`, `so-image-common`, `soup` to `/usr/sbin/`
3. **Download Images**: Execute `update_docker_containers('soup', ...)`
4. **Verify Signatures**: GPG verification for each new image
5. **Push to Registry**: Tag and push verified images to local registry
6. **Apply States**: Run `salt-call state.highstate` to redeploy containers with new images
7. **Re-enable Highstate**: Restore automatic execution

**Sources:** [salt/manager/tools/sbin/soup:383-396](), [salt/common/soup_scripts.sls:1-86]()

---

## Installation and Seeding

### Initial Registry Setup

```mermaid
sequenceDiagram
    participant SETUP as so-setup
    participant SALTCALL as salt-call
    participant IMPORT as import_registry_docker
    participant SEED as docker_seed_registry
    participant REGISTRY as Registry State
    
    SETUP->>IMPORT: Load registry image
    IMPORT->>IMPORT: Check /nsm/.../registry_image.tar
    alt Image exists
        IMPORT->>IMPORT: docker load -i registry_image.tar
    else Need download
        IMPORT->>IMPORT: Download from repository
    end
    
    SETUP->>SALTCALL: state.apply registry
    SALTCALL->>REGISTRY: Deploy so-dockerregistry container
    
    SETUP->>SEED: Seed registry with images
    alt Airgap/ISO
        SEED->>SEED: Extract /nsm/.../registry.tar
    else Network
        SEED->>SEED: update_docker_containers('netinstall')
    end
```

**Airgap Installation:**

For airgap installations, all container images are pre-staged in `/nsm/docker-registry/docker/registry.tar` on the ISO. The `docker_seed_registry()` function extracts this tarball rather than downloading from the Internet.

**Network Installation:**

Network installations call `update_docker_containers()` with type `'netinstall'` to download all required images from `ghcr.io`, verify them, and push to the local registry.

**Sources:** [setup/so-setup:791-796](), [setup/so-functions:988-1007](), [setup/so-functions:1200-1207]()

---

## Security Considerations

### Image Trust Model

1. **Signature Verification**: All images must pass GPG signature verification before deployment
2. **Single Source**: Manager's local registry is the only authorized source for grid nodes
3. **No Direct Internet**: Grid nodes never pull directly from `ghcr.io`, preventing MITM attacks
4. **Signature Isolation**: Verification occurs in `/root/sosigs/` with immediate cleanup on failure

### Registry Security

The local registry container:
- Binds only to localhost on manager nodes
- Serves grid nodes via Salt-managed firewall rules
- Maintains image integrity through read-only registry storage

**Sources:** [salt/common/tools/sbin/so-image-common:116-201]()

---

## Troubleshooting

### Common Issues

**Container fails to start:**
1. Check `/opt/so/log/<service>/` for container logs
2. Verify configuration files in `/opt/so/conf/<service>/`
3. Confirm image exists: `docker images | grep <service>`
4. Check Salt state: `salt-call state.apply <service> test=True`

**Registry connectivity issues:**
1. Verify registry container: `docker ps | grep so-dockerregistry`
2. Check registry storage: `ls -la /nsm/docker-registry/docker/`
3. Test registry access: `curl http://$(hostname):5000/v2/_catalog`

**Image verification failures:**
1. Review `/root/sosigs/` for signature files
2. Verify GPG keyring: `gpg --list-keys`
3. Check Internet connectivity to `sigs.securityonion.net`

**Sources:** [salt/common/tools/sbin/so-image-common:185-201](), [salt/common/init.sls:196-218]()

---

