# Usama Hassan · Cinematic portfolio

Static HTML, no runtime framework. Rebuild with Python 3:

```sh
python _source/cinematic/build.py
```

The committed root is the deployed output. The renderer is in `_source/cinematic/` and regenerates root pages when run there. The source data tracks identity, project notes, technologies and links; the media inventory records original gameplay and artwork availability. Full-length gameplay is hosted in this repository and embedded in native players. Original résumé URLs and prior project detail paths are preserved.



## Application-ready release

The original design is unchanged. The homepage reel and the Nexus, Animalia, and Maze feature clips use browser-ready files under `media/`. `_source/cinematic/publish-media.json` records only published files and their captions. **Do not add a narrated Nexus source or a link to private footage.** Every Nexus release clip and the reel are video-only H.264 MP4s. The other full-length players use browser-ready files from the same recordings. Rollback checkpoint: `rollback/cinematic-v1` (previous creative release); re-apply the silent Nexus policy before re-publishing a rollback.

## Portfolio polish
The searchable, server-rendered Expertise page is generated from `_source/cinematic/expertise.json`. It presents a focused public selection of skills; the complete verification record is kept separately and is not published here. The original profile photograph is processed locally; the page makes no requests to LinkedIn for the image. Unity, Meta, Firebase and Git marks are local [Simple Icons 14.15.0](https://github.com/simple-icons/simple-icons/tree/14.15.0) assets; trademarks belong to their respective owners.
