<!-- source: DeepWiki mcp.deepwiki.com · repo apache/fineract · page 12 Organisation and Supporting Modules · fetched 2026-11-12 -->

# Organisation and Supporting Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fineract-core/src/main/java/org/apache/fineract/organisation/monetary/domain/ApplicationCurrencyRepository.java](fineract-core/src/main/java/org/apache/fineract/organisation/monetary/domain/ApplicationCurrencyRepository.java)
- [fineract-e2e-tests-core/src/test/java/org/apache/fineract/test/stepdef/account/AccountTransferStepDef.java](fineract-e2e-tests-core/src/test/java/org/apache/fineract/test/stepdef/account/AccountTransferStepDef.java)
- [fineract-e2e-tests-core/src/test/java/org/apache/fineract/test/stepdef/saving/SavingsAccountStepDef.java](fineract-e2e-tests-core/src/test/java/org/apache/fineract/test/stepdef/saving/SavingsAccountStepDef.java)
- [fineract-e2e-tests-runner/src/test/java/org/apache/fineract/test/initializer/global/FinancialActivityMappingGlobalInitializerStep.java](fineract-e2e-tests-runner/src/test/java/org/apache/fineract/test/initializer/global/FinancialActivityMappingGlobalInitializerStep.java)
- [fineract-e2e-tests-runner/src/test/java/org/apache/fineract/test/initializer/global/GLGlobalInitializerStep.java](fineract-e2e-tests-runner/src/test/java/org/apache/fineract/test/initializer/global/GLGlobalInitializerStep.java)
- [fineract-e2e-tests-runner/src/test/resources/features/AccountTransfer.feature](fineract-e2e-tests-runner/src/test/resources/features/AccountTransfer.feature)
- [fineract-loan/src/main/java/org/apache/fineract/portfolio/loanaccount/data/LoanApplicationTimelineData.java](fineract-loan/src/main/java/org/apache/fineract/portfolio/loanaccount/data/LoanApplicationTimelineData.java)
- [fineract-provider/src/main/java/org/apache/fineract/portfolio/account/data/PortfolioAccountDTO.java](fineract-provider/src/main/java/org/apache/fineract/portfolio/account/data/PortfolioAccountDTO.java)
- [fineract-provider/src/main/java/org/apache/fineract/portfolio/account/handler/UndoAccountTransferCommandHandler.java](fineract-provider/src/main/java/org/apache/fineract/portfolio/account/handler/UndoAccountTransferCommandHandler.java)
- [fineract-provider/src/main/java/org/apache/fineract/portfolio/account/mapper/AccountTransfersMapper.java](fineract-provider/src/main/java/org/apache/fineract/portfolio/account/mapper/AccountTransfersMapper.java)
- [fineract-provider/src/main/java/org/apache/fineract/portfolio/account/service/AccountAssociationsReadPlatformServiceImpl.java](fineract-provider/src/main/java/org/apache/fineract/portfolio/account/service/AccountAssociationsReadPlatformServiceImpl.java)
- [fineract-provider/src/main/java/org/apache/fineract/portfolio/account/service/AccountTransfersReadPlatformServiceImpl.java](fineract-provider/src/main/java/org/apache/fineract/portfolio/account/service/AccountTransfersReadPlatformServiceImpl.java)
- [fineract-provider/src/main/java/org/apache/fineract/portfolio/account/service/AccountTransfersWritePlatformService.java](fineract-provider/src/main/java/org/apache/fineract/portfolio/account/service/AccountTransfersWritePlatformService.java)
- [fineract-provider/src/main/java/org/apache/fineract/portfolio/account/service/AccountTransfersWritePlatformServiceImpl.java](fineract-provider/src/main/java/org/apache/fineract/portfolio/account/service/AccountTransfersWritePlatformServiceImpl.java)
- [fineract-provider/src/main/java/org/apache/fineract/portfolio/account/service/PortfolioAccountReadPlatformServiceImpl.java](fineract-provider/src/main/java/org/apache/fineract/portfolio/account/service/PortfolioAccountReadPlatformServiceImpl.java)
- [fineract-provider/src/main/java/org/apache/fineract/portfolio/account/service/StandingInstructionReadPlatformServiceImpl.java](fineract-provider/src/main/java/org/apache/fineract/portfolio/account/service/StandingInstructionReadPlatformServiceImpl.java)
- [fineract-provider/src/main/java/org/apache/fineract/portfolio/account/service/StandingInstructionWritePlatformServiceImpl.java](fineract-provider/src/main/java/org/apache/fineract/portfolio/account/service/StandingInstructionWritePlatformServiceImpl.java)
- [fineract-provider/src/main/java/org/apache/fineract/portfolio/calendar/domain/CalendarInstanceRepository.java](fineract-provider/src/main/java/org/apache/fineract/portfolio/calendar/domain/CalendarInstanceRepository.java)
- [fineract-provider/src/main/java/org/apache/fineract/portfolio/collectionsheet/data/IndividualCollectionSheetLoanFlatData.java](fineract-provider/src/main/java/org/apache/fineract/portfolio/collectionsheet/data/IndividualCollectionSheetLoanFlatData.java)
- [fineract-provider/src/main/java/org/apache/fineract/portfolio/collectionsheet/data/JLGCollectionSheetFlatData.java](fineract-provider/src/main/java/org/apache/fineract/portfolio/collectionsheet/data/JLGCollectionSheetFlatData.java)
- [fineract-provider/src/main/java/org/apache/fineract/portfolio/collectionsheet/data/LoanDueData.java](fineract-provider/src/main/java/org/apache/fineract/portfolio/collectionsheet/data/LoanDueData.java)
- [fineract-provider/src/main/java/org/apache/fineract/portfolio/collectionsheet/service/CollectionSheetReadPlatformServiceImpl.java](fineract-provider/src/main/java/org/apache/fineract/portfolio/collectionsheet/service/CollectionSheetReadPlatformServiceImpl.java)
- [fineract-provider/src/main/java/org/apache/fineract/portfolio/group/api/CentersApiResource.java](fineract-provider/src/main/java/org/apache/fineract/portfolio/group/api/CentersApiResource.java)
- [fineract-provider/src/main/java/org/apache/fineract/portfolio/group/api/GroupsApiResource.java](fineract-provider/src/main/java/org/apache/fineract/portfolio/group/api/GroupsApiResource.java)
- [fineract-provider/src/main/java/org/apache/fineract/portfolio/group/service/CenterReadPlatformServiceImpl.java](fineract-provider/src/main/java/org/apache/fineract/portfolio/group/service/CenterReadPlatformServiceImpl.java)
- [fineract-provider/src/main/java/org/apache/fineract/portfolio/group/service/GroupReadPlatformService.java](fineract-provider/src/main/java/org/apache/fineract/portfolio/group/service/GroupReadPlatformService.java)
- [fineract-provider/src/main/java/org/apache/fineract/portfolio/group/service/GroupReadPlatformServiceImpl.java](fineract-provider/src/main/java/org/apache/fineract/portfolio/group/service/GroupReadPlatformServiceImpl.java)
- [fineract-provider/src/main/java/org/apache/fineract/portfolio/group/starter/GroupConfiguration.java](fineract-provider/src/main/java/org/apache/fineract/portfolio/group/starter/GroupConfiguration.java)
- [fineract-provider/src/test/java/org/apache/fineract/portfolio/account/service/AccountAssociationsReadPlatformServiceImplTest.java](fineract-provider/src/test/java/org/apache/fineract/portfolio/account/service/AccountAssociationsReadPlatformServiceImplTest.java)
- [integration-tests/src/test/java/org/apache/fineract/integrationtests/LoanCOBPerformanceRestTest.java](integration-tests/src/test/java/org/apache/fineract/integrationtests/LoanCOBPerformanceRestTest.java)

