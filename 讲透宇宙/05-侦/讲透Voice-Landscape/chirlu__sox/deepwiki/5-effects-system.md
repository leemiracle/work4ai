<!-- source: DeepWiki mcp.deepwiki.com · repo chirlu/sox · page 5 Effects System · fetched 2026-12-09 -->

# Effects System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/biquad.c](src/biquad.c)
- [src/biquad.h](src/biquad.h)
- [src/biquads.c](src/biquads.c)
- [src/fade.c](src/fade.c)
- [src/pad.c](src/pad.c)
- [src/remix.c](src/remix.c)
- [src/repeat.c](src/repeat.c)
- [src/reverse.c](src/reverse.c)
- [src/silence.c](src/silence.c)
- [src/synth.c](src/synth.c)
- [src/trim.c](src/trim.c)

</details>



The Effects System is the core component in SoX that enables audio transformations through a chain of audio processing modules. It provides the architectural framework for defining, configuring, and executing audio effects like filters, signal generators, dynamic processors, and time-based effects.

For information about specific effect categories, see:
- [Signal Generation & Basic Processing](#5.1)
- [Filters](#5.2)
- [Dynamic Processing](#5.3)
- [Time & Phase Effects](#5.4)

For information about the overall processing pipeline that uses effects, see [I/O and Effects Processing Pipeline](#3.2).

## Effect Architecture

The Effects System uses a consistent architecture where each effect is defined by a handler structure and follows a standard lifecycle. This enables the uniform processing of audio through the effects chain.

### Effect Handler Structure

The fundamental building block of the Effects System is the `sox_effect_handler_t` structure, which defines the interface for each effect:

```mermaid
classDiagram
    class sox_effect_handler_t {
        +name: char*
        +usage: char*
        +flags: unsigned
        +getopts(): int
        +start(): int
        +flow(): int
        +drain(): int
        +stop(): int
        +kill(): int
        +priv_size: size_t
    }
    
    sox_effect_handler_t <|-- synth_handler
    sox_effect_handler_t <|-- trim_handler
    sox_effect_handler_t <|-- silence_handler
    sox_effect_handler_t <|-- fade_handler
    sox_effect_handler_t <|-- biquad_handler
    
    class synth_handler {
        +name: "synth"
        +getopts(): synth_getopts()
        +start(): synth_start()
        +flow(): synth_flow()
    }
    
    class trim_handler {
        +name: "trim"
        +getopts(): parse()
        +start(): start()
        +flow(): flow()
    }
```

Each effect exports a function that returns a pointer to its handler structure. For example, the `synth` effect provides `lsx_synth_effect_fn()`, which returns a handler with function pointers to the effect's implementation functions.

Sources: [src/synth.c:669-677](), [src/trim.c:186-195](), [src/silence.c:675-685](), [src/fade.c:382-394]()

### Effect Lifecycle

Effects follow a standard lifecycle with these key functions:

1. **getopts** - Parses command-line options and initializes effect-specific data
2. **start** - Sets up resources once signal parameters are known
3. **flow** - Processes audio data from input to output buffers
4. **drain** - Processes any remaining data when input is exhausted
5. **stop** - Releases resources allocated in start
6. **kill** - Releases resources allocated in getopts

```mermaid
stateDiagram-v2
    [*] --> getopts: Parse command options
    getopts --> start: Initialize effect
    start --> flow: Process data blocks
    flow --> flow: More data
    flow --> drain: No more input
    drain --> stop: Clean up resources
    stop --> kill: Free option memory
    kill --> [*]
```

Sources: [src/synth.c:319-444](), [src/trim.c:58-120](), [src/silence.c:224-273](), [src/fade.c:116-201]()

## Audio Data Processing

Audio data flows through the effects chain in blocks, allowing SoX to handle files of arbitrary size without loading the entire file into memory. Each effect processes chunks of audio data through its `flow()` function.

### Flow Processing Model

The core of each effect is its `flow()` function, which processes input samples and produces output samples:

```mermaid
flowchart LR
    subgraph lsx_flow_loop["Typical flow() loop"]
        direction LR
        ibuf["Input buffer\nconst sox_sample_t*"] --> proc["Process samples\nbased on effect"] 
        proc --> obuf["Output buffer\nsox_sample_t*"]
        isamp["*isamp\ninput count"] --> update["Update counts"] 
        osamp["*osamp\noutput count"] --> update
    end
```

The input buffer contains samples from a previous effect (or the input file), and the output buffer will be passed to the next effect (or the output file). The function must update `*isamp` and `*osamp` to reflect the actual number of samples processed.

Sources: [src/synth.c:449-642](), [src/trim.c:122-154](), [src/silence.c:320-615](), [src/fade.c:207-283]()

### Drain Processing

When there is no more input data, the `drain()` function is called to produce any remaining output data. This is particularly important for effects that buffer or delay processing, like reverb or `reverse`:

```c
static int drain(sox_effect_t * effp, sox_sample_t * obuf, size_t * osamp)
{
  priv_t * p = (priv_t *)effp->priv;
  int i, j;

  /* Initialize tracking on first call */
  if (p->pos == 0) {
    fflush(p->tmp_file);
    p->pos = ftello(p->tmp_file);
    if (p->pos % sizeof(sox_sample_t) != 0) {
      lsx_fail("temporary file has incorrect size");
      return SOX_EOF;
    }
    p->pos /= sizeof(sox_sample_t);
  }
  
  /* Read samples from the end backwards */
  p->pos -= *osamp = min((off_t)*osamp, p->pos);
  fseeko(p->tmp_file, (off_t)(p->pos * sizeof(sox_sample_t)), SEEK_SET);
  if (fread(obuf, sizeof(sox_sample_t), *osamp, p->tmp_file) != *osamp) {
    lsx_fail("error reading temporary file: %s", strerror(errno));
    return SOX_EOF;
  }
  
  /* Reverse the samples */
  for (i = 0, j = *osamp - 1; i < j; ++i, --j) {
    sox_sample_t temp = obuf[i];
    obuf[i] = obuf[j];
    obuf[j] = temp;
  }
  
  return p->pos? SOX_SUCCESS : SOX_EOF;
}
```

Sources: [src/reverse.c:45-71](), [src/trim.c:156-174](), [src/silence.c:617-652](), [src/fade.c:288-324]()

## Effect Types

SoX provides a wide range of effects that can be organized into several categories. Each effect is implemented as a separate C file that defines the effect handler and implements the lifecycle functions.

### Effect Categories

| Category | Description | Examples |
|----------|-------------|----------|
| Signal Generation | Generate or synthesize audio signals | synth, pad |
| Filters | Modify frequency content | biquad, bandpass, lowpass, highpass |
| Dynamic Processing | Modify amplitude characteristics | compand, fade, norm |
| Time & Phase Effects | Modify timing or phase | reverse, echo, delay, phaser |
| Special Effects | Miscellaneous transformations | trim, silence, repeat |

Sources: [src/synth.c](), [src/biquad.c](), [src/biquads.c](), [src/fade.c](), [src/trim.c](), [src/silence.c](), [src/repeat.c](), [src/reverse.c]()

## Biquad Filtering Framework

Many of SoX's filter effects (lowpass, highpass, bandpass, etc.) are built on a common biquad filtering framework. This provides a unified approach to implementing digital filters.

### Biquad Filter Structure

A biquad filter is a second-order recursive filter with two poles and two zeros. The filter is defined by its coefficients (b0, b1, b2, a0, a1, a2) and its state (i1, i2, o1, o2):

```mermaid
flowchart LR
    in["Input Sample"] --> b0["×b0"]
    in --> z1["z⁻¹"]
    z1 --> b1["×b1"]
    z1 --> z2["z⁻¹"]
    z2 --> b2["×b2"]
    
    b0 --> sum((+))
    b1 --> sum
    b2 --> sum
    
    sum --> out["Output Sample"]
    out --> oz1["z⁻¹"]
    oz1 --> a1["×-a1"] --> sum
    oz1 --> oz2["z⁻¹"]
    oz2 --> a2["×-a2"] --> sum
```

The `lsx_biquad_flow()` function implements this filter structure efficiently:

```c
int lsx_biquad_flow(sox_effect_t * effp, const sox_sample_t *ibuf,
    sox_sample_t *obuf, size_t *isamp, size_t *osamp)
{
  priv_t * p = (priv_t *)effp->priv;
  size_t len = *isamp = *osamp = min(*isamp, *osamp);
  while (len--) {
    double o0 = *ibuf*p->b0 + p->i1*p->b1 + p->i2*p->b2 - p->o1*p->a1 - p->o2*p->a2;
    p->i2 = p->i1, p->i1 = *ibuf++;
    p->o2 = p->o1, p->o1 = o0;
    *obuf++ = SOX_ROUND_CLIP_COUNT(o0, effp->clips);
  }
  return SOX_SUCCESS;
}
```

The framework provides various filter types through different coefficient calculations:

```c
switch (p->filter_type) {
  case filter_LPF: /* Low-pass filter */
    p->b0 =  (1 - cos(w0))/2;
    p->b1 =   1 - cos(w0);
    p->b2 =  (1 - cos(w0))/2;
    p->a0 =   1 + alpha;
    p->a1 =  -2*cos(w0);
    p->a2 =   1 - alpha;
    break;
    
  case filter_HPF: /* High-pass filter */
    p->b0 =  (1 + cos(w0))/2;
    p->b1 = -(1 + cos(w0));
    p->b2 =  (1 + cos(w0))/2;
    p->a0 =   1 + alpha;
    p->a1 =  -2*cos(w0);
    p->a2 =   1 - alpha;
    break;
    
  /* Other filter types... */
}
```

Sources: [src/biquad.c:145-157](), [src/biquad.h:17-78](), [src/biquads.c:217-306]()

## Effect Registration and Invocation

Each effect is registered with SoX by providing a function that returns a `sox_effect_handler_t` structure. This pattern enables a consistent interface for all effects:

```c
sox_effect_handler_t const * lsx_reverse_effect_fn(void)
{
  static sox_effect_handler_t handler = {
    "reverse", NULL, SOX_EFF_MODIFY, NULL, start, flow, drain, stop, NULL, sizeof(priv_t)
  };
  return &handler;
}
```

SoX uses a similar pattern for many effects, creating handler functions like `lsx_trim_effect_fn()`, `lsx_silence_effect_fn()`, etc.

Effects use a variety of flags to indicate their capabilities:

| Flag | Description |
|------|-------------|
| SOX_EFF_MCHAN | Supports multiple channels |
| SOX_EFF_LENGTH | Affects audio length |
| SOX_EFF_MODIFY | Modifies audio without changing length |
| SOX_EFF_GAIN | Affects audio gain |
| SOX_EFF_PREC | Affects audio precision |

Sources: [src/reverse.c:80-86](), [src/trim.c:186-195](), [src/silence.c:675-689](), [src/fade.c:382-399](), [src/biquad.c:171-178](), [src/repeat.c:108-114]()

## Creating Custom Effects

Creating a new effect involves implementing the effect lifecycle functions and registering the effect with SoX:

1. Define a private data structure for the effect
2. Implement the lifecycle functions (getopts, start, flow, drain, stop, kill)
3. Create an effect handler structure
4. Register the effect with SoX

Here's a minimal template for a new effect:

```c
typedef struct {
  /* Private data for your effect */
} priv_t;

static int getopts(sox_effect_t * effp, int argc, char ** argv)
{
  priv_t * p = (priv_t *)effp->priv;
  /* Parse command-line arguments */
  return SOX_SUCCESS;
}

static int start(sox_effect_t * effp)
{
  priv_t * p = (priv_t *)effp->priv;
  /* Initialize your effect */
  return SOX_SUCCESS;
}

static int flow(sox_effect_t * effp, const sox_sample_t * ibuf,
    sox_sample_t * obuf, size_t * isamp, size_t * osamp)
{
  priv_t * p = (priv_t *)effp->priv;
  /* Process audio data */
  return SOX_SUCCESS;
}

static int drain(sox_effect_t * effp, sox_sample_t * obuf, size_t * osamp)
{
  priv_t * p = (priv_t *)effp->priv;
  /* Process remaining data */
  return SOX_EOF; /* Return SOX_EOF when no more output */
}

static int stop(sox_effect_t * effp)
{
  priv_t * p = (priv_t *)effp->priv;
  /* Clean up resources */
  return SOX_SUCCESS;
}

sox_effect_handler_t const * lsx_myeffect_effect_fn(void)
{
  static sox_effect_handler_t handler = {
    "myeffect", "usage", SOX_EFF_MCHAN,
    getopts, start, flow, drain, stop, NULL, sizeof(priv_t)
  };
  return &handler;
}
```

Sources: Derived from patterns in [src/reverse.c](), [src/trim.c](), [src/silence.c](), [src/fade.c]()

## Summary

The Effects System is a powerful and flexible framework for audio processing in SoX. It provides a consistent interface for effects, which makes it easy to create new effects and chain them together. By standardizing the effect lifecycle and data flow, SoX can effectively process audio through a variety of transformations while handling the complexities of audio data management.

Sources: All example files, particularly [src/synth.c](), [src/biquad.c](), [src/trim.c](), [src/silence.c](), [src/fade.c](), [src/repeat.c](), [src/reverse.c](), [src/remix.c](), [src/pad.c]()

---

