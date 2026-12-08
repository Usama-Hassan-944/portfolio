# Usama Hassan · Cinematic portfolio

Static HTML, no runtime framework. Rebuild with Python 3:

```sh
python _source/cinematic/build.py
```

The committed root is the deployed output. The renderer is in `_source/cinematic/` and regenerates root pages when run there. The source data tracks identity, project notes, technologies and links; the media inventory records original gameplay and artwork availability. Production video integrates full original public footage in native players from the preserved legacy commit, using a video MIME CDN first and the immutable GitHub raw object as a fallback. Original résumé URLs and prior project detail paths are preserved.

Rollback: `rollback/editorial-2026-12-08` at `c6939923b4db9493ea92a40e619f14e912e9140e`. Revert the cinematic release on main (do not force-push) to restore the editorial version.