</details>



This page provides a high-level overview of the supporting modules within Apache Fineract that manage organizational structures, financial operations, and external integrations. These modules define the operational environment, facilitate fund movements, and provide compliance and reporting capabilities.

## Office Hierarchy, Groups, and Teller Management

Apache Fineract supports a hierarchical organizational structure through the `Office` entity, which is fundamental for defining reporting lines, RBAC, and data segmentation. Beyond offices, Fineract provides mechanisms for managing client groups and centers, which are essential for microfinance institutions operating with group lending models.

The system facilitates group-based financial activities through:
- **Center and Group Management**: Handled by `CenterReadPlatformServiceImpl` [fineract-provider/src/main/java/org/apache/fineract/portfolio/group/service/CenterReadPlatformServiceImpl.java:76-76]() and `GroupReadPlatformServiceImpl` [fineract-provider/src/main/java/org/apache/fineract/portfolio/group/service/GroupReadPlatformServiceImpl.java:62-62]().
- **Collection Sheets**: Used for bulk processing of repayments and disbursements for groups. The logic resides in `CollectionSheetReadPlatformServiceImpl` [fineract-provider/src/main/java/org/apache/fineract/portfolio/collectionsheet/service/CollectionSheetReadPlatformServiceImpl.java:86-86](), which builds hierarchical data structures for groups, clients, and loans [fineract-provider/src/main/java/org/apache/fineract/portfolio/collectionsheet/service/CollectionSheetReadPlatformServiceImpl.java:112-113]().
- **Teller and Cashier Management**: Managed via the `fineract-branch` module, tracking daily cash movements (cash-in, cash-out) and reconciliation.
- **Calendar and Holiday Management**: Non-working days and meeting schedules are tracked using `CalendarInstance` [fineract-provider/src/main/java/org/apache/fineract/portfolio/calendar/domain/CalendarInstanceRepository.java:39-39]() and integrated into loan/savings scheduling.

