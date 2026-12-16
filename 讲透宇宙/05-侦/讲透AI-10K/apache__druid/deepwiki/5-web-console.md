<!-- source: DeepWiki mcp.deepwiki.com · repo apache/druid · page 5 Web Console · fetched 2026-11-19 -->

# Web Console

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/src/test/java/org/apache/druid/benchmark/DruidSchemaInternRowSignatureBenchmark.java](benchmarks/src/test/java/org/apache/druid/benchmark/DruidSchemaInternRowSignatureBenchmark.java)
- [distribution/bin/check-licenses.py](distribution/bin/check-licenses.py)
- [docs/querying/sql-metadata-tables.md](docs/querying/sql-metadata-tables.md)
- [embedded-tests/src/test/java/org/apache/druid/testing/embedded/schema/SystemServerPropertiesTableTest.java](embedded-tests/src/test/java/org/apache/druid/testing/embedded/schema/SystemServerPropertiesTableTest.java)
- [extensions-contrib/druid-ranger-security/pom.xml](extensions-contrib/druid-ranger-security/pom.xml)
- [extensions-core/druid-pac4j/pom.xml](extensions-core/druid-pac4j/pom.xml)
- [extensions-core/kubernetes-extensions/pom.xml](extensions-core/kubernetes-extensions/pom.xml)
- [extensions-core/orc-extensions/pom.xml](extensions-core/orc-extensions/pom.xml)
- [extensions-core/parquet-extensions/pom.xml](extensions-core/parquet-extensions/pom.xml)
- [licenses.yaml](licenses.yaml)
- [owasp-dependency-check-suppressions.xml](owasp-dependency-check-suppressions.xml)
- [server/src/main/java/org/apache/druid/server/BuildInfo.java](server/src/main/java/org/apache/druid/server/BuildInfo.java)
- [server/src/main/java/org/apache/druid/server/DruidNode.java](server/src/main/java/org/apache/druid/server/DruidNode.java)
- [server/src/main/java/org/apache/druid/server/emitter/EmitterModule.java](server/src/main/java/org/apache/druid/server/emitter/EmitterModule.java)
- [server/src/test/java/org/apache/druid/server/BuildInfoTest.java](server/src/test/java/org/apache/druid/server/BuildInfoTest.java)
- [server/src/test/java/org/apache/druid/server/emitter/EmitterModuleTest.java](server/src/test/java/org/apache/druid/server/emitter/EmitterModuleTest.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/schema/DruidSchema.java](sql/src/main/java/org/apache/druid/sql/calcite/schema/DruidSchema.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/schema/DruidSchemaManager.java](sql/src/main/java/org/apache/druid/sql/calcite/schema/DruidSchemaManager.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/schema/NoopDruidSchemaManager.java](sql/src/main/java/org/apache/druid/sql/calcite/schema/NoopDruidSchemaManager.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/schema/SystemSchema.java](sql/src/main/java/org/apache/druid/sql/calcite/schema/SystemSchema.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/schema/SystemServerPropertiesTable.java](sql/src/main/java/org/apache/druid/sql/calcite/schema/SystemServerPropertiesTable.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/schema/DruidCalciteSchemaModuleTest.java](sql/src/test/java/org/apache/druid/sql/calcite/schema/DruidCalciteSchemaModuleTest.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/schema/DruidSchemaNoDataInitTest.java](sql/src/test/java/org/apache/druid/sql/calcite/schema/DruidSchemaNoDataInitTest.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/schema/SystemSchemaTest.java](sql/src/test/java/org/apache/druid/sql/calcite/schema/SystemSchemaTest.java)
- [web-console/package-lock.json](web-console/package-lock.json)
- [web-console/package.json](web-console/package.json)
- [web-console/pom.xml](web-console/pom.xml)
- [web-console/src/components/array-input/array-input.tsx](web-console/src/components/array-input/array-input.tsx)
- [web-console/src/components/auto-form/__snapshots__/auto-form.spec.tsx.snap](web-console/src/components/auto-form/__snapshots__/auto-form.spec.tsx.snap)
- [web-console/src/components/auto-form/auto-form.spec.tsx](web-console/src/components/auto-form/auto-form.spec.tsx)
- [web-console/src/components/auto-form/auto-form.tsx](web-console/src/components/auto-form/auto-form.tsx)
- [web-console/src/components/fancy-numeric-input/fancy-numeric-input.tsx](web-console/src/components/fancy-numeric-input/fancy-numeric-input.tsx)
- [web-console/src/components/header-bar/__snapshots__/header-bar.spec.tsx.snap](web-console/src/components/header-bar/__snapshots__/header-bar.spec.tsx.snap)
- [web-console/src/components/header-bar/header-bar.tsx](web-console/src/components/header-bar/header-bar.tsx)
- [web-console/src/components/table-filterable-cell/table-filterable-cell.tsx](web-console/src/components/table-filterable-cell/table-filterable-cell.tsx)
- [web-console/src/console-application.tsx](web-console/src/console-application.tsx)
- [web-console/src/dialogs/about-dialog/__snapshots__/about-dialog.spec.tsx.snap](web-console/src/dialogs/about-dialog/__snapshots__/about-dialog.spec.tsx.snap)
- [web-console/src/dialogs/about-dialog/about-dialog.tsx](web-console/src/dialogs/about-dialog/about-dialog.tsx)
- [web-console/src/dialogs/doctor-dialog/doctor-checks.tsx](web-console/src/dialogs/doctor-dialog/doctor-checks.tsx)
- [web-console/src/dialogs/kill-datasource-dialog/kill-datasource-dialog.tsx](web-console/src/dialogs/kill-datasource-dialog/kill-datasource-dialog.tsx)
- [web-console/src/dialogs/numeric-input-dialog/numeric-input-dialog.tsx](web-console/src/dialogs/numeric-input-dialog/numeric-input-dialog.tsx)
- [web-console/src/druid-models/dimension-spec/dimension-spec.ts](web-console/src/druid-models/dimension-spec/dimension-spec.ts)
- [web-console/src/druid-models/external-config/external-config.ts](web-console/src/druid-models/external-config/external-config.ts)
- [web-console/src/druid-models/flatten-spec/flatten-spec.spec.ts](web-console/src/druid-models/flatten-spec/flatten-spec.spec.ts)
- [web-console/src/druid-models/flatten-spec/flatten-spec.tsx](web-console/src/druid-models/flatten-spec/flatten-spec.tsx)
- [web-console/src/druid-models/ingestion-spec/ingestion-spec.spec.ts](web-console/src/druid-models/ingestion-spec/ingestion-spec.spec.ts)
- [web-console/src/druid-models/ingestion-spec/ingestion-spec.tsx](web-console/src/druid-models/ingestion-spec/ingestion-spec.tsx)
- [web-console/src/druid-models/input-source/input-source.tsx](web-console/src/druid-models/input-source/input-source.tsx)
- [web-console/src/druid-models/query-context/query-context.tsx](web-console/src/druid-models/query-context/query-context.tsx)
- [web-console/src/druid-models/time/time.ts](web-console/src/druid-models/time/time.ts)
- [web-console/src/druid-models/timestamp-spec/timestamp-spec.tsx](web-console/src/druid-models/timestamp-spec/timestamp-spec.tsx)
- [web-console/src/druid-models/workbench-query/workbench-query.spec.ts](web-console/src/druid-models/workbench-query/workbench-query.spec.ts)
- [web-console/src/druid-models/workbench-query/workbench-query.ts](web-console/src/druid-models/workbench-query/workbench-query.ts)
- [web-console/src/helpers/__snapshots__/spec-conversion.spec.ts.snap](web-console/src/helpers/__snapshots__/spec-conversion.spec.ts.snap)
- [web-console/src/helpers/spec-conversion.spec.ts](web-console/src/helpers/spec-conversion.spec.ts)
- [web-console/src/helpers/spec-conversion.ts](web-console/src/helpers/spec-conversion.ts)
- [web-console/src/react-table/react-table-extra.scss](web-console/src/react-table/react-table-extra.scss)
- [web-console/src/react-table/react-table-inputs.tsx](web-console/src/react-table/react-table-inputs.tsx)
- [web-console/src/react-table/react-table-pagination/react-table-pagination.tsx](web-console/src/react-table/react-table-pagination/react-table-pagination.tsx)
- [web-console/src/utils/general.spec.ts](web-console/src/utils/general.spec.ts)
- [web-console/src/utils/general.tsx](web-console/src/utils/general.tsx)
- [web-console/src/utils/local-storage-keys.tsx](web-console/src/utils/local-storage-keys.tsx)
- [web-console/src/utils/sampler.ts](web-console/src/utils/sampler.ts)
- [web-console/src/utils/types.ts](web-console/src/utils/types.ts)
- [web-console/src/utils/utils.spec.ts](web-console/src/utils/utils.spec.ts)
- [web-console/src/views/datasources-view/datasources-view.tsx](web-console/src/views/datasources-view/datasources-view.tsx)
- [web-console/src/views/load-data-view/__snapshots__/load-data-view.spec.tsx.snap](web-console/src/views/load-data-view/__snapshots__/load-data-view.spec.tsx.snap)
- [web-console/src/views/load-data-view/load-data-view.scss](web-console/src/views/load-data-view/load-data-view.scss)
- [web-console/src/views/load-data-view/load-data-view.tsx](web-console/src/views/load-data-view/load-data-view.tsx)
- [web-console/src/views/lookups-view/__snapshots__/lookups-view.spec.tsx.snap](web-console/src/views/lookups-view/__snapshots__/lookups-view.spec.tsx.snap)
- [web-console/src/views/lookups-view/lookups-view.tsx](web-console/src/views/lookups-view/lookups-view.tsx)
- [web-console/src/views/segments-view/__snapshots__/segments-view.spec.tsx.snap](web-console/src/views/segments-view/__snapshots__/segments-view.spec.tsx.snap)
- [web-console/src/views/segments-view/segments-view.tsx](web-console/src/views/segments-view/segments-view.tsx)
- [web-console/src/views/services-view/__snapshots__/services-view.spec.tsx.snap](web-console/src/views/services-view/__snapshots__/services-view.spec.tsx.snap)
- [web-console/src/views/services-view/services-view.scss](web-console/src/views/services-view/services-view.scss)
- [web-console/src/views/services-view/services-view.tsx](web-console/src/views/services-view/services-view.tsx)
- [web-console/src/views/sql-data-loader-view/schema-step/schema-step.tsx](web-console/src/views/sql-data-loader-view/schema-step/schema-step.tsx)
- [web-console/src/views/sql-data-loader-view/sql-data-loader-view.tsx](web-console/src/views/sql-data-loader-view/sql-data-loader-view.tsx)
- [web-console/src/views/supervisors-view/__snapshots__/supervisors-view.spec.tsx.snap](web-console/src/views/supervisors-view/__snapshots__/supervisors-view.spec.tsx.snap)
- [web-console/src/views/supervisors-view/supervisors-view.tsx](web-console/src/views/supervisors-view/supervisors-view.tsx)
- [web-console/src/views/tasks-view/__snapshots__/tasks-view.spec.tsx.snap](web-console/src/views/tasks-view/__snapshots__/tasks-view.spec.tsx.snap)
- [web-console/src/views/tasks-view/tasks-view.tsx](web-console/src/views/tasks-view/tasks-view.tsx)
- [web-console/src/views/workbench-view/connect-external-data-dialog/connect-external-data-dialog.tsx](web-console/src/views/workbench-view/connect-external-data-dialog/connect-external-data-dialog.tsx)
- [web-console/src/views/workbench-view/input-format-step/input-format-step.tsx](web-console/src/views/workbench-view/input-format-step/input-format-step.tsx)
- [web-console/src/views/workbench-view/input-source-step/input-source-info.tsx](web-console/src/views/workbench-view/input-source-step/input-source-info.tsx)
- [web-console/src/views/workbench-view/max-tasks-button/__snapshots__/max-tasks-button.spec.tsx.snap](web-console/src/views/workbench-view/max-tasks-button/__snapshots__/max-tasks-button.spec.tsx.snap)
- [web-console/src/views/workbench-view/max-tasks-button/max-tasks-button.tsx](web-console/src/views/workbench-view/max-tasks-button/max-tasks-button.tsx)
- [web-console/src/views/workbench-view/query-tab/query-tab.tsx](web-console/src/views/workbench-view/query-tab/query-tab.tsx)
- [web-console/src/views/workbench-view/run-panel/__snapshots__/run-panel.spec.tsx.snap](web-console/src/views/workbench-view/run-panel/__snapshots__/run-panel.spec.tsx.snap)
- [web-console/src/views/workbench-view/run-panel/run-panel.spec.tsx](web-console/src/views/workbench-view/run-panel/run-panel.spec.tsx)
- [web-console/src/views/workbench-view/run-panel/run-panel.tsx](web-console/src/views/workbench-view/run-panel/run-panel.tsx)
- [web-console/src/views/workbench-view/workbench-view.tsx](web-console/src/views/workbench-view/workbench-view.tsx)
- [web-console/unified-console.html](web-console/unified-console.html)

