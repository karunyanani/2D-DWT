function rec_img = idwt2_cdf97_ref(LL, LH, HL, HH)
% =========================================================================
% IDWT2_CDF97_REF - Standard Floating-Point CDF 9/7 2-D IDWT Reference Model
% Reconstructs original image from LL, LH, HL, HH subbands.
% =========================================================================

    [H_half, W_half] = size(LL);
    H = H_half * 2;
    W = W_half * 2;
    
    alpha = -1.586134342;
    beta  = -0.052980118;
    gamma =  0.882911075;
    delta =  0.443506852;
    K     =  1.230174105;
    
    % Step 1: Inverse row filtering
    col_L = zeros(H_half, W);
    col_H = zeros(H_half, W);
    
    for r = 1:H_half
        col_L(r, :) = idwt1d_lifting(LL(r, :)', LH(r, :)', alpha, beta, gamma, delta, K)';
        col_H(r, :) = idwt1d_lifting(HL(r, :)', HH(r, :)', alpha, beta, gamma, delta, K)';
    end
    
    % Step 2: Inverse column filtering
    rec_img = zeros(H, W);
    for c = 1:W
        rec_img(:, c) = idwt1d_lifting(col_L(:, c), col_H(:, c), alpha, beta, gamma, delta, K);
    end
end

function x = idwt1d_lifting(L, H, alpha, beta, gamma, delta, K)
    half_N = length(L);
    N = 2 * half_N;
    
    % Undo normalization
    s2 = L * K;
    d2 = H / K;
    
    % Inverse Update 2: s1[n] = s2[n] - delta * (d2[n-1] + d2[n])
    d2_ext = [d2(1); d2];
    s1 = s2 - delta * (d2_ext(1:end-1) + d2_ext(2:end));
    
    % Inverse Predict 2: d1[n] = d2[n] - gamma * (s1[n] + s1[n+1])
    s1_ext = [s1; s1(end)];
    d1 = d2 - gamma * (s1_ext(1:end-1) + s1_ext(2:end));
    
    % Inverse Update 1: s[n] = s1[n] - beta * (d1[n-1] + d1[n])
    d1_ext = [d1(1); d1];
    s = s1 - beta * (d1_ext(1:end-1) + d1_ext(2:end));
    
    % Inverse Predict 1: d[n] = d1[n] - alpha * (s[n] + s[n+1])
    s_ext = [s; s(end)];
    d = d1 - alpha * (s_ext(1:end-1) + s_ext(2:end));
    
    % Re-interleave
    x = zeros(N, 1);
    x(1:2:end) = s;
    x(2:2:end) = d;
end

