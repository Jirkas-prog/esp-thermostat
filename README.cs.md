# ESP Thermostat

[Project catalog](https://github.com/Jirkas-prog/Jirkas-prog/blob/main/catalog.md) · [Home Assistant and Zigbee2MQTT](home-assistant/README.md)

Experimental redundant stove thermostat, source version **0.1.1**. Two controllers use separate DS18B20 probes and exchange status over UART. Unit A reports through Wi-Fi/MQTT; unit B uses Zigbee. This is separate from [ESP Thermostat Solo](https://github.com/Jirkas-prog/esp-thermostat-solo), which has one controller and two probes.

![LCD simulation in Czech and English](docs/previews/lcd-languages.png)

Actual LCD renderer with synthetic readings. See the [wiring diagram](docs/ZAPOJENI.svg) and [pin descriptions](docs/ZAPOJENI.md).

| Build profile | Board | Role |
| --- | --- | --- |
| `tdisplay` | Original LILYGO / TTGO T-Display, ESP32, ST7789 135 × 240 | Unit A, LCD and touch keypad |
| `c3` | Espressif ESP32-C3-DevKitM-1 | Alternative unit A, no integrated LCD/keypad |
| `c6` | Seeed Studio XIAO ESP32-C6 | Unit B, Zigbee |

The T-Display S3 is not compatible with this pin profile. Keep the two units' settings and wiring separate from Solo.

<a id="sestavení-a-nastavení"></a>
## Build and setup

Use ESP-IDF **5.3.1** with its matching compiler/Python environment. On Windows, the scripts also expect PowerShell 7; host tests require Visual Studio C++ Build Tools, Node.js, and Python with PyYAML. `tools/build.ps1` accepts `-IdfPath`, `-ToolsPath`, `-PythonEnv` and `-StageRoot` for other installations. Builds use a project-local staging directory and do not upload anything.

```powershell
./tools/test.ps1
./tools/build.ps1 -Board tdisplay
./tools/build.ps1 -Board c3
./tools/build.ps1 -Board c6
python tools/verify_release.py
```

Local outputs are under `releases/0.1.1/<profile>/`; they are not downloadable prebuilt releases. This repository distributes source and installation instructions. Inspect `firmware/main/board.h`, the wiring diagram and `firmware/sdkconfig.defaults*` before connecting hardware. Configure credentials only locally; do not commit them. MQTT identifiers and protocol values are not translated.

First installation uses the matching locally built factory image and the correct target chip. `factory.bin` starts at address `0x0` and overwrites NVS, including settings and probe binding. A bench update with the unchanged partition table writes only `esp_termostat.bin` at `0x10000`; retain NVS. Choose and verify the serial port yourself. C3 and C6 images cannot be exchanged.

Before commissioning, independently verify probe identity, readings, relay polarity, peer-loss behaviour and physical protections. The default NC relay profile requests circulation on faults and before commissioning. No firmware can guarantee circulation through failed power, wiring, relays or a failed pump. This version has not been installed on hardware as part of the current validation.

## Language

Hold the keypad lock for two seconds to enter settings. Use the lock key to reach **11/11 Language / Jazyk**, choose with −/+, then Save. A console command `{"language":"cs"}` or `{"language":"en"}` also selects the language. The default is Czech. The choice survives restart in its own NVS namespace; it does not change control thresholds, calibration, revision or the peer's language. Display text supports Czech accents and uses a decimal comma in Czech, a point in English.

## Recovery and removal

Keep the last working source/build and record settings before maintenance. Recover on an isolated bench with a known matching application image and the original partition table. Do not erase NVS unless deliberately returning to initial setup. A full factory write requires repeating probe binding, calibration and commissioning. Before removing the controller or its firmware, restore an independently functioning pump-control arrangement. There is no certified safety or unattended update claim.

## Validation and terms

[VALIDATION.md](VALIDATION.md) distinguishes host tests, cross-compilation and hardware work. [CHANGELOG.md](CHANGELOG.md) records the source update. No project-wide licence has been declared for the original firmware; see [NOTICE.md](NOTICE.md) for existing third-party terms. Experimental software is not a certified heating-system protection.

[Profile](https://github.com/Jirkas-prog) · [ESP32 projects](https://github.com/Jirkas-prog/Jirkas-prog/blob/main/esp32.md) · [Solo](https://github.com/Jirkas-prog/esp-thermostat-solo)
