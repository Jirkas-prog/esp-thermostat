#pragma once
#include <cstdint>
#include <cstring>

namespace thermo {
enum class UiLanguage : uint8_t { English = 0, Czech = 1 };
inline bool parse_ui_language(const char *code, UiLanguage &language) {
    if (code && !std::strcmp(code, "en")) { language=UiLanguage::English; return true; }
    if (code && !std::strcmp(code, "cs")) { language=UiLanguage::Czech; return true; }
    return false;
}
inline const char *language_code(UiLanguage language) { return language==UiLanguage::English ? "en" : "cs"; }
enum class UiText {
    On, Hysteresis, Emergency, MinimumRun, ManualRun, Difference, CalibrationA,
    CalibrationB, Relay, Pulse, Language, Settings, Locked, Demand, NextSave,
    Pending, Thresholds, Faults, Auto, Invalid, Uncommissioned, RestartBoth, SensorError, PeerOffline, Count
};
// UTF-8 labels; the display font supports Czech accents. At most 29 columns.
inline constexpr const char *UiLabels[][2] = {
    {"Switch on C", "Zapnout C"}, {"Hysteresis C", "Hystereze C"},
    {"Emergency C", "Havarijní C"}, {"Min. run s", "Min. běh s"},
    {"Manual run s", "Ruční běh s"}, {"Probe difference C", "Rozdíl čidel C"},
    {"Calibration A C", "Kalibrace A C"}, {"Calibration B C", "Kalibrace B C"},
    {"Relay 0NC 1NO 2LAT", "Relé 0NC 1NO 2LAT"}, {"Pulse ms", "Impulz ms"},
    {"Language / Jazyk", "Jazyk / Language"},
    {"THERMOSTAT / SETTINGS", "TERMOSTAT / NASTAVENÍ"},
    {"THERMOSTAT / LOCKED", "TERMOSTAT / ZAMČENO"},
    {"DEMAND A:%s B:%s", "POŽADAVEK A:%s B:%s"},
    {"Lock=next  Save=confirm", "Zámek=další Uložit=potvrdit"},
    {"WAIT", "ČEKÁ"}, {"ON %.1f OFF %.1f C", "ZAP %.1f VYP %.1f C"},
    {"FAULTS 0x%04lX", "ZÁVADY 0x%04lX"},
    {"AUTO / hold SAVE = pump", "AUTO / držet ULOŽIT = oběh"},
    {"INVALID / UNAVAILABLE", "NEPLATNÉ / NEDOSTUPNÉ"},
    {"NOT COMMISSIONED", "NEUVEDENO DO PROVOZU"},
    {"RELAY: RESTART BOTH NODES", "RELÉ: NUTNÝ RESTART OBOU"},
    {"PROBE ERROR", "CHYBA ČIDLA"},
    {"PEER UNIT OFFLINE", "DRUHÁ JEDNOTKA CHYBÍ"}
};
static_assert(sizeof(UiLabels)/sizeof(UiLabels[0])==static_cast<unsigned>(UiText::Count));
inline const char *ui_text(UiText text, UiLanguage language) {
    const auto index=static_cast<unsigned>(text);
    return index<static_cast<unsigned>(UiText::Count) ? UiLabels[index][language==UiLanguage::English ? 0 : 1] : "";
}
}
