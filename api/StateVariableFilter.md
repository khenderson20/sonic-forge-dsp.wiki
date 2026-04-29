# StateVariableFilter

**Header:** `include/sonicforge/state_variable_filter.hpp`

## `FilterMode` Enum
```cpp
enum class FilterMode : uint8_t {
    Lowpass,
    Highpass,
    Bandpass,
    Notch
};
```

## `StateVariableFilter` Class
```cpp
class StateVariableFilter {
public:
    StateVariableFilter(FilterMode mode = FilterMode::Lowpass,
                        float cutoff_hz = 1000.0F,
                        float resonance = 0.5F,
                        float sample_rate = 48000.0F);

    // Audio Processing (Audio Thread Only)
    [[nodiscard]] float process(float in) noexcept;
    void process_block(float* buffer, std::size_t num_samples) noexcept;

    // Setters (Thread-Safe via std::atomic)
    void set_cutoff_hz(float hz) noexcept;
    void set_resonance(float q) noexcept;
    void set_mode(FilterMode mode) noexcept;
    void set_sample_rate(float sample_rate) noexcept;

    // Utilities (Not Thread-Safe)
    void reset() noexcept;

    // Getters (Not Thread-Safe)
    [[nodiscard]] float get_cutoff_hz() const noexcept;
    [[nodiscard]] float get_resonance() const noexcept;
    [[nodiscard]] FilterMode get_mode() const noexcept;
    [[nodiscard]] float get_sample_rate() const noexcept;
};
```
