# re_tasm-nx-installer

The web installer of **[re_tasm-nx](https://github.com/daitama/re_tasm-nx)**, the unofficial Nintendo Switch port of The Amazing Spider-Man (Xbox 360). It is
the recommended way to install the port, though the port also plays without it. It compiles the port's shaders for the Switch ahead of time, in your browser, so the game
stutters much less while it meets them: nothing is uploaded, and this site holds no game data.

## For players

You need a Chromium browser (Chrome or Edge) on a PC, with a few GB of free memory. It takes some minutes: leave the tab open
until the zip is written.

1. Open the page and choose your game: the disc image (`.iso`) or the folder it was extracted to.
   Its files go in the zip, about 7 GB. If they are already on the SD card, untick the box: the page then needs no file.
2. Optional: add the DLC. The page takes Xbox 360 packages (one file each, a long name without an extension) as they are
   or inside a `.zip`, and lists which of the four packs it found.
3. Optional: add frame generation (LSFG). Choose the `Lossless.dll` of your own copy of Lossless Scaling (the Windows app
   on Steam): the page makes the shaders from it in about a minute. The DLL is not uploaded and not put in the zip.
   If the port is on your SD card already, **Download only the LSFG files** gives a small zip with just those.
4. Press **Create re_tasm-nx.zip**. The page adds the latest version of the port by itself; pick an older one in
   **Port version** if you want it.
5. Copy the zip's `switch/` folder to the root of the SD card.

Frame generation starts switched off. In the game, hold A+B+X+Y+L+R for the port's menu, set **Framerate cap** to **Off**
and **Frame generation (LSFG)** to **30 x2**, then close the menu. (Only version 1.0.0 needs the cap off.)

Without the game's files in the zip, copy them (`Default.xex`, `Data/`, `Video/`, `nxeart`) to `switch/re_tasm-nx/game_root/` and
any DLC packages to `switch/re_tasm-nx/dlc/`, as they are (out of their zips: the port reads packages only). The zip holds:

| Path on the SD card | What it is |
|---|---|
| `switch/re_tasm-nx/re_tasm-nx.nro` | the port |
| `switch/re_tasm-nx/deko3d_shaders.bin`, `pipeline_list.bin` | the shaders compiled for the Switch's GPU |
| `switch/re_tasm-nx/cache/vfs_index_game_root.bin` | the index of `game_root/`, so the first start skips the folder scan |
| `switch/re_tasm-nx/tasm.toml` | the port's default settings |
| `switch/re_tasm-nx/lsfg/` | the frame generation shaders, only when you chose a `Lossless.dll` |
| `switch/re_tasm-nx/game_root/`, `dlc/` | your game's files and DLC packages, unless the box is unticked |

## Where the shaders come from

The release NRO carries the GLSL of all 13,309 shaders, compressed against a zstd dictionary. `lib/nro.js` finds that
package in the file and `lib/unzstd.js` unpacks it (`game.json` `"shaders_from_nro"`). They are the texts the console
compiles, so the cache's keys are the console's. The NRO itself is checked against the manifest's SHA-256 first.

Without `"shaders_from_nro"`, the page makes the GLSL from the player's own disc instead (`lib/sources.js`,
`lib/chain.js`), for an NRO without the game's shaders. It takes about 50 minutes more.

## Where the NRO comes from

`release/manifest.json` lists the port's versions the page offers (`"versions"`, newest first). A web page may not read the
files of a GitHub release, so `.github/workflows/pages.yml` publishes the site: for each version it takes the NRO from the
port's release `v<version>`, checks its SHA-256 and puts it in the published site as `nro/<version>/re_tasm-nx.nro`
(`game.json` `"nro_url"`), never in git. The repository's Settings -> Pages -> Source must be **GitHub Actions**.

A version without its release, or with another NRO in it, is left out, and the page does not offer it. So publish the
port's release first, then push the new manifest; the other way round, run the workflow again after the release (Actions
-> Pages -> Run workflow). With no version at all the site works too, and the page asks the player for the file.

## Compressed shader files

`game.json` `"compress_shaders"`: `deko3d_shaders.bin` is made of zstd frames against a dictionary stored in the file,
about a tenth of the size. The page makes the dictionary itself from the shaders it compiles (`lib/zstd.js`,
`sampleDict`): a ready-made one in `release/` would be pieces of the game's shaders, which this site must not hold.

## Adding a version

For a new NRO with the same shaders, which is the usual case:

```bash
py -3.14 tools/add_version.py --nro <the released NRO> --version <version>
```

It compares the NRO's shaders with those of `release/re_tasm-nx.nro` and stops if they differ. The four newest versions
stay in the list: each NRO is 172 MB, and GitHub Pages allows 1 GB. Commit `release/manifest.json`.

## Making a release for new shaders

From the port's tree ([re_tasm-nx](https://github.com/daitama/re_tasm-nx)), with the game extracted to `../game/disc`:

1. `tools\build_switch_release.bat` (the NRO with the shaders: `app/out/switch-release/renut.nro`).
2. Here:

   ```bash
   py -3.14 tools/make_release.py --port <port> --nro <port>/app/out/switch-release/renut.nro --game <game> --pipeline-list <a console's pipeline_list.bin> --file <port>/out/final_sd/switch/re_tasm-nx/tasm.toml:tasm.toml --version <version>
   ```

3. Check it: `node test/nro_shaders_node.mjs release/re_tasm-nx.nro <port>/out/deko3d_shaders/glsl_opt`, then
   `node test/full_node.mjs none out/test.zip` (as a player with only the NRO) and, against a cache the console or the
   port's tools made with the same NRO, `node test/cache_compare_node.mjs <new deko3d_shaders.bin> <known one>`. The zip
   holds game data: never commit or share it.
4. Commit `release/` (never `release/*.nro`: it goes only to the port's releases page), then
   `python test/check_release.py`.

The template's own guide (codings, options, tests, local server) is [docs/renut_nx_ultimate_installer.md](docs/renut_nx_ultimate_installer.md).

## License

GPL-3.0 (see [LICENSE](LICENSE)). Third-party components are listed in [NOTICES.md](NOTICES.md).
The game's cover image (`icon.png`) belongs to its owners and is not under this license.

The Amazing Spider-Man is a trademark of Marvel and Activision. This is an unofficial fan project, not affiliated with
or endorsed by Activision, Marvel, Beenox, Microsoft or Nintendo.
