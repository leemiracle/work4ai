<!-- source: DeepWiki mcp.deepwiki.com · repo redcanaryco/atomic-red-team · page 6 Cloud Platform Techniques · fetched 2026-11-19 -->

# Cloud Platform Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [atomics/T1078.004/T1078.004.yaml](atomics/T1078.004/T1078.004.yaml)
- [atomics/T1078.004/src/T1078.004-2/T1078.004-2.tf](atomics/T1078.004/src/T1078.004-2/T1078.004-2.tf)
- [atomics/T1078.004/src/T1078.004-2/terraform.tfvars](atomics/T1078.004/src/T1078.004-2/terraform.tfvars)
- [atomics/T1098/T1098.md](atomics/T1098/T1098.md)
- [atomics/T1098/T1098.yaml](atomics/T1098/T1098.yaml)
- [atomics/T1098/src/T1098-17/T1098-17.tf](atomics/T1098/src/T1098-17/T1098-17.tf)
- [atomics/T1098/src/T1098-17/terraform.tfvars](atomics/T1098/src/T1098-17/terraform.tfvars)
- [atomics/T1485/T1485.yaml](atomics/T1485/T1485.yaml)
- [atomics/T1485/src/T1485-4/T1485-4.tf](atomics/T1485/src/T1485-4/T1485-4.tf)
- [atomics/T1485/src/T1485-4/terraform.tfvars](atomics/T1485/src/T1485-4/terraform.tfvars)
- [atomics/T1552/T1552.md](atomics/T1552/T1552.md)
- [atomics/T1552/T1552.yaml](atomics/T1552/T1552.yaml)
- [atomics/T1562.008/T1562.008.yaml](atomics/T1562.008/T1562.008.yaml)
- [atomics/T1580/T1580.yaml](atomics/T1580/T1580.yaml)

</details>



## Purpose and Scope

This document details the Atomic Red Team tests for cloud platforms including AWS, Azure, GCP, and Office 365. These tests simulate attacker techniques that target cloud infrastructure and services. The focus is on techniques such as defense evasion, account manipulation, infrastructure discovery, and resource destruction in cloud environments.

