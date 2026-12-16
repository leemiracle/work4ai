<!-- source: DeepWiki mcp.deepwiki.com · repo scipy/scipy · page 4 scipy.signal - Signal Processing · fetched 2026-11-19 -->

# scipy.signal - Signal Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/source/_static/tutorial_stft_sliding_win_start.svg](doc/source/_static/tutorial_stft_sliding_win_start.svg)
- [doc/source/_static/tutorial_stft_sliding_win_stop.svg](doc/source/_static/tutorial_stft_sliding_win_stop.svg)
- [doc/source/tutorial/examples/signal_Filtering_firwin2_example.py](doc/source/tutorial/examples/signal_Filtering_firwin2_example.py)
- [doc/source/tutorial/examples/signal_Filtering_firwin_example.py](doc/source/tutorial/examples/signal_Filtering_firwin_example.py)
- [scipy/signal/__init__.py](scipy/signal/__init__.py)
- [scipy/signal/_arraytools.py](scipy/signal/_arraytools.py)
- [scipy/signal/_delegators.py](scipy/signal/_delegators.py)
- [scipy/signal/_filter_design.py](scipy/signal/_filter_design.py)
- [scipy/signal/_fir_filter_design.py](scipy/signal/_fir_filter_design.py)
- [scipy/signal/_lti_conversion.py](scipy/signal/_lti_conversion.py)
- [scipy/signal/_ltisys.py](scipy/signal/_ltisys.py)
- [scipy/signal/_polyutils.py](scipy/signal/_polyutils.py)
- [scipy/signal/_savitzky_golay.py](scipy/signal/_savitzky_golay.py)
- [scipy/signal/_short_time_fft.py](scipy/signal/_short_time_fft.py)
- [scipy/signal/_signaltools.py](scipy/signal/_signaltools.py)
- [scipy/signal/_spectral_py.py](scipy/signal/_spectral_py.py)
- [scipy/signal/_spline_filters.py](scipy/signal/_spline_filters.py)
- [scipy/signal/_support_alternative_backends.py](scipy/signal/_support_alternative_backends.py)
- [scipy/signal/_waveforms.py](scipy/signal/_waveforms.py)
- [scipy/signal/_wavelets.py](scipy/signal/_wavelets.py)
- [scipy/signal/bsplines.py](scipy/signal/bsplines.py)
- [scipy/signal/filter_design.py](scipy/signal/filter_design.py)
- [scipy/signal/fir_filter_design.py](scipy/signal/fir_filter_design.py)
- [scipy/signal/lti_conversion.py](scipy/signal/lti_conversion.py)
- [scipy/signal/ltisys.py](scipy/signal/ltisys.py)
- [scipy/signal/signaltools.py](scipy/signal/signaltools.py)
- [scipy/signal/spectral.py](scipy/signal/spectral.py)
- [scipy/signal/tests/_scipy_spectral_test_shim.py](scipy/signal/tests/_scipy_spectral_test_shim.py)
- [scipy/signal/tests/test_array_tools.py](scipy/signal/tests/test_array_tools.py)
- [scipy/signal/tests/test_bsplines.py](scipy/signal/tests/test_bsplines.py)
- [scipy/signal/tests/test_cont2discrete.py](scipy/signal/tests/test_cont2discrete.py)
- [scipy/signal/tests/test_dltisys.py](scipy/signal/tests/test_dltisys.py)
- [scipy/signal/tests/test_filter_design.py](scipy/signal/tests/test_filter_design.py)
- [scipy/signal/tests/test_fir_filter_design.py](scipy/signal/tests/test_fir_filter_design.py)
- [scipy/signal/tests/test_ltisys.py](scipy/signal/tests/test_ltisys.py)
- [scipy/signal/tests/test_max_len_seq.py](scipy/signal/tests/test_max_len_seq.py)
- [scipy/signal/tests/test_savitzky_golay.py](scipy/signal/tests/test_savitzky_golay.py)
- [scipy/signal/tests/test_short_time_fft.py](scipy/signal/tests/test_short_time_fft.py)
- [scipy/signal/tests/test_signaltools.py](scipy/signal/tests/test_signaltools.py)
- [scipy/signal/tests/test_spectral.py](scipy/signal/tests/test_spectral.py)
- [scipy/signal/tests/test_splines.py](scipy/signal/tests/test_splines.py)
- [scipy/signal/tests/test_waveforms.py](scipy/signal/tests/test_waveforms.py)
- [scipy/signal/tests/test_wavelets.py](scipy/signal/tests/test_wavelets.py)
- [scipy/signal/tests/test_windows.py](scipy/signal/tests/test_windows.py)
- [scipy/signal/waveforms.py](scipy/signal/waveforms.py)
- [scipy/signal/wavelets.py](scipy/signal/wavelets.py)
- [scipy/signal/windows/__init__.py](scipy/signal/windows/__init__.py)
- [scipy/signal/windows/_windows.py](scipy/signal/windows/_windows.py)
- [scipy/signal/windows/windows.py](scipy/signal/windows/windows.py)

