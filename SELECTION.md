# Selection: Kate Saenko, Boston University

Rule for this package: shortlist at most 2 papers and take the first one that passes the feasibility gate. The gate: CPU-only Apple laptop, free tools, pip-installable code, public data, and a primary experiment that fits in 30 minutes on a CPU counting its clean rerun.

## Candidate 1: Return of Frustratingly Easy Domain Adaptation (CORAL)

- Venue and year: AAAI 2016. The arXiv v2 comment reads "Full paper to appear in AAAI-16". arXiv 1511.05547, v1 17 Nov 2015, v2 9 Dec 2015.
- Authors: Baochen Sun (Department of Computer Science, University of Massachusetts Lowell), Jiashi Feng (Department of EECS, UC Berkeley, and Department of ECE, National University of Singapore), Kate Saenko (Department of Computer Science, University of Massachusetts Lowell). Saenko is the last of 3 authors. Checked against the arXiv abstract page metadata and the author block in the arXiv LaTeX source. Her BU profile lists UMass Lowell as her earlier position, which matches the 2015 affiliation.
- Open-access URL: https://arxiv.org/abs/1511.05547 (v2 PDF, 8 pages, arXiv non-exclusive distribution license).
- Code: https://github.com/VisionLearningGroup/CORAL at commit 339844fa3336b74a51a170b6c2848056931c0311 (18 Dec 2016). The code is MATLAB: Ex_CORAL.m (105 lines) and Ex_CORAL_batch.m (18 lines), shipped inside code/CORAL_Source_Code.zip next to a bundled copy of LIBSVM 3.20.
- Code license: none. There is no LICENSE, LICENSE.txt or LICENSE.md at the repository root (HTTP 404 for all three on 2026-12-02) and no license file in the code zip. The bundled LIBSVM 3.20 keeps its own BSD-style COPYRIGHT (Chang and Lin, 2000 to 2014). The MATLAB code therefore stays private as a reference. The method is four matrix lines (Algorithm 1 of the paper), so it gets reimplemented in Python. MATLAB is also not a free tool.
- Data: Office-Caltech10 SURF features, 800-bin bag-of-words histograms over 10 classes. Amazon has 958 images, Caltech10 1,123, DSLR 157 and Webcam 295. The four files (data/*_SURF_L10.mat, 306 KB in total) ship inside the code zip. Their README credits the feature release to Gong et al. (GFK, CVPR 2012) and the images to Saenko et al. (ECCV 2010) and Griffin et al. (Caltech-256).
- Data license: none stated. The features are used locally and are not redistributed.
- Feasibility gate:
  - Authorship: pass.
  - Access: pass. The arXiv PDF and LaTeX source were both downloaded.
  - Artifact: pass, with a caveat. The public code is unlicensed MATLAB. The reproduction will use a fresh Python implementation built on numpy, scipy and scikit-learn (its SVC wraps LIBSVM). No compiler and no MATLAB are needed.
  - Data: pass. The files are public, 306 KB, and load with scipy.io.loadmat. Shapes and class counts were checked on 2026-12-02.
  - Compute fit: pass on an estimate; not timed yet. The primary result is Table 1: 12 domain shifts with 20 random trials each. Each trial trains an SVM on at most 200 source samples of dimension 800, and CORAL adds two 800 x 800 matrix square roots. I expect one full run to take well under 15 minutes on a laptop CPU, with no GPU and no model inference. The baseline stage will time it.
  - Scale: pass. The benchmark runs at the paper's own scale, so nothing has to be shrunk.
  - Gate result: pass.
- Substance scores (my judgment, total 84 of 100):
  - Scientific value, 24 of 30: a closed-form unsupervised adaptation method that later papers use as a standard baseline. The 2016 benchmark is old and heavily studied.
  - Centrality, 23 of 25: she is the last author, and this paper starts her CORAL line, which Deep CORAL continued in 2016.
  - Headroom, 14 of 20: the released code differs from the paper text in three ways that a replication can test. First, the paper samples 8 DSLR source images per class, while the code asks for 20 per class, capped at the class size. Second, the paper calls the no-adaptation baseline a linear SVM, but the code calls LIBSVM without a kernel flag, and LIBSVM's documented default kernel is RBF. Third, the paper trains the classifier on CORAL-transformed source features, while the code trains on a precomputed kernel, source times A times source transposed.
  - Scale invariance, 15 of 15: the claim is tested at full scale on a CPU.
  - Application and fit, 8 of 10: adaptive machine learning is the first focus area on her BU profile, and the experiment fits a CPU laptop.

## Candidate 2

Not examined. Candidate 1 passed the gate first, and the rule for this package stops at the first pass.

## Chosen paper

Chosen paper: Return of Frustratingly Easy Domain Adaptation (Sun, Feng and Saenko, AAAI 2016, arXiv 1511.05547v2). The reproduced result is Table 1: CORAL against no adaptation (NA) on the 12 Office-Caltech10 SURF domain shifts, using the 20-trial subsampling protocol. The paper reports a 12-shift average of 46.7 percent for CORAL and 37.8 percent for NA, and CORAL scores higher than NA on all 12 of 12 shifts.

## Why it won

It was the first candidate and passed every gate item: an open paper with LaTeX source, 306 KB of public data, and a primary experiment that runs on a CPU at full scale. The method is also short enough to reimplement under a free license, and the paper sits in the research area her official profile lists first.
