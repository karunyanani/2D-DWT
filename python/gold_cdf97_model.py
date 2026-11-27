"""
================================================================================
CDF 9/7 Discrete Wavelet Transform (DWT) & IDWT Golden Reference Model
Based on: "An Area-Efficient VLSI Architecture for High-Throughput Computation 
           of the 2-D DWT", IEEE TVLSI 2025.
================================================================================
"""

import numpy as np

# Exact lifting coefficients for CDF 9/7
ALPHA = -1.586134342
BETA  = -0.052980118
GAMMA =  0.882911075
DELTA =  0.443506852
K_VAL =  1.230174105

SCALE_BITS = 13
SCALE_FACTOR = 1 << SCALE_BITS  # 8192

# Paper Table III Booth-Approximated Multipliers
BOOTH_COEFFS_FWD = {
    'A': -5168,
    'B':  97408,
    'C': -4688,
    'D':    219,
    'E':  20928,
    'F':  27904
}

# Paper Table VI Inverse Booth-Approximated Multipliers
BOOTH_COEFFS_INV = {
    '1_abgK':  89088,
    'K_abgd': 307200,
    'gd':       3199,
    'bg':       -384,
    'ab':        688,
    'a':      -13056
}

def booth_mult(in_val, mode):
    """
    Bit-exact hardware model of the 3-adder 2-stage Booth multipliers (Figure 4)
    """
    val = int(in_val)
    if mode == 'A':
        # -5168: -(2^2 + 1)*2^10 - 2^5 - 2^4
        r1 = (val << 2) + val
        r2 = (val << 5) + (val << 4)
        prod = -(r1 << 10) - r2
    elif mode == 'B':
        # 97408: (2^1 + 1)*2^15 - 2^10 + 2^7
        r1 = (val << 1) + val
        r2 = -(val << 10) + (val << 7)
        prod = (r1 << 15) + r2
    elif mode == 'C':
        # -4688: -2^12 - 2^9 - 2^6 - 2^4 = -(2^3 + 1)*2^9 - (2^2 + 1)*2^4
        r1 = (val << 3) + val
        r2 = (val << 2) + val
        prod = -(r1 << 9) - (r2 << 4)
    elif mode == 'D':
        # 219: 2^8 - 2^5 - (2^2 + 1)
        r1 = (val << 8) - (val << 5)
        r2 = (val << 2) + val
        prod = r1 - r2
    elif mode == 'E':
        # 20928: (2^2 + 1)*2^12 + 2^9 - 2^6
        r1 = (val << 2) + val
        r2 = (val << 9) - (val << 6)
        prod = (r1 << 12) + r2
    elif mode == 'F':
        # 27904: (2^15 - 2^12) - (2^9 + 2^8)
        r1 = (val << 15) - (val << 12)
        r2 = (val << 9) + (val << 8)
        prod = r1 - r2
    else:
        raise ValueError(f"Unknown mode: {mode}")

    # Arithmetic right shift by 13 bits
    return prod >> SCALE_BITS


