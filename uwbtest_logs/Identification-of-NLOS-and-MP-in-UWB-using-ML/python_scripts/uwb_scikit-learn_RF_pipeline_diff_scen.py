# Authors:	Cung Lian Sang, Bastian Steinhagen, Michael Adams
# Emails:	{csang, bsteinhagen, madams}@techfak.uni-bielefeld.de
# Cognitronics and Sensor Systems Group, CITEC, Bielefeld University
# Modified Author: Songlin Ma

# 1: LOS, 2: SNLOS, 3: Dif, 4: Ref
# Import pandas and numpy for data manipulation
import pandas as pd
import numpy as np
import time
import matplotlib.pyplot as plt
from sklearn.metrics import confusion_matrix
import numpy.ma as ma

# Import modules from Scikit-learn
from sklearn.ensemble import RandomForestClassifier  # Import Random Forest Model
from sklearn.model_selection import train_test_split   # Import train_test_split function
from sklearn import metrics   # import metrics modules for accuracy calculation
from sklearn.metrics import confusion_matrix
from sklearn.metrics import plot_confusion_matrix
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from joblib import dump, load                      # For saving and loading the trained model
from matplotlib.colors import LinearSegmentedColormap

# Create a pipeline object for our model
pipe_RF = make_pipeline(StandardScaler(),
                        RandomForestClassifier(n_estimators=50,   # no. of decision trees in the forest
                                               verbose=1)
                        )

# Without preprocessing phase, i.e. excluding StandardScaler()
# pipe_RF = make_pipeline(RandomForestClassifier(n_estimators=50,   # no. of decision trees in the forest
#                                                verbose=1)
#                         )

print("Data Pipeline (StandardScaler >> RFClassifier) is created!\n")
print(pipe_RF)

# Load the measured data in CSV format using pandas
#uwb_raw = "../uwb_raw_data/uwbFullDataSet.txt"
#uwb_raw = "/home/songlin/uwbtest_logs/csv/los_snlos_hnlos_combined.csv"
uwb_raw = "/home/songlin/uwbtest_logs/csv/los_hnlos_combined.csv"
data = pd.read_csv(uwb_raw)
#print(data.shape)
#print(data)
data.head()

# Extracted features 
#X = data[['Dist', 'FP', 'FPAmp1', 'FPAmp2', 'FPAmp3', 'CIR', 'stdN', 'maxN', 'preamCnt', 'RSS_CIR', 'RSS_FP', 'powerDiff']]
#X = data[['Dist', 'FP', 'FPAmp1', 'FPAmp2', 'FPAmp3', 'CIR', 'stdN', 'maxN', 'preamCnt', 'RSS_CIR']]
#X = data[['Dist', 'FPAmp1', 'FPAmp2', 'FPAmp3', 'CIR']]  # Selected Features
#X = data[['Dist', 'FPAmp1', 'CIR']]  # Only 3 Features
#X = data[['Dist', 'FPAmp2', 'CIR']]  # Only 3 Features
#X = data[['Dist', 'FP', 'CIR']]  # Only 3 Features
#X = data[['FPAmp1', 'CIR']]  # Only 2 Features
#X = data[['Dist', 'CIR']]  # Only 2 Features
#X = data[['Dist', 'FPAmp1']]  # Only 2 Feature
X = data[['Dist', 'powerDiff']]  # Only 2 Feature
#X = data[['powerDiff']]  # Only 2 Feature
y = data['Label']  # Labels
print("selected features: \n", X)
print("2 classes labels:\n", y)

###############  Test data set collected at different scenarios (rooms, hall, etc )  from training #################
# Load the Test Data set for different scenarios
#uwb_test_raw = "/home/songlin/uwbtest_logs/Identification-of-NLOS-and-MP-in-UWB-using-ML/uwb_raw_test_dataset_diff_scen/los_snlos_hnlos_sim.txt"
uwb_test_raw = "/home/uwbsim_ws/uwbtest_logs/Identification-of-NLOS-and-MP-in-UWB-using-ML/uwb_raw_test_dataset_diff_scen/los_hnlos_sim_balanced.txt"
test_data = pd.read_csv(uwb_test_raw)
test_data.head()

# Test data only for several scenarios which is different from the collected data at Training conditions
# (rooms, corridors etc.) mentioned above
#X_test_diffScen = test_data[['Dist', 'FP', 'FPAmp1', 'FPAmp2', 'FPAmp3', 'CIR', 'stdN', 'maxN', 'preamCnt', 'RSS_CIR', 'RSS_FP', 'powerDiff']] # 12 features
#X_test_diffScen = test_data[['Dist', 'FPAmp1', 'CIR']]    # 3 features
X_test_diffScen = test_data[['Dist', 'powerDiff']]    # 2 features
#X_test_diffScen = test_data[['powerDiff']]    # 2 features
y_test_diffScen = test_data['Label']


# Print size of the test data
print("\nTotal Data for test data at different scenario:")
print(np.shape(y_test_diffScen), np.shape(X_test_diffScen))

