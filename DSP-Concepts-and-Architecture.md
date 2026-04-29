# DSP Concepts & Architecture

This page explains the underlying digital signal processing principles and architectural design of SonicForge DSP.

---

## Architectural Overview

SonicForge DSP follows a **modular, graph-free architecture**. Each DSP module is a standalone component that processes audio samples or blocks. Users manually chain modules together in their application code rather than relying on a built-in node graph.

```
┌─────────────┐     ┌──────────────────┐     ┌───────────────┐     ┌─────────────┐
│  Oscillator  │────▶│ StateVariable    │────▶│  Waveshaper    │────▶│  DelayLine   │
│  (Signal     │     │ Filter           │     │  (Distortion/  │     │  (Echo/      │
│   Source)    │     │ (EQ/Tone)        │     │   Folding)     │     │   Modulation)│
└─────────────┘     └──────────────────┘     └───────────────┘     └─────────────┘
       ▲                      ▲                      ▲                      │
       │                      │                      │                      │
  ┌────┴────┐            ┌────┴────┐           ┌────┴────┐                 │
  │ Smoothed│            │ Smoothed│           │ Smoothed│                 │
  │ Value   │            │ Value   │           │ Value   │                 ▼
  └─────────┘            └─────────┘           └─────────┘           ┌─────────────┐
  (Frequency               (Cutoff)             (Drive)              │   Output    │
   Modulation)                                                       │  (Audio Out)│
                                                                     └─────────────┘
```

[Diagram: High-level data flow showing signal path from oscillator through filter, waveshaper, and delay, with smoothed parameter modulation feeding into each stage]

---

## Digital Signal Processing Principles

### 1. Phase Accumulation (Oscillator)

The `Oscillator` class uses **phase accumulation** to generate periodic waveforms:

```
phase[n+1] = phase[n] + (frequency / sample_rate)
if phase[n+1] >= 1.0: phase[n+1] -= 1.0
```

**Key properties:**
- Phase is maintained in [0, 1) to prevent floating-point precision loss over long playback times
- Frequency changes are applied on the next `process()` call
- Output is guaranteed within [-1.0, 1.0]

#### Anti-Aliasing: PolyBLEP

Naive sawtooth and square waveforms have infinite harmonics at discontinuities, causing aliasing at high frequencies. **PolyBLEP (Polynomial Bandlimited Step)** corrects this:

```
for each sample:
    generate naive waveform sample
    if near discontinuity:
        apply polynomial correction over 2 samples
    output corrected sample
```

The correction is a 2nd-order polynomial applied over the single sample on each side of the discontinuity, effectively lowpass-filtering the step.

#### Sine Generation: Lookup Table

Instead of calling `std::sin()` for every sample, SonicForge uses a **4096-entry precomputed sine table**:

```
index = phase * 4096
fraction = fractional_part(index)
sample = lerp(table[index], table[index + 1], fraction)
```

This gives ~113 dB accuracy at a fraction of the CPU cost.

---

### 2. Zero-Delay Feedback Filter (StateVariableFilter)

The `StateVariableFilter` implements the **Cytomic SVF formulation** based on Zavalishin's **trapezoidal integration** approach:

#### Mathematical Model

