**NOTE:** This repository is related with the scientific work:

**Songlin Ma, Thien-Minh Nguyen, Dean Connor, Cuebong Wong, Allahyar Montazeri** 'Relative Distance Estimation by Developing Ultra-Wideband Sensing Observation Model for Multi-Robot Systems'  *Robotics and Autonomous Systems*, 2026.

If you use this package for your scientific activities, a citation is appreciated.

# README

This UWBTEST_LOGS package includes data and code for UWB LOS/SNLOS/HNLOS analysis.

- rosbags/: Experimental data collected at NTU using Nooploop sensors and Vicon ground truth.
- csv/: Extracted real measurements and los_hnlos_combined.csv for the classification example.
- Identification-of-NLOS-and-MP-in-UWB-using-ML/: Code and data for the illustrative classification example.
    - python_scripts/uwb_scikit-learn_RF_pipeline_diff_scen_mean.py: Random-forest classification over 50 runs, reporting mean accuracy, standard deviation, and averaged confusion matrices.
    - uwb_raw_data/: Original upstream datasets (1 = LOS, 2 = NLOS, 3 = multipath).
    - uwb_raw_test_dataset_diff_scen/: Original upstream test datasets and simulated observations; los_hnlos_sim_balanced.txt is used by the classification script (1 = LOS, 2 = HNLOS).
- test_nooploop.ipynb: Reads individual recordings, aligns measurements with ground truth, evaluates models, and plots ranging and RSS differences.
- snlos_boxplot.ipynb: Boxplots comparing LOS and SNLOS measurements.
- snlos_mean_stddev.ipynb: Estimates SNLOS bias and noise statistics.
- lambda_vs_RMSE.py: Reflection-gain grid search using HNLOS_A05X_S and HNLOS_A10X_S.
- find_optimal_th_dif.py: Diffraction-threshold grid search using HNLOS_A10X_S and HNLOS_A10X_I_LOS0Y.
- ranging_table_validation.ipynb: Fits LOS/SNLOS ranging parameters and evaluates the five propagation scenarios, generating the results presented in Table 5 and Figure 13.
- ranging_baseline_comparison.ipynb: Estimates HNLOS ranging noise parameters and compares the proposed models with fixed-bias Gaussian and lookup-table baselines, generating the results presented in Table 6 and Figure 14.
- rss_difference_calibration.ipynb: Calculates RSS-difference means and sample standard deviations from calibration data.
