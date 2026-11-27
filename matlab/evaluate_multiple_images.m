% Clean up workspace and previous figures safely without triggering toolstrip warnings
warning('off', 'all');
try
    delete(findall(0, 'Type', 'figure'));
catch
end
clear; clc;
warning('on', 'all');
rehash;

fprintf('  CDF 9/7 2-D DWT MULTI-IMAGE BENCHMARKING SUITE (IEEE TVLSI 2025 ARCHITECTURE)\n');

N = 512; % Image resolution (512x512)
[X, Y] = meshgrid(linspace(0, 1, N), linspace(0, 1, N));

% 1. Build Image Benchmark Dataset
images_struct = struct();

% Image 1: High-Frequency Synthetic Texture (Multi-harmonic sine/cosine)
img1 = uint8(255 * (0.5 + 0.25*sin(12*pi*X).*cos(8*pi*Y) + ...
                    0.15*cos(24*pi*(X+Y)) + 0.1*sin(40*pi*X)));
images_struct(1).name = 'Synthetic Texture';
images_struct(1).data = img1;

% Image 2: Geometric & Sharp Edge Pattern (Concentric rings & diagonal zones)
R = sqrt((X - 0.5).^2 + (Y - 0.5).^2);
img2 = uint8(255 * (0.5 + 0.4*sin(40*pi*R) .* (R < 0.45) + 0.1*(X > Y)));
images_struct(2).name = 'Geometric Edges';
images_struct(2).data = img2;

% Image 3: Smooth Natural Gradient (Low-frequency energy concentration)
img3 = uint8(255 * (0.5 + 0.35*exp(-((X-0.5).^2 + (Y-0.5).^2)/0.1) + ...
                    0.15*sin(4*pi*X)));
images_struct(3).name = 'Smooth Gradient';
images_struct(3).data = img3;

% Image 4: High-Density Frequency Grid / Checkerboard
freq_grid = (mod(floor(X*64), 2) == mod(floor(Y*64), 2));
img4 = uint8(255 * (0.2 + 0.6 * double(freq_grid) + 0.2*sin(8*pi*X)));
images_struct(4).name = 'Frequency Grid';
images_struct(4).data = img4;

% Check for any user images placed in an 'images/' subfolder
img_dir = fullfile(fileparts(mfilename('fullpath')), 'images');
user_img_count = 0;
if exist(img_dir, 'dir')
    file_list = dir(fullfile(img_dir, '*.*'));
    for k = 1:length(file_list)
        [~, fname, ext] = fileparts(file_list(k).name);
        if ismember(lower(ext), {'.png', '.jpg', '.jpeg', '.bmp', '.tif', '.tiff'})
            filepath = fullfile(img_dir, file_list(k).name);
            try
                raw = imread(filepath);
                % Convert to grayscale if RGB (zero-toolbox implementation)
                if size(raw, 3) >= 3
                    raw = uint8(0.2989*double(raw(:,:,1)) + 0.5870*double(raw(:,:,2)) + 0.1140*double(raw(:,:,3)));
                elseif size(raw, 3) == 2
                    raw = raw(:,:,1);
                end
                % Resize to NxN if different size (zero-toolbox nearest neighbor)
                [h_in, w_in] = size(raw);
                if h_in ~= N || w_in ~= N
                    r_idx = round(linspace(1, h_in, N));
                    c_idx = round(linspace(1, w_in, N));
                    raw = raw(r_idx, c_idx);
                end
                idx = length(images_struct) + 1;
                images_struct(idx).name = [fname, ext];
                images_struct(idx).data = uint8(raw);
                user_img_count = user_img_count + 1;
            catch err
                fprintf('  Warning: Could not read %s: %s\n', file_list(k).name, err.message);
            end
        end
    end
end

total_images = length(images_struct);
fprintf('Total Benchmark Images to Evaluate: %d (Built-in: 4, User-provided: %d)\n\n', ...
        total_images, user_img_count);

% 2. Process Each Image & Evaluate PSNR/MSE
results = struct();

fprintf('%-22s | %-15s | %-15s | %-15s | %-12s\n', ...
        'Image Name', 'Level 1 PSNR', 'Level 2 PSNR', 'Level 3 PSNR', 'Benchmark');
fprintf('%s\n', repmat('-', 1, 88));

