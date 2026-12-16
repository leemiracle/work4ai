<!-- source: DeepWiki mcp.deepwiki.com · repo Security-Onion-Solutions/securityonion · page 2 Installation and Setup · fetched 2026-11-19 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/DISCUSSION_TEMPLATE/2-4.yml](.github/DISCUSSION_TEMPLATE/2-4.yml)
- [DOWNLOAD_AND_VERIFY_ISO.md](DOWNLOAD_AND_VERIFY_ISO.md)
- [HOTFIX](HOTFIX)
- [README.md](README.md)
- [VERSION](VERSION)
- [pillar/top.sls](pillar/top.sls)
- [salt/allowed_states.map.jinja](salt/allowed_states.map.jinja)
- [salt/common/soup_scripts.sls](salt/common/soup_scripts.sls)
- [salt/common/tools/sbin/so-checkin](salt/common/tools/sbin/so-checkin)
- [salt/common/tools/sbin/so-common](salt/common/tools/sbin/so-common)
- [salt/common/tools/sbin/so-image-common](salt/common/tools/sbin/so-image-common)
- [salt/common/tools/sbin_jinja/so-desktop-install](salt/common/tools/sbin_jinja/so-desktop-install)
- [salt/kibana/files/saved_objects.ndjson](salt/kibana/files/saved_objects.ndjson)
- [salt/manager/tools/sbin/soup](salt/manager/tools/sbin/soup)
- [salt/top.sls](salt/top.sls)
- [setup/so-functions](setup/so-functions)
- [setup/so-setup](setup/so-setup)
- [setup/so-variables](setup/so-variables)
- [setup/so-whiptail](setup/so-whiptail)
- [sigs/securityonion-2.4.111-20241217.iso.sig](sigs/securityonion-2.4.111-20241217.iso.sig)
- [sigs/securityonion-2.4.210-20260302.iso.sig](sigs/securityonion-2.4.210-20260302.iso.sig)
- [sigs/securityonion-2.4.90-20240729.iso.sig](sigs/securityonion-2.4.90-20240729.iso.sig)

</details>



