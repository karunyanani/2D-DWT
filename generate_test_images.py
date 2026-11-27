"""
Generate realistic grayscale benchmark images for MATLAB DWT simulation.
Images simulate: portrait, landscape, cityscape, forest, indoor scene, crowd.
Uses only numpy + PIL (no special datasets needed).
"""
import numpy as np
from PIL import Image
import os

OUT_DIR = r'c:\Users\KARUNYA\OneDrive\Desktop\final year prj\matlab\images'
os.makedirs(OUT_DIR, exist_ok=True)

RNG = np.random.default_rng(42)
N   = 512  # 512×512

def save_gray(arr, name):
    arr = np.clip(arr, 0, 255).astype(np.uint8)
    img = Image.fromarray(arr)
    path = os.path.join(OUT_DIR, name)
    img.save(path)
    sz = os.path.getsize(path)
    print(f'  Saved: {name}  range=[{int(arr.min())},{int(arr.max())}]  {sz:,} bytes')

def gaussian_blob(H, W, cy, cx, sigma_y, sigma_x, amp):
    yy, xx = np.mgrid[0:H, 0:W]
    return amp * np.exp(-((yy-cy)**2/(2*sigma_y**2) + (xx-cx)**2/(2*sigma_x**2)))

def safe_assign(img, r0, r1, c0, c1, val):
    """Assign only to valid slice (clamp to image bounds)."""
    r0, r1 = max(0, r0), min(img.shape[0], r1)
    c0, c1 = max(0, c0), min(img.shape[1], c1)
    if r0 < r1 and c0 < c1:
        if isinstance(val, np.ndarray):
            img[r0:r1, c0:c1] = val[:r1-r0, :c1-c0]
        else:
            img[r0:r1, c0:c1] = val

# ─────────────────────────────────────────────────────────────────────────────
# 1. PORTRAIT  – oval face, eyes, nose, lips, hair texture
# ─────────────────────────────────────────────────────────────────────────────
print("Generating portrait…")
img = np.full((N, N), 30.0)
yy, xx = np.mgrid[0:N, 0:N]

# Hair
hair_mask = ((yy - 180)**2 / 190**2 + (xx - 256)**2 / 160**2) < 1
img[hair_mask] = 40 + RNG.normal(0, 6, img.shape)[hair_mask]

# Face skin ellipse
face_mask = ((yy - 300)**2 / 170**2 + (xx - 256)**2 / 130**2) < 1
face_tone  = 180 + gaussian_blob(N, N, 300, 256, 160, 120, 20)
img[face_mask] = face_tone[face_mask] + RNG.normal(0, 4, img.shape)[face_mask]

# Neck
neck_mask = ((yy - 460)**2 / 60**2 + (xx - 256)**2 / 50**2) < 1
img[neck_mask] = 165

# Eyes
for ex in [200, 312]:
    img += gaussian_blob(N, N, 250, ex, 12, 18, 220)
    img += gaussian_blob(N, N, 250, ex, 7,  7, -160)
    img += gaussian_blob(N, N, 250, ex, 3,  3,  -60)
    img += gaussian_blob(N, N, 228, ex, 5,  22,  -80)  # eyebrow

# Nose
img += gaussian_blob(N, N, 310, 256, 20, 8,   40)
img += gaussian_blob(N, N, 335, 240, 8,  8,  -40)
img += gaussian_blob(N, N, 335, 272, 8,  8,  -40)

# Lips
img += gaussian_blob(N, N, 365, 256, 10, 30, -50)
img += gaussian_blob(N, N, 358, 245, 7,  12,  30)
img += gaussian_blob(N, N, 358, 267, 7,  12,  30)

# Shoulder
img[430:, 100:420] = np.maximum(img[430:, 100:420], 70)

# Lighting
light = 1.0 + 0.08*np.exp(-((yy)**2 + xx**2) / (2*(N*0.6)**2))
img  *= light

save_gray(img, 'portrait.png')

# ─────────────────────────────────────────────────────────────────────────────
# 2. LANDSCAPE  – sky gradient, mountains, water reflection
# ─────────────────────────────────────────────────────────────────────────────
print("Generating landscape…")
img = np.zeros((N, N))
H2 = N // 2

# Sky
img[:H2, :] = np.linspace(220, 160, H2)[:, None]

# Clouds
for cy, cx, sy, sx in [(60,120,25,70),(80,340,20,90),(50,480,18,55),(90,220,15,60)]:
    img += gaussian_blob(N, N, cy, cx, sy, sx, 55)

