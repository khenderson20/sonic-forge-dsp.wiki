# Key Features

This page documents the standout capabilities and unique design decisions of SonicForge DSP.

---

## Core Capabilities

### 1. Zero-Allocation Audio Path

All `process()` and `process_block()` methods perform **zero dynamic memory allocation**. This ensures:
- No garbage collection pauses
- No heap fragmentation
- Deterministic, real-time-safe execution
- No audio dropouts from memory allocation delays

```cpp
// Safe for real-time audio callbacks — no allocation occurs here
float buffer[256];
osc.process_block(buffer, 256);
filter.process_block(buffer, 256);
ws.process_block(buffer, 256);
delay.process_block(buffer, 256);
```

### 2. Lock-Free Parameter Access

Oscillator and StateVariableFilter use `std::atomic` with `memory_order_relaxed` for thread-safe modulation:

```cpp
// Audio thread
float buffer[256];
osc.process_block(buffer, 256);

// UI/control thread (simultaneously safe)
osc.set_frequency(880.0F);
osc.set_waveform(sonicforge::Waveform::SAW);
filter.set_cutoff_hz(4000.0F);
```

### 3. C++17 with Zero Runtime Dependencies

- GoogleTest is only used for tests (fetched via CPM.cmake)
- No external libraries required for the core DSP modules
- Clean, modern C++17 codebase with `[[nodiscard]]`, `std::atomic`, and template specializations

### 4. WebAssembly Ready

Compiles to a standalone `.wasm` binary via Emscripten for AudioWorklet use:

```bash
cd web
emcmake cmake -B build-web -DCMAKE_BUILD_TYPE=Release
cmake --build build-web
```

Output: `sonicforge.wasm` placed in `web/public/` for browser deployment.

---

## Unique Algorithms & Techniques

### PolyBLEP Anti-Aliasing

Sawtooth and square waveforms use **2-point PolyBLEP (Polynomial Bandlimited Step)** to suppress harmonic aliasing at high frequencies:

- A naive saw/square has infinite harmonics at every discontinuity
- PolyBLEP applies a polynomial correction over the single sample on each side of the discontinuity
- Effectively lowpass-filters the step while leaving the rest of the waveform unchanged

```cpp
// Saw and Square use PolyBLEP — Triangle is naturally band-limited
sonicforge::Oscillator osc(sonicforge::Waveform::SAW, 440.0F);  // Anti-aliased
```

### High-Accuracy Sine LUT

Sine generation uses a **4096-entry lookup table** with linear interpolation:
- Peak error: ~2.3e-6 (~−113 dB) versus `std::sin`
- Fraction of the computational cost
- Table is initialized once at program start and shared across all `Oscillator` instances

### Cytomic/Zavalishin ZDF Filter Topology

The StateVariableFilter is based on the **Cytomic SVF formulation** (Andy Simper), derived from Zavalishin's **zero-delay feedback** approach:

- Uses trapezoidal integration instead of forward-Euler
- Numerically stable up to Nyquist
- Resonance clamping prevents self-oscillation blow-up when cutoff approaches Nyquist

```cpp
sonicforge::StateVariableFilter filter{
    sonicforge::FilterMode::Lowpass, 2000.0F, 0.3F, 48000.0F};
```

### Fractional-Sample Delay with Multiple Interpolation Modes

The `DelayLine` supports three interpolation strategies selected at compile time:

| Mode | Quality | CPU Cost | Use Case |
|------|---------|----------|----------|
| `None` | Lowest | Minimal | Integer delays, modulation-free |
| `Linear` | Good | Low | Chorus, flanger, short delays |
| `Lagrange3rd` | Best | Moderate | Pitch-shifting, precise delays |

```cpp
// Compile-time selection — zero dispatch overhead
sonicforge::DelayLine<sonicforge::DelayInterpolation::Lagrange3rd> dl{48000};
```

### Smoothed Parameter Modulation

`SmoothedValue` provides sub-sample parameter ramping to avoid audio artifacts:

| Mode | Best For | Behavior |
|------|----------|----------|
| `Linear` | Gain, pan, mix, cutoff | Constant delta per sample |
| `Multiplicative` | Frequency, Q, log-domain | Constant ratio per sample |

```cpp
sonicforge::SmoothedValue<sonicforge::SmoothingMode::Multiplicative> freq;
freq.reset(440.0F, 48000.0F);
freq.set_ramp_duration(0.02F);  // 20 ms exponential ramp
freq.set_target(880.0F);        // Begin ramping
```

---

## Waveshaping Collection

SonicForge DSP provides a comprehensive set of waveshaping transfer functions:

| Function | Character | Output Range |
|----------|-----------|--------------|
| `soft_clip_tanh` | Smooth saturation (tanh) | [-1, 1] |
| `soft_clip_poly` | Polynomial cubic clipper | [-1, 1] |
| `hard_clip` | Instant limiting at ±1 | [-1, 1] |
| `wavefold_buchla` | Buchla 259-style fold | Unbounded |
| `full_wave_rectify` | Absolute value with sign | [0, 1] |

All functions are **header-only and stateless** — the compiler can inline every call.

---

## Design Philosophy Summary

- **No heap allocation** in the audio path
- **Lock-free parameter access** via `std::atomic`
- **C++17, zero runtime dependencies**
- **WebAssembly ready** for browser deployment
- **Header-only where possible** for maximum inlining
- **Compile-time template specialization** for zero dispatch overhead

---

[Diagram: Block diagram showing Oscillator → SmoothedValue → StateVariableFilter → Waveshaper → DelayLine signal flow]