The filter uses the bilinear transform (Tustin's method) instead of forward-Euler:

```
g = tan(π × fc / fs)        # warping coefficient
R = 1 / Q                    # damping factor
H = 1 / (1 + R×g + g²)      # normalization

v0 = input
v3 = (v0 - 2×ic1eq - ic2eq) × H
v1 = g × v3 + ic1eq
v2 = g × v1 + ic2eq

ic1eq = 2×v1 - ic1eq        # update state
ic2eq = 2×v2 - ic2eq

output = select(v0, v1, v2, v3) based on mode
```

**Filter modes:**
- **Lowpass:** output = v2
- **Highpass:** output = v0 - 2×v1 + v2
- **Bandpass:** output = v1
- **Notch:** output = v0 - 2×v1 + v2 (with different scaling)

#### Stability

Resonance is clamped internally to prevent self-oscillation blow-up when the cutoff frequency approaches Nyquist. The clamping is transparent to the caller — the stored Q value is unchanged; only the coefficient in the difference equation is reduced.

---

### 3. Fractional-Sample Delay (DelayLine)

The `DelayLine` uses a **circular buffer** with configurable interpolation:

#### Circular Buffer Mechanics

```
write_pos = (write_pos + 1) % buffer_size
buffer[write_pos] = input
read_pos = (write_pos - delay_samples) % buffer_size
output = interpolate(read_pos)
```

#### Interpolation Methods

**None (Zero-Order Hold):**
```cpp
output = buffer[round(read_pos)]
```
- Fastest, but introduces quantization noise for fractional delays

**Linear (2-Tap):**
```cpp
frac = fractional_part(read_pos)
a = buffer[floor(read_pos)]
b = buffer[ceil(read_pos)]
output = a + frac * (b - a)
```
- Good quality for chorus, flanger, and short delays

**3rd-Order Lagrange (4-Tap):**
```cpp
// Uses 4 surrounding samples for cubic polynomial interpolation
output = Lagrange_interpolation(buffer[i-1], buffer[i], buffer[i+1], buffer[i+2], frac)
```
- Best quality for pitch-shifting and precise delay modulation

---

### 4. Waveshaping (Waveshaper)

Waveshaping applies a **static nonlinear transfer function** to the input signal:

```
output = f(input × drive)
```

#### Transfer Functions

**tanh Soft Clip:**
```cpp
output = tanh(input × drive)
```
Smooth saturation with gradual transition from linear to saturated region.

**Polynomial Soft Clip:**
```cpp
if |x| < 1/3:      output = x
if |x| >= 2/3:     output = sign(x)
else:              output = x × (1.5 - 0.5 × x²)
```
Cheaper than tanh, matches the classic ProDSP polynomial clipper.

**Buchla Wavefolder:**
```cpp
x = input / threshold
if x > 1:  x = 2 - x
if x < -1: x = -2 - x
output = x × threshold
```
Folds the input back on itself at ±1 boundaries, producing rich inharmonic content (West Coast synthesis style).

---

### 5. Parameter Smoothing (SmoothedValue)

Instant parameter changes cause discontinuities that manifest as **clicks or zipper noise**. `SmoothedValue` interpolates between old and new values over a configurable ramp duration.

#### Linear Smoothing

```cpp
step = (target - current) / num_steps
for each sample:
    current += step
    steps_left--
    if steps_left <= 0: current = target
```

Best for: gain, pan, mix, cutoff

#### Multiplicative (Exponential) Smoothing

```cpp
ratio = target / current
multiply = pow(ratio, 1.0 / num_steps)
for each sample:
    current *= multiply
    steps_left--
    if steps_left <= 0: current = target
```

Best for: frequency, Q, log-domain parameters

---

## Thread Safety Model

SonicForge DSP uses a clear thread safety contract:

| Operation | Thread Safety |
|-----------|---------------|
| `process()` / `process_block()` | Audio thread only |
| `set_frequency()` / `set_cutoff_hz()` / etc. | Thread-safe (any thread) via `std::atomic` |
| `get_*()` / `reset_phase()` / `set_phase()` | NOT guaranteed thread-safe when called concurrently with `process()` |

```
┌─────────────────────────────────────────────────────────────┐
│                     Application Code                        │
│                                                             │
│  ┌──────────────┐              ┌──────────────────────┐    │
│  │  Audio Thread│              │   UI / Control Thread│    │
│  │              │              │                      │    │
│  │  process()   │              │  set_frequency()     │    │
│  │  process_    │              │  set_cutoff_hz()     │    │
│  │  block()     │              │  set_waveform()      │    │
│  │              │              │  set_resonance()     │    │
│  └──────┬───────┘              └──────────┬───────────┘    │
│         │                                 │                │
│         ▼                                 ▼                │
│  ┌──────────────────────────────────────────────────┐      │
│  │           std::atomic Parameters                 │      │
│  │    (memory_order_relaxed for lock-free access)   │      │
│  └──────────────────────────────────────────────────┘      │
└─────────────────────────────────────────────────────────────┘
```

[Diagram: Thread safety model showing audio thread calling process() and UI thread calling setters, both accessing shared atomic parameters]

---

## Memory Model

All modules follow the same memory allocation pattern:

```
Construction:    Allocate buffers (one-time heap allocation)
Processing:      Zero allocation (stack-only, real-time safe)
Destruction:     Free buffers
```

The `process()` and `process_block()` methods perform:
- No `new` / `malloc` / `delete` / `free`
- No STL container resizing
- No virtual function dispatch (templates resolve at compile time)

---

## Design Decisions

### Why No Node Graph?

SonicForge deliberately provides standalone modules without a `connect()` or routing system because:
- Users have varying requirements for routing (serial, parallel, feedback, sidechain)
- A built-in graph adds overhead and complexity
- Manual chaining gives full control over buffer management and scheduling

### Why No Envelopes?

ADSR envelopes are highly application-specific (linear, exponential, logarithmic curves, different stage behaviors). SonicForge provides the building blocks (`SmoothedValue`, `Oscillator`, `Waveshaper`) and lets users implement their own envelope generators.

### Why No Polyphony Management?

Voice pooling and voice stealing are synth-specific concerns. SonicForge provides the monophonic modules; users build their own polyphonic layers on top.

---

[Diagram: Memory lifecycle showing one-time allocation at construction, zero-allocation processing loop, and deallocation at destruction]
