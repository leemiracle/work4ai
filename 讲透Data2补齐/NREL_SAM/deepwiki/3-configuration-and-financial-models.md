<!-- source: DeepWiki mcp.deepwiki.com · repo NREL/SAM · page 3 Configuration and Financial Models · fetched 2026-11-22 -->

# Configuration and Financial Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deploy/runtime/autographs.lk](deploy/runtime/autographs.lk)
- [deploy/runtime/cashflow.lk](deploy/runtime/cashflow.lk)
- [deploy/runtime/lossdiag.lk](deploy/runtime/lossdiag.lk)
- [deploy/runtime/metrics.lk](deploy/runtime/metrics.lk)
- [deploy/runtime/spreadsheets/community_solar.xlsx](deploy/runtime/spreadsheets/community_solar.xlsx)
- [deploy/runtime/spreadsheets/host_developer.xlsx](deploy/runtime/spreadsheets/host_developer.xlsx)
- [deploy/runtime/spreadsheets/merchant_plant.xlsx](deploy/runtime/spreadsheets/merchant_plant.xlsx)
- [deploy/runtime/spreadsheets/partnership_flip.xlsx](deploy/runtime/spreadsheets/partnership_flip.xlsx)
- [deploy/runtime/spreadsheets/residential_commercial.xlsx](deploy/runtime/spreadsheets/residential_commercial.xlsx)
- [deploy/runtime/spreadsheets/sale_leaseback.xlsx](deploy/runtime/spreadsheets/sale_leaseback.xlsx)
- [deploy/runtime/spreadsheets/single_owner.xlsx](deploy/runtime/spreadsheets/single_owner.xlsx)
- [deploy/runtime/startup.lk](deploy/runtime/startup.lk)
- [deploy/runtime/ui/Financial Cost of Financing Flip Leaseback.json](deploy/runtime/ui/Financial Cost of Financing Flip Leaseback.json)
- [deploy/runtime/ui/Financial Cost of Financing Single Owner.json](deploy/runtime/ui/Financial Cost of Financing Single Owner.json)
- [src/lossdiag.cpp](src/lossdiag.cpp)
- [src/lossdiag.h](src/lossdiag.h)

</details>



This page documents the configuration system in SAM and how it establishes the connection between renewable energy technology models and financial models. It explains how SAM defines available technology and financing combinations, sets up financial calculations, and generates financial metrics and reports.

