# Third-party notices

- `src/third_party/savage/savage.py`, `src/third_party/savage/err_injection.py` and `src/third_party/savage/load_dataset.py` are verbatim copies from https://github.com/lodino/savage at commit 1f787dd5ed47d37900606811378bf979c77c91da. They are under the MIT License, Copyright (c) 2025 Jiongli Zhu. The licence text is in `src/third_party/savage/LICENSE`.
- `src/third_party/savage/data/adult.data` and `adult.test` are the UCI Adult data (https://archive.ics.uci.edu/dataset/2/adult, CC BY 4.0), as bundled in the same repository.
- `src/cpstress.py` reimplements the CP-MDA-Nested calibration from https://github.com/mzaffran/ConformalPredictionMissingValues at commit e1ff0c83 (MIT License, Copyright (c) 2023 Margaux Zaffran). No code from that repository is copied.
- The Diabetes data is loaded from scikit-learn 1.3.0 (BSD-3-Clause).

## Website

- tasteskill 2.5.1 kit (github.com/Leonxlnx/taste-skill, MIT, licence text in website/public/assets/LICENSE), copied unchanged: `website/public/assets/layout/layout.css`, `website/public/assets/layout/layout.js`, `website/public/assets/moments/lib.js`, `website/public/assets/moments/moments.js`, `website/public/assets/moments/pinned-chapters/moment.css`, `website/public/assets/moments/pinned-chapters/moment.js`, `website/public/assets/motion/motion.css`, `website/public/assets/motion/motion.js`, `website/public/assets/system.css`, `website/public/assets/system.js`, `website/public/assets/ui/base.css`, `website/public/assets/ui/cards.css`, `website/public/assets/ui/ui.js`. The built site (website/dist) serves these files unchanged, with the MIT licence text beside them in dist/assets/LICENSE.
- Instrument Serif and Instrument Sans (github.com/Instrument/instrument-serif, github.com/Instrument/instrument-sans), SIL Open Font License 1.1, self-hosted from the Latin files of the @fontsource/instrument-serif and @fontsource-variable/instrument-sans npm packages (5.3.1), subset with fontTools 4.55.3 by website/build/subset_fonts.py to the characters the site shows (printable ASCII and six others; glyphs removed, nothing else changed; neither font names a Reserved Font Name) into website/src/fonts/; the licence text with both copyright lines ships as website/public/fonts/LICENSE.
- The unslop method and its tells (github.com/heydamir/unslop), Damir Sokolovsky, CC BY 4.0: used to review the site; nothing from it is copied into the site's code.
- Vite and TypeScript (MIT) build the site; they are not shipped in dist/.

