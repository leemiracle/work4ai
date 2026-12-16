<!-- source: DeepWiki mcp.deepwiki.com · repo spotify/luigi · page 4 Integrations · fetched 2026-11-19 -->

# Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [luigi/contrib/bigquery.py](luigi/contrib/bigquery.py)
- [luigi/contrib/bigquery_avro.py](luigi/contrib/bigquery_avro.py)
- [luigi/contrib/dataproc.py](luigi/contrib/dataproc.py)
- [luigi/contrib/external_daily_snapshot.py](luigi/contrib/external_daily_snapshot.py)
- [luigi/contrib/gcp.py](luigi/contrib/gcp.py)
- [luigi/contrib/hadoop.py](luigi/contrib/hadoop.py)
- [luigi/contrib/postgres.py](luigi/contrib/postgres.py)
- [luigi/contrib/rdbms.py](luigi/contrib/rdbms.py)
- [luigi/contrib/redshift.py](luigi/contrib/redshift.py)
- [luigi/contrib/s3.py](luigi/contrib/s3.py)
- [test/contrib/bigquery_avro_test.py](test/contrib/bigquery_avro_test.py)
- [test/contrib/bigquery_gcloud_test.py](test/contrib/bigquery_gcloud_test.py)
- [test/contrib/bigquery_test.py](test/contrib/bigquery_test.py)
- [test/contrib/dataproc_test.py](test/contrib/dataproc_test.py)
- [test/contrib/hadoop_test.py](test/contrib/hadoop_test.py)
- [test/contrib/rdbms_test.py](test/contrib/rdbms_test.py)
- [test/contrib/redshift_test.py](test/contrib/redshift_test.py)
- [test/contrib/s3_test.py](test/contrib/s3_test.py)
- [test/contrib/streaming_test.py](test/contrib/streaming_test.py)

</details>



This page provides an overview of Luigi's integrations with external systems and services. Luigi offers a rich ecosystem of connectors that enable workflows to interact with various storage systems, databases, and processing frameworks.

Luigi's integration architecture follows a consistent pattern across different systems, typically providing:
1. **Target** classes for representing external data locations
2. **Task** classes for operations against the external systems
3. **Client** classes for handling the actual communication with external services

