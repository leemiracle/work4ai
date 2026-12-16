<!-- source: DeepWiki mcp.deepwiki.com · repo mayswind/ezbookkeeping · extra page Transaction Import and Export · fetched 2026-11-12 -->

# Transaction Import and Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/converters/alipay/alipay_transaction_data_csv_file_importer.go](pkg/converters/alipay/alipay_transaction_data_csv_file_importer.go)
- [pkg/converters/beancount/beancount_data.go](pkg/converters/beancount/beancount_data.go)
- [pkg/converters/beancount/beancount_data_reader.go](pkg/converters/beancount/beancount_data_reader.go)
- [pkg/converters/beancount/beancount_data_reader_test.go](pkg/converters/beancount/beancount_data_reader_test.go)
- [pkg/converters/beancount/beancount_data_test.go](pkg/converters/beancount/beancount_data_test.go)
- [pkg/converters/beancount/beancount_transaction_data_table.go](pkg/converters/beancount/beancount_transaction_data_table.go)
- [pkg/converters/camt/camt_data.go](pkg/converters/camt/camt_data.go)
- [pkg/converters/camt/camt_data_reader.go](pkg/converters/camt/camt_data_reader.go)
- [pkg/converters/converter/data_table_transaction_data_importer.go](pkg/converters/converter/data_table_transaction_data_importer.go)
- [pkg/converters/converter/transaction_data_converter.go](pkg/converters/converter/transaction_data_converter.go)
- [pkg/converters/default/default_transaction_data_plain_text_converter.go](pkg/converters/default/default_transaction_data_plain_text_converter.go)
- [pkg/converters/feidee/feidee_mymoney_app_transaction_data_csv_file_importer.go](pkg/converters/feidee/feidee_mymoney_app_transaction_data_csv_file_importer.go)
- [pkg/converters/feidee/feidee_mymoney_elecloud_transaction_data_xlsx_file_importer.go](pkg/converters/feidee/feidee_mymoney_elecloud_transaction_data_xlsx_file_importer.go)
- [pkg/converters/feidee/feidee_mymoney_web_transaction_data_xls_file_importer.go](pkg/converters/feidee/feidee_mymoney_web_transaction_data_xls_file_importer.go)
- [pkg/converters/fireflyIII/fireflyiii_transaction_data_csv_file_importer.go](pkg/converters/fireflyIII/fireflyiii_transaction_data_csv_file_importer.go)
- [pkg/converters/fireflyIII/fireflyiii_transaction_data_csv_file_importer_test.go](pkg/converters/fireflyIII/fireflyiii_transaction_data_csv_file_importer_test.go)
- [pkg/converters/fireflyIII/fireflyiii_transaction_data_row_parser.go](pkg/converters/fireflyIII/fireflyiii_transaction_data_row_parser.go)
- [pkg/converters/gnucash/gnucash_data.go](pkg/converters/gnucash/gnucash_data.go)
- [pkg/converters/gnucash/gnucash_data_reader.go](pkg/converters/gnucash/gnucash_data_reader.go)
- [pkg/converters/gnucash/gnucash_transaction_data_file_importer.go](pkg/converters/gnucash/gnucash_transaction_data_file_importer.go)
- [pkg/converters/gnucash/gnucash_transaction_data_file_importer_test.go](pkg/converters/gnucash/gnucash_transaction_data_file_importer_test.go)
- [pkg/converters/iif/iif_data.go](pkg/converters/iif/iif_data.go)
- [pkg/converters/iif/iif_data_reader.go](pkg/converters/iif/iif_data_reader.go)
- [pkg/converters/iif/iif_transaction_data_file_importer.go](pkg/converters/iif/iif_transaction_data_file_importer.go)
- [pkg/converters/iif/iif_transaction_data_file_importer_test.go](pkg/converters/iif/iif_transaction_data_file_importer_test.go)
- [pkg/converters/iif/iif_transaction_data_table.go](pkg/converters/iif/iif_transaction_data_table.go)
- [pkg/converters/ofx/ofx_data.go](pkg/converters/ofx/ofx_data.go)
- [pkg/converters/ofx/ofx_data_reader.go](pkg/converters/ofx/ofx_data_reader.go)
- [pkg/converters/ofx/ofx_data_reader_test.go](pkg/converters/ofx/ofx_data_reader_test.go)
- [pkg/converters/ofx/ofx_transaction_data_file_importer.go](pkg/converters/ofx/ofx_transaction_data_file_importer.go)
- [pkg/converters/ofx/ofx_transaction_data_file_importer_test.go](pkg/converters/ofx/ofx_transaction_data_file_importer_test.go)
- [pkg/converters/qif/qif_data.go](pkg/converters/qif/qif_data.go)
- [pkg/converters/qif/qif_data_reader.go](pkg/converters/qif/qif_data_reader.go)
- [pkg/converters/qif/qif_data_reader_test.go](pkg/converters/qif/qif_data_reader_test.go)
- [pkg/converters/qif/qif_transaction_data_file_importer_test.go](pkg/converters/qif/qif_transaction_data_file_importer_test.go)
- [pkg/converters/qif/qif_transaction_data_table.go](pkg/converters/qif/qif_transaction_data_table.go)
- [pkg/converters/sgml/sgml_decoder.go](pkg/converters/sgml/sgml_decoder.go)
- [pkg/converters/sgml/sgml_decoder_test.go](pkg/converters/sgml/sgml_decoder_test.go)
- [pkg/converters/transaction_data_converters.go](pkg/converters/transaction_data_converters.go)
- [pkg/converters/wechat/wechat_pay_transaction_data_csv_file_importer.go](pkg/converters/wechat/wechat_pay_transaction_data_csv_file_importer.go)
- [pkg/errs/converter.go](pkg/errs/converter.go)
- [pkg/utils/io.go](pkg/utils/io.go)
- [pkg/utils/numbers.go](pkg/utils/numbers.go)
- [pkg/utils/numbers_test.go](pkg/utils/numbers_test.go)
- [src/components/desktop/DataExportDialog.vue](src/components/desktop/DataExportDialog.vue)
- [src/components/desktop/OneColumnDialogLayout.vue](src/components/desktop/OneColumnDialogLayout.vue)
- [src/consts/import_transaction.ts](src/consts/import_transaction.ts)
- [src/core/import_transaction.ts](src/core/import_transaction.ts)
- [src/views/base/accounts/ReconciliationStatementPageBase.ts](src/views/base/accounts/ReconciliationStatementPageBase.ts)
- [src/views/base/explorer/ExplorerDataTablePageBase.ts](src/views/base/explorer/ExplorerDataTablePageBase.ts)
- [src/views/desktop/accounts/list/dialogs/ReconciliationStatementDialog.vue](src/views/desktop/accounts/list/dialogs/ReconciliationStatementDialog.vue)
- [src/views/desktop/common/dialogs/AccountFilterSettingsDialog.vue](src/views/desktop/common/dialogs/AccountFilterSettingsDialog.vue)
- [src/views/desktop/common/dialogs/CategoryFilterSettingsDialog.vue](src/views/desktop/common/dialogs/CategoryFilterSettingsDialog.vue)
- [src/views/desktop/common/dialogs/TransactionTagFilterSettingsDialog.vue](src/views/desktop/common/dialogs/TransactionTagFilterSettingsDialog.vue)
- [src/views/desktop/insights/dialogs/BatchDeleteDialog.vue](src/views/desktop/insights/dialogs/BatchDeleteDialog.vue)
- [src/views/desktop/insights/dialogs/TransactionListDialog.vue](src/views/desktop/insights/dialogs/TransactionListDialog.vue)
- [src/views/desktop/insights/tabs/ExplorerDataTableTab.vue](src/views/desktop/insights/tabs/ExplorerDataTableTab.vue)
- [src/views/desktop/insights/tabs/ExplorerEditableDataTableTab.vue](src/views/desktop/insights/tabs/ExplorerEditableDataTableTab.vue)
- [src/views/desktop/transactions/import/ImportDialog.vue](src/views/desktop/transactions/import/ImportDialog.vue)
- [src/views/desktop/transactions/import/tabs/ImportTransactionCheckDataTab.vue](src/views/desktop/transactions/import/tabs/ImportTransactionCheckDataTab.vue)
- [src/views/desktop/transactions/import/tabs/ImportTransactionDefineColumnTab.vue](src/views/desktop/transactions/import/tabs/ImportTransactionDefineColumnTab.vue)
- [src/views/desktop/transactions/import/tabs/ImportTransactionExecuteCustomScriptTab.vue](src/views/desktop/transactions/import/tabs/ImportTransactionExecuteCustomScriptTab.vue)
- [src/views/desktop/users/TwoFactorAuthPage.vue](src/views/desktop/users/TwoFactorAuthPage.vue)
- [src/views/desktop/users/settings/dialogs/UserGenerateTokenDialog.vue](src/views/desktop/users/settings/dialogs/UserGenerateTokenDialog.vue)
- [src/views/mobile/accounts/ReconciliationStatementPage.vue](src/views/mobile/accounts/ReconciliationStatementPage.vue)

