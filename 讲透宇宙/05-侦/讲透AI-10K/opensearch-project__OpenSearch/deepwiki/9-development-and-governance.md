<!-- source: DeepWiki mcp.deepwiki.com · repo opensearch-project/OpenSearch · page 9 Development and Governance · fetched 2026-11-19 -->

# Development and Governance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [ADMINS.md](ADMINS.md)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [DEVELOPER_GUIDE.md](DEVELOPER_GUIDE.md)
- [MAINTAINERS.md](MAINTAINERS.md)
- [RELEASING.md](RELEASING.md)
- [SECURITY.md](SECURITY.md)
- [buildSrc/src/integTest/groovy/org/opensearch/gradle/DistributionDownloadPluginFuncTest.groovy](buildSrc/src/integTest/groovy/org/opensearch/gradle/DistributionDownloadPluginFuncTest.groovy)
- [buildSrc/src/integTest/groovy/org/opensearch/gradle/JdkDownloadPluginFuncTest.groovy](buildSrc/src/integTest/groovy/org/opensearch/gradle/JdkDownloadPluginFuncTest.groovy)
- [buildSrc/src/integTest/groovy/org/opensearch/gradle/fixtures/DistributionDownloadFixture.groovy](buildSrc/src/integTest/groovy/org/opensearch/gradle/fixtures/DistributionDownloadFixture.groovy)
- [buildSrc/src/integTest/groovy/org/opensearch/gradle/internal/InternalDistributionArchiveSetupPluginFuncTest.groovy](buildSrc/src/integTest/groovy/org/opensearch/gradle/internal/InternalDistributionArchiveSetupPluginFuncTest.groovy)
- [buildSrc/src/integTest/groovy/org/opensearch/gradle/internal/InternalDistributionBwcSetupPluginFuncTest.groovy](buildSrc/src/integTest/groovy/org/opensearch/gradle/internal/InternalDistributionBwcSetupPluginFuncTest.groovy)
- [buildSrc/src/integTest/groovy/org/opensearch/gradle/internal/InternalDistributionDownloadPluginFuncTest.groovy](buildSrc/src/integTest/groovy/org/opensearch/gradle/internal/InternalDistributionDownloadPluginFuncTest.groovy)
- [buildSrc/src/integTest/resources/org/opensearch/gradle/internal/fake_git/remote/distribution/archives/build.gradle](buildSrc/src/integTest/resources/org/opensearch/gradle/internal/fake_git/remote/distribution/archives/build.gradle)
- [buildSrc/src/main/java/org/opensearch/gradle/DistributionDownloadPlugin.java](buildSrc/src/main/java/org/opensearch/gradle/DistributionDownloadPlugin.java)
- [buildSrc/src/main/java/org/opensearch/gradle/OpenSearchDistribution.java](buildSrc/src/main/java/org/opensearch/gradle/OpenSearchDistribution.java)
- [buildSrc/src/main/java/org/opensearch/gradle/info/BuildParams.java](buildSrc/src/main/java/org/opensearch/gradle/info/BuildParams.java)
- [buildSrc/src/main/java/org/opensearch/gradle/info/GlobalBuildInfoPlugin.java](buildSrc/src/main/java/org/opensearch/gradle/info/GlobalBuildInfoPlugin.java)
- [buildSrc/src/main/java/org/opensearch/gradle/internal/InternalDistributionDownloadPlugin.java](buildSrc/src/main/java/org/opensearch/gradle/internal/InternalDistributionDownloadPlugin.java)
- [buildSrc/src/main/java/org/opensearch/gradle/util/Util.java](buildSrc/src/main/java/org/opensearch/gradle/util/Util.java)
- [buildSrc/src/test/java/org/opensearch/gradle/DistributionDownloadPluginTests.java](buildSrc/src/test/java/org/opensearch/gradle/DistributionDownloadPluginTests.java)
- [buildSrc/src/test/java/org/opensearch/gradle/OpenSearchDistributionTests.java](buildSrc/src/test/java/org/opensearch/gradle/OpenSearchDistributionTests.java)
- [client/rest-high-level/src/test/resources/org/opensearch/client/security/delegate_pki/README.md](client/rest-high-level/src/test/resources/org/opensearch/client/security/delegate_pki/README.md)
- [libs/ssl-config/src/test/resources/certs/pem-utils/README.md](libs/ssl-config/src/test/resources/certs/pem-utils/README.md)
- [plugins/repository-hdfs/licenses/avro-LICENSE.txt](plugins/repository-hdfs/licenses/avro-LICENSE.txt)
- [plugins/repository-hdfs/licenses/avro-NOTICE.txt](plugins/repository-hdfs/licenses/avro-NOTICE.txt)
- [plugins/repository-hdfs/licenses/json-smart-LICENSE.txt](plugins/repository-hdfs/licenses/json-smart-LICENSE.txt)
- [plugins/repository-hdfs/licenses/json-smart-NOTICE.txt](plugins/repository-hdfs/licenses/json-smart-NOTICE.txt)
- [plugins/repository-hdfs/licenses/netty-all-LICENSE.txt](plugins/repository-hdfs/licenses/netty-all-LICENSE.txt)
- [plugins/repository-hdfs/licenses/netty-all-NOTICE.txt](plugins/repository-hdfs/licenses/netty-all-NOTICE.txt)
- [qa/os/README.md](qa/os/README.md)
- [release-notes/opensearch.release-notes-2.4.0.md](release-notes/opensearch.release-notes-2.4.0.md)
- [rest-api-spec/README.md](rest-api-spec/README.md)

