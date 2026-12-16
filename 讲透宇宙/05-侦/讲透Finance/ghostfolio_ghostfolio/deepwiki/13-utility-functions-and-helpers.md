<!-- source: DeepWiki mcp.deepwiki.com · repo ghostfolio/ghostfolio · page 13 Utility Functions and Helpers · fetched 2026-11-12 -->

# Utility Functions and Helpers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/project.json](apps/api/project.json)
- [apps/api/src/app/portfolio/calculator/roai/portfolio-calculator-baln-buy-and-buy.spec.ts](apps/api/src/app/portfolio/calculator/roai/portfolio-calculator-baln-buy-and-buy.spec.ts)
- [apps/api/src/app/portfolio/calculator/roai/portfolio-calculator-baln-buy-and-sell-in-two-activities.spec.ts](apps/api/src/app/portfolio/calculator/roai/portfolio-calculator-baln-buy-and-sell-in-two-activities.spec.ts)
- [apps/api/src/app/portfolio/calculator/roai/portfolio-calculator-baln-buy-and-sell.spec.ts](apps/api/src/app/portfolio/calculator/roai/portfolio-calculator-baln-buy-and-sell.spec.ts)
- [apps/api/src/app/portfolio/calculator/roai/portfolio-calculator-baln-buy.spec.ts](apps/api/src/app/portfolio/calculator/roai/portfolio-calculator-baln-buy.spec.ts)
- [apps/api/src/app/portfolio/calculator/roai/portfolio-calculator-btceur.spec.ts](apps/api/src/app/portfolio/calculator/roai/portfolio-calculator-btceur.spec.ts)
- [apps/api/src/app/portfolio/calculator/roai/portfolio-calculator-btcusd-buy-and-sell-partially.spec.ts](apps/api/src/app/portfolio/calculator/roai/portfolio-calculator-btcusd-buy-and-sell-partially.spec.ts)
- [apps/api/src/app/portfolio/calculator/roai/portfolio-calculator-btcusd.spec.ts](apps/api/src/app/portfolio/calculator/roai/portfolio-calculator-btcusd.spec.ts)
- [apps/api/src/app/portfolio/calculator/roai/portfolio-calculator-googl-buy.spec.ts](apps/api/src/app/portfolio/calculator/roai/portfolio-calculator-googl-buy.spec.ts)
- [apps/api/src/app/portfolio/calculator/roai/portfolio-calculator-msft-buy-with-dividend.spec.ts](apps/api/src/app/portfolio/calculator/roai/portfolio-calculator-msft-buy-with-dividend.spec.ts)
- [apps/api/src/app/portfolio/calculator/roai/portfolio-calculator-novn-buy-and-sell-partially.spec.ts](apps/api/src/app/portfolio/calculator/roai/portfolio-calculator-novn-buy-and-sell-partially.spec.ts)
- [apps/api/src/app/portfolio/calculator/roai/portfolio-calculator-novn-buy-and-sell.spec.ts](apps/api/src/app/portfolio/calculator/roai/portfolio-calculator-novn-buy-and-sell.spec.ts)
- [apps/api/src/app/portfolio/calculator/roai/portfolio-calculator-valuable.spec.ts](apps/api/src/app/portfolio/calculator/roai/portfolio-calculator-valuable.spec.ts)
- [apps/api/src/helper/object.helper.ts](apps/api/src/helper/object.helper.ts)
- [apps/client/project.json](apps/client/project.json)
- [apps/client/src/app/pages/features/features-page.html](apps/client/src/app/pages/features/features-page.html)
- [apps/client/tsconfig.json](apps/client/tsconfig.json)
- [libs/common/eslint.config.cjs](libs/common/eslint.config.cjs)
- [libs/common/project.json](libs/common/project.json)
- [libs/common/src/lib/class-transformer.ts](libs/common/src/lib/class-transformer.ts)
- [libs/common/src/lib/dtos/create-asset-profile.dto.ts](libs/common/src/lib/dtos/create-asset-profile.dto.ts)
- [libs/common/src/lib/helper.ts](libs/common/src/lib/helper.ts)
- [libs/common/src/lib/interfaces/responses/export-response.interface.ts](libs/common/src/lib/interfaces/responses/export-response.interface.ts)
- [libs/common/src/lib/routes/interfaces/internal-route.interface.ts](libs/common/src/lib/routes/interfaces/internal-route.interface.ts)
- [libs/common/src/lib/utils/form.util.ts](libs/common/src/lib/utils/form.util.ts)
- [libs/common/src/lib/utils/index.ts](libs/common/src/lib/utils/index.ts)
- [libs/common/src/lib/validators/is-currency-code.ts](libs/common/src/lib/validators/is-currency-code.ts)
- [libs/common/tsconfig.json](libs/common/tsconfig.json)
- [libs/ui/project.json](libs/ui/project.json)
- [libs/ui/src/lib/no-transactions-info/no-transactions-info.component.html](libs/ui/src/lib/no-transactions-info/no-transactions-info.component.html)
- [libs/ui/src/lib/no-transactions-info/no-transactions-info.component.scss](libs/ui/src/lib/no-transactions-info/no-transactions-info.component.scss)
- [libs/ui/src/lib/no-transactions-info/no-transactions-info.component.ts](libs/ui/src/lib/no-transactions-info/no-transactions-info.component.ts)
- [libs/ui/src/lib/shared/abstract-mat-form-field.ts](libs/ui/src/lib/shared/abstract-mat-form-field.ts)
- [libs/ui/tsconfig.json](libs/ui/tsconfig.json)
- [test/import/ok/500-activities.json](test/import/ok/500-activities.json)
- [test/import/ok/derived-currency.json](test/import/ok/derived-currency.json)
- [test/import/ok/penthouse-apartment.json](test/import/ok/penthouse-apartment.json)
- [test/import/ok/sample.json](test/import/ok/sample.json)
- [test/import/ok/vti-buy-long-history.json](test/import/ok/vti-buy-long-history.json)
- [test/import/ok/without-accounts.json](test/import/ok/without-accounts.json)
- [tsconfig.base.json](tsconfig.base.json)

