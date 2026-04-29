# Delays


### 5.7 Linear Delay Interpolation

#### 5.7.1 Circular Buffer
The delay line stores samples in a circular buffer of size $N_\text{buf}$:
- **Write pointer** $w$: current write index
- **Read position** for delay $d$ samples: $r = (w - \lfloor d \rfloor) \bmod N_\text{buf}$
For integer delays $d \in \mathbb{Z}$, $y[n] = x[n - d]$ exactly.

#### 5.7.2 Fractional Delay via Linear Interpolation
For a fractional delay $d = \lfloor d \rfloor + \alpha$, $\alpha \in [0,1)$:
$$\boxed{y = s_0 + \alpha(s_1 - s_0) = (1 - \alpha)s_0 + \alpha s_1}$$
where $s_0 = \text{buffer}[r],\; s_1 = \text{buffer}[(r-1) \bmod N_\text{buf}]$.

#### 5.7.3 Derivation
From Lagrange interpolation with 2 nodes $x_0 = 0, x_1 = 1$, $y_0 = s_0, y_1 = s_1$:
$$P(\alpha) = s_0 \cdot \frac{\alpha - 1}{0 - 1} + s_1 \cdot \frac{\alpha - 0}{1 - 0} = s_0(1-\alpha) + s_1\alpha$$

#### 5.7.4 Frequency Response
$$H_\text{lin}(e^{j\hat{\omega}}) = e^{-j\hat{\omega}\alpha} \cdot \frac{\sin(\hat{\omega}/2)}{\hat{\omega}/2}$$
The magnitude $|\text{sinc}(\hat{\omega}/2)|$ rolls off at high frequencies, introducing
attenuation of $\approx -3$ dB at $f_N/2$. This is acceptable for chorus/flanger effects

#### 5.7.5 Project Example
```cpp
// From delayline.cpp: read_internal() for Linear specialisation
float DelayLine<DelayInterpolation::Linear>::read_internal(float delay_samples) const noexcept {
    const int sz    = static_cast<int>(buffer_.size());
    const float frac = delay_samples - std::floor(delay_samples);    // α
    const int idx0  = wrap_index(static_cast<int>(write_pos_)
                       - static_cast<int>(std::floor(delay_samples)), sz);  // r
    const int idx1  = wrap_index(idx0 - 1, sz);                             // r-1
    const float s0  = buffer_[idx0];   // s₀
    const float s1  = buffer_[idx1];   // s₁
    return s0 + frac * (s1 - s0);      // s₀ + α(s₁ - s₀)
}
```
At $d = 100.7$: $\lfloor d \rfloor = 100$, $\alpha = 0.7$.
Output $= 0.3 \cdot s_{100} + 0.7 \cdot s_{101}$ — a weighted blend of adjacent samples.

### 5.8 3rd-Order Lagrange Delay Interpolation

#### 5.8.1 Definition
$s_{-1}, s_0, s_1, s_2$ at integer positions $-1, 0, 1, 2$, interpolating at
fractional offset $f \in [0,1)$:
$$\boxed{y = c_0 s_{-1} + c_1 s_0 + c_2 s_1 + c_3 s_2}$$
$$\boxed{c_0 = \frac{-f^3 + 2f^2 - f}{2}, \quad c_1 = \frac{3f^3 - 5f^2 + 2}{2}}$$
$$\boxed{c_2 = \frac{-3f^3 + 4f^2 + f}{2}, \quad c_3 = \frac{f^3 - f^2}{2}}$$

#### 5.8.2 Derivation via Lagrange Basis Polynomials
With nodes $x_0 = -1,\, x_1 = 0,\, x_2 = 1,\, x_3 = 2$ and evaluation point $x = f \in [0,1)$:
**Basis polynomial $L_0$ (for $s_{-1}$):**
$$L_0(f) = \frac{(f-0)(f-1)(f-2)}{(-1-0)(-1-1)(-1-2)} = \frac{f(f-1)(f-2)}{(-1)(-2)(-3)} = \frac{f(f-1)(f-2)}{-6}$$
$$f(f-1)(f-2) = f^3 - 3f^2 + 2f$$
$$L_0(f) = \frac{-(f^3 - 3f^2 + 2f)}{6} = \frac{-f^3 + 3f^2 - 2f}{6}$$
> $\{0, 1, 2, 3\}$ evaluated at $f$:
**From the source:** The code shifts **base** by +1 so tap 0 maps to delay $d$, and uses
fractional position $f$ from the floor of the delay. The actual Lagrange basis with nodes
$\{0, 1, 2, 3\}$ at value $f$ is:
$$L_0(f) = \frac{(f-1)(f-2)(f-3)}{(0-1)(0-2)(0-3)} = \frac{(f-1)(f-2)(f-3)}{-6}$$
$$L_1(f) = \frac{f(f-2)(f-3)}{(1)(1-2)(1-3)} = \frac{f(f-2)(f-3)}{2}$$
$$L_2(f) = \frac{f(f-1)(f-3)}{(2)(2-1)(2-3)} = \frac{f(f-1)(f-3)}{-2}$$
$$L_3(f) = \frac{f(f-1)(f-2)}{(3)(3-1)(3-2)} = \frac{f(f-1)(f-2)}{6}$$
$$c_0 = \frac{-f^3 + 2f^2 - f}{2}, \quad c_1 = \frac{3f^3 - 5f^2 + 2}{2}, \quad c_2 = \frac{-3f^3 + 4f^2 + f}{2}, \quad c_3 = \frac{f^3 - f^2}{2}$$
**Verification:** At $f = 0$: $c_0 = 0,\; c_1 = 1,\; c_2 = 0,\; c_3 = 0$.
Output $= s_0$. Correct — zero fractional offset returns the on-sample value.
At $f = 1$: $c_0 = (-1+2-1)/2 = 0$, $c_1 = (3-5+2)/2 = 0$,
$c_2 = (-3+4+1)/2 = 1$, $c_3 = (1-1)/2 = 0$.
Output $= s_1$. ✓

#### 5.8.3 Frequency Response
interpolation, maintaining accuracy up to $\approx 0.45 f_s$ (versus $\approx 0.25 f_s$

#### 5.8.4 Project Example
```cpp
// From delayline.cpp: Lagrange3rd read_internal()
const float f  = frac, f2 = f*f, f3 = f2*f;

const float c0 = (-f3 + 2.0F*f2 - f)       * 0.5F;  // L₀(f)
const float c1 = ( 3.0F*f3 - 5.0F*f2 + 2.0F) * 0.5F;  // L₁(f)
const float c2 = (-3.0F*f3 + 4.0F*f2 + f)   * 0.5F;  // L₂(f)
const float c3 = ( f3 - f2)                  * 0.5F;  // L₃(f)

float out = 0.0F;
for (int tap = 0; tap < 4; ++tap) { out += buffer[...] * coeffs[tap]; }
```
At $f = 0.5$:
- $c_0 = (-0.125 + 0.5 - 0.5)/2 = -0.0625$
- $c_1 = (0.375 - 1.25 + 2)/2 = 0.5625$
- $c_2 = (-0.375 + 1.0 + 0.5)/2 = 0.5625$
- $c_3 = (0.125 - 0.25)/2 = -0.0625$
Sum of coefficients: $-0.0625 + 0.5625 + 0.5625 - 0.0625 = 1.0$. ✓ (partition of unity)
