#!/bin/bash
# blender_setup.sh [DIR] : pcb2blender's exporter (as a package) and importer (as a Blender extension), and a studio HDRI, into DIR
# (default ~/pcb2blender). Needs BLENDER pointing at Blender 5.1 or newer.
set -euo pipefail
RELEASE=v2.17.5-k9.0-b5.1
EXPORTER_ZIP=pcb2blender_exporter_v2-17-5_k9-0.zip
IMPORTER_ZIP=pcb2blender_importer_v2-17-5_b5-1.zip
HDRI_URL=https://dl.polyhaven.org/file/ph-assets/HDRIs/exr/2k/studio_small_09_2k.exr
dir=${1:-$HOME/pcb2blender}
blender=${BLENDER:?set BLENDER to Blender 5.1 or newer}
mkdir -p "$dir/release" "$dir/hdri"
cd "$dir/release"
for f in $EXPORTER_ZIP $IMPORTER_ZIP; do
  [ -s "$f" ] || curl -fsSL -o "$f" "https://github.com/30350n/pcb2blender/releases/download/$RELEASE/$f"
  curl -fsSL -o "$f.sha256" "https://github.com/30350n/pcb2blender/releases/download/$RELEASE/$f.sha256"
  echo "$(cut -c1-64 "$f.sha256")  $f" | sha256sum -c -
done
# the exporter is a KiCad action plugin; headless use needs only export.py and pcb3d.py, without its wx user interface
rm -rf "$dir/exporter" && mkdir -p "$dir/exporter"
unzip -oq $EXPORTER_ZIP "plugins/*" -d "$dir/exporter"
mv "$dir/exporter/plugins" "$dir/exporter/pcb2blender_exporter"
printf '# headless: the action plugin and its wx dialog are not loaded\n' > "$dir/exporter/pcb2blender_exporter/__init__.py"
# the importer caps Blender below 5.2; it runs unchanged on 5.2, so the cap is raised before installing
python3 - "$IMPORTER_ZIP" "${IMPORTER_ZIP%.zip}_uncapped.zip" <<'PY'
import sys, zipfile
with zipfile.ZipFile(sys.argv[1]) as a, zipfile.ZipFile(sys.argv[2], 'w', zipfile.ZIP_DEFLATED) as b:
    for item in a.infolist():
        data = a.read(item.filename)
        if item.filename == 'blender_manifest.toml':
            data = data.replace(b'blender_version_max = "5.2.0"', b'blender_version_max = "6.0.0"')
        b.writestr(item, data)
PY
"$blender" -b --command extension install-file -r user_default -e "$dir/release/${IMPORTER_ZIP%.zip}_uncapped.zip"
[ -s "$dir/hdri/studio_small_09_2k.exr" ] || curl -fsSL -o "$dir/hdri/studio_small_09_2k.exr" "$HDRI_URL"
echo "pcb2blender ready in $dir"
