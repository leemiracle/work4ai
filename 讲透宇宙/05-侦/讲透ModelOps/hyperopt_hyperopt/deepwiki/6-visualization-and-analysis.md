<!-- source: DeepWiki mcp.deepwiki.com · repo hyperopt/hyperopt · page 6 Visualization and Analysis · fetched 2026-11-28 -->

# Visualization and Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hyperopt/hp.py](hyperopt/hp.py)
- [hyperopt/plotting.py](hyperopt/plotting.py)
- [hyperopt/pyll_utils.py](hyperopt/pyll_utils.py)

</details>



This document covers the visualization and analysis capabilities in Hyperopt, detailing the functions and utilities available for interpreting optimization results. These tools help you understand the performance of different hyperparameter configurations, analyze optimization progress, and visualize relationships between parameters and performance metrics.

## Overview of Visualization Components

Hyperopt provides several visualization functions to analyze optimization results. These functions work with the `Trials` object, which stores the history of optimization runs and their results.

```mermaid
flowchart TD
    subgraph "Data Source"
        trials["Trials Object"]
    end
    
    subgraph "Visualization Functions"
        plot_history["main_plot_history()"]
        plot_histogram["main_plot_histogram()"]
        plot_vars["main_plot_vars()"]
        plot_attachment["main_plot_1D_attachment()"]
    end
    
    subgraph "Visualization Output"
        loss_history["Loss vs. Time Plot"]
        histogram["Loss Histogram"]
        var_correlation["Parameter-Loss Relationships"]
        attachment_plot["Trial Attachment Visualization"]
    end
    
    trials -->|"provides data"| plot_history
    trials -->|"provides data"| plot_histogram
    trials -->|"provides data"| plot_vars
    trials -->|"provides data"| plot_attachment
    
    plot_history --> loss_history
    plot_histogram --> histogram
    plot_vars --> var_correlation
    plot_attachment --> attachment_plot
```

Sources: [hyperopt/plotting.py:30-56](), [hyperopt/plotting.py:59-80](), [hyperopt/plotting.py:83-167](), [hyperopt/plotting.py:170-251]()

## Loss History Visualization

The `main_plot_history` function visualizes the progression of loss values throughout the optimization process, allowing you to see how the optimization algorithm approaches better solutions over time.

### Function Signature and Usage

```python
main_plot_history(trials, do_show=True, status_colors=None, title="Loss History")
```

Key features:
- Plots loss values against the sequence of trials
- Color-codes points based on trial status (new, running, successful, failed)
- Shows a horizontal line indicating the average best error
- Customizable title

### Implementation Details

The function retrieves loss values and statuses from the `Trials` object, plots them as a scatter plot, and adds a horizontal line for the average best error. Different colors represent different trial statuses, providing a quick visual overview of successful vs. failed trials.

Sources: [hyperopt/plotting.py:30-56]()

## Loss Distribution Histogram

The `main_plot_histogram` function creates a histogram of loss values, helping you understand the distribution of performance across all trials.

### Function Signature and Usage

```python
main_plot_histogram(trials, do_show=True, title="Loss Histogram")
```

Key features:
- Creates a histogram showing the frequency of different loss values
- Helps identify common performance ranges
- Provides insights into the overall optimization landscape

Sources: [hyperopt/plotting.py:59-80]()

## Hyperparameter-Loss Relationship Visualization

The `main_plot_vars` function visualizes the relationship between individual hyperparameters and the resulting loss values, which is crucial for understanding the impact of each parameter on model performance.

### Function Signature and Usage

```python
main_plot_vars(
    trials,
    do_show=True,
    fontsize=10,
    colorize_best=None,
    columns=5,
    arrange_by_loss=False
)
```

Key features:
- Creates a subplot for each hyperparameter
- Plots parameter values against loss or trial index
- Can color-code points based on loss value
- Automatically handles log-distributed parameters
- Customizable layout with adjustable columns

### Data Flow in Hyperparameter Analysis

```mermaid
flowchart TD
    trials["Trials Object"] -->|"extract"| idxs_vals["Parameter IDs and Values"]
    trials -->|"extract"| losses["Loss Values"]
    
    idxs_vals -->|"for each parameter"| param_plots["Parameter Plots"]
    losses -->|"determine color"| color_coding["Color Coding"]
    
    color_coding --> param_plots
    param_plots -->|"arrange in grid"| final_plot["Final Visualization"]
```

