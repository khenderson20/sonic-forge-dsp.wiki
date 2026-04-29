# API Reference

This page provides structured documentation for all core modules, classes, and functions in SonicForge DSP.

---

## Module Overview

| Module | File | Description |
|--------|------|-------------|
| Oscillator | `include/sonicforge/oscillator.hpp` | Band-limited waveform generators (sine, saw, square, triangle) |
| StateVariableFilter | `include/sonicforge/state_variable_filter.hpp` | Resonant multi-mode filter (LP/HP/BP/notch) |
| DelayLine | `include/sonicforge/delayline.hpp` | Fractional-sample delay line with configurable interpolation |
| Waveshaper | `include/sonicforge/waveshaper.hpp` | Static waveshaping transfer functions and processor |
| SmoothedValue | `include/sonicforge/smoothed_value.hpp` | Sub-sample parameter smoothing (linear and multiplicative) |

---

## Oscillator

**File:** `include/sonicforge/oscillator.hpp`

### Enumerations

#### `Waveform`

```cpp
enum class Waveform : uint8_t {
    SINE,     ///< Pure sine wave — LUT-accelerated
    SAW,      ///< Sawtooth — PolyBLEP anti-aliased
    SQUARE,   ///< Square wave — PolyBLEP anti-aliased
    TRIANGLE  ///< Triangle — naturally band-limited
};
```

### Class: `Oscillator`

```cpp
class Oscillator {
public:
    // Constructor
    explicit Oscillator(Waveform waveform = Waveform::SINE,
                        float frequency = 440.0F,
                        float sample_rate = 48000.0F);

    // Audio processing
    [[nodiscard]] float process() noexcept;
    void process_block(float* buffer, std::size_t num_samples) noexcept;

    // Thread-safe setters
    void set_frequency(float frequency) noexcept;
    void set_waveform(Waveform waveform) noexcept;
    void set_sample_rate(float sample_rate) noexcept;

    // Phase control
    void reset_phase() noexcept;
    void set_phase(float phase) noexcept;

    // Getters
    [[nodiscard]] float get_frequency() const noexcept;
    [[nodiscard]] Waveform get_waveform() const noexcept;
    [[nodiscard]] float get_sample_rate() const noexcept;
    [[nodiscard]] float get_phase() const noexcept;

    // Static utility
    [[nodiscard]] static float sample_at(Waveform wf, float phase, float dt) noexcept;
};
```

#### Constructor

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `waveform` | `Waveform` | `SINE` | Waveform type to generate |
| `frequency` | `float` | `440.0F` | Initial frequency in Hz |
| `sample_rate` | `float` | `48000.0F` | Audio sample rate in Hz |

**Note:** Invalid waveform values are silently replaced with `SINE`. Non-positive frequency or sample_rate values are replaced by their defaults.

#### Audio Processing

| Method | Description | Thread Safety |
|--------|-------------|---------------|
| `process()` | Generate next sample, returns value in [-1.0, 1.0] | Audio thread only |
| `process_block(buffer, num_samples)` | Fill buffer with samples | Audio thread only |

#### Parameter Setters (Thread-Safe)

| Method | Description | Range |
|--------|-------------|-------|
| `set_frequency(frequency)` | Set oscillator frequency | Clamped to [0.1, Nyquist] |
| `set_waveform(waveform)` | Set waveform type | Valid `Waveform` enum values |
| `set_sample_rate(sample_rate)` | Set sample rate | Must be positive |

#### Phase Control

| Method | Description |
|--------|-------------|
| `reset_phase()` | Reset phase accumulator to zero |
| `set_phase(phase)` | Set phase directly (wrapped to [0.0, 1.0)) |

#### Static Utility

| Method | Description |
|--------|-------------|
| `sample_at(wf, phase, dt)` | Evaluate waveform at arbitrary phase (stateless). Used for wavetable rendering and visualization. |

---

## StateVariableFilter

**File:** `include/sonicforge/state_variable_filter.hpp`

### Enumerations

#### `FilterMode`

```cpp
enum class FilterMode : uint8_t {
    Lowpass,   ///< Attenuates frequencies above cutoff
    Highpass,  ///< Attenuates frequencies below cutoff
    Bandpass,  ///< Passes narrow band around cutoff
    Notch      ///< Rejects narrow band around cutoff
};
```

### Class: `StateVariableFilter`

