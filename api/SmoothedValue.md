# SmoothedValue

**Header:** `include/sonicforge/smoothed_value.hpp`

## `SmoothingMode` Enum
```cpp
enum class SmoothingMode : uint8_t {
    Linear,        ///< Constant delta per sample
    Multiplicative ///< Constant ratio per sample
};
```

## `SmoothedValue<Mode>` Class Template
```cpp
template <SmoothingMode Mode>
class SmoothedValue {
public:
    SmoothedValue() noexcept;
    explicit SmoothedValue(float initial_value) noexcept;

    // Initialization (Not Thread-Safe)
    void reset(float initial_value, float sample_rate) noexcept;

    // Configuration (Not Thread-Safe)
    void set_ramp_duration(float seconds) noexcept;
    void set_target(float new_target) noexcept;

    // Audio Processing (Audio Thread Only)
    [[nodiscard]] float process() noexcept;
    void process_block(float* buffer, int num_samples) noexcept;

    // Utilities (Not Thread-Safe)
    void snap_to_target() noexcept;

    // Getters (Not Thread-Safe)
    [[nodiscard]] float get_current() const noexcept;
    [[nodiscard]] float get_target() const noexcept;
    [[nodiscard]] float get_ramp_duration() const noexcept;
    [[nodiscard]] bool is_smoothing() const noexcept;
};
```