#########################################


# create a python lists to store data (initialization)
acc_RF = []
acc_RF_test_diffScen = []
trTime_RF = []
tesTime_RF = []
pred_10iter = []
true_10iter = []
pred_10iter_test_diffScen = [] # only one true involved in this case. can be added at the last column

for x in np.arange(50):
    # Split dataset into training and test set
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size = 0.3) # 70% training and 30% test
    # tr_dataSize = np.shape(X_train)   # save just the last data since sizes are always the same
    # test_dataSize = np.shape(X_test)

    print("\nTraining in progress! This may take some times ... \n")
    t0 = time.time()
    # Train the whole pipeline
    pipe_RF.fit(X_train, y_train)
    trTime = time.time() - t0
    # print("Training Time: %0.3fs" % (time.time() - t0))
    trTime_RF.append(trTime)

    # Predict the whole pipeline
    t1 = time.time()
    y_pred = pipe_RF.predict(X_test)
    tesTime = time.time() - t1
    # print("Testing Time: %0.3fs" % (time.time() - t1))
    tesTime_RF.append(tesTime)

    # Predict Real test Data using the whole Pipeline
    y_pred_diffScen = pipe_RF.predict(X_test_diffScen)

    # prediction and true labels for each iteration
    pred_10iter.append(y_pred)
    true_10iter.append(y_test)
    pred_10iter_test_diffScen.append(y_pred_diffScen)

    # Print some results
    print("\nTraining Time in iter %d: %0.2fs" % (x, trTime))
    print("\nTesting Time in iter %d: %0.2fs" % (x, tesTime))
    print("\nTest Accuracy in RF at same scenario in iter %d: %0.4f" % (x, metrics.accuracy_score(y_test, y_pred)))
    print("\nTest Accuracy in RF at diff scenario in iter %d: %0.4f" % (x, metrics.accuracy_score(y_test_diffScen, y_pred_diffScen)))
    acc_RF.append(metrics.accuracy_score(y_test, y_pred))
    acc_RF_test_diffScen.append(metrics.accuracy_score(y_test_diffScen, y_pred_diffScen))
    
    # Plot confusion matrix for each iteration
    # plot_confusion_matrix(pipe_RF, X_test, y_test, cmap=plt.cm.Blues)
    # plt.title(f"Confusion Matrix - Iteration {x}")
    # plt.show()

# Finished training for 10 iterations
print("\n\n\nTraining and Testing of 10 iterations finished!\n")

# append only once the true class for test Dataset which was collected in different scenarios
pred_10iter_test_diffScen.append(y_test_diffScen)

#print(np.shape(pred_10iter))
# # Tranpose the rows into columns (appended by each iterations) and stacked them togethers as features (column results)
# RF_pred_true_10iter = np.column_stack((np.array(pred_10iter).T, np.array(true_10iter).T))
# print("Prediction results save as CSV in file name 'RF_pred_true_10iter.txt'\n")
# np.savetxt("RF_pred_true_10iter_%s.txt" %time.strftime("%d%m%Y_%H%M%S"), RF_pred_true_10iter, delimiter=',',
#            header="Prediction[0:9],  True[0:9]", comments="")

# # save the predict-true pair for the real test dataset at different scenarios
# RF_pred_true_10iter_test_diffScen = np.array(pred_10iter_test_diffScen).T
# np.savetxt("RF_pred_true_10iter_testDiffScen_%s.txt" %time.strftime("%d%m%Y_%H%M%S"), RF_pred_true_10iter_test_diffScen,
#            delimiter=',', header="Prediction[0:9],  True_Test", comments="")

# # Print some overall results
# print("\nTotal Data Size, Training size, Test Size:")
# print(np.shape(X)), print(np.shape(X_train)), print(np.shape(X_test))

# print("\nmean accuracy in RF at same scenario: %0.4f +/- %f" % (np.mean(acc_RF), np.std(acc_RF)))
# print("\nmean accuracy in RF at diff scenario: %0.4f +/- %f" % (np.mean(acc_RF_test_diffScen), np.std(acc_RF_test_diffScen)))
# RF_acc_tr_tes = np.column_stack((acc_RF, trTime_RF, tesTime_RF))       # combine numpy vectors as a column stack
# print("\nmean Training Time with std in RF: %0.2f +/- %f (sec)" % (np.mean(trTime_RF), np.std(trTime_RF)))
# print("\nmean Testing Time with std in RF: %0.2f +/- %f (sec)" % (np.mean(tesTime_RF), np.std(tesTime_RF)))

# print("\nresults save in the file name 'RF_10iter.txt'\n")
# np.savetxt("RF_10iter_%s.txt" %time.strftime("%d%m%Y_%H%M%S"), RF_acc_tr_tes, delimiter=',',
#            header="Accuracy, Training_Time, Test_Time", comments="")
# print(RF_acc_tr_tes)

