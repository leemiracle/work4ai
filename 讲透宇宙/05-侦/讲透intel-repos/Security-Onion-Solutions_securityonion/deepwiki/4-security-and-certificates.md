<!-- source: DeepWiki mcp.deepwiki.com · repo Security-Onion-Solutions/securityonion · page 4 Security and Certificates · fetched 2026-11-19 -->

# Security and Certificates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pillar/ca/init.sls](pillar/ca/init.sls)
- [salt/ca/files/signing_policies.conf](salt/ca/files/signing_policies.conf)
- [salt/ca/init.sls](salt/ca/init.sls)
- [salt/ca/map.jinja](salt/ca/map.jinja)
- [salt/ca/remove.sls](salt/ca/remove.sls)
- [salt/ca/server.sls](salt/ca/server.sls)
- [salt/ca/signing_policy.sls](salt/ca/signing_policy.sls)
- [salt/ca/trustca.sls](salt/ca/trustca.sls)
- [salt/elasticfleet/ssl.sls](salt/elasticfleet/ssl.sls)
- [salt/elasticsearch/ssl.sls](salt/elasticsearch/ssl.sls)
- [salt/influxdb/ssl.sls](salt/influxdb/ssl.sls)
- [salt/kafka/ssl.sls](salt/kafka/ssl.sls)
- [salt/logstash/ssl.sls](salt/logstash/ssl.sls)
- [salt/nginx/ssl.sls](salt/nginx/ssl.sls)
- [salt/redis/ssl.sls](salt/redis/ssl.sls)
- [salt/registry/ssl.sls](salt/registry/ssl.sls)
- [salt/ssl/remove.sls](salt/ssl/remove.sls)
- [salt/telegraf/ssl.sls](salt/telegraf/ssl.sls)

</details>



## Purpose and Scope

This document describes Security Onion's Public Key Infrastructure (PKI) implementation, including the internal Certificate Authority (CA), service certificate generation, signing policies, certificate format conversions, and trust distribution mechanisms. All inter-service communication in Security Onion is encrypted using X.509 certificates issued by the internal CA.

