# Smoothing


### 5.14 Linear Parameter Smoothing

#### 5.14.1 Definition
Given current value $v_0$, target $T$, sample rate $f_s$, and ramp duration $\tau_r$:
$$\boxed{N = \lceil \tau_r \cdot f_s \rceil}$$
$$\boxed{\delta = \frac{T - v_0}{N}}$$
$$\boxed{v[n+1] = v[n] + \delta, \qquad n = 0, 1, \ldots, N-1}$$
After $N$ steps, $v[N] = v_0 + N\delta = T$. ✓

#### 5.14.2 Derivation
$$\frac{dv}{dt} = \frac{T - v_0}{\tau_r} = \text{const}$$
$$v(t) = v_0 + \frac{T - v_0}{\tau_r} \cdot t, \quad 0 \leq t \leq \tau_r$$
**Step 2.** Sampling at $T_s = 1/f_s$:
$$v[n] = v_0 + (T - v_0) \cdot \frac{n}{N}$$
**Step 3.** The recurrence $v[n+1] = v[n] + \delta$ follows by differencing:
$$v[n+1] - v[n] = (T - v_0) \cdot \frac{1}{N} = \delta$$

#### 5.14.3 Operational Role
**Why smooth?** An instantaneous parameter jump from $v_0$ to $T$ causes a discontinuity in
the signal, heard as a click. Linear smoothing spreads the transition over $N$ samples,

#### 5.14.4 Project Example
```cpp
// From smoothed_value.hpp: Linear specialisation
void set_target(float new_target) noexcept {
    target_    = new_target;
    step_      = (target_ - current_) / num_steps_;  // δ = (T - v₀) / N
    steps_left_= num_steps_;
    is_smoothing_ = true;
}

float process() noexcept {
    current_ += step_;   // v[n+1] = v[n] + δ
    if (--steps_left_ <= 0) { current_ = target_; is_smoothing_ = false; }
    return current_;
}
```
Example: Sweeping gain from $0.2$ to $0.8$ over 20 ms at 48 kHz:
$$N = \lceil 0.02 \times 48000 \rceil = 960, \quad \delta = \frac{0.8 - 0.2}{960} = 6.25 \times 10^{-4}$$
After 960 samples: $v = 0.2 + 960 \times 6.25 \times 10^{-4} = 0.8$ ✓

### 5.15 Multiplicative Parameter Smoothing

#### 5.15.1 Definition
Given current value $v_0 > 0$, target $T > 0$, and $N$ steps:
$$\boxed{\mu = \left(\frac{T}{v_0}\right)^{1/N}}$$
$$\boxed{v[n+1] = v[n] \cdot \mu, \qquad n = 0, 1, \ldots, N-1}$$
After $N$ steps: $v[N] = v_0 \cdot \mu^N = v_0 \cdot (T/v_0)^{N/N} = T$. ✓

#### 5.15.2 Derivation from Exponential ODE
$$\frac{dv}{dt} = \frac{\ln(T/v_0)}{\tau_r} \cdot v$$
$$v(t) = v_0 \cdot e^{\frac{\ln(T/v_0)}{\tau_r} t} = v_0 \cdot \left(\frac{T}{v_0}\right)^{t/\tau_r}$$
**Step 2.** Sampling at $t_n = n/f_s$, with $N = \lceil\tau_r f_s\rceil$:
$$v[n] = v_0 \cdot \left(\frac{T}{v_0}\right)^{n/N}$$
$$\frac{v[n+1]}{v[n]} = \frac{v_0(T/v_0)^{(n+1)/N}}{v_0(T/v_0)^{n/N}} = \left(\frac{T}{v_0}\right)^{1/N} = \mu$$
Hence $v[n+1] = v[n] \cdot \mu$.

#### 5.15.3 Why Use Multiplicative Smoothing for Frequency?

#### 5.15.4 Edge Case: Target = 0
$v[n] \cdot \mu^k > 0$ for all finite $k$). The implementation handles this by computing
$\mu = 0$ when the ratio is non-positive (implying negative or zero target), causing linear
snapping to zero after $N$ steps:
```cpp
// From smoothed_value.hpp: Multiplicative specialisation
if (ratio > 0.0F)
    multiply_ = std::pow(ratio, 1.0F / num_steps_);
else
    multiply_ = 0.0F;
```

#### 5.15.5 Project Example
$$N = \lceil 0.02 \times 48000 \rceil = 960$$
$$\mu = \left(\frac{880}{440}\right)^{1/960} = 2^{1/960} \approx e^{\ln 2 / 960} \approx 1.000722$$
After 480 samples (halfway): $v = 440 \times 1.000722^{480} = 440 \times 2^{480/960} = 440 \times \sqrt{2} \approx 622$ Hz
