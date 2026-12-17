# Validation — 0.1.1

Date: 2026-12-17. This is a source update, not a prebuilt binary release. All data used in previews and tests is synthetic.

## Tests completed

- `tools/test.ps1`: control tests including 10,000 fault-on cases, Zigbee converter compatibility, bilingual LCD layout/format/glyph checks, and language persistence tests passed.
- The real language storage implementation was tested with an in-memory NVS substitute: fresh and migrated profiles, Czech → English → restart → Czech, corrupt/missing values and read/write/commit failures. Language storage is separate from controller settings and revisions.
- LCD simulations cover the lock, manual operation, invalid probe and missing peer in both languages; the actual renderer produced the documented preview.
- ESP-IDF 5.3.1 cross-compilation and packaging succeeded for all three targets. `tools/verify_release.py` passed: image/chip identity, partitions, SHA-256, source/staging identity, HA YAML and SVG checks.
- Regulation, probe and relay implementation files and partition tables are unchanged by this update.

## Memory and image sizes

| Target | Application bytes | Static memory used | Linker space remaining |
| --- | ---: | --- | --- |
| Original T-Display / ESP32 | 945,904 | DRAM 36,284 B; IRAM 100,362 B | DRAM 144,452 B; IRAM 30,710 B |
| ESP32-C3 | 946,720 | DIRAM 108,672 B | DIRAM 212,624 B |
| ESP32-C6 | 609,648 | DIRAM 87,252 B | DIRAM 364,860 B |

Linker space is **not** measured free heap. The T-Display retains its existing 64,800-byte framebuffer; task stacks, network allocations and fragmentation also consume runtime RAM. The UTF-8 glyph lookup adds no second framebuffer. Runtime heap and long-duration stability were not measured.

## Locally built application SHA-256

These identify the locally verified images, not public downloadable packages or reproducibility guarantees.

- `tdisplay/esp_termostat.bin`: `0819ad06ab472c220d83b2f8db2c7bfcafa4fba610e0881cdb696a47e7b73725`
- `c3/esp_termostat.bin`: `f2318848932aac6ee826bebf0738c2009b26b36e92ad7a70c1b8de3576a4e8c4`
- `c6/esp_termostat.bin`: `4209da6110c9f16600b9bb28a287b3cd945a136a072de555a903d8dfce7c27e4`

## Scope and limits

Host tests ran on Windows with MSVC 2022 and Node.js; builds used the ESP-IDF 5.3.1 toolchain. The installed SDK reports a dirty working tree (an unused Bluetooth submodule and example-script file types); Bluetooth is disabled in these configurations. No product control source was taken from those changes.

No board was flashed, no physical probe/relay was tested, and no live HA installation was changed. NVS tests simulate persistence and migration; they do not prove physical flash endurance, electrical safety or pump operation. Review the recovery instructions in both READMEs before commissioning. There are no signed firmware assets or binary release attachments for this source-only channel.