For information about specific financial models and calculations, see [Financial Metrics and Cash Flow](#3.2). For details on technology models and their parameters, see [Core System Components](#2).

## Configuration System Overview

SAM uses a flexible configuration system to connect technology models (like PV, wind, etc.) with compatible financial models (like Residential, Commercial, Single Owner, etc.). This enables modular design where technology models can be paired with appropriate financial models.

The following diagram illustrates the high-level organization of SAM's configuration system:

```mermaid
graph TD
    subgraph "Configuration Management"
        startup["startup.lk Script"]
        addconfig["addconfig() Function"]
        configopt["configopt() Function"]
        
        startup --> addconfig
        startup --> configopt
        
        addconfig --> |"Defines Valid\nCombinations"| TechFinCombo["Technology-Finance Configurations"]
        configopt --> |"Sets Properties"| TechOptions["Technology Options"]
        configopt --> |"Sets Properties"| FinOptions["Financing Options"]
        
        TechOptions --> TechMenu["Technology Menu Tree"]
        FinOptions --> FinMenu["Financing Menu Tree"]
        
        TechFinCombo --> |"Restricts Choices"| ValidCombos["Valid Combinations"]
    end
    
    subgraph "Simulation and UI"
        Case["Case Object"]
        InputPages["Input Pages"]
        SimEngine["Simulation Engine"]
        Results["Results"]
        
        ValidCombos --> |"Configures"| Case
        Case --> InputPages
        Case --> SimEngine
        SimEngine --> Results
    end
    
    subgraph "Financial Processing"
        Metrics["metrics.lk"]
        CashFlow["cashflow.lk"]
        Spreadsheets["Financial Spreadsheets"]
        LossDiagram["lossdiag.lk"]
        AutoGraphs["autographs.lk"]
        
        Case --> Metrics
        Case --> CashFlow
        Case --> Spreadsheets
        Results --> LossDiagram
        Results --> AutoGraphs
    end
```

Sources: [deploy/runtime/startup.lk:1-151](), [deploy/runtime/metrics.lk:1-20](), [deploy/runtime/cashflow.lk:1-30]()

## Technology and Financing Configuration Definitions

The core of SAM's configuration system resides in the `startup.lk` script, which defines all valid technology and financing model combinations.

### Technology-Finance Combinations

SAM uses the `addconfig()` function to define which technology models can be paired with which financial models. Each technology can support multiple financing options.

```mermaid
classDiagram
    class TechnologyModel {
        +String name
        +String[] financingOptions
        +String treeParent
        +String longName
        +String shortName
        +String description
    }
    
    class FinancingModel {
        +String name
        +String treeParent
        +String longName
        +String shortName
        +String description
    }
    
    class ConfigSystem {
        +addconfig(techName, finOptions[])
        +configopt(name, properties{})
    }
    
    ConfigSystem --> TechnologyModel : creates
    ConfigSystem --> FinancingModel : creates
    TechnologyModel "1" --> "*" FinancingModel : supports
```

Example of how technologies and financing options are defined:

```
addconfig('Flat Plate PV', ['Residential', 'Commercial', 'Third Party', 'Host Developer', 'Single Owner', 'Merchant Plant', 'Leveraged Partnership Flip', 'All Equity Partnership Flip', 'Sale Leaseback', 'LCOE Calculator', 'None']);
configopt('Flat Plate PV', { 'tree_parent'='Photovoltaic', 'long_name'='Detailed PV Model', 'short_name'='Photovoltaic', 'description'='Photovoltaic system using detailed photovoltaic model with separate module and inverter component models' });
```

Sources: [deploy/runtime/startup.lk:7-15](), [deploy/runtime/startup.lk:64-70]()

### Technology Configuration Tree

Technologies are organized into groups using the `tree_parent` property:

```mermaid
graph TD
    Root["Technologies"] --> PV["Photovoltaic"]
    Root --> Storage["Energy Storage"]
    Root --> Hybrid["Hybrid"]
    Root --> CSP["Concentrating Solar Power"]
    Root --> IPH["Industrial Process Heat"]
    Root --> Marine["Marine Energy"]
    Root --> Wind["Wind"]
    Root --> FuelCell["Fuel Cell - PV - Battery"]
    Root --> Geo["Geothermal"]
    Root --> SWH["Solar Water Heating"]
    Root --> Biomass["Biomass Combustion"]
    Root --> Custom["Custom Generation Profile"]
    
    PV --> FlatPlatePV["Flat Plate PV"]
    PV --> PVWatts["PVWatts"]
    PV --> HCPV["High-X Concentrating PV"]
    
    Storage --> PVBatt["PV Battery"]
    Storage --> PVWattsBatt["PVWatts Battery"]
    Storage --> CustomBatt["Custom Generation Battery"]
    Storage --> Standalone["Standalone Battery"]
    Storage --> ETES["ETES"]
    Storage --> PTES["PTES"]
    
    CSP --> PT["Physical Trough"]
    CSP --> ET["Empirical Trough"]
    CSP --> MSPT["MSPT"]
    CSP --> MSLF["MSLF"]
    CSP --> DSLF["DSLF"]
    CSP --> GenCSP["Generic CSP System"]
```

Sources: [deploy/runtime/startup.lk:65](), [deploy/runtime/startup.lk:68-107]()

### Financial Model Tree

Financial models are organized into groups:

```mermaid
graph TD
    Root["Financial Models"] --> Distributed["DISTRIBUTED"]
    Root --> PPA["PPA"]
    Root --> Merchant["Merchant Plant"]
    Root --> Community["Community Solar"]
    Root --> LCOE["LCOE Calculator"]
    Root --> None["No Financial Model"]
    
    Distributed --> Residential["Residential"]
    Distributed --> Commercial["Commercial"]
    Distributed --> TPO["Third Party"]
    Distributed --> HostDev["Host Developer"]
    
    PPA --> SingleOwner["Single Owner"]
    PPA --> LevPartnership["Leveraged Partnership Flip"]
    PPA --> AllEqPartnership["All Equity Partnership Flip"]
    PPA --> SaleLeaseback["Sale Leaseback"]
```

Sources: [deploy/runtime/startup.lk:109-121]()

## Financial Models System

SAM offers multiple financial models that serve different project types and ownership structures. Each financial model has its own calculation logic, metrics, and cash flow structure.

### Financial Model Categories

SAM financial models fall into several major categories:

1. **Behind-the-Meter (BTM) Models**
   - Residential
   - Commercial
   - Third Party
   - Host Developer

2. **Front-of-Meter (FOM) Models**
   - Single Owner
   - Partnership Flip (Leveraged or All Equity)
   - Sale Leaseback
   - Merchant Plant
   - Community Solar

3. **Simplified Models**
   - LCOE Calculator
   - None (performance only)

Each model has specific input pages, metrics, and output calculations:

```mermaid
graph TD
    subgraph "Financial Model Setup"
        StartupLK["startup.lk"] --> ModelDef["Model Definitions"]
        StartupLK --> PageSetup["Input Page Setup"]
        ModelDef --> BTM["Behind-the-Meter Models"]
        ModelDef --> FOM["Front-of-Meter Models"]
        ModelDef --> Simplified["Simplified Models"]
        
        BTM --> |"setup_residential_pages()"| ResPgs["Residential Pages"]
        BTM --> |"setup_commercial_pages()"| ComPgs["Commercial Pages"]
        BTM --> |"setup_thirdparty_pages()"| TPOPgs["Third Party Pages"]
        BTM --> |"setup_host_developer_pages()"| HDPgs["Host Developer Pages"]
        
        FOM --> |"setup_single_owner_pages()"| SOPgs["Single Owner Pages"]
        FOM --> |"setup_partnership_pages()"| PFPgs["Partnership Flip Pages"]
        FOM --> |"setup_sale_leaseback_pages()"| SLBPgs["Sale Leaseback Pages"]
        FOM --> |"setup_merchant_pages()"| MPPgs["Merchant Plant Pages"]
        FOM --> |"setup_community_solar_pages()"| CSPgs["Community Solar Pages"]
        
        Simplified --> |"setup_lcoefcr_pages()"| LCOEPgs["LCOE Calculator Pages"]
    end
    
    subgraph "Financial Calculations"
        MetricsLK["metrics.lk"] --> MetricDefs["Metric Definitions"]
        MetricDefs --> |"rescom_metrics()"| ResComMetrics["Residential/Commercial Metrics"]
        MetricDefs --> |"third_party_metrics()"| TPOMetrics["Third Party Metrics"]
        MetricDefs --> |"host_developer_metrics()"| HDMetrics["Host Developer Metrics"]
        MetricDefs --> |"so_metrics()"| SOMetrics["Single Owner Metrics"]
        MetricDefs --> |"lpf_metrics()"| LPFMetrics["Leveraged Flip Metrics"]
        MetricDefs --> |"aepf_metrics()"| AEPFMetrics["All Equity Flip Metrics"]
        MetricDefs --> |"sl_metrics()"| SLBMetrics["Sale Leaseback Metrics"]
        MetricDefs --> |"mp_metrics()"| MPMetrics["Merchant Plant Metrics"]
        MetricDefs --> |"cs_metrics()"| CSMetrics["Community Solar Metrics"]
        MetricDefs --> |"lcoefcr_metrics()"| LCOEMetrics["LCOE Calculator Metrics"]
    end
    
    subgraph "Cash Flow Reporting"
        CashflowLK["cashflow.lk"] --> CFDefs["Cash Flow Definitions"]
        CFDefs --> |"cf_revenue()"| Revenue["Revenue Section"]
        CFDefs --> |"cf_operating_expenses()"| OpEx["Operating Expenses Section"]
        CFDefs --> |"cf_debt_repayment()"| Debt["Debt Repayment Section"]
        CFDefs --> |"cf_incentives()"| Incentives["Incentives Section"]
        CFDefs --> |"cf_income_tax_savings()"| TaxSavings["Tax Savings Section"]
        CFDefs --> |"cf_after_tax_cash_flow()"| ATCF["After-Tax Cash Flow Section"]
    end
```

Sources: [deploy/runtime/startup.lk:323-496](), [deploy/runtime/metrics.lk:11-253](), [deploy/runtime/cashflow.lk:117-729]()

### Financial Input Pages and Setup

Each financial model has a dedicated setup function in `startup.lk` that defines which input pages should be displayed. For example, the Residential model setup:

```
function setup_residential_pages( mode )
{
  setting( { 'analysis_period_var'='cf_length' } );
  addpage( [[ 'Financial Debt Residential',
              'Financial Analysis Parameters',
              'Financial Tax and Insurance Rates',
              'Financial Salvage Value' ]],
           { 'sidebar'='Financial Parameters', 'help'='fin_residential'} );
  addpage( [[ 'Financial DSIRE Download',
              { 'name'='Financial Tax Credits','caption'='Tax Credits','collapsible'=true,'collapsible_var'='show_tax_credits', 'collapsed_by_default'=false },
              { 'name'='Financial Cash Incentives','caption'='Direct Cash Incentives','collapsible'=true,'collapsible_var'='show_cash_incentives', 'collapsed_by_default'=false } ]],
           { 'sidebar'='Incentives','help'='incentives' } );
  setup_utility_rate();
  setup_elec_load_page( mode );
}
```

Sources: [deploy/runtime/startup.lk:323-338]()

## Financial Metrics and Reporting System

SAM defines financial metrics and reporting differently for each financial model, providing appropriate outputs based on the project type and financing structure.

### Financial Metrics Definition

The `metrics.lk` script defines which financial metrics to display for each model type:

```mermaid
flowchart TD
    subgraph "Financial Model Selection"
        Financing{{"financing()"}}
        Financing --> |"Residential/Commercial"| ResComMetrics["rescom_metrics()"]
        Financing --> |"Third Party"| TPOMetrics["third_party_metrics()"]
        Financing --> |"Host Developer"| HDMetrics["host_developer_metrics()"]
        Financing --> |"Single Owner"| SOMetrics["so_metrics()"]
        Financing --> |"Merchant Plant"| MPMetrics["mp_metrics()"]
        Financing --> |"Partnership Flip"| PFMetrics["lpf_metrics()/aepf_metrics()"]
        Financing --> |"Sale Leaseback"| SLBMetrics["sl_metrics()"]
        Financing --> |"Community Solar"| CSMetrics["cs_metrics()"]
        Financing --> |"LCOE Calculator"| LCOEMetrics["lcoefcr_metrics()"]
    end
    
    subgraph "Metric Definition System"
        metric["metric() Function"]
        metric_table["metric_table() Function"]
        metric_row["metric_row() Function"]
        
        ResComMetrics --> metric
        TPOMetrics --> metric
        HDMetrics --> metric_table
        HDMetrics --> metric_row
        SOMetrics --> metric
        MPMetrics --> metric
        PFMetrics --> metric
        SLBMetrics --> metric
        CSMetrics --> metric_table
        CSMetrics --> metric_row
        LCOEMetrics --> metric
    end
    
    subgraph "Metric Examples"
        lcoe["LCOE: Levelized Cost of Energy"]
        npv["NPV: Net Present Value"]
        payback["Payback Period"]
        irr["IRR: Internal Rate of Return"]
        dscr["DSCR: Debt Service Coverage Ratio"]
        
        metric --> lcoe
        metric --> npv
        metric --> payback
        metric --> irr
        metric --> dscr
    end
```

Sources: [deploy/runtime/metrics.lk:11-253]()

### Cash Flow Reporting

The `cashflow.lk` script defines how financial cash flows are organized and displayed:

```mermaid
flowchart TD
    subgraph "Cash Flow Organization"
        direction TB
        CFMain["Cash Flow Report"]
        
        CFMain --> Energy["Energy Production"]
        CFMain --> Revenue["Revenue"]
        CFMain --> OpEx["Operating Expenses"]
        CFMain --> EBITDA["EBITDA"]
        CFMain --> Debt["Debt Service"]
        CFMain --> Taxes["Income Taxes"]
        CFMain --> ATCF["After-Tax Cash Flow"]
        
        Energy --> |"cf_production()"| EnergyCalc["Energy Calculation"]
        Revenue --> |"cf_revenue()"| RevenueCalc["Revenue Calculation"]
        OpEx --> |"cf_operating_expenses()"| OpExCalc["OpEx Calculation"]
        EBITDA --> |"cf_earnings()"| EBITDACalc["EBITDA Calculation"]
        Debt --> |"cf_debt_repayment()"| DebtCalc["Debt Calculation"]
        Taxes --> |"cf_income_tax_savings()"| TaxCalc["Tax Calculation"]
        ATCF --> |"cf_after_tax_cash_flow()"| ATCFCalc["ATCF Calculation"]
    end
    
    subgraph "Cash Flow Display Functions"
        cfline["cfline() Function"]
        cfline_order{{"Order of cfline() calls"}}
        
        EnergyCalc --> cfline
        RevenueCalc --> cfline
        OpExCalc --> cfline
        EBITDACalc --> cfline
        DebtCalc --> cfline
        TaxCalc --> cfline
        ATCFCalc --> cfline
        
        cfline --> cfline_order
    end
```

Sources: [deploy/runtime/cashflow.lk:117-729](), [deploy/runtime/cashflow.lk:1-45]()

### Financial Model Excel Spreadsheets

The core financial calculations for each financial model are contained in Excel spreadsheets that are integrated into SAM:

1. **Residential/Commercial**: [deploy/runtime/spreadsheets/residential_commercial.xlsx]()
2. **Single Owner**: [deploy/runtime/spreadsheets/single_owner.xlsx]()
3. **Host Developer**: [deploy/runtime/spreadsheets/host_developer.xlsx]()
4. **Partnership Flip**: [deploy/runtime/spreadsheets/partnership_flip.xlsx]()
5. **Sale Leaseback**: [deploy/runtime/spreadsheets/sale_leaseback.xlsx]()
6. **Community Solar**: [deploy/runtime/spreadsheets/community_solar.xlsx]()
7. **Merchant Plant**: [deploy/runtime/spreadsheets/merchant_plant.xlsx]()

Sources: [deploy/runtime/spreadsheets/residential_commercial.xlsx](), [deploy/runtime/spreadsheets/single_owner.xlsx](), [deploy/runtime/spreadsheets/host_developer.xlsx](), [deploy/runtime/spreadsheets/partnership_flip.xlsx](), [deploy/runtime/spreadsheets/sale_leaseback.xlsx](), [deploy/runtime/spreadsheets/community_solar.xlsx](), [deploy/runtime/spreadsheets/merchant_plant.xlsx]()

## Financial Model Visualization System

SAM includes automated visualization systems for financial results.

### Automatic Graphs

The `autographs.lk` script defines standard graphs to be displayed for each technology and financing combination:

```mermaid
flowchart LR
    subgraph "Graph Definition System"
        autographs["autographs{} Dictionary"]
        tech_fin["Technology + Financing Key"]
        define["define() Function"]
        agraph["agraph() Function"]
        
        autographs --> tech_fin
        tech_fin --> define
        define --> agraph
    end
    
    subgraph "Graph Categories"
        base["base_technology_graphs()"]
        heatmap["heatmap_graphs()"]
        financial["Financial Graphs"]
        
        financial --> rescom["rescom_financial_graphs()"]
        financial --> tpo["third_party_graphs()"]
        financial --> hostdev["host_developer_graphs()"]
        financial --> ppa["ppa_financial_graphs()"]
        financial --> partnership["ppa_partnership_graphs()"]
        financial --> salelease["ppa_sale_leaseback_graphs()"]
        
        agraph --> base
        agraph --> heatmap
        agraph --> financial
    end
    
    subgraph "Graph Examples"
        monthly["Monthly Energy"]
        cashflow["After-Tax Cash Flow"]
        lcoe["LCOE"]
        npv["NPV"]
        
        base --> monthly
        financial --> cashflow
        financial --> lcoe
        financial --> npv
    end
```

Sources: [deploy/runtime/autographs.lk:1-73](), [deploy/runtime/autographs.lk:155-307]()

### Loss Diagrams

The `lossdiag.lk` script defines loss diagrams for different technology types:

```mermaid
flowchart LR
    subgraph "Loss Diagram Definition"
        loss_diagram["loss_diagram{} Dictionary"]
        tech["Technology Key"]
        define["define() Function"]
        new_baseline["new_baseline() Function"]
        add_loss_term["add_loss_term() Function"]
        add_gain_term["add_gain_term() Function"]
        
        loss_diagram --> tech
        tech --> define
        define --> new_baseline
        define --> add_loss_term
        define --> add_gain_term
    end
    
    subgraph "Loss Categories"
        irradiance["Irradiance Losses"]
        dc["DC Losses"]
        ac["AC Losses"]
        grid["Grid Losses"]
        
        new_baseline --> irradiance
        irradiance --> dc
        dc --> ac
        ac --> grid
    end
    
    subgraph "Loss Diagram Display"
        LossDiagObj["LossDiagramObject Class"]
        SetupFromCase["SetupFromCase() Method"]
        RenderDiagram["Render() Method"]
        
        loss_diagram --> LossDiagObj
        LossDiagObj --> SetupFromCase
        LossDiagObj --> RenderDiagram
    end
```

Sources: [deploy/runtime/lossdiag.lk:1-154](), [src/lossdiag.cpp:49-86]()

## Integration with SAM's Core Architecture

The configuration and financial models system integrates with SAM's overall architecture as follows:

```mermaid
graph TD
    subgraph "User Interface Layer"
        MainWindow["MainWindow"]
        CaseWindow["CaseWindow"]
        CaseTab["CaseTabWindow"]
        ConfigSelector["Configuration Selector"]
        InputPages["Input Pages"]
        ResultsViewer["Results Viewer"]
    end
    
    subgraph "Core Configuration & Financial System"
        StartupLK["startup.lk"]
        ConfigDef["Configuration Definitions"]
        FinModels["Financial Models"]
        MetricsLK["metrics.lk"]
        CashflowLK["cashflow.lk"]
        SpreadSheets["Financial Spreadsheets"]
    end
    
    subgraph "Simulation and Results"
        Case["Case Object"]
        VarTable["Variable Tables"]
        Simulation["Simulation"]
        Results["Results Data"]
        LossDiagram["Loss Diagrams"]
        Graphs["Auto Graphs"]
    end
    
    MainWindow --> CaseWindow
    CaseWindow --> CaseTab
    CaseTab --> ConfigSelector
    CaseTab --> InputPages
    CaseTab --> ResultsViewer
    
    StartupLK --> ConfigDef
    ConfigDef --> ConfigSelector
    ConfigDef --> FinModels
    FinModels --> MetricsLK
    FinModels --> CashflowLK
    FinModels --> SpreadSheets
    
    ConfigSelector --> Case
    InputPages --> VarTable
    VarTable --> Case
    Case --> Simulation
    Simulation --> Results
    Results --> ResultsViewer
    Results --> LossDiagram
    Results --> Graphs
    
    MetricsLK --> ResultsViewer
    CashflowLK --> ResultsViewer
    SpreadSheets --> Results
```

Sources: [deploy/runtime/startup.lk:1-20](), [deploy/runtime/metrics.lk:1-15](), [deploy/runtime/cashflow.lk:1-15](), [deploy/runtime/autographs.lk:1-15](), [deploy/runtime/lossdiag.lk:1-15]()

---

