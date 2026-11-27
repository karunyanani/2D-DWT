function [LL, LH, HL, HH] = dwt2_cdf97_ref(img)
% =========================================================================
% DWT2_CDF97_REF - Standard Floating-Point CDF 9/7 2-D DWT Reference Model
% Computes 1-level 2-D DWT using standard lifting coefficients.
% =========================================================================

    img = double(img);
    [H, W] = size(img);
    
    % Lifting coefficients for CDF 9/7
    alpha = -1.586134342;
    beta  = -0.052980118;
    gamma =  0.882911075;
    delta =  0.443506852;
    K     =  1.230174105;
    
    % Step 1: Column filtering
    col_L = zeros(H/2, W);
    col_H = zeros(H/2, W);
    
    for c = 1:W
        x = img(:, c);
        [l, h] = dwt1d_lifting(x, alpha, beta, gamma, delta, K);
        col_L(:, c) = l;
        col_H(:, c) = h;
    end
    
    % Step 2: Row filtering
    LL = zeros(H/2, W/2);
    LH = zeros(H/2, W/2);
    HL = zeros(H/2, W/2);
    HH = zeros(H/2, W/2);
    
    for r = 1:(H/2)
        [ll, lh] = dwt1d_lifting(col_L(r, :)', alpha, beta, gamma, delta, K);
        [hl, hh] = dwt1d_lifting(col_H(r, :)', alpha, beta, gamma, delta, K);
        LL(r, :) = ll';
        LH(r, :) = lh';
        HL(r, :) = hl';
        HH(r, :) = hh';
    end
end

function [L, H] = dwt1d_lifting(x, alpha, beta, gamma, delta, K)
    N = length(x);
    half_N = N / 2;
    s = x(1:2:end);
    d = x(2:2:end);
    
    % Predict 1: d = d + alpha * (s[n] + s[n+1])
    s_ext = [s; s(end)];
    d1 = d + alpha * (s_ext(1:end-1) + s_ext(2:end));
    
    % Update 1: s = s + beta * (d[n-1] + d[n])
    d1_ext = [d1(1); d1];
    s1 = s + beta * (d1_ext(1:end-1) + d1_ext(2:end));
    
    % Predict 2: d = d + gamma * (s[n] + s[n+1])
    s1_ext = [s1; s1(end)];
    d2 = d1 + gamma * (s1_ext(1:end-1) + s1_ext(2:end));
    
    % Update 2: s = s + delta * (d[n-1] + d[n])
    d2_ext = [d2(1); d2];
    s2 = s1 + delta * (d2_ext(1:end-1) + d2_ext(2:end));
    
    % Normalization
    L = s2 / K;
    H = d2 * K;
end

