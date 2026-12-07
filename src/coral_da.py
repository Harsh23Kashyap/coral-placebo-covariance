"""CORAL (Sun, Feng and Saenko, AAAI 2016) and the no-adaptation baseline on Office-Caltech10 SURF features.

Fresh Python implementation from the paper's Algorithm 1 and Section 4.1. No upstream code is copied.
"""
import numpy as np
import scipy.io
from sklearn.model_selection import StratifiedKFold
from sklearn.svm import SVC

DOMAINS = {"A": "amazon", "C": "Caltech10", "D": "dslr", "W": "webcam"}
SHIFTS = [(s, t) for s in "ACDW" for t in "ACDW" if s != t]
PAPER_PER_CLASS = {"A": 20, "C": 20, "D": 8, "W": 20}
C_GRID_NA = [0.001, 0.01, 0.1, 1.0, 10.0, 100.0]
C_GRID_CORAL = [0.001, 0.01, 0.1, 1.0, 10.0, 100.0, 1000.0, 10000.0]
LAMBDA = 1.0


def preprocess(fts):
    # L1 row normalization, then per-dimension z-score with the population std (MATLAB zscore(x, 1)).
    x = np.asarray(fts, dtype=np.float64)
    x = x / x.sum(axis=1, keepdims=True)
    sd = x.std(axis=0)
    sd[sd == 0] = 1.0
    return (x - x.mean(axis=0)) / sd


def load_domain(data_dir, key):
    m = scipy.io.loadmat(f"{data_dir}/{DOMAINS[key]}_SURF_L10.mat")
    return preprocess(m["fts"]), np.asarray(m["labels"]).ravel().astype(int)


def sample_source(labels, n_per_class, rng):
    picks = []
    for c in np.unique(labels):
        members = np.flatnonzero(labels == c)
        picks.append(rng.choice(members, size=min(n_per_class, members.size), replace=False))
    return np.concatenate(picks)


def sym_power(c, p):
    w, v = np.linalg.eigh(c)
    return (v * w ** p) @ v.T


def reg_cov(x, lam=LAMBDA):
    return np.cov(x, rowvar=False) + lam * np.eye(x.shape[1])


def coral_matrix(xs, color_half, lam=LAMBDA):
    """A = (cov(xs) + lam I)^(-1/2) times a precomputed (cov(x_ref) + lam I)^(1/2)."""
    return sym_power(reg_cov(xs, lam), -0.5) @ color_half


def alignment_residual(xs, a, c_target, lam=LAMBDA):
    """||A' Cs A - Ct||_F / ||Cs - Ct||_F: 0 means the mapped source covariance equals the target's."""
    cs = reg_cov(xs, lam)
    return float(np.linalg.norm(a.T @ cs @ a - c_target) / np.linalg.norm(cs - c_target))


def _cv_accuracy(fit_predict, y, c, seed):
    folds = StratifiedKFold(n_splits=2, shuffle=True, random_state=seed)
    correct = 0
    for tr, te in folds.split(np.zeros(y.size), y):
        correct += int((fit_predict(tr, te, c) == y[te]).sum())
    return correct / y.size


def _select_and_test(fit_predict, y, grid, seed, test_predict):
    # Ties go to the first C in the grid, as MATLAB max() returns the first maximum.
    best_c, best_acc = grid[0], -1.0
    for c in grid:
        acc = _cv_accuracy(fit_predict, y, c, seed)
        if acc > best_acc:
            best_c, best_acc = c, acc
    return test_predict(best_c), best_c, best_acc


def svm_features(x_train, y, x_test, grid, seed, kernel="linear", gamma=None):
    def make(c):
        if kernel == "linear":
            return SVC(kernel="linear", C=c)
        return SVC(kernel="rbf", C=c, gamma=gamma)

    def fit_predict(tr, te, c):
        return make(c).fit(x_train[tr], y[tr]).predict(x_train[te])

    def test_predict(c):
        return make(c).fit(x_train, y).predict(x_test)

    return _select_and_test(fit_predict, y, grid, seed, test_predict)


def svm_precomputed(k_train, y, k_test, grid, seed):
    """k_train is n_train x n_train, k_test is n_test x n_train."""
    def fit_predict(tr, te, c):
        return SVC(kernel="precomputed", C=c).fit(k_train[np.ix_(tr, tr)], y[tr]).predict(k_train[np.ix_(te, tr)])

    def test_predict(c):
        return SVC(kernel="precomputed", C=c).fit(k_train, y).predict(k_test)

    return _select_and_test(fit_predict, y, grid, seed, test_predict)


def trial_rng(cohort_seed, shift_index, trial):
    ss = np.random.SeedSequence([cohort_seed, shift_index, trial])
    rng = np.random.default_rng(ss)
    return rng, int(rng.integers(0, 2**31 - 1))