</details>



## Purpose and Scope

The `scipy.signal` module provides comprehensive signal processing capabilities including convolution, correlation, filtering, filter design, spectral analysis, and linear time-invariant (LTI) system modeling. This document covers the architecture and implementation of signal processing functions.

For B-spline interpolation beyond signal processing contexts, see page [9] on `scipy.interpolate`. For statistical hypothesis testing and distributions, see page [3] on `scipy.stats`.

Sources: [scipy/signal/__init__.py:1-322]()

---

## Module Organization and Deprecation Strategy

The `scipy.signal` module follows SciPy's standard public/private module pattern with planned migration to v2.0.0:

| Layer | Pattern | Example |
|-------|---------|---------|
| Public API | `scipy.signal.signaltools` | Imports with deprecation warnings |
| Private Implementation | `scipy.signal._signaltools` | Actual function implementations |
| Compiled Backend | `scipy.signal._sigtools` | C extension for performance-critical loops |
| Alternative Backends | `scipy.signal._support_alternative_backends` | CuPy/JAX delegation |

The public modules use `_sub_module_deprecation` to redirect imports while warning users to use the `scipy.signal` namespace directly:

```python
# scipy/signal/signaltools.py delegates to:
# scipy/signal/_signaltools.py
```

**Diagram: Module Delegation Pattern**

```mermaid
graph TB
    user["User Code:<br/>from scipy.signal import convolve"]
    public["signaltools.py<br/>Public facade module"]
    private["_signaltools.py<br/>Python implementation"]
    compiled["_sigtools (C extension)<br/>Performance-critical kernels"]
    
    user --> public
    public -->|"__getattr__() with<br/>_sub_module_deprecation"| private
    private -->|"correlateND,<br/>_linear_filter"| compiled
    
    style public fill:#e7f5ff
    style private fill:#fff9db
    style compiled fill:#ffe3e3
```

Sources: [scipy/signal/signaltools.py:1-28](), [scipy/signal/_signaltools.py:1-46](), [scipy/signal/__init__.py:302-316]()

---

## Signal Processing Tools: Convolution and Correlation

### Core Functions and Method Selection

The signal processing toolbox provides N-dimensional convolution and correlation with automatic method selection:

| Function | Purpose | Methods Available |
|----------|---------|-------------------|
| `convolve` | N-D convolution | `'direct'`, `'fft'`, `'auto'` |
| `correlate` | N-D cross-correlation | `'direct'`, `'fft'`, `'auto'` |
| `fftconvolve` | FFT-based convolution | Always FFT |
| `oaconvolve` | Overlap-add convolution | Always overlap-add |
| `convolve2d` | 2-D convolution with boundary modes | `'direct'` only |
| `correlate2d` | 2-D correlation with boundary modes | `'direct'` only |

The `choose_conv_method` function implements intelligent method selection based on array sizes, data types, and FFT efficiency:

**Diagram: Convolution Method Selection Algorithm**