def forward_1d_dwt_paper_fixed(x, fractional_scale=1.0):
    """
    1-D DWT using the Paper's modified flipping formulas (Eq 2a-2h) with bit-exact Booth multipliers.
    """
    N = len(x)
    assert N % 2 == 0, "Signal length must be even"
    half_N = N // 2
    
    # Scale input to fixed-point integer (e.g. 16-bit)
    s = np.array([int(round(x[2*n] * fractional_scale)) for n in range(half_N)], dtype=np.int64)
    d = np.array([int(round(x[2*n + 1] * fractional_scale)) for n in range(half_N)], dtype=np.int64)
    
    # Intermediate arrays
    y_odd_div_a      = np.zeros(half_N, dtype=np.int64)
    y_even_div_ab    = np.zeros(half_N, dtype=np.int64)
    y_even_gd_div_K  = np.zeros(half_N, dtype=np.int64)
    y_odd_d_div_K    = np.zeros(half_N, dtype=np.int64)
    y_even_div_K     = np.zeros(half_N, dtype=np.int64)
    H_d_div_K        = np.zeros(half_N, dtype=np.int64)
    L_out            = np.zeros(half_N, dtype=np.int64)
    H_out            = np.zeros(half_N, dtype=np.int64)
    
    # (2a) (1/alpha)*y(2n+1) = (1/alpha)*x(2n+1) + x(2n) + x(2n+2)
    for n in range(half_N):
        x2n = s[n]
        x2n2 = s[n+1] if (n + 1 < half_N) else s[n] # symmetric boundary
        term_a = booth_mult(d[n], 'A')
        y_odd_div_a[n] = term_a + x2n + x2n2

    # (2b) (1/alphabeta)*y(2n) = (1/alphabeta)*x(2n) + (1/alpha)*y(2n-1) + (1/alpha)*y(2n+1)
    for n in range(half_N):
        term_b = booth_mult(s[n], 'B')
        prev_y_odd = y_odd_div_a[n-1] if n > 0 else y_odd_div_a[0]
        curr_y_odd = y_odd_div_a[n]
        y_even_div_ab[n] = term_b + prev_y_odd + curr_y_odd

    # (2c) (gamma*delta/K)*y(2n) = (1/alphabeta)*y(2n) * (alphabeta*gamma*delta/K) [Submodule D]
    for n in range(half_N):
        y_even_gd_div_K[n] = booth_mult(y_even_div_ab[n], 'D')

    # (2d) (delta/K)*y(2n-1) = (1/alpha)*y(2n-1) * (alpha*delta/K) [Submodule C]
    for n in range(half_N):
        y_odd_d_div_K[n] = booth_mult(y_odd_div_a[n], 'C')

    # (2e) (1/K)*y(2n-2) = (gamma*delta/K)*y(2n-2) * (1/gamma*delta) [Submodule E]
    for n in range(half_N):
        y_even_div_K[n] = booth_mult(y_even_gd_div_K[n], 'E')

    # (2f) (delta/K)*H(2n-1) = (gamma*delta/K)*y(2n-2) + (gamma*delta/K)*y(2n) + (delta/K)*y(2n-1)
    for n in range(half_N):
        left_even  = y_even_gd_div_K[n]
        right_even = y_even_gd_div_K[n+1] if n + 1 < half_N else y_even_gd_div_K[n]
        curr_odd   = y_odd_d_div_K[n]
        H_d_div_K[n] = left_even + right_even + curr_odd

    # (2g) (1/K)*L(2n-2) = (delta/K)*H(2n-3) + (delta/K)*H(2n-1) + (1/K)*y(2n-2)
    for n in range(half_N):
        left_odd  = H_d_div_K[n-1] if n > 0 else H_d_div_K[0]
        right_odd = H_d_div_K[n]
        curr_even = y_even_div_K[n]
        L_out[n]  = left_odd + right_odd + curr_even

    # (2h) K*H(2n-1) = (delta/K)*H(2n-1) * (K^2/delta) [Submodule F]
    for n in range(half_N):
        H_out[n] = booth_mult(H_d_div_K[n], 'F')

    # Rescale back if fractional_scale was used
    return L_out.astype(np.float64) / fractional_scale, H_out.astype(np.float64) / fractional_scale


def forward_1d_dwt_float_ref(x):
    """
    Standard CDF 9/7 floating-point lifting DWT (MATLAB / JPEG 2000 reference)
    """
    x = np.asarray(x, dtype=np.float64)
    N = len(x)
    half_N = N // 2
    
    s = x[0::2].copy()
    d = x[1::2].copy()
    
    # Step 1: d[n] += alpha * (s[n] + s[n+1])
    s_ext = np.pad(s, (0, 1), mode='edge')
    d1 = d + ALPHA * (s_ext[:-1] + s_ext[1:])
    
    # Step 2: s[n] += beta * (d[n-1] + d[n])
    d1_ext = np.pad(d1, (1, 0), mode='edge')
    s1 = s + BETA * (d1_ext[:-1] + d1_ext[1:])
    
    # Step 3: d[n] += gamma * (s[n] + s[n+1])
    s1_ext = np.pad(s1, (0, 1), mode='edge')
    d2 = d1 + GAMMA * (s1_ext[:-1] + s1_ext[1:])
    
    # Step 4: s[n] += delta * (d[n-1] + d[n])
    d2_ext = np.pad(d2, (1, 0), mode='edge')
    s2 = s1 + DELTA * (d2_ext[:-1] + d2_ext[1:])
    
    # Normalization
    L = s2 / K_VAL
    H = d2 * K_VAL
    return L, H


def inverse_1d_dwt_float_ref(L, H):
    """
    Standard CDF 9/7 floating-point inverse lifting DWT
    """
    half_N = len(L)
    N = 2 * half_N
    
    # Undo normalization
    s2 = L * K_VAL
    d2 = H / K_VAL
    
    # Step 4 inverse: s1[n] = s2[n] - delta * (d2[n-1] + d2[n])
    d2_ext = np.pad(d2, (1, 0), mode='edge')
    s1 = s2 - DELTA * (d2_ext[:-1] + d2_ext[1:])
    
    # Step 3 inverse: d1[n] = d2[n] - gamma * (s1[n] + s1[n+1])
    s1_ext = np.pad(s1, (0, 1), mode='edge')
    d1 = d2 - GAMMA * (s1_ext[:-1] + s1_ext[1:])
    
    # Step 2 inverse: s[n] = s1[n] - beta * (d1[n-1] + d1[n])
    d1_ext = np.pad(d1, (1, 0), mode='edge')
    s = s1 - BETA * (d1_ext[:-1] + d1_ext[1:])
    
    # Step 1 inverse: d[n] = d1[n] - alpha * (s[n] + s[n+1])
    s_ext = np.pad(s, (0, 1), mode='edge')
    d = d1 - ALPHA * (s_ext[:-1] + s_ext[1:])
    
    # Interleave s and d
    x = np.zeros(N, dtype=np.float64)
    x[0::2] = s
    x[1::2] = d
    return x


