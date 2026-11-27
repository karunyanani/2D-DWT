"""
================================================================================
plot_benchmark_gallery.py
Generates a comprehensive gallery of the 5 benchmark images, their 2D DWT subbands,
and the reconstructed outputs with PSNR labels.
Saves to doc/benchmark_gallery.png
================================================================================
"""

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import os
import cv2

from gold_cdf97_model import forward_2d_dwt, inverse_2d_dwt, calculate_psnr

def generate_gallery():
    img_dir = os.path.join('test_data', 'images')
    image_files = [
        ('synthetic_lena.png', 'Synthetic Lena'),
        ('barbara_textures.png', 'Barbara Textures'),
        ('peppers_curved.png', 'Peppers Curved'),
        ('cameraman_edges.png', 'Cameraman Edges'),
        ('aircraft_cargo_hold.png', 'Aircraft Cargo Hold')
    ]

    fig, axes = plt.subplots(len(image_files), 3, figsize=(14, 18))
    plt.subplots_adjust(hspace=0.3, wspace=0.1)

    for i, (fname, title) in enumerate(image_files):
        img_path = os.path.join(img_dir, fname)
        img = cv2.imread(img_path, cv2.IMREAD_GRAYSCALE)

        # 2-D DWT
        ll, lh, hl, hh = forward_2d_dwt(img, method='paper_fixed', fractional_scale=128.0)
        rec = inverse_2d_dwt(ll, lh, hl, hh)
        psnr, mse = calculate_psnr(img, rec)

        # 1. Original
        axes[i, 0].imshow(img, cmap='gray')
        axes[i, 0].set_title(f"Original: {title} (512x512)", fontsize=11, fontweight='bold')
        axes[i, 0].axis('off')

        # 2. Level 1 Subbands mosaic
        top = np.hstack([ll, hl])
        bot = np.hstack([lh, hh])
        subband_mosaic = np.vstack([top, bot])
        axes[i, 1].imshow(subband_mosaic, cmap='gray')
        axes[i, 1].set_title("1-Level DWT [LL, HL; LH, HH]", fontsize=11)
        axes[i, 1].axis('off')

        # 3. Reconstructed
        axes[i, 2].imshow(rec, cmap='gray')
        axes[i, 2].set_title(f"IDWT Recon (PSNR: {psnr:.2f} dB)", fontsize=11, color='darkgreen' if psnr>=40 else 'black', fontweight='bold')
        axes[i, 2].axis('off')

    out_path = os.path.join('doc', 'benchmark_gallery.png')
    plt.savefig(out_path, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"Benchmark gallery saved -> {out_path}")

if __name__ == '__main__':
    generate_gallery()

