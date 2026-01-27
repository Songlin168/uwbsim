**NOTE:** This repository is related with the scientific work:

**Songlin Ma, Thien-Minh Nguyen, Dean Connor, Cuebong Wong, Allahyar Montazeri** *Development and  Experimental Analysis of Ultra-Wideband Observation Model for Safety Critical Robotic Applications*  2026.

If you use this package for your scientific activities, a citation is appreciated.

# README

This UWBTEST_LOGS package includes all data and codes for UWB LOS/SNLOS/HNLOS analysis.
1. rosbags folder: Data collected from NTU using Nooploop sensor.
2. pics folder: Plots of distance measurements comapred with ground truth, model performance, and RSS results.
3. Identification...ML folder: A package used in this paper for downstream applications. 
    - Python_script folder: Core ML code, RF.py modified for this paper. Data reorganised via data_conversion.ipynb before feeding into ML.
    - uwb_raw_data folder: Original package data. Multipath and HNLOS combined as 2 in v2.
    - uwb...diff_scen folder: Validation data files named as 'conditionsInData_FromSimulation_BalancedAllConditionsData'.
- csv folder: Real test data used with ML for downstream application (NLOS identification). Only two features extracted and saved as v2.
- test_nooploop.ipynb: Core code: saves CSV data, tests models and rule behavior, calculates mean/stddev, generates plots.
- boxplot: Boxplots for SNLOS comparison in the paper.
- los_mean_stddev: Mean and standard deviation calculated from -STEP data.
- hnlos_mean: Mean of gain C calculated from HNLOS data.
- find_optimal_th_dif: calculates optimal Th_dif using a grid search method