For details, see [Office Hierarchy, Groups, and Teller Management](#12.1).

### Organizational Entity Mapping

The following diagram bridges the natural language organizational concepts to the specific code entities and database tables used in Fineract.

```mermaid
graph TD
    subgraph "Code Entity Space"
        Office["Office.java"]
        Group["Group.java"]
        Center["Center (Group with level_id=1)"]
        Teller["Teller.java"]
        Cashier["Cashier.java"]
        CollectionSheet["CollectionSheetReadPlatformServiceImpl"]
    end

    subgraph "Database Space"
        m_office[("m_office")]
        m_group[("m_group")]
        m_tellers[("m_tellers")]
        m_cashiers[("m_cashiers")]
    end

    Office --> m_office
    Group --> m_group
    Center --> m_group
    Teller --> m_tellers
    Cashier --> m_cashiers
    CollectionSheet -.-> m_group
    CollectionSheet -.-> m_office
```
Sources:
- [fineract-provider/src/main/java/org/apache/fineract/portfolio/group/service/CenterReadPlatformServiceImpl.java:122-124]()
- [fineract-provider/src/main/java/org/apache/fineract/portfolio/group/service/GroupReadPlatformServiceImpl.java:138-140]()
- [fineract-provider/src/main/java/org/apache/fineract/portfolio/collectionsheet/service/CollectionSheetReadPlatformServiceImpl.java:108-110]()

## Account Transfers, Share Accounts, and Rates

This section covers financial mechanisms for flexible fund movement and dynamic pricing.

- **Account Transfers**: Movement of funds between savings-to-savings, savings-to-loan (repayments), or loan-to-savings (refunds/disbursements). Managed by `AccountTransfersWritePlatformServiceImpl` [fineract-provider/src/main/java/org/apache/fineract/portfolio/account/service/AccountTransfersWritePlatformServiceImpl.java:79-79]().
- **Standing Instructions**: Automated recurring transfers between accounts, managed by `StandingInstructionWritePlatformServiceImpl` [fineract-provider/src/main/java/org/apache/fineract/portfolio/account/service/StandingInstructionWritePlatformServiceImpl.java:52-52](). It supports various recurrence types and priorities [fineract-provider/src/main/java/org/apache/fineract/portfolio/account/service/StandingInstructionReadPlatformServiceImpl.java:22-25]().
- **Share Accounts**: Allows clients to purchase equity in the institution. Entities include `ShareAccount` and `ShareProduct`.
- **Floating Rates**: Managed via the `fineract-rates` module to allow interest rates to fluctuate based on market benchmarks.
- **Tax Components**: Defined in the `fineract-tax` module to apply withholding taxes or other levies on interest postings.

For details, see [Account Transfers, Share Accounts, and Rates](#12.2).

### Account Transfer Logic Flow

The transfer process involves complex validation and coordination between the savings and loan domains.

```mermaid
graph TD
    A["AccountTransfersApiResource"] -- "POST /v1/accounttransfers" --> B["AccountTransfersWritePlatformServiceImpl.create()"]
    B --> C["AccountTransfersDataValidator.validate()"]
    C --> D{Account Type?}
    D -- "SAVINGS to LOAN" --> E["LoanAccountDomainService.makeRepayment()"]
    D -- "SAVINGS to SAVINGS" --> F["SavingsAccountDomainService.postWithdrawal()"]
    E --> G["AccountTransferTransaction (m_account_transfer_transaction)"]
    F --> G
    G --> H["AccountTransferDetailRepository.save()"]
```
Sources:
- [fineract-provider/src/main/java/org/apache/fineract/portfolio/account/service/AccountTransfersWritePlatformServiceImpl.java:99-125]()
- [fineract-provider/src/main/java/org/apache/fineract/portfolio/account/service/AccountTransfersWritePlatformServiceImpl.java:200-210]()
- [fineract-provider/src/main/java/org/apache/fineract/portfolio/account/service/StandingInstructionWritePlatformServiceImpl.java:75-90]()

## Collateral Management

Fineract includes functionality for managing collateral associated with loans. This involves recording details about assets pledged by borrowers, their valuation, and tracking their status throughout the loan lifecycle. Collateral is associated with loan accounts to mitigate credit risk.

Sources: No direct code citations for this section in the provided content.

## Address Management

The system provides robust address management capabilities, allowing for the storage and retrieval of multiple addresses for clients. The `AddressWritePlatformServiceImpl` [fineract-provider/src/main/java/org/apache/fineract/portfolio/address/service/AddressWritePlatformServiceImpl.java:46-46]() handles the creation and update of client addresses, linking them to `Client` and `CodeValue` entities for address types, states, and countries.

The `addClientAddress` method [fineract-provider/src/main/java/org/apache/fineract/portfolio/address/service/AddressWritePlatformServiceImpl.java:57-75]() demonstrates the workflow:
1. Validate JSON input.
2. Retrieve `Client` and `CodeValue` (for address type).
3. Persist the `Address` entity.
4. Link address to client via `ClientAddress` entity.

Sources:
- [fineract-provider/src/main/java/org/apache/fineract/portfolio/address/service/AddressWritePlatformServiceImpl.java:46-75]()

## Credit Bureau Integration

Fineract supports integration with credit bureaus for credit risk assessment. The `infrastructure.creditbureau` package contains services for managing credit bureau configurations and mapping loan products to specific credit bureau requirements. The `CreditBureauLoanProductMappingWritePlatformServiceImpl` [fineract-provider/src/main/java/org/apache/fineract/infrastructure/creditbureau/service/CreditBureauLoanProductMappingWritePlatformServiceImpl.java:36-36]() allows for the configuration of which loan products require credit checks.

Sources:
- [fineract-provider/src/main/java/org/apache/fineract/infrastructure/creditbureau/service/CreditBureauLoanProductMappingWritePlatformServiceImpl.java:36-36]()

## MIX Reporting Module

The MIX (Microfinance Information Exchange) reporting module is designed to generate reports compliant with MIX standards. This module helps microfinance institutions report on their performance and social impact to various stakeholders. It integrates with core accounting and portfolio data via the `fineract-mix` module.

Sources: No direct code citations for this section in the provided content.

---

