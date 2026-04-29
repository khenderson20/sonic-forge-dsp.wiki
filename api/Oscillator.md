# Oscillator

**Header:** `include/sonicforge/oscillator.hpp`

## `Waveform` Enum
```cpp
enum class Waveform : uint8_t {
    SINE,     ///< Pure sine wave (LUT-accelerated)
    SAW,      ///< Sawtooth (PolyBLEP anti-aliased)
    SQUARE,   ///< Square wave (PolyBLEP anti-aliased)
    TRIANGLE  ///< Triangle (naturally band-limited)
};
```

## `Oscillator` Class
```cpp
class Oscillator {
public:
    explicit Oscillator(Waveform waveform = Waveform::SINE,
                        float frequency = 440.0F,
                        float sample_rate = 48000.0F);

    // Audio Processing (Audio Thread Only)
    [[nodiscard]] float process() noexcept;
    void process_block(float* buffer, std::size_t num_samples) noexcept;

    // Setters (Thread-Safe via std::atomic)
    void set_frequency(float frequency) noexcept;
    void set_waveform(Waveform waveform) noexcept;
    void set_sample_rate(float sample_rate) noexcept;

    // Phase Control (Not Thread-Safe)
    void reset_phase() noexcept;
    void set_phase(float phase) noexcept;

    // Getters (Not Thread-Safe)
    [[nodiscard]] float get_frequency() const noexcept;
    [[nodiscard]] Waveform get_waveform() const noexcept;
    [[nodiscard]] float get_sample_rate() const noexcept;
    [[nodiscard]] float get_phase() const noexcept;

    // Static Utility
    [[nodiscard]] static float sample_at(Waveform wf, float phase, float dt) noexcept;
};
```
