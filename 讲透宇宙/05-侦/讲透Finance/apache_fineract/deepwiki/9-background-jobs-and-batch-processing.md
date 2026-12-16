<!-- source: DeepWiki mcp.deepwiki.com · repo apache/fineract · page 9 Background Jobs and Batch Processing · fetched 2026-11-12 -->

# Background Jobs and Batch Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fineract-core/src/main/java/org/apache/fineract/infrastructure/core/condition/FineractPartitionJobConfigValidationCondition.java](fineract-core/src/main/java/org/apache/fineract/infrastructure/core/condition/FineractPartitionJobConfigValidationCondition.java)
- [fineract-core/src/main/java/org/apache/fineract/infrastructure/jobs/TenantAwareEqualsHashCodeAdvice.java](fineract-core/src/main/java/org/apache/fineract/infrastructure/jobs/TenantAwareEqualsHashCodeAdvice.java)
- [fineract-core/src/main/java/org/springframework/batch/core/scope/context/JobSynchronizationManager.java](fineract-core/src/main/java/org/springframework/batch/core/scope/context/JobSynchronizationManager.java)
- [fineract-core/src/main/java/org/springframework/batch/core/scope/context/StepSynchronizationManager.java](fineract-core/src/main/java/org/springframework/batch/core/scope/context/StepSynchronizationManager.java)
- [fineract-provider/src/main/java/org/apache/fineract/cob/loan/AbstractLoanItemReader.java](fineract-provider/src/main/java/org/apache/fineract/cob/loan/AbstractLoanItemReader.java)
- [fineract-provider/src/main/java/org/apache/fineract/cob/loan/ApplyLoanLockTasklet.java](fineract-provider/src/main/java/org/apache/fineract/cob/loan/ApplyLoanLockTasklet.java)
- [fineract-provider/src/main/java/org/apache/fineract/cob/loan/InlineCOBLoanItemReader.java](fineract-provider/src/main/java/org/apache/fineract/cob/loan/InlineCOBLoanItemReader.java)
- [fineract-provider/src/main/java/org/apache/fineract/cob/loan/InlineLoanCOBBuildExecutionContextTasklet.java](fineract-provider/src/main/java/org/apache/fineract/cob/loan/InlineLoanCOBBuildExecutionContextTasklet.java)
- [fineract-provider/src/main/java/org/apache/fineract/cob/loan/LoanCOBConstant.java](fineract-provider/src/main/java/org/apache/fineract/cob/loan/LoanCOBConstant.java)
- [fineract-provider/src/main/java/org/apache/fineract/cob/loan/LoanCOBManagerConfiguration.java](fineract-provider/src/main/java/org/apache/fineract/cob/loan/LoanCOBManagerConfiguration.java)
- [fineract-provider/src/main/java/org/apache/fineract/cob/loan/LoanCOBPartitioner.java](fineract-provider/src/main/java/org/apache/fineract/cob/loan/LoanCOBPartitioner.java)
- [fineract-provider/src/main/java/org/apache/fineract/cob/loan/LoanCOBWorkerConfiguration.java](fineract-provider/src/main/java/org/apache/fineract/cob/loan/LoanCOBWorkerConfiguration.java)
- [fineract-provider/src/main/java/org/apache/fineract/cob/loan/LoanInlineCOBConfig.java](fineract-provider/src/main/java/org/apache/fineract/cob/loan/LoanInlineCOBConfig.java)
- [fineract-provider/src/main/java/org/apache/fineract/cob/loan/LoanItemReader.java](fineract-provider/src/main/java/org/apache/fineract/cob/loan/LoanItemReader.java)
- [fineract-provider/src/main/java/org/apache/fineract/cob/loan/LoanLockingServiceImpl.java](fineract-provider/src/main/java/org/apache/fineract/cob/loan/LoanLockingServiceImpl.java)
- [fineract-provider/src/main/java/org/apache/fineract/cob/service/AsyncLoanCOBExecutorServiceImpl.java](fineract-provider/src/main/java/org/apache/fineract/cob/service/AsyncLoanCOBExecutorServiceImpl.java)
- [fineract-provider/src/main/java/org/apache/fineract/cob/service/LoanCOBCatchUpServiceImpl.java](fineract-provider/src/main/java/org/apache/fineract/cob/service/LoanCOBCatchUpServiceImpl.java)
- [fineract-provider/src/main/java/org/apache/fineract/infrastructure/configuration/async/CustomAsyncExceptionHandler.java](fineract-provider/src/main/java/org/apache/fineract/infrastructure/configuration/async/CustomAsyncExceptionHandler.java)
- [fineract-provider/src/main/java/org/apache/fineract/infrastructure/jobs/domain/JobExecutionRepository.java](fineract-provider/src/main/java/org/apache/fineract/infrastructure/jobs/domain/JobExecutionRepository.java)
- [fineract-provider/src/main/java/org/apache/fineract/infrastructure/jobs/service/JobRegisterServiceImpl.java](fineract-provider/src/main/java/org/apache/fineract/infrastructure/jobs/service/JobRegisterServiceImpl.java)
- [fineract-provider/src/main/java/org/apache/fineract/infrastructure/jobs/service/JobStarter.java](fineract-provider/src/main/java/org/apache/fineract/infrastructure/jobs/service/JobStarter.java)
- [fineract-provider/src/main/java/org/apache/fineract/infrastructure/jobs/service/jobparameterprovider/LoanCOBJobParameterProvider.java](fineract-provider/src/main/java/org/apache/fineract/infrastructure/jobs/service/jobparameterprovider/LoanCOBJobParameterProvider.java)
- [fineract-provider/src/test/java/org/apache/fineract/cob/loan/ApplyLoanLockTaskletStepDefinitions.java](fineract-provider/src/test/java/org/apache/fineract/cob/loan/ApplyLoanLockTaskletStepDefinitions.java)
- [fineract-provider/src/test/java/org/apache/fineract/cob/loan/LoanItemReaderStepDefinitions.java](fineract-provider/src/test/java/org/apache/fineract/cob/loan/LoanItemReaderStepDefinitions.java)
- [fineract-provider/src/test/java/org/apache/fineract/cob/loan/LoanItemReaderTest.java](fineract-provider/src/test/java/org/apache/fineract/cob/loan/LoanItemReaderTest.java)
- [fineract-provider/src/test/java/org/apache/fineract/infrastructure/jobs/service/JobStarterTest.java](fineract-provider/src/test/java/org/apache/fineract/infrastructure/jobs/service/JobStarterTest.java)

