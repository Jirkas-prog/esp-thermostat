# ESP Termostat

Experimentální redundantní termostat: dvě jednotky, DS18B20, UART a Wi-Fi/MQTT nebo Zigbee.

![Simulace LCD v češtině a angličtině](docs/previews/lcd-languages.png)

_Skutečné vykreslování LCD se smyšlenými hodnotami. Elektrické připojení popisuje [schéma zapojení](docs/ZAPOJENI.svg)._

[Úplný katalog projektů](https://github.com/Jirkas-prog/Jirkas-prog/blob/main/catalog.cs.md)

## Sestavení a nastavení

ESP-IDF 5.3.1; profily jsou ve firmware/sdkconfig.defaults*. Host testy: tools/test.ps1. Jde o vývojovou verzi pro ověření na stole, nikoli certifikovanou ochranu topného systému. Před připojením výkonové části ověřte elektrické zapojení a nezávislé ochrany.

## Obsah repozitáře

Zdrojové kódy, konfigurace sestavení a dostupné testy. Soukromé přístupy, záznamy instalací, zálohy zařízení a dříve sestavené binární soubory sem nepatří. Příklady vyplňte vlastními údaji až místně.

Původní zdrojový snímek byl uložen 1. 11. 2026; aktuální změny uvádí [CHANGELOG.md](CHANGELOG.md). Stav konkrétních kontrol je uveden v `VALIDATION.md`; nahrání zdrojů neznamená nové ověření na fyzickém zařízení.

## Další projekty

[Přehled projektů Jirkas-prog](https://github.com/Jirkas-prog) · [Home Assistant doplňky](https://github.com/Jirkas-prog/home-assistant-addons)

## Jazyk a aktuální verze

[English](README.md) · Verze zdrojů **0.1.1**. Aktuální výsledky sestavení a simulací jsou v [VALIDATION.md](VALIDATION.md).

Jazyk LCD vyberte po odemčení v položce 11/11 a potvrďte tlačítkem Uložit. Příkaz konzole `{"language":"cs"}` nebo `{"language":"en"}` funguje i na deskách bez displeje. Jazyk je místní, uložený odděleně od regulace a neposílá se druhé jednotce.

Sestavení: `./tools/build.ps1 -Board tdisplay` (nebo `c3`, `c6`). Testy: `./tools/test.ps1`. Závislosti a postup prvního nahrání i obnovy popisuje [anglický návod](README.md#build-and-setup).

## Instalace, aktualizace a obnova

Jednotka A může být původní LILYGO / TTGO T-Display (ESP32, ST7789 135 × 240) nebo ESP32-C3-DevKitM-1 bez integrovaného displeje. Jednotka B používá Seeed Studio XIAO ESP32-C6 a Zigbee. T-Display S3 vyžaduje jiný profil. Nastavení ani topologii nezaměňujte s [variantou Solo](https://github.com/Jirkas-prog/esp-termostat-solo/blob/main/README.cs.md).

Na Windows potřebujete PowerShell 7, ESP-IDF 5.3.1 s odpovídajícím kompilátorem/Pythonem; pro testy Visual Studio C++ Build Tools, Node.js a PyYAML. Cesty sestavení lze určit parametry `-IdfPath`, `-ToolsPath`, `-PythonEnv`, `-StageRoot`. Výstupy vznikají pod `releases/0.1.1/<profil>/`; sestavení nic nenahrává. Kontrolu obrazů provede `python tools/verify_release.py`.

První instalace používá odpovídající `factory.bin` na adrese `0x0` a přepíše i NVS, kalibrace a vazbu sondy. Aktualizace stejné tabulky oddílů na odděleném stole zapisuje pouze `esp_termostat.bin` na `0x10000`. Ověřte správný čip i port; obrazy C3 a C6 nelze zaměnit. Přístupy nastavujte pouze místně. Před uvedením do provozu ověřte sondy, polaritu relé, výpadek druhé jednotky a fyzické ochrany.

Uchovejte předchozí funkční sestavení a záznam nastavení. Obnovu proveďte na odděleném stole se správným obrazem a původní tabulkou oddílů; NVS nemažte, pokud nechcete úplné nové nastavení. Tovární zápis vyžaduje znovu provést vazbu sond, kalibraci a uvedení do provozu. Před odstraněním řídicí jednotky obnovte nezávislé funkční ovládání čerpadla. Tento kanál poskytuje zdroje, nikoli předem sestavené balíčky.

## Podmínky použití

Experimentální projekt vyžaduje samostatné mechanické a elektrické ochrany topení. Veřejný zdroj není certifikace ani záruka spolehlivosti. Tento repozitář zatím neurčuje společnou licenci vlastního kódu; zveřejnění samo neuděluje obecné oprávnění k dalšímu šíření. Licence použitých ikon a fontu najdete v [NOTICE.md](NOTICE.md).
