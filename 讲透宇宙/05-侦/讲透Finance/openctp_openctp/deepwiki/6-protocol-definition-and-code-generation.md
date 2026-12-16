<!-- source: DeepWiki mcp.deepwiki.com · repo openctp/openctp · page 6 Protocol Definition and Code Generation · fetched 2026-11-12 -->

# Protocol Definition and Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/FTD-XML/README.md](tools/FTD-XML/README.md)
- [tools/FTD-XML/ctp-6.6.7.xml](tools/FTD-XML/ctp-6.6.7.xml)

</details>



This document describes the FTD-XML system, which serves as the meta-programming foundation for openctp. The FTD-XML system defines the entire CTP trading protocol in a structured XML format and generates the CTPAPI headers, data structures, and interface definitions through template-based code generation.

**Scope**: This page covers the protocol definition format, XML schema structure, package and field definitions, and the code generation pipeline. For information about how to use the generated CTPAPI interface in applications, see [CTPAPI Standard Interface](#2.1). For details on building language bindings from the generated headers, see [Build System and Compilation](#3.2).

## FTD Protocol Overview

The FTD (Futures Trading Data) protocol is the communication protocol used by the Shanghai Futures Exchange and CTP counter systems. The protocol defines a message-based communication model where all interactions between clients and trading systems are structured as typed packages containing specific data fields.

The openctp project maintains XML definitions for multiple CTP API versions (6.3.15 through 6.7.11), allowing the entire API surface to be regenerated, versioned, and extended systematically. This approach ensures consistency across adapters, language bindings, and documentation.

**Sources**: [tools/FTD-XML/README.md:1-8]()

### Protocol Communication Model

```mermaid
graph TB
    subgraph "Client Application"
        APP["Client Code"]
        API_SEND["CThostFtdcTraderApi::ReqXxx()"]
        API_RECV["CThostFtdcTraderSpi::OnRspXxx()"]
    end
    
    subgraph "FTD Protocol Messages"
        REQ["Request Package<br/>ReqAuthenticate<br/>ReqUserLogin<br/>ReqOrderInsert"]
        RSP["Response Package<br/>RspAuthenticate<br/>RspUserLogin<br/>RspOrderInsert"]
        RTN["Notification Package<br/>RtnOrder<br/>RtnTrade"]
        ERR["Error Package<br/>ErrRtnOrderInsert<br/>RspError"]
    end
    
    subgraph "Trading System"
        FRONT["CTP Front-End Server"]
    end
    
    APP --> API_SEND
    API_SEND --> REQ
    REQ --> FRONT
    
    FRONT --> RSP
    FRONT --> RTN
    FRONT --> ERR
    
    RSP --> API_RECV
    RTN --> API_RECV
    ERR --> API_RECV
    API_RECV --> APP
```

**Sources**: [tools/FTD-XML/ctp-6.6.7.xml:1-746]()

## XML Schema Structure

The FTD protocol is defined in a hierarchical XML document with two primary sections: `<packages>` and `<fields>`. The root element contains metadata and version information.

### Document Structure

```mermaid
graph TB
    ROOT["&lt;FTD&gt;<br/>Root Element<br/>author='openctp'<br/>version='1'"]
    
    PACKAGES["&lt;packages&gt;<br/>Message Type Definitions<br/>196+ package definitions"]
    
    FIELDS["&lt;fields&gt;<br/>Data Structure Definitions<br/>500+ field definitions"]
    
    PKG_ITEM["&lt;package&gt;<br/>name='ReqAuthenticate'<br/>comment='客户端认证请求'"]
    
    PKG_FIELD["&lt;field&gt;<br/>name='ReqAuthenticate'<br/>(references field definition)"]
    
    FIELD_DEF["&lt;fieldDefine&gt;<br/>name='ReqAuthenticate'<br/>comment='客户端认证请求'"]
    
    ITEM["&lt;item&gt;<br/>name='BrokerID'<br/>type='BrokerID'<br/>description='经纪公司代码'"]
    
    ROOT --> PACKAGES
    ROOT --> FIELDS
    
    PACKAGES --> PKG_ITEM
    PKG_ITEM --> PKG_FIELD
    
    FIELDS --> FIELD_DEF
    FIELD_DEF --> ITEM
    
    PKG_FIELD -.->|"References"| FIELD_DEF
```

The XML structure creates a clean separation between message packaging (what messages exist) and data structures (what fields those messages contain). This allows field definitions to be reused across multiple package types.

**Sources**: [tools/FTD-XML/ctp-6.6.7.xml:1-10](), [tools/FTD-XML/ctp-6.6.7.xml:747-804]()

### Package Element Structure

Each package element defines a message type in the protocol:

| Attribute | Purpose | Example |
|-----------|---------|---------|
| `name` | Package type identifier | `ReqAuthenticate` |
| `comment` | Chinese description | `客户端认证请求` |

Each package contains one or more `<field>` child elements that reference field definitions by name:

[tools/FTD-XML/ctp-6.6.7.xml:4-10]()

**Sources**: [tools/FTD-XML/ctp-6.6.7.xml:4-46]()

### Field Definition Structure

Field definitions specify the actual data structures with their constituent members:

| Element | Attribute | Purpose | Example |
|---------|-----------|---------|---------|
| `<fieldDefine>` | `name` | Structure identifier | `ReqAuthenticate` |
| | `comment` | Structure description | `客户端认证请求` |
| `<item>` | `name` | Field member name | `BrokerID` |
| | `type` | Data type | `BrokerID` |
| | `description` | Field description | `经纪公司代码` |

Example field definition:

[tools/FTD-XML/ctp-6.6.7.xml:791-797]()

This defines a C structure `CThostFtdcReqAuthenticateField` with five members, each having a specific data type.

**Sources**: [tools/FTD-XML/ctp-6.6.7.xml:747-1000]()

## Package Types and Naming Conventions

The FTD protocol uses a systematic naming convention to categorize message types by their communication direction and purpose:

### Package Type Categories

```mermaid
graph LR
    subgraph "Client to Server"
        REQ["Req* Packages<br/>Request messages<br/>ReqAuthenticate<br/>ReqUserLogin<br/>ReqOrderInsert<br/>ReqQryInstrument"]
    end
    
    subgraph "Server to Client"
        RSP["Rsp* Packages<br/>Direct responses<br/>RspAuthenticate<br/>RspUserLogin<br/>RspOrderInsert"]
        
        RTN["Rtn* Packages<br/>Asynchronous notifications<br/>RtnOrder<br/>RtnTrade<br/>RtnInstrumentStatus"]
        
        ERRRTN["ErrRtn* Packages<br/>Error notifications<br/>ErrRtnOrderInsert<br/>ErrRtnOrderAction"]
    end
    
    QUERY["ReqQry* / RspQry*<br/>Query operations<br/>ReqQryInstrument<br/>RspQryInstrument"]
    
    REQ --> RSP
    REQ --> ERRRTN
    
    REQ -.->|"Triggers"| RTN
    
    REQ --> QUERY
```

### Package Type Mapping Table

| Prefix | Direction | Purpose | API Method Pattern | Count |
|--------|-----------|---------|-------------------|-------|
| `Req*` | Client → Server | Action requests | `ReqXxx(CThostFtdcXxxField*)` | 60+ |
| `Rsp*` | Server → Client | Synchronous responses | `OnRspXxx(CThostFtdcXxxField*, CThostFtdcRspInfoField*)` | 60+ |
| `Rtn*` | Server → Client | Asynchronous notifications | `OnRtnXxx(CThostFtdcXxxField*)` | 20+ |
| `ErrRtn*` | Server → Client | Error notifications | `OnErrRtnXxx(CThostFtdcXxxField*, CThostFtdcRspInfoField*)` | 10+ |
| `ReqQry*` | Client → Server | Query requests | `ReqQryXxx(CThostFtdcQryXxxField*)` | 40+ |
| `RspQry*` | Server → Client | Query responses | `OnRspQryXxx(CThostFtdcXxxField*, CThostFtdcRspInfoField*)` | 40+ |

### Example Package Sequences

**Authentication Flow**:
- Request: [tools/FTD-XML/ctp-6.6.7.xml:4-6]() - `ReqAuthenticate`
- Response: [tools/FTD-XML/ctp-6.6.7.xml:7-10]() - `RspAuthenticate` (includes `RspInfo`)

**Order Submission Flow**:
- Request: [tools/FTD-XML/ctp-6.6.7.xml:69-71]() - `ReqOrderInsert`
- Success Response: [tools/FTD-XML/ctp-6.6.7.xml:72-75]() - `RspOrderInsert`
- Error Response: [tools/FTD-XML/ctp-6.6.7.xml:610-613]() - `ErrRtnOrderInsert`
- Notification: [tools/FTD-XML/ctp-6.6.7.xml:604-606]() - `RtnOrder` (order status updates)
- Notification: [tools/FTD-XML/ctp-6.6.7.xml:607-609]() - `RtnTrade` (trade confirmation)

**Query Flow**:
- Request: [tools/FTD-XML/ctp-6.6.7.xml:258-260]() - `ReqQryInstrument`
- Response: [tools/FTD-XML/ctp-6.6.7.xml:261-264]() - `RspQryInstrument` (may return multiple records)

**Sources**: [tools/FTD-XML/ctp-6.6.7.xml:3-746]()

## Field Definitions and Data Types

Field definitions specify the actual C structures that hold protocol data. Each field definition maps to a C struct in the generated code.

### Common Field Definition Patterns

```mermaid
graph TB
    subgraph "Authentication Fields"
        REQ_AUTH["ReqAuthenticate<br/>BrokerID<br/>UserID<br/>UserProductInfo<br/>AuthCode<br/>AppID"]
        
        RSP_AUTH["RspAuthenticate<br/>BrokerID<br/>UserID<br/>UserProductInfo<br/>AppID<br/>AppType"]
    end
    
    subgraph "Login Fields"
        REQ_LOGIN["ReqUserLogin<br/>BrokerID<br/>UserID<br/>Password<br/>UserProductInfo<br/>MacAddress"]
        
        RSP_LOGIN["RspUserLogin<br/>TradingDay<br/>LoginTime<br/>FrontID<br/>SessionID<br/>MaxOrderRef"]
    end
    
    subgraph "Order Input Fields"
        INPUT_ORDER["InputOrder<br/>BrokerID<br/>InvestorID<br/>InstrumentID<br/>OrderRef<br/>Direction<br/>CombOffsetFlag<br/>LimitPrice<br/>VolumeTotalOriginal"]
    end
    
    subgraph "Common Fields"
        RSP_INFO["RspInfo<br/>ErrorID<br/>ErrorMsg"]
    end
    
    REQ_AUTH --> RSP_INFO
    REQ_LOGIN --> RSP_INFO
    INPUT_ORDER --> RSP_INFO
```

### Field Definition Examples

**Simple Request Field** [tools/FTD-XML/ctp-6.6.7.xml:791-797]():
```xml
<fieldDefine name="ReqAuthenticate" comment="客户端认证请求">
  <item name="BrokerID" type="BrokerID" description="经纪公司代码"/>
  <item name="UserID" type="UserID" description="用户代码"/>
  <item name="UserProductInfo" type="ProductInfo" description="用户端产品信息"/>
  <item name="AuthCode" type="AuthCode" description="认证码"/>
  <item name="AppID" type="AppID" description="App代码"/>
</fieldDefine>
```

**Complex Order Field** [tools/FTD-XML/ctp-6.6.7.xml:1400-1433]():
Contains 33 items including trading parameters, risk controls, and routing information. This generates `CThostFtdcInputOrderField` structure.

**Response Info Field** [tools/FTD-XML/ctp-6.6.7.xml:913-916]():
```xml
<fieldDefine name="RspInfo" comment="响应信息">
  <item name="ErrorID" type="ErrorID" description="错误代码"/>
  <item name="ErrorMsg" type="ErrorMsg" description="错误信息"/>
</fieldDefine>
```

This ubiquitous structure appears in almost all response and error packages.

### Data Type System

The XML uses typed fields where types are defined elsewhere in the system. Common data types include:

| Type | C Type | Size | Usage |
|------|--------|------|-------|
| `BrokerID` | `char[]` | 11 bytes | Broker identification |
| `UserID` | `char[]` | 16 bytes | User identification |
| `InstrumentID` | `char[]` | 31 bytes | Contract code |
| `OrderRef` | `char[]` | 13 bytes | Order reference |
| `Price` | `double` | 8 bytes | Price values |
| `Volume` | `int` | 4 bytes | Quantity |
| `Date` | `char[]` | 9 bytes | YYYYMMDD format |
| `Time` | `char[]` | 9 bytes | HH:MM:SS format |
| `Direction` | `char` | 1 byte | Buy/Sell direction |
| `OffsetFlag` | `char` | 1 byte | Open/Close flag |

**Sources**: [tools/FTD-XML/ctp-6.6.7.xml:747-1750]()

## Code Generation Pipeline

The FTD-XML system uses Jinja2 template engine to generate C++ code from XML definitions. This meta-programming approach ensures consistency and allows systematic API evolution.

### Generation Architecture

```mermaid
graph TB
    subgraph "Source Artifacts"
        XML["ctp-6.6.7.xml<br/>Protocol Definition<br/>196 packages<br/>500+ fields"]
    end
    
    subgraph "Template System"
        JINJA["Jinja2 Template Engine"]
        
        TEMPLATES["Code Templates<br/>header_template.j2<br/>struct_template.j2<br/>api_template.j2"]
    end
    
    subgraph "Parsing & Processing"
        PARSER["XML Parser<br/>xml.etree.ElementTree"]
        
        MODEL["Data Model<br/>packages[]<br/>fields[]<br/>types{}"]
    end
    
    subgraph "Generated Output"
        TRADER_H["ThostFtdcTraderApi.h<br/>API class definitions<br/>Request methods"]
        
        MD_H["ThostFtdcMdApi.h<br/>Market data API"]
        
        STRUCT_H["ThostFtdcUserApiStruct.h<br/>All field structures<br/>CThostFtdc*Field"]
        
        DATATYPE_H["ThostFtdcUserApiDataType.h<br/>Type definitions<br/>Enumerations"]
    end
    
    XML --> PARSER
    PARSER --> MODEL
    
    MODEL --> JINJA
    TEMPLATES --> JINJA
    
    JINJA --> TRADER_H
    JINJA --> MD_H
    JINJA --> STRUCT_H
    JINJA --> DATATYPE_H
```

### Generation Process Flow

The code generation follows this sequence:

1. **Parse XML**: Extract package and field definitions into data structures
2. **Build Model**: Organize data into packages, fields, and type mappings
3. **Apply Templates**: Render each template with the data model
4. **Generate Headers**: Output C++ header files with complete API definitions

**Example Generation Script** [tools/FTD-XML/README.md:11-35]():

```python
import xml.etree.ElementTree as ET
from jinja2 import Template

# 1. Parse XML
tree = ET.parse("ctp-6.6.7.xml")
root = tree.getroot()

packages = []
for pkg in root.find("packages").findall("package"):
    packages.append(pkg.attrib["name"])

# 2. Jinja2 Template
template_str = """
{% for name in packages %}
{{ name }}
{% endfor %}
"""

template = Template(template_str)

# 3. Render Output
output = template.render(packages=packages)
print(output)
```

This basic example extracts all package names. Production templates are more sophisticated, generating:
- C++ class method declarations
- Structure definitions with member variables
- Callback interface definitions (SPI classes)
- Enumeration types and constants

**Sources**: [tools/FTD-XML/README.md:1-36]()

### Generated Code Structure

```mermaid
graph TB
    subgraph "Generated API Classes"
        TRADER_API["CThostFtdcTraderApi<br/>(Abstract Base Class)"]
        TRADER_SPI["CThostFtdcTraderSpi<br/>(Callback Interface)"]
        
        MD_API["CThostFtdcMdApi<br/>(Abstract Base Class)"]
        MD_SPI["CThostFtdcMdSpi<br/>(Callback Interface)"]
    end
    
    subgraph "Request Methods (Generated from Req* packages)"
        REQ_AUTH["virtual int ReqAuthenticate(<br/>  CThostFtdcReqAuthenticateField*,<br/>  int nRequestID)"]
        
        REQ_LOGIN["virtual int ReqUserLogin(<br/>  CThostFtdcReqUserLoginField*,<br/>  int nRequestID)"]
        
        REQ_ORDER["virtual int ReqOrderInsert(<br/>  CThostFtdcInputOrderField*,<br/>  int nRequestID)"]
        
        REQ_QRY["virtual int ReqQryInstrument(<br/>  CThostFtdcQryInstrumentField*,<br/>  int nRequestID)"]
    end
    
    subgraph "Callback Methods (Generated from Rsp*/Rtn*/ErrRtn* packages)"
        ON_RSP_AUTH["virtual void OnRspAuthenticate(<br/>  CThostFtdcRspAuthenticateField*,<br/>  CThostFtdcRspInfoField*,<br/>  int nRequestID,<br/>  bool bIsLast)"]
        
        ON_RTN_ORDER["virtual void OnRtnOrder(<br/>  CThostFtdcOrderField*)"]
        
        ON_ERR["virtual void OnErrRtnOrderInsert(<br/>  CThostFtdcInputOrderField*,<br/>  CThostFtdcRspInfoField*)"]
    end
    
    subgraph "Data Structures (Generated from field definitions)"
        STRUCT_REQ["CThostFtdcReqAuthenticateField<br/>char BrokerID[11]<br/>char UserID[16]<br/>char AuthCode[17]<br/>char AppID[33]"]
        
        STRUCT_ORDER["CThostFtdcInputOrderField<br/>33 member variables"]
        
        STRUCT_RSP["CThostFtdcRspInfoField<br/>int ErrorID<br/>char ErrorMsg[81]"]
    end
    
    TRADER_API --> REQ_AUTH
    TRADER_API --> REQ_LOGIN
    TRADER_API --> REQ_ORDER
    TRADER_API --> REQ_QRY
    
    TRADER_SPI --> ON_RSP_AUTH
    TRADER_SPI --> ON_RTN_ORDER
    TRADER_SPI --> ON_ERR
    
    REQ_AUTH -.->|"Uses"| STRUCT_REQ
    REQ_ORDER -.->|"Uses"| STRUCT_ORDER
    
    ON_RSP_AUTH -.->|"Uses"| STRUCT_REQ
    ON_RSP_AUTH -.->|"Uses"| STRUCT_RSP
    ON_ERR -.->|"Uses"| STRUCT_ORDER
    ON_ERR -.->|"Uses"| STRUCT_RSP
```

### Template Processing Rules

Templates follow these conventions when generating from XML:

| XML Package Type | Generates | Pattern |
|------------------|-----------|---------|
| `Req*` → `ReqXxx` | Request method | `virtual int ReqXxx(CThostFtdcXxxField* pReq, int nRequestID)` |
| `Rsp*` → `RspXxx` | Response callback | `virtual void OnRspXxx(CThostFtdcXxxField* pRsp, CThostFtdcRspInfoField* pRspInfo, int nRequestID, bool bIsLast)` |
| `Rtn*` → `RtnXxx` | Notification callback | `virtual void OnRtnXxx(CThostFtdcXxxField* pData)` |
| `ErrRtn*` → `ErrRtnXxx` | Error callback | `virtual void OnErrRtnXxx(CThostFtdcXxxField* pData, CThostFtdcRspInfoField* pRspInfo)` |

**Field to Struct Naming**:
- Field name `InputOrder` generates struct `CThostFtdcInputOrderField`
- Field name `RspInfo` generates struct `CThostFtdcRspInfoField`

**Sources**: [tools/FTD-XML/README.md:3-6]()

## Usage and Extension

The FTD-XML system can be used by developers to:

### 1. Understanding the Protocol

Examine the XML to understand available operations:

```python
# List all authentication-related packages
import xml.etree.ElementTree as ET

tree = ET.parse("ctp-6.6.7.xml")
root = tree.getroot()

for pkg in root.find("packages").findall("package"):
    name = pkg.attrib["name"]
    if "Auth" in name:
        comment = pkg.attrib["comment"]
        print(f"{name}: {comment}")
```

This reveals:
- `ReqAuthenticate`: 客户端认证请求
- `RspAuthenticate`: 客户端认证响应
- `ReqUserAuthMethod`: 查询用户当前支持的认证模式
- `RspUserAuthMethod`: 查询用户当前支持的认证模式的回复

### 2. Generating Custom Code

Use the XML as input to custom generators:

```python
from jinja2 import Template

# Generate Python wrapper function names
template = Template("""
# Auto-generated Python wrapper
{% for pkg in packages %}
{% if pkg.startswith('Req') %}
def {{ pkg | lower }}(self, request_dict):
    \"\"\"{{ comments[pkg] }}\"\"\"
    field = self._dict_to_field('{{ pkg }}', request_dict)
    return self.api.{{ pkg }}(field, self._get_request_id())
{% endif %}
{% endfor %}
""")
```

### 3. Creating Custom Adapters

When implementing adapters for other broker systems, the XML defines the complete interface contract that must be mapped:

**Adapter Implementation Checklist**:
- Map each `Req*` package to broker's equivalent request
- Translate broker responses to appropriate `Rsp*` structures
- Convert broker push notifications to `Rtn*` callbacks
- Handle error cases with `ErrRtn*` packages

### 4. Version Comparison

Compare XML files across versions to identify API changes:

```python
# Identify new packages in version 6.6.7 vs 6.6.5
old_packages = parse_packages("ctp-6.6.5.xml")
new_packages = parse_packages("ctp-6.6.7.xml")

added = set(new_packages) - set(old_packages)
removed = set(old_packages) - set(new_packages)

print(f"Added: {added}")
print(f"Removed: {removed}")
```

### 5. Documentation Generation

Generate comprehensive API documentation directly from the XML:

```python
# Generate markdown documentation
for field in fields:
    print(f"## {field['name']}")
    print(f"**Description**: {field['comment']}\n")
    print("| Field | Type | Description |")
    print("|-------|------|-------------|")
    for item in field['items']:
        print(f"| {item['name']} | {item['type']} | {item['description']} |")
```

### XML Download and Versioning

The openctp project maintains XML definitions for all CTP API versions. These can be downloaded from the official openctp website at http://openctp.cn/CTPAPI.html, providing access to:

- CTPAPI 6.3.15 through 6.7.11 definitions
- Historical API versions for backward compatibility
- Custom protocol extensions
- Adapter-specific protocol variations

**Sources**: [tools/FTD-XML/README.md:7-8]()

## Benefits of XML-Based Protocol Definition

The FTD-XML approach provides several advantages over hand-written interface definitions:

| Benefit | Description |
|---------|-------------|
| **Consistency** | All API methods, callbacks, and structures follow identical patterns |
| **Versioning** | Complete API history tracked in XML, enabling diff analysis and migration tools |
| **Multi-Language** | Single source of truth generates bindings for C++, Python, Java, Go, Rust, C# |
| **Maintenance** | Adding new operations requires only XML updates, not manual code changes |
| **Documentation** | Chinese descriptions embedded in XML can generate localized docs automatically |
| **Validation** | Schema-based validation ensures protocol correctness before code generation |
| **Adapter Development** | Clear contract specification simplifies broker adapter implementation |

This meta-programming foundation is why openctp can support 13+ broker systems through adapters while maintaining a single, consistent interface for client applications.

**Sources**: [tools/FTD-XML/README.md:1-8](), [tools/FTD-XML/ctp-6.6.7.xml:1-10]()

---