This page provides an overview of the Security Onion installation and setup process. It covers the different installation methods, system requirements, configuration options, and the overall setup workflow. For information about specific components post-installation, see related pages such as [Salt Configuration](#3), [Docker Environment](#4), or [Network Security Monitoring](#6).

## Installation Methods and Requirements

Security Onion can be installed using two primary methods:

1. **ISO Installation**: Using the Security Onion ISO image
2. **Network Installation**: Installing on an existing supported OS

### Hardware Requirements

Hardware requirements vary based on the installation type. Below are the minimum recommended specifications:

| Node Type | CPU Cores | Memory | Storage | Network Interfaces |
|-----------|-----------|--------|---------|-------------------|
| Evaluation | 4+ | 8+ GB | 200+ GB | 2+ |
| Standalone | 4+ | 16+ GB | 200+ GB | 2+ |
| Manager | 4+ | 16+ GB | 100+ GB | 1+ |
| Manager+Search | 8+ | 16+ GB | 100+ GB | 1+ |
| Sensor | 4+ | 12+ GB | 100+ GB | 2+ |
| Heavy Node | 4+ | 16+ GB | 100+ GB | 2+ |
| Search Node | 4+ | 16+ GB | 100+ GB | 1+ |
| Fleet | 4+ | 4+ GB | 100+ GB | 1+ |
| Import | 2+ | 4+ GB | 50+ GB | 1+ |
| IDH | 2+ | 1+ GB | 12+ GB | 1+ |
| Receiver | 2+ | 8+ GB | 100+ GB | 1+ |
| Desktop | N/A | N/A | N/A | 1+ |

These requirements are checked during setup in the `check_requirements` function.

Sources: [setup/so-functions:560-673]()

### Supported Operating Systems

Security Onion primarily supports Oracle Linux 9 for full functionality. The installer will check for a supported operating system before proceeding.

Sources: [setup/so-functions:824-895]()

## Installation Process Overview

The installation process follows a structured workflow orchestrated by the `so-setup` script:

```mermaid
flowchart TD
    A["so-setup"] --> B["detect_os()"]
    B --> C["analyze_system()"]
    C --> D["check_requirements()"]
    D --> E["whiptail_install_type()"]
    E --> F["networking_needful()"]
    F --> G["generate_passwords()"]
    G --> H["configure_minion()"]
    H --> I["saltify()"]
    I --> J["generate_ca()"]
    J --> K["docker_seed_registry()"]
    K --> L["state.highstate"]
    L --> M["add_web_user()"]
    M --> N["verify_setup()"]

    O["so-functions"] -.provides.-> B
    O -.provides.-> C
    O -.provides.-> D
    O -.provides.-> G
    O -.provides.-> H
    
    P["so-whiptail"] -.provides.-> E
    
    Q["so-variables"] -.provides.-> A
```

The setup process is initiated with the `so-setup` script located at [setup/so-setup](), which sources helper libraries from [setup/so-functions](), [setup/so-whiptail](), and [setup/so-variables](). The script handles both ISO-based and network-based installations.

Key installation phases:
1. **System Detection**: `detect_os()` identifies the operating system and validates compatibility
2. **System Analysis**: `analyze_system()` collects hardware specifications
3. **Requirements Check**: `check_requirements()` validates minimum system resources
4. **Installation Type**: Interactive prompts collect deployment preferences
5. **Network Setup**: `networking_needful()` configures management and monitoring interfaces
6. **Credential Generation**: `generate_passwords()` creates random passwords for services
7. **Salt Configuration**: `configure_minion()` and `saltify()` establish configuration management
8. **Certificate Authority**: `generate_ca()` creates the internal PKI infrastructure
9. **Container Seeding**: `docker_seed_registry()` populates the local Docker registry
10. **State Application**: Salt highstate applies all configurations
11. **User Creation**: `add_web_user()` creates the initial web interface administrator
12. **Verification**: `verify_setup()` confirms successful installation

Sources: [setup/so-setup:1-300](), [setup/so-functions:86-94](), [setup/so-functions:554-673](), [setup/so-functions:1095-1122]()

## Installation Types

Security Onion supports various installation types to accommodate different deployment scenarios:

```mermaid
graph TD
    A["Installation Types"] --> B["EVAL"]
    A --> C["STANDALONE"]
    A --> D["DISTRIBUTED"]
    A --> E["IMPORT"]
    A --> F["DESKTOP"]
    
    D --> G["MANAGER"]
    D --> H["MANAGERSEARCH"]
    D --> I["SENSOR"]
    D --> J["SEARCHNODE"]
    D --> K["HEAVYNODE"]
    D --> L["FLEET"]
    D --> M["IDH"]
    D --> N["RECEIVER"]
    
    subgraph "Single Node Deployments"
        B
        C
        E
        F
    end
    
    subgraph "Distributed Deployment Roles"
        G
        H
        I
        J
        K
        L
        M
        N
    end
```

Each installation type has specific configurations and components:

1. **EVAL**: Evaluation mode for testing (not for production)
2. **STANDALONE**: Single server production deployment
3. **DISTRIBUTED**: Multi-server deployment with specialized roles
   - **MANAGER**: Central management node
   - **MANAGERSEARCH**: Management node with search capabilities
   - **SENSOR**: Network monitoring node
   - **SEARCHNODE**: Data search and storage node
   - **HEAVYNODE**: Combined sensor and search capabilities
   - **FLEET**: Dedicated Elastic Agent management
   - **IDH**: Intrusion Detection Honeypot node
   - **RECEIVER**: Data receiver node
4. **IMPORT**: Specialized installation for importing PCAP/log files
5. **DESKTOP**: Security Onion desktop environment

The installation type is selected during setup and determines which components and configurations are applied.

Sources: [setup/so-whiptail:584-716]()

## Setup Workflow Details

### OS Detection and System Analysis

The setup process begins by detecting the operating system and analyzing system characteristics:

1. OS detection to ensure compatibility
2. Hardware analysis to verify system meets requirements
3. Disk space verification for required storage

Sources: [setup/so-functions:824-895](), [setup/so-functions:86-94]()

### Network Configuration

Network configuration is handled through NetworkManager for both management and monitoring interfaces:

```mermaid
flowchart TD
    A["networking_needful()"] --> B["whiptail_management_nic()"]
    B --> C["whiptail_dhcp_or_static()"]
    
    C --> D{"address_type"}
    D -->|"STATIC"| E["collect_int_ip_mask()"]
    E --> F["collect_gateway()"]
    F --> G["collect_dns()"]
    G --> H["collect_dns_domain()"]
    
    D -->|"DHCP"| I["whiptail_dhcp_warn()"]
    
    H --> J["nmcli con mod $MNIC"]
    I --> J
    
    J --> K["set_main_ip()"]
    K --> L["compare_main_nic_ip()"]
    
    A --> M{"Sensor Node?"}
    M -->|"Yes"| N["whiptail_sensor_nics()"]
    N --> O["configure_network_sensor()"]
    
    O --> P{"is_cloud"}
    P -->|"No"| Q["nmcli con add type bond"]
    P -->|"Yes"| R["nmcli con add type ethernet"]
    
    Q --> S["bond0"]
    R --> T["$INTERFACE"]
    
    S --> U["Loop: add_interface_bond0()"]
    U --> V["ethtool -K offload settings"]
    V --> W["nmcli con add bond0-slave-$BNIC"]
```

**Management Interface Configuration**:
- **Interface Selection**: `whiptail_management_nic()` prompts user to select management NIC from available interfaces
- **Addressing**: User chooses between DHCP or static IP via `whiptail_dhcp_or_static()`
- **Static Configuration**: If static, collects IP/mask (`collect_int_ip_mask()`), gateway (`collect_gateway()`), DNS servers (`collect_dns()`), and DNS domain (`collect_dns_domain()`)
- **Application**: Settings applied via `nmcli` commands to the selected interface
- **Validation**: `compare_main_nic_ip()` ensures main gateway IP matches management NIC IP

**Monitoring Interface Configuration** (sensor nodes):
- **Interface Selection**: `whiptail_sensor_nics()` presents checklist of available NICs for monitoring
- **Bond Configuration**: On bare metal, creates `bond0` interface in mode 0 (round-robin)
- **Cloud Configuration**: On cloud instances, uses single ethernet interface without bonding
- **Slave Addition**: Each selected NIC is added to bond via `add_interface_bond0()`:
  - Disables hardware offloading features (GSO, GRO, TSO, etc.) using `ethtool -K`
  - Creates slave connection via `nmcli con add type ethernet`
  - Sets MTU to 9000 (default)
  - Enables promiscuous mode and disables ARP
- **MTU**: Default 9000, stored in `$MTU` variable

The `$MNIC` variable holds the management interface name, while `$BNICS` array contains monitoring interfaces. The bond interface is always named `bond0` unless cloud deployment is detected.

Sources: [setup/so-functions:707-746](), [salt/common/tools/sbin/so-common:36-100](), [setup/so-whiptail:306-323]()

### User Creation

The setup process creates two types of users for system and web access:

```mermaid
flowchart TD
    A["collect_adminuser_inputs()"] --> B["whiptail_create_admin_user()"]
    B --> C["valid_username()"]
    C --> D["whiptail_create_admin_user_password1()"]
    D --> E["whiptail_create_admin_user_password2()"]
    E --> F["check_admin_pass()"]
    
    F --> G["add_admin_user()"]
    G --> H["useradd $ADMINUSER"]
    H --> I["chpasswd --crypt-method=SHA512"]
    I --> J["usermod -aG wheel $ADMINUSER"]
    
    K["collect_webuser_inputs()"] --> L["whiptail_create_web_user()"]
    L --> M["so-user valemail"]
    M --> N["whiptail_create_web_user_password1()"]
    N --> O["check_password()"]
    O --> P["so-user valpass"]
    P --> Q["whiptail_create_web_user_password2()"]
    Q --> R["check_web_pass()"]
    
    R --> S["add_web_user()"]
    S --> T["wait_for_file /nsm/kratos/db/db.sqlite"]
    T --> U["so-user add --email $WEBUSER --role superuser"]
```

**System Admin User** (for OS-level access):
- **Username Collection**: `whiptail_create_admin_user()` prompts for username
- **Validation**: `valid_username()` ensures username meets requirements (no special chars, not root, etc.)
- **Password**: Two-step password entry with `check_admin_pass()` verification
- **Creation**: 
  - `useradd` creates the user account
  - Password set with SHA512 hashing via `chpasswd`
  - User added to `wheel` group for sudo access

**Web Admin User** (for SOC Console access):
- **Email Collection**: `whiptail_create_web_user()` prompts for email address
- **Email Validation**: `so-user valemail` validates email format (letters, numbers, + - _ % . @)
- **Password Requirements**: 
  - `check_password()` ensures no quotes, dollar signs, or backslashes
  - `so-user valpass` validates against Kratos password policy
  - Password must be re-entered for confirmation
- **Creation**: 
  - Waits for Kratos database at `/nsm/kratos/db/db.sqlite`
  - Creates user with `so-user add` command
  - Role set to `superuser` for full administrative access

The web user is stored in Kratos identity management system and has access to SOC, Kibana, and Elasticsearch. The system admin user can perform OS-level tasks and has sudo privileges.

Sources: [setup/so-functions:60-84](), [setup/so-functions:474-497](), [setup/so-whiptail:179-247]()

### Salt Configuration

Salt is used for configuration management in Security Onion. The configuration process establishes the relationship between Salt Master (on manager nodes) and Salt Minions (on all nodes).

```mermaid
flowchart TD
    A["configure_minion()"] --> B{"Node Type"}
    
    B -->|"manager/eval/standalone/import"| C["Salt Master + Minion"]
    B -->|"sensor/searchnode/fleet/etc"| D["Salt Minion Only"]
    
    C --> E["/etc/salt/minion"]
    D --> E
    
    E --> F["id: $MINION_ID"]
    E --> G["master: $MSRV or $HOSTNAME"]
    E --> H["role: so-$minion_type"]
    
    C --> I["Copy signing_policies.conf"]
    I --> J["/etc/salt/minion.d/signing_policies.conf"]
    
    E --> K["features: x509_v2: true"]
    E --> L["log_file: /opt/so/log/salt/minion"]
    
    F --> M["saltify()"]
    M --> N["Install Salt packages"]
    N --> O["salt_install_module_deps()"]
    O --> P["salt_patch_x509_v2()"]
    
    P --> Q["systemctl start salt-minion"]
    
    C --> R["systemctl start salt-master"]
    R --> S["salt-key -ya $MINION_ID"]
    S --> T["salt-call state.apply ca"]
    T --> U["generate_ca()"]
```

Configuration details:
- **Minion Configuration File**: `/etc/salt/minion` contains the minion ID, master hostname, and role
- **Minion ID**: Set to `$MINION_ID` (typically hostname with role suffix)
- **Master Setting**: 
  - Manager nodes: `master: $HOSTNAME` (self-reference)
  - Other nodes: `master: $MSRV` (points to manager hostname)
- **Role Grain**: Written to `/etc/salt/grains` as `role: so-$minion_type`
- **Signing Policies**: Manager nodes receive CA signing policies at [salt/ca/files/signing_policies.conf]()
- **x509_v2 Feature**: Enabled for certificate management

The `saltify()` function installs Salt packages and dependencies. For manager nodes, both `salt-master` and `salt-minion` services are started. The Salt Master is configured from [files/salt/master/master]().

After Salt is running, `generate_ca()` creates the internal Certificate Authority by applying the `ca` state, which generates `/etc/pki/ca.key` and `/etc/pki/ca.crt`.

Sources: [setup/so-functions:499-545](), [setup/so-functions:787-800](), [setup/so-functions:1117-1122]()

### Docker Container Deployment

Docker containers are deployed based on the node type through the following process:

```mermaid
flowchart TD
    A["docker_seed_registry()"] --> B["container_list()"]
    B --> C["update_docker_containers()"]
    C --> D["ghcr.io/security-onion-solutions"]
    
    D --> E["TRUSTED_CONTAINERS array"]
    
    E --> F["Common Containers"]
    F --> F1["so-telegraf"]
    F --> F2["so-elastic-agent"]
    F --> F3["so-nginx"]
    
    E --> G["Manager/Eval/Standalone"]
    G --> G1["so-elasticsearch"]
    G --> G2["so-kibana"]
    G --> G3["so-soc"]
    G --> G4["so-logstash"]
    G --> G5["so-kratos"]
    G --> G6["so-hydra"]
    G --> G7["so-influxdb"]
    G --> G8["so-elastalert"]
    G --> G9["so-kafka"]
    G --> G10["so-redis"]
    
    E --> H["Sensor/Heavy"]
    H --> H1["so-zeek"]
    H --> H2["so-suricata"]
    H --> H3["so-steno"]
    H --> H4["so-strelka-backend"]
    H --> H5["so-pcaptools"]
    
    E --> I["Search Node"]
    I --> I1["so-elasticsearch"]
    I --> I2["so-logstash"]
    
    E --> J["Fleet Node"]
    J --> J1["so-elastic-fleet-package-registry"]
    
    E --> K["IDH Node"]
    K --> K1["so-idh"]
    
    C --> L["GPG Signature Verification"]
    L --> M["Docker Tag & Push to Local Registry"]
    M --> N["$HOSTNAME:5000"]
```

Container deployment process:
1. **Container List Generation**: `container_list()` determines required containers based on installation type
2. **Image Download**: `update_docker_containers()` pulls images from GitHub Container Registry
3. **Signature Verification**: GPG signatures are verified using keys from [KEYS]()
4. **Local Registry**: Verified images are tagged and pushed to local registry at `$HOSTNAME:5000`
5. **State Application**: Salt states deploy containers with appropriate configurations

The `TRUSTED_CONTAINERS` array in [salt/common/tools/sbin/so-image-common:14-81]() defines all supported containers. Each container image is signed and verified before deployment. The verification process is implemented in [salt/common/tools/sbin/so-image-common:166-201]().

Sources: [setup/so-functions:980-1007](), [salt/common/tools/sbin/so-image-common:14-207]()

### Pillar Configuration

Salt pillars store configuration data in a hierarchical structure. Pillars are created during setup by functions in [setup/so-functions]() and stored in `/opt/so/saltstack/local/pillar/`.

```mermaid
flowchart TD
    A["create_manager_pillars()"] --> B["Global Pillar"]
    A --> C["Component Pillars"]
    A --> D["Minion Pillar"]
    
    B --> B1["/opt/so/saltstack/local/pillar/global/soc_global.sls"]
    B1 --> B2["global.url"]
    B1 --> B3["global.hostname"]
    B1 --> B4["global.proxy"]
    B1 --> B5["global.airgap"]
    B1 --> B6["global.pipeline"]
    
    C --> C1["elasticsearch_pillar()"]
    C1 --> C1a["/opt/so/saltstack/local/pillar/elasticsearch/soc_elasticsearch.sls"]
    
    C --> C2["logstash_pillar()"]
    C2 --> C2a["/opt/so/saltstack/local/pillar/logstash/soc_logstash.sls"]
    
    C --> C3["kibana_pillar()"]
    C3 --> C3a["/opt/so/saltstack/local/pillar/kibana/soc_kibana.sls"]
    
    C --> C4["kafka_pillar()"]
    C4 --> C4a["/opt/so/saltstack/local/pillar/kafka/soc_kafka.sls"]
    C4a --> C4b["kafka.cluster_id"]
    C4a --> C4c["kafka.config.password"]
    
    C --> C5["soc_pillar()"]
    C5 --> C5a["/opt/so/saltstack/local/pillar/soc/soc_soc.sls"]
    C5a --> C5b["soc.config.server.srvKey"]
    
    C --> C6["kratos_pillar()"]
    C6 --> C6a["/opt/so/saltstack/local/pillar/kratos/soc_kratos.sls"]
    C6a --> C6b["kratos.config.secrets.default"]
    
    C --> C7["redis_pillar()"]
    C7 --> C7a["/opt/so/saltstack/local/pillar/redis/soc_redis.sls"]
    
    D --> D1["so-minion -o=setup"]
    D1 --> D2["/opt/so/saltstack/local/pillar/minions/$MINION_ID.sls"]
    D2 --> D3["host.mainint"]
    D2 --> D4["node_description"]
    D2 --> D5["zeek.lb_procs"]
    D2 --> D6["elasticsearch.heap"]
    D2 --> D7["logstash.heap"]
```

**Global Pillar** (`soc_global.sls`):
- System-wide settings like hostname, URL, proxy configuration
- `global.airgap`: Boolean indicating airgap installation
- `global.pipeline`: Data pipeline type (REDIS or KAFKA)
- `global.url`: External access URL for SOC
- `global.ntp_servers`: NTP server list

**Component Pillars**:
- **Elasticsearch** (`soc_elasticsearch.sls`): Cluster name, heap size, watermark thresholds
- **Logstash** (`soc_logstash.sls`): Pipeline configurations, heap size
- **Kibana** (`soc_kibana.sls`): Kibana-specific settings
- **Kafka** (`soc_kafka.sls`): Cluster ID, passwords, truststore passwords
- **SOC** (`soc_soc.sls`): Web interface server key, telemetry settings
- **Kratos** (`soc_kratos.sls`): Identity management secrets
- **Redis** (`soc_redis.sls`): Redis password and configuration

**Minion Pillar** (`$MINION_ID.sls`):
- Node-specific settings created by `so-minion` tool
- Heap sizes for Elasticsearch and Logstash (calculated by `es_heapsize()` and `ls_heapsize()`)
- Zeek worker core count (`zeek.lb_procs`)
- Management interface and IP
- Node description

**Secrets Pillar** (`secrets.sls`):
- Contains sensitive credentials generated by `generate_passwords()`
- Database passwords, API keys, service tokens
- Created only on manager nodes

The pillar structure is defined in [pillar/top.sls](), which maps pillars to node types. Each component has both a `soc_*.sls` (standard settings) and `adv_*.sls` (advanced overrides) pillar file.

Sources: [setup/so-functions:809-829](), [setup/so-functions:1009-1261](), [setup/so-variables:78-222](), [pillar/top.sls:1-332]()

## Post-Installation Configuration

### Update Process (soup)

The Security Onion UPdater (soup) is used to update the system after installation:

```mermaid
flowchart TD
    A["soup"] --> B["Check for Updates"]
    B --> C{"Updates Available?"}
    C -->|"Yes"| D["Backup Current Configuration"]
    D --> E["Download Updates"]
    E --> F["Apply Salt States"]
    F --> G["Update Containers"]
    C -->|"No"| H["Exit"]
```

The soup utility handles both system and component updates, ensuring all parts of Security Onion are kept current.

Sources: [salt/manager/tools/sbin/soup:1-150](), [salt/manager/tools/sbin/soup:151-300]()

### Firewall Configuration

Security Onion configures iptables rules based on the installation type and node role:

```mermaid
flowchart TD
    A["Firewall Configuration"] --> B["Install iptables"]
    B --> C["Generate Firewall Rules"]
    C --> D["Apply Rules"]
    D --> E["Set Persistent Rules"]
```

Firewall rules are generated based on the node type and allowed services.

Sources: [salt/firewall/init.sls:1-64](), [setup/so-functions:1078-1086]()

## Troubleshooting Installation

Common installation issues and their solutions:

| Issue | Possible Cause | Solution | Log Location |
|-------|---------------|----------|--------------|
| OS detection failure | Unsupported OS | Install on Oracle Linux 9 (recommended) | `/root/sosetup.log` |
| Hardware requirements not met | Insufficient resources | Upgrade hardware or adjust installation type | Check `check_requirements()` output |
| Network configuration issues | Interface configuration | Verify `nmcli con show`, check `/etc/hosts` | `/root/sosetup.log` |
| Salt minion connection failure | Firewall or network issue | Run `salt-call test.ping`, check port 4505-4506 | `/opt/so/log/salt/minion` |
| Container download failure | Network/Proxy issues | Configure proxy in `so-proxy.sh`, check connectivity to ghcr.io | `/root/sosetup.log` |
| GPG signature verification failure | Corrupted download or MITM | Re-download, verify ISO checksums | `/root/sosetup.log` |
| Insufficient disk space | Not enough storage | Ensure 200GB+ for root (or 100GB root + 100GB /nsm) | Check `df -h` output |
| Bond0 slave addition failure | Hardware/driver limitation | Use single interface or verify ethtool support | Check ethtool output |

**Key Log Files**:
- **`/root/sosetup.log`**: Main setup log with detailed installation progress
- **`/root/errors.log`**: Created by setup if errors occur, contains ERROR-level messages
- **`/opt/so/log/salt/minion`**: Salt minion log for configuration management issues
- **`/var/log/messages`**: System log for kernel and hardware issues

**Debugging Commands**:
```bash
# Check Salt connectivity
salt-call test.ping

# View Salt states
salt-call state.show_top

# Check Docker containers
docker ps -a

# View Docker logs
docker logs <container-name>

# Check firewall rules
iptables -L -n -v

# Test network connectivity
curl -I https://ghcr.io

# Check minion key status (from manager)
salt-key -L
```

**Common Error Codes** (from soup):
- **Exit 160**: Incompatible Elasticsearch upgrade
- **Exit 161**: Required intermediate Elasticsearch upgrade not complete
- **Exit 170**: Intermediate upgrade succeeded but next step failed to start

The `fail_setup()` function creates an error marker at `/root/failure` if an unrecoverable error occurs. The `whiptail_setup_failed` dialog provides guidance on next steps.

Sources: [setup/so-functions:11-42](), [setup/so-functions:31-35](), [setup/so-setup:151-158](), [salt/manager/tools/sbin/soup:31-112]()

This comprehensive overview covers the key aspects of the Security Onion installation and setup process. For detailed information on specific components, refer to their dedicated wiki pages.

---

