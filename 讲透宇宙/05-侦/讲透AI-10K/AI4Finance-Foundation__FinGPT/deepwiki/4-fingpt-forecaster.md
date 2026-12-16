<!-- source: DeepWiki mcp.deepwiki.com · repo AI4Finance-Foundation/FinGPT · page 4 FinGPT Forecaster · fetched 2026-11-19 -->

# FinGPT Forecaster

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fingpt/FinGPT_Forecaster/README.md](fingpt/FinGPT_Forecaster/README.md)
- [fingpt/FinGPT_Forecaster/app.py](fingpt/FinGPT_Forecaster/app.py)
- [fingpt/FinGPT_Forecaster/config.json](fingpt/FinGPT_Forecaster/config.json)
- [fingpt/FinGPT_Forecaster/data.py](fingpt/FinGPT_Forecaster/data.py)
- [fingpt/FinGPT_Forecaster/data_infererence_fetch.py](fingpt/FinGPT_Forecaster/data_infererence_fetch.py)
- [fingpt/FinGPT_Forecaster/data_pipeline.py](fingpt/FinGPT_Forecaster/data_pipeline.py)
- [fingpt/FinGPT_Forecaster/demo.ipynb](fingpt/FinGPT_Forecaster/demo.ipynb)
- [fingpt/FinGPT_Forecaster/indices.py](fingpt/FinGPT_Forecaster/indices.py)
- [fingpt/FinGPT_Forecaster/prepare_data.ipynb](fingpt/FinGPT_Forecaster/prepare_data.ipynb)
- [fingpt/FinGPT_Forecaster/prompt.py](fingpt/FinGPT_Forecaster/prompt.py)
- [fingpt/FinGPT_Forecaster/requirements.txt](fingpt/FinGPT_Forecaster/requirements.txt)
- [fingpt/FinGPT_Forecaster/train.sh](fingpt/FinGPT_Forecaster/train.sh)
- [fingpt/FinGPT_Forecaster/train_lora.py](fingpt/FinGPT_Forecaster/train_lora.py)
- [fingpt/FinGPT_Forecaster/utils.py](fingpt/FinGPT_Forecaster/utils.py)

</details>



## Purpose and Scope

FinGPT Forecaster is a financial prediction system within the FinGPT ecosystem that analyzes market news and company financials to generate structured stock price movement forecasts. It serves as a robo-advisor that provides:

1. Positive developments for a company
2. Potential concerns
3. Price movement prediction for the coming week
4. Analytical summary to support the prediction