# Mountains
ridge_base = int(N * 0.42)
for freq_mult, amp, row_offset in [(1.0, 90, 0), (1.3, 75, 15), (1.7, 60, 30)]:
    for c in range(N):
        h = int(amp * (0.5 + 0.5*np.sin(freq_mult*0.015*c*2*np.pi)
                           + 0.3*np.sin(freq_mult*0.035*c*2*np.pi)
                           + 0.15*np.sin(freq_mult*0.078*c*2*np.pi)))
        h = max(0, min(h, ridge_base + row_offset))
        if h > 0:
            shade = 70 + 60*(1 - h/90)
            r0 = ridge_base + row_offset - h
            img[r0:ridge_base+row_offset, c] = np.linspace(shade+30, shade, h)

# Ground
gs = int(N * 0.52)
img[gs:, :] = np.linspace(90, 110, N - gs)[:, None] + RNG.normal(0, 5, (N - gs, N))

# Water reflection
ws, we = int(N*0.60), int(N*0.72)
n_water = we - ws
n_src   = min(n_water, N - gs)
reflect = np.flipud(img[gs:gs+n_src, :])[:n_water, :]
img[ws:we, :] = 0.65 * reflect + RNG.normal(0, 8, (n_water, N))
for r in range(ws, we):
    img[r, :] += 12 * np.sin(np.linspace(0, 6*np.pi, N) + r*0.3)

save_gray(img, 'landscape.png')

# ─────────────────────────────────────────────────────────────────────────────
# 3. CITYSCAPE  – buildings, windows, street, lamps
# ─────────────────────────────────────────────────────────────────────────────
print("Generating cityscape…")
img = np.zeros((N, N))

# Sky
sky_rows = int(N*0.5)
img[:sky_rows, :] = np.linspace(190, 160, sky_rows)[:, None]

# Buildings
buildings = [(40,100,0.25,0.75,95),(130,60,0.30,0.65,110),(200,90,0.15,0.80,85),
             (300,70,0.20,0.72,100),(380,110,0.10,0.85,90),(60,80,0.35,0.68,105)]
for x0, bw, rf, gf, shade in buildings:
    r0, r1, c0, c1 = int(N*rf), int(N*gf), x0, x0+bw
    safe_assign(img, r0, r1, c0, c1, shade + RNG.normal(0, 3, (r1-r0, c1-c0)))
    for wr in range(r0+10, r1-10, 20):
        for wc in range(c0+8, c1-8, 15):
            bright = int(RNG.choice([200, 180, 60, 240]))
            safe_assign(img, wr, wr+10, wc, wc+8, bright)

# Street
ss = int(N*0.78)
safe_assign(img, ss, N, 0, N, 50 + RNG.normal(0, 4, (N-ss, N)))
for c in range(0, N, 60):
    safe_assign(img, ss+10, ss+30, c, c+30, 180)

# Lamp glows
for lx in [80, 180, 300, 420]:
    safe_assign(img, int(N*0.55), int(N*0.78), lx, lx+4, 60)
    img += gaussian_blob(N, N, int(N*0.55), lx, 15, 25, 120)

save_gray(img, 'cityscape.png')

# ─────────────────────────────────────────────────────────────────────────────
# 4. FOREST SCENE
# ─────────────────────────────────────────────────────────────────────────────
print("Generating forest scene…")
img = np.full((N, N), 110.0)
img[:80, :] = np.linspace(195, 150, 80)[:, None]

for tx in [60, 130, 210, 290, 370, 450, 490, 160, 340]:
    tw = int(RNG.integers(10, 22))
    th = int(RNG.integers(200, 380))
    safe_assign(img, N-th, N, tx, tx+tw, 55 + RNG.normal(0, 5, (th, tw)))

for _ in range(35):
    cy, cx = int(RNG.integers(60, 280)), int(RNG.integers(30, N-30))
    sy, sx = int(RNG.integers(25, 60)),  int(RNG.integers(35, 80))
    amp    = int(RNG.integers(60, 120))
    img   += gaussian_blob(N, N, cy, cx, sy, sx, -amp)

gy = int(N*0.70)
safe_assign(img, gy, N, 0, N, 85 + RNG.normal(0, 10, (N-gy, N)))

