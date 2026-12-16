<!-- source: DeepWiki mcp.deepwiki.com · repo DataTalksClub/mlops-zoomcamp · page 7 Module 6: Best Practices · fetched 2026-11-19 -->

# Module 6: Best Practices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [06-best-practices/README.md](06-best-practices/README.md)
- [06-best-practices/code/README.md](06-best-practices/code/README.md)
- [06-best-practices/code/infrastructure/main.tf](06-best-practices/code/infrastructure/main.tf)
- [06-best-practices/code/infrastructure/modules/ecr/main.tf](06-best-practices/code/infrastructure/modules/ecr/main.tf)
- [06-best-practices/code/infrastructure/modules/lambda/iam.tf](06-best-practices/code/infrastructure/modules/lambda/iam.tf)
- [06-best-practices/code/infrastructure/modules/s3/main.tf](06-best-practices/code/infrastructure/modules/s3/main.tf)
- [06-best-practices/code/infrastructure/vars/stg.tfvars](06-best-practices/code/infrastructure/vars/stg.tfvars)
- [06-best-practices/code/scripts/deploy_manual.sh](06-best-practices/code/scripts/deploy_manual.sh)
- [06-best-practices/code/scripts/test_cloud_e2e.sh](06-best-practices/code/scripts/test_cloud_e2e.sh)

</details>



This module covers essential best practices for MLOps systems, focusing on code quality, testing strategies, infrastructure management, and continuous integration/deployment. These practices help ensure that ML systems are reliable, reproducible, and maintainable in production environments.

