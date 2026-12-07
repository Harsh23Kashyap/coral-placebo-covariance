# Third-party notices

## Unslop (design review method)

The site's design review followed Unslop by Damir Sokolovsky (https://heydamir.design/unslop, https://x.com/heydamir), licensed under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/), at commit 620163e. Its passes and its list of signs were used as a checklist; no Unslop code or text is copied into the site. The review is recorded in website/UNSLOP_REVIEW.md.

## Site build tools

The site in website/ is built with Vite (MIT License) and TypeScript (Apache License 2.0), installed as development dependencies. The built files in website/dist may contain small Vite runtime helpers, which are covered by the MIT License.

## Not copied

The authors' MATLAB release of CORAL (github.com/VisionLearningGroup/CORAL) carries no license file. It is kept only as a private reference and no part of it is copied into public files; CORAL was reimplemented in Python with numpy, scipy and scikit-learn.

## Python dependencies

numpy and scipy (BSD license), scikit-learn (BSD-3-Clause) and pytest (MIT) are installed from environment/uv.lock and not copied into this folder. DATA_AND_LICENSES.md lists versions and the data terms.