Sources: [hyperopt/plotting.py:83-167]()

## Trial Attachment Visualization

The `main_plot_1D_attachment` function visualizes 1D data attachments stored with trials, which is useful for time series data or any sequential data generated during evaluation.

### Function Signature and Usage

```python
main_plot_1D_attachment(
    trials,
    attachment_name,
    do_show=True,
    colorize_by_loss=True,
    max_darkness=0.5,
    num_trails=None,
    preprocessing_fn=lambda x: x,
    line_width=0.1
)
```

Key features:
- Plots 1D data attachments from specified trials
- Can colorize lines based on loss values
- Supports preprocessing of data before plotting
- Option to select a subset of trials for clearer visualization
- Automatically adds a legend for small numbers of trials

Sources: [hyperopt/plotting.py:170-251]()

## Visualization Workflow

This diagram illustrates a typical workflow for analyzing Hyperopt optimization results:

```mermaid
flowchart TD
    run_opt["Run Optimization with fmin()"]
    --> collect_trials["Collect Trials Object"]
    
    collect_trials --> step1["1. Plot Loss History"]
    collect_trials --> step2["2. Plot Loss Histogram"]
    collect_trials --> step3["3. Analyze Parameter-Loss Relationships"]
    collect_trials --> step4["4. Visualize Trial Attachments (if any)"]
    
    step1 & step2 & step3 & step4 --> interpret["Interpret Results"]
    
    interpret --> decisions{{"Make Decisions"}}
    
    decisions -->|"Refine Search Space"| new_space["Adjust Search Space"]
    decisions -->|"Use Best Parameters"| deploy["Deploy Model"]
    
    new_space --> run_opt
```

## Customizing Visualizations

The visualization functions in Hyperopt are designed to work with matplotlib and can be customized in several ways:

1. All visualization functions have a `do_show` parameter that, when set to `False`, allows you to make further adjustments to the plot before displaying it.
2. The color scheme for trial statuses can be customized by providing a `status_colors` dictionary to `main_plot_history`.
3. For `main_plot_vars`, you can adjust the font size, number of columns, and coloring scheme.
4. The `main_plot_1D_attachment` function allows customization of line width, coloring, and preprocessing of the attachment data.

### Color Mapping for Trial Statuses

The default status colors are defined as:

```python
default_status_colors = {
    base.STATUS_NEW: "k",      # Black for new trials
    base.STATUS_RUNNING: "g",  # Green for running trials
    base.STATUS_OK: "b",       # Blue for successful trials
    base.STATUS_FAIL: "r",     # Red for failed trials
}
```

Sources: [hyperopt/plotting.py:22-27]()

## Integration with the Hyperopt Ecosystem

```mermaid
flowchart LR
    subgraph "Core Optimization"
        fmin["fmin()"]
        trials["Trials Object"]
        domain["Domain"]
        algo["Search Algorithm"]
    end
    
    subgraph "Visualization & Analysis"
        plot_history["main_plot_history()"]
        plot_histogram["main_plot_histogram()"]
        plot_vars["main_plot_vars()"]
        plot_attachment["main_plot_1D_attachment()"]
    end
    
    fmin -->|"generates"| trials
    trials -->|"provides data"| plot_history
    trials -->|"provides data"| plot_histogram
    trials -->|"provides data"| plot_vars
    trials -->|"provides data"| plot_attachment
    
    domain -->|"defines parameters"| fmin
    algo -->|"guides search"| fmin
```

Sources: [hyperopt/plotting.py:30-251]()

## Summary

Hyperopt provides a comprehensive set of visualization tools for analyzing optimization results:

1. **Loss History** - Track optimization progress over time
2. **Loss Histogram** - Understand the distribution of performance
3. **Parameter-Loss Relationships** - Identify influential parameters
4. **Attachment Visualization** - Visualize custom data from trials

These tools help you interpret optimization results, understand the behavior of different hyperparameters, and make informed decisions about further optimization or final parameter selection.

To learn more about the `Trials` object that provides data for these visualizations, see [Trials Management](#2.2).

---

