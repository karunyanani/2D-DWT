% =========================================================================
% Master Execution Script for MATLAB CDF 9/7 2-D DWT Benchmarking
% =========================================================================

% 1. Single-Image In-Depth 4-Panel Analysis
fprintf('Running Single-Image Evaluation...\n');
compare_and_evaluate;

% 2. Multi-Image Suite (Across Diverse Benchmark Images)
fprintf('\nRunning Multi-Image Evaluation Suite...\n');
evaluate_multiple_images;