For information about local system techniques, see [Windows-specific Techniques](#4) and [Linux and macOS Techniques](#5). For information about contributing new cloud tests, see [Development and Contributions](#7).

Sources: [atomics/T1562.008/T1562.008.yaml]()</file>, [atomics/T1098/T1098.yaml]()</file>, [atomics/T1580/T1580.yaml]()</file>, [atomics/T1078.004/T1078.004.yaml]()</file>

## Cloud Platform Coverage

Atomic Red Team provides tests for multiple cloud platforms, with each platform having tests for various MITRE ATT&CK techniques. The current distribution of cloud tests covers major cloud service providers and common attack techniques.

Cloud Platform Test Distribution Diagram:
```mermaid
flowchart TD
    subgraph "Cloud Platform Tests"
        CloudTests["Cloud Platform Tests"]
    end

    subgraph "Major Cloud Providers"
        AWS["AWS"]
        Azure["Azure/Azure AD"]
        GCP["Google Cloud Platform"]
        O365["Office 365"]
    end

    subgraph "Technique Categories"
        DefenseEvasion["Defense Evasion"]
        CredentialAccess["Credential Access"]
        AccountManipulation["Account Manipulation"]
        Discovery["Infrastructure Discovery"]
        DataDestruction["Data Destruction"]
    end

    CloudTests --> AWS
    CloudTests --> Azure
    CloudTests --> GCP
    CloudTests --> O365

    AWS --> DefenseEvasion
    AWS --> CredentialAccess
    AWS --> AccountManipulation
    AWS --> Discovery

    Azure --> DefenseEvasion
    Azure --> AccountManipulation

    GCP --> DefenseEvasion
    GCP --> AccountManipulation
    GCP --> DataDestruction

    O365 --> DefenseEvasion
```

Sources: [atomics/T1562.008/T1562.008.yaml]()</file>, [atomics/T1098/T1098.yaml]()</file>, [atomics/T1580/T1580.yaml]()</file>

## Cloud Test Structure

Cloud tests in Atomic Red Team follow the same structure as other tests, with platform-specific considerations. Each test is defined in a YAML file and includes metadata, supported platforms, input arguments, dependencies, and execution commands.

```mermaid
graph TD
    subgraph "Cloud Atomic Test Structure"
        Test["Atomic Test"]
        Meta["Metadata<br>(name, description, GUID)"]
        Platforms["Supported Platforms<br>(iaas:aws, iaas:azure, iaas:gcp, office-365)"]
        Args["Input Arguments<br>(credentials, resource names)"]
        Deps["Dependencies<br>(CLI tools, auth)"]
        Exec["Executor<br>(commands to run)"]
        Cleanup["Cleanup Commands<br>(resource removal)"]
    end

    Test --> Meta
    Test --> Platforms
    Test --> Args
    Test --> Deps
    Test --> Exec
    Test --> Cleanup

    subgraph "Cloud-Specific Components"
        CLITools["Cloud CLI Tools<br>(aws, az, gcloud)"]
        Terraform["Terraform<br>(infrastructure setup)"]
        Stratus["Stratus Red Team<br>(cloud attack simulation)"]
        Authentication["Cloud Authentication<br>(credentials, profiles)"]
    end

    Deps --> CLITools
    Deps --> Terraform
    Deps --> Authentication
    Exec --> Stratus
    Exec --> CLITools
```

Sources: [atomics/T1562.008/T1562.008.yaml:3-48]()</file>, [atomics/T1098/T1098.yaml:103-129]()</file>, [atomics/T1580/T1580.yaml:4-56]()</file>

## Defense Evasion Techniques

Cloud defense evasion techniques focus on disabling or manipulating logging and monitoring services to avoid detection. These techniques are critical for attackers to maintain stealth during cloud-based operations.

### Disabling Cloud Logs

One of the most common defense evasion techniques is disabling or manipulating cloud logging services. This includes:

1. **AWS CloudTrail Manipulation**:
   - Disabling CloudTrail logging
   - Updating event selectors to exclude management events
   - Implementing short lifecycle rules for log storage

2. **Azure EventHub Deletion**:
   - Removing EventHub instances that collect and process logging data

3. **Office 365 Audit Log Disabling**:
   - Disabling unified or admin audit logs via Exchange Management Shell

4. **GCP Log Deletion**:
   - Attempting to delete activity event logs

Example test for AWS CloudTrail manipulation:
```
aws cloudtrail update-trail --name [trail-name] --s3-bucket-name [bucket-name] --is-multi-region-trail
aws cloudtrail stop-logging --name [trail-name]
aws cloudtrail delete-trail --name [trail-name]
```

Example test for disabling Office 365 audit logs:
```
Connect-ExchangeOnline -Credential $creds
Set-AdminAuditLogConfig -UnifiedAuditLogIngestionEnabled $False
```

Sources: [atomics/T1562.008/T1562.008.yaml:4-162]()</file>

### Removing Flow Logs and Monitoring

Another key defense evasion technique is removing network flow logs and other monitoring systems:

1. **AWS VPC Flow Logs Removal**:
   - Deleting VPC Flow Logs configuration to prevent network traffic monitoring

2. **AWS CloudWatch Log Group/Stream Deletion**:
   - Deleting CloudWatch log groups and streams to remove evidence

3. **Azure Event Hub Tampering**:
   - Modifying or deleting Event Hub resources that process logs

Example test for removing AWS VPC Flow Logs (using Stratus):
```
./stratus warmup aws.defense-evasion.vpc-remove-flow-logs
./stratus detonate aws.defense-evasion.vpc-remove-flow-logs --force
```

Sources: [atomics/T1562.008/T1562.008.yaml:273-327]()</file>, [atomics/T1562.008/T1562.008.yaml:328-357]()</file>

## Account Manipulation Techniques

Account manipulation techniques in cloud environments involve creating, modifying, or adding users and service principals to groups or roles to elevate privileges or maintain persistent access.

### Group and Role Assignment

Cloud platforms use roles and groups to control access. Manipulating these assignments can provide attackers with increased privileges:

1. **AWS Group Creation and User Assignment**:
   - Creating groups and adding users to gain specific permissions

2. **Azure AD Role Assignment**:
   - Adding users or service principals to privileged Azure AD roles
   - Common target roles: Global Administrator, Application Administrator

3. **Azure Subscription Role Assignment**:
   - Adding users or service principals to Azure resource roles
   - Common target roles: Owner, Contributor

4. **GCP IAM Role Creation**:
   - Creating custom IAM roles with specific permissions

Example test for adding a user to Azure AD role:
```
$user = Get-AzureADUser -Filter "DisplayName eq '[user]'"
$role = Get-AzureADDirectoryRole -Filter "DisplayName eq '[role]'"
Add-AzureADDirectoryRoleMember -ObjectId $role.ObjectId -RefObjectId $user.ObjectId
```

Cloud account manipulation technique diagram:
```mermaid
graph TD
    subgraph "Cloud Account Manipulation"
        Start["Initial Access to Cloud Account"]
        CreateGroup["Create Group/Role"]
        AddUser["Add User to Group/Role"]
        AddServicePrincipal["Add Service Principal to Role"]
        AddAppPermission["Add Permissions to Application"]
        ElevatedAccess["Gain Elevated Access"]
    end

    Start --> CreateGroup
    Start --> AddUser
    Start --> AddServicePrincipal
    Start --> AddAppPermission
    
    CreateGroup --> AddUser
    
    AddUser --> ElevatedAccess
    AddServicePrincipal --> ElevatedAccess
    AddAppPermission --> ElevatedAccess
```

Sources: [atomics/T1098/T1098.yaml:104-129]()</file>, [atomics/T1098/T1098.yaml:131-194]()</file>, [atomics/T1098/T1098.yaml:261-338]()</file>

### Application Permission Manipulation

Attackers can also manipulate application permissions in cloud environments:

1. **Azure AD Application Permission Assignment**:
   - Adding high-privilege permissions to applications
   - Target permissions: AppRoleAssignment.ReadWrite.All, RoleManagement.ReadWrite.Directory

2. **Service Principal Creation and Key Management**:
   - Creating service accounts and managing their keys for persistent access

Example test for adding permissions to an Azure AD application:
```
$aadApplication = New-AzureADApplication -DisplayName "[app-name]"
$servicePrincipal = New-AzureADServicePrincipal -AppId $aadApplication.AppId
# Add Graph API permissions
$graphSP = Get-AzureADServicePrincipal -Filter "DisplayName eq 'Microsoft Graph'"
```

Sources: [atomics/T1098/T1098.yaml:419-531]()</file>, [atomics/T1078.004/T1078.004.yaml:5-56]()</file>

## Cloud Infrastructure Discovery

Cloud infrastructure discovery techniques involve enumerating resources, permissions, and configurations in cloud environments to identify potential targets or paths for lateral movement.

### AWS Resource Enumeration

A common discovery technique in AWS environments is enumerating EC2 instances, S3 buckets, IAM roles, and other resources:

1. **EC2 Enumeration from Cloud Instance**:
   - Running API calls from an EC2 instance context
   - Targeting `sts:GetCallerIdentity`, `s3:ListBuckets`, `iam:GetAccountSummary`, etc.

2. **Security Group Enumeration**:
   - Listing EC2 security groups to identify potential network access paths

Example test for EC2 enumeration (using Stratus):
```
./stratus warmup aws.discovery.ec2-enumerate-from-instance
./stratus detonate aws.discovery.ec2-enumerate-from-instance
```

Sources: [atomics/T1580/T1580.yaml:4-56]()</file>, [atomics/T1580/T1580.yaml:58-93]()</file>

### Cloud Credential Access

Attackers may attempt to access credentials stored in cloud environments:

1. **AWS EC2 Password Data Retrieval**:
   - Trying to retrieve Windows RDP passwords from EC2 instances

Example test for retrieving EC2 password data (using Stratus):
```
./stratus warmup aws.credential-access.ec2-get-password-data
./stratus detonate aws.credential-access.ec2-get-password-data --force
```

Sources: [atomics/T1552/T1552.yaml:4-57]()</file>

## Data Destruction in Cloud Environments

Cloud data destruction techniques focus on deleting or tampering with critical cloud resources to disrupt operations or destroy evidence.

### GCP Bucket Deletion

Deleting storage buckets can disrupt operations or destroy evidence:

1. **GCP Storage Bucket Deletion**:
   - Creating and then deleting Google Cloud Storage buckets

Example test for GCP bucket deletion:
```
gcloud storage buckets delete gs://[bucket-name]
```

Sources: [atomics/T1485/T1485.yaml:70-128]()</file>

## Key Tools and Dependencies

Several specialized tools and dependencies are used to execute cloud platform techniques in Atomic Red Team:

### Stratus Red Team

Stratus Red Team is a self-contained binary for simulating attack techniques against live cloud environments. It's used in several cloud tests to create realistic attack scenarios.

Key features:
- Automates the setup and teardown of necessary cloud resources
- Simulates attack techniques with minimal configuration
- Provides consistent attack simulation across different environments

Usage example:
```
./stratus warmup [technique-id]
./stratus detonate [technique-id] --force
./stratus cleanup [technique-id]
```

Sources: [atomics/T1562.008/T1562.008.yaml:164-216]()</file>, [atomics/T1580/T1580.yaml:13-56]()</file>

### Terraform for Resource Creation

Many cloud tests use Terraform to create the necessary infrastructure before executing the tests:

1. **Resource Creation**:
   - Creating cloud resources needed for test execution
   - Examples: storage buckets, service accounts, VM instances

2. **Cleanup**:
   - Ensuring proper resource cleanup after tests complete

Example Terraform configuration:
```
resource "google_storage_bucket" "bucket" {
  name     = var.bucket_name
  location = "US"
  project  = var.project_id
}
```

Sources: [atomics/T1485/T1485.yaml:101-127]()</file>, [atomics/T1485/src/T1485-4/T1485-4.tf:10-14]()</file>, [atomics/T1078.004/src/T1078.004-2/T1078.004-2.tf:20-31]()</file>

### Cloud CLI Tools

Cloud-specific command-line interfaces are essential for executing cloud platform techniques:

1. **AWS CLI**: Used for interacting with AWS services
2. **Azure CLI and PowerShell Modules**: Used for Azure services
3. **Google Cloud SDK**: Used for GCP services

These CLIs are common dependencies for cloud tests, as shown in this dependency check:
```
if [ -x "$(command -v gcloud)" ]; then exit 0; else exit 1; fi;
```

Authentication setup is typically required before running tests:
```
cat ~/.aws/credentials | grep "default"
```

Sources: [atomics/T1562.008/T1562.008.yaml:471-479]()</file>, [atomics/T1078.004/T1078.004.yaml:45-56]()</file>

## Cloud Test Execution Flow

The typical execution flow for cloud platform tests follows this pattern:

```mermaid
sequenceDiagram
    participant User
    participant Atomic as "Atomic Red Team"
    participant CLI as "Cloud CLI"
    participant Cloud as "Cloud Provider"
    
    User->>Atomic: Invoke test
    Atomic->>Atomic: Check dependencies
    
    alt Dependencies not met
        Atomic->>User: Request dependency installation
        User->>Atomic: Install dependencies
    end
    
    Atomic->>Atomic: Check cloud authentication
    
    alt Authentication not configured
        Atomic->>User: Request authentication setup
        User->>CLI: Configure authentication
    end
    
    alt Test requires infrastructure
        Atomic->>CLI: Run Terraform to create resources
        CLI->>Cloud: Create test resources
    end
    
    Atomic->>CLI: Execute attack commands
    CLI->>Cloud: Perform attack technique
    Cloud-->>CLI: Command results
    CLI-->>Atomic: Return results
    
    Atomic->>CLI: Run cleanup commands
    CLI->>Cloud: Remove created resources
    
    Atomic->>User: Report test results
```

Sources: [atomics/T1562.008/T1562.008.yaml:23-53]()</file>, [atomics/T1580/T1580.yaml:21-55]()</file>

## Conclusion

Cloud Platform Techniques in Atomic Red Team provide realistic simulations of attacker behaviors across AWS, Azure, GCP, and Office 365 environments. These tests help security teams validate their detection and prevention capabilities for common cloud attack techniques including defense evasion, account manipulation, discovery, and resource destruction.

The tests require appropriate cloud credentials and permissions, with careful consideration for potential impact on production environments. Using tools like Stratus Red Team and Terraform helps manage test resources effectively and ensure proper cleanup after execution.

---