</details>



## Purpose and Scope

This document covers Apache Fineract's Spring Batch-based job scheduling framework, which handles automated business operations such as Close of Business (COB) processing, interest posting, accrual calculations, and other recurring financial operations. The system uses Spring Batch for batch processing with support for partitioning, distributed execution, and retry mechanisms.

For detailed technical implementation of the COB framework, see [Close of Business (COB) Processing](#9.1). For information on job registration and the scheduler infrastructure, see [Job Scheduler and Batch Infrastructure](#9.2).

## Spring Batch Architecture

Apache Fineract leverages Spring Batch as its primary engine for heavy-duty data processing. Jobs are defined as Spring Batch jobs consisting of one or more steps, which can be simple `Tasklets` or chunk-oriented processing (Reader-Processor-Writer).

### Spring Batch Job Architecture

```mermaid
graph TD
    subgraph "Job Execution Framework"
        SpringBatch["Spring Batch Framework"]
        JobLauncher["JobLauncher"]
        JobRepository["JobRepository"]
        JobRegistry["JobRegistry"]
    end
    
    subgraph "Job Configuration (Code Entities)"
        JobConfig["LoanCOBManagerConfiguration"]
        WorkerConfig["LoanCOBWorkerConfiguration"]
        Partitioner["LoanCOBPartitioner"]
        Reader["LoanItemReader"]
    end
    
    subgraph "Execution Components"
        JobStarter["JobStarter.run()"]
        JobRegister["JobRegisterServiceImpl"]
        AsyncExec["AsyncLoanCOBExecutorServiceImpl"]
    end
    
    subgraph "Data Persistence"
        BJI["BATCH_JOB_INSTANCE"]
        BJE["BATCH_JOB_EXECUTION"]
        BSE["BATCH_STEP_EXECUTION"]
    end
    
    JobRegister --> JobStarter
    JobStarter --> JobLauncher
    JobLauncher --> JobConfig
    JobConfig --> Partitioner
    Partitioner -.-> WorkerConfig
    WorkerConfig --> Reader
    
    JobLauncher --> JobRepository
    JobRepository --> BJI
    JobRepository --> BJE
    JobRepository --> BSE
    
    AsyncExec --> JobStarter
```

**Spring Batch Configuration**

Spring Batch is configured for manual orchestration. Jobs are triggered via the `JobStarter`, which initializes the `FineractContext` (tenant, user, business dates) before launching the job.

Sources: [fineract-provider/src/main/java/org/apache/fineract/infrastructure/jobs/service/JobStarter.java:64-116](), [fineract-provider/src/main/java/org/apache/fineract/cob/loan/LoanCOBManagerConfiguration.java:53-143]()

## Job Configuration and Partitioning

Fineract supports partitioned jobs to enable horizontal scaling. The `LoanCOBManagerConfiguration` defines a manager step that uses a `LoanCOBPartitioner` to split loan processing into multiple parallel partitions [fineract-provider/src/main/java/org/apache/fineract/cob/loan/LoanCOBManagerConfiguration.java:85-96]().

### Partitioned Execution Flow

```mermaid
graph TD
    subgraph "Manager Node (LoanCOBManagerConfiguration)"
        M_Job["loanCOBJob"]
        M_Step["loanCOBStep"]
        Partitioner["LoanCOBPartitioner"]
    end

    subgraph "Worker Nodes (LoanCOBWorkerConfiguration)"
        W_Step["loanCOBWorkerStep"]
        W_Reader["LoanItemReader"]
        W_Processor["cobWorkerItemProcessor"]
        W_Writer["cobWorkerItemWriter"]
        W_Executor["ThreadPoolTaskExecutor"]
    end

    M_Job --> M_Step
    M_Step --> Partitioner
    Partitioner -- "Partitions Work" --> W_Step
    W_Step --> W_Reader
    W_Step --> W_Processor
    W_Step --> W_Writer
    W_Step -.-> W_Executor
```

**Key Partitioning Components:**
- **LoanCOBPartitioner**: Calculates the range of loan IDs and business steps for each partition [fineract-provider/src/main/java/org/apache/fineract/cob/loan/LoanCOBPartitioner.java:51-56]().
- **LoanCOBWorkerConfiguration**: Configures the worker step, including a `ThreadPoolTaskExecutor` for local parallel processing [fineract-provider/src/main/java/org/apache/fineract/cob/loan/LoanCOBWorkerConfiguration.java:117-130]().
- **LoanItemReader**: Filters remaining data for the partition and handles locking via `BeforeStepLockingItemReaderHelper` [fineract-provider/src/main/java/org/apache/fineract/cob/loan/LoanItemReader.java:39-43]().

Sources: [fineract-provider/src/main/java/org/apache/fineract/cob/loan/LoanCOBManagerConfiguration.java:85-96](), [fineract-provider/src/main/java/org/apache/fineract/cob/loan/LoanCOBWorkerConfiguration.java:93-130](), [fineract-provider/src/main/java/org/apache/fineract/cob/loan/LoanItemReader.java:30-44]()

## Registered Jobs and Scheduling

Jobs are managed by the `JobRegisterServiceImpl`, which uses Quartz to schedule and trigger Spring Batch jobs [fineract-provider/src/main/java/org/apache/fineract/infrastructure/jobs/service/JobRegisterServiceImpl.java:66-68]().

### Core Job Categories

| Category | Key Jobs | Purpose |
|----------|----------|---------|
| **COB** | `LOAN_COB` | Processes end-of-day operations for loans (interest recalculation, delinquency, etc.) [fineract-provider/src/main/java/org/apache/fineract/cob/loan/LoanCOBConstant.java:25]() |
| **Savings** | `Post Interest For Savings` | Calculates and posts interest to savings accounts |
| **Infrastructure** | `StuckJobListener` | Identifies and handles jobs that have stalled in a 'STARTED' state |

### Handling Stuck Jobs
The system includes a `JobExecutionRepository` to identify "stuck" jobs—those remaining in `STARTED` status without completion [fineract-provider/src/main/java/org/apache/fineract/infrastructure/jobs/domain/JobExecutionRepository.java:45-66](). It allows updating these statuses to `FAILED` to allow for retries or manual intervention [fineract-provider/src/main/java/org/apache/fineract/infrastructure/jobs/domain/JobExecutionRepository.java:137-146]().

Sources: [fineract-provider/src/main/java/org/apache/fineract/infrastructure/jobs/service/JobRegisterServiceImpl.java:101-135](), [fineract-provider/src/main/java/org/apache/fineract/infrastructure/jobs/domain/JobExecutionRepository.java:45-146]()

## Close of Business (COB) and Catch-Up

COB processing is a critical background operation that ensures all financial accounts are updated to the current business date.

- **Catch-Up Processing**: If the system business date is ahead of the last processed COB date, the `LoanCOBCatchUpService` triggers asynchronous execution to bring accounts up to date [fineract-provider/src/main/java/org/apache/fineract/cob/service/LoanCOBCatchUpServiceImpl.java:30-41]().
- **Async Execution**: The `AsyncLoanCOBExecutorServiceImpl` handles the background execution of catch-up tasks using a dedicated task executor [fineract-provider/src/main/java/org/apache/fineract/cob/service/AsyncLoanCOBExecutorServiceImpl.java:36-58]().
- **Loan Locking**: To prevent concurrent modifications during COB, the `ApplyLoanLockTasklet` applies a lock on loan accounts being processed [fineract-provider/src/main/java/org/apache/fineract/cob/loan/ApplyLoanLockTasklet.java:31-47]().

For details, see [Close of Business (COB) Processing](#9.1).

Sources: [fineract-provider/src/main/java/org/apache/fineract/cob/service/LoanCOBCatchUpServiceImpl.java:30-41](), [fineract-provider/src/main/java/org/apache/fineract/cob/service/AsyncLoanCOBExecutorServiceImpl.java:36-58](), [fineract-provider/src/main/java/org/apache/fineract/cob/loan/ApplyLoanLockTasklet.java:31-47]()

## Job Scheduler and Infrastructure

The scheduler infrastructure provides the REST API and service layer for managing job metadata, cron expressions, and execution history.

- **Job Registration**: `JobRegisterService` handles the lifecycle of Quartz triggers and job details [fineract-provider/src/main/java/org/apache/fineract/infrastructure/jobs/service/JobRegisterServiceImpl.java:137-153]().
- **Parameter Resolution**: Custom parameters for jobs (like business dates for COB) are resolved via `ResolveLoanCOBCustomJobParametersTasklet` [fineract-provider/src/main/java/org/apache/fineract/cob/loan/LoanCOBManagerConfiguration.java:111-113]().

For details, see [Job Scheduler and Batch Infrastructure](#9.2).

Sources: [fineract-provider/src/main/java/org/apache/fineract/infrastructure/jobs/service/JobRegisterServiceImpl.java:137-153](), [fineract-provider/src/main/java/org/apache/fineract/cob/loan/LoanCOBManagerConfiguration.java:111-113]()

---