```mermaid
graph TB
    start["convolve(in1, in2, mode, method)"]
    check_method{"method == 'auto'?"}
    check_dtypes{"Boolean or<br/>object dtype?"}
    check_sizes{"in2.size ><br/>in1.size?"}
    estimate{"Estimate costs:<br/>direct vs FFT"}
    
    direct["Direct method:<br/>_correlateND()"]
    fft["FFT method:<br/>_freq_domain_conv()"]
    swap_inputs["Swap in1 <-> in2<br/>if mode='valid'"]
    
    start --> check_method
    check_method -->|"'auto'"| check_dtypes
    check_method -->|"'direct'"| direct
    check_method -->|"'fft'"| fft
    
    check_dtypes -->|"Yes"| direct
    check_dtypes -->|"No"| check_sizes
    
    check_sizes --> swap_inputs
    swap_inputs --> estimate
    
    estimate -->|"FFT faster"| fft
    estimate -->|"Direct faster"| direct
    
    style direct fill:#ffe3e3
    style fft fill:#d3f9d8
```

Sources: [scipy/signal/_signaltools.py:104-315](), [scipy/signal/_signaltools.py:1012-1234]()

### Boundary Handling and Mode Selection

The `convolve2d` and `correlate2d` functions support multiple boundary conditions:

```python
# Boundary modes encoded in _boundarydict
_boundarydict = {
    'fill': 0,      # Zero-pad (default)
    'wrap': 2,      # Circular/periodic
    'symm': 1,      # Symmetric reflection
    'reflect': 4    # Reflect without repeating edge
}
```

The mode parameter controls output size:
- `'full'`: Output shape = `in1.shape + in2.shape - 1`
- `'valid'`: Output contains only non-zero-padded regions
- `'same'`: Output shape = `in1.shape`

Sources: [scipy/signal/_signaltools.py:48-68](), [scipy/signal/_signaltools.py:70-102]()

---

## Digital Filtering

### Filter Application Functions

**Diagram: Digital Filter Processing Pipeline**

```mermaid
graph LR
    subgraph "Transfer Function Form"
        lfilter["lfilter(b, a, x)<br/>Direct Form II Transposed"]
        lfiltic["lfiltic(b, a, y, x)<br/>Initial conditions"]
        lfilter_zi["lfilter_zi(b, a)<br/>Steady-state IC"]
    end
    
    subgraph "Second-Order Sections"
        sosfilt["sosfilt(sos, x)<br/>Cascaded biquads"]
        sosfilt_zi["sosfilt_zi(sos)<br/>Steady-state IC"]
        sosfiltfilt["sosfiltfilt(sos, x)<br/>Zero-phase filtering"]
    end
    
    subgraph "Zero-Phase Filtering"
        filtfilt["filtfilt(b, a, x)<br/>Forward-backward filter"]
    end
    
    input["Input signal x"] --> lfilter
    input --> sosfilt
    input --> filtfilt
    
    lfilter_zi -.->|"Provides zi"| lfilter
    sosfilt_zi -.->|"Provides zi"| sosfilt
    
    style lfilter fill:#fff9db
    style sosfilt fill:#fff9db
    style filtfilt fill:#d3f9d8
```

Sources: [scipy/signal/_signaltools.py:1474-1749](), [scipy/signal/_signaltools.py:2820-3087]()

### Second-Order Sections (SOS) Format

The SOS format represents filters as cascaded biquad sections, improving numerical stability for high-order IIR filters:

```python
# SOS array shape: (n_sections, 6)
# Each row: [b0, b1, b2, a0, a1, a2]
# where a0 should be 1.0 for normalized sections
```

The `_validate_sos` function checks that:
1. Array has shape `(n_sections, 6)`
2. First denominator coefficient `a0 == 1.0` in each section
3. Coefficients are valid (no NaN/Inf)

Sources: [scipy/signal/_filter_design.py:27-36](), [scipy/signal/_signaltools.py:2820-2900]()

---

## Filter Design

### IIR Filter Design Workflow

**Diagram: IIR Filter Design Process**

```mermaid
graph TB
    specs["Filter Specifications:<br/>- Type (lowpass/highpass/bandpass/bandstop)<br/>- Critical frequencies<br/>- Order or passband ripple<br/>- Stopband attenuation"]
    
    prototype["Analog Prototype:<br/>buttap(), cheb1ap(), cheb2ap(),<br/>ellipap(), besselap()"]
    
    transform["Frequency Transform:<br/>lp2lp_zpk(), lp2hp_zpk(),<br/>lp2bp_zpk(), lp2bs_zpk()"]
    
    bilinear["Bilinear Transform:<br/>bilinear_zpk(z, p, k, fs)"]
    
    convert["Convert to Output Format:<br/>zpk2tf(), zpk2sos()"]
    
    specs --> prototype
    prototype -->|"Zeros, Poles, Gain"| transform
    transform -->|"Analog ZPK"| bilinear
    bilinear -->|"Digital ZPK"| convert
    convert -->|"b, a or sos"| output["Filter Coefficients"]
    
    style prototype fill:#fff9db
    style bilinear fill:#ffe3e3
    style convert fill:#d3f9d8
```

