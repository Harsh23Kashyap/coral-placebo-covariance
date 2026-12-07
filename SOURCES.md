# Sources

## Paper

- Sun, Feng and Saenko, "Return of Frustratingly Easy Domain Adaptation", AAAI 2016.
  - URL: https://arxiv.org/abs/1511.05547
  - Version: arXiv v2 (9 Dec 2015). PDF https://arxiv.org/pdf/1511.05547v2 (8 pages, sha256 63f38d2cf1e46551afa68993e51d8a73b23b8871bbdad6242a40db46962c770f). LaTeX source https://arxiv.org/e-print/1511.05547v2.
  - License: arXiv non-exclusive distribution license 1.0 (http://arxiv.org/licenses/nonexclusive-distrib/1.0/).
  - Used for: the method, the protocol and the reported numbers of Table 1. Tables 2 to 5 and Figure 3 supply context.
  - Local copy: the shared cache under arxiv/ (PDF and unpacked source).

## Code

- VisionLearningGroup/CORAL
  - URL: https://github.com/VisionLearningGroup/CORAL
  - Commit: 339844fa3336b74a51a170b6c2848056931c0311 (18 Dec 2016), shallow clone.
  - License: none. No license file at the root (LICENSE, LICENSE.txt and LICENSE.md all return HTTP 404) or inside code/CORAL_Source_Code.zip.
  - Used for: a private reference only. Ex_CORAL.m and Ex_CORAL_batch.m give the protocol details (sampling, C grid, preprocessing). None of this code is copied into any public file.
  - Local copy: the shared cache under repos/ (855 MB with history; the unused dataset/ folder holds 420 MB of Office-31 and Cross-Dataset Testbed features). The extracted code zip sits in the private folder of this package.
- LIBSVM 3.20, bundled in the code zip
  - URL: https://www.csie.ntu.edu.tw/~cjlin/libsvm/
  - Version: 3.20
  - License: BSD-style COPYRIGHT, Chih-Chung Chang and Chih-Jen Lin, 2000 to 2014.
  - Used for: README line 136, which documents the default kernel type (-t, default 2, RBF). That default matters for the no-adaptation baseline in Ex_CORAL.m.

## Data

- Office-Caltech10 SURF features, files data/amazon_SURF_L10.mat, data/Caltech10_SURF_L10.mat, data/dslr_SURF_L10.mat and data/webcam_SURF_L10.mat inside code/CORAL_Source_Code.zip of the repository above.
  - Origin, per the bundled README: released by Gong, Shi, Sha and Grauman with "Geodesic Flow Kernel for Unsupervised Domain Adaptation" (CVPR 2012). The images come from Saenko, Kulis, Fritz and Darrell (ECCV 2010) and from Caltech-256 (Griffin, Holub and Perona, 2007).
  - Version (sha256): amazon df32548b994e18d364c99e1f317e1fae100597259f0423a41b90f4f68187bb1f, Caltech10 4f9334c8ced489d5054de97a5fd51a61f017f3bcd1f38c9a85c6d78cb9d7bda5, dslr 44d673c68e1d07b837893aa74dba3b986e4a6cc3fd66f0dd357683bdef059216, webcam a6a9c78b4b7181dfbb58bcfd351d4ebd737f171c31247b8884948aa156d3f700.
  - License: none stated.
  - Used for: the planned Table 1 reproduction. The data stays local and is not redistributed.

## Official pages

- Boston University Computer Science profile, https://www.bu.edu/cs/profiles/saenko/, checked 2026-12-02. Used for: current title and research area.