For information about specific tools like Evidently and Grafana used in monitoring ML systems, see [Module 5: Monitoring](#6).

## Overview

Module 6 is divided into two main parts:

1. **Part A: Testing and Code Quality**
   - Testing Python code with pytest
   - Integration tests with docker-compose
   - Testing cloud services with LocalStack
   - Code quality: linting and formatting
   - Git pre-commit hooks
   - Makefiles for workflow automation

2. **Part B: Infrastructure and Automation**
   - Infrastructure-as-Code with Terraform
   - CI/CD with GitHub Actions

## Part A: Testing and Code Quality

### Testing Strategies for ML Systems

#### ML Testing Pyramid

```mermaid
graph TD
    UnitTests["Unit Tests"] -->|"Most Numerous"| IntegrationTests["Integration Tests"]
    IntegrationTests -->|"Fewer"| E2ETests["End-to-End Tests"]
    
    TestComponents["Test Individual Components\npytest"] --> UnitTests
    FastExecution["Fast Execution"] --> UnitTests
    
    TestInteractions["Test Component Interactions\ndocker-compose"] --> IntegrationTests
    TestDependencies["Test with Dependencies\nLocalStack"] --> IntegrationTests
    
    TestWorkflows["Test Complete Workflows\nE2E Scripts"] --> E2ETests
    ProdLikeEnv["Production-like Environment"] --> E2ETests
```

Sources: [06-best-practices/README.md:7-26]()

### Testing Python Code with pytest

The course uses pytest for writing and running tests for Python code in ML systems. This includes:

- Unit tests for individual functions and classes
- Parameterized tests for checking multiple input scenarios
- Fixtures for setting up test environments
- Mocking for isolating components during testing

Testing ML systems requires special considerations:
- Testing data preprocessing pipelines
- Validating model input/output formats
- Ensuring model performance consistency
- Testing prediction endpoints

Sources: [06-best-practices/README.md:7-11]()

### Integration Tests with docker-compose

Integration tests verify that different components of the ML system work correctly together. Docker Compose is used to:

- Create isolated testing environments
- Start multiple interconnected services
- Test data flows between components
- Validate end-to-end functionality

Sources: [06-best-practices/README.md:14-18]()

### Testing Cloud Services with LocalStack

Cloud services like AWS are essential in many ML systems. LocalStack provides a local emulation of AWS services for testing without cloud costs:

- Test S3 bucket operations for model storage
- Validate Kinesis stream processing
- Test Lambda function execution locally
- Ensure correct IAM permissions and roles

This approach allows for faster feedback cycles during development and testing.

Sources: [06-best-practices/README.md:21-25]()

### Code Quality: Linting and Formatting

Maintaining consistent code quality is crucial for ML projects, especially for long-term maintainability. The tools used include:

| Tool   | Purpose                                 | Command Example    |
|--------|----------------------------------------|-------------------|
| isort  | Sort Python imports                     | `isort .`         |
| black  | Format Python code consistently         | `black .`         |
| pylint | Check code against style conventions    | `pylint --recursive=y .` |

These tools can be run manually or automated as part of the development workflow.

Sources: [06-best-practices/README.md:28-32](), [06-best-practices/code/README.md:70-75]()

### Git Pre-commit Hooks

Pre-commit hooks automate code quality checks before each commit, ensuring that code standards are maintained:

- Run automatically before code is committed
- Prevent committing code that doesn't meet quality standards
- Apply consistent formatting
- Check for common issues

Sources: [06-best-practices/README.md:35-39]()

### Makefiles and Make

Makefiles simplify and standardize common development tasks:

```
# Example Makefile commands
make setup         # Set up the development environment
make quality_checks # Run isort, black, and pylint
make test          # Run pytest
```

Using make provides consistent commands across team members and CI/CD systems. The Makefile encapsulates the exact commands needed, making it easier to maintain standardized workflows.

Sources: [06-best-practices/README.md:42-46](), [06-best-practices/code/README.md:67-81](), [06-best-practices/code/README.md:86-90]()

## Part B: Infrastructure and Automation

### Infrastructure as Code with Terraform

#### AWS Stream Pipeline Architecture

```mermaid
graph LR
    InputStream["stg_ride_events\nKinesis Stream"] --> LambdaFunction["stg_prediction_lambda\nLambda Function"]
    LambdaFunction --> OutputStream["stg_ride_predictions\nKinesis Stream"]
    ModelBucket["stg-mlflow-models-code-owners\nS3 Bucket"] --> LambdaFunction
    ECRRepo["stg_stream_model_duration\nECR Repository"] --> LambdaFunction
```

Sources: [06-best-practices/README.md:69](), [06-best-practices/code/infrastructure/main.tf:23-64]()

#### Terraform Configuration Structure

Terraform is used to define and provision the AWS infrastructure required for the ML streaming pipeline. The configuration is organized into modules:

```mermaid
graph TD
    MainTF["main.tf\nRoot Configuration"] --> KinesisModule["modules/kinesis\nStream Configuration"]
    MainTF --> LambdaModule["modules/lambda\nLambda Configuration"]
    MainTF --> S3Module["modules/s3\nModel Storage"]
    MainTF --> ECRModule["modules/ecr\nDocker Image Repository"]
    
    LambdaModule --> IAMFile["modules/lambda/iam.tf\nIAM Permissions"]
    
    VarsFile["vars/stg.tfvars\nEnvironment Variables"] --> MainTF
```

The infrastructure includes:

1. **Kinesis Streams**: Two streams are created - one for incoming ride events (`stg_ride_events`) and one for prediction results (`stg_ride_predictions`).

2. **Lambda Function**: Executes the prediction model on incoming events. The Lambda function is containerized using Docker and stored in ECR.

3. **S3 Bucket**: Stores the ML model artifacts from MLflow.

4. **ECR Repository**: Hosts the Docker image used by the Lambda function.

#### Terraform State Management

Terraform state is stored in an S3 bucket for team collaboration:

```
terraform {
  backend "s3" {
    bucket  = "tf-state-mlops-zoomcamp"
    key     = "mlops-zoomcamp-stg.tfstate"
    region  = "eu-west-1"
    encrypt = true
  }
}
```

This approach allows multiple team members to safely work with the same infrastructure.

#### Deployment Process

The manual deployment process involves:

1. Initializing Terraform: `terraform init`
2. Planning changes: `terraform plan -var-file=vars/stg.tfvars`
3. Applying changes: `terraform apply -var-file=vars/stg.tfvars`
4. Configuring the Lambda environment: `./scripts/deploy_manual.sh`
5. Testing the pipeline: `./scripts/test_cloud_e2e.sh`

Sources: [06-best-practices/README.md:66-106](), [06-best-practices/code/infrastructure/main.tf:1-81](), [06-best-practices/code/infrastructure/vars/stg.tfvars:1-8](), [06-best-practices/code/README.md:127-158]()

### CI/CD with GitHub Actions

#### CI/CD Pipeline Architecture

```mermaid
graph TD
    CodeChanges["Code Changes"] --> PullRequest["Pull Request to develop"]
    PullRequest --> CIWorkflow["ci-tests.yml\nWorkflow"]
    CIWorkflow --> UnitTests["Unit Tests\npytest tests/"]
    CIWorkflow --> IntegrationTests["Integration Tests\ndocker-compose"]
    CIWorkflow --> TerraformPlan["Terraform Plan\nterraform plan"]
    
    MergeToDevelop["Merge to develop"] --> CDWorkflow["cd-deploy.yml\nWorkflow"]
    CDWorkflow --> TerraformApply["Terraform Apply\nterraform apply"]
    CDWorkflow --> BuildPushImage["Build & Push Docker Image\ndocker build & push"]
    CDWorkflow --> UpdateLambda["Update Lambda Config\naws lambda update-function-configuration"]
    
    E2ETest["test_cloud_e2e.sh\nEnd-to-End Test"] --> VerifyPredictions["Verify Kinesis Output"]
```

Sources: [06-best-practices/README.md:112-115](), [06-best-practices/code/README.md:162-168]()

#### Continuous Integration

The CI workflow is triggered on pull requests to the `develop` branch and performs the following steps:

1. Set up the environment
2. Run unit tests with pytest
3. Run integration tests with docker-compose
4. Execute Terraform plan to validate infrastructure changes

This ensures that code changes are properly tested before being merged.

Sources: [06-best-practices/README.md:126-141](), [06-best-practices/code/README.md:164-165]()

#### Continuous Delivery

The CD workflow is triggered when code is merged to the `develop` branch:

1. Execute Terraform plan and apply to update infrastructure
2. Build the Docker image for the Lambda function
3. Push the Docker image to ECR
4. Update the Lambda function configuration with the new image and environment variables

The Lambda environment variables are updated using the AWS CLI:

```bash
variables="{PREDICTIONS_STREAM_NAME=${PREDICTIONS_STREAM_NAME}, MODEL_BUCKET=${MODEL_BUCKET_PROD}, RUN_ID=${RUN_ID}}"
aws lambda update-function-configuration --function-name ${LAMBDA_FUNCTION} --environment "Variables=${variables}"
```

Sources: [06-best-practices/README.md:142-150](), [06-best-practices/code/README.md:166-167](), [06-best-practices/code/scripts/deploy_manual.sh:22-25]()

#### End-to-End Testing

After deployment, the pipeline is tested end-to-end by:

1. Sending test events to the input Kinesis stream
2. Verifying that predictions appear in the output stream

The test script (`test_cloud_e2e.sh`) uses the AWS CLI to send a sample ride event to the input stream:

```bash
aws kinesis put-record \
  --stream-name ${KINESIS_STREAM_INPUT} \
  --partition-key 1 \
  --data '{"ride": {"PULocationID": 130, "DOLocationID": 205, "trip_distance": 3.66}, "ride_id": 156}'
```

Sources: [06-best-practices/code/scripts/test_cloud_e2e.sh:4-14](), [06-best-practices/code/README.md:147-150]()

## Summary

Module 6 provides comprehensive coverage of MLOps best practices focused on:

1. **Quality Assurance**:
   - Testing strategies for ML systems
   - Code quality tools and automation
   - Standardized development workflows

2. **Infrastructure Management**:
   - Infrastructure-as-Code with Terraform
   - AWS resource provisioning and configuration
   - Cloud resource management

3. **Automation**:
   - CI/CD workflows with GitHub Actions
   - Automated testing, building, and deployment
   - End-to-end testing of ML pipelines

These practices collectively ensure that ML systems are reliable, reproducible, and maintainable in production environments.

Sources: [06-best-practices/README.md:1-165]()

---