The high-level functions `butter`, `cheby1`, `cheby2`, `ellip`, and `bessel` encapsulate this workflow:

| Filter Type | Prototype Function | Characteristics |
|-------------|-------------------|-----------------|
| Butterworth | `buttap()` | Maximally flat passband |
| Chebyshev Type I | `cheb1ap()` | Equiripple passband, monotonic stopband |
| Chebyshev Type II | `cheb2ap()` | Monotonic passband, equiripple stopband |
| Elliptic (Cauer) | `ellipap()` | Equiripple in both bands, steepest rolloff |
| Bessel | `besselap()` | Maximally flat group delay (linear phase) |

Sources: [scipy/signal/_filter_design.py:1988-2344](), [scipy/signal/_filter_design.py:2346-2739]()

### FIR Filter Design

**Diagram: FIR Filter Design Methods**

```mermaid
graph TB
    specs["FIR Specs:<br/>numtaps, cutoff frequencies"]
    
    subgraph "Window Method"
        kaiser["kaiserord(ripple, width)<br/>Determine length & beta"]
        firwin["firwin(numtaps, cutoff, window)<br/>Windowed ideal filter"]
    end
    
    subgraph "Frequency Sampling"
        firwin2["firwin2(numtaps, freq, gain)<br/>Arbitrary frequency response"]
    end
    
    subgraph "Optimal Designs"
        remez["remez(numtaps, bands, desired)<br/>Minimax (Parks-McClellan)"]
        firls["firls(numtaps, bands, desired)<br/>Least squares"]
    end
    
    specs --> kaiser
    kaiser --> firwin
    specs --> firwin2
    specs --> remez
    specs --> firls
    
    firwin --> coeffs["FIR coefficients b"]
    firwin2 --> coeffs
    remez --> coeffs
    firls --> coeffs
    
    style firwin fill:#fff9db
    style remez fill:#ffe3e3
    style firls fill:#d3f9d8
```

The window method (`firwin`) is the most straightforward:
1. Compute ideal impulse response (sinc for lowpass)
2. Window it to finite length
3. Optionally scale for unity gain at DC or Nyquist

Sources: [scipy/signal/_fir_filter_design.py:232-576](), [scipy/signal/_fir_filter_design.py:579-823](), [scipy/signal/_fir_filter_design.py:826-1153]()

### Filter Representation Conversions

**Diagram: Filter Representation Conversions**

```mermaid
graph TD
    tf["Transfer Function (TF)<br/>Numerator b, Denominator a"]
    zpk["Zeros-Poles-Gain (ZPK)<br/>Zeros z, Poles p, Gain k"]
    sos["Second-Order Sections (SOS)<br/>Array of biquad coefficients"]
    ss["State Space (SS)<br/>Matrices A, B, C, D"]
    
    tf -->|"tf2zpk(b, a)"| zpk
    zpk -->|"zpk2tf(z, p, k)"| tf
    
    tf -->|"tf2sos(b, a)"| sos
    sos -->|"sos2tf(sos)"| tf
    
    zpk -->|"zpk2sos(z, p, k, pairing)"| sos
    sos -->|"sos2zpk(sos)"| zpk
    
    tf -->|"tf2ss(b, a)"| ss
    ss -->|"ss2tf(A, B, C, D)"| tf
    
    zpk -->|"zpk2ss(z, p, k)"| ss
    ss -->|"ss2zpk(A, B, C, D)"| zpk
    
    style zpk fill:#d3f9d8
    style sos fill:#fff9db
    style tf fill:#e7f5ff
    style ss fill:#ffe3e3
```

The `zpk2sos` function implements sophisticated pole-zero pairing strategies:
- `'nearest'`: Pair nearest poles and zeros (default)
- `'keep_odd'`: Preserve odd pole at end of cascade
- `'minimal'`: Minimize peak gain of sections for analog filters