</details>



## Purpose and Scope

This page documents the transaction import and export functionality in ezBookkeeping. The system provides a robust pipeline for moving financial data between the application and external files. It supports multiple formats including standard CSV/TSV and specialized banking/accounting formats like OFX, QIF, IIF, GnuCash, Beancount, CAMT, MT940, Alipay, WeChat Pay, Feidee, Firefly III, and JD Finance. The architecture emphasizes strict validation to ensure data integrity, requiring that all accounts, categories, and tags referenced in import files exist or are mapped/created in the system before transactions are written.

Sources: [pkg/converters/transaction_data_converters.go:25-91]()

---

## Supported Formats and Importers

ezBookkeeping supports a wide array of data formats for both generic backup and third-party platform migration. The `GetTransactionDataImporter` function in `pkg/converters/transaction_data_converters.go` serves as the central factory for retrieving the appropriate converter instance based on the file type identifier.

| Format Type | File Extension | Import Type Identifier | Support Level |
|:---|:---|:---|:---|
| CSV (ezBookkeeping) | `.csv` | `ezbookkeeping_csv` | Full Import/Export |
| TSV (ezBookkeeping) | `.tsv` | `ezbookkeeping_tsv` | Full Import/Export |
| JSON (ezBookkeeping) | `.json` | `ezbookkeeping_json` | Import Only |
| OFX (Open Financial Exchange) | `.ofx` | `ofx`, `qfx` | Import Only (v1.x & v2.x) |
| QIF (Quicken Interchange) | `.qif` | `qif_ymd`, `qif_mdy`, `qif_dmy` | Import Only |
| IIF (Intuit Interchange Format) | `.iif` | `iif` | Import Only |
| GnuCash | `.gnucash` | `gnucash` | Import Only |
| Firefly III | `.csv` | `firefly_iii_csv` | Import Only |
| Beancount | `.beancount` | `beancount` | Import Only |
| CAMT (ISO 20022) | `.xml` | `camt052`, `camt053` | Import Only |
| MT940 | `.sta` | `mt940` | Import Only |
| Alipay (App/Web) | `.csv` | `alipay_app_csv`, `alipay_web_csv` | Import Only |
| WeChat Pay | `.xlsx`, `.csv` | `wechat_pay_app_xlsx`, `wechat_pay_app_csv` | Import Only |
| Feidee (Money) | `.csv`, `.xls`, `.xlsx` | `feidee_mymoney_csv`, `feidee_mymoney_xls`, `feidee_mymoney_elecloud_xlsx` | Import Only |
| JD Finance | `.csv` | `jdcom_finance_app_csv` | Import Only |
| AI Recognized | `.txt`, `.img` | `ai_txt`, `ai_image` | Import Only |