</details>



## Purpose and Scope

This document covers the common utility functions, helper methods, and shared type definitions used throughout the Ghostfolio codebase. These utilities provide reusable functionality for date/time handling, number formatting, currency operations, data transformation, and UI display logic.

For information about configuration and environment variables, see [Configuration System](#10). For details about data provider architecture and market data processing, see [Data Acquisition System](#5).

**Sources:** [libs/common/src/lib/helper.ts]()

---

## Overview of Utility Modules

The utility layer provides cross-cutting functionality used by both frontend and backend components. The primary utility file is located at [libs/common/src/lib/helper.ts]() and contains over 40 exported functions organized into functional categories.

### Utility Function Categories

```mermaid
graph TB
    HelperLib["libs/common/src/lib/helper.ts<br/>Main Utility Library"]
    
    subgraph "Date & Time"
        DateUtils["Date Utilities"]
        parseDate["parseDate()"]
        getToday["getToday()"]
        getYesterday["getYesterday()"]
        getUtc["getUtc()"]
        resetHours["resetHours()"]
        getStartOfUtcDate["getStartOfUtcDate()"]
        getDateFormatString["getDateFormatString()"]
        getDateFnsLocale["getDateFnsLocale()"]
    end
    
    subgraph "Number & Currency"
        NumUtils["Number/Currency Utilities"]
        extractNumberFromString["extractNumberFromString()"]
        getNumberFormatDecimal["getNumberFormatDecimal()"]
        getNumberFormatGroup["getNumberFormatGroup()"]
        isCurrency["isCurrency()"]
        isDerivedCurrency["isDerivedCurrency()"]
        isRootCurrency["isRootCurrency()"]
        getCurrencyFromSymbol["getCurrencyFromSymbol()"]
    end
    
    subgraph "Data Transformation"
        DataTransform["Data Transformation"]
        encodeDataSource["encodeDataSource()"]
        decodeDataSource["decodeDataSource()"]
        getAssetProfileIdentifier["getAssetProfileIdentifier()"]
        parseSymbol["parseSymbol()"]
        prettifySymbol["prettifySymbol()"]
        groupBy["groupBy()"]
    end
    
    subgraph "Calculation"
        CalcUtils["Calculation Utilities"]
        calculateMovingAverage["calculateMovingAverage()"]
        calculateBenchmarkTrend["calculateBenchmarkTrend()"]
        getSum["getSum()"]
    end
    
    subgraph "UI & Display"
        UIUtils["UI Utilities"]
        getBackgroundColor["getBackgroundColor()"]
        getTextColor["getTextColor()"]
        getCssVariable["getCssVariable()"]
        getEmojiFlag["getEmojiFlag()"]
        resolveFearAndGreedIndex["resolveFearAndGreedIndex()"]
        resolveMarketCondition["resolveMarketCondition()"]
        downloadAsFile["downloadAsFile()"]
    end
    
    subgraph "String Operations"
        StrUtils["String Utilities"]
        capitalize["capitalize()"]
        interpolate["interpolate()"]
    end
    
    HelperLib --> DateUtils
    HelperLib --> NumUtils
    HelperLib --> DataTransform
    HelperLib --> CalcUtils
    HelperLib --> UIUtils
    HelperLib --> StrUtils
    
    DateUtils --> parseDate
    DateUtils --> getToday
    DateUtils --> getYesterday
    DateUtils --> getUtc
    DateUtils --> resetHours
    DateUtils --> getStartOfUtcDate
    DateUtils --> getDateFormatString
    DateUtils --> getDateFnsLocale
    
    NumUtils --> extractNumberFromString
    NumUtils --> getNumberFormatDecimal
    NumUtils --> getNumberFormatGroup
    NumUtils --> isCurrency
    NumUtils --> isDerivedCurrency
    NumUtils --> isRootCurrency
    NumUtils --> getCurrencyFromSymbol
    
    DataTransform --> encodeDataSource
    DataTransform --> decodeDataSource
    DataTransform --> getAssetProfileIdentifier
    DataTransform --> parseSymbol
    DataTransform --> prettifySymbol
    DataTransform --> groupBy
    
    CalcUtils --> calculateMovingAverage
    CalcUtils --> calculateBenchmarkTrend
    CalcUtils --> getSum
    
    UIUtils --> getBackgroundColor
    UIUtils --> getTextColor
    UIUtils --> getCssVariable
    UIUtils --> getEmojiFlag
    UIUtils --> resolveFearAndGreedIndex
    UIUtils --> resolveMarketCondition
    UIUtils --> downloadAsFile
    
    StrUtils --> capitalize
    StrUtils --> interpolate
```

**Sources:** [libs/common/src/lib/helper.ts:1-451]()

---

## Date and Time Utilities

The date utilities provide consistent date handling across the application, with special emphasis on UTC conversion and internationalization support.

### Date Constants

| Constant | Value | Purpose |
|----------|-------|---------|
| `DATE_FORMAT` | `'yyyy-MM-dd'` | Standard date format for ISO 8601 dates |
| `DATE_FORMAT_MONTHLY` | `'MMMM yyyy'` | Monthly display format (e.g., "January 2024") |
| `DATE_FORMAT_YEARLY` | `'yyyy'` | Yearly display format |

**Sources:** [libs/common/src/lib/helper.ts:39-41]()

### Core Date Functions

#### `parseDate(date: string): Date`

Parses date strings in multiple formats and converts them to Date objects. Supports the following formats:

- `dd-MM-yyyy`
- `dd/MM/yyyy`
- `dd.MM.yyyy`
- `yyyy-MM-dd`
- `yyyy/MM/dd`
- `yyyy.MM.dd`
- `yyyyMMdd` (compact format)

The function automatically transforms compact 8-digit format (`yyyyMMdd`) into a parseable format by detecting the pattern with regex and inserting delimiters.

**Sources:** [libs/common/src/lib/helper.ts:371-403]()

#### `getToday(): Date`

Returns the current date at UTC midnight (00:00:00.000), ensuring consistent date comparisons across time zones.

**Implementation:** Extracts year, month, and day from the current date and creates a UTC Date object with hours/minutes/seconds set to zero.

**Sources:** [libs/common/src/lib/helper.ts:291-297]()

#### `getYesterday(): Date`

Returns yesterday's date at UTC midnight by calling `getToday()` and subtracting 1 day using `date-fns`'s `subDays` function.

**Sources:** [libs/common/src/lib/helper.ts:311-317]()

#### `getUtc(aDateString: string): Date`

Converts a date string in `yyyy-MM-dd` format to a UTC Date object. Splits the string and manually constructs a UTC date to avoid timezone conversion issues.

**Sources:** [libs/common/src/lib/helper.ts:299-309]()

#### `resetHours(aDate: Date): Date`

Resets the time portion of a date to UTC midnight while preserving the date. Similar to `getStartOfUtcDate()` but works with any input date.

**Sources:** [libs/common/src/lib/helper.ts:418-424]()

#### `getStartOfUtcDate(aDate: Date): Date`

Sets the UTC hours, minutes, seconds, and milliseconds to zero for a given date. Mutates the input date object and returns it.

**Sources:** [libs/common/src/lib/helper.ts:290-294]()

### Internationalization Date Utilities

#### `getDateFnsLocale(aLanguageCode: string): Locale | undefined`

Maps language codes to `date-fns` locale objects for internationalized date formatting. Supports 11 languages:

| Language Code | Locale | Language |
|---------------|--------|----------|
| `ca` | `ca` | Catalan |
| `de` | `de` | German |
| `es` | `es` | Spanish |
| `fr` | `fr` | French |
| `it` | `it` | Italian |
| `ko` | `ko` | Korean |
| `nl` | `nl` | Dutch |
| `pl` | `pl` | Polish |
| `pt` | `pt` | Portuguese |
| `tr` | `tr` | Turkish |
| `uk` | `uk` | Ukrainian |
| `zh` | `zhCN` | Chinese (Simplified) |

**Sources:** [libs/common/src/lib/helper.ts:191-217]()

#### `getDateFormatString(aLocale?: string): string`

Generates a locale-specific date format string (e.g., `dd/MM/yyyy` for UK, `MM/dd/yyyy` for US) by using `Intl.DateTimeFormat` to determine the locale's date component order.

**Sources:** [libs/common/src/lib/helper.ts:220-239]()

#### `getDateWithTimeFormatString(aLocale?: string): string`

Extends `getDateFormatString()` by appending time format `, HH:mm:ss` to create a combined date-time format string.

**Sources:** [libs/common/src/lib/helper.ts:241-243]()

### Date Processing Flow

```mermaid
flowchart TB
    Input["User Input<br/>'2024-01-15' or '15/01/2024'"]
    
    parseDate["parseDate()"]
    CheckLength{"String length<br/>== 8?"}
    TransformCompact["Transform yyyyMMdd<br/>to yyyy-MM-dd"]
    DetectFormat["Detect format using<br/>isMatch() from date-fns"]
    ParseWithFormat["parse(date, format)"]
    ParseISO["parseISO(date)"]
    
    Output["Date Object<br/>2024-01-15T00:00:00Z"]
    
    UTCConversion["UTC Conversion"]
    getUtc["getUtc()"]
    resetHours["resetHours()"]
    getStartOfUtcDate["getStartOfUtcDate()"]
    
    Formatting["Date Formatting"]
    getDateFormatString["getDateFormatString(locale)"]
    getDateFnsLocale["getDateFnsLocale(langCode)"]
    
    Input --> parseDate
    parseDate --> CheckLength
    CheckLength -->|Yes| TransformCompact
    CheckLength -->|No| DetectFormat
    TransformCompact --> DetectFormat
    DetectFormat -->|Format found| ParseWithFormat
    DetectFormat -->|No format| ParseISO
    ParseWithFormat --> Output
    ParseISO --> Output
    
    Output --> UTCConversion
    UTCConversion --> getUtc
    UTCConversion --> resetHours
    UTCConversion --> getStartOfUtcDate
    
    Output --> Formatting
    Formatting --> getDateFormatString
    Formatting --> getDateFnsLocale
```

**Sources:** [libs/common/src/lib/helper.ts:371-403](), [libs/common/src/lib/helper.ts:191-243](), [libs/common/src/lib/helper.ts:290-294]()

---

## Number and Currency Utilities

These utilities handle number parsing, formatting, and currency validation with internationalization support.

### Number Parsing

#### `extractNumberFromString({ locale, value }): number`

Parses numeric values from strings with locale-specific formatting using the `@internationalized/number` library's `NumberParser`. Handles:

- Different decimal separators (`.` vs `,`)
- Different group separators (`,` vs `.` vs `'` vs space)
- Currency symbols and other non-numeric characters

The function removes non-numeric characters (except international formatting characters) before parsing.

**Sources:** [libs/common/src/lib/helper.ts:141-158]()

### Number Formatting

#### `getNumberFormatDecimal(aLocale?: string): string`

Returns the decimal separator character for a given locale by formatting `9999.99` and extracting the decimal part using `Intl.NumberFormat`. Returns `.` for US locale, `,` for most European locales.

**Sources:** [libs/common/src/lib/helper.ts:271-277]()

#### `getNumberFormatGroup(aLocale = getLocale()): string`

Returns the thousands separator character for a given locale. Returns `,` for US locale, `.` for German, `'` for Swiss, or space for some other locales.

**Sources:** [libs/common/src/lib/helper.ts:279-287]()

#### `getLocale(): string`

Returns the user's browser locale using `navigator.language`, falling back to the application's default locale constant.

**Sources:** [libs/common/src/lib/helper.ts:257-259]()

### Currency Validation

#### `isCurrency(aCurrency: string): boolean`

Validates whether a string represents a valid currency code. Returns `true` if the currency is:
- A valid ISO 4217 currency code (e.g., `USD`, `EUR`, `GBP`)
- A derived currency (custom currency types specific to Ghostfolio)

Uses `class-validator`'s `isISO4217CurrencyCode()` for standard currency validation.

**Sources:** [libs/common/src/lib/validators/is-currency-code.ts:1-10]()

#### `isDerivedCurrency(aCurrency: string): boolean`

Checks if a currency is a Ghostfolio-specific derived currency. Currently includes:
- `USX` (US Dollar proxy)
- Currencies defined in the `DERIVED_CURRENCIES` configuration array

**Sources:** [libs/common/src/lib/helper.ts:351-359]()

#### `isRootCurrency(aCurrency: string): boolean`

Determines if a currency is a root currency that other derived currencies are based on. Returns `true` if:
- The currency is `USD`
- The currency is a root currency for any defined derived currency

**Sources:** [libs/common/src/lib/helper.ts:361-369]()

#### `getCurrencyFromSymbol(aSymbol = ''): string`

Extracts the currency portion from a symbol by removing the `DEFAULT_CURRENCY` prefix. Used for parsing currency-prefixed asset symbols.

**Sources:** [libs/common/src/lib/helper.ts:187-189]()

### Number and Currency Processing Flow

```mermaid
flowchart LR
    subgraph "Input Processing"
        UserInput["User Input<br/>'1,234.56' or '1.234,56'"]
        LocaleDetection["getLocale()"]
        extractNumberFromString["extractNumberFromString()"]
        NumberParser["@internationalized/number<br/>NumberParser"]
    end
    
    subgraph "Formatting"
        FormatDecimal["getNumberFormatDecimal()"]
        FormatGroup["getNumberFormatGroup()"]
        IntlAPI["Intl.NumberFormat API"]
    end
    
    subgraph "Currency Validation"
        CurrencyCheck["isCurrency()"]
        ISO4217Check["isISO4217CurrencyCode()"]
        DerivedCheck["isDerivedCurrency()"]
        RootCheck["isRootCurrency()"]
        DERIVED_CURRENCIES["DERIVED_CURRENCIES config"]
    end
    
    UserInput --> extractNumberFromString
    LocaleDetection --> extractNumberFromString
    extractNumberFromString --> NumberParser
    NumberParser --> ParsedNumber["Parsed Number<br/>1234.56"]
    
    LocaleDetection --> FormatDecimal
    LocaleDetection --> FormatGroup
    FormatDecimal --> IntlAPI
    FormatGroup --> IntlAPI
    IntlAPI --> FormattedOutput["Locale-specific Format<br/>'.' or ','"]
    
    CurrencyString["Currency Code<br/>'USD' or 'USX'"] --> CurrencyCheck
    CurrencyCheck --> ISO4217Check
    CurrencyCheck --> DerivedCheck
    DerivedCheck --> DERIVED_CURRENCIES
    RootCheck --> DERIVED_CURRENCIES
```

**Sources:** [libs/common/src/lib/helper.ts:141-158](), [libs/common/src/lib/helper.ts:257-287](), [libs/common/src/lib/validators/is-currency-code.ts:1-10](), [libs/common/src/lib/helper.ts:351-369]()

---

## Data Transformation Utilities

These utilities handle data encoding, symbol parsing, and object transformations used throughout the application.

### Data Source Encoding

#### `encodeDataSource(aDataSource: DataSource): string | undefined`

Encodes a data source enum value to a hexadecimal string representation using Buffer encoding. Returns `undefined` if the input is falsy.

**Use case:** Used for URL-safe representation of data sources in API endpoints and routing.

**Sources:** [libs/common/src/lib/helper.ts:133-139]()

#### `decodeDataSource(encodedDataSource: string): string | undefined`

Decodes a hexadecimal string back to the original data source string. Returns `undefined` if the input is falsy.

**Sources:** [libs/common/src/lib/helper.ts:100-106]()

### Asset Profile Identification

#### `getAssetProfileIdentifier({ dataSource, symbol }): string`

Creates a unique identifier for an asset profile by combining the data source and symbol with a hyphen separator (e.g., `YAHOO-AAPL` or `MANUAL-CUSTOM_ASSET`).

This identifier format is used consistently across the application for:
- Caching market data
- Lookup keys in maps and indexes
- API endpoint parameters

**Sources:** [libs/common/src/lib/helper.ts:164-169]()

#### `parseSymbol({ dataSource, symbol }): { ticker: string, exchange?: string }`

Parses a symbol string into its ticker and exchange components. Symbols may be formatted as `TICKER.EXCHANGE` (e.g., `VOW3.DE` for Volkswagen on Deutsche Börse).

Special handling for Yahoo Finance: If no exchange is specified and the data source is `YAHOO`, defaults to `US` exchange.

**Sources:** [libs/common/src/lib/helper.ts:405-412]()

#### `prettifySymbol(aSymbol: string): string`

Removes the Ghostfolio scraper API symbol prefix from symbols to display clean ticker names to users. The prefix is defined in `ghostfolioScraperApiSymbolPrefix` configuration.

**Sources:** [libs/common/src/lib/helper.ts:414-416]()

### Generic Data Transformations

#### `groupBy<T, K>(key: K, arr: T[]): Map<T[K], T[]>`

Generic utility function that groups an array of objects by a specified key property. Returns a `Map` where keys are the unique values of the grouping property and values are arrays of objects sharing that key.

**Example use cases:**
- Grouping transactions by account
- Grouping holdings by asset class
- Grouping activities by date

**Sources:** [libs/common/src/lib/helper.ts:319-331]()

#### `getAllActivityTypes(): ActivityType[]`

Returns an array of all possible activity types from the Prisma `ActivityType` enum using `Object.values()`.

**Sources:** [libs/common/src/lib/helper.ts:160-162]()

### Data Transformation Pipeline

```mermaid
flowchart TB
    subgraph "Symbol Processing"
        RawSymbol["Raw Symbol<br/>'AAPL' or 'VOW3.DE'"]
        parseSymbol["parseSymbol()"]
        TickerExchange["{ ticker: 'VOW3',<br/>exchange: 'DE' }"]
        
        ScraperSymbol["Scraper Symbol<br/>'gf-CUSTOM_ASSET'"]
        prettifySymbol["prettifySymbol()"]
        CleanSymbol["Clean Symbol<br/>'CUSTOM_ASSET'"]
    end
    
    subgraph "Asset Identification"
        DataSource["DataSource: 'YAHOO'"]
        Symbol["Symbol: 'AAPL'"]
        getAssetProfileIdentifier["getAssetProfileIdentifier()"]
        Identifier["Asset Profile ID<br/>'YAHOO-AAPL'"]
    end
    
    subgraph "Data Source Encoding"
        SourceEnum["DataSource Enum<br/>'YAHOO'"]
        encodeDataSource["encodeDataSource()"]
        HexEncoded["Hex String<br/>'59414...'"]
        URLParam["URL Parameter<br/>?dataSource=59414..."]
        
        decodeDataSource["decodeDataSource()"]
    end
    
    subgraph "Array Grouping"
        TransactionArray["Transaction[]"]
        groupBy["groupBy('accountId', arr)"]
        GroupedMap["Map<<br/>accountId → Transaction[]<br/>>"]
    end
    
    RawSymbol --> parseSymbol
    parseSymbol --> TickerExchange
    
    ScraperSymbol --> prettifySymbol
    prettifySymbol --> CleanSymbol
    
    DataSource --> getAssetProfileIdentifier
    Symbol --> getAssetProfileIdentifier
    getAssetProfileIdentifier --> Identifier
    
    SourceEnum --> encodeDataSource
    encodeDataSource --> HexEncoded
    HexEncoded --> URLParam
    HexEncoded --> decodeDataSource
    decodeDataSource --> SourceEnum
    
    TransactionArray --> groupBy
    groupBy --> GroupedMap
```

**Sources:** [libs/common/src/lib/helper.ts:100-106](), [libs/common/src/lib/helper.ts:133-139](), [libs/common/src/lib/helper.ts:164-169](), [libs/common/src/lib/helper.ts:319-331](), [libs/common/src/lib/helper.ts:405-416]()

---

## Calculation Utilities

Mathematical and financial calculation utilities for portfolio analysis and performance metrics.

### Statistical Calculations

#### `calculateMovingAverage({ days, prices }): number`

Calculates a simple moving average (SMA) over a specified number of days using the `Big.js` library for precise decimal arithmetic.

**Parameters:**
- `days`: Number of periods for the moving average
- `prices`: Array of `Big` numbers representing prices

**Implementation:** Sums all prices using `reduce()`, divides by the number of days, and returns the result as a number.

**Sources:** [libs/common/src/lib/helper.ts:82-94]()

#### `getSum(aArray: Big[]): Big`

Sums an array of `Big` numbers using precise decimal arithmetic. Returns `Big(0)` for empty or undefined arrays.

**Use case:** Aggregating portfolio values, calculating total investments, summing transaction amounts.

**Sources:** [libs/common/src/lib/helper.ts:296-302]()

### Benchmark Analysis

#### `calculateBenchmarkTrend({ days, historicalData }): BenchmarkTrend`

Analyzes historical market data to determine trend direction by comparing recent and past period moving averages.

**Return values:**
- `'UP'`: Recent period average > past period average
- `'DOWN'`: Recent period average < past period average
- `'NEUTRAL'`: Averages are equal
- `'UNKNOWN'`: Insufficient data (less than 2 × `days` data points)

**Algorithm:**
1. Check if there are at least `2 × days` data points
2. Calculate moving average for most recent `days` period
3. Calculate moving average for the previous `days` period (days ago to 2×days ago)
4. Compare the two averages to determine trend

**Sources:** [libs/common/src/lib/helper.ts:43-79]()

### Calculation Flow Diagram

```mermaid
flowchart TB
    subgraph "Benchmark Trend Analysis"
        HistoricalData["MarketData[]<br/>Historical prices"]
        calculateBenchmarkTrend["calculateBenchmarkTrend()"]
        CheckData{"Enough data?<br/>(>= 2 × days)"}
        
        RecentPeriod["Extract recent<br/>days prices"]
        PastPeriod["Extract past<br/>days prices"]
        
        CalcRecent["calculateMovingAverage()<br/>Recent period"]
        CalcPast["calculateMovingAverage()<br/>Past period"]
        
        Compare{"Compare<br/>averages"}
        
        TrendUp["'UP'"]
        TrendDown["'DOWN'"]
        TrendNeutral["'NEUTRAL'"]
        TrendUnknown["'UNKNOWN'"]
    end
    
    subgraph "Sum Calculation"
        BigArray["Big[] Array<br/>[10.5, 20.3, 15.7]"]
        getSum["getSum()"]
        CheckEmpty{"Array empty<br/>or undefined?"}
        ReduceSum["reduce() with<br/>plus() operation"]
        ResultSum["Big(46.5)"]
        ZeroSum["Big(0)"]
    end
    
    HistoricalData --> calculateBenchmarkTrend
    calculateBenchmarkTrend --> CheckData
    CheckData -->|No| TrendUnknown
    CheckData -->|Yes| RecentPeriod
    CheckData -->|Yes| PastPeriod
    
    RecentPeriod --> CalcRecent
    PastPeriod --> CalcPast
    
    CalcRecent --> Compare
    CalcPast --> Compare
    
    Compare -->|Recent > Past| TrendUp
    Compare -->|Recent < Past| TrendDown
    Compare -->|Recent = Past| TrendNeutral
    
    BigArray --> getSum
    getSum --> CheckEmpty
    CheckEmpty -->|Yes| ZeroSum
    CheckEmpty -->|No| ReduceSum
    ReduceSum --> ResultSum
```

**Sources:** [libs/common/src/lib/helper.ts:43-94](), [libs/common/src/lib/helper.ts:296-302]()

---

## UI and Display Utilities

Utilities for user interface rendering, color scheme management, and display formatting.

### Color Scheme Utilities

#### `getBackgroundColor(aColorScheme: ColorScheme): string`

Returns the appropriate background color based on the user's color scheme preference. Checks:
1. Explicit color scheme parameter (`'DARK'` or `'LIGHT'`)
2. System preference via `window.matchMedia('(prefers-color-scheme: dark)')`

Returns the CSS variable value for `--dark-background` or `--light-background`.

**Sources:** [libs/common/src/lib/helper.ts:171-178]()

#### `getTextColor(aColorScheme: ColorScheme): string`

Returns the appropriate text color for the given color scheme. Follows the same logic as `getBackgroundColor()` but returns `--light-primary-text` or `--dark-primary-text`.

Returns color in RGB format as comma-separated values (e.g., `"255, 255, 255"`).

**Sources:** [libs/common/src/lib/helper.ts:304-315]()

#### `getCssVariable(aCssVariable: string): string`

Retrieves the computed value of a CSS custom property (CSS variable) from the document's root element using `getComputedStyle()`.

**Sources:** [libs/common/src/lib/helper.ts:180-184]()

### Display Formatting

#### `getEmojiFlag(aCountryCode: string): string`

Converts an ISO 3166-1 alpha-2 country code (e.g., `US`, `GB`, `DE`) to its corresponding emoji flag representation using Unicode regional indicator symbols.

**Implementation:** Converts each character to uppercase and adds 127397 to its character code to get the regional indicator symbol.

**Example:** `'US'` → `'🇺🇸'`, `'DE'` → `'🇩🇪'`

**Sources:** [libs/common/src/lib/helper.ts:245-254]()

#### `capitalize(aString: string): string`

Capitalizes the first character of a string and converts the rest to lowercase.

**Example:** `'HELLO WORLD'` → `'Hello world'`

**Sources:** [libs/common/src/lib/helper.ts:96-98]()

### Market Indicators

#### `resolveFearAndGreedIndex(aValue: number): object`

Maps a numeric Fear and Greed Index value (0-100) to a descriptive object with emoji, key, and text:

| Value Range | Key | Text | Emoji |
|-------------|-----|------|-------|
| 0-25 | `EXTREME_FEAR` | Extreme Fear | 🥵 |
| 26-45 | `FEAR` | Fear | 😨 |
| 46-55 | `NEUTRAL` | Neutral | 😐 |
| 56-74 | `GREED` | Greed | 😜 |
| 75-100 | `EXTREME_GREED` | Extreme Greed | 🤪 |

**Sources:** [libs/common/src/lib/helper.ts:426-438]()

#### `resolveMarketCondition(aMarketCondition): object`

Returns an emoji representation for market conditions:

| Condition | Emoji |
|-----------|-------|
| `ALL_TIME_HIGH` | 🎉 |
| `BEAR_MARKET` | 🐻 |
| Other | `undefined` |

**Sources:** [libs/common/src/lib/helper.ts:440-450]()

### File Downloads

#### `downloadAsFile({ content, contentType, fileName, format }): void`

Triggers a browser download for dynamically generated content. Creates a temporary anchor element with a Blob URL to initiate the download.

**Parameters:**
- `content`: The data to download (any type)
- `contentType`: MIME type (default: `'text/plain'`)
- `fileName`: Name for the downloaded file
- `format`: Either `'json'` (auto-stringify with formatting) or `'string'`

**Use cases:** Exporting portfolio data, downloading transaction CSVs, saving reports.

**Sources:** [libs/common/src/lib/helper.ts:108-131]()

### String Manipulation

#### `interpolate(template: string, context: any): string`

Performs template string interpolation by replacing placeholders in the format `${path.to.property}` with values from a context object.

**Example:**
```typescript
const template = "Hello ${user.name}, your balance is ${account.balance}";
const context = { user: { name: "Alice" }, account: { balance: 1000 } };
interpolate(template, context); // "Hello Alice, your balance is 1000"
```

**Implementation:** Uses regex to find placeholders, splits the property path by dots, and traverses the context object using `reduce()`.

**Sources:** [libs/common/src/lib/helper.ts:333-341]()

### UI Utility Integration

```mermaid
flowchart TB
    subgraph "Color Scheme Management"
        UserPref["User Preference<br/>ColorScheme"]
        SystemPref["System Preference<br/>prefers-color-scheme"]
        
        getBackgroundColor["getBackgroundColor()"]
        getTextColor["getTextColor()"]
        getCssVariable["getCssVariable()"]
        
        CSSVars["CSS Variables<br/>--dark-background<br/>--light-primary-text"]
        
        ComputedColor["Computed Color<br/>RGB Values"]
    end
    
    subgraph "Display Formatting"
        CountryCode["Country Code<br/>'US'"]
        getEmojiFlag["getEmojiFlag()"]
        FlagEmoji["Emoji Flag<br/>'🇺🇸'"]
        
        FearValue["Fear Index<br/>75"]
        resolveFearAndGreedIndex["resolveFearAndGreedIndex()"]
        FearResult["{emoji: '🤪',<br/>text: 'Extreme Greed'}"]
        
        MarketCond["Market Condition<br/>'BEAR_MARKET'"]
        resolveMarketCondition["resolveMarketCondition()"]
        ConditionEmoji["{emoji: '🐻'}"]
    end
    
    subgraph "File Operations"
        ContentData["Content Data<br/>{portfolio: {...}}"]
        downloadAsFile["downloadAsFile()"]
        BlobCreation["Create Blob"]
        TempURL["Create Object URL"]
        TriggerDownload["Trigger Download"]
    end
    
    subgraph "String Operations"
        Template["Template String<br/>'Hello \${name}'"]
        Context["Context Object<br/>{name: 'Alice'}"]
        interpolate["interpolate()"]
        InterpolatedStr["'Hello Alice'"]
        
        RawString["'hELLO WORLD'"]
        capitalize["capitalize()"]
        CapitalizedStr["'Hello world'"]
    end
    
    UserPref --> getBackgroundColor
    SystemPref --> getBackgroundColor
    UserPref --> getTextColor
    SystemPref --> getTextColor
    
    getBackgroundColor --> getCssVariable
    getTextColor --> getCssVariable
    getCssVariable --> CSSVars
    CSSVars --> ComputedColor
    
    CountryCode --> getEmojiFlag
    getEmojiFlag --> FlagEmoji
    
    FearValue --> resolveFearAndGreedIndex
    resolveFearAndGreedIndex --> FearResult
    
    MarketCond --> resolveMarketCondition
    resolveMarketCondition --> ConditionEmoji
    
    ContentData --> downloadAsFile
    downloadAsFile --> BlobCreation
    BlobCreation --> TempURL
    TempURL --> TriggerDownload
    
    Template --> interpolate
    Context --> interpolate
    interpolate --> InterpolatedStr
    
    RawString --> capitalize
    capitalize --> CapitalizedStr
```

**Sources:** [libs/common/src/lib/helper.ts:96-98](), [libs/common/src/lib/helper.ts:108-131](), [libs/common/src/lib/helper.ts:171-184](), [libs/common/src/lib/helper.ts:245-254](), [libs/common/src/lib/helper.ts:304-315](), [libs/common/src/lib/helper.ts:333-341](), [libs/common/src/lib/helper.ts:426-450]()

---

## Type Definitions and Interfaces

Ghostfolio uses TypeScript extensively for type safety. Common types are centralized in the `libs/common/src/lib/types/` directory.

### Core Type Exports

The main type index at [libs/common/src/lib/types/index.ts]() exports the following type definitions:

| Type | Purpose |
|------|---------|
| `AccessType` | Access control types (VIEW, READ, WRITE) |
| `AccessWithGranteeUser` | Access records with associated user information |
| `AccountWithPlatform` | Account entity joined with platform details |
| `AccountWithValue` | Account entity with computed value |
| `AiPromptMode` | AI assistant prompt types |
| `BenchmarkTrend` | Trend direction: `'UP'`, `'DOWN'`, `'NEUTRAL'`, `'UNKNOWN'` |
| `ColorScheme` | UI color theme: `'DARK'`, `'LIGHT'` |
| `DateRange` | Date range presets (1d, 1w, 1m, ytd, 1y, 5y, max) |
| `FearAndGreedIndexMode` | Fear and Greed Index display modes |
| `Granularity` | Data granularity: day, month, year |
| `GroupBy` | Portfolio grouping options |
| `HoldingType` | Asset holding classification |
| `HoldingsViewMode` | Holdings display mode |
| `Market` | Market/exchange identifiers |
| `MarketAdvanced` | Extended market information |
| `MarketDataPreset` | Market data source presets |
| `MarketState` | Market open/closed state |
| `OrderWithAccount` | Order entity with account relationship |
| `RequestWithUser` | HTTP request with authenticated user |
| `SubscriptionOfferKey` | Subscription tier identifiers |
| `UserWithSettings` | User entity with settings object |
| `ViewMode` | UI view mode (default, zen) |

**Sources:** [libs/common/src/lib/types/index.ts:1-48]()

### User Settings Interface

The `UserSettings` interface defines all user-configurable preferences:

```typescript
interface UserSettings {
  annualInterestRate?: number;
  baseCurrency?: string;
  benchmark?: string;
  colorScheme?: ColorScheme;
  dateRange?: DateRange;
  emergencyFund?: number;
  'filters.accounts'?: string[];
  'filters.assetClasses'?: AssetClass[];
  'filters.dataSource'?: string;
  'filters.symbol'?: string;
  'filters.tags'?: string[];
  holdingsViewMode?: HoldingsViewMode;
  isExperimentalFeatures?: boolean;
  isRestrictedView?: boolean;
  language?: string;
  locale?: string;
  performanceCalculationType?: PerformanceCalculationType;
  projectedTotalAmount?: number;
  retirementDate?: string;
  safeWithdrawalRate?: number;
  savingsRate?: number;
  viewMode?: ViewMode;
  xRayRules?: XRayRulesSettings;
}
```

**Key features:**
- Nested filter properties using dot notation (e.g., `'filters.accounts'`)
- Financial planning fields (emergency fund, retirement date, savings rate)
- UI customization (color scheme, view mode, locale)
- Performance calculation preferences

**Sources:** [libs/common/src/lib/interfaces/user-settings.interface.ts:1-37]()

### User Service Helper Methods

The `UserService` provides helper methods for working with user settings and filters.

#### `getFilters(): Filter[]`

Extracts active filters from user settings and converts them to a standardized `Filter` array format. Processes the following filter types:

- `filters.accounts`: Account-based filtering
- `filters.assetClasses`: Asset class filtering
- `filters.dataSource`: Data source filtering
- `filters.symbol`: Symbol-specific filtering
- `filters.tags`: Tag-based filtering

Each filter is converted to an object with `{ id, type }` structure.

**Sources:** [apps/client/src/app/services/user/user.service.ts:50-90]()

#### `hasFilters(): boolean`

Returns `true` if the user has any active filters configured, `false` otherwise. Simply checks if `getFilters()` returns a non-empty array.

**Sources:** [apps/client/src/app/services/user/user.service.ts:92-94]()

### Type System Integration

```mermaid
graph TB
    subgraph "Type Definitions"
        TypeIndex["libs/common/src/lib/types/<br/>index.ts"]
        
        CoreTypes["Core Types<br/>ColorScheme, DateRange,<br/>ViewMode, Granularity"]
        
        EntityTypes["Entity Types<br/>AccountWithValue,<br/>OrderWithAccount,<br/>UserWithSettings"]
        
        MarketTypes["Market Types<br/>Market, MarketState,<br/>MarketDataPreset"]
        
        UITypes["UI Types<br/>HoldingsViewMode,<br/>BenchmarkTrend"]
    end
    
    subgraph "Interfaces"
        UserSettings["UserSettings<br/>Interface"]
        
        FilterSettings["Filter Settings<br/>filters.accounts<br/>filters.assetClasses<br/>filters.tags"]
        
        UISettings["UI Settings<br/>colorScheme<br/>viewMode<br/>language"]
        
        FinancialSettings["Financial Settings<br/>emergencyFund<br/>savingsRate<br/>retirementDate"]
    end
    
    subgraph "Service Layer"
        UserService["UserService"]
        
        getFilters["getFilters()"]
        hasFilters["hasFilters()"]
        
        FilterArray["Filter[]<br/>{id, type}"]
    end
    
    TypeIndex --> CoreTypes
    TypeIndex --> EntityTypes
    TypeIndex --> MarketTypes
    TypeIndex --> UITypes
    
    UserSettings --> FilterSettings
    UserSettings --> UISettings
    UserSettings --> FinancialSettings
    
    UserService --> getFilters
    UserService --> hasFilters
    
    FilterSettings --> getFilters
    getFilters --> FilterArray
    
    hasFilters --> FilterArray
    
    CoreTypes -.used by.-> UserSettings
    UITypes -.used by.-> UserSettings
```

**Sources:** [libs/common/src/lib/types/index.ts:1-48](), [libs/common/src/lib/interfaces/user-settings.interface.ts:1-37](), [apps/client/src/app/services/user/user.service.ts:50-94]()

---

## Usage Patterns and Best Practices

### Date Handling Best Practices

1.  **Always use UTC functions** for date comparisons and storage to avoid timezone issues:
    *   Use `getToday()`, `getYesterday()`, `getUtc()` instead of `new Date()`
    *   Use `resetHours()` or `getStartOfUtcDate()` to normalize dates

2.  **Parse dates flexibly** with `parseDate()` which handles multiple formats automatically

3.  **Format dates with locale awareness** using `getDateFormatString()` and `getDateFnsLocale()`

### Number and Currency Best Practices

1.  **Use `Big.js` for financial calculations** to avoid floating-point precision errors
    *   All calculation utilities (`calculateMovingAverage()`, `getSum()`) use `Big` internally

2.  **Extract numbers from user input** with `extractNumberFromString()` to handle international formats

3.  **Validate currencies** with `isCurrency()` before processing

### Data Transformation Best Practices

1.  **Create consistent identifiers** using `getAssetProfileIdentifier()` for asset lookups

2.  **Encode/decode data sources** for URL parameters using `encodeDataSource()` and `decodeDataSource()`

3.  **Group data efficiently** with the generic `groupBy()` function instead of manual loops

### UI Utility Best Practices

1.  **Respect user color scheme preferences** by using `getBackgroundColor()` and `getTextColor()` instead of hardcoded colors

2.  **Display international content** using emoji flags with `getEmojiFlag()` and locale-specific formatting

3.  **Provide visual feedback** for market conditions using `resolveFearAndGreedIndex()` and `resolveMarketCondition()`

### Type Safety Best Practices

1.  **Import types from centralized location** (`libs/common/src/lib/types/`) for consistency

2.  **Use TypeScript interfaces** for all data structures, especially `UserSettings`

3.  **Leverage type checking** to catch errors at compile time rather than runtime

**Sources:** [libs/common/src/lib/helper.ts:1-451](), [libs/common/src/lib/types/index.ts:1-48](), [libs/common/src/lib/interfaces/user-settings.interface.ts:1-37]()

---