Sources: [scipy/signal/_filter_design.py:1191-1662](), [scipy/signal/_filter_design.py:897-991]()

---

## Linear Time-Invariant (LTI) Systems

### LTI System Class Hierarchy

The LTI system framework provides object-oriented modeling of linear systems:

**Diagram: LTI Class Hierarchy**

```mermaid
graph TB
    LinearTimeInvariant["LinearTimeInvariant<br/>Abstract base class"]
    
    subgraph "Continuous-Time"
        lti_ct["lti<br/>Continuous-time base"]
        TransferFunction_ct["TransferFunction<br/>num, den"]
        ZerosPolesGain_ct["ZerosPolesGain<br/>zeros, poles, gain"]
        StateSpace_ct["StateSpace<br/>A, B, C, D"]
    end
    
    subgraph "Discrete-Time"
        dlti_dt["dlti<br/>Discrete-time base"]
        TransferFunction_dt["TransferFunction<br/>num, den, dt"]
        ZerosPolesGain_dt["ZerosPolesGain<br/>zeros, poles, gain, dt"]
        StateSpace_dt["StateSpace<br/>A, B, C, D, dt"]
    end
    
    LinearTimeInvariant --> lti_ct
    LinearTimeInvariant --> dlti_dt
    
    lti_ct --> TransferFunction_ct
    lti_ct --> ZerosPolesGain_ct
    lti_ct --> StateSpace_ct
    
    dlti_dt --> TransferFunction_dt
    dlti_dt --> ZerosPolesGain_dt
    dlti_dt --> StateSpace_dt
    
    style lti_ct fill:#fff9db
    style dlti_dt fill:#d3f9d8
```

Each representation class provides:
- Conversion methods to other representations
- Analysis methods: `impulse()`, `step()`, `bode()`, `freqresp()`
- Simulation methods: `lsim()` (continuous), `dlsim()` (discrete)

Sources: [scipy/signal/_ltisys.py:268-569](), [scipy/signal/_ltisys.py:571-822]()

### System Analysis and Simulation

**Diagram: LTI System Analysis Methods**

```mermaid
graph LR
    system["LTI System Object:<br/>sys = lti(num, den)"]
    
    subgraph "Frequency Domain"
        freqresp["sys.freqresp(w)<br/>Frequency response"]
        bode["sys.bode(w)<br/>Magnitude & phase plots"]
    end
    
    subgraph "Time Domain"
        impulse["sys.impulse(T)<br/>Impulse response"]
        step["sys.step(T)<br/>Step response"]
        lsim["sys.lsim(u, t)<br/>General input simulation"]
    end
    
    system --> freqresp
    system --> bode
    system --> impulse
    system --> step
    system --> lsim
    
    style freqresp fill:#fff9db
    style impulse fill:#d3f9d8
    style lsim fill:#e7f5ff
```

For discrete-time systems, the equivalent methods are `dfreqresp`, `dbode`, `dimpulse`, `dstep`, and `dlsim`.

Sources: [scipy/signal/_ltisys.py:2228-2363](), [scipy/signal/_ltisys.py:2365-2498]()

---

## Spectral Analysis

### Power Spectral Density Estimation

The spectral module provides methods for estimating power spectral density (PSD):

| Function | Method | Use Case |
|----------|--------|----------|
| `periodogram` | Direct FFT | Single-segment, simple cases |
| `welch` | Averaged periodograms | Variance reduction via averaging |
| `csd` | Cross-spectral density | Relationship between two signals |
| `coherence` | Magnitude squared coherence | Correlation in frequency domain |
| `spectrogram` | Time-frequency representation | Non-stationary signals |

**Diagram: Welch's Method Pipeline**

```mermaid
graph TB
    signal["Input signal x[n]"]
    
    segment["Segment into<br/>overlapping windows"]
    window["Apply window function<br/>(Hann, Hamming, etc)"]
    fft["Compute FFT<br/>of each segment"]
    psd["Compute PSD:<br/>|FFT|² / normalization"]
    average["Average across<br/>all segments"]
    
    signal --> segment
    segment --> window
    window --> fft
    fft --> psd
    psd --> average
    average --> output["Frequency f, PSD Pxx"]
    
    style window fill:#fff9db
    style fft fill:#ffe3e3
    style average fill:#d3f9d8
```

