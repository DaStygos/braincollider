# TikZJax static runtime

These files are vendored from `@rod2ik/tikzjax` 1.6.0. The package license is in `LICENSE`.

`tex.wasm.gz`, `core.dump.gz`, and the compressed files in `tex_files/` are stored with a `.data` suffix. WhiteNoise treats a `.gz` suffix as an HTTP content-encoding variant and transparently decompresses it, while TikZJax expects to receive the gzip bytes and inflate them itself. The asset paths and TeX package resolver in `run-tex.js` and `run-tex.min.js` match these filenames.
