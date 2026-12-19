#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p build/cache dist
out=$(mktemp -d "$PWD/build/work.XXXXXX")
mkdir "$out/app"
cp app/{JDF.ico,jdf_translator.py,main.pyw} "$out/app/"
cp -r installer/. "$out/"
cd build/cache
test -f py.tar.gz || curl -fL 'https://github.com/astral-sh/python-build-standalone/releases/download/20261215/cpython-3.12.16%2B20261215-x86_64-pc-windows-msvc-install_only.tar.gz' -o py.tar.gz
wheel=keyboard-0.13.5-py3-none-any.whl
test -f "$wheel" || python3 -m pip download --only-binary=:all: --no-deps keyboard==0.13.5
echo 'b5bd28026facbca690b9bd546d98e638a1fa9351298de0896f0d31073c4e7a81  py.tar.gz' | sha256sum -c -
echo "8e9c2422f1217e0bd84489b9ecd361027cc78415828f4fe4f88dd4acd587947b  $wheel" | sha256sum -c -
tar -xzf py.tar.gz -C "$out"
cd "$out"
mkdir app/runtime
cp -r python/{*.dll,pythonw.exe,LICENSE.txt,Lib,DLLs,tcl} app/runtime/
rm -rf app/runtime/Lib/{site-packages,ensurepip,idlelib,test} app/runtime/DLLs/*.pdb
unzip -qo "../cache/$wheel" -d app/runtime/Lib/site-packages
python3 - <<'PY'
from pathlib import Path
Path('logo.h').write_text('static const unsigned char pixels[]={'+','.join(map(str,Path('logo.bin').read_bytes()))+'};\n')
PY
zig cc -target x86-windows-gnu -Os -shared music.c -o Skin.dll -luser32 -lgdi32 -lwinmm
makensis -V2 music-launch.nsi
python3 - <<'PY' > remove.nsh
import pathlib
for f in sorted(pathlib.Path("app").rglob("*"),reverse=True):
 print('Delete' if f.is_file() else 'RMDir','"$INSTDIR\\'+str(f.relative_to('app')).replace('/','\\')+'"')
PY
sed -i 's|OutFile "../JDF_|OutFile "JDF_|' music.nsi
makensis -V2 music.nsi
cp JDF_Translator_Music_Setup_x64.exe ../../dist/