Sources: [pkg/converters/transaction_data_converters.go:25-91](), [pkg/converters/ofx/ofx_data_reader.go:24-30](), [pkg/converters/iif/iif_transaction_data_table.go:14-25]()

---

## Export Functionality and Pipeline

### Export Architecture

The export process retrieves transaction data and utilizes specialized converters to generate output files. The central function `GetTransactionDataExporter` returns an appropriate `TransactionDataExporter` interface implementation based on the requested file type [pkg/converters/transaction_data_converters.go:26-34]().

Title: "Export Pipeline Data Flow"
```mermaid
graph TB
    subgraph NaturalLanguageSpace
        CLI["CLIExportCommand"]
        API_CSV["CSVExportAPIRoute"]
        API_TSV["TSVExportAPIRoute"]
    end
    
    subgraph CodeEntitySpace
        CLI_Export["UserDataCli.ExportTransaction"]
        API_Export["DataManagementsApi.getExportedFileContent"]
        GetExporter["converters.GetTransactionDataExporter"]
        ExporterInterface["converter.TransactionDataExporter"]
        DefaultCSV["_default.DefaultTransactionDataCSVFileConverter"]
        TransactionService["services.TransactionService.GetAllTransactions"]
    end
    
    CLI --> CLI_Export
    API_CSV --> API_Export
    API_TSV --> API_Export
    
    CLI_Export --> TransactionService
    API_Export --> TransactionService
    
    GetExporter --> DefaultCSV
    DefaultCSV -- "implements" --> ExporterInterface
```