</details>



The Web Console is Apache Druid's primary user interface, providing a React-based browser GUI for data ingestion, SQL querying, and cluster management. It communicates with Druid services (Coordinator, Overlord, Broker) via REST APIs to expose operational state and provide interactive tools for data exploration.

## Architecture Overview

The Web Console is a single-page application (SPA) built using **React**, **BlueprintJS** for UI components, and **TypeScript** [web-console/package.json:54-97](). It is typically served by the Druid Router or Coordinator/Overlord services [web-console/src/console-application.tsx:100-111]().

### UI to Code Mapping
The following diagram bridges the high-level UI views to their primary implementation components and underlying Druid models.

```mermaid
graph TB
    subgraph "Browser (React SPA)"
        App["ConsoleApplication"]
        
        subgraph "Functional Views"
            LDV["LoadDataView"]
            WBV["WorkbenchView"]
            SV["ServicesView"]
            SegV["SegmentsView"]
        end
    end

    subgraph "Core Models & Components"
        ISpec["IngestionSpec"]
        AF["AutoForm"]
        QM["QueryManager"]
        SS["SystemSchema (SQL)"]
    end

    App --> LDV
    App --> WBV
    App --> SV
    
    LDV --> AF
    LDV --> ISpec
    
    SV --> QM
    SegV --> QM
    
    QM -- "REST /druid/v2/sql" --> SS
```
Sources: [web-console/src/console-application.tsx:38-50](), [web-console/src/views/load-data-view/load-data-view.tsx:48-75](), [web-console/src/druid-models/ingestion-spec/ingestion-spec.tsx:78-94]()

