# Waveshaper

**Header:** `include/sonicforge/waveshaper.hpp`

## `WaveshaperShape` Enum
```cpp
enum class WaveshaperShape : uint8_t {
    Tanh,
    Poly,
    HardClip,
    WaveFold
};
```

## Stateless Transfer Functions
```cpp
float soft_clip_tanh(float x) noexcept;
float soft_clip_poly(float x) noexcept;
float hard_clip(float x) noexcept;
float wavefold_buchla(float x, float threshold = 1.0F) noexcept;
float full_wave_rectify(float x) noexcept;
```

## `WaveshaperProcessor` Class
```cpp
class WaveshaperProcessor {
public:
    explicit WaveshaperProcessor(WaveshaperShape shape = WaveshaperShape::Tanh,
                                 float drive = 1.0F) noexcept;

    // Audio Processing (Audio Thread Only)
    [[nodiscard]] float process(float in) noexcept;
    void process_block(float* buffer, std::size_t num_samples) noexcept;

    // Setters (Not Thread-Safe)
    void set_drive(float gain) noexcept;
    void set_shape(WaveshaperShape s) noexcept;

    // Getters (Not Thread-Safe)
    [[nodiscard]] float get_drive() const noexcept;
    [[nodiscard]] WaveshaperShape get_shape() const noexcept;
};
```