The `_spectral_helper` function implements the common segmentation and windowing logic shared by `welch`, `csd`, `coherence`, and `spectrogram`.

Sources: [scipy/signal/_spectral_py.py:347-631](), [scipy/signal/_spectral_py.py:633-833]()

### Short-Time Fourier Transform (STFT)

The `ShortTimeFFT` class provides a modern interface for STFT computation:

```python
from scipy.signal import ShortTimeFFT
from scipy.signal.windows import hann

# Create STFT object
stft = ShortTimeFFT(win=hann(256), hop=128, fs=1000, 
                     fft_mode='onesided')

# Forward transform
Sx = stft.stft(x)

# Inverse transform
x_reconstructed = stft.istft(Sx)
```

The class handles:
- Window function normalization
- Boundary extension modes
- Perfect reconstruction via dual windows
- Padding and trimming for exact reconstruction

Sources: [scipy/signal/_short_time_fft.py:1-2850]()

---

## Array API Compatibility and Alternative Backends

### Backend Detection and Delegation

The signal module supports multiple array backends through the Array API standard:

**Diagram: Array Backend Dispatch**

```mermaid
graph TB
    user_code["User calls:<br/>convolve(cupy_array, ...)"]
    
    delegate_xp["@delegate_xp decorator<br/>in _support_alternative_backends"]
    
    detect["array_namespace()<br/>Detect array type"]
    
    check_backend{"Backend type?"}
    
    cupy_path["Call cupyx.scipy.signal.convolve()"]
    jax_path["Call jax.scipy.signal.convolve()"]
    scipy_path["Call scipy.signal._signaltools.convolve()"]
    
    user_code --> delegate_xp
    delegate_xp --> detect
    detect --> check_backend
    
    check_backend -->|"CuPy"| cupy_path
    check_backend -->|"JAX"| jax_path
    check_backend -->|"NumPy or<br/>others"| scipy_path
    
    style cupy_path fill:#d3f9d8
    style jax_path fill:#fff9db
    style scipy_path fill:#e7f5ff
```

The `@delegate_xp` decorator in `_support_alternative_backends.py` automatically routes function calls to the appropriate backend:

```python
# List of functions delegated to JAX
JAX_SIGNAL_FUNCS = [
    'fftconvolve', 'convolve', 'convolve2d', 
    'correlate', 'correlate2d', 'csd', 
    'detrend', 'istft', 'welch'
]

# Functions incompatible with CuPy
CUPY_BLACKLIST = [
    'lfilter_zi', 'sosfilt_zi', 'get_window', 
    'besselap', 'envelope', 'remez', 'bessel'
]
```

Sources: [scipy/signal/_support_alternative_backends.py:1-141](), [scipy/signal/_delegators.py:1-379]()

### Array API Capabilities

Functions use the `@xp_capabilities` decorator to declare required array API features:

```python
@xp_capabilities("fft")
def fftconvolve(in1, in2, mode='full', axes=None):
    # Function requires FFT support from backend
    ...
```

This allows graceful degradation when backends don't support all operations.

Sources: [scipy/_lib/_array_api.py]() (referenced but not in provided files)

---

## Performance Optimization Strategy

### Compiled Extensions

Performance-critical loops are implemented in C/Cython:

| Python Module | Compiled Module | Purpose |
|---------------|-----------------|---------|
| `_signaltools.py` | `_sigtools` (C) | Correlation, convolution kernels |
| `_filter_design.py` | N/A (pure Python) | Filter design (not performance-critical) |
| `_sosfilt.py` | Direct Cython | Second-order section filtering |
| `_upfirdn.py` | `_upfirdn` (Cython) | Upsampling + FIR + downsampling |

The C extension `_sigtools._correlateND` provides the fast direct convolution backend:

```python
# In _signaltools.py
z = _sigtools._correlateND(in1zpadded, in2, out, val)
```

The GIL (Global Interpreter Lock) is released in C extensions for multi-threading capability.

Sources: [scipy/signal/_signaltools.py:279-310](), [scipy/signal/_filter_design.py:1-36]()

