#pragma once
#include "core.h"
#include "ui_text.h"
#include "lcd_font.h"
#include <cstdio>

namespace thermo {
template<class SnapshotType,class DrawLine>
void draw_ui(const SnapshotType &s,UiLanguage lang,bool editing,int field,int currentValue,
             UiLanguage draftLanguage,bool invalid,DrawLine draw) {
    auto localizedLine=[&](int y,const char *label,uint16_t color=0xffff,int scale=1) {
        char translated[128]; std::snprintf(translated,sizeof(translated),"%s",label);
        lcd_font::decimal(translated,lang==UiLanguage::Czech); draw(y,translated,color,scale);
    };

    auto textFor=[lang](UiText key) { return ui_text(key,lang); };
    char text[96],a[12]="--.--",b[12]="--.--";
    if (!(s.self.faults & Sensor)) snprintf(a,sizeof(a),"%.2f",s.self.temperature/100.0);
    if (s.peer_fresh && !(s.peer.faults & Sensor)) snprintf(b,sizeof(b),"%.2f",s.peer.temperature/100.0);
    localizedLine(3,textFor(editing?UiText::Settings:UiText::Locked),0x07ff);
    snprintf(text,sizeof(text),"A %s C",a);localizedLine(18,text,0xffff,2);
    snprintf(text,sizeof(text),"B %s C",b);localizedLine(39,text,0xffff,2);
    snprintf(text,sizeof(text),textFor(UiText::Demand),s.self.output?"ON":"OFF",s.peer_fresh?(s.peer.output?"ON":"OFF"):"?");localizedLine(60,text,0xffe0);
    if(editing) {
        snprintf(text,sizeof(text),"%d/%d %s",field+1,11,textFor(static_cast<UiText>(field)));localizedLine(76,text,0x07ff);
        if(field==10) snprintf(text,sizeof(text),"%s",draftLanguage==UiLanguage::English?"English":"Čeština");
        else if(field<=2 || (field>=5 && field<=7)) snprintf(text,sizeof(text),"%.2f",currentValue/100.0);
        else snprintf(text,sizeof(text),"%d",currentValue);
        localizedLine(89,text,0xffff,2);
        localizedLine(113,textFor(UiText::NextSave));
    } else {
        snprintf(text,sizeof(text),"SYNC:%s HA:%s/%s",s.self.faults & ConfigPending?textFor(UiText::Pending):"OK",s.self.delivered?"OK":"--",s.peer_fresh && s.peer.delivered?"OK":"--");localizedLine(77,text);
        snprintf(text,sizeof(text),textFor(UiText::Thresholds),s.self.settings.on/100.0,(s.self.settings.on-s.self.settings.hysteresis)/100.0);localizedLine(93,text);
        if(s.self.faults & Sensor) localizedLine(109,textFor(UiText::SensorError),0xf800);
        else if(!s.peer_fresh || (s.self.faults & PeerLost)) localizedLine(109,textFor(UiText::PeerOffline),0xf800);
        else if(s.self.faults) { snprintf(text,sizeof(text),textFor(UiText::Faults),(unsigned long)s.self.faults);localizedLine(109,text,0xf800); }
        else localizedLine(109,textFor(UiText::Auto));
    }
    if(invalid) localizedLine(125,textFor(UiText::Invalid),0xf800);
    else if(s.self.faults & NotCommissioned) localizedLine(125,textFor(UiText::Uncommissioned),0xf800);
    else if(s.self.faults & HardwareChange) localizedLine(125,textFor(UiText::RestartBoth),0xf800);

}
}