for i = 1:total_images
    orig = images_struct(i).data;
    
    % Level 1 DWT & IDWT
    [LL1, LH1, HL1, HH1] = dwt2_paper_fixed(orig, 128.0);
    rec1 = idwt2_cdf97_ref(LL1, LH1, HL1, HH1);
    mse1 = mean((double(orig(:)) - rec1(:)).^2);
    psnr1 = 10 * log10(255^2 / mse1);
    
    % Level 2 DWT
    [LL2, LH2, HL2, HH2] = dwt2_paper_fixed(LL1, 128.0);
    
    % Level 2 Reconstruction (reconstructs LL1 then full image)
    rec_LL1_L2 = idwt2_cdf97_ref(LL2, LH2, HL2, HH2);
    rec2       = idwt2_cdf97_ref(rec_LL1_L2, LH1, HL1, HH1);
    mse2       = mean((double(orig(:)) - rec2(:)).^2);
    psnr2      = 10 * log10(255^2 / mse2);
    
    % Level 3 DWT
    [LL3, LH3, HL3, HH3] = dwt2_paper_fixed(LL2, 128.0);
    
    % 3-Level Full Reconstruction
    rec_LL2 = idwt2_cdf97_ref(LL3, LH3, HL3, HH3);
    rec_LL1 = idwt2_cdf97_ref(rec_LL2, LH2, HL2, HH2);
    rec3    = idwt2_cdf97_ref(rec_LL1, LH1, HL1, HH1);
    mse3    = mean((double(orig(:)) - rec3(:)).^2);
    psnr3   = 10 * log10(255^2 / mse3);
    
    % Store
    results(i).name  = images_struct(i).name;
    results(i).psnr1 = psnr1;
    results(i).mse1  = mse1;
    results(i).psnr2 = psnr2;
    results(i).mse2  = mse2;
    results(i).psnr3 = psnr3;
    results(i).mse3  = mse3;
    results(i).rec1  = rec1;
    results(i).rec3  = rec3;
    results(i).orig  = orig;
    
    status_str = 'PASSED (>40dB)';
    if psnr1 < 40.0
        status_str = 'BELOW (<=40dB)';
    end
    
    fprintf('%-22s | %6.2f dB (%-5.2f) | %6.2f dB (%-5.2f) | %6.2f dB (%-5.2f) | %s\n', ...
            images_struct(i).name, psnr1, mse1, psnr2, mse2, psnr3, mse3, status_str);
end

fprintf('%s\n\n', repmat('=', 1, 88));

% 3. Display Comparative Visual Figures (Pages of up to 4 images each)
num_pages = ceil(total_images / 4);
for page = 1:num_pages
    start_idx = (page - 1) * 4 + 1;
    end_idx = min(page * 4, total_images);
    n_rows = end_idx - start_idx + 1;
    
    fig_title = sprintf('Multi-Image Benchmark Comparison (Page %d of %d)', page, num_pages);
    figure('Name', fig_title, 'NumberTitle', 'off', 'Color', 'w', ...
           'Position', [80 + (page-1)*30, 60, 1100, min(800, n_rows * 220 + 80)]);
    
    for k = 1:n_rows
        idx = start_idx + k - 1;
        
        % Original
        subplot(n_rows, 3, (k-1)*3 + 1);
        imagesc(results(idx).orig);
        colormap(gca, gray(256));
        axis image off;
        title(sprintf('Original: %s', results(idx).name), 'FontSize', 9, 'FontWeight', 'bold');
        
        % Reconstructed Level 1
        subplot(n_rows, 3, (k-1)*3 + 2);
        imagesc(results(idx).rec1);
        colormap(gca, gray(256));
        axis image off;
        title(sprintf('Rec. L1 (PSNR: %.2f dB)', results(idx).psnr1), 'FontSize', 9);
        
        % Error Heatmap
        subplot(n_rows, 3, (k-1)*3 + 3);
        err_map = abs(double(results(idx).orig) - results(idx).rec1);
        imagesc(err_map);
        colormap(gca, jet(256));
        colorbar;
        axis image off;
        title(sprintf('Error Map (MSE: %.3f)', results(idx).mse1), 'FontSize', 9);
    end
    
    % Automatically save high-resolution figure for each page
    out_png = fullfile(fileparts(mfilename('fullpath')), sprintf('multi_image_benchmark_page%d.png', page));
    try
        saveas(gcf, out_png);
        fprintf('Saved figure page %d automatically to: %s\n', page, out_png);
    catch
    end
end

fprintf('>>> All benchmark evaluations complete. Summary table & figure generated! <<<\n');