pw = 60
safe_assign(img, gy, N, 256-pw//2, 256+pw//2, 130 + RNG.normal(0, 6, (N-gy, pw)))

for _ in range(20):
    ly, lx = int(RNG.integers(gy, N)), int(RNG.integers(50, N-50))
    img   += gaussian_blob(N, N, ly, lx, 12, 20, 40)

save_gray(img, 'forest.png')

# ─────────────────────────────────────────────────────────────────────────────
# 5. INDOOR ROOM SCENE
# ─────────────────────────────────────────────────────────────────────────────
print("Generating indoor scene…")
img = np.full((N, N), 160.0)

safe_assign(img, 0,         int(N*0.15), 0, N, 210)                              # ceiling
safe_assign(img, int(N*0.75), N,         0, N, 90 + RNG.normal(0, 4, (N-int(N*0.75), N)))  # floor
wall_h = int(N*0.75) - int(N*0.15)
safe_assign(img, int(N*0.15), int(N*0.75), 0, N, 155 + RNG.normal(0, 3, (wall_h, N)))

# Window
wt, wb = int(N*0.20), int(N*0.60)
wl, wr = int(N*0.35), int(N*0.65)
safe_assign(img, wt, wb, wl, wr, 240)
safe_assign(img, wt, wb, wl, wl+5, 80)
safe_assign(img, wt, wb, wr-5, wr, 80)
safe_assign(img, wt, wt+5, wl, wr, 80)
safe_assign(img, wb-5, wb, wl, wr, 80)
safe_assign(img, wt, wb, N//2-2, N//2+2, 80)

# Window light cast
for r in range(int(N*0.75), N):
    t  = (r - int(N*0.75)) / max(1, N*0.25)
    l  = int(wl + t*30); ri = int(wr - t*30)
    if ri > l:
        img[r, l:ri] += max(0, 60*(1-t))

# Table
safe_assign(img, int(N*0.58), int(N*0.65), int(N*0.15), int(N*0.85), 70)
for lx in [int(N*0.17), int(N*0.82)]:
    safe_assign(img, int(N*0.65), int(N*0.76), lx, lx+8, 55)

# Chair
safe_assign(img, int(N*0.42), int(N*0.58), int(N*0.70), int(N*0.76), 65)
safe_assign(img, int(N*0.42), int(N*0.44), int(N*0.68), int(N*0.78), 65)

# Wall art — use exact integer sizes to avoid shape mismatch
art_rows = int(N*0.48) - int(N*0.24)
art_cols = int(N*0.26) - int(N*0.10)
safe_assign(img, int(N*0.22), int(N*0.50), int(N*0.08), int(N*0.28), 50)
safe_assign(img, int(N*0.24), int(N*0.24)+art_rows, int(N*0.10), int(N*0.10)+art_cols,
            130 + RNG.normal(0, 15, (art_rows, art_cols)))

# Global lighting
gx = np.linspace(0, 1, N); gy_arr = np.linspace(0, 1, N)
GX, GY = np.meshgrid(gx, gy_arr)
img += 20 * np.exp(-((GY-0.5)**2 + (GX-0.5)**2) / (2*0.3**2))

save_gray(img, 'indoor.png')

# ─────────────────────────────────────────────────────────────────────────────
# 6. CROWD SCENE  – multiple person silhouettes
# ─────────────────────────────────────────────────────────────────────────────
print("Generating crowd scene…")
img = np.full((N, N), 200.0)
img[:int(N*0.4), :] = np.linspace(220, 180, int(N*0.4))[:, None]
safe_assign(img, int(N*0.7), N, 0, N, 140 + RNG.normal(0, 5, (N-int(N*0.7), N)))

people = [(350,80,180,55),(370,150,170,60),(360,240,185,58),(340,310,175,52),
          (355,390,182,57),(365,465,168,55),(280,110,220,40),(285,185,215,42),
          (275,270,225,38),(290,355,218,41),(278,430,222,40)]
for base_y, cx, top_y, bw in people:
    h_body = base_y - (top_y + 40)
    if h_body > 0:
        safe_assign(img, top_y+40, base_y, cx-bw//2, cx+bw//2,
                    50 + RNG.normal(0, 6, (h_body, bw)))
    img += gaussian_blob(N, N, top_y+20, cx, 20, 18, -155)
    safe_assign(img, top_y+50, base_y-40, cx-bw//2-8, cx-bw//2+2, 60)
    safe_assign(img, top_y+50, base_y-40, cx+bw//2-2, cx+bw//2+8, 60)

img += RNG.normal(0, 6, (N, N))
save_gray(img, 'crowd.png')

print(f'\n✅ All 6 images saved to: {OUT_DIR}')
print('\nImage list:')
for f in sorted(os.listdir(OUT_DIR)):
    if f.endswith('.png'):
        size = os.path.getsize(os.path.join(OUT_DIR, f))
        print(f'  {f:<20}  {size:>10,} bytes')