For information about the initial setup process that creates the CA, see [Installation Process (so-setup)](#2.1). For details on how Salt manages certificate deployment, see [Salt States and Pillars](#3.2).

---

## Certificate Authority Architecture

Security Onion implements a self-contained PKI system with an internal Certificate Authority that issues all service certificates. The CA infrastructure consists of three primary components:

### CA Key and Certificate

The CA private key and self-signed certificate are generated on the manager node during initial setup. The CA configuration is defined in [salt/ca/server.sls:10-42]():

- **CA Private Key**: `/etc/pki/ca.key` - 4096-bit RSA key without passphrase
- **CA Certificate**: `/etc/pki/ca.crt` - 10-year validity (3650 days)
- **Common Name**: Set to the manager hostname
- **Basic Constraints**: `critical CA:true` - Identifies this as a CA certificate
- **Key Usage**: `critical cRLSign, keyCertSign` - Authorizes certificate signing operations

The CA certificate is created as a self-signed certificate where both the signing key and subject are the CA itself. A symlink is created at `/opt/so/saltstack/local/salt/ca/files/ca.crt` [salt/ca/server.sls:43-48]() to enable distribution to minions via Salt's file server.

### Signing Policies

Security Onion defines six distinct signing policies, each tailored to specific service security requirements. These policies are configured in [salt/ca/files/signing_policies.conf:1-84]() and control certificate attributes, key usage constraints, and validity periods.

| Policy Name | Services | Key Usage | Extended Key Usage | Validity | Notes |
|-------------|----------|-----------|-------------------|----------|-------|
| `filebeat` | Filebeat, general logging | digitalSignature, nonRepudiation | None | 820 days | Basic encryption for log shipping |
| `registry` | Docker Registry, Redis, Elasticsearch (data) | critical keyEncipherment | serverAuth | 820 days | Server authentication only |
| `managerssl` | Nginx (web UI) | critical keyEncipherment digitalSignature | serverAuth | 820 days | HTTPS for user interfaces |
| `influxdb` | InfluxDB, Telegraf | critical keyEncipherment | serverAuth | 820 days | Metrics collection encryption |
| `elasticfleet` | Fleet Server, Elastic Agents | digitalSignature, nonRepudiation | None | 820 days | Agent enrollment and communication |
| `kafka` | Kafka brokers and clients | digitalSignature, keyEncipherment | serverAuth, clientAuth | 820 days | Mutual TLS support |

All signing policies use the same CA key and certificate [salt/ca/files/signing_policies.conf:4-5,17-18,31-32,45-46,59-60,72-73](), with certificates copied to `/etc/pki/issued_certs/` [salt/ca/files/signing_policies.conf:14,28,42,56,69,83]() on the manager for archival purposes.

The 820-day validity period aligns with certificate authority best practices while the `days_remaining: 7` parameter triggers automatic renewal when certificates have less than 7 days of validity remaining.

### Trust Distribution

The CA certificate must be trusted by all nodes to validate service certificates. Trust distribution is implemented in [salt/ca/trustca.sls:12-26]():

```
/etc/pki/ca.crt (manager)
    → Salt file server: salt://ca/files/ca.crt
        → /etc/pki/tls/certs/intca.crt (all nodes)
            → /etc/ssl/certs/intca.crt (Debian systems, symlink)
```

This file is monitored by the Docker service, triggering a restart when the CA is updated [salt/ca/trustca.sls:16-17]().

**Sources**: [salt/ca/server.sls:1-64](), [salt/ca/files/signing_policies.conf:1-84](), [salt/ca/trustca.sls:1-27]()

---

## Certificate Authority State Orchestration

The CA is orchestrated through a hierarchy of Salt states that determine which components are deployed based on node role:

```mermaid
graph TD
    ca_init["ca/init.sls<br/>Entry Point"]
    ca_server["ca/server.sls<br/>CA Generation"]
    ca_trustca["ca/trustca.sls<br/>CA Distribution"]
    signing_policy["ca/signing_policy.sls<br/>Policy Configuration"]
    
    ca_init -->|"is_manager == true"| ca_server
    ca_init --> ca_trustca
    ca_server --> signing_policy
    
    ca_key["/etc/pki/ca.key<br/>4096-bit RSA"]
    ca_cert["/etc/pki/ca.crt<br/>10-year validity"]
    ca_symlink["/opt/so/saltstack/local/salt<br/>/ca/files/ca.crt"]
    trust_cert["/etc/pki/tls/certs/intca.crt<br/>All Nodes"]
    issued_dir["/etc/pki/issued_certs/<br/>Certificate Archive"]
    signing_conf["/etc/salt/minion.d<br/>/signing_policies.conf"]
    
    ca_server --> ca_key
    ca_server --> ca_cert
    ca_server --> ca_symlink
    ca_trustca --> trust_cert
    signing_policy --> issued_dir
    signing_policy --> signing_conf
```

The [salt/ca/init.sls:1-13]() state includes `ca.server` only on manager nodes (where `GLOBALS.is_manager` is true), while `ca.trustca` is included on all nodes to establish trust.

**Sources**: [salt/ca/init.sls:1-13](), [salt/ca/server.sls:1-64](), [salt/ca/trustca.sls:1-27](), [salt/ca/signing_policy.sls:1-16]()

---

## Service Certificate Generation

Each service requires certificates with specific attributes and formats. Certificate generation follows a consistent pattern across all services:

1. **Private Key Generation**: Using `x509.private_key_managed` with 4096-bit RSA
2. **Certificate Signing Request**: Using `x509.certificate_managed` with appropriate signing policy
3. **Format Conversion**: Converting to PKCS#8 or PKCS#12 as needed
4. **Permission Setting**: Ensuring proper ownership and permissions

### Certificate Generation Pattern

```mermaid
graph LR
    key_gen["x509.private_key_managed<br/>4096-bit RSA<br/>new: True"]
    cert_req["x509.certificate_managed<br/>ca_server<br/>signing_policy<br/>subjectAltName"]
    format_convert["openssl pkcs8/pkcs12<br/>Format Conversion"]
    perms["file.managed<br/>mode: 640<br/>group: 939"]
    
    key_gen -->|"onchanges"| cert_req
    cert_req -->|"onchanges"| format_convert
    format_convert --> perms
    
    key_gen -.->|"prereq if exists"| cert_req
```

The `prereq` relationship ensures that if a key already exists, the certificate is regenerated before the key is replaced [salt/kafka/ssl.sls:22-25,70-73](), preventing certificate/key mismatches.

**Sources**: [salt/kafka/ssl.sls:16-45](), [salt/elasticsearch/ssl.sls:12-44]()

---

## Service-Specific Certificates

### Kafka Certificates

Kafka requires mutual TLS authentication, supporting both server and client roles. Three distinct certificate pairs are generated based on node role:

| Certificate | Node Roles | Purpose | Format |
|-------------|-----------|---------|--------|
| `kafka.key/crt/p12` | Manager, Receiver, Standalone | Kafka broker server | PKCS#12 |
| `kafka-client.key/crt` | Manager, Managersearch, Standalone | Kafka producer client | PEM |
| `kafka-logstash.key/crt/p12` | Manager, Managersearch, Searchnode, Standalone | Logstash consumer client | PKCS#12 |

The Kafka signing policy includes `extendedKeyUsage: "serverAuth, clientAuth"` [salt/ca/files/signing_policies.conf:81]() to enable mutual authentication. PKCS#12 keystores are created with the Kafka password from pillar data [salt/kafka/ssl.sls:94,156]():

```bash
openssl pkcs12 -inkey /etc/pki/kafka.key -in /etc/pki/kafka.crt \
  -export -out /etc/pki/kafka.p12 -nodes -passout pass:{{ kafka_password }}
```

File ownership is set to user 960 (Kafka) and group 939 (socore) [salt/kafka/ssl.sls:51-52,103-104,165-166]().

**Sources**: [salt/kafka/ssl.sls:1-193](), [salt/ca/files/signing_policies.conf:70-83]()

### Elasticsearch Certificates

Elasticsearch uses PKCS#12 keystores for node-to-node communication. The certificate generation is defined in [salt/elasticsearch/ssl.sls:12-59]():

```
/etc/pki/elasticsearch.key (4096-bit RSA)
    → /etc/pki/elasticsearch.crt (signed with 'registry' policy)
        → /etc/pki/elasticsearch.p12 (PKCS#12 keystore, no password)
```

The PKCS#12 conversion uses an empty password [salt/elasticsearch/ssl.sls:42]() as Elasticsearch's PKCS#12 implementation doesn't require password protection when used with file permissions. Files are owned by group 930 (Elasticsearch) [salt/elasticsearch/ssl.sls:51,58]().

**Sources**: [salt/elasticsearch/ssl.sls:1-67]()

### Logstash Certificates

Logstash requires PKCS#8 formatted keys for compatibility with its Ruby-based implementation. Two primary certificate types are generated:

#### Filebeat Input Certificates

For receiving logs from Filebeat agents [salt/logstash/ssl.sls:145-217]():

- **Manager/Receiver/HeavyNode**: `/etc/pki/filebeat.key/crt/p8` for Logstash input
- **All Node Types**: `/opt/so/conf/filebeat/etc/pki/filebeat.key/crt/p8` for Filebeat output

The PKCS#8 conversion for Logstash compatibility [salt/logstash/ssl.sls:176,260]():

```bash
openssl pkcs8 -in /etc/pki/filebeat.key -topk8 \
  -out /etc/pki/filebeat.p8 -passout pass:
```

The empty passphrase (`-passout pass:`) creates an unencrypted PKCS#8 key. Symlinks are created on managers [salt/logstash/ssl.sls:197-214]() to distribute certificates via Salt file server.

#### Elastic Fleet Input Certificates

For receiving data from Elastic Agents [salt/logstash/ssl.sls:15-142]():

- `elasticfleet-logstash.key/crt/p8`: Direct input from Fleet agents
- `elasticfleet-lumberjack.key/crt/p8`: Lumberjack protocol input/output

Both use the `elasticfleet` signing policy and include custom FQDNs in subjectAltName if configured [salt/logstash/ssl.sls:37,98]():

```jinja
DNS:{{ GLOBALS.hostname }},DNS:{{ GLOBALS.url_base }},IP:{{ GLOBALS.node_ip }}
{% if ELASTICFLEETMERGED.config.server.custom_fqdn | length > 0 %}
  ,DNS:{{ ELASTICFLEETMERGED.config.server.custom_fqdn | join(',DNS:') }}
{% endif %}
```

All Logstash keys are owned by user 931 (Logstash) and group 939 (socore) [salt/logstash/ssl.sls:62-63,123-124,192-193]().

**Sources**: [salt/logstash/ssl.sls:1-288]()

### Elastic Fleet Certificates

Fleet Server manages Elastic Agents and requires multiple certificates for different communication channels [salt/elasticfleet/ssl.sls:1-187]():

| Certificate | Purpose | Format | Nodes |
|-------------|---------|--------|-------|
| `elasticfleet-server.key/crt` | Fleet Server HTTPS | PEM | Manager, Fleet, Standalone |
| `elasticfleet-agent.key/crt/p8` | Agent mutual TLS | PKCS#8 | Manager, Fleet, HeavyNode, Receiver, Standalone |
| `elasticfleet-kafka.key/crt` | Kafka output | PEM | Manager, Managersearch, Standalone |

The Fleet Server certificate includes extensive subjectAltName entries [salt/elasticfleet/ssl.sls:37]() to support various access methods (hostname, IP, URL base, custom FQDNs). Files are owned by user 947 (Fleet) [salt/elasticfleet/ssl.sls:58-59,118-119,168-169]().

**Sources**: [salt/elasticfleet/ssl.sls:1-187]()

### Web Interface Certificates

Nginx provides the HTTPS interface to the Security Onion Console. The certificate can be either auto-generated or user-provided [salt/nginx/ssl.sls:14-70]():

#### Auto-Generated Certificate

When `NGINXMERGED.ssl.replace_cert` is false (default), certificates are generated using the `managerssl` policy:

```
/etc/pki/managerssl.key (4096-bit RSA)
    → /etc/pki/managerssl.crt (signed with 'managerssl' policy)
```

The certificate includes the hostname, node IP, and URL base in subjectAltName [salt/nginx/ssl.sls:59]() to support different access methods.

#### User-Provided Certificate

When `NGINXMERGED.ssl.replace_cert` is true, Salt copies the certificate from `salt://nginx/ssl/ssl.key` and `salt://nginx/ssl/ssl.crt` [salt/nginx/ssl.sls:18-19,28](), allowing custom trusted certificates.

Files are owned by group 939 (socore) with mode 640 for keys and 644 for certificates [salt/nginx/ssl.sls:20-21,29]().

**Sources**: [salt/nginx/ssl.sls:1-88](), [salt/ca/files/signing_policies.conf:29-42]()

### Docker Registry Certificates

The Docker registry uses certificates for securing image distribution [salt/registry/ssl.sls:21-70]():

```
/etc/pki/registry.key (4096-bit RSA)
    → /etc/pki/registry.crt (signed with 'registry' policy)
```

The certificate is issued to the manager hostname and includes the manager IP in subjectAltName [salt/registry/ssl.sls:49,52](). A cleanup step [salt/registry/ssl.sls:15-28,38-43]() removes any directories that exist at the key/cert paths, addressing a legacy issue where these paths were incorrectly created as directories.

**Sources**: [salt/registry/ssl.sls:1-78](), [salt/ca/files/signing_policies.conf:15-28]()

### Monitoring Certificates

Two services handle metrics collection:

#### InfluxDB Certificates

InfluxDB stores time-series metrics from Telegraf agents [salt/influxdb/ssl.sls:11-48]():

```
/etc/pki/influxdb.key (4096-bit RSA)
    → /etc/pki/influxdb.crt (signed with 'influxdb' policy)
```

#### Telegraf Certificates

Telegraf collects system metrics on all nodes [salt/telegraf/ssl.sls:11-48]():

```
/etc/pki/telegraf.key (4096-bit RSA)
    → /etc/pki/telegraf.crt (signed with 'influxdb' policy)
```

Prior to version 2.4.220, minions used `influxdb.crt/key` for Telegraf. These legacy files are now cleaned up [salt/telegraf/ssl.sls:49-58]() to avoid confusion.

Both use the `influxdb` signing policy with `critical keyEncipherment` and `serverAuth` extended key usage [salt/ca/files/signing_policies.conf:43-56]().

**Sources**: [salt/influxdb/ssl.sls:1-56](), [salt/telegraf/ssl.sls:1-67](), [salt/ca/files/signing_policies.conf:43-56]()

### Redis Certificates

Redis uses TLS for secure data queuing [salt/redis/ssl.sls:11-47]():

```
/etc/pki/redis.key (4096-bit RSA)
    → /etc/pki/redis.crt (signed with 'registry' policy)
```

Despite using the `registry` policy name, Redis certificates are distinct and include the hostname and IP in subjectAltName [salt/redis/ssl.sls:29]().

**Sources**: [salt/redis/ssl.sls:1-55]()

---

## Certificate Format Conversions

Security Onion services use three primary certificate formats depending on their implementation language and cryptographic libraries:

### PEM Format (Default)

Most certificates are initially generated in PEM (Privacy Enhanced Mail) format:

```
-----BEGIN CERTIFICATE-----
Base64-encoded X.509 certificate
-----END CERTIFICATE-----

-----BEGIN PRIVATE KEY-----
Base64-encoded private key
-----END PRIVATE KEY-----
```

Services using PEM format include:
- Nginx (web interface)
- Docker Registry
- Redis
- Kafka client certificates

### PKCS#8 Format

PKCS#8 (Public Key Cryptography Standards #8) is used by services implemented in Ruby, Go, or Python that require a specific key format. The conversion from PEM is performed using OpenSSL [salt/logstash/ssl.sls:176]():

```bash
openssl pkcs8 -in input.key -topk8 -out output.p8 -nocrypt
```

The `-nocrypt` flag creates an unencrypted PKCS#8 key. File permissions provide security instead of password encryption.

Services using PKCS#8:
- Logstash (all certificates)
- Elastic Fleet agents

File extension: `.p8`

### PKCS#12 Format

PKCS#12 (Public Key Cryptography Standards #12) is a binary format used primarily by Java applications. It combines the certificate and private key into a single keystore file. Conversion from PEM [salt/kafka/ssl.sls:94]():

```bash
openssl pkcs12 -inkey input.key -in input.crt \
  -export -out output.p12 -nodes -passout pass:{{ password }}
```

For Kafka, the keystore is password-protected with the Kafka password from pillar data. For Elasticsearch, an empty password is used [salt/elasticsearch/ssl.sls:42]():

```bash
openssl pkcs12 -inkey /etc/pki/elasticsearch.key \
  -in /etc/pki/elasticsearch.crt \
  -export -out /etc/pki/elasticsearch.p12 -nodes -passout pass:
```

Services using PKCS#12:
- Kafka (both server and client)
- Elasticsearch

File extension: `.p12`

### Conversion Flow Diagram

```mermaid
graph TD
    key_gen["x509.private_key_managed<br/>/etc/pki/service.key<br/>PEM Format"]
    cert_gen["x509.certificate_managed<br/>/etc/pki/service.crt<br/>PEM Format"]
    
    pem_use["PEM Users<br/>Nginx, Registry, Redis"]
    pkcs8_convert["openssl pkcs8 -topk8<br/>/etc/pki/service.p8<br/>PKCS#8 Format"]
    pkcs12_convert["openssl pkcs12 -export<br/>/etc/pki/service.p12<br/>PKCS#12 Format"]
    
    logstash["Logstash<br/>Ruby/JRuby"]
    fleet["Elastic Fleet<br/>Go"]
    kafka["Kafka<br/>Java"]
    elastic["Elasticsearch<br/>Java"]
    
    key_gen --> cert_gen
    cert_gen --> pem_use
    cert_gen -->|"onchanges"| pkcs8_convert
    cert_gen -->|"onchanges"| pkcs12_convert
    
    pkcs8_convert --> logstash
    pkcs8_convert --> fleet
    pkcs12_convert --> kafka
    pkcs12_convert --> elastic
```

The `onchanges` requisite ensures format conversions only occur when the source certificate or key is regenerated [salt/kafka/ssl.sls:95-96,156-158](), minimizing unnecessary operations.

**Sources**: [salt/kafka/ssl.sls:94,156](), [salt/elasticsearch/ssl.sls:42](), [salt/logstash/ssl.sls:176,260](), [salt/elasticfleet/ssl.sls:102]()

---

## Certificate Lifecycle Management

### Certificate Generation and Renewal

All service certificates use consistent lifecycle parameters:

- **Validity Period**: 820 days from issuance [salt/ca/files/signing_policies.conf:13,27,41,55,68,82]()
- **Renewal Threshold**: 7 days remaining [salt/kafka/ssl.sls:38,86,148]()
- **Key Size**: 4096-bit RSA [salt/kafka/ssl.sls:19,67,129]()
- **Backup**: Enabled for all certificates [salt/kafka/ssl.sls:20,68,130]()

The renewal process is triggered automatically by Salt's `x509.certificate_managed` state when `days_remaining` is less than 7. The `prereq` relationship [salt/kafka/ssl.sls:22-25]() ensures that if a key is being regenerated, the certificate is created first to prevent service disruption:

```yaml
kafka_key:
  x509.private_key_managed:
    - name: /etc/pki/kafka.key
    {% if salt['file.file_exists']('/etc/pki/kafka.key') -%}
    - prereq:
      - x509: /etc/pki/kafka.crt
    {%- endif %}
```

This means: "If the key exists, create the new certificate before replacing the key."

### Retry Logic

Certificate generation includes retry logic to handle transient CA communication failures [salt/kafka/ssl.sls:26-28,41-44,74-76,89-92]():

```yaml
- retry:
    attempts: 5
    interval: 30
```

This provides resilience during Salt highstate runs, especially in distributed deployments where network issues may temporarily prevent CA communication.

### Certificate Validation

The CA server validates certificate requests against the signing policy requirements. Key validation points include:

- **Subject Alternative Names**: Must include at minimum the node hostname and IP
- **Key Usage**: Must match the signing policy constraints
- **Extended Key Usage**: Must be appropriate for the service role
- **Validity Period**: Must not exceed policy maximum (820 days)

Invalid requests are rejected, and the Salt state fails, preventing service deployment with incorrect certificates.

**Sources**: [salt/ca/files/signing_policies.conf:1-84](), [salt/kafka/ssl.sls:16-92](), [salt/elasticsearch/ssl.sls:12-44]()

---

## Certificate Distribution Architecture

```mermaid
graph TB
    subgraph Manager["Manager Node"]
        ca_key["/etc/pki/ca.key<br/>CA Private Key"]
        ca_cert["/etc/pki/ca.crt<br/>CA Certificate"]
        ca_symlink["/opt/so/saltstack/local/salt<br/>/ca/files/ca.crt<br/>Symlink"]
        issued_certs["/etc/pki/issued_certs/<br/>Certificate Archive"]
        filebeat_symlinks["/opt/so/saltstack/local/salt<br/>/filebeat/files/<br/>filebeat.crt, filebeat.p8"]
    end
    
    subgraph Salt["Salt Infrastructure"]
        salt_master["Salt Master<br/>File Server"]
        salt_states["Salt States<br/>Certificate Generation"]
    end
    
    subgraph Minions["Minion Nodes"]
        trust_cert["/etc/pki/tls/certs/intca.crt<br/>Trusted CA"]
        service_certs["/etc/pki/service.key/crt<br/>Service Certificates"]
        filebeat_certs["/opt/so/conf/filebeat<br/>/etc/pki/filebeat.key/crt/p8"]
        signing_policies["/etc/salt/minion.d<br/>/signing_policies.conf"]
    end
    
    ca_cert --> ca_symlink
    ca_symlink --> salt_master
    filebeat_symlinks --> salt_master
    
    salt_master -->|"salt://ca/files/ca.crt"| trust_cert
    salt_master -->|"salt://filebeat/files/*"| filebeat_certs
    salt_master -->|"signing_policies.conf"| signing_policies
    
    salt_states -->|"x509.certificate_managed<br/>ca_server: manager"| service_certs
    
    salt_states -->|"copypath: /etc/pki/issued_certs/"| issued_certs
```

### Distribution Mechanisms

**CA Trust Distribution**: The CA certificate is distributed via Salt's file server to `/etc/pki/tls/certs/intca.crt` on all nodes [salt/ca/trustca.sls:13-19](). On Debian-based systems, an additional symlink is created at `/etc/ssl/certs/intca.crt` [salt/ca/trustca.sls:21-26]().

**Service Certificate Generation**: Service certificates are generated locally on each node by communicating with the Salt Master's CA server. The `ca_server` parameter [salt/kafka/ssl.sls:33,81,143]() specifies the manager node for certificate signing.

**Filebeat Certificate Distribution**: Filebeat certificates are unique in being generated on the manager and distributed via symlinks [salt/logstash/ssl.sls:197-214](). This allows sensors to receive pre-generated certificates without CA access.

**Signing Policy Distribution**: The signing policies configuration file is distributed to all nodes at `/etc/salt/minion.d/signing_policies.conf` [salt/ca/signing_policy.sls:12-15](), enabling local certificate validation.

**Sources**: [salt/ca/trustca.sls:1-27](), [salt/ca/signing_policy.sls:1-16](), [salt/logstash/ssl.sls:197-214]()

---

## File Permissions and Ownership

Certificate files use consistent permissions across the system to ensure security while allowing service access:

### Standard Permissions

| File Type | Mode | Owner | Group | User ID | Group ID |
|-----------|------|-------|-------|---------|----------|
| Private Keys | 640 | root | socore | 0 | 939 |
| Certificates | 644 | root | root | 0 | 0 |
| PKCS#8/PKCS#12 | 640 | service | socore | varies | 939 |

### Service User IDs

The following service-specific user IDs are used for certificate ownership:

| Service | User ID | Group ID | Files |
|---------|---------|----------|-------|
| Elasticsearch | 930 | 930 | `elasticsearch.key`, `elasticsearch.p12` |
| Logstash | 931 | 939 | `*.p8` files, Logstash certificates |
| Fleet | 947 | 939 | `elasticfleet-*.key/crt` |
| Kafka | 960 | 939 | `kafka*.key/crt/p12` |

Group 939 (socore) is used consistently across services to allow management utilities to access certificates when needed.

### Permission Application

Permissions are set using `file.managed` states with `replace: False` [salt/kafka/ssl.sls:46-60,98-120]() to ensure permissions are enforced without modifying file contents:

```yaml
kafka_key_perms:
  file.managed:
    - replace: False
    - name: /etc/pki/kafka.key
    - mode: 640
    - user: 960
    - group: 939
```

The `replace: False` parameter is critical—it prevents Salt from overwriting the file if it exists, only updating metadata (permissions, ownership).

**Sources**: [salt/kafka/ssl.sls:46-60,98-120](), [salt/elasticsearch/ssl.sls:46-58](), [salt/logstash/ssl.sls:50-63,180-193](), [salt/elasticfleet/ssl.sls:46-67,106-127]()

---

## Certificate Removal and Cleanup

Certificate removal is controlled by two state files:

### Service Certificate Removal

[salt/ssl/remove.sls:1-158]() removes all service certificates:

- InfluxDB certificates [salt/ssl/remove.sls:6-20]()
- Redis certificates [salt/ssl/remove.sls:22-28]()
- Filebeat certificates and directories [salt/ssl/remove.sls:30-42,79-82]()
- Registry certificates [salt/ssl/remove.sls:43-49]()
- Elasticsearch certificates [salt/ssl/remove.sls:51-62]()
- Manager SSL certificates [salt/ssl/remove.sls:63-69]()
- Fleet certificates [salt/ssl/remove.sls:71-77]()
- Kafka certificates [salt/ssl/remove.sls:83-102]()
- Elastic Fleet certificates [salt/ssl/remove.sls:103-158]()

This state is applied during certificate regeneration or system reconfiguration.

### CA Removal

[salt/ca/remove.sls:1-36]() removes the CA infrastructure, but only during `so-setup` execution:

```yaml
{% set setup_running = salt['cmd.retcode']('pgrep -x so-setup') == 0 %}
{% if setup_running %}
  # Remove CA and certificates
{% else %}
  # Show notification that state is reserved for so-setup
{% endif %}
```

This safety check [salt/ca/remove.sls:6-35]() prevents accidental CA deletion during normal operations. CA removal includes:

- CA private key `/etc/pki/ca.key` [salt/ca/remove.sls:13-15]()
- CA certificate `/etc/pki/ca.crt` [salt/ca/remove.sls:17-19]()
- Trusted CA certificate `/etc/pki/tls/certs/intca.crt` [salt/ca/remove.sls:21-23]()
- CA certificate symlink [salt/ca/remove.sls:25-27]()
- Inclusion of `ssl.remove` state [salt/ca/remove.sls:11]()

**Sources**: [salt/ssl/remove.sls:1-158](), [salt/ca/remove.sls:1-36]()

---

## Certificate Monitoring and Troubleshooting

### Certificate Expiration Monitoring

Certificates are automatically renewed when they have 7 or fewer days of validity remaining. This is configured via the `days_remaining` parameter in all certificate states [salt/kafka/ssl.sls:38,86,148]().

To manually check certificate expiration:

```bash
# Check certificate validity period
openssl x509 -in /etc/pki/kafka.crt -noout -dates

# Check days until expiration
openssl x509 -in /etc/pki/kafka.crt -noout -checkend 604800  # 7 days in seconds
```

### Manual Certificate Regeneration

To force certificate regeneration without waiting for expiration:

1. Remove the certificate file: `rm /etc/pki/service.crt`
2. Apply the relevant Salt state: `salt-call state.apply service.ssl`

The `prereq` relationship ensures the key remains valid during regeneration [salt/kafka/ssl.sls:22-25]().

### Common Issues

**Certificate/Key Mismatch**: If a service fails to start with TLS errors, verify the certificate matches the key:

```bash
# Compare key and certificate modulus
openssl rsa -in /etc/pki/service.key -noout -modulus | md5sum
openssl x509 -in /etc/pki/service.crt -noout -modulus | md5sum
# These should match
```

**CA Communication Failures**: If minions cannot reach the CA server, verify:
- Salt Master is running and accessible
- `ca_server` pillar is correctly set (typically to manager hostname)
- Network connectivity between minion and manager
- CA certificate exists at `/opt/so/saltstack/local/salt/ca/files/ca.crt` on manager

**Permission Issues**: Services may fail to read certificates if permissions are incorrect. Verify:
- Private keys are mode 640 with appropriate group ownership
- Service user is member of group 939 (socore) or has specific ownership
- SELinux contexts are correct (if SELinux is enabled)

### Certificate Archive

All issued certificates are archived on the manager at `/etc/pki/issued_certs/` [salt/ca/files/signing_policies.conf:14,28,42,56,69,83](). This directory can be used to:
- Audit certificate issuance history
- Recover from accidental deletion
- Verify certificate attributes during troubleshooting

The archive is managed by the CA signing policies and updated automatically when certificates are issued.

**Sources**: [salt/ca/files/signing_policies.conf:1-84](), [salt/kafka/ssl.sls:16-92](), [salt/ca/signing_policy.sls:7-10]()

---

