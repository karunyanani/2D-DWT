"""
================================================================================
generate_test_vectors.py
Generates 512x512 test image and exports hexadecimal test vectors for RTL simulation.
================================================================================
"""

import numpy as np
import os
import sys
sys.path.append(os.path.dirname(__file__))
from gold_cdf97_model import forward_2d_dwt, forward_3level_2d_dwt

def main():
    os.makedirs('test_data', exist_ok=True)
    N = 512
    print(f"Generating {N}x{N} test image vectors...")

    # Create synthetic test pattern with multiple frequency components
    x = np.linspace(0, 1, N)
    y = np.linspace(0, 1, N)
    xx, yy = np.meshgrid(x, y)
    img = np.clip(128.0 + 64.0*np.sin(8*np.pi*xx)*np.cos(6*np.pi*yy) + 
                          30.0*np.sin(16*np.pi*(xx+yy)), 0, 255).astype(np.uint8)

    # 1. Export pixel input stream as 16-bit signed hex
    hex_path = os.path.join('test_data', 'image_input_512x512.hex')
    with open(hex_path, 'w') as f:
        for r in range(N):
            for c in range(N):
                val = int(img[r, c])
                f.write(f"{val:04X}\n")
    print(f"  Exported input image pixels -> {hex_path} ({N*N} pixels)")

    # 2. Run golden model to get expected Level 1 subbands
    LL1, LH1, HL1, HH1 = forward_2d_dwt(img, method='paper_fixed', fractional_scale=128.0)
    
    # Export expected Level 1 LL
    ll_hex_path = os.path.join('test_data', 'expected_LL1.hex')
    with open(ll_hex_path, 'w') as f:
        for r in range(N // 2):
            for c in range(N // 2):
                val = int(round(LL1[r, c])) & 0xFFFF
                f.write(f"{val:04X}\n")
    print(f"  Exported expected LL1 subband -> {ll_hex_path}")

    # 3. Run golden model for 3-Level decomposition
    coeffs3 = forward_3level_2d_dwt(img, method='paper_fixed', fractional_scale=128.0)
    ll3_hex_path = os.path.join('test_data', 'expected_LL3.hex')
    with open(ll3_hex_path, 'w') as f:
        for r in range(N // 8):
            for c in range(N // 8):
                val = int(round(coeffs3['LL3'][r, c])) & 0xFFFF
                f.write(f"{val:04X}\n")
    print(f"  Exported expected LL3 subband -> {ll3_hex_path}")
    print("Test vectors generated successfully!")

if __name__ == '__main__':
    main()

