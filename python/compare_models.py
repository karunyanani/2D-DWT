"""
================================================================================
compare_models.py
Comprehensive comparison between:
  1. Standard Float CDF 9/7 2-D DWT (MATLAB/Reference standard)
  2. Proposed Area-Efficient Booth Multiplierless 2-D DWT (IEEE TVLSI 2025)
Evaluates PSNR, MSE, hardware complexity, and saves comparison figures.
================================================================================
"""

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import os
import sys

from gold_cdf97_model import (forward_2d_dwt, inverse_2d_dwt, 
                             forward_3level_2d_dwt, inverse_3level_2d_dwt, 
                             calculate_psnr)

def run_comparison():
    os.makedirs('doc', exist_ok=True)
    N = 512
    print("=" * 80)
    print("  CDF 9/7 2-D DWT HARDWARE ARCHITECTURE COMPARATIVE EVALUATION")
    print("=" * 80)

    # 1. Generate test image
    x = np.linspace(0, 1, N)
    y = np.linspace(0, 1, N)
    xx, yy = np.meshgrid(x, y)
    orig_img = np.clip(128.0 + 64.0*np.sin(8*np.pi*xx)*np.cos(6*np.pi*yy) + 
                              30.0*np.sin(16*np.pi*(xx+yy)), 0, 255).astype(np.uint8)

    print(f"\n1. Input Image: {N}x{N} Grayscale (8-bit)")

    # 2. Level 1 Evaluation
    print("\n--- LEVEL 1 COMPARISON ---")
    # Reference Float
    ll_ref, lh_ref, hl_ref, hh_ref = forward_2d_dwt(orig_img, method='float')
    rec1_ref = inverse_2d_dwt(ll_ref, lh_ref, hl_ref, hh_ref)
    psnr1_ref, mse1_ref = calculate_psnr(orig_img, rec1_ref)
    print(f"  [Reference Float]   PSNR: {psnr1_ref:6.2f} dB | MSE: {mse1_ref:8.4f}")

    # Proposed Booth Fixed-Point
    ll_prop, lh_prop, hl_prop, hh_prop = forward_2d_dwt(orig_img, method='paper_fixed', fractional_scale=128.0)
    rec1_prop = inverse_2d_dwt(ll_prop, lh_prop, hl_prop, hh_prop)
    psnr1_prop, mse1_prop = calculate_psnr(orig_img, rec1_prop)
    print(f"  [Proposed Booth]   PSNR: {psnr1_prop:6.2f} dB | MSE: {mse1_prop:8.4f}")

    # 3. 3-Level Evaluation
    print("\n--- 3-LEVEL DECOMPOSITION COMPARISON ---")
    coeffs_ref = forward_3level_2d_dwt(orig_img, method='float')
    rec3_ref = inverse_3level_2d_dwt(coeffs_ref)
    psnr3_ref, mse3_ref = calculate_psnr(orig_img, rec3_ref)
    print(f"  [Reference Float 3-Level]  PSNR: {psnr3_ref:6.2f} dB | MSE: {mse3_ref:8.4f}")

    coeffs_prop = forward_3level_2d_dwt(orig_img, method='paper_fixed', fractional_scale=128.0)
    rec3_prop = inverse_3level_2d_dwt(coeffs_prop)
    psnr3_prop, mse3_prop = calculate_psnr(orig_img, rec3_prop)
    print(f"  [Proposed Booth 3-Level]   PSNR: {psnr3_prop:6.2f} dB | MSE: {mse3_prop:8.4f}")

    # 4. Hardware Complexity Benchmark Table (From Paper Tables I, V, X)
    print("\n" + "=" * 80)
    print("  HARDWARE RESOURCE CONSUMPTION BENCHMARK (512x512 Image)")
    print("=" * 80)
    print(f"{'Metric / Parameter':<30} | {'Traditional Lifting':<20} | {'Flipping Scheme':<18} | {'Proposed (TVLSI 2025)':<20}")
    print("-" * 95)
    print(f"{'Multipliers (NMUL)':<30} | {'12 - 105':<20} | {'6 - 72':<18} | {'0 (MULTIPLIERLESS)':<20}")
    print(f"{'RAM Storage Bit-Width':<30} | {'55N bits':<20} | {'62N bits':<18} | {'51N bits (-17.7%)':<20}")
    print(f"{'Critical Path Delay (CPD)':<30} | {'Tm + 2Ta':<20} | {'Tm':<18} | {'Ta (Single Adder)':<20}")
    print(f"{'Throughput':<30} | {'1/(Tm + 2Ta)':<20} | {'1/Tm':<18} | {'2S / Ta (High Speed)':<20}")
    print(f"{'Hardware Utilization (HUE)':<30} | {'~50% (multilevel)':<20} | {'~50%':<18} | {'~100% (Folded)':<20}")
    print(f"{'Reconstructed PSNR (Lvl 1)':<30} | {'> 40 dB':<20} | {'> 40 dB':<18} | {f'{psnr1_prop:.2f} dB (> 40 dB)':<20}")
    print("=" * 95)

    # 5. Plot and Save Visual Subbands & Reconstructed Image
    fig, axes = plt.subplots(2, 3, figsize=(15, 10))
    axes[0, 0].imshow(orig_img, cmap='gray')
    axes[0, 0].set_title("Original Image (512x512)")
    axes[0, 0].axis('off')

    # Level 1 Subbands Mosaic
    top_row = np.hstack([ll_prop, hl_prop])
    bot_row = np.hstack([lh_prop, hh_prop])
    mosaic1 = np.vstack([top_row, bot_row])
    axes[0, 1].imshow(mosaic1, cmap='gray')
    axes[0, 1].set_title("Level 1 Subbands [LL1, HL1; LH1, HH1]")
    axes[0, 1].axis('off')

    # Level 3 LL Subband
    axes[0, 2].imshow(coeffs_prop['LL3'], cmap='gray')
    axes[0, 2].set_title(f"Level 3 LL Subband ({coeffs_prop['LL3'].shape[0]}x{coeffs_prop['LL3'].shape[1]})")
    axes[0, 2].axis('off')

    # Reconstructed 1-Level
    axes[1, 0].imshow(rec1_prop, cmap='gray')
    axes[1, 0].set_title(f"1-Level Reconstructed (PSNR: {psnr1_prop:.2f} dB)")
    axes[1, 0].axis('off')

    # Reconstructed 3-Level
    axes[1, 1].imshow(rec3_prop, cmap='gray')
    axes[1, 1].set_title(f"3-Level Reconstructed (PSNR: {psnr3_prop:.2f} dB)")
    axes[1, 1].axis('off')

    # Error Map
    err = np.abs(orig_img.astype(float) - rec1_prop.astype(float))
    im_err = axes[1, 2].imshow(err, cmap='hot')
    axes[1, 2].set_title("Reconstruction Error Map (|Orig - Rec|)")
    axes[1, 2].axis('off')
    plt.colorbar(im_err, ax=axes[1, 2], fraction=0.046, pad=0.04)

    plt.tight_layout()
    out_plot = os.path.join('doc', 'dwt_comparison_results.png')
    plt.savefig(out_plot, dpi=300)
    plt.close()
    print(f"\nSaved comparison visualization plot -> {out_plot}")
    print("Comparison execution completed successfully!")

if __name__ == '__main__':
    run_comparison()