Sources: [pkg/converters/transaction_data_converters.go:26-34](), [pkg/converters/default/default_transaction_data_plain_text_converter.go:14-20]()

### Export Process Details

1. **Format Selection:** The system currently supports exporting `csv` and `tsv` files via `GetTransactionDataExporter` [pkg/converters/transaction_data_converters.go:27-33]().
2. **Entity Serialization:** Transactions, accounts, categories, and tags are queried via `TransactionService` and mapped into formatted plaintext stream buffers.

Sources: [pkg/converters/transaction_data_converters.go:25-34](), [pkg/converters/default/default_transaction_data_plain_text_converter.go:1-20]()

---

## Import Functionality and Pipeline

### Import Architecture and Data Flow

The import pipeline converts input files into internal transaction models through a unified adapter pattern. Various file readers parse data into an intermediate `TransactionDataTable` abstraction for further validation and batch processing.

Title: "Import Data Flow Pipeline"
```mermaid
graph TB
    subgraph NaturalLanguageSpace
        OFXParser["OFXReader"]
        IIFIterator["IIFRowIterator"]
        CSVImporter["CSVImporter"]
    end

    subgraph CodeEntitySpace
        OFX_R["ofx.ofxVersion1FileReader / ofx.ofxVersion2FileReader"]
        IIF_DT["iif.iifTransactionDataTable & iif.iifTransactionDataRowIterator"]
        CSV_B["csv.CreateNewCsvBasicDataTable"]
        T_DT["datatable.TransactionDataTable"]
        SimpleImp["converter.SimpleImporter"]
        BatchCreate["services.TransactionService.BatchCreateTransactions"]
    end

    OFXParser --> OFX_R
    IIFIterator --> IIF_DT
    CSVImporter --> CSV_B
    
    OFX_R --> T_DT
    IIF_DT --> T_DT
    CSV_B --> T_DT
    
    T_DT --> SimpleImp
    SimpleImp --> BatchCreate
```

Sources:
- OFX reader: [pkg/converters/ofx/ofx_data_reader.go:33-48]()
- IIF data table and iterator: [pkg/converters/iif/iif_transaction_data_table.go:44-62]()
- Import converter: [pkg/converters/converter/data_table_transaction_data_importer.go:44-55]()

### Specialized Parser and Importer Implementation Details

- **OFX (Open Financial Exchange):**
  - Version 1.x uses `sgml.Decoder` to parse SGML-structured headers (`OFXHEADER`, `DATA`) [pkg/converters/ofx/ofx_data_reader.go:52-81]().
  - Version 2.x uses `xml.Decoder` with charset reader mapping for XML-structured content [pkg/converters/ofx/ofx_data_reader.go:163-170]().
- **IIF (Intuit Interchange Format):**
  - Implements `iifTransactionDataRowIterator` to handle composite transaction rows and split rows [pkg/converters/iif/iif_transaction_data_table.go:57-62]().
  - Interprets `BEGINBALCHECK` transaction types as balance modifications (`ModifyBalance`) [pkg/converters/iif/iif_transaction_data_table.go:27-27]().
- **Alipay CSV:**
  - Uses `simplifiedchinese.GB18030` text decoding [pkg/converters/alipay/alipay_transaction_data_csv_file_importer.go:56-56]().
  - Maps terms ("收入", "支出", "不计收支") to `models.TransactionType` [pkg/converters/alipay/alipay_transaction_data_csv_file_importer.go:27-31]().
