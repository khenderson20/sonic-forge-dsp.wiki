# DelayLine

**Header:** `include/sonicforge/delayline.hpp`

## `DelayInterpolation` Enum
```cpp
enum class DelayInterpolation : uint8_t {
    None,       ///< Nearest-sample (zero-order hold)
    Linear,     ///< Linear interpolation (2-tap)
    Lagrange3rd ///< 3rd-order Lagrange (4-tap)
};
```

## `DelayLine<Interp>` Class Template
```cpp
template <DelayInterpolation Interp>
class DelayLine {
public:
    explicit DelayLine(std::size_t max_samples);

    // Parameter Setters (Not Thread-Safe)
    void set_delay(float samples) noexcept;
    void set_feedback(float amount) noexcept;
    void set_max_delay(std::size_t max_samples); // Resizes buffer

    // Audio Processing (Audio Thread Only)
    [[nodiscard]] float read(float delay_samples) const noexcept;  // Read (no feedback)
    [[nodiscard]] float process(float in) noexcept;                // Write + read + feedback
    void process_block(float* buffer, std::size_t num_samples) noexcept;

    // Utilities (Not Thread-Safe)
    void reset() noexcept;

    // Getters (Not Thread-Safe)
    [[nodiscard]] float get_delay() const noexcept;
    [[nodiscard]] float get_feedback() const noexcept;
    [[nodiscard]] std::size_t get_max_delay() const noexcept;
};
```
