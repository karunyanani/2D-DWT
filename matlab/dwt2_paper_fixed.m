function [LL, LH, HL, HH] = dwt2_paper_fixed(img, frac_scale)
% =========================================================================
% DWT2_PAPER_FIXED - MATLAB implementation of the Proposed Booth 2-D DWT
% Based on: "An Area-Efficient VLSI Architecture for High-Throughput
%            Computation of the 2-D DWT", IEEE TVLSI 2025.
% Implements Equations (2a) to (2h) and Table III Booth multipliers.
% =========================================================================

    if nargin < 2
        frac_scale = 128.0;
    end
    
    img = double(img);
    [H, W] = size(img);
    
    % Step 1: Column filtering
    col_L = zeros(H/2, W);
    col_H = zeros(H/2, W);
    
    for c = 1:W
        x = img(:, c);
        [l, h] = dwt1d_paper_fixed(x, frac_scale);
        col_L(:, c) = l;
        col_H(:, c) = h;
    end
    
    % Step 2: Row filtering
    LL = zeros(H/2, W/2);
    LH = zeros(H/2, W/2);
    HL = zeros(H/2, W/2);
    HH = zeros(H/2, W/2);
    
    for r = 1:(H/2)
        [ll, lh] = dwt1d_paper_fixed(col_L(r, :)', frac_scale);
        [hl, hh] = dwt1d_paper_fixed(col_H(r, :)', frac_scale);
        LL(r, :) = ll';
        LH(r, :) = lh';
        HL(r, :) = hl';
        HH(r, :) = hh';
    end
end

function [L, H] = dwt1d_paper_fixed(x, frac_scale)
    N = length(x);
    half_N = N / 2;
    
    % Integer fixed-point representation
    s = round(x(1:2:end) * frac_scale);
    d = round(x(2:2:end) * frac_scale);
    
    y_odd_div_a      = zeros(half_N, 1);
    y_even_div_ab    = zeros(half_N, 1);
    y_even_gd_div_K  = zeros(half_N, 1);
    y_odd_d_div_K    = zeros(half_N, 1);
    y_even_div_K     = zeros(half_N, 1);
    H_d_div_K        = zeros(half_N, 1);
    L_out            = zeros(half_N, 1);
    H_out            = zeros(half_N, 1);
    
    % (2a) (1/alpha)*y(2n+1) = (1/alpha)*x(2n+1) + x(2n) + x(2n+2)
    for n = 1:half_N
        x2n = s(n);
        if n < half_N
            x2n2 = s(n+1);
        else
            x2n2 = s(n); % Symmetric extension
        end
        term_a = booth_mult_matlab(d(n), 'A');
        y_odd_div_a(n) = term_a + x2n + x2n2;
    end
    
    % (2b) (1/alphabeta)*y(2n) = (1/alphabeta)*x(2n) + (1/alpha)*y(2n-1) + (1/alpha)*y(2n+1)
    for n = 1:half_N
        term_b = booth_mult_matlab(s(n), 'B');
        if n == 1
            prev_y_odd = y_odd_div_a(1);
        else
            prev_y_odd = y_odd_div_a(n-1);
        end
        curr_y_odd = y_odd_div_a(n);
        y_even_div_ab(n) = term_b + prev_y_odd + curr_y_odd;
    end
    
    % (2c) (gamma*delta/K)*y(2n) = (1/alphabeta)*y(2n) * (alphabeta*gamma*delta/K) [Submodule D]
    for n = 1:half_N
        y_even_gd_div_K(n) = booth_mult_matlab(y_even_div_ab(n), 'D');
    end
    
    % (2d) (delta/K)*y(2n-1) = (1/alpha)*y(2n-1) * (alpha*delta/K) [Submodule C]
    for n = 1:half_N
        y_odd_d_div_K(n) = booth_mult_matlab(y_odd_div_a(n), 'C');
    end
    
    % (2e) (1/K)*y(2n-2) = (gamma*delta/K)*y(2n-2) * (1/gamma*delta) [Submodule E]
    for n = 1:half_N
        y_even_div_K(n) = booth_mult_matlab(y_even_gd_div_K(n), 'E');
    end
    
    % (2f) (delta/K)*H(2n-1) = (gamma*delta/K)*y(2n-2) + (gamma*delta/K)*y(2n) + (delta/K)*y(2n-1)
    for n = 1:half_N
        left_even  = y_even_gd_div_K(n);
        if n < half_N
            right_even = y_even_gd_div_K(n+1);
        else
            right_even = y_even_gd_div_K(n);
        end
        curr_odd   = y_odd_d_div_K(n);
        H_d_div_K(n) = left_even + right_even + curr_odd;
    end
    
    % (2g) (1/K)*L(2n-2) = (delta/K)*H(2n-3) + (delta/K)*H(2n-1) + (1/K)*y(2n-2)
    for n = 1:half_N
        if n == 1
            left_odd = H_d_div_K(1);
        else
            left_odd = H_d_div_K(n-1);
        end
        right_odd = H_d_div_K(n);
        curr_even = y_even_div_K(n);
        L_out(n)  = left_odd + right_odd + curr_even;
    end
    
    % (2h) K*H(2n-1) = (delta/K)*H(2n-1) * (K^2/delta) [Submodule F]
    for n = 1:half_N
        H_out(n) = booth_mult_matlab(H_d_div_K(n), 'F');
    end
    
    L = L_out / frac_scale;
    H = H_out / frac_scale;
end

function out = booth_mult_matlab(val, mode)
    val = round(val);
    switch mode
        case 'A' % -5168: -(2^2 + 1)*2^10 - 2^5 - 2^4
            r1 = (val * 4) + val;
            r2 = (val * 32) + (val * 16);
            prod = -(r1 * 1024) - r2;
        case 'B' % 97408: (2^1 + 1)*2^15 - 2^10 + 2^7
            r1 = (val * 2) + val;
            r2 = -(val * 1024) + (val * 128);
            prod = (r1 * 32768) + r2;
        case 'C' % -4688: -(2^3 + 1)*2^9 - (2^2 + 1)*2^4
            r1 = (val * 8) + val;
            r2 = (val * 4) + val;
            prod = -(r1 * 512) - (r2 * 16);
        case 'D' % 219: 2^8 - 2^5 - (2^2 + 1)
            r1 = (val * 256) - (val * 32);
            r2 = (val * 4) + val;
            prod = r1 - r2;
        case 'E' % 20928: (2^2 + 1)*2^12 + 2^9 - 2^6
            r1 = (val * 4) + val;
            r2 = (val * 512) - (val * 64);
            prod = (r1 * 4096) + r2;
        case 'F' % 27904: (2^15 - 2^12) - (2^9 + 2^8)
            r1 = (val * 32768) - (val * 4096);
            r2 = (val * 512) + (val * 256);
            prod = r1 - r2;
        otherwise
            error('Unknown Booth submodule mode: %s', mode);
    end
    out = floor(prod / 8192); % Arithmetic right shift by 13 bits (2^13 = 8192)
end