</details>



## Purpose and Scope

This document provides an overview of the OpenSearch project's governance model and development practices. It describes how the project is organized, who maintains it, and how contributors can participate in development. This page serves as an entry point to understanding the project's organizational structure and development workflows.

For detailed instructions on setting up a development environment, see [Development Environment Setup](#9.1). For information about maintainer responsibilities and code ownership structure, see [Maintainer Structure and Governance](#9.2). For the contribution workflow and pull request process, see [Contributing Guidelines and Pull Request Process](#9.3).

---

## Project Governance Model

OpenSearch follows an open governance model with clearly defined roles for maintainers and code owners. The project is maintained by a distributed team representing multiple organizations and individual contributors.

### Maintainer Roles

Maintainers have merge rights to the repository and are responsible for reviewing contributions, maintaining code quality, and making technical decisions. Maintainers must follow the responsibilities defined in the project's governance documents [MAINTAINERS.md:1-4]().

### Current Maintainers

The project currently has over 40 active maintainers representing diverse organizations:

| Affiliation | Count | Example Maintainers |
|------------|-------|-------------------|
| Amazon | 26 | [andrross](https://github.com/andrross), [ashking94](https://github.com/ashking94), [Bukhtawar](https://github.com/Bukhtawar) |
| Apple | 3 | [atris](https://github.com/atris), [msfroh](https://github.com/msfroh), [RS146BIJAY](https://github.com/RS146BIJAY) |
| Uber | 3 | [karenyrx](https://github.com/karenyrx), [varunbharadwaj](https://github.com/varunbharadwaj), [yupeng9](https://github.com/yupeng9) |
| ByteDance | 3 | [guojialiang92](https://github.com/guojialiang92), [kkewwei](https://github.com/kkewwei), [bugmakerrrrrr](https://github.com/bugmakerrrrrr) |
| Independent | 1 | [reta](https://github.com/reta) |

The complete list of maintainers with their GitHub IDs and affiliations is maintained in [MAINTAINERS.md:7-43]().

**Emeritus Maintainers**: Former maintainers are recognized for their past contributions, including `dblock`, `VachaShah`, `nknize`, and others who have transitioned away from active maintenance [MAINTAINERS.md:45-63]().

Sources: [MAINTAINERS.md:1-63]()

### Code Ownership Structure

The repository uses a `CODEOWNERS` file to define ownership boundaries for different subsystems. This ensures that changes to critical components are reviewed by subject matter experts.

**Subsystem Ownership Diagram**
```mermaid
graph TB
    subgraph ["Default Ownership"]
        [DefaultOwners] -- "Default" --> ["@opensearch-project/opensearch-core-maintainers"]
    end
    
    subgraph ["Subsystem Specialists"]
        ["/modules/lang-painless/"] -- "Logic" --> ["@andrross, @msfroh, etc."]
        ["/modules/transport-netty4/"] -- "Networking" --> ["@peternied"]
        ["/server/src/main/java/org/opensearch/index/"] -- "Storage" --> ["@shwetathareja, @sohami, etc."]
        ["/server/src/main/java/org/opensearch/search/"] -- "Query" --> ["@msfroh, @Bukhtawar, etc."]
        ["/server/src/main/java/org/opensearch/identity/"] -- "Security" --> ["@peternied, @cwperks"]
    end
```

**Key Ownership Patterns**:

- **Default**: All files default to `@opensearch-project/opensearch-core-maintainers` [.github/CODEOWNERS:8]().
- **Transport Layer**: Network transport and netty integration in `modules/transport-netty4/` and `server/src/main/java/org/opensearch/transport/` is specifically owned by `@peternied` [.github/CODEOWNERS:12, 22]().
- **Indexing & Search**: Core indexing and search code in `server/src/main/java/org/opensearch/index/` and `server/src/main/java/org/opensearch/search/` requires review from a pool of maintainers including `@andrross`, `@msfroh`, and others [.github/CODEOWNERS:19-20]().
- **Extensions & Identity**: New extensibility frameworks and identity management are owned by `@peternied` and `@cwperks` [.github/CODEOWNERS:17-18]().

Sources: [.github/CODEOWNERS:1-30]()

---

## Development Environment Architecture

OpenSearch uses a sophisticated build and test infrastructure built on Gradle, with custom plugins for distribution management and quality assurance.

**Build Plugin Architecture**
```mermaid
graph TB
    subgraph ["Gradle Build System"]
        ["buildSrc"] -- "Provides" --> ["DistributionDownloadPlugin"]
        ["buildSrc"] -- "Provides" --> ["GlobalBuildInfoPlugin"]
    end
    
    subgraph ["Build Logic Entities"]
        ["DistributionDownloadPlugin"] -- "Configures" --> ["OpenSearchDistribution"]
        ["GlobalBuildInfoPlugin"] -- "Resolves" --> ["BwcVersions"]
        ["BwcVersions"] -- "Parses" --> ["Version.java"]
    end
```

**Key Build Components**:

1. **buildSrc/**: Contains custom Gradle plugins that define specialized build logic [AGENTS.md:11]().
   - `DistributionDownloadPlugin`: Manages downloading and extracting OpenSearch distributions [buildSrc/src/main/java/org/opensearch/gradle/DistributionDownloadPlugin.java:62](). It supports different artifact layouts for releases and snapshots [buildSrc/src/main/java/org/opensearch/gradle/DistributionDownloadPlugin.java:72-74]().
   - `GlobalBuildInfoPlugin`: Initializes global build parameters and introspects versions for backward compatibility [buildSrc/src/main/java/org/opensearch/gradle/info/GlobalBuildInfoPlugin.java:76, 149]().

2. **Project Layout**:
   - `server/`: Core OpenSearch server including distributed system framework [AGENTS.md:7]().
   - `plugins/` and `modules/`: Extensibility points that extend server interfaces [AGENTS.md:8-9]().
   - `sandbox/`: Experimental features like `analytics-backend-datafusion` which require native tools like `rustup` and `protoc` [DEVELOPER_GUIDE.md:98-105, AGENTS.md:12]().

Sources: [buildSrc/src/main/java/org/opensearch/gradle/DistributionDownloadPlugin.java:62-104](), [buildSrc/src/main/java/org/opensearch/gradle/info/GlobalBuildInfoPlugin.java:76-160](), [DEVELOPER_GUIDE.md:98-105](), [AGENTS.md:7-12]()

---

## Development Workflow

### Prerequisites and Environment Setup

- **JDK**: JDK 21 is the minimum supported version for building [DEVELOPER_GUIDE.md:80](). Backward compatibility tests require JDK 11 and JDK 17 [DEVELOPER_GUIDE.md:82]().
- **Native Tools**: Building the `sandbox` requires the Rust toolchain and the Protocol Buffers compiler (`protoc`) [DEVELOPER_GUIDE.md:96-108]().
- **Docker**: Required for building artifacts and executing certain test suites [DEVELOPER_GUIDE.md:116]().

### Common Build and Test Commands

- `./gradlew assemble`: Builds all distributions [DEVELOPER_GUIDE.md:125, AGENTS.md:22]().
- `./gradlew localDistro`: Builds a distribution for the local platform [DEVELOPER_GUIDE.md:131, AGENTS.md:23]().
- `./gradlew check`: Runs all verification tasks including unit, integration, and static checks [AGENTS.md:50]().
- `./gradlew generateProto`: Regenerates code from Protobuf definitions used for cross-version compatibility [DEVELOPER_GUIDE.md:142-145, AGENTS.md:27]().

Sources: [DEVELOPER_GUIDE.md:70-150](), [AGENTS.md:19-64]()

---

## Contribution and Governance Resources

- [Development Environment Setup](#9.1) — Detailed guide on JDKs, IDE integration (IntelliJ, VS Code), and running tests.
- [Maintainer Structure and Governance](#9.2) — Details on the project leadership, responsibilities, and decision-making.
- [Contributing Guidelines and Pull Request Process](#9.3) — Step-by-step instructions for submitting code, DCO requirements, and the review process.
- **DCO**: All contributions must include a `Signed-off-by` statement to comply with the Developer Certificate of Origin [CONTRIBUTING.md:81-83, AGENTS.md:106-107]().
- **Pull Request Template**: PRs should describe the change, link related issues, and confirm testing [.github/pull_request_template.md:8-21]().
- **Security**: Security vulnerabilities should be reported as per the security policy, not via public issues [.github/pull_request_template.md:3]().

Sources: [CONTRIBUTING.md:1-100](), [MAINTAINERS.md:1-63](), [.github/pull_request_template.md:1-22](), [AGENTS.md:101-111]()

---

