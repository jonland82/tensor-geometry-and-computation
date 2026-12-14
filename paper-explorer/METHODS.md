# Paper Explorer

Open `index.html` directly or serve the repository root and visit `/paper-explorer/`. With project-based GitHub Pages the path is `/<repository>/paper-explorer/`. Keep the folder alongside `manuscripts/` for the local PDF links. There is no server API, build step or package install for readers.

## Map and data

- `papers.js` holds the seven paper records in manuscript order. Each links to a PDF by relative path. The first record uses the extended manuscript.
- `literature.js` holds the outside works and editorial descriptions of each pair. Every dashed arrow comes from a manuscript's bibliography, including datasets. Arrows point to the cited work. The semantic comparison does not imply that a citation exists.
- `map.js` projects a 3D point cloud onto a canvas and positions HTML buttons over it. Coordinates were arranged by topic and adjusted for legibility. Depth, orbital rings and node size carry no score. The filters affect the map. The matrix always includes every manuscript.
- `scores.js` holds pairwise cosine similarities rounded to four decimals. The interface displays two decimals. The default map shows solid edges starting at 0.53. This is a display choice, not a statistical cutoff. No outside works have similarity scores.
- `math.js` contains SVG rendered by [MathJax](https://www.mathjax.org/) from the TeX in the paper records. Readers can copy the source expression for each equation.

## Optional maintenance

To refresh the scores from the seven TeX files, install PyTorch and Transformers, then run `python similarity.py` in this directory. The script strips common LaTeX markup, displayed formulas, references and some environments using regular expressions. It encodes 220-token passages with [all-MiniLM-L6-v2](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2) at a pinned revision. It normalizes the mean-pooled passage vectors, averages them with token-count weights, normalizes the document vectors and takes dot products. This is an approximation based on prose. Similar vocabulary can raise a score even when two papers use different models.

To change an equation, edit its TeX in `papers.js`, install Python Playwright and run `python render_math.py --channel msedge` with Edge installed, or install Playwright Chromium and omit the channel. This authoring step loads MathJax 3.2.2 from jsDelivr. The reader's browser uses the checked-in SVG without that connection.

Opening a paper sets the URL fragment, for example `#3` or `#openai`. These links work without a custom routing rule.