```cpp
class StateVariableFilter {
public:
    // Constructor
    StateVariableFilter(FilterMode mode = FilterMode::Lowpass,
                        float cutoff_hz = 1000.0F,
                        float resonance = 0.5F,
                        float sample_rate = 48000.0F);

    // Audio processing
    [[nodiscard]] float process(float in) noexcept;
    void process_block(float* buffer, std::size_t num_samples) noexcept;

    // Thread-safe setters
    void set_cutoff_hz(float hz) noexcept;
    void set_resonance(float q) noexcept;
    void set_mode(FilterMode mode) noexcept;
    void set_sample_rate(float sample_rate) noexcept;

    // Utilities
    void reset() noexcept;

    // Getters
    [[nodiscard]] float get_cutoff_hz() const noexcept;
    [[nodiscard]] float get_resonance() const noexcept;
    [[nodiscard]] FilterMode get_mode() const noexcept;
    [[nodiscard]] float get_sample_rate() const noexcept;
};
```

#### Constructor

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `mode` | `FilterMode` | `Lowpass` | Filter response type |
| `cutoff_hz` | `float` | `1000.0F` | Corner frequency in Hz |
| `resonance` | `float` | `0.5F` | Resonance amount in [0, 1] |
| `sample_rate` | `float` | `48000.0F` | Audio sample rate in Hz |

#### Audio Processing

| Method | Description |
|--------|-------------|
| `process(in)` | Process single sample, return filtered output |
| `process_block(buffer, num_samples)` | Process buffer in-place |

#### Parameter Setters (Thread-Safe)

| Method | Description | Range |
|--------|-------------|-------|
| `set_cutoff_hz(hz)` | Set corner frequency | Positive values |
| `set_resonance(q)` | Set resonance amount | [0, 1] |
| `set_mode(mode)` | Set filter response type | Valid `FilterMode` values |
| `set_sample_rate(sample_rate)` | Set sample rate | Positive values |

#### Utilities

| Method | Description |
|--------|-------------|
| `reset()` | Clear internal state (set delay elements to zero) |

---

## DelayLine

**File:** `include/sonicforge/delayline.hpp`

### Enumerations

#### `DelayInterpolation`

```cpp
enum class DelayInterpolation : uint8_t {
    None,       ///< Nearest-sample (zero-order hold)
    Linear,     ///< Linear interpolation (2-tap)
    Lagrange3rd ///< 3rd-order Lagrange (4-tap)
};
```

### Class Template: `DelayLine<Interp>`

```cpp
template <DelayInterpolation Interp>
class DelayLine {
public:
    // Constructor
    explicit DelayLine(std::size_t max_samples);

    // Parameter setters
    void set_delay(float samples) noexcept;
    void set_feedback(float amount) noexcept;
    void set_max_delay(std::size_t max_samples);

    // Audio processing
    [[nodiscard]] float read(float delay_samples) const noexcept;  // Fractional read (no feedback)
    [[nodiscard]] float process(float in) noexcept;                // Write + read with feedback
    void process_block(float* buffer, std::size_t num_samples) noexcept;

    // Utilities
    void reset() noexcept;

    // Getters
    [[nodiscard]] float get_delay() const noexcept;
    [[nodiscard]] float get_feedback() const noexcept;
    [[nodiscard]] std::size_t get_max_delay() const noexcept;
};
```

#### Constructor

| Parameter | Type | Description |
|-----------|------|-------------|
| `max_samples` | `std::size_t` | Maximum delay buffer size in samples |

#### Parameter Setters

| Method | Description | Range |
|--------|-------------|-------|
| `set_delay(samples)` | Set delay length in samples | [0, max_samples] |
| `set_feedback(amount)` | Set feedback amount | [0, 1) |
| `set_max_delay(max_samples)` | Resize delay buffer | Any positive size |

#### Audio Processing

| Method | Description |
|--------|-------------|
| `read(delay_samples)` | Read at arbitrary fractional position (no feedback) |
| `process(in)` | Write input and return delayed output (with feedback) |
| `process_block(buffer, num_samples)` | Process buffer in-place |

#### Specializations

The template has three explicit specializations:

- `DelayLine<DelayInterpolation::None>` — Integer-only delay
- `DelayLine<DelayInterpolation::Linear>` — 2-tap linear interpolation
- `DelayLine<DelayInterpolation::Lagrange3rd>` — 4-tap cubic Lagrange interpolation

---

## Waveshaper

**File:** `include/sonicforge/waveshaper.hpp`

### Enumerations

#### `WaveshaperShape`

```cpp
enum class WaveshaperShape : uint8_t {
    Tanh,       ///< Hyperbolic tangent saturation
    Poly,       ///< Polynomial cubic clipper
    HardClip,   ///< Instant limiting at ±1
    WaveFold    ///< Buchla 259-style wavefolding
};
```

### Stateless Transfer Functions

