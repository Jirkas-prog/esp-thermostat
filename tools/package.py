"""Package already compiled IDF images without touching a connected board."""
import hashlib
import json
from pathlib import Path
import shutil
import sys

out, board, target = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
root = Path(__file__).resolve().parents[1]
release = root / 'releases' / '0.1.1' / board
release.mkdir(parents=True, exist_ok=True)
meta = json.loads((out / 'flasher_args.json').read_text())
factory = bytearray(b'\xff' * max(int(a, 0) + (out / p).stat().st_size for a, p in meta['flash_files'].items()))
for address, source in meta['flash_files'].items():
    data = (out / source).read_bytes()
    start = int(address, 0)
    factory[start:start+len(data)] = data
    shutil.copy2(out / source, release / Path(source).name)
(release / 'factory.bin').write_bytes(factory)
shutil.copy2(out / 'dependencies.lock', release / 'dependencies.lock')
manifest = {'version': '0.1.1', 'board': board, 'chip': target, 'flash_size': '4MB',
            'factory_offset': '0x0', 'status': 'BENCH ONLY - physical commissioning required',
            'sha256': {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in release.glob('*.bin')}}
manifest['source_sha256'] = {str(p.relative_to(root)).replace('\\', '/'): hashlib.sha256(p.read_bytes()).hexdigest()
                           for base in (root / 'common', root / 'firmware') for p in base.rglob('*')
                           if p.is_file() and ('managed_components' not in p.parts) and p.name not in ('sdkconfig', 'sdkconfig.old')}
(release / 'manifest.json').write_text(json.dumps(manifest, indent=2)+'\n')
(release / 'CTI-ME.txt').write_text(
    f'ESP Thermostat 0.1.1 / {board} / {target}\n'
    'Experimental firmware for bench testing. Before connecting it to a stove, read these files in the source repository.\n'
    '  README.md - setup and commissioning requirements\n'
    '  docs/ZAPOJENI.md - wiring, relay ratings and independent protection\n'
    'The default driver uses an active-HIGH MOSFET, a monostable 5 V relay and the NC contact.\n'
    'Until commissioning is complete, the pump request stays ON. Wi-Fi has no preset configuration.\n'
    'This package has not been flashed or verified on a physical board.\n'
    'Use factory.bin only for the first installation. It overwrites NVS, erasing settings and the probe binding.\n'
    'For a bench update with the same partition layout, write esp_termostat.bin at 0x10000.\n'
    'Before running the first-install command, identify the correct COM port and verify the target chip.\n'
    'Never use an image intended for another chip. Replace COMx with the verified port.\n'
    f'USB: python -m esptool --chip {target} --port COMx write_flash 0x0 factory.bin\n', encoding='utf-8')
print(f'Packaged {release}')