This document covers the technical architecture, data pipeline, model fine-tuning process, and deployment options of FinGPT Forecaster. For information about other components in the FinGPT ecosystem, see the [Overview](#1) and [FinGPT Sentiment Analysis](#3).

Sources:
- [fingpt/FinGPT_Forecaster/README.md:3-6]()

## System Architecture

### Overall Architecture

FinGPT Forecaster integrates data retrieval, processing, and language model inference in a pipeline architecture to generate financial predictions.

```mermaid
graph TD
    subgraph "Data Acquisition"
        YF["yfinance_API"]
        FB["finnhub_API"]
    end
    
    subgraph "Data Processing"
        DA["get_returns()"]
        NP["get_news()"]
        BF["get_basics()"]
        PC["get_all_prompts()"]
    end
    
    subgraph "Model Components"
        BASE["Llama-2-7b-chat-hf"]
        LORA["LoRA_Adapter"]
        INF["model.generate()"]
    end
    
    subgraph "Output Structure"
        PD["Positive_Developments"]
        PC["Potential_Concerns"]
        PRED["Price_Prediction"]
        AN["Analysis"]
    end
    
    YF --> DA
    FB --> NP
    FB --> BF
    DA --> PC
    NP --> PC
    BF --> PC
    PC --> INF
    BASE --> LORA
    LORA --> INF
    INF --> PD
    INF --> PC
    INF --> PRED
    INF --> AN
```

The system architecture consists of these key components:

1. **Data Acquisition**: Retrieves financial data from external APIs
2. **Data Processing**: Transforms raw data into structured formats
3. **Model Components**: Fine-tuned language model with LoRA adapters
4. **Output Structure**: Structured financial analysis and predictions

Sources:
- [fingpt/FinGPT_Forecaster/README.md:4-6]()
- [fingpt/FinGPT_Forecaster/prepare_data.ipynb:9-24]()
- [fingpt/FinGPT_Forecaster/demo.ipynb:18-34]()

### Data Flow Architecture

The following diagram illustrates how data flows through the system:

```mermaid
flowchart TD
    subgraph "Input Parameters"
        TICKER["ticker_symbol"]
        DATE["prediction_date"]
        WEEKS["past_weeks_count"]
        BASICS["include_basics_flag"]
    end

    subgraph "Data Acquisition"
        TICKER --> STOCK["get_stock_data()"]
        DATE --> STOCK
        WEEKS --> STOCK
        STOCK --> NEWS["get_news()"]
        NEWS --> BASIC["get_basics()"]
        BASIC --> DATA["Processed Data"]
    end

    subgraph "Prompt Construction"
        DATA --> COMPANY["get_company_prompt()"]
        DATA --> HISTORY["Historical Data"]
        DATA --> FINANCIALS["Basic Financials"]
        COMPANY --> PROMPT["construct_prompt()"]
        HISTORY --> PROMPT
        FINANCIALS --> PROMPT
        BASICS --> PROMPT
    end

    subgraph "Model Inference"
        PROMPT --> TOKEN["tokenizer()"]
        TOKEN --> GENERATE["model.generate()"]
        GENERATE --> PARSE["parse_answer()"]
    end

    PARSE --> OUTPUT["Structured Output"]
```

This data flow shows how user inputs are transformed into financial data, structured into prompts, processed by the model, and formatted as output.

Sources:
- [fingpt/FinGPT_Forecaster/app.py:229-269]()
- [fingpt/FinGPT_Forecaster/utils.py:76-109]()

## Data Acquisition and Processing

### Data Sources

FinGPT Forecaster utilizes two primary data sources:

1. **yfinance API**: Provides historical stock price data, including opening and closing prices, volume, and other metrics.
2. **finnhub API**: Supplies company news, basic financial information, and company profiles.

The system collects data on a weekly basis, as the forecasting is designed to predict weekly price movements.

Sources:
- [fingpt/FinGPT_Forecaster/prepare_data.ipynb:9-24]()
- [fingpt/FinGPT_Forecaster/app.py:18-19]()

### Data Processing Pipeline

```mermaid
flowchart TD
    subgraph "Raw Data Collection"
        SYMBOL["ticker_symbol"] --> RETURNS["get_returns()"]
        RETURNS --> PRICE["Weekly Price Data"]
        SYMBOL --> NEWS["get_news()"]
        NEWS --> ARTICLES["News Articles"]
        SYMBOL --> BASICS["get_basics()"]
        BASICS --> FINANCIALS["Financial Metrics"]
    end

    subgraph "Data Transformation"
        PRICE --> BIN["bin_mapping()"]
        BIN --> BINS["Return Bins (U1, U2, D1, etc.)"]
        ARTICLES --> FILTER["News Filtering"]
        FILTER --> SAMPLE["sample_news()"]
        SAMPLE --> SELECTED["Selected News Items"]
        FINANCIALS --> FORMAT["Format Financials"]
        FORMAT --> METRICS["Key Financial Metrics"]
    end

    subgraph "Prompt Assembly"
        BINS --> PROMPT["get_all_prompts()"]
        SELECTED --> PROMPT
        METRICS --> PROMPT
        PROMPT --> FINAL["Final Prompt Structure"]
    end
```

The data processing involves several key functions:

1. `get_returns()`: Retrieves historical stock prices and calculates weekly returns, which are then mapped to categorical bins using `bin_mapping()`.
2. `get_news()`: Collects and filters news articles relevant to the company within specified time periods.
3. `get_basics()`: Gathers basic financial metrics from company reports.
4. `get_all_prompts()`: Assembles the processed data into a structured prompt format for the model.

Sources:
- [fingpt/FinGPT_Forecaster/prepare_data.ipynb:60-161]()
- [fingpt/FinGPT_Forecaster/prompt.py:75-103]()
- [fingpt/FinGPT_Forecaster/data_infererence_fetch.py:14-119]()

### Return Categorization

Weekly stock returns are mapped to categorical bins using the `bin_mapping()` function:

| Bin Label | Meaning |
|-----------|---------|
| U1 | Up by 0-1% |
| U2 | Up by 1-2% |
| U3 | Up by 2-3% |
| U4 | Up by 3-4% |
| U5 | Up by 4-5% |
| U5+ | Up by more than 5% |
| D1 | Down by 0-1% |
| D2 | Down by 1-2% |
| D3 | Down by 2-3% |
| D4 | Down by 3-4% |
| D5 | Down by 4-5% |
| D5+ | Down by more than 5% |

This binning helps standardize the prediction task and provides a consistent format for model outputs.

Sources:
- [fingpt/FinGPT_Forecaster/prepare_data.ipynb:60-65]()
- [fingpt/FinGPT_Forecaster/prompt.py:81-95]()

## Model Architecture and Fine-tuning

### Base Model

FinGPT Forecaster is built on the Llama-2-7b-chat-hf model, a large language model with 7 billion parameters developed by Meta AI. The model is specifically designed for conversational tasks and provides a strong foundation for financial analysis.

Sources:
- [fingpt/FinGPT_Forecaster/README.md:5]()
- [fingpt/FinGPT_Forecaster/demo.ipynb:43-52]()

### Fine-tuning with LoRA

The system uses Low-Rank Adaptation (LoRA) for efficient fine-tuning. LoRA enables parameter-efficient adaptation of large language models by adding small, trainable rank decomposition matrices to certain layers while keeping most of the base model frozen.

```mermaid
flowchart TD
    subgraph "Base Model Components"
        LLM["Llama-2-7b-chat-hf"]
        FROZEN["Frozen_Parameters"]
        LLM --> FROZEN
    end

    subgraph "LoRA Configuration"
        CONFIG["LoraConfig
        task_type: CAUSAL_LM
        r: 8
        lora_alpha: 16
        lora_dropout: 0.1"]
        
        TARGETS["Target_Modules:
        q_proj, k_proj, v_proj,
        o_proj, gate_proj, 
        up_proj, down_proj"]
        
        CONFIG --> TARGETS
    end

    subgraph "Training Process"
        PEFT["get_peft_model()"]
        TRAINER["HF_Trainer"]
        EVAL["GenerationEvalCallback"]
    end

    FROZEN --> PEFT
    TARGETS --> PEFT
    PEFT --> TRAINER
    TRAINER --> EVAL
    EVAL --> METRICS["Evaluation_Metrics"]
```

The LoRA configuration in FinGPT Forecaster targets key attention and MLP layers:

```python
peft_config = LoraConfig(
    task_type=TaskType.CAUSAL_LM,
    inference_mode=False,
    r=8,
    lora_alpha=16,
    lora_dropout=0.1,
    target_modules=lora_module_dict[args.base_model],
    bias='none',
)
```

The target modules are defined in the `lora_module_dict`:

```python
lora_module_dict = {
    'chatglm2': ['query_key_value'],
    'llama2': [
        'q_proj', 'k_proj', 'v_proj',
        'o_proj', 'gate_proj', 'up_proj', 'down_proj',
    ],
}
```

Sources:
- [fingpt/FinGPT_Forecaster/train_lora.py:157-166]()
- [fingpt/FinGPT_Forecaster/utils.py:9-16]()
- [fingpt/FinGPT_Forecaster/demo.ipynb:61-64]()

### Training Process

The training process uses the Hugging Face `Trainer` class with a custom evaluation callback to monitor generation quality:

1. The base model is loaded and prepared for LoRA fine-tuning
2. Training data is processed and tokenized
3. A custom `GenerationEvalCallback` evaluates model performance during training
4. The model is trained using DeepSpeed for efficient multi-GPU training

The training script supports configuration of hyperparameters including learning rate, batch size, number of epochs, and warm-up ratio.

Sources:
- [fingpt/FinGPT_Forecaster/train_lora.py:34-80]()
- [fingpt/FinGPT_Forecaster/train_lora.py:126-195]()
- [fingpt/FinGPT_Forecaster/train.sh:6-21]()

## Prompt Engineering

### System Prompt

FinGPT Forecaster uses a carefully crafted system prompt to establish the role and output format:

```
You are a seasoned stock market analyst. Your task is to list the positive developments 
and potential concerns for companies based on relevant news and basic financials from 
the past weeks, then provide an analysis and prediction for the companies' stock price 
movement for the upcoming week. Your answer format should be as follows:

[Positive Developments]:
1. ...

[Potential Concerns]:
1. ...

[Prediction & Analysis]
Prediction: ...
Analysis: ...
```

This system prompt is defined in the `SYSTEM_PROMPT` constant and is prepended to user prompts during inference.

Sources:
- [fingpt/FinGPT_Forecaster/app.py:46-47]()
- [fingpt/FinGPT_Forecaster/data.py:203-207]()

### User Prompt Structure

```mermaid
graph TD
    subgraph "User Prompt Components"
        CI["Company_Introduction"]
        PD["Price_Data_History"]
        NEWS["News_Articles"]
        BF["Basic_Financials"]
        REQ["Analysis_Request"]
    end
    
    subgraph "Full Prompt Structure"
        SYS["System_Prompt"]
        USER["User_Prompt"]
        CI --> USER
        PD --> USER
        NEWS --> USER
        BF --> USER
        REQ --> USER
        SYS --> FULL["Complete_Prompt"]
        USER --> FULL
    end
    
    FULL --> MODEL["Model_Input"]
```

Each user prompt contains:

1. **Company Introduction**: Basic information about the company
   ```
   [Company Introduction]:
   
   {name} is a leading entity in the {industry} sector. Incorporated and publicly traded since {ipo}, the company has established its reputation as one of the key players in the market...
   ```

2. **Historical Price Data**: Weekly price movements
   ```
   From {start_date} to {end_date}, {name}'s stock price {increased/decreased} from {start_price} to {end_price}. Company news during this period are listed below:
   ```

3. **News Articles**: Selected headlines and summaries
   ```
   [Headline]: ...
   [Summary]: ...
   ```

4. **Basic Financials** (optional): Key financial metrics
   ```
   [Basic Financials]:
   {attr1}: {value1}
   {attr2}: {value2}
   ...
   ```

5. **Analysis Request**: Instruction for generating the prediction
   ```
   Based on all the information before {date}, let's first analyze the positive developments and potential concerns for {symbol}... Then make your prediction of the {symbol} stock price movement for next week ({period})...
   ```

The final prompt is wrapped with Llama-2 instruction format tags `[INST]`, `<<SYS>>`, etc.

Sources:
- [fingpt/FinGPT_Forecaster/README.md:80-106]()
- [fingpt/FinGPT_Forecaster/prompt.py:14-35]()
- [fingpt/FinGPT_Forecaster/prompt.py:97-103]()
- [fingpt/FinGPT_Forecaster/data.py:199-202]()

## Training Pipeline

### Dataset Creation

The training pipeline begins with creating a dataset from historical financial data:

```mermaid
flowchart TD
    subgraph "Raw Data Collection"
        SYMBOLS["Index_Symbols
        (DOW_30, CRYPTO, etc.)"] --> PREPARE["prepare_data_for_symbol()"]
        PREPARE --> CSV["Stock_CSV_Files"]
    end
    
    subgraph "Prompt Generation"
        CSV --> PROMPTS["get_all_prompts()"]
        PROMPTS --> GPT4["query_gpt4()"]
        GPT4 --> RESPONSES["GPT-4_Responses"]
    end
    
    subgraph "Dataset Formatting"
        RESPONSES --> FORMAT["gpt4_to_llama()"]
        FORMAT --> PAIRS["Instruction_Tuning_Pairs"]
        PAIRS --> DATASET["HuggingFace_Dataset"]
        DATASET --> SAVE["Save_to_Disk"]
    end
```

The dataset creation involves:

1. Collecting stock data for specified indices (e.g., DOW30, CRYPTO)
2. Generating prompts with historical data using `get_all_prompts()`
3. Getting high-quality responses from GPT-4 with `query_gpt4()`
4. Converting GPT-4 responses to Llama-2 format with `gpt4_to_llama()`
5. Creating a HuggingFace dataset with train/test splits

Sources:
- [fingpt/FinGPT_Forecaster/data_pipeline.py:12-67]()
- [fingpt/FinGPT_Forecaster/data.py:152-191]()
- [fingpt/FinGPT_Forecaster/data.py:210-293]()

### Training Execution

The training is executed using the `train_lora.py` script with DeepSpeed integration:

```bash
deepspeed \
--include localhost:2,3 \
train_lora.py \
--run_name dow30-llama2 \
--base_model llama2 \
--dataset dow30-20230601-20230930-llama \
--max_length 4096 \
--batch_size 1 \
--gradient_accumulation_steps 16 \
--learning_rate 5e-5 \
--num_epochs 5 \
--log_interval 10 \
--warmup_ratio 0.03 \
--scheduler constant \
--evaluation_strategy steps \
--ds_config config.json
```

The training supports various configuration options including:
- Base model selection
- Dataset selection
- Learning rate and scheduler
- Batch size and gradient accumulation
- Evaluation strategy

Sources:
- [fingpt/FinGPT_Forecaster/train.sh:6-21]()
- [fingpt/FinGPT_Forecaster/train_lora.py:198-222]()

## Inference and Deployment

### Inference Pipeline

```mermaid
flowchart TD
    subgraph "Input Parameters"
        TICKER["ticker_symbol"]
        DATE["prediction_date"]
        WEEKS["past_weeks_count"]
        BASICS["use_basics_flag"]
    end

    subgraph "Data Retrieval and Processing"
        PARAMS["Input_Parameters"] --> PROMPT["construct_prompt()"]
        PROMPT --> TOKEN["tokenizer()"]
        TOKEN --> INPUTS["Model_Inputs"]
    end

    subgraph "Model Inference"
        INPUTS --> GENERATE["model.generate()"]
        GENERATE --> RAW["Raw_Output"]
        RAW --> PARSE["Parse_Response"]
    end

    PARSE --> OUTPUT["Structured_Output"]
```

The inference process involves:

1. Accepting input parameters (ticker, date, weeks count, basics flag)
2. Retrieving financial data and constructing a prompt
3. Tokenizing the prompt for model input
4. Generating a response with the fine-tuned model
5. Parsing the response into structured sections

Sources:
- [fingpt/FinGPT_Forecaster/app.py:229-272]()
- [fingpt/FinGPT_Forecaster/demo.ipynb:96-111]()

### Deployment Options

#### Gradio Web Interface

FinGPT Forecaster provides a Gradio-based web interface for easy interaction:

```mermaid
graph TD
    subgraph "User Interface Components"
        TICKER["Ticker_Textbox"] --> PREDICT["predict()"]
        DATE["Date_Textbox"] --> PREDICT
        WEEKS["Weeks_Slider"] --> PREDICT
        BASICS["Basics_Checkbox"] --> PREDICT
    end
    
    subgraph "Processing Pipeline"
        PREDICT --> PROMPT["construct_prompt()"]
        PROMPT --> MODEL["Forecaster_Model"]
        MODEL --> OUTPUT["Structured_Output"]
    end
    
    subgraph "Display Components"
        OUTPUT --> INFO["Information_Textbox"]
        OUTPUT --> RESPONSE["Response_Textbox"]
    end
```

The interface allows users to:
- Enter a ticker symbol
- Specify a date for prediction
- Select the number of past weeks to consider (1-4)
- Toggle inclusion of basic financials
- View structured analysis results

Sources:
- [fingpt/FinGPT_Forecaster/app.py:275-318]()
- [fingpt/FinGPT_Forecaster/README.md:8-26]()

#### Python API Integration

The system can be integrated into other applications via Python:

```python
# Load models
base_model = AutoModelForCausalLM.from_pretrained(
    'meta-llama/Llama-2-7b-chat-hf',
    trust_remote_code=True,
    device_map="auto",
    torch_dtype=torch.float16,
)
model = PeftModel.from_pretrained(base_model, 'FinGPT/fingpt-forecaster_dow30_llama2-7b_lora')
tokenizer = AutoTokenizer.from_pretrained('meta-llama/Llama-2-7b-chat-hf')

# Prepare prompt and generate
prompt = construct_prompt(ticker, date, n_weeks, use_basics)
inputs = tokenizer(prompt, return_tensors='pt')
inputs = {key: value.to(model.device) for key, value in inputs.items()}
res = model.generate(**inputs, max_length=4096)
output = tokenizer.decode(res[0], skip_special_tokens=True)
answer = re.sub(r'.*\[/INST\]\s*', '', output, flags=re.DOTALL)
```

Sources:
- [fingpt/FinGPT_Forecaster/README.md:36-73]()
- [fingpt/FinGPT_Forecaster/demo.ipynb:1-77]()

## Evaluation and Performance

### Evaluation Metrics

FinGPT Forecaster is evaluated using multiple metrics:

| Metric Type | Specific Metrics | Function |
|-------------|------------------|----------|
| Prediction Accuracy | Binary Accuracy | Proportion of correct up/down predictions |
| Prediction Accuracy | Mean Square Error (MSE) | Error in predicting percentage magnitude |
| Analysis Quality | ROUGE-1 Score | Unigram overlap with reference |
| Analysis Quality | ROUGE-2 Score | Bigram overlap with reference |
| Analysis Quality | ROUGE-L Score | Longest common subsequence with reference |

These metrics are calculated in the `calc_metrics()` function, which parses the model's output and compares it with ground truth references.

The `parse_answer()` function extracts structured information from the model's output, including:
- Positive developments
- Potential concerns
- Prediction (both binary direction and percentage)
- Analysis content

Sources:
- [fingpt/FinGPT_Forecaster/utils.py:76-109]()
- [fingpt/FinGPT_Forecaster/utils.py:125-161]()
- [fingpt/FinGPT_Forecaster/utils.py:112-122]()

## Technical Requirements

### Dependencies

FinGPT Forecaster requires the following dependencies:

```
torch==2.0.1
transformers==4.32.0
peft==0.5.0
pandas
yfinance
finnhub-python
nvidia-ml-py3
```

### API Requirements

- finnhub API key for financial data retrieval
- HuggingFace token for accessing Llama-2 models

### Hardware Recommendations

- GPU with at least 16GB VRAM for inference
- Multiple GPUs for training (the training script supports DeepSpeed for distributed training)

Sources:
- [fingpt/FinGPT_Forecaster/requirements.txt:1-7]()
- [fingpt/FinGPT_Forecaster/app.py:18-19]()
- [fingpt/FinGPT_Forecaster/train.sh:6-7]()

## Supported Market Indices

FinGPT Forecaster supports analysis of multiple market indices:

| Index | Description | Symbols |
|-------|-------------|---------|
| DOW_30 | Dow Jones Industrial Average | AXP, AMGN, AAPL, BA, etc. |
| EURO_STOXX_50 | European blue-chip stock index | ADS.DE, ADYEN.AS, AD.AS, etc. |
| CRYPTO | Major cryptocurrencies | BTC-USD, ETH-USD, ADA-USD, etc. |

The system has been primarily trained and tested on DOW30 stocks but has shown good generalization to other indices and individual stocks.

Sources:
- [fingpt/FinGPT_Forecaster/indices.py:1-27]()
- [fingpt/FinGPT_Forecaster/README.md:5]()

## Limitations and Considerations

FinGPT Forecaster has several important limitations to consider:

1. **Prediction Uncertainty**: Financial markets are inherently unpredictable, and no model can consistently forecast price movements with high accuracy.

2. **Data Dependency**: The system's performance depends on the quality and relevance of available news and financial data.

3. **News Sampling Effects**: Results can vary based on the randomly sampled news articles, potentially introducing bias.

4. **Model Limitations**: The system inherits the limitations of its base Llama-2 model, including potential biases and hallucinations.

5. **Research Purpose**: The system is designed primarily as a research tool and demonstration of AI capabilities in finance, not as a standalone financial advisor.

Sources:
- [fingpt/FinGPT_Forecaster/README.md:111]()
- [fingpt/FinGPT_Forecaster/app.py:309-317]()

## Conclusion

FinGPT Forecaster represents an innovative application of large language models to financial forecasting. By combining structured financial data with news analysis capabilities, it provides insights that can help inform investment decisions. The system demonstrates the potential of AI in financial analysis while acknowledging the inherent limitations of market prediction.

The modular architecture and efficient fine-tuning approach make it adaptable to different markets and extensible for future enhancements. Researchers and practitioners can leverage the codebase to explore further applications in financial AI.

---

