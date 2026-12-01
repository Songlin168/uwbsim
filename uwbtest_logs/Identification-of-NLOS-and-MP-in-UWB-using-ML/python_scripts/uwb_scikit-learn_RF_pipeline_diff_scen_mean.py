# Authors: Cung Lian Sang, Bastian Steinhagen, Michael Adams
# Emails: {csang, bsteinhagen, madams}@techfak.uni-bielefeld.de
# Cognitronics and Sensor Systems Group, CITEC, Bielefeld University
# Modified Author: Songlin Ma

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, confusion_matrix
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parents[1]
RUN_SEEDS = range(50)
FEATURES = ['Dist', 'powerDiff']
LABELS = [1, 2]
CLASS_NAMES = ['LOS', 'HNLOS']

real_data = pd.read_csv(ROOT.parent / 'csv/los_hnlos_combined.csv')
sim_data = pd.read_csv(
    ROOT / 'uwb_raw_test_dataset_diff_scen/los_hnlos_sim_balanced.txt'
)
X, y = real_data[FEATURES], real_data['Label']
X_sim, y_sim = sim_data[FEATURES], sim_data['Label']
assert set(y.unique()) == set(LABELS)
assert set(y_sim.unique()) == set(LABELS)

accuracies_real, accuracies_sim = [], []
matrices_real, matrices_sim = [], []

for seed in RUN_SEEDS:
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.3, stratify=y, random_state=seed
    )
    pipeline = make_pipeline(
        StandardScaler(),
        RandomForestClassifier(n_estimators=50, random_state=seed)
    )
    pipeline.fit(X_train, y_train)
    pred_real = pipeline.predict(X_test)
    pred_sim = pipeline.predict(X_sim)

    accuracies_real.append(accuracy_score(y_test, pred_real))
    accuracies_sim.append(accuracy_score(y_sim, pred_sim))
    matrices_real.append(confusion_matrix(
        y_test, pred_real, labels=LABELS
    ))
    matrices_sim.append(confusion_matrix(
        y_sim, pred_sim, labels=LABELS
    ))
    print(f'Seed {seed:2d}: real={accuracies_real[-1]:.4f}, '
          f'simulated={accuracies_sim[-1]:.4f}')

print(f'\nSamples: real={len(y)}, training={len(y_train)}, '
      f'test={len(y_test)}, simulated={len(y_sim)}')
print(f'Accuracy across {len(RUN_SEEDS)} runs (mean ± sample std):')
for name, values in [('Real test', accuracies_real),
                     ('Simulated', accuracies_sim)]:
    print(f'{name}: {100*np.mean(values):.2f} ± '
          f'{100*np.std(values, ddof=1):.2f}%')

def plot_confusion_matrix_detailed(matrices, accuracies, title):
    counts = np.asarray(matrices, dtype=float)
    percentages = 100 * counts / counts.sum(axis=2, keepdims=True)
    diagonal = np.diagonal(counts, axis1=1, axis2=2)
    precision = np.divide(100 * diagonal, counts.sum(axis=1),
                          out=np.zeros_like(diagonal), where=counts.sum(axis=1) > 0)
    recall = np.diagonal(percentages, axis1=1, axis2=2)
    accuracy = 100 * np.asarray(accuracies)
    mean_cm = percentages.mean(axis=0)
    mean_counts = counts.mean(axis=0)
    std_counts = counts.std(axis=0, ddof=1)
    n = len(LABELS)

    fig, ax = plt.subplots(figsize=(8, 7))
    colours = np.full((n + 1, n + 1), np.nan)
    colours[:n, :n] = mean_cm
    colours[n, n] = accuracy.mean()
    im = ax.imshow(np.ma.masked_invalid(colours), cmap='Blues', vmin=0, vmax=100)

    def label(x, y, text, value=None):
        ax.text(x, y, text, ha='center', va='center', fontsize=12,
                color='white' if value is not None and value > 50 else 'black')

    for i in range(n):
        for j in range(n):
            label(j, i, f'{mean_counts[i, j]:.1f} ± {std_counts[i, j]:.1f}', mean_cm[i, j])
        label(n, i, f'Recall\n{recall[:, i].mean():.1f} ± '
                    f'{recall[:, i].std(ddof=1):.1f}%')
        label(i, n, f'Precision\n{precision[:, i].mean():.1f} ± '
                    f'{precision[:, i].std(ddof=1):.1f}%')
    label(n, n, f'Accuracy\n{accuracy.mean():.2f} ± {accuracy.std(ddof=1):.2f}%',
          accuracy.mean())

    ax.set_xticks(range(n + 1), CLASS_NAMES + [''])
    ax.set_yticks(range(n + 1), CLASS_NAMES + [''])
    ax.set(xlabel='Predicted label', ylabel='True label',
           title=f'{title} - Average of {len(matrices)} runs\nMean ± sample std')
    ax.set_xticks(np.arange(-0.5, n + 1, 1), minor=True)
    ax.set_yticks(np.arange(-0.5, n + 1, 1), minor=True)
    ax.grid(which='minor', color='black', linewidth=1)
    ax.tick_params(which='minor', bottom=False, left=False)
    fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04, label='Mean percentage (%)')
    fig.tight_layout()
    print(f'\n{title}: mean row-normalised confusion matrix (%)')
    print(pd.DataFrame(mean_cm, index=CLASS_NAMES, columns=CLASS_NAMES).round(2))


plot_confusion_matrix_detailed(matrices_real, accuracies_real, 'Real test subsets')
plot_confusion_matrix_detailed(matrices_sim, accuracies_sim, 'Simulated observations')
plt.show()
