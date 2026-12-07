# Data and licenses

## Our code and text

MIT License (LICENSE), covering src/, scripts/, tests/, validate/, website/ (our files), the protocol, the findings and the claims. Copyright 2026 Harsh Kashyap.

## Paper

Sun, Feng and Saenko, "Return of Frustratingly Easy Domain Adaptation", AAAI 2016, arXiv 1511.05547v2, under the arXiv non-exclusive distribution license 1.0. The paper is not copied here; the site and FINDINGS.md quote only the Table 1 averages they compare against (NA 37.8, CORAL 46.7).

## Data: Office-Caltech10 SURF features

- Files: amazon_SURF_L10.mat, Caltech10_SURF_L10.mat, dslr_SURF_L10.mat and webcam_SURF_L10.mat (800-bin SURF histograms; 958, 1,123, 157 and 295 images).
- Where: `code/CORAL_Source_Code.zip` in https://github.com/VisionLearningGroup/CORAL at commit 339844fa3336b74a51a170b6c2848056931c0311. The bundled README credits the features to Gong, Shi, Sha and Grauman (CVPR 2012), with images from Saenko, Kulis, Fritz and Darrell (ECCV 2010) and Caltech-256 (Griffin, Holub and Perona, 2007).
- License: none stated, in the repository or in the archive.
- What that means here: the data files are not redistributed. Only their sha256 values (FEASIBILITY.md, SOURCES.md) and our derived results (accuracies and counts in results/) are public. Get the files from the repository above and check the hashes.

## Authors' code

The MATLAB release in the same repository has no license. It was read as a private reference and is not copied; CORAL is reimplemented in src/coral_da.py. The archive also bundles LIBSVM 3.20 (BSD-style COPYRIGHT by Chih-Chung Chang and Chih-Jen Lin); the bundled copy was not run or copied, and only its README was read, for the default kernel type.

## Dependencies (installed, not copied)

| Package | Version | License |
|---|---|---|
| numpy | 2.2.6 | BSD license |
| scipy | 1.15.3 | BSD license |
| scikit-learn | 1.7.2 | BSD-3-Clause |
| pytest | 9.0.2 | MIT |
| Vite (site build) | ^7.2.0 | MIT |
| TypeScript (site build) | ^5.9.0 | Apache License 2.0 |

Exact Python pins, including the transitive packages, are in environment/uv.lock; the site's are in website/package-lock.json.
