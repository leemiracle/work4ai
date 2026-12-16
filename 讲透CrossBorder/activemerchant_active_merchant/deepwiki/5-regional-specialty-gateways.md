<!-- source: DeepWiki mcp.deepwiki.com · repo activemerchant/active_merchant · page 5 Regional & Specialty Gateways · fetched 2026-11-17 -->

# Regional & Specialty Gateways

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/active_merchant/billing/gateways/checkout_v2.rb](lib/active_merchant/billing/gateways/checkout_v2.rb)
- [lib/active_merchant/billing/gateways/d_local.rb](lib/active_merchant/billing/gateways/d_local.rb)
- [lib/active_merchant/billing/gateways/mercado_pago.rb](lib/active_merchant/billing/gateways/mercado_pago.rb)
- [lib/active_merchant/billing/gateways/orbital.rb](lib/active_merchant/billing/gateways/orbital.rb)
- [lib/active_merchant/billing/gateways/orbital/orbital_codes.rb](lib/active_merchant/billing/gateways/orbital/orbital_codes.rb)
- [lib/active_merchant/billing/gateways/xpay.rb](lib/active_merchant/billing/gateways/xpay.rb)
- [test/remote/gateways/remote_checkout_v2_test.rb](test/remote/gateways/remote_checkout_v2_test.rb)
- [test/remote/gateways/remote_d_local_test.rb](test/remote/gateways/remote_d_local_test.rb)
- [test/remote/gateways/remote_mercado_pago_test.rb](test/remote/gateways/remote_mercado_pago_test.rb)
- [test/remote/gateways/remote_orbital_test.rb](test/remote/gateways/remote_orbital_test.rb)
- [test/remote/gateways/remote_xpay_test.rb](test/remote/gateways/remote_xpay_test.rb)
- [test/unit/gateways/checkout_v2_test.rb](test/unit/gateways/checkout_v2_test.rb)
- [test/unit/gateways/d_local_test.rb](test/unit/gateways/d_local_test.rb)
- [test/unit/gateways/gateway_test.rb](test/unit/gateways/gateway_test.rb)
- [test/unit/gateways/mercado_pago_test.rb](test/unit/gateways/mercado_pago_test.rb)
- [test/unit/gateways/orbital_test.rb](test/unit/gateways/orbital_test.rb)
- [test/unit/gateways/xpay_test.rb](test/unit/gateways/xpay_test.rb)

</details>



This document covers payment gateways that serve specific geographic regions, emerging markets, or specialized payment use cases within the Active Merchant framework. These gateways typically target specific countries, regions, or market segments that are not fully served by the major global payment processors.

