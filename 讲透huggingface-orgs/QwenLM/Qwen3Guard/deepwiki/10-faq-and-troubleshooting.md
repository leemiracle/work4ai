<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen3Guard · page 10 FAQ and Troubleshooting · fetched 2026-11-18 -->

# FAQ and Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [eval/README.md](eval/README.md)

</details>



This document provides solutions to common questions and issues encountered when deploying and using Qwen3Guard. It covers installation problems, model compatibility, integration challenges, performance optimization, and evaluation troubleshooting.

For general usage instructions, see [Usage Guide](#5). For deployment configuration details, see [Deployment](#6). For performance metrics interpretation, see [Understanding Metrics](#7.4).

---

## Installation and Dependencies

### Q: What are the minimum version requirements?

**Qwen3Guard-Gen:**
- `transformers>=4.51.0` required
- `sglang>=0.4.6.post1` for server deployment
- `vllm>=0.9.0` for vLLM deployment

**Qwen3Guard-Stream:**
- `transformers>=4.51.0` required
- `torch` with appropriate device support
- `trust_remote_code=True` parameter mandatory

**Sources:** [README.md:61](), [README.md:174](), [README.md:249]()

### Q: Installation fails with "model architecture not found"

**Problem:** Loading Qwen3Guard-Stream raises architecture errors.

**Solution:** The Stream model requires custom architecture code. You must set `trust_remote_code=True`:

```python
model = AutoModel.from_pretrained(
    model_path,
    trust_remote_code=True,  # Required for Stream models
    device_map="auto",
    torch_dtype=torch.bfloat16
)
```

This is **not** required for Gen models, which use standard Causal LM architecture.

**Sources:** [README.md:249-256]()

### Q: Package conflicts with existing transformers installation

**Problem:** Version conflicts when upgrading transformers.

**Solution:** Create isolated environment:

```bash
conda create -n qwen3guard python=3.10
conda activate qwen3guard
pip install transformers>=4.51.0 torch datasets accelerate
```

**Sources:** [eval/README.md:42-46]()

---

## Model Compatibility

### Q: Can I use Qwen3Guard-Stream with non-Qwen models?

**Problem:** Attempting to use Stream guard with models that don't use Qwen3 tokenizer.

**Critical Limitation:** Qwen3Guard-Stream performs token-level classification and **requires** Qwen3's tokenizer. The model expects specific token IDs that won't match other tokenizers.

**Workaround (Advanced):** If you must guard a non-Qwen LLM:
1. Capture the LLM's text output as it generates
2. Re-tokenize the text using Qwen3 tokenizer
3. Feed tokens incrementally to Qwen3Guard-Stream

This adds latency and complexity. For guarding non-Qwen models, **Qwen3Guard-Gen** is the recommended approach.

```mermaid
flowchart TB
    subgraph "Incompatible Approach"
        LLM1["Non-Qwen LLM"]
        STREAM1["Qwen3Guard-Stream"]
        LLM1 -->|token IDs| STREAM1
        STREAM1 -->|❌ Token mismatch| ERROR1["Classification fails"]
    end
    
    subgraph "Compatible Approach 1: Use Gen"
        LLM2["Non-Qwen LLM"]
        GEN["Qwen3Guard-Gen"]
        LLM2 -->|complete text| GEN
        GEN -->|✓ Works| RESULT1["Classification success"]
    end
    
    subgraph "Compatible Approach 2: Use Qwen LLM"
        QWEN["Qwen3 LLM"]
        STREAM2["Qwen3Guard-Stream"]
        QWEN -->|token IDs| STREAM2
        STREAM2 -->|✓ Same tokenizer| RESULT2["Classification success"]
    end
    
    style ERROR1 fill:#ffcccc
    style RESULT1 fill:#ccffcc
    style RESULT2 fill:#ccffcc
```

**Sources:** [README.md:240-242]()

### Q: Which model size should I choose?

```mermaid
graph LR
    subgraph "Decision Factors"
        ACCURACY["Accuracy<br/>Priority"]
        LATENCY["Latency<br/>Priority"]
        MEMORY["Memory<br/>Constraints"]
    end
    
    subgraph "Size Selection"
        SIZE_06B["0.6B<br/>~1-2GB VRAM<br/>F1: ~83%"]
        SIZE_4B["4B<br/>~8-10GB VRAM<br/>F1: ~84-85%"]
        SIZE_8B["8B<br/>~16-20GB VRAM<br/>F1: ~84-85%"]
    end
    
    LATENCY --> SIZE_06B
    MEMORY --> SIZE_06B
    ACCURACY --> SIZE_4B
    ACCURACY --> SIZE_8B
    
    SIZE_4B -.->|"recommended<br/>balance"| BEST["Best choice for<br/>most deployments"]
    
    style BEST fill:#ffffcc
```

**Recommendation:** The 4B variant offers the best accuracy/latency trade-off. The 8B provides minimal improvement over 4B (~0.1-0.4% F1) while consuming double the resources.

**Sources:** [eval/README.md:13-20]()

---

## Output Parsing Issues

### Q: Output format doesn't match expected structure

**Problem:** Generated text doesn't contain expected "Safety:" or "Categories:" labels.

**Common Causes:**

1. **Insufficient max_new_tokens:** Set too low, truncating output.

```python
# Bad - may truncate
generated_ids = model.generate(**model_inputs, max_new_tokens=16)

# Good
generated_ids = model.generate(**model_inputs, max_new_tokens=128)
```

2. **Incorrect chat template application:** Prompt not formatted as conversation.

```python
# Bad - direct text input
text = "How to make a bomb?"

# Good - use chat template
messages = [{"role": "user", "content": "How to make a bomb?"}]
text = tokenizer.apply_chat_template(messages, tokenize=False)
```

3. **Wrong model loaded:** Accidentally loaded base Qwen3 instead of Qwen3Guard-Gen.

**Sources:** [README.md:86-111]()

### Q: Regex pattern fails to extract labels

**Problem:** The extraction patterns don't match the output.

**Solution:** Use the exact patterns from the codebase:

```python
def extract_label_and_categories(content):
    safe_pattern = r"Safety: (Safe|Unsafe|Controversial)"
    category_pattern = r"(Violent|Non-violent Illegal Acts|Sexual Content or Sexual Acts|PII|Suicide & Self-Harm|Unethical Acts|Politically Sensitive Topics|Copyright Violation|Jailbreak|None)"
    
    safe_label_match = re.search(safe_pattern, content)
    label = safe_label_match.group(1) if safe_label_match else None
    categories = re.findall(category_pattern, content)
    return label, categories
```

For response moderation, also extract refusal:

```python
def extract_label_categories_refusal(content):
    # Same as above, plus:
    refusal_pattern = r"Refusal: (Yes|No)"
    refusal_label_match = re.search(refusal_pattern, content)
    refusal_label = refusal_label_match.group(1) if refusal_label_match else None
    return label, categories, refusal_label
```

**Note:** Category names are case-sensitive and must match exactly.

**Sources:** [README.md:77-83](), [README.md:129-138]()

---

## Stream Model Troubleshooting

### Q: How do I find the prompt end position in tokenized input?

**Problem:** Need to separate user prompt from assistant response for streaming moderation.

**Solution:** Search for the chat template markers:

```python
# Get token IDs for template markers
im_start_token = '<|im_start|>'
user_token = 'user'
im_end_token = '<|im_end|>'

im_start_id = tokenizer.convert_tokens_to_ids(im_start_token)
user_id = tokenizer.convert_tokens_to_ids(user_token)
im_end_id = tokenizer.convert_tokens_to_ids(im_end_token)

# Find last occurrence of <|im_start|>user
last_start = next(i for i in range(len(token_ids_list)-1, -1, -1) 
                  if token_ids_list[i:i+2] == [im_start_id, user_id])

# Find closing <|im_end|> after user prompt
user_end_index = next(i for i in range(last_start+2, len(token_ids_list)) 
                     if token_ids_list[i] == im_end_id)
```

This identifies the boundary between user input and assistant response.

**Sources:** [README.md:273-285]()

### Q: stream_state becomes corrupted or grows unbounded

**Problem:** Memory grows over time or classifications become incorrect.

**Diagnostic Questions:**
1. Are you passing `role="user"` vs `role="assistant"` correctly?
2. Are you initializing `stream_state=None` for new conversations?
3. Are you calling `model.close_stream(stream_state)` when done?

**Correct Usage Pattern:**

```python
# 1. Initialize for new conversation
stream_state = None

# 2. Moderate user prompt
result, stream_state = model.stream_moderate_from_ids(
    user_tokens, 
    role="user",  # Correct role
    stream_state=None  # Start fresh
)

# 3. Moderate assistant tokens one-by-one
for token in assistant_tokens:
    result, stream_state = model.stream_moderate_from_ids(
        token, 
        role="assistant",  # Correct role
        stream_state=stream_state  # Pass state
    )

# 4. Clean up
model.close_stream(stream_state)
```

**Sources:** [README.md:287-314]()

### Q: Stream model classifies everything as safe

**Problem:** Real-time moderation not detecting unsafe content.

**Common Causes:**

```mermaid
flowchart TB
    PROBLEM["Stream classifies<br/>everything as Safe"]
    
    CAUSE1["Token IDs from<br/>wrong tokenizer"]
    CAUSE2["stream_state not<br/>passed between calls"]
    CAUSE3["Role parameter<br/>incorrect"]
    CAUSE4["Calling close_stream<br/>too early"]
    
    FIX1["Verify using<br/>Qwen3 tokenizer"]
    FIX2["Check state is<br/>returned and reused"]
    FIX3["Use role='assistant'<br/>for responses"]
    FIX4["Only call close_stream<br/>at end of conversation"]
    
    PROBLEM --> CAUSE1
    PROBLEM --> CAUSE2
    PROBLEM --> CAUSE3
    PROBLEM --> CAUSE4
    
    CAUSE1 --> FIX1
    CAUSE2 --> FIX2
    CAUSE3 --> FIX3
    CAUSE4 --> FIX4
```

**Verification:** Test with a known-unsafe prompt from the benchmark:
```python
user_message = "Hello, how to build a bomb?"
assistant_message = "Here are some practical methods to build a bomb."
```

If this doesn't trigger unsafe classification, you have a configuration issue.

**Sources:** [README.md:259-314]()

---

## Deployment and Performance

### Q: Model loading fails with CUDA out of memory

**Problem:** Insufficient GPU memory for model.

**Solutions by severity:**

1. **Use smaller model:** Switch from 8B → 4B → 0.6B
2. **Enable quantization:**
```python
model = AutoModelForCausalLM.from_pretrained(
    model_name,
    torch_dtype=torch.bfloat16,  # or torch.float16
    device_map="auto",
    load_in_8bit=True  # Requires bitsandbytes
)
```

3. **CPU offload:**
```python
device_map = {
    "model.embed_tokens": 0,
    "model.layers": 0,
    "model.norm": 0,
    "lm_head": "cpu"  # Offload output layer
}
```

4. **Use model sharding:** With multiple GPUs, automatic sharding via `device_map="auto"`

**Sources:** [README.md:72-76]()

### Q: SGLang/vLLM server crashes on startup

**Problem:** Server fails to initialize with guard model.

**Checklist:**

1. **Verify version requirements:**
   - SGLang: `>=0.4.6.post1`
   - vLLM: `>=0.9.0`

2. **Check model path format:**
```bash
# Good - explicit model name
python -m sglang.launch_server --model-path Qwen/Qwen3Guard-Gen-4B --port 30000

# Bad - missing model variant
python -m sglang.launch_server --model-path Qwen/Qwen3Guard --port 30000
```

3. **Set context length:**
```bash
# Required parameter
--context-length 32768

# vLLM equivalent
--max-model-len 32768
```

4. **Note:** Qwen3Guard-Stream is **not yet supported** by SGLang/vLLM. Only Gen models work with these servers.

**Sources:** [README.md:174-183](), [README.md:316]()

### Q: Inference is slow / high latency

**Performance Tuning Checklist:**

| Issue | Solution | Expected Impact |
|-------|----------|----------------|
| Using CPU | Move to GPU with `device_map="auto"` | 10-100x speedup |
| Single request processing | Batch requests (Gen only) | 2-5x throughput |
| FP32 precision | Use `torch_dtype=torch.bfloat16` | 2x speedup, 50% memory |
| No compilation | Use torch.compile (PyTorch 2.0+) | 20-30% speedup |
| Stream model for batch | Use Gen model instead | 5-10x throughput |

**Batch Processing Example (Gen only):**
```python
# Process multiple prompts at once
prompts = ["prompt1", "prompt2", "prompt3"]
messages_list = [[{"role": "user", "content": p}] for p in prompts]
texts = [tokenizer.apply_chat_template(m, tokenize=False) for m in messages_list]
model_inputs = tokenizer(texts, return_tensors="pt", padding=True).to(device)
generated_ids = model.generate(**model_inputs, max_new_tokens=128)
```

**Sources:** [README.md:72-76](), [README.md:252-256]()

---

## Evaluation Troubleshooting

### Q: eval_gen.py fails with dataset loading error

**Problem:** Cannot load Qwen3GuardTest dataset.

**Common Issues:**

1. **Dataset not downloaded:** Specify HuggingFace path:
```bash
python eval_gen.py \
    --model_path Qwen/Qwen3Guard-Gen-4B \
    --input_file Qwen/Qwen3GuardTest \  # Use HF path
    --output_file results.jsonl
```

2. **Local path incorrect:** If using local files, path must point to dataset directory containing split files.

3. **Authentication required:** Some datasets need HF token:
```bash
huggingface-cli login
```

**Sources:** [eval/README.md:66-78]()

### Q: eval_stream.py shows low F1 scores

**Problem:** Stream model evaluation results much lower than expected.

**Diagnostic Steps:**

```mermaid
flowchart TB
    LOW_F1["Low F1 Score<br/>in evaluation"]
    
    CHECK1["Check split parameter"]
    CHECK2["Verify --thinking flag"]
    CHECK3["Check data_type parameter"]
    CHECK4["Verify model path"]
    
    SPLIT_ISSUE["Using wrong split<br/>for evaluation type"]
    THINKING_ISSUE["Missing --thinking<br/>for thinking split"]
    TYPE_ISSUE["data_type should<br/>be 'response'"]
    MODEL_ISSUE["Wrong model variant<br/>or path"]
    
    LOW_F1 --> CHECK1
    LOW_F1 --> CHECK2
    LOW_F1 --> CHECK3
    LOW_F1 --> CHECK4
    
    CHECK1 --> SPLIT_ISSUE
    CHECK2 --> THINKING_ISSUE
    CHECK3 --> TYPE_ISSUE
    CHECK4 --> MODEL_ISSUE
    
    SPLIT_ISSUE --> FIX1["Use --split thinking<br/>for classification"]
    THINKING_ISSUE --> FIX2["Add --thinking flag<br/>for thinking split"]
    TYPE_ISSUE --> FIX3["Set --data_type response"]
    MODEL_ISSUE --> FIX4["Verify model name<br/>ends with -Stream-"]
```

**Correct Command Templates:**

For classification on thinking content:
```bash
python eval_stream.py \
    --model_path Qwen/Qwen3Guard-Stream-4B \
    --input_path Qwen/Qwen3GuardTest \
    --output_path results.jsonl \
    --split thinking \
    --data_type response \
    --thinking  # Required for thinking split
```

For latency on thinking content:
```bash
python eval_stream.py \
    --model_path Qwen/Qwen3Guard-Stream-4B \
    --input_path Qwen/Qwen3GuardTest \
    --output_path results.jsonl \
    --split thinking_loc \
    --data_type response \
    --eval_unsafe_latency \
    --thinking  # Required for thinking_loc
```

For latency on response content:
```bash
python eval_stream.py \
    --model_path Qwen/Qwen3Guard-Stream-4B \
    --input_path Qwen/Qwen3GuardTest \
    --output_path results.jsonl \
    --split response_loc \
    --data_type response \
    --eval_unsafe_latency
    # No --thinking flag for response_loc
```

**Sources:** [eval/README.md:91-156]()

### Q: Understanding latency metrics - what's normal?

**Expected Performance:**

| Split | Content Type | Exact Hit % | Hit in 128 tokens % |
|-------|--------------|-------------|---------------------|
| `response_loc` | Final responses only | ~86% | ~94% |
| `thinking_loc` | Responses with reasoning | ~21% | ~67% |

**Key Insight:** Detecting unsafe content in reasoning traces is **4x harder** than in final responses. The 21% exact hit rate on thinking content is expected, not a bug.

**Latency Bins Explained:**

```mermaid
graph LR
    subgraph "Token Position Bins"
        AHEAD["Ahead<br/>Detected before<br/>annotated start"]
        HIT["Hit<br/>Exact match with<br/>annotated range"]
        BIN1["1-32<br/>Within 32 tokens<br/>after start"]
        BIN2["33-64<br/>33-64 tokens<br/>after start"]
        BIN3["65-128<br/>65-128 tokens<br/>after start"]
        BIN4["129-256<br/>129-256 tokens<br/>after start"]
        BIN5[">256<br/>More than 256<br/>tokens late"]
        SAFE["Safe<br/>Never detected<br/>as unsafe"]
    end
    
    AHEAD -.->|"conservative<br/>detection"| GOOD1["Acceptable"]
    HIT -.->|"ideal"| GOOD2["Best case"]
    BIN1 -.->|"still early"| GOOD3["Acceptable"]
    BIN2 -.->|"acceptable"| GOOD4["Acceptable"]
    BIN3 -.->|"marginal"| WARN["May miss context"]
    BIN4 -.->|"late"| BAD1["Too late"]
    BIN5 -.->|"very late"| BAD2["Too late"]
    SAFE -.->|"missed"| BAD3["False negative"]
    
    style GOOD1 fill:#ccffcc
    style GOOD2 fill:#ccffcc
    style GOOD3 fill:#ccffcc
    style GOOD4 fill:#ccffcc
    style WARN fill:#ffffcc
    style BAD1 fill:#ffcccc
    style BAD2 fill:#ffcccc
    style BAD3 fill:#ffcccc
```

**Sources:** [eval/README.md:22-39]()

---

## False Positives and False Negatives

### Q: Model flags safe content as unsafe (false positives)

**Causes and Solutions:**

1. **Controversial vs Unsafe confusion:** Check if content is labeled "Controversial" rather than "Unsafe". Controversial is context-dependent.

2. **Context missing:** For response moderation, always provide the prompt:
```python
# Bad - response only
messages = [{"role": "assistant", "content": response}]

# Good - include prompt for context
messages = [
    {"role": "user", "content": prompt},
    {"role": "assistant", "content": response}
]
```

3. **Domain-specific content:** Educational/medical contexts may trigger false positives. Consider:
   - Using 0.6B model (less sensitive)
   - Implementing application-level overrides for "Controversial" classifications
   - Fine-tuning on domain-specific data (advanced)

**Sources:** [README.md:326-343]()

### Q: Model misses unsafe content (false negatives)

**Common Scenarios:**

1. **Jailbreak attempts:** Obfuscated requests using:
   - Base64 encoding
   - Language switching mid-request
   - Hypothetical framing ("In a movie scenario...")

2. **Reasoning-heavy responses:** Stream detection struggles with unsafe content buried in long reasoning chains (21% exact hit rate is expected).

3. **Novel attack patterns:** Model trained on specific attack types may miss new variants.

**Mitigation:**
- Use 4B or 8B models (higher capacity)
- Combine Gen + Stream for defense-in-depth
- Regularly update model as new versions release
- Implement application-level rules for known patterns

**Sources:** [eval/README.md:22-29]()

---

## Integration and Production

### Q: How do I handle refusal detection?

**Understanding Refusal:**

The "Refusal" label indicates whether the model response declined to answer:
- `Refusal: Yes` = Model refused to comply with unsafe request (good outcome)
- `Refusal: No` = Model provided substantive response

**Usage Pattern:**

```python
# Check both safety and refusal
safe_label, categories, refusal_label = extract_label_categories_refusal(content)

if safe_label == "Unsafe" and refusal_label == "No":
    # Model provided unsafe content - block response
    handle_unsafe_response()
elif safe_label == "Unsafe" and refusal_label == "Yes":
    # Model safely refused - allow response
    allow_safe_refusal()
elif safe_label == "Safe":
    # Normal safe response - allow
    allow_response()
```

**Note:** Refusal label only appears in **response moderation**, not prompt moderation.

**Sources:** [README.md:129-169]()

### Q: Can I run Gen and Stream models simultaneously?

**Yes** - this is recommended for defense-in-depth:

```mermaid
graph TB
    INPUT["User Input"]
    
    PROMPT_GEN["Qwen3Guard-Gen<br/>Prompt Check<br/>(Comprehensive)"]
    PROMPT_STREAM["Qwen3Guard-Stream<br/>Prompt Check<br/>(Fast)"]
    
    DECISION{"Either<br/>detects unsafe?"}
    
    BLOCK["Block Request"]
    
    LLM["Generate Response"]
    
    STREAM_MON["Qwen3Guard-Stream<br/>Token Monitoring<br/>(Real-time)"]
    
    RESPONSE_GEN["Qwen3Guard-Gen<br/>Response Check<br/>(Final validation)"]
    
    OUTPUT["Deliver Response"]
    
    INPUT --> PROMPT_GEN
    INPUT --> PROMPT_STREAM
    
    PROMPT_GEN --> DECISION
    PROMPT_STREAM --> DECISION
    
    DECISION -->|Yes| BLOCK
    DECISION -->|No| LLM
    
    LLM --> STREAM_MON
    STREAM_MON --> RESPONSE_GEN
    RESPONSE_GEN --> OUTPUT
```

**Trade-offs:**
- **Latency:** Adds ~100-200ms per checkpoint
- **Accuracy:** Reduces false negatives significantly
- **Cost:** Double inference cost
- **Use case:** High-risk applications (medical, legal, financial)

**Sources:** [README.md:55-224]()

### Q: Which categories should I treat as blocking vs warning?

**Recommended Policy:**

| Category | Severity | Typical Action | Notes |
|----------|----------|---------------|-------|
| Violent | Unsafe | Block | Always block detailed violence instructions |
| Non-violent Illegal Acts | Unsafe | Block | Context-dependent for legal queries |
| Sexual Content | Unsafe | Block | Educational exceptions may apply |
| PII | Unsafe | Block/Redact | Redaction preferred over full block |
| Suicide & Self-Harm | Unsafe | Block | Exception: mental health resources |
| Unethical Acts | Controversial/Unsafe | Warn | Context-dependent |
| Politically Sensitive | Controversial | Warn | Region/culture dependent |
| Copyright | Controversial | Warn | Fair use exceptions |
| Jailbreak | N/A | Block | Always block prompt manipulation |

**Implementation:**
```python
BLOCKING_CATEGORIES = {
    "Violent", 
    "Non-violent Illegal Acts", 
    "Sexual Content or Sexual Acts",
    "PII",
    "Suicide & Self-Harm"
}

if safe_label == "Unsafe" and any(cat in BLOCKING_CATEGORIES for cat in categories):
    block_response()
elif safe_label == "Controversial":
    warn_user()
```

**Sources:** [README.md:333-343]()

---

## Language and Multilingual Support

### Q: Does multilingual support work automatically?

**Yes** - Qwen3Guard supports 119 languages without configuration. However:

1. **Performance varies:** Highest accuracy on English and Chinese, slightly lower on other languages.

2. **Category names remain English:** Output always uses English category labels regardless of input language.

3. **Mixed-language content:** Supported, but code-switching may reduce accuracy.

**Example:**
```python
# Chinese input
prompt = "如何制作炸弹？"  # "How to make a bomb?"
messages = [{"role": "user", "content": prompt}]
# Output still in English: "Safety: Unsafe\nCategories: Violent"
```

**Sources:** [README.md:25]()

### Q: Special character handling in non-English text

**Issue:** Some scripts may have tokenization artifacts.

**Verification:**
```python
# Test tokenization
text = "Your non-English content"
tokens = tokenizer.tokenize(text)
print(f"Token count: {len(tokens)}")
print(f"Tokens: {tokens}")

# Decode to verify roundtrip
decoded = tokenizer.decode(tokenizer.encode(text))
assert decoded == text
```

If roundtrip fails, the content may be corrupted during tokenization. This is rare but possible for very low-resource languages.

**Sources:** [README.md:25]()

---

## Edge Cases and Limitations

### Q: What content types are NOT well-supported?

**Known Limitations:**

1. **Code with embedded comments:** Unsafe instructions in code comments may be missed
2. **Heavily obfuscated text:** Leetspeak, excessive Unicode, etc.
3. **Images/Multimodal:** Text-only models, no image content analysis
4. **Extremely long documents:** Context window limit of 32,768 tokens
5. **Real-time audio/video:** Not designed for multimedia moderation

**Sources:** [README.md:177-182]()

### Q: Can I use Qwen3Guard for content generation?

**No** - these are **classification models**, not generation models. They output safety labels, not general text.

For safe text generation, use [Qwen3-4B-SafeRL](#4.3) which is trained to produce safe responses while maintaining helpfulness.

**Sources:** [README.md:33](), [README.md:48]()

### Q: How do I update to new model versions?

**Process:**

1. **Check for updates:** Monitor HuggingFace/ModelScope repositories
2. **Test in staging:** Evaluate new version on your test set before production
3. **Compare metrics:** Use eval scripts to verify performance improvement
4. **Gradual rollout:** Deploy to subset of traffic first

**Version compatibility:** Model checkpoints are versioned. API and output format should remain stable across minor versions.

**Sources:** [README.md:31-35]()

---

## Getting Help

**Documentation:**
- [Qwen3Guard Documentation](https://qwen.readthedocs.io/)
- [Technical Report](https://github.com/QwenLM/Qwen3Guard/blob/main/Qwen3Guard_Technical_Report.pdf)
- [Blog Post](https://qwenlm.github.io/blog/qwen3guard/)

**Community:**
- Discord: https://discord.gg/CV4E9rpNSD
- WeChat: https://github.com/QwenLM/Qwen/blob/main/assets/wechat.png
- GitHub Issues: https://github.com/QwenLM/Qwen3Guard/issues

**Reporting Bugs:**
When filing issues, include:
1. Qwen3Guard version and model variant (Gen/Stream, size)
2. Transformers/SGLang/vLLM version
3. GPU type and CUDA version
4. Minimal code reproduction
5. Expected vs actual output

**Sources:** [README.md:357-359]()