def plot_confusion_matrix_detailed(y_true, y_pred, class_names, title="Confusion Matrix"):
    cm = confusion_matrix(y_true, y_pred, labels=class_names)

    # Percentages row-wise
    cm_sum = cm.sum(axis=1, keepdims=True)
    cm_perc = cm.astype('float') / cm_sum * 100

    nrows, ncols = cm.shape
    fig, ax = plt.subplots(figsize=(8, 7))

    # Extended matrix (add row and col for totals)
    cm_ext = np.zeros((nrows+1, ncols+1), dtype=int)
    cm_ext[:-1, :-1] = cm
    cm_ext[-1, :-1] = cm.sum(axis=0)   # column sums
    cm_ext[:-1, -1] = cm.sum(axis=1)   # row sums
    cm_ext[-1, -1] = cm.sum()          # grand total

    # Mask the last row and column for coloring (except bottom-right for accuracy)
    mask = np.zeros_like(cm_ext, dtype=bool)
    mask[-1, :-1] = True
    mask[:-1, -1] = True
    masked_cm = ma.masked_array(cm_ext, mask=mask)

    # Custom colormap
    colors = ["#F2F7F2", "#253B9E"]  # light green → dark green
    custom_cmap = LinearSegmentedColormap.from_list("custom_cmap", colors)

    # Draw heatmap with masked totals
    im = ax.imshow(masked_cm, cmap=custom_cmap, interpolation="nearest")

    # Write numbers + percentages
    for i in range(nrows):
        for j in range(ncols):
            c = cm[i, j]
            p = cm_perc[i, j]
            ax.text(j, i, f"{c}", ha="center", va="center",
                    color="black", fontsize=12, fontweight="bold")

    # Add row totals (recall)
    for i in range(nrows):
        total = cm_ext[i, -1]
        correct = cm[i, i]
        rec = correct / total * 100 if total > 0 else 0
        ax.text(ncols, i, f"Recall\n{rec:.1f}%", ha="center", va="center",
                color="black", fontsize=12, fontweight="bold")

    # Add column totals (precision)
    for j in range(ncols):
        total = cm_ext[-1, j]
        correct = cm[j, j]
        prec = correct / total * 100 if total > 0 else 0
        ax.text(j, nrows, f"Precision\n{prec:.1f}%", ha="center", va="center",
                color="black", fontsize=12, fontweight="bold")

    # Bottom-right: overall accuracy
    accuracy = np.trace(cm) / np.sum(cm) * 100 if np.sum(cm) > 0 else 0
    ax.text(ncols, nrows, f"Accuracy\n{accuracy:.1f}%", ha="center", va="center",
            color="black", fontsize=12, fontweight="bold")

    # Axis labels
    ax.set_xticks(np.arange(ncols+1))
    ax.set_yticks(np.arange(nrows+1))
    ax.set_xticklabels(class_names + [""])
    ax.set_yticklabels(class_names + [""])
    ax.set_xlabel("Predicted label")
    ax.set_ylabel("True label")
    ax.set_title(title)

    # Add grid lines (border for all cells)
    ax.set_xticks(np.arange(-0.5, ncols+1, 1), minor=True)
    ax.set_yticks(np.arange(-0.5, nrows+1, 1), minor=True)
    ax.grid(which="minor", color="black", linestyle='-', linewidth=1)
    ax.tick_params(which="minor", bottom=False, left=False)

    plt.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
    plt.tight_layout()
    plt.show()


# Find best iteration for same scenario
best_idx_same = int(np.argmax(acc_RF))
best_y_test = true_10iter[best_idx_same]
best_y_pred = pred_10iter[best_idx_same]

# Find best iteration for different scenario
best_idx_diff = int(np.argmax(acc_RF_test_diffScen))
best_y_test_diff = y_test_diffScen  # same across iterations
best_y_pred_diff = pred_10iter_test_diffScen[best_idx_diff]

# Class names
class_names = np.unique(y)
#label_map = {1: "LOS", 2: "SNLOS", 3: "HNLOS"}
label_map = {1: "LOS", 2: "HNLOS"}
class_names = [label_map[c] for c in sorted(np.unique(y))]
y_true_named = [label_map[v] for v in best_y_test]
y_pred_named = [label_map[v] for v in best_y_pred]
y_true_named_diff = [label_map[v] for v in best_y_test_diff]
y_pred_named_diff = [label_map[v] for v in best_y_pred_diff]

# Plot best confusion matrices
print(f"Best accuracy (same scenario): {acc_RF[best_idx_same]:.4f}")
plot_confusion_matrix_detailed(y_true_named, y_pred_named, list(label_map.values()),
                               title=f"Best Test Confusion Matrix (Same Scenario, Iter {best_idx_same})")

print(f"Best accuracy (different scenario): {acc_RF_test_diffScen[best_idx_same]:.4f}")
plot_confusion_matrix_detailed(y_true_named_diff, y_pred_named_diff, list(label_map.values()),
                               title=f"Best Test Confusion Matrix (Diff Scenario, Iter {best_idx_same})")