For information about core Luigi concepts like Tasks and Targets, see [Core Concepts](#2).

## Integration Architecture

The following diagram shows how Luigi integrations fit into the overall system architecture:

```mermaid
flowchart TD
    subgraph "Core Luigi"
        Task["Task"]
        Target["Target"]
        Parameter["Parameter"]
    end

    subgraph "Storage Integrations"
        S3Target["S3Target"]
        HDFSTarget["HDFSTarget"]
        GCSTarget["GCSTarget"]
    end

    subgraph "Database Integrations"
        PostgresTarget["PostgresTarget"]
        RedshiftTarget["RedshiftTarget"]
        BigQueryTarget["BigQueryTarget"]
    end

    subgraph "Processing Integrations"
        JobTask["Hadoop JobTask"]
        DataprocTask["DataprocTask"]
    end

    Task --> S3Target
    Task --> HDFSTarget
    Task --> GCSTarget
    Task --> PostgresTarget
    Task --> RedshiftTarget
    Task --> BigQueryTarget

    Target --> S3Target
    Target --> HDFSTarget
    Target --> GCSTarget
    Target --> PostgresTarget
    Target --> RedshiftTarget
    Target --> BigQueryTarget
```

Sources: [luigi/contrib/s3.py](), [luigi/contrib/bigquery.py](), [luigi/contrib/redshift.py](), [luigi/contrib/hadoop.py](), [luigi/contrib/postgres.py](), [luigi/contrib/dataproc.py]()

## Cloud Storage Integrations

Luigi provides integration with several cloud storage services, allowing tasks to read from and write to these systems.

### Amazon S3

Luigi's S3 integration enables workflows to interact with Amazon S3 for object storage.

```mermaid
classDiagram
    class S3Client {
        +s3
        +exists(path)
        +remove(path, recursive)
        +move(source_path, destination_path)
        +get_key(path)
        +put(local_path, destination_s3_path)
        +put_string(content, destination_s3_path)
        +put_multipart(local_path, destination_s3_path)
        +copy(source_path, destination_path)
        +get(s3_path, destination_local_path)
        +get_as_bytes(s3_path)
        +get_as_string(s3_path)
        +isdir(path)
        +mkdir(path, parents, raise_if_exists)
        +listdir(path)
        +list(path)
    }

    class S3Target {
        +path
        +format
        +fs
        +exists()
        +open(mode)
    }

    class AtomicS3File {
        +tmp_path
        +path
        +s3_client
        +move_to_final_destination()
    }

    class FileSystem {
    }

    class FileSystemTarget {
    }

    FileSystem <|-- S3Client
    FileSystemTarget <|-- S3Target
    S3Target --> S3Client : uses
    AtomicS3File --> S3Client : uses
```

**Key Components:**
- `S3Client`: Handles interaction with S3 using boto3
- `S3Target`: Represents a file or directory on S3
- `AtomicS3File`: Provides atomic write capabilities to S3

**Usage Example:**
```python
import luigi
from luigi.contrib.s3 import S3Target

class MyS3Task(luigi.Task):
    def output(self):
        return S3Target('s3://my-bucket/my-path/my-file.txt')
    
    def run(self):
        with self.output().open('w') as f:
            f.write('Hello, S3!')
```

Sources: [luigi/contrib/s3.py:68-813]()

### Google Cloud Storage

Luigi's Google Cloud Storage (GCS) integration is primarily used alongside other GCP services like BigQuery and Dataproc.

**Key Components:**
- `GCSTarget`: Represents a file or directory on GCS
- `GCSClient`: Handles interaction with GCS using Google API clients

**Usage Example:**
```python
import luigi
from luigi.contrib.gcs import GCSTarget

class MyGCSTask(luigi.Task):
    def output(self):
        return GCSTarget('gs://my-bucket/my-path/my-file.txt')
    
    def run(self):
        with self.output().open('w') as f:
            f.write('Hello, GCS!')
```

Sources: [luigi/contrib/bigquery_gcloud_test.py:113](), [luigi/contrib/gcp.py:15-46]()

## Database Integrations

Luigi provides integration with several database systems, allowing tasks to read from and write to these databases.

### Relational Database Management Systems (RDBMS)

Luigi has a common framework for RDBMS integrations that is used by specific database connectors like PostgreSQL and Redshift.

```mermaid
classDiagram
    class CopyToTable {
        +host
        +database
        +user
        +password
        +table
        +port
        +columns
        +null_values
        +column_separator
        +create_table(connection)
        +update_id
        +output()
        +init_copy(connection)
        +post_copy(connection)
        +copy(cursor, file)
        +run()
    }

    class _MetadataColumnsMixin {
        +metadata_columns
        +metadata_queries
        +enable_metadata_columns
        +_add_metadata_columns(connection)
        +_column_exists(cursor, column_name)
        +_add_column_to_table(cursor, column)
        +post_copy_metacolumns(cursor)
    }

    _MetadataColumnsMixin <|-- CopyToTable
```

**Key Components:**
- `CopyToTable`: Base Task for copying data into a relational database
- `_MetadataColumnsMixin`: Provides functionality for managing metadata columns

Sources: [luigi/contrib/rdbms.py:30-264]()

### PostgreSQL

Luigi's PostgreSQL integration extends the common RDBMS framework for PostgreSQL-specific functionality.

```mermaid
classDiagram
    class PostgresTarget {
        +host
        +database
        +user
        +password
        +table
        +update_id
        +port
        +touch(connection)
        +exists(connection)
        +connect()
        +create_marker_table()
    }

    class CopyToTable {
    }

    class PostgresCopyToTable {
        +run()
    }

    CopyToTable <|-- PostgresCopyToTable
```

**Key Components:**
- `PostgresTarget`: Represents a table in PostgreSQL
- `PostgresCopyToTable`: Task for copying data into PostgreSQL tables

**Usage Example:**
```python
import luigi
from luigi.contrib.postgres import PostgresTarget, PostgresCopyToTable

class MyCopyToPostgresTask(PostgresCopyToTable):
    host = 'localhost'
    database = 'mydatabase'
    user = 'myuser'
    password = 'mypassword'
    table = 'mytable'
    columns = [('id', 'INT'), ('name', 'TEXT')]
    
    def requires(self):
        return SomeOtherTask()
```

Sources: [luigi/contrib/postgres.py:165-302]()

### Amazon Redshift

Luigi's Redshift integration provides capabilities for working with Amazon Redshift data warehouses.

```mermaid
classDiagram
    class RedshiftTarget {
        +host
        +database
        +user
        +password
        +table
        +update_id
    }

    class S3CopyToTable {
        +s3_load_path()
        +copy_options
        +prune_table
        +prune_column
        +prune_date
        +table_attributes
        +table_constraints
        +do_truncate_table
        +schema
        +table_type
        +queries
        +truncate_table(connection)
        +prune(connection)
        +create_schema(connection)
        +create_table(connection)
        +run()
        +copy(cursor, file)
        +init_copy(connection)
        +post_copy(cursor)
    }

    class S3CopyJSONToTable {
        +jsonpath
        +copy_json_options
        +copy(cursor, file)
    }

    class RedshiftQuery {
        +query
        +run()
    }

    class RedshiftUnloadTask {
        +s3_unload_path
        +unload_options
        +unload_query
        +run()
    }

    S3CopyToTable <|-- S3CopyJSONToTable
```

**Key Components:**
- `RedshiftTarget`: Represents a table in Amazon Redshift
- `S3CopyToTable`: Task for copying data from S3 to Redshift
- `S3CopyJSONToTable`: Specialized Task for JSON data
- `RedshiftQuery`: Task for running queries on Redshift
- `RedshiftUnloadTask`: Task for unloading data from Redshift to S3

**Usage Example:**
```python
import luigi
from luigi.contrib.redshift import S3CopyToTable

class MyCopyToRedshiftTask(S3CopyToTable):
    aws_access_key_id = 'your-access-key'
    aws_secret_access_key = 'your-secret-key'
    host = 'redshift-cluster.region.redshift.amazonaws.com'
    database = 'mydatabase'
    user = 'myuser'
    password = 'mypassword'
    table = 'mytable'
    columns = [('id', 'INT'), ('name', 'VARCHAR(255)')]
    
    def s3_load_path(self):
        return 's3://my-bucket/my-path/'
```

Sources: [luigi/contrib/redshift.py:126-812]()

### Google BigQuery

Luigi's BigQuery integration enables workflows to interact with Google BigQuery for data warehousing and analytics.

```mermaid
classDiagram
    class BigQueryClient {
        +dataset_exists(dataset)
        +table_exists(table)
        +make_dataset(dataset)
        +delete_dataset(dataset)
        +delete_table(table)
        +list_datasets(project_id)
        +list_tables(dataset)
        +get_view(table)
        +update_view(table, view)
        +run_job(project_id, body, dataset)
        +copy(source_table, dest_table)
    }

    class BigQueryTarget {
        +table
        +client
        +exists()
    }

    class MixinBigQueryBulkComplete {
        +bulk_complete(parameter_tuples)
    }

    class BigQueryLoadTask {
        +source_format
        +encoding
        +write_disposition
        +schema
        +max_bad_records
        +field_delimiter
        +source_uris()
        +skip_leading_rows
        +allow_jagged_rows
        +ignore_unknown_values
        +allow_quoted_new_lines
        +configure_job(configuration)
        +run()
    }

    class BigQueryRunQueryTask {
        +write_disposition
        +create_disposition
        +flatten_results
        +query
        +query_mode
        +udf_resource_uris
        +use_legacy_sql
        +configure_job(configuration)
        +run()
    }

    class BigQueryCreateViewTask {
        +view
        +complete()
        +run()
    }

    class BigQueryExtractTask {
        +destination_uris
        +print_header
        +field_delimiter
        +destination_format
        +compression
        +configure_job(configuration)
        +run()
    }

    BigQueryLoadTask <|-- BigQueryLoadAvro
    MixinBigQueryBulkComplete <|-- BigQueryLoadTask
    MixinBigQueryBulkComplete <|-- BigQueryRunQueryTask
    MixinBigQueryBulkComplete <|-- BigQueryExtractTask
```

**Key Components:**
- `BigQueryClient`: Handles interaction with BigQuery API
- `BigQueryTarget`: Represents a table in BigQuery
- `BigQueryLoadTask`: Task for loading data into BigQuery
- `BigQueryRunQueryTask`: Task for running queries in BigQuery
- `BigQueryCreateViewTask`: Task for creating views in BigQuery
- `BigQueryExtractTask`: Task for extracting data from BigQuery to GCS
- `BigQueryLoadAvro`: Specialized Task for loading Avro data

**Usage Example:**
```python
import luigi
from luigi.contrib.bigquery import BigQueryRunQueryTask, BigQueryTarget

class MyBigQueryTask(BigQueryRunQueryTask):
    query = 'SELECT * FROM mydataset.mytable LIMIT 10'
    
    def output(self):
        return BigQueryTarget('my-project', 'mydataset', 'myresulttable')
```

Sources: [luigi/contrib/bigquery.py:127-876](), [luigi/contrib/bigquery_avro.py:19-111]()

## Big Data Processing Integrations

Luigi provides integration with several big data processing frameworks, allowing tasks to execute jobs on these platforms.

### Hadoop

Luigi's Hadoop integration enables workflows to run MapReduce jobs on Hadoop clusters.

```mermaid
classDiagram
    class JobTask {
        +mapper
        +combiner
        +reducer
        +job_runner()
        +input_hadoop()
        +output()
        +run()
    }

    class HadoopJobRunner {
        +streaming_jar
        +modules
        +streaming_args
        +libjars
        +libjars_in_hdfs
        +archives
        +jobconfs
        +input_format
        +output_format
        +run_job(job)
    }

    class DefaultHadoopJobRunner {
    }

    class LocalJobRunner {
        +run_job(job)
    }

    HadoopJobRunner <|-- DefaultHadoopJobRunner
```

**Key Components:**
- `JobTask`: Base class for Hadoop MapReduce jobs
- `HadoopJobRunner`: Runs Hadoop streaming jobs
- `DefaultHadoopJobRunner`: Configured with default settings
- `LocalJobRunner`: Runs jobs locally for testing

**Usage Example:**
```python
import luigi
from luigi.contrib.hadoop import JobTask

class MyMapReduceJob(JobTask):
    def mapper(self, line):
        yield line.strip(), 1
        
    def reducer(self, key, values):
        yield key, sum(values)
        
    def output(self):
        return luigi.contrib.hdfs.HdfsTarget('/path/to/output')
```

Sources: [luigi/contrib/hadoop.py:664-813]()

### Google Dataproc

Luigi's Dataproc integration enables workflows to run Spark and PySpark jobs on Google Dataproc clusters.

```mermaid
classDiagram
    class _DataprocBaseTask {
        +gcloud_project_id
        +dataproc_cluster_name
        +dataproc_region
        +dataproc_client
    }

    class DataprocBaseTask {
        +submit_job(job_config)
        +submit_spark_job(jars, main_class, job_args)
        +submit_pyspark_job(job_file, extra_files, job_args)
        +wait_for_job()
    }

    class DataprocSparkTask {
        +main_class
        +jars
        +job_args
        +run()
    }

    class DataprocPysparkTask {
        +job_file
        +extra_files
        +job_args
        +run()
    }

    class CreateDataprocClusterTask {
        +gcloud_zone
        +gcloud_network
        +master_node_type
        +master_disk_size
        +worker_node_type
        +worker_disk_size
        +worker_normal_count
        +worker_preemptible_count
        +image_version
        +_get_cluster_status()
        +_get_client()
        +run()
        +complete()
    }

    _DataprocBaseTask <|-- DataprocBaseTask
    _DataprocBaseTask <|-- CreateDataprocClusterTask
    DataprocBaseTask <|-- DataprocSparkTask
    DataprocBaseTask <|-- DataprocPysparkTask
```

**Key Components:**
- `DataprocBaseTask`: Base class for Dataproc tasks
- `DataprocSparkTask`: For running Spark on Dataproc
- `DataprocPysparkTask`: For running PySpark on Dataproc
- `CreateDataprocClusterTask`: For creating Dataproc clusters

**Usage Example:**
```python
import luigi
from luigi.contrib.dataproc import DataprocPysparkTask

class MyPysparkTask(DataprocPysparkTask):
    gcloud_project_id = 'my-project'
    dataproc_cluster_name = 'my-cluster'
    job_file = 'gs://my-bucket/my-job.py'
    extra_files = 'gs://my-bucket/helper.py'
    job_args = 'input_path,output_path'
```

Sources: [luigi/contrib/dataproc.py:35-141]()

## Data Format Integrations

Luigi provides integration with several data formats, allowing tasks to work with these formats across different storage systems.

### Avro Integration for BigQuery

Luigi's BigQueryLoadAvro integration allows loading Avro-formatted data into BigQuery while preserving schema information.

```mermaid
classDiagram
    class BigQueryLoadTask {
    }

    class BigQueryLoadAvro {
        +source_format = "AVRO"
        +_avro_uri(target)
        +source_uris()
        +_get_input_schema()
        +_set_output_doc(avro_schema)
        +run()
    }

    BigQueryLoadTask <|-- BigQueryLoadAvro
```

**Key Components:**
- `BigQueryLoadAvro`: Specialized Task for loading Avro data into BigQuery while preserving schema documentation

**Usage Example:**
```python
import luigi
from luigi.contrib.bigquery_avro import BigQueryLoadAvro
from luigi.contrib.gcs import GCSTarget

class MyAvroLoadTask(BigQueryLoadAvro):
    def requires(self):
        return SomeTaskThatOutputsAvroToGCS()
        
    def output(self):
        return BigQueryTarget('my-project', 'mydataset', 'mytable')
```

Sources: [luigi/contrib/bigquery_avro.py:19-111]()

## Cross-System Integrations

Many Luigi workflows involve transferring data between different systems. Luigi's integration ecosystem makes this straightforward.

```mermaid
flowchart TD
    subgraph "Data Flow Examples"
        S3["Amazon S3"] -->|S3CopyToTable| Redshift["Amazon Redshift"]
        GCS["Google Cloud Storage"] -->|BigQueryLoadTask| BQ["Google BigQuery"]
        BQ -->|BigQueryExtractTask| GCS
        Redshift -->|RedshiftUnloadTask| S3
        Hadoop -->|JobTask output| HDFS["Hadoop HDFS"]
        HDFS -->|HdfsTarget input| Hadoop
        BQ -->|input()| Dataproc["Google Dataproc"]
        Dataproc -->|output()| GCS
    end
```

Sources: [luigi/contrib/redshift.py:144-210](), [luigi/contrib/bigquery.py:487-528](), [luigi/contrib/bigquery.py:754-848](), [luigi/contrib/dataproc.py:113-141]()

## Best Practices for Integrations

When using Luigi integrations, consider these best practices:

1. **Authentication**: Properly manage credentials for cloud services. Most integrations support multiple authentication methods:
   - Explicit credentials in task parameters
   - Environment variables
   - Configuration files
   - Default credential chains

2. **Error Handling**: Many integrations implement retry logic for transient failures, but your workflows should handle service-specific errors appropriately.

3. **Atomicity**: Use atomic operations where possible to ensure consistency in case of failures:
   - `AtomicS3File` for S3 operations
   - Table-based markers for database operations

4. **Configuration**: Use Luigi's configuration system for storing connection details rather than hardcoding them in tasks.

5. **Testing**: Consider using local implementations for testing, such as `LocalJobRunner` for Hadoop jobs.

## Further Reading

For detailed documentation on specific integrations:
- [Task & Parameters](#2.1)
- [Targets & Storage](#2.2)
- [Workers & Task Execution](#2.3)
- [Command Line Interface](#3.1)

Sources: [luigi/contrib/s3.py:554-563](), [luigi/contrib/redshift.py:126-139](), [luigi/contrib/hadoop.py:600-607]()

---