| Function | Signature | Description |
|----------|-----------|-------------|
| `soft_clip_tanh` | `float soft_clip_tanh(float x)` | Smooth saturation via tanh, output in [-1, 1] |
| `soft_clip_poly` | `float soft_clip_poly(float x)` | Polynomial cubic clipper, output in [-1, 1] |
| `hard_clip` | `float hard_clip(float x)` | Hard limiting at ±1, output in [-1, 1] |
| `wavefold_buchla` | `float wavefold_buchla(float x, float threshold = 1.0F)` | Buchla-style wavefolding |
| `full_wave_rectify` | `float full_wave_rectify(float x)` | Full-wave rectifier, output in [0, 1] |

### Class: `WaveshaperProcessor`

```cpp
class WaveshaperProcessor {
public:
    // Constructor
    explicit WaveshaperProcessor(WaveshaperShape shape = WaveshaperShape::Tanh,
                                 float drive = 1.0F) noexcept;

    // Audio processing
    [[nodiscard]] float process(float in) noexcept;
    void process_block(float* buffer, std::size_t num_samples) noexcept;

    // Setters (NOT thread-safe)
    void set_drive(float gain) noexcept;
    void set_shape(WaveshaperShape s) noexcept;

    // Getters
    [[nodiscard]] float get_drive() const noexcept;
    [[nodiscard]] WaveshaperShape get_shape() const noexcept;
};
```

#### Constructor

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `shape` | `WaveshaperShape` | `Tanh` | Transfer function to use |
| `drive` | `float` | `1.0F` | Pre-gain applied before transfer function |

**Note:** `set_drive()` and `set_shape()` are NOT thread-safe. Set parameters before the audio callback, or synchronize externally.

---

## SmoothedValue

**File:** `include/sonicforge/smoothed_value.hpp`

### Enumerations

#### `SmoothingMode`

```cpp
enum class SmoothingMode : uint8_t {
    Linear,        ///< Constant delta per sample (gain, pan, mix)
    Multiplicative ///< Constant ratio per sample (frequency, Q)
};
```

### Class Template: `SmoothedValue<Mode>`

```cpp
template <SmoothingMode Mode>
class SmoothedValue {
public:
    // Constructors
    SmoothedValue() noexcept;
    explicit SmoothedValue(float initial_value) noexcept;

    // Initialization
    void reset(float initial_value, float sample_rate) noexcept;

    // Configuration
    void set_ramp_duration(float seconds) noexcept;
    void set_target(float new_target) noexcept;

    // Audio processing
    [[nodiscard]] float process() noexcept;
    void process_block(float* buffer, int num_samples) noexcept;

    // Utilities
    void snap_to_target() noexcept;

    // Getters
    [[nodiscard]] float get_current() const noexcept;
    [[nodiscard]] float get_target() const noexcept;
    [[nodiscard]] float get_ramp_duration() const noexcept;
    [[nodiscard]] bool is_smoothing() const noexcept;
};
```

#### Constructor

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `initial_value` | `float` | — | Starting value (also set as initial target) |

#### Configuration

| Method | Description |
|--------|-------------|
| `reset(initial_value, sample_rate)` | Reset smoother to known value and sample rate |
| `set_ramp_duration(seconds)` | Set ramp duration in seconds |
| `set_target(new_target)` | Begin ramping to new target value |

#### Audio Processing

| Method | Description |
|--------|-------------|
| `process()` | Advance ramp by one sample, return smoothed value |
| `process_block(buffer, num_samples)` | Fill buffer with next `num_samples` smoothed values |

#### Utilities

| Method | Description |
|--------|-------------|
| `snap_to_target()` | Immediately jump to target (stop smoothing) |
| `is_smoothing()` | Returns true if ramp is in progress |

#### Specializations

- `SmoothedValue<SmoothingMode::Linear>` — Linear interpolation (constant delta per sample)
- `SmoothedValue<SmoothingMode::Multiplicative>` — Exponential interpolation (constant ratio per sample)

---

## Thread Safety Summary

| Module | `process()` | Setters | Getters |
|--------|-------------|---------|---------|
| `Oscillator` | Audio thread only | Thread-safe (atomic) | Not thread-safe with process() |
| `StateVariableFilter` | Audio thread only | Thread-safe (atomic) | Not thread-safe with process() |
| `DelayLine` | Audio thread only | NOT thread-safe | NOT thread-safe |
| `WaveshaperProcessor` | Audio thread only | NOT thread-safe | NOT thread-safe |
| `SmoothedValue` | Audio thread only | NOT thread-safe | NOT thread-safe |

---

## Constants and Defaults

| Constant | Value | Module |
|----------|-------|--------|
| Default frequency | 440.0 Hz | Oscillator |
| Default sample rate | 48000.0 Hz | All modules |
| Sine LUT size | 4096 entries | Oscillator |
| Default ramp duration | 10 ms | SmoothedValue |
| Default resonance | 0.5 | StateVariableFilter |
| Default drive | 1.0F | WaveshaperProcessor |
