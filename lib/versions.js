// tasm-nx-installer (2026-12-24, the user: "fitur pemilih versi nro di web installer"): the port's versions this page can
// package. release/manifest.json's "versions" (tools/add_version.py), newest first: [{ version, nro_sha256, nro_size }]. All
// share the builds' other fields (the game's files, the shaders, release/'s files); a version that differs in one names it.
export function versionsOf(manifest) {
  const [build] = manifest.builds;
  return manifest.versions?.length ? manifest.versions
    : [{ version: manifest.version, nro_sha256: build.nro_sha256, nro_size: build.nro_size }];
}

// The manifest as that version's own (without one: the newest's).
export function manifestFor(manifest, version) {
  const found = version ? versionsOf(manifest).find((v) => v.version === version) : versionsOf(manifest)[0];
  if (!found) throw new Error(`version ${version} is not one this installer has`);
  const { version: name, ...own } = found;
  return { ...manifest, version: name, builds: manifest.builds.map((b) => ({ ...b, ...own })) };
}
