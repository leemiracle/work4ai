<!-- source: DeepWiki mcp.deepwiki.com · repo apache/predictionio · page 2 Installation · fetched 2026-11-19 -->

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [LICENSE.txt](LICENSE.txt)
- [NOTICE.txt](NOTICE.txt)
- [README.md](README.md)
- [bin/install.sh](bin/install.sh)
- [build.sbt](build.sbt)
- [conf/pio-env.sh.template](conf/pio-env.sh.template)
- [conf/pio-vendors.sh](conf/pio-vendors.sh)
- [core/build.sbt](core/build.sbt)
- [data/build.sbt](data/build.sbt)
- [docs/manual/data/versions.yml](docs/manual/data/versions.yml)
- [docs/manual/source/archived/launch-aws.html.md.erb](docs/manual/source/archived/launch-aws.html.md.erb)
- [docs/manual/source/install/index.html.md.erb](docs/manual/source/install/index.html.md.erb)
- [docs/manual/source/install/install-docker.html.md.erb](docs/manual/source/install/install-docker.html.md.erb)
- [docs/manual/source/install/install-sourcecode.html.md.erb](docs/manual/source/install/install-sourcecode.html.md.erb)
- [docs/manual/source/system/deploy-cloudformation.html.md.erb](docs/manual/source/system/deploy-cloudformation.html.md.erb)
- [make-distribution.sh](make-distribution.sh)
- [project/assembly.sbt](project/assembly.sbt)
- [project/build.properties](project/build.properties)
- [project/plugins.sbt](project/plugins.sbt)
- [storage/elasticsearch/build.sbt](storage/elasticsearch/build.sbt)
- [tests/Dockerfile](tests/Dockerfile)
- [tests/after_script.travis.sh](tests/after_script.travis.sh)
- [tests/before_script.travis.sh](tests/before_script.travis.sh)
- [tests/build_docker.sh](tests/build_docker.sh)
- [tests/check_libraries.sh](tests/check_libraries.sh)
- [tests/docker-compose.yml](tests/docker-compose.yml)
- [tests/docker-files/env-conf/hbase-site.xml](tests/docker-files/env-conf/hbase-site.xml)
- [tests/docker-files/env-conf/pio-env.sh](tests/docker-files/env-conf/pio-env.sh)
- [tests/docker-files/init.sh](tests/docker-files/init.sh)
- [tests/run_docker.sh](tests/run_docker.sh)
- [tests/script.travis.sh](tests/script.travis.sh)
- [tests/unit.sh](tests/unit.sh)
- [tools/build.sbt](tools/build.sbt)
- [tools/src/main/scala/org/apache/predictionio/tools/commands/AccessKey.scala](tools/src/main/scala/org/apache/predictionio/tools/commands/AccessKey.scala)
- [tools/src/main/scala/org/apache/predictionio/tools/commands/Management.scala](tools/src/main/scala/org/apache/predictionio/tools/commands/Management.scala)
- [tools/src/main/scala/org/apache/predictionio/tools/commands/Template.scala](tools/src/main/scala/org/apache/predictionio/tools/commands/Template.scala)

</details>



