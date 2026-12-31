# Canivete da Poesia (CaPo)

[![License: Apache 2.0](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](https://apache.org/licenses/LICENSE-2.0)

A Portuguese toolkit for poets, lyricists, and writers to find grammatically filtered rhymes, split syllables, identify tonic stress for meter, and lemmatize inflected words.

## Live Demo

Try **Canivete da Poesia (CaPo)** directly in your browser without installing anything:

**[Launch CaPo Web App](https://pt-capo.onrender.com)**

*(Note: Hosted on Render's free tier. If the app hasn't been used recently, the first load may take ~30–50 seconds to wake up).*

## Preview

<p align="center">
  <img src="pt_capo.png" alt="Canivete da Poesia (CaPo)" width="480">
</p>

---

## Features

- **Rhymer (*Dicionário de Rimas*):** Searches rhymes by word ending and filters results by grammatical category (POS), making it easy to avoid weak rhymes and find exact syntactic fits.
- **Syllable Splitter (*Divisor Silábico*):** Breaks Portuguese words into syllables and highlights the stressed (*tonic*) syllable to assist with meter and scansion.
- **Poetic Scansion (*Escansão Métrica*):** Counts poetic syllables up to the last stressed syllable, detects meter classification, and supports interactive merging or splitting of synaloephas.
- **Lemma Finder (*Lematizador*):** Resolves inflected forms back to their base lemma and part-of-speech tag, helping explore lexical fields and word variations.

## Project Structure

```text
pt-capo/
├── src/
│   ├── data/
│   │   └── db/
│   ├── static/
│   │   ├── css/
│   │   ├── img/
│   │   ├── js/
│   │   ├── manifest.json
│   │   └── sw.js
│   ├── templates/
│   ├── pt_capo.py
│   ├── logic.py
│   ├── run.py
│   ├── scansion_pt.py
│   └── stress_pt.py
├── tools/
│   └── data_compiler/
├── CONTRIBUTING.md
├── LICENSE
├── README.md
├── requirements.txt
└── VERSION
```

## Installation

### Prerequisites
- **Python 3.11** or higher (standard or portable Python distribution)
- **pip** (Python package manager)

### Setup from Source

1. **Clone the repository (or download and extract the source `.zip`):**
   ```bash
   git clone https://github.com/donaldofalcao/pt-capo.git
   cd pt-capo
   ```

2. **Create and activate a local virtual environment (recommended to keep dependencies portable):**
   ```bash
   # Windows
   python -m venv venv --prompt pt-capo
   venv\Scripts\activate

   # Linux / macOS
   python3 -m venv venv --prompt pt-capo
   source venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

## Usage

### Running the Application

1. Navigate to the source directory and launch **pt-capo**:
   ```bash
   cd src
   python run.py
   ```

2. Once the server is running, open your browser and access the application at http://127.0.0.1:5000.

---

## Optional: Recompiling the Database (`.db`)

The repository already includes pre-compiled `.db` files inside `src/data/db/`. You only need the **Data Compiler** if you want to regenerate or customize the databases from scratch.

### Prerequisites

This tool uses **Hunspell 1.7.3** (licensed under GPL/LGPL/MPL) for morphological analysis. Because the binaries and dictionaries are not tracked in the main repository, download the pre-packaged `hunspell` archive from the **[GitHub Releases](https://github.com/donaldofalcao/pt-capo/releases/latest)** page and extract it inside `tools/data_compiler/`. It already includes the required directory structure (`bin/` and `dict/pt_PT/`), executables, and dictionary files:

```text
pt-capo/
└── tools/
    └── data_compiler/
        ├── data_compiler.py
        ├── lemma_db.py
        ├── rhymer_db.py
        ├── requirements.txt
        ├── sample1.txt
        ├── sample2.txt
        └── hunspell/
            ├── bin/
            │   └── analyze.exe
            └── dict/
                └── pt_PT/
                    ├── pt_PT.aff
                    ├── pt_PT.dic
                    └── license
```

*(Note: The `sample1.txt` and `sample2.txt` files included in the repository contain sample entries only and do not represent the full datasets used to build the pre-compiled `.db` files in `src/data/db/`).*

### Usage

1. Navigate to the `tools/data_compiler/` directory, install its dependencies, and launch the interactive menu:

   ```bash
   cd tools/data_compiler
   pip install -r requirements.txt
   python data_compiler.py
   ```

2. Build all databases (`lemma_finder.db` and `rhymer.db`) from the menu.
   - **Input formats:** `sample1.txt` uses tab-separated values (`form\tcgram`), while `sample2.txt` expects one word per line.
   - **Generated outputs:** Compiled SQLite databases are saved to `tools/data_compiler/db/`, and validation samples (`.txt` and `.json`) are exported to `tools/data_compiler/temp/`.

3. Move or copy the newly generated `.db` files from `tools/data_compiler/db/` into `src/data/db/` to replace the existing ones.

*(Note: The Hunspell binary and dictionary included in the Release retain all original license files inside the `hunspell/` directory).*

---

## Credits & Licenses

This project uses `stress_pt.py`, a Python module rewritten by Donaldo Falcão and included directly in this codebase. It is based on the `stress-pt` JavaScript library, which is a port of the Perl `Lingua::PT::PLN` module.

Special thanks and acknowledgments to:

- **André Santos** ([andrefs@andrefs.com](mailto:andrefs@andrefs.com)), the developer of the `stress-pt` package on [npmjs.com](https://www.npmjs.com/package/stress-pt). Their work in porting `Lingua::PT::PLN` to JavaScript served as the foundation for the Python module used in this project.
- **Alberto Manuel Brandão Simões** ([ambs@cpan.org](mailto:ambs@cpan.org)), the author of the original `Lingua::PT::PLN` module on [MetaCPAN](https://metacpan.org/author/AMBS). More about his work can be found on [AMBS](http://ambs.perl-hackers.net) and his [Blog](http://blogs.perl.org/users/alberto_simoes/).
- **Portuguese (`pt_PT`) Dictionary**: Originally created by the [Natura Project (Universidade do Minho)](https://natura.di.uminho.pt/) and sourced from [wooorm/dictionaries](https://github.com/wooorm/dictionaries). Licensed under GPL 2.0+ / LGPL 2.1+ / MPL 1.1+ (see `tools/data_compiler/hunspell/dict/pt_PT/license`).
- **Hunspell 1.7.3**: Licensed under GPL 2.0+ / LGPL 2.1+ / MPL 1.1+. Original license files are included in the `tools/data_compiler/hunspell/` directory.

## License & Attribution

This software is licensed under the [Apache License, Version 2.0](https://apache.org/licenses/LICENSE-2.0) (Apache 2.0). See the [LICENSE](./LICENSE) file for the full legal text.

You are free to use, modify, and distribute this software for any purpose, including commercial use, provided you include a copy of the license, retain any existing copyright or attribution notices, and clearly state any significant changes made to the files:

> pt-capo by **Donaldo Falcão de Figueiredo**, available at `https://github.com/donaldofalcao/pt-capo` (licensed under Apache 2.0).
