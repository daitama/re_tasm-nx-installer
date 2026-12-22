# re_tasm-nx-installer

The web installer of **[re_tasm-nx](https://github.com/daitama/re_tasm-nx)**, the unofficial Nintendo Switch port of The Amazing Spider-Man (Xbox 360). It makes
the Switch package from **your own copy** of the game, in your browser: nothing is uploaded, and this site holds no
game data.

## For players

You need:

- your Xbox 360 disc of The Amazing Spider-Man, as an `.iso` or the folder it was extracted to (`default.xex`,
  `Data/`, `Video/`); title update 2 is built into the port, so it is not needed;
- `re_tasm-nx.nro`, from the port's [releases page](https://github.com/daitama/re_tasm-nx/releases) (this site does not serve it);
- a Chromium browser (Chrome or Edge) on a PC, with a few GB of free memory. Making every shader takes a while: leave
  the tab open until the zip is written.

Then open the page, choose the NRO and the game, and press **Create re_tasm-nx.zip**. Copy the zip's `switch/` folder to
the root of the SD card, and copy your game's extracted files (`Default.xex`, `Data/`, `Video/`) to
`switch/re_tasm-nx/game_root/` and any DLC packages to `switch/re_tasm-nx/dlc/`, as they are. (A box on the page puts the
game's files and the DLC in the zip too, if you prefer one bigger download.) The zip holds:

| Path on the SD card | What it is |
|---|---|
| `switch/re_tasm-nx/re_tasm-nx.nro` | the port |
| `switch/re_tasm-nx/game_root/` | your game's files, only with the box ticked |
| `switch/re_tasm-nx/deko3d_glsl.bin` | the game's shaders, made from your `default.xex` and `Data/*.pkz` |
| `switch/re_tasm-nx/deko3d_shaders.bin`, `pipeline_list.bin` | the shaders compiled for the Switch's GPU (the box "compile" on the page), so the game starts without compile stutters |
| `switch/re_tasm-nx/cache/vfs_index_game_root.bin` | the index of `game_root/`, so the first start skips the folder scan |
| `switch/re_tasm-nx/dlc/` | your DLC packages, only with the box ticked |
| `switch/re_tasm-nx/tasm.toml` | the port's default settings |

## How it finds the shaders

The Amazing Spider-Man keeps its 13,309 shaders in three places; the release's `manifest.json` says where each is:

- **245 in `default.xex`** (the disc's): found by scanning its image, as the template does. The port runs title
  update 2's program, whose shaders are these 245 compiled again; the renderer maps their hashes to the disc's
  (`tu2_shader_hashes.inc` in the port), so the disc's are the ones it needs.
- **12,938 in the `.pkz` packages** of `Data/`: the port's `tools/tasm_shader_records.py` writes a record for each run
  of sectors that holds shaders. A sector is a zlib stream cut off at the sector's end (no final block), which the
  browser's own decompressor refuses, so `lib/pkz.js` inflates it. 50 packages are not compressed: their records are
  plain bytes (`raw`).
- **126 in the DLC packages**: built into the NRO (`renut_release_shaders.py --keep`), as the shaders a game makes at
  run time would be.

## Compressed shader files

`game.json` `"compress_shaders"`: `deko3d_glsl.bin` and `deko3d_shaders.bin` are zstd frames made against a dictionary
stored in each file, about 78 MB together instead of 841 MB. The page makes the dictionaries itself from the player's
own shaders (`lib/zstd.js`, `dictOf` / `sampleDict`): a ready-made one in `release/` would be pieces of the game's
shaders, which this site must not hold. The NRO reads both forms.

## Making a release

From the port's tree ([re_tasm-nx](https://github.com/daitama/re_tasm-nx)), with the game extracted to `../game/disc`:

1. `py -3.14 tools/tasm_shader_records.py --data ../game/disc/Data --dump out/renut_shader_dump --image <installer>/out/disc_image.bin --out out/tasm_shader_records.json`
   (`out/disc_image.bin`: `node tools/disc_image_node.mjs <game>/Default.xex out/disc_image.bin` here, the disc's image as
   the page decodes it).
2. `py -3.14 tools/renut_release_shaders.py --keep out/tasm_shader_records.json`, then `tools\build_switch_installer.bat`
   (the NRO without the game's shaders: `app/out/switch-installer/renut.nro`).
3. Here: `py -3.14 tools/sync_from_base.py --base <port>` (the port's shader passes), then

   ```bash
   py -3.14 tools/make_release.py --port <port> --nro <port>/app/out/switch-installer/renut.nro --game <game> --image out/disc_image.bin --records <port>/out/tasm_shader_records.json --pipeline-list <a console's pipeline_list.bin> --file <port>/out/final_sd/switch/re_tasm-nx/tasm.toml:tasm.toml --version <version>
   ```

4. Check it: `node test/full_node.mjs <game> out/test.zip --native-glsl=<port>/out/deko3d_shaders/glsl_opt` and
   `python test/check_zip.py out/test.zip <game>` (with `--with-game` on `full_node.mjs`, the zip as a player who ticks the box gets it). The zip is game data: never commit or share it.
5. Commit `release/` (never `release/*.nro`: the NRO carries title update 2 and goes only to the port's releases
   page), then `python test/check_release.py`.

The template's own guide (codings, options, tests, local server) is [docs/renut_nx_ultimate_installer.md](docs/renut_nx_ultimate_installer.md).

## License

GPL-3.0 (see [LICENSE](LICENSE)). Third-party components are listed in [NOTICES.md](NOTICES.md).

The Amazing Spider-Man is a trademark of Marvel and Activision. This is an unofficial fan project, not affiliated with
or endorsed by Activision, Marvel, Beenox, Microsoft or Nintendo.