def forward_2d_dwt(img, method='paper_fixed', fractional_scale=64.0):
    """
    2-D DWT: Column filter followed by Row filter (Section III-A)
    """
    H, W = img.shape
    assert H % 2 == 0 and W % 2 == 0
    
    # Column filter first
    col_L = np.zeros((H // 2, W), dtype=np.float64)
    col_H = np.zeros((H // 2, W), dtype=np.float64)
    
    for c in range(W):
        col_data = img[:, c]
        if method == 'paper_fixed':
            l_out, h_out = forward_1d_dwt_paper_fixed(col_data, fractional_scale)
        else:
            l_out, h_out = forward_1d_dwt_float_ref(col_data)
        col_L[:, c] = l_out
        col_H[:, c] = h_out
        
    # Row filter next on col_L and col_H
    LL = np.zeros((H // 2, W // 2), dtype=np.float64)
    LH = np.zeros((H // 2, W // 2), dtype=np.float64)
    HL = np.zeros((H // 2, W // 2), dtype=np.float64)
    HH = np.zeros((H // 2, W // 2), dtype=np.float64)
    
    for r in range(H // 2):
        if method == 'paper_fixed':
            ll_out, lh_out = forward_1d_dwt_paper_fixed(col_L[r, :], fractional_scale)
            hl_out, hh_out = forward_1d_dwt_paper_fixed(col_H[r, :], fractional_scale)
        else:
            ll_out, lh_out = forward_1d_dwt_float_ref(col_L[r, :])
            hl_out, hh_out = forward_1d_dwt_float_ref(col_H[r, :])
        LL[r, :] = ll_out
        LH[r, :] = lh_out
        HL[r, :] = hl_out
        HH[r, :] = hh_out
        
    return LL, LH, HL, HH


def inverse_2d_dwt(LL, LH, HL, HH):
    """
    2-D IDWT: Inverse row filter followed by inverse column filter
    """
    H_half, W_half = LL.shape
    H = H_half * 2
    W = W_half * 2
    
    col_L = np.zeros((H_half, W), dtype=np.float64)
    col_H = np.zeros((H_half, W), dtype=np.float64)
    
    for r in range(H_half):
        col_L[r, :] = inverse_1d_dwt_float_ref(LL[r, :], LH[r, :])
        col_H[r, :] = inverse_1d_dwt_float_ref(HL[r, :], HH[r, :])
        
    reconstructed = np.zeros((H, W), dtype=np.float64)
    for c in range(W):
        reconstructed[:, c] = inverse_1d_dwt_float_ref(col_L[:, c], col_H[:, c])
        
    return reconstructed


def calculate_psnr(orig, recon):
    mse = np.mean((orig.astype(np.float64) - recon.astype(np.float64)) ** 2)
    if mse == 0:
        return float('inf'), 0.0
    max_val = 255.0
    psnr = 10.0 * np.log10((max_val ** 2) / mse)
    return psnr, mse


def forward_3level_2d_dwt(img, method='paper_fixed', fractional_scale=64.0):
    LL1, LH1, HL1, HH1 = forward_2d_dwt(img, method=method, fractional_scale=fractional_scale)
    LL2, LH2, HL2, HH2 = forward_2d_dwt(LL1, method=method, fractional_scale=fractional_scale)
    LL3, LH3, HL3, HH3 = forward_2d_dwt(LL2, method=method, fractional_scale=fractional_scale)
    
    return {
        'LL3': LL3, 'LH3': LH3, 'HL3': HL3, 'HH3': HH3,
        'LH2': LH2, 'HL2': HL2, 'HH2': HH2,
        'LH1': LH1, 'HL1': HL1, 'HH1': HH1
    }


def inverse_3level_2d_dwt(coeffs):
    rec_LL2 = inverse_2d_dwt(coeffs['LL3'], coeffs['LH3'], coeffs['HL3'], coeffs['HH3'])
    rec_LL1 = inverse_2d_dwt(rec_LL2, coeffs['LH2'], coeffs['HL2'], coeffs['HH2'])
    rec_img = inverse_2d_dwt(rec_LL1, coeffs['LH1'], coeffs['HL1'], coeffs['HH1'])
    return rec_img

