<!-- source: DeepWiki mcp.deepwiki.com · repo zou-group/textgrad · page 5 Usage Examples · fetched 2026-11-28 -->

# Usage Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/notebooks/Tutorial-Solution-Optimization.ipynb](examples/notebooks/Tutorial-Solution-Optimization.ipynb)
- [examples/notebooks/Tutorial-Test-Time-Loss-for-Code.ipynb](examples/notebooks/Tutorial-Test-Time-Loss-for-Code.ipynb)

</details>



This page provides practical examples demonstrating how to use TextGrad for various optimization tasks. TextGrad enables gradient-based optimization of text by treating language models as differentiable functions. We'll cover common usage patterns and concrete examples of how TextGrad can be applied to different scenarios.

For detailed information about specific components referenced in these examples, see [Core Components](#2).

## Common Usage Pattern

All TextGrad optimization tasks follow a similar pattern, inspired by PyTorch's workflow:

### Core TextGrad Workflow

```mermaid
flowchart LR
    A["tg.Variable(requires_grad=True)"] --> B["tg.get_engine() + tg.set_backward_engine()"]
    B --> C["tg.TextLoss() or tg.autograd.FormattedLLMCall()"]
    C --> D["tg.TGD(parameters=[...])"]
    D --> E["loss.backward() + optimizer.step()"]
    E --> F["Optimized Variable.value"]
```

The basic workflow involves:

1. **Create Variables** - Define `tg.Variable` instances with text to optimize, setting `requires_grad=True` for ones you want to update
2. **Configure Engine** - Use `tg.get_engine()` to create an LLM engine and `tg.set_backward_engine()` to configure gradient computation
3. **Define Loss** - Create a `tg.TextLoss` for simple evaluation or `tg.autograd.FormattedLLMCall` for structured prompting
4. **Create Optimizer** - Initialize a `tg.TGD` (Textual Gradient Descent) optimizer with your variables
5. **Optimization Loop** - Compute the loss, calculate gradients with `loss.backward()`, and update with `optimizer.step()`

Sources: [examples/notebooks/Tutorial-Solution-Optimization.ipynb:44-66](), [examples/notebooks/Tutorial-Test-Time-Loss-for-Code.ipynb:218-232]()

## Solution Optimization

TextGrad can optimize solutions to problems by iteratively improving them based on feedback from a language model. This example demonstrates optimizing a mathematical solution.

```mermaid
flowchart TD
    A["Initial Math Solution"] --> B["Variable(solution, requires_grad=True)"]
    B --> C["Define Loss Function"]
    C --> D["Compute Loss"]
    D --> E["loss.backward()"]
    E --> F["optimizer.step()"]
    F --> G["Improved Solution"]
```

### Example: Mathematical Solution Optimization

The following example optimizes a solution to a quadratic equation:

1. First, create a variable with an initial solution:

```python
initial_solution = """To solve the equation 3x^2 - 7x + 2 = 0, we use the quadratic formula:
x = (-b ± √(b^2 - 4ac)) / 2a
a = 3, b = -7, c = 2
x = (7 ± √((-7)^2 + 4(3)(2))) / 6
x = (7 ± √73) / 6
The solutions are:
x1 = (7 + √73)
x2 = (7 - √73)"""

solution = tg.Variable(initial_solution, 
                      requires_grad=True,
                      role_description="solution to the math question")
```

2. Create a loss function to evaluate the solution:

```python
loss_system_prompt = tg.Variable("""You will evaluate a solution to a math question. 
Do not attempt to solve it yourself, do not give a solution, only identify errors. Be super concise.""",
                                requires_grad=False,
                                role_description="system prompt")
                             
loss_fn = tg.TextLoss(loss_system_prompt)
optimizer = tg.TGD([solution])
```

3. Perform the optimization:

```python
loss = loss_fn(solution)
loss.backward()
optimizer.step()
```

4. The solution is now improved, with errors corrected:

```
To solve the equation 3x^2 - 7x + 2 = 0, we use the quadratic formula:
x = (-b ± √(b^2 - 4ac)) / 2a

Given:
a = 3, b = -7, c = 2

Substitute the values into the formula:
x = (7 ± √((-7)^2 - 4(3)(2))) / 6
x = (7 ± √(49 - 24)) / 6
x = (7 ± √25) / 6
x = (7 ± 5) / 6

The solutions are:
x1 = (7 + 5) / 6 = 12 / 6 = 2
x2 = (7 - 5) / 6 = 2 / 6 = 1/3
```

Sources: [examples/notebooks/Tutorial-Solution-Optimization.ipynb:46-125]()

## Code Optimization

TextGrad can optimize code snippets to improve efficiency, readability, or correctness. This example demonstrates optimizing a function to improve its time complexity.

```mermaid
flowchart TD
    A["Initial Code Implementation"] --> B["Variable(code, requires_grad=True)"]
    C["Problem Description"] --> D["FormattedLLMCall"]
    B --> D
    D --> E["loss = loss_fn(problem, code)"]
    E --> F["loss.backward()"]
    F --> G["optimizer.step()"]
    G --> H["Optimized Code"]
```

### Example: Optimizing a Longest Increasing Subsequence Algorithm

This example demonstrates how to optimize a code implementation for finding the longest increasing subsequence:

1. First, define the problem and initial code implementation:

```python
problem_text = """Longest Increasing Subsequence (LIS)

Problem Statement:
Given a sequence of integers, find the length of the longest subsequence that is strictly increasing..."""

initial_solution = """
def longest_increasing_subsequence(nums):
    n = len(nums)
    dp = [1] * n
    
    for i in range(1, n):
        for j in range(i):
            if nums[i] > nums[j]:
                dp[i] = max(dp[i], dp[j] + 1)
    
    max_length = max(dp)
    lis = []
    
    for i in range(n - 1, -1, -1):
        if dp[i] == max_length:
            lis.append(nums[i])
            max_length -= 1
    
    return len(lis[::-1])
"""
```

2. Create variables and optimizer:

```python
code = tg.Variable(value=initial_solution,
                  requires_grad=True,
                  role_description="code instance to optimize")

problem = tg.Variable(problem_text, 
                     requires_grad=False, 
                     role_description="the coding problem")

optimizer = tg.TGD(parameters=[code])
```

3. Define a structured loss function using `FormattedLLMCall`:

```python
loss_system_prompt = "You are a smart language model that evaluates code snippets..."
loss_system_prompt = tg.Variable(loss_system_prompt, requires_grad=False, 
                                role_description="system prompt to the loss function")

instruction = """Think about the problem and the code snippet. Does the code solve the problem? What is the runtime complexity?"""

format_string = "{instruction}\nProblem: {problem}\nCurrent Code: {code}"
format_string = format_string.format(instruction=instruction)

fields = {"problem": None, "code": None}
formatted_llm_call = tg.autograd.FormattedLLMCall(engine=llm_engine,
                                                 format_string=format_string,
                                                 fields=fields,
                                                 system_prompt=loss_system_prompt)

def loss_fn(problem: tg.Variable, code: tg.Variable) -> tg.Variable:
    inputs = {"problem": problem, "code": code}
    
    return formatted_llm_call(inputs=inputs,
                             response_role_description=f"evaluation of the {code.get_role_description()}")
```

4. Perform optimization:

```python
loss = loss_fn(problem, code)
loss.backward()
optimizer.step()
```

5. The result is an optimized implementation with O(n log n) time complexity:

```python
import bisect

def longest_increasing_subsequence(nums):
    if not nums:
        return 0
    
    tails = []
    
    for num in nums:
        pos = bisect.bisect_left(tails, num)
        if pos == len(tails):
            tails.append(num)
        else:
            tails[pos] = num
    
    return len(tails)
```

This optimization results in significantly improved performance, with runtime reduced from several seconds to milliseconds for large inputs.

Sources: [examples/notebooks/Tutorial-Test-Time-Loss-for-Code.ipynb:126-622]()

## TextGrad Variable and Computation Graph

When working with TextGrad, it's important to understand how variables form a computation graph that allows gradients to flow backward. The following diagram illustrates a typical computation graph for the code optimization example:

```mermaid
graph TD
    subgraph "Variables"
        CodeVar["Variable: code\nrequires_grad=True"] 
        ProblemVar["Variable: problem\nrequires_grad=False"]
        SystemVar["Variable: system_prompt\nrequires_grad=False"]
    end
    
    subgraph "Processing"
        FormattedCall["FormattedLLMCall"]
        LLMEngine["LLM Engine\n(e.g., gpt-4o)"]
    end
    
    subgraph "Results"
        LossVar["Variable: loss/evaluation\ncontains model critique"]
        Gradients["Gradients on 'code' variable\nsuggestions for improvement"]
    end
    
    CodeVar --> FormattedCall
    ProblemVar --> FormattedCall
    SystemVar --> FormattedCall
    FormattedCall --> LLMEngine
    LLMEngine --> LossVar
    LossVar --> |"backward()"|Gradients
    Gradients --> |"optimizer.step()"|CodeVar
```

Sources: [examples/notebooks/Tutorial-Test-Time-Loss-for-Code.ipynb:268-283](), [examples/notebooks/Tutorial-Test-Time-Loss-for-Code.ipynb:327-456]()

## Additional Usage Examples

TextGrad supports a variety of optimization tasks beyond the examples shown above. For detailed information on these use cases, refer to the following pages:

- **Solution Optimization**: For more advanced examples of optimizing solutions, see [Solution Optimization](#5.1)
- **Code Optimization**: For more techniques on test-time code optimization, see [Code Optimization](#5.2)
- **Prompt Optimization**: For examples of optimizing prompts for LLMs, see [Prompt Optimization](#5.3)
- **Multimodal Optimization**: For optimizing text responses to multimodal inputs, see [Multimodal Optimization](#5.4)
- **Local Model Usage**: For using TextGrad with locally hosted models, see [Local Model Usage](#5.5)

## Optimization Process Visualization

The following diagram illustrates the complete optimization process in TextGrad, from initialization to obtaining optimized text:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Var as "Variable"
    participant LLM as "BlackboxLLM"
    participant Loss as "TextLoss"
    participant TGD as "TGD Optimizer"
    
    User->>Var: Create Variable(text, requires_grad=True)
    User->>LLM: Create BlackboxLLM(engine)
    User->>Loss: Create TextLoss(system_prompt)
    User->>TGD: Create TGD([variable])
    
    loop Optimization
        User->>Loss: loss = loss_fn(variable)
        Loss->>LLM: Forward pass through LLM
        LLM-->>Loss: LLM evaluation/critique
        User->>Loss: loss.backward()
        Loss->>Var: Compute gradients
        User->>TGD: optimizer.step()
        TGD->>Var: Update variable value
    end
    
    User->>Var: Get optimized text
```

Sources: [examples/notebooks/Tutorial-Solution-Optimization.ipynb:90-125](), [examples/notebooks/Tutorial-Test-Time-Loss-for-Code.ipynb:493-622]()

## Conclusion

TextGrad provides a flexible framework for optimizing text using gradient-based methods, similar to how traditional deep learning frameworks optimize numerical parameters. The examples above demonstrate the core usage patterns, but TextGrad can be applied to many other text optimization scenarios as well.

For most applications, you'll follow a consistent pattern of creating variables, defining loss functions, calculating gradients with `backward()`, and updating variables with the optimizer's `step()` method.

---