- **WeChat Pay CSV:**
  - Handles BOM overrides with UTF-8 encoding via `unicode.BOMOverride`.
- **Firefly III CSV:**
  - Maps standard Firefly columns (`date`, `type`, `category`, `source_name`, `amount`) via column name mappings.
- **Feidee MyMoney App CSV/XLS:**
  - Translates columns such as `日期`, `交易类型`, `账户`, and `金额`.

Sources:
- OFX: [pkg/converters/ofx/ofx_data_reader.go:52-102]()
- IIF: [pkg/converters/iif/iif_transaction_data_table.go:27-62]()
- Alipay: [pkg/converters/alipay/alipay_transaction_data_csv_file_importer.go:27-56]()
- Transaction converters overview: [pkg/converters/transaction_data_converters.go:25-91]()

---

## Frontend Import UI Pipeline and Column Mapping

The import UI is presented as a multi-step modal dialog (`src/views/desktop/transactions/import/ImportDialog.vue`).

- **Upload File Tab:** File selection and format configuration [src/views/desktop/transactions/import/ImportDialog.vue:10-47]().
- **Define Column Tab:** Implemented in `ImportTransactionDefineColumnTab.vue` to map file headers to system transaction fields, time formats, and transaction types via interactive menus [src/views/desktop/transactions/import/tabs/ImportTransactionDefineColumnTab.vue:18-100]().
- **Execute Custom Script Tab:** Provided for advanced custom parsing rules via sandboxed scripts executing inside a hidden `iframe` using `postMessage` signatures [src/views/desktop/transactions/import/tabs/ImportTransactionExecuteCustomScriptTab.vue:39-178]().
- **Check Data Tab:** Renders preview data with validation status, selection checkboxes, and inline correction mechanisms. This tab is implemented in `ImportTransactionCheckDataTab.vue` [src/views/desktop/transactions/import/tabs/ImportTransactionCheckDataTab.vue:1-21](). It allows users to select valid or invalid items, invert selections, and edit individual transactions [src/views/desktop/transactions/import/tabs/ImportTransactionCheckDataTab.vue:31-83]().

Sources:
- Import Dialog: [src/views/desktop/transactions/import/ImportDialog.vue:1-60]()
- Define Column Tab: [src/views/desktop/transactions/import/tabs/ImportTransactionDefineColumnTab.vue:18-100]()
- Custom Script Tab: [src/views/desktop/transactions/import/tabs/ImportTransactionExecuteCustomScriptTab.vue:39-178]()
- Check Data Tab: [src/views/desktop/transactions/import/tabs/ImportTransactionCheckDataTab.vue:1-83]()

---

## Batch Validation, Correction, and Entity Resolution

If imported items contain missing or invalid categories, accounts, or tags, batch dialogs allow quick inline fixes before final submission:
- **BatchReplaceDialog.vue:** Replaces invalid entities using autocomplete and selection controls.
- **BatchCreateDialog.vue:** Allows inline creation of missing reference items.

Sources: [src/views/desktop/transactions/import/dialogs/BatchReplaceDialog.vue:1-82]()

---

## Reconciliation Statement Export

Reconciliation statements from account reconciliations can be exported to CSV, TSV, or SSV formats.
- Managed by `ReconciliationStatementDialog.vue` and shared logic in `ReconciliationStatementPageBase.ts` [src/views/base/accounts/ReconciliationStatementPageBase.ts:99-109](). The desktop UI component `ReconciliationStatementDialog.vue` provides buttons for exporting to CSV, TSV, and SSV [src/views/desktop/accounts/list/dialogs/ReconciliationStatementDialog.vue:77-91](). The mobile UI component `ReconciliationStatementPage.vue` also offers export options through its action sheets [src/views/mobile/accounts/ReconciliationStatementPage.vue:1-16]().

Sources: [src/views/base/accounts/ReconciliationStatementPageBase.ts:99-109](), [src/views/desktop/accounts/list/dialogs/ReconciliationStatementDialog.vue:77-91](), [src/views/mobile/accounts/ReconciliationStatementPage.vue:1-16]()

---