## Core UI Components

### AutoForm
The `AutoForm` component is a central architectural piece that dynamically generates complex configuration UIs from a `Field` definition array [web-console/src/druid-models/ingestion-spec/ingestion-spec.tsx:24-25](). It handles various input types including strings, numbers, booleans, and nested JSON objects, ensuring that the resulting configuration matches Druid's expected JSON structure.

### Sampler System
The `sampler.ts` utility facilitates live data previews. It sends partial ingestion specs to the Druid `Sampler` API to fetch and parse small data batches, allowing the UI to show the user how their configuration (like `flattenSpec` or `transformSpec`) affects the raw data in real-time [web-console/src/views/load-data-view/load-data-view.tsx:178-189]().

## Functional Views

### Data Loading Wizard
The `LoadDataView` manages the multi-step ingestion process [web-console/src/views/load-data-view/load-data-view.tsx:192-220](). It guides users through selecting an `InputSource` (e.g., S3, Kafka), defining an `InputFormat` (e.g., JSON, CSV), and configuring a `DataSchema` (dimensions, metrics, and timestamps) [web-console/src/druid-models/ingestion-spec/ingestion-spec.tsx:90-94]().

For details, see [Data Loading Wizard](#5.1).

| Ingestion Category | IngestionComboType | Implementation File |
| :--- | :--- | :--- |
| **Streaming** | `kafka`, `kinesis` | [web-console/src/druid-models/ingestion-spec/ingestion-spec.tsx:142-145]() |
| **Batch (Classic)** | `index_parallel:local`, `index_parallel:s3` | [web-console/src/druid-models/ingestion-spec/ingestion-spec.tsx:147-158]() |
| **Reindex** | `index_parallel:druid` | [web-console/src/druid-models/ingestion-spec/ingestion-spec.tsx:153-153]() |

### Operational Views
The console provides specialized views for monitoring cluster health by querying the Druid **System Schema** [sql/src/main/java/org/apache/druid/sql/calcite/schema/SystemSchema.java:104-111](). Components like `ServicesView` and `SegmentsView` use a `QueryManager` to execute SQL against tables like `sys.servers` and `sys.segments` [web-console/src/views/services-view/services-view.tsx:69-71](), [web-console/src/views/segments-view/segments-view.tsx:74-76]().

For details, see [Operational Views](#5.2).

### Query Workbench and Explore
The **Workbench** is the primary environment for SQL authoring. It supports:
* **SQL Querying**: Direct execution of queries against the Broker.
* **MSQ (Multi-Stage Query)**: Visualizing ingestion tasks that use the MSQ engine, including stage-by-stage progress.
* **Explore View**: A drag-and-drop interface for interactive data visualization without writing SQL.

For details, see [Query Workbench and Explore View](#5.3).

## Development and Project Structure

The Web Console is a sub-project within the Druid repository located at `/web-console`. It uses `npm` for dependency management and `webpack` for bundling [web-console/package.json:12-38]().

### Key Directories
* **`src/druid-models`**: TypeScript interfaces and logic for Druid-specific objects like `IngestionSpec` [web-console/src/druid-models/ingestion-spec/ingestion-spec.tsx:78-88]().
* **`src/views`**: Main page-level components such as `LoadDataView`, `WorkbenchView`, and `ServicesView` [web-console/src/console-application.tsx:38-50]().
* **`src/utils`**: Helper functions for API communication (via `Api` singleton) and data manipulation [web-console/src/utils/general.tsx:1-100]().

### Capabilities Detection
On startup, the console performs capability detection to determine which features (SQL, MSQ, specific extensions) are available in the cluster [web-console/src/console-application.tsx:127-143](). This prevents the UI from showing options that the backend does not support.

Sources: [web-console/package.json:1-166](), [web-console/src/console-application.tsx:127-143](), [web-console/src/views/services-view/services-view.tsx:82-124](), [sql/src/main/java/org/apache/druid/sql/calcite/schema/SystemSchema.java:104-111]()

---