This document provides a comprehensive guide to installing Apache PredictionIO on your system. It covers the different installation methods available, system requirements, and step-by-step instructions for each approach. For information about using PredictionIO after installation, see [Getting Started](#3).

## System Requirements

Before installing PredictionIO, ensure your system meets the following requirements:

| Component | Requirement |
|-----------|-------------|
| Java | Java SE Development Kit 8 |
| Apache Spark | Version 2.0+ |
| Apache Hadoop | Version 2.6 or 2.7 |
| Storage Options | One of the following combinations: <br>- PostgreSQL 9.6 or MySQL 5.1<br>- Apache HBase 1.2<br>- Elasticsearch 6.x (5.6 deprecated) |
| Operating System | Linux, macOS or systems that support the above software |
| Memory | Minimum 4GB RAM (8GB+ recommended) |
| Disk Space | 300MB for PredictionIO + additional space for data |

Sources: [docs/manual/source/install/index.html.md.erb:21-35](), [build.sbt:58-67]()

## Installation Methods Overview

PredictionIO offers several installation methods to suit different deployment needs:

```mermaid
flowchart TD
    Start["Choose Installation Method"]
    Binary["Binary Installation
    - Simple setup
    - Pre-built packages"]
    Source["Source Installation
    - Customizable build
    - Latest features"]
    Docker["Docker Installation
    - Containerized
    - Isolated environment"]
    AWS["AWS Marketplace
    - Cloud deployment
    - Managed infrastructure"]

    Start --> Binary
    Start --> Source
    Start --> Docker
    Start --> AWS
```

Sources: [README.md:42-48](), [docs/manual/source/install/index.html.md.erb:37-54]()

## Binary Installation

The binary installation method is the quickest way to get started with PredictionIO.

### Download Binary Distribution

1. Download the latest release from an Apache mirror:
   ```
   wget https://archive.apache.org/dist/predictionio/0.14.0/apache-predictionio-0.14.0-bin.tar.gz
   ```

2. Verify the release using signatures and checksums:
   ```
   # Download KEYS file
   wget https://www.apache.org/dist/predictionio/KEYS
   
   # Import keys
   gpg --import KEYS
   
   # Verify the release
   gpg --verify apache-predictionio-0.14.0-bin.tar.gz.asc apache-predictionio-0.14.0-bin.tar.gz
   ```

3. Extract the archive:
   ```
   tar zxvf apache-predictionio-0.14.0-bin.tar.gz
   ```

Sources: [docs/manual/source/install/install-sourcecode.html.md.erb:25-61]()

## Source Installation

Building from source gives you more control over PredictionIO's components.

### Getting the Source Code

1. Download the source release:
   ```
   wget https://archive.apache.org/dist/predictionio/0.14.0/apache-predictionio-0.14.0.tar.gz
   ```

2. Verify the release:
   ```
   gpg --verify apache-predictionio-0.14.0.tar.gz.asc apache-predictionio-0.14.0.tar.gz
   ```

3. Extract the source:
   ```
   tar zxvf apache-predictionio-0.14.0.tar.gz
   ```

### Building from Source

1. Navigate to the source directory:
   ```
   cd apache-predictionio-0.14.0
   ```

2. Build using the make-distribution script:
   ```
   ./make-distribution.sh
   ```

   You can customize the build by passing additional parameters:
   ```
   ./make-distribution.sh -Dscala.version=2.11.12 -Dspark.version=2.4.0 -Delasticsearch.version=6.4.2
   ```

3. Extract the built distribution:
   ```
   tar zxvf PredictionIO-0.14.0.tar.gz
   ```

Sources: [docs/manual/source/install/install-sourcecode.html.md.erb:63-125](), [make-distribution.sh:1-124]()

### Customization Options

When building from source, you can customize various components:

| Parameter | Description | Default |
|-----------|-------------|---------|
| scala.version | Scala version | 2.11.12 |
| spark.version | Apache Spark version | 2.1.3 |
| hadoop.version | Apache Hadoop version | 2.7.7 |
| elasticsearch.version | Elasticsearch version | 6.8.1 |
| hbase.version | Apache HBase version | 1.2.6 |

Sources: [build.sbt:38-70](), [make-distribution.sh:32-71]()

## Installing Dependencies

After obtaining the PredictionIO distribution, you need to set up its dependencies.

```mermaid
flowchart TD
    PIO["PredictionIO"]
    Spark["Apache Spark"]
    Storage["Storage Layer"]
    PGSQL["PostgreSQL"]
    MySQL["MySQL"]
    ES["Elasticsearch"]
    HBase["HBase"]
    HDFS["HDFS"]
    S3["S3"]
    LocalFS["Local File System"]
    
    PIO --> Spark
    PIO --> Storage
    Storage --> PGSQL
    Storage --> MySQL
    Storage --> ES
    Storage --> HBase
    Storage --> HDFS
    Storage --> S3
    Storage --> LocalFS
```

Sources: [bin/install.sh:20-26](), [conf/pio-env.sh.template:26-107]()

### Using the Automated Installation Script

PredictionIO provides an automated installation script that can set up everything for you:

1. Run the installation script:
   ```
   curl -sSL https://raw.githubusercontent.com/apache/predictionio/master/bin/install.sh | bash
   ```

2. The script will:
   - Detect your operating system
   - Install Java if needed
   - Set up PredictionIO in $HOME/PredictionIO
   - Install and configure Spark
   - Set up your chosen storage options

3. You can customize the installation by answering the prompts during the installation process.

Sources: [bin/install.sh:1-486]()

### Manual Dependency Installation

If you prefer to install dependencies manually:

#### 1. Spark Setup

1. Create a vendors directory:
   ```
   mkdir PredictionIO-0.14.0/vendors
   ```

2. Download and install Spark:
   ```
   wget https://archive.apache.org/dist/spark/spark-2.4.0/spark-2.4.0-bin-hadoop2.7.tgz
   tar xvfz spark-2.4.0-bin-hadoop2.7.tgz -C PredictionIO-0.14.0/vendors
   ```

3. Update the Spark configuration in `conf/pio-env.sh`:
   ```
   SPARK_HOME=/path/to/PredictionIO-0.14.0/vendors/spark-2.4.0-bin-hadoop2.7
   ```

#### 2. Storage Backend Setup

Choose one of the following storage options:

##### Option 1: PostgreSQL

1. Install PostgreSQL:
   ```
   # For Debian/Ubuntu
   sudo apt-get install postgresql-9.6
   
   # Create database and user
   sudo -u postgres createdb pio
   sudo -u postgres createuser -P pio
   ```

2. Download JDBC driver:
   ```
   wget https://jdbc.postgresql.org/download/postgresql-42.0.0.jar -P PredictionIO-0.14.0/lib/
   ```

3. Configure in `conf/pio-env.sh` (already set by default).

##### Option 2: Elasticsearch + HBase

1. Install Elasticsearch:
   ```
   wget https://download.elasticsearch.org/elasticsearch/elasticsearch/elasticsearch-6.8.1.tar.gz
   tar zxf elasticsearch-6.8.1.tar.gz -C PredictionIO-0.14.0/vendors
   ```

2. Configure Elasticsearch:
   ```
   echo 'network.host: 127.0.0.1' >> PredictionIO-0.14.0/vendors/elasticsearch-6.8.1/config/elasticsearch.yml
   ```

3. Install HBase:
   ```
   wget http://archive.apache.org/dist/hbase/1.2.6/hbase-1.2.6-bin.tar.gz
   tar zxf hbase-1.2.6-bin.tar.gz -C PredictionIO-0.14.0/vendors
   ```

4. Configure HBase:
   ```
   cat > PredictionIO-0.14.0/vendors/hbase-1.2.6/conf/hbase-site.xml << EOT
   <configuration>
     <property>
       <name>hbase.rootdir</name>
       <value>file:///$HOME/PredictionIO-0.14.0/vendors/hbase-1.2.6/data</value>
     </property>
     <property>
       <name>hbase.zookeeper.property.dataDir</name>
       <value>$HOME/PredictionIO-0.14.0/vendors/zookeeper</value>
     </property>
   </configuration>
   EOT
   ```

5. Update `conf/pio-env.sh` to use Elasticsearch and HBase.

Sources: [bin/install.sh:316-445](), [docs/manual/source/install/install-sourcecode.html.md.erb:138-174]()

## Configuration

The main configuration file for PredictionIO is `conf/pio-env.sh`. Create this file from the template:

```
cp conf/pio-env.sh.template conf/pio-env.sh
```

Key configuration settings include:

```mermaid
flowchart LR
    subgraph "Configuration Flow"
        Config["pio-env.sh"] --> Env["Environment Variables"]
        Env --> Meta["Metadata Storage"]
        Env --> Event["Event Storage"]
        Env --> Model["Model Storage"]
    end
    
    subgraph "Storage Options"
        PGSQL["PostgreSQL"]
        MySQL["MySQL"]
        ES["Elasticsearch"]
        HBase["HBase"]
        LocalFS["Local File System"]
        HDFS["HDFS"]
        S3["S3"]
    end
    
    Meta --> PGSQL
    Meta --> MySQL
    Meta --> ES
    
    Event --> PGSQL
    Event --> MySQL
    Event --> ES
    Event --> HBase
    
    Model --> PGSQL
    Model --> MySQL
    Model --> LocalFS
    Model --> HDFS
    Model --> S3
```

Sources: [conf/pio-env.sh.template:1-107](), [bin/install.sh:374-407]()

## Docker Installation

Docker provides an isolated, containerized environment for running PredictionIO.

### Prerequisites

- Docker and Docker Compose installed
- Basic knowledge of Docker containerization

### Installation Steps

1. Clone the PredictionIO repository to get the Docker files:
   ```
   git clone https://github.com/apache/predictionio.git
   cd predictionio/docker
   ```

2. Build the PredictionIO Docker image:
   ```
   docker build -t predictionio/pio pio
   ```

3. Use Docker Compose to start PredictionIO with your chosen storage backend:
   ```
   # For PostgreSQL storage
   docker-compose -f docker-compose.yml \
       -f pgsql/docker-compose.base.yml \
       -f pgsql/docker-compose.meta.yml \
       -f pgsql/docker-compose.event.yml \
       -f pgsql/docker-compose.model.yml \
       up
   ```

4. Verify the installation:
   ```
   export PATH=`pwd`/bin:$PATH
   pio-docker status
   ```

Sources: [docs/manual/source/install/install-docker.html.md.erb:1-128](), [tests/docker-compose.yml:1-46](), [tests/Dockerfile:1-71]()

## Verifying Installation

After installation, verify that everything is working correctly:

1. Set up environment variables:
   ```
   export PATH=$PATH:/path/to/PredictionIO-0.14.0/bin
   ```

2. Check the status:
   ```
   pio status
   ```

You should see output similar to:
```
[INFO] [Management$] Your system is all ready to go.
```

If there are issues, the output will provide specific error messages to help you troubleshoot.

Sources: [tools/src/main/scala/org/apache/predictionio/tools/commands/Management.scala:99-180]()

## Installation Architecture

This diagram illustrates the installation architecture and the relationships between components:

```mermaid
graph TD
    subgraph "Installation Process"
        Install["Installation"]
        Binary["Binary Installation"]
        Source["Source Code Installation"]
        Docker["Docker Installation"]
        Deps["Dependencies"]
        Config["Configuration"]
        Verify["Verification"]
        
        Install --> Binary
        Install --> Source
        Install --> Docker
        Binary --> Deps
        Source --> Deps
        Docker --> Config
        Deps --> Config
        Config --> Verify
    end
    
    subgraph "PredictionIO Components"
        PIO["PredictionIO"]
        ES["Event Server"]
        Engine["Engine Server"]
        Spark["Apache Spark"]
        Storage["Storage Layer"]
        
        PIO --> ES
        PIO --> Engine
        PIO --> Spark
        PIO --> Storage
        
        Storage --> Meta["Metadata Repository"]
        Storage --> Event["Event Repository"]
        Storage --> Model["Model Repository"]
    end
    
    Verify --> PIO
```

Sources: [build.sbt:93-171](), [bin/install.sh:374-442]()

## Next Steps

After successfully installing PredictionIO:

1. Set up your first application using the CLI:
   ```
   pio app new MyFirstApp
   ```

2. Start the Event Server (if not already running):
   ```
   pio eventserver
   ```

3. Continue to the [Getting Started](#3) guide to create your first prediction engine.

Sources: [README.md:50-61]()

## Troubleshooting

Here are solutions to common installation issues:

| Issue | Solution |
|-------|----------|
| Java version mismatch | Ensure you have Java 8 installed and JAVA_HOME is correctly set |
| Storage connection failures | Check that your storage backends are properly configured in pio-env.sh |
| Permission issues | Ensure proper file permissions for the PredictionIO installation directory |
| Out of memory errors | Increase Java heap size by setting appropriate JVM options |
| Network issues | Verify that all required ports are accessible and not blocked by firewalls |

If you encounter problems not listed here, check the [JIRA issue tracker](https://issues.apache.org/jira/browse/PIO) or seek help from the user mailing list.

Sources: [bin/install.sh:482-484](), [README.md:63-65]()

---