### FFT-Based Convolution Optimization

The `_freq_domain_conv` function optimizes FFT-based convolution:

1. **Shape Selection**: Uses `_init_freq_conv_axes` to determine optimal FFT shape
2. **Fast FFT Sizes**: Prefers sizes that are products of small primes
3. **Real FFT**: Uses `rfft` for real-valued signals (2x speedup)
4. **Memory Efficiency**: Minimizes temporary array allocations

```python
# Shape calculation for FFT
s1 = in1.shape
s2 = in2.shape
shape = [s1[i] + s2[i] - 1 for i in axes]

# Use next_fast_len for efficiency
from scipy.fft import next_fast_len
fshape = [next_fast_len(shape[a]) for a in axes]
```

Sources: [scipy/signal/_signaltools.py:426-485](), [scipy/signal/_signaltools.py:487-637]()

---

## Window Functions

The `scipy.signal.windows` submodule provides window functions for spectral analysis and filter design:

**Diagram: Window Function Categories**

```mermaid
graph TB
    windows["Window Functions"]
    
    subgraph "Generalized Windows"
        general_cosine["general_cosine(M, a)<br/>Sum of cosines"]
        general_gaussian["general_gaussian(M, p, sig)<br/>Generalized Gaussian"]
        general_hamming["general_hamming(M, alpha)<br/>Parameterized Hamming"]
    end
    
    subgraph "Fixed Windows"
        hann["hann(M)<br/>Hann (Hanning)"]
        hamming["hamming(M)<br/>Hamming"]
        blackman["blackman(M)<br/>Blackman"]
        bartlett["bartlett(M)<br/>Bartlett (triangular)"]
        kaiser["kaiser(M, beta)<br/>Kaiser-Bessel"]
    end
    
    subgraph "Specialized Windows"
        dpss["dpss(M, NW)<br/>Slepian (DPSS)"]
        chebwin["chebwin(M, at)<br/>Dolph-Chebyshev"]
        taylor["taylor(M, nbar, sll)<br/>Taylor"]
    end
    
    windows --> general_cosine
    windows --> hann
    windows --> dpss
    
    general_cosine -.->|"specific<br/>coefficients"| hann
    general_cosine -.->|"specific<br/>coefficients"| hamming
    general_cosine -.->|"specific<br/>coefficients"| blackman
    
    style general_cosine fill:#fff9db
    style dpss fill:#ffe3e3
    style kaiser fill:#d3f9d8
```

The `get_window` function provides a unified interface:

```python
# String name
w = get_window('hann', 512)

# Tuple with parameters
w = get_window(('kaiser', 8.6), 512)

# Array (pass-through)
w = get_window(custom_window_array, 512)
```

Sources: [scipy/signal/windows/_windows.py:1-1766](), [scipy/signal/_signaltools.py:2997-3087]()

---

## Testing Strategy

The signal module employs comprehensive testing:

| Test Module | Coverage |
|-------------|----------|
| `test_signaltools.py` | Convolution, correlation, filtering |
| `test_filter_design.py` | IIR/FIR design, conversions |
| `test_ltisys.py` | LTI system classes, simulations |
| `test_spectral.py` | PSD estimation, STFT |
| `test_windows.py` | Window function correctness |
| `test_fir_filter_design.py` | FIR design methods |

**Testing Patterns**:

1. **Reference Comparison**: Compare with known values from literature, MATLAB, or Octave
2. **Roundtrip Testing**: Transform → inverse transform → verify equality
3. **Property-Based**: Verify mathematical properties (e.g., Parseval's theorem for FFT)
4. **Backend Compatibility**: Use `@make_xp_test_case` to test across NumPy, CuPy, JAX

Example test pattern:

```python
@make_xp_test_case(convolve)
class TestConvolve:
    def test_basic(self, xp):
        a = xp.asarray([3, 4, 5, 6, 5, 4])
        b = xp.asarray([1, 2, 3])
        c = convolve(a, b)
        xp_assert_equal(c, xp.asarray([3, 10, 22, 28, 32, 32, 23, 12]))
```

Sources: [scipy/signal/tests/test_signaltools.py:1-100](), [scipy/signal/tests/test_filter_design.py:1-50]()

---