For information about the major global payment gateways like Stripe, Adyen, and Braintree, see [Major Payment Gateways](#4). For advanced payment features and security implementations, see [Advanced Features](#6).

## Gateway Classification and Architecture

Regional and specialty gateways in Active Merchant are organized into several categories based on their market focus and technical characteristics.

### Regional Gateway Categories

```mermaid
graph TB
    subgraph "Regional & Specialty Gateways"
        NA["North American Gateways"]
        EU["European Gateways"] 
        MR["Multi-Regional Gateways"]
        LG["Legacy Gateways"]
    end
    
    subgraph "North American Examples"
        NA --> Orbital["OrbitalGateway<br/>(Chase Paymentech)"]
        NA --> NMI["NMIGateway"]
        NA --> USAePay["UsaEPayGateway"]
    end
    
    subgraph "European Examples"
        EU --> CheckoutV2["CheckoutV2Gateway<br/>(Checkout.com)"]
        EU --> XPay["XpayGateway<br/>(Nexi Group)"]
        EU --> Credorax["CredoraxGateway"]
    end
    
    subgraph "Multi-Regional Examples"
        MR --> DLocal["DLocalGateway<br/>(Latin America + Asia)"]
        MR --> MercadoPago["MercadoPagoGateway<br/>(Latin America)"]
        MR --> Rapyd["RapydGateway"]
    end
    
    subgraph "Legacy Examples"
        LG --> Litle["LitleGateway<br/>(now Vantiv)"]
        LG --> PayeezyGateway["PayeezyGateway<br/>(First Data)"]
    end
```

**Regional Gateway Architecture Pattern**
```mermaid
classDiagram
    class Gateway {
        <<abstract>>
        +purchase(money, payment, options)
        +authorize(money, payment, options)
        +capture(money, authorization, options)
        +refund(money, authorization, options)
        +void(authorization, options)
        +supports_scrubbing()
        +scrub(transcript)
    }
    
    class OrbitalGateway {
        +API_VERSION: "9.5"
        +supported_countries: ["US", "CA"]
        +supported_cardtypes: [visa, master, amex, discover, diners_club, jcb]
        +default_currency: "CAD"
        +add_customer_profile()
        +supports_network_tokenization()
    }
    
    class CheckoutV2Gateway {
        +supported_countries: ["AD", "AE", "AR", ...]
        +supported_cardtypes: [visa, master, amex, diners_club, maestro, discover, jcb, mada]
        +default_currency: "USD"
        +store(payment_method, options)
        +verify_payment(authorization, options)
    }
    
    class DLocalGateway {
        +supported_countries: ["AR", "BD", "BO", "BR", "CL", ...]
        +supported_cardtypes: [visa, master, amex, discover, jcb, diners_club, maestro, naranja, cabal, elo]
        +default_currency: "USD"
        +supports_network_tokenization()
        +inquire(authorization, options)
    }
    
    class MercadoPagoGateway {
        +supported_countries: ["AR", "BR", "CL", "CO", "MX", "PE", "UY"]
        +supported_cardtypes: [visa, master, amex, elo, cabal, naranja, creditel]
        +money_format: :dollars
        +verify(credit_card, options)
    }
    
    Gateway <|-- OrbitalGateway
    Gateway <|-- CheckoutV2Gateway
    Gateway <|-- DLocalGateway
    Gateway <|-- MercadoPagoGateway
```

Sources: [lib/active_merchant/billing/gateways/orbital.rb:31-86](), [lib/active_merchant/billing/gateways/checkout_v2.rb:3-14](), [lib/active_merchant/billing/gateways/d_local.rb:3-12](), [lib/active_merchant/billing/gateways/mercado_pago.rb:3-11]()

## API Architecture Patterns

Regional gateways implement diverse API patterns depending on their target markets and technical heritage.

### API Communication Patterns

```mermaid
graph TB
    subgraph "XML-Based APIs"
        Orbital["OrbitalGateway"] --> XMLReq["XML Request Building"]
        XMLReq --> XMLHeaders["Custom Headers<br/>MIME-Version: 1.1<br/>Content-Type: application/PTI95"]
        XMLHeaders --> XMLPost["SSL POST to<br/>Chase Paymentech"]
    end
    
    subgraph "REST JSON APIs"
        CheckoutV2["CheckoutV2Gateway"] --> JSONReq["JSON Request Building"]
        DLocal["DLocalGateway"] --> JSONReq
        MercadoPago["MercadoPagoGateway"] --> JSONReq
        
        JSONReq --> RESTHeaders["REST Headers<br/>Content-Type: application/json<br/>Authorization: Bearer/X-Api-Key"]
        RESTHeaders --> RESTPost["SSL POST to<br/>Modern API Endpoints"]
    end
    
    subgraph "Multi-Step APIs"
        XPay["XpayGateway"] --> ValidationStep["3DS Validation"]
        ValidationStep --> PaymentStep["Payment Processing"]
        PaymentStep --> MultiResponse["MultiResponse.run"]
    end
    
    subgraph "Tokenization Workflows"
        MercadoPago --> TokenFlow["Card Token Creation"]
        TokenFlow --> PaymentFlow["Payment with Token"]
        PaymentFlow --> MultiResponseMP["MultiResponse.run"]
    end
```

Sources: [lib/active_merchant/billing/gateways/orbital.rb:37-44](), [lib/active_merchant/billing/gateways/checkout_v2.rb:110-130](), [lib/active_merchant/billing/gateways/d_local.rb:296-309](), [lib/active_merchant/billing/gateways/mercado_pago.rb:18-24]()

## Geographic Coverage and Specializations

### Orbital Gateway - North American Enterprise

The `OrbitalGateway` represents a sophisticated North American payment processor with extensive enterprise features.

| Feature | Implementation | Geographic Focus |
|---------|----------------|------------------|
| **Countries** | `['US', 'CA']` | North America only |
| **Currency** | `default_currency = 'CAD'` | Multi-currency support |
| **Industries** | `ECOMMERCE_TRANSACTION`, `RECURRING_PAYMENT_TRANSACTION`, `MAIL_ORDER_TELEPHONE_ORDER_TRANSACTION` | Enterprise B2B/B2C |
| **Payment Methods** | Credit cards, ACH/eCheck, Network tokens | Traditional + modern |
| **Auth Types** | IP authentication, Username/Password | Enterprise security |

**Orbital-Specific Features:**
- Customer Profile Management with `CREATE`, `RETRIEVE`, `UPDATE`, `DELETE` actions
- Level 2/3 processing for B2B transactions  
- ECP (Electronic Check Processing) with multiple authorization methods
- Managed billing for recurring payments

Sources: [lib/active_merchant/billing/gateways/orbital.rb:78-86](), [lib/active_merchant/billing/gateways/orbital.rb:89-120](), [lib/active_merchant/billing/gateways/orbital.rb:266-288]()

### Checkout.com V2 - European Multi-Regional

The `CheckoutV2Gateway` exemplifies a modern European gateway with global reach.

```mermaid
graph LR
    subgraph "CheckoutV2Gateway Coverage"
        EU["European Core<br/>GB, FR, DE, IT, ES"]
        MENA["MENA Region<br/>AE, SA, QA, OM"]
        APAC["Asia Pacific<br/>AU, SG, MY, HK, JP"]
        LATAM["Latin America<br/>BR, CL, AR, CO, MX"]
    end
    
    subgraph "Authentication Methods"
        SecretKey["Secret Key Auth"]
        OAuth["OAuth2 Client Credentials"]
    end
    
    subgraph "Payment Methods"
        Cards["Traditional Cards"]
        NetworkTokens["Network Tokenization<br/>VTS, MDES, Apple Pay, Google Pay"]
        Regional["Regional Cards<br/>Mada (Saudi Arabia)"]
    end
    
    EU --> SecretKey
    MENA --> OAuth
    APAC --> SecretKey
    LATAM --> OAuth
    
    Cards --> CheckoutAPI["Checkout.com API"]
    NetworkTokens --> CheckoutAPI
    Regional --> CheckoutAPI
```

**Key Checkout.com Features:**
- OAuth2 authentication with automatic token refresh
- Network tokenization for Apple Pay, Google Pay, VTS, MDES
- 3D Secure 2.0 with challenge indicators and exemptions
- Multi-currency processing with automatic rate handling

Sources: [lib/active_merchant/billing/gateways/checkout_v2.rb:9-14](), [lib/active_merchant/billing/gateways/checkout_v2.rb:16-23](), [lib/active_merchant/billing/gateways/checkout_v2.rb:292-344]()

### DLocal - Emerging Markets Specialist

The `DLocalGateway` focuses on emerging markets across Latin America, Asia, and Africa.

| Region | Countries | Local Payment Methods | Currency Support |
|--------|-----------|----------------------|------------------|
| **Latin America** | AR, BO, BR, CL, CO, CR, DO, EC, GT, MX, PA, PY, PE, SV, UY | Local cards (Naranja, Cabal, Elo) | Local currencies |
| **Asia** | BD, CN, IN, ID, JP, MY, PH, TH, VN | Local payment networks | Multi-currency |
| **Africa** | CM, EG, GH, KE, MA, NG, SN, TZ, UG, ZA | Mobile payments, local cards | Local currencies |
| **Europe** | TR | Local card networks | EUR, TRY |

**DLocal-Specific Features:**
- Document number requirements for compliance: `post[:payer][:document] = options[:document]`
- Address parsing for local formats: `parse_street(address)`, `parse_house_number(address)`
- Network tokenization with stored credential types: `SUBSCRIPTION`, `UNSCHEDULED_CARD_ON_FILE`, `CARD_ON_FILE`
- 3D Secure validation with regional variations

Sources: [lib/active_merchant/billing/gateways/d_local.rb:7-9](), [lib/active_merchant/billing/gateways/d_local.rb:125-140](), [lib/active_merchant/billing/gateways/d_local.rb:154-166](), [lib/active_merchant/billing/gateways/d_local.rb:198-204]()

### Mercado Pago - Latin American Leader

The `MercadoPagoGateway` implements a tokenization-first approach common in Latin American markets.

```mermaid
sequenceDiagram
    participant Client
    participant MercadoPago
    participant CardTokens["Card Tokens API"]
    participant Payments["Payments API"]
    
    Client->>MercadoPago: purchase(money, card, options)
    MercadoPago->>CardTokens: POST /card_tokens
    Note over CardTokens: Tokenize card with<br/>cardholder identification
    CardTokens-->>MercadoPago: token + cardholder data
    MercadoPago->>Payments: POST /payments with token
    Note over Payments: Process payment using<br/>pre-validated token
    Payments-->>MercadoPago: payment result
    MercadoPago-->>Client: MultiResponse with authorization
```

**Mercado Pago Specializations:**
- Mandatory cardholder identification: `cardholder_identification_type`, `cardholder_identification_number`
- Regional card brands: Elo, Cabal, Naranja, Creditel, Patagonia 365, Tarjeta Sol
- Installment payments: `post[:installments] = options[:installments] ? options[:installments].to_i : 1`
- Tax handling for Brazilian/Colombian markets: `add_taxes(post, options)`

Sources: [lib/active_merchant/billing/gateways/mercado_pago.rb:18-24](), [lib/active_merchant/billing/gateways/mercado_pago.rb:82-96](), [lib/active_merchant/billing/gateways/mercado_pago.rb:225-235]()

## Implementation Patterns and Best Practices

### Error Handling and Response Processing

Regional gateways implement diverse success criteria and error handling patterns.

```mermaid
graph TB
    subgraph "Success Determination Patterns"
        OrbitalSuccess["Orbital: APPROVED codes<br/>['00', '08', '11', '24', ...]"]
        CheckoutSuccess["Checkout: HTTP 2xx + 'Succeeded'"]
        DLocalSuccess["DLocal: status_code in<br/>['100', '200', '400', '600', '700']"]
        MercadoSuccess["Mercado Pago: status 'accredited'"]
    end
    
    subgraph "Error Code Mapping"
        StandardError["Gateway::STANDARD_ERROR_CODE"]
        CustomError["Gateway-specific error codes"]
        RegionalError["Regional compliance errors"]
    end
    
    subgraph "Response Building"
        ResponseObj["Response.new()"]
        Authorization["authorization_from(response)"]
        NetworkTxId["network_transaction_id_from(response)"]
        ErrorCode["error_code_from(response)"]
    end
    
    OrbitalSuccess --> ResponseObj
    CheckoutSuccess --> ResponseObj
    DLocalSuccess --> ResponseObj
    MercadoSuccess --> ResponseObj
    
    StandardError --> ErrorCode
    CustomError --> ErrorCode
    RegionalError --> ErrorCode
    
    ResponseObj --> Authorization
    ResponseObj --> NetworkTxId
    ResponseObj --> ErrorCode
```

Sources: [lib/active_merchant/billing/gateways/orbital.rb:49-68](), [lib/active_merchant/billing/gateways/d_local.rb:244-252](), [lib/active_merchant/billing/gateways/mercado_pago.rb:313-329]()

### Security and Compliance Features

Regional gateways must handle diverse security requirements and compliance frameworks.

| Gateway | Scrubbing Implementation | Security Features | Compliance |
|---------|-------------------------|-------------------|------------|
| **Orbital** | XML field scrubbing: `<AccountNum>`, `<CardSecVal>`, `<MerchantID>` | IP authentication, Username/Password | PCI DSS |
| **Checkout.com** | JSON field scrubbing: `"number"`, `"cvv"`, `"cryptogram"` | OAuth2, API keys | PCI DSS, 3D Secure 2.0 |
| **DLocal** | Header/JSON scrubbing: `X-Trans-Key`, card fields | HMAC signatures | Regional KYC/AML |
| **Mercado Pago** | Access token and card field scrubbing | Bearer token authentication | Regional compliance |

**Example Scrubbing Implementation:**
```ruby
# Orbital XML scrubbing
transcript.gsub(%r((<AccountNum>).+(</AccountNum>)), '\1[FILTERED]\2')

# Checkout.com JSON scrubbing  
transcript.gsub(/("number\\":\\")\d+/, '\1[FILTERED]')

# DLocal header scrubbing
transcript.gsub(%r((X-Trans-Key: )\w+), '\1[FILTERED]')
```

Sources: [lib/active_merchant/billing/gateways/orbital.rb:298-312](), [lib/active_merchant/billing/gateways/checkout_v2.rb:98-107](), [lib/active_merchant/billing/gateways/d_local.rb:77-82]()

## Testing and Development Considerations

Regional gateways require specialized testing approaches due to their geographic and regulatory constraints.

### Test Infrastructure Patterns

```mermaid
graph TB
    subgraph "Test Data Requirements"
        OrbitalTest["Orbital: Salem vs Tampa MIDs<br/>IP whitelist requirements"]
        CheckoutTest["Checkout.com: Sandbox API<br/>OAuth test credentials"]
        DLocalTest["DLocal: Country-specific<br/>document requirements"]
        MercadoTest["Mercado Pago: Regional test cards<br/>Identification numbers"]
    end
    
    subgraph "Remote Test Challenges"
        IPRestriction["IP Restrictions"]
        RegionalCards["Regional Test Cards"]
        DocumentValidation["Document Validation"]
        CurrencyHandling["Multi-Currency Testing"]
    end
    
    subgraph "Test Categories"
        UnitTests["Unit Tests with CommStub"]
        RemoteTests["Remote API Integration"]
        ComplianceTests["Regulatory Compliance"]
        CertificationTests["Gateway Certification"]
    end
    
    OrbitalTest --> IPRestriction
    CheckoutTest --> RegionalCards
    DLocalTest --> DocumentValidation
    MercadoTest --> CurrencyHandling
    
    IPRestriction --> RemoteTests
    RegionalCards --> RemoteTests
    DocumentValidation --> ComplianceTests
    CurrencyHandling --> CertificationTests
```

Sources: [test/remote/gateways/remote_orbital_test.rb:1-50](), [test/remote/gateways/remote_checkout_v2_test.rb:1-50](), [test/remote/gateways/remote_d_local_test.rb:1-50](), [test/remote/gateways/remote_mercado_pago_test.rb:1-50]()

Regional and specialty gateways provide essential coverage for markets not fully served by major global processors, implementing diverse API patterns, security requirements, and compliance frameworks tailored to their specific geographic and regulatory environments.

---

