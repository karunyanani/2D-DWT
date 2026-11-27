% Clean up workspace and previous figures safely without triggering toolstrip warnings
warning('off', 'all');
try
    delete(findall(0, 'Type', 'figure'));
catch
end
clear; clc;
warning('on', 'all');
rehash;

fprintf('  VLSI CDF 9/7 2-D DWT COMPARATIVE PERFORMANCE EVALUATION (IEEE TVLSI 2025)\n');

% 1. Create or load 512x512 test image
N = 512;
[X, Y] = meshgrid(linspace(0, 1, N), linspace(0, 1, N));
% Synthetic benchmark image combining low, mid, and high spatial frequencies
orig_img = uint8(255 * (0.5 + 0.25*sin(12*pi*X).*cos(8*pi*Y) + ...
                        0.15*cos(24*pi*(X+Y)) + 0.1*sin(40*pi*X)));

fprintf('Test Image Size: %dx%d (Grayscale 8-bit)\n\n', N, N);

% 2. LEVEL 1 COMPARISON
fprintf('--- Level 1 Decomposition & Reconstruction ---\n');

% Standard Float
[LL1_ref, LH1_ref, HL1_ref, HH1_ref] = dwt2_cdf97_ref(orig_img);
rec1_ref = idwt2_cdf97_ref(LL1_ref, LH1_ref, HL1_ref, HH1_ref);
mse1_ref = mean((double(orig_img(:)) - rec1_ref(:)).^2);
psnr1_ref = 10 * log10(255^2 / mse1_ref);
fprintf('  Standard Float CDF 9/7 : PSNR = %6.2f dB | MSE = %8.4f\n', psnr1_ref, mse1_ref);

% Proposed Booth Multiplierless Fixed-Point
[LL1_prop, LH1_prop, HL1_prop, HH1_prop] = dwt2_paper_fixed(orig_img, 128.0);
rec1_prop = idwt2_cdf97_ref(LL1_prop, LH1_prop, HL1_prop, HH1_prop);
mse1_prop = mean((double(orig_img(:)) - rec1_prop(:)).^2);
psnr1_prop = 10 * log10(255^2 / mse1_prop);
fprintf('  Proposed Booth Design  : PSNR = %6.2f dB | MSE = %8.4f\n\n', psnr1_prop, mse1_prop);

% 3. MULTILEVEL (3-LEVEL) DECOMPOSITION
fprintf('--- Level 2 & Level 3 Decomposition ---\n');

% Level 2
[LL2_prop, LH2_prop, HL2_prop, HH2_prop] = dwt2_paper_fixed(LL1_prop, 128.0);

% Level 3
[LL3_prop, LH3_prop, HL3_prop, HH3_prop] = dwt2_paper_fixed(LL2_prop, 128.0);

% 3-Level Reconstruction
rec_LL2 = idwt2_cdf97_ref(LL3_prop, LH3_prop, HL3_prop, HH3_prop);
rec_LL1 = idwt2_cdf97_ref(rec_LL2, LH2_prop, HL2_prop, HH2_prop);
rec_img3 = idwt2_cdf97_ref(rec_LL1, LH1_prop, HL1_prop, HH1_prop);

mse3_prop = mean((double(orig_img(:)) - rec_img3(:)).^2);
psnr3_prop = 10 * log10(255^2 / mse3_prop);
fprintf('  Proposed 3-Level DWT/IDWT: PSNR = %6.2f dB | MSE = %8.4f\n', psnr3_prop, mse3_prop);

if psnr1_prop >= 40.0
    fprintf('\n>>> VERIFICATION SUCCESS: PSNR exceeds 40 dB benchmark (Paper Section IV)! <<<\n\n');
end

% 4. Display Subband Visualizations (Zero-Toolbox Compatible: uses base MATLAB imagesc)
fig = figure('Name', 'CDF 9/7 2-D DWT Decomposition (Proposed Booth Architecture)', ...
             'NumberTitle', 'off', 'Color', 'w', 'Position', [100, 100, 900, 800]);

subplot(2,2,1);
imagesc(double(orig_img));
colormap(gca, gray(256));
axis image off;
title('Original Image (512\times512)', 'FontWeight', 'bold');

subplot(2,2,2);
% Construct 1-level 2D subband mosaic
mosaic1 = [norm_to_gray(LL1_prop), norm_to_gray(HL1_prop); ...
           norm_to_gray(LH1_prop), norm_to_gray(HH1_prop)];
imagesc(mosaic1);
colormap(gca, gray(256));
axis image off;
title('1-Level Subbands [LL1, HL1; LH1, HH1]', 'FontWeight', 'bold');

subplot(2,2,3);
imagesc(rec1_prop);
colormap(gca, gray(256));
axis image off;
title(sprintf('Reconstructed Image (PSNR = %.2f dB)', psnr1_prop), 'FontWeight', 'bold');

subplot(2,2,4);
err_img = abs(double(orig_img) - rec1_prop);
imagesc(err_img);
colormap(gca, jet(256));
colorbar;
axis image off;
title(sprintf('Reconstruction Error Map (MSE = %.4f)', mse1_prop), 'FontWeight', 'bold');

% Automatically save high-resolution figure
out_png = fullfile(fileparts(mfilename('fullpath')), 'dwt_reconstruction_results.png');
try
    saveas(fig, out_png);
    fprintf('Figure saved automatically to: %s\n', out_png);
catch
    % Fallback if saveas encounters permission issues
end

fprintf('Comparative evaluation complete.\n');

% Local normalization helper: works on any MATLAB without Image Processing Toolbox
function g = norm_to_gray(A)
    A = double(A);
    mn = min(A(:));
    mx = max(A(:));
    if mx > mn
        g = (A - mn) / (mx - mn);
    else
        g = zeros(size(A));
    end
end


