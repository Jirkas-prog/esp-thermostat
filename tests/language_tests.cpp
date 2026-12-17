#include "ui_text.h"
#include "ui_screen.h"
#include <vector>
#include <cassert>
#include <cstdio>
#include <string>
#include <cstdlib>
#undef assert
#define assert(condition) do { if (!(condition)) { std::fprintf(stderr,"FAIL line %d: %s\n",__LINE__,#condition); std::exit(1); } } while (0)
using namespace thermo;
static std::string formats(const char *text) {
    std::string out;
    while (*text) {
        if (*text++!='%') continue;
        out+='%';
        while (*text) { char c=*text++; out+=c; if (std::strchr("sdXf",c)) break; }
    }
    return out;
}
int main(int argc,char **argv) {
    assert(argc==2);
    UiLanguage chosen=UiLanguage::Czech;
    assert(parse_ui_language("en",chosen) && chosen==UiLanguage::English);
    assert(!parse_ui_language("cz",chosen) && chosen==UiLanguage::English);
    assert(!parse_ui_language(nullptr,chosen) && chosen==UiLanguage::English);
    assert(parse_ui_language("cs",chosen) && chosen==UiLanguage::Czech);
    for (unsigned i=0;i<static_cast<unsigned>(UiText::Count);++i) {
        const auto key=static_cast<UiText>(i);
        const char *en=ui_text(key,UiLanguage::English), *cs=ui_text(key,UiLanguage::Czech);
        assert(formats(en)==formats(cs));
        for (const auto language:{UiLanguage::English,UiLanguage::Czech}) {
            const char *label=ui_text(key,language);
            assert(*label && lcd_font::length(label)<=29);

            if (i<=static_cast<unsigned>(UiText::Language)) assert(lcd_font::length(label)+6<=29);
            char row[64];
            if(key==UiText::Demand) std::snprintf(row,sizeof(row),label,"OFF","OFF");
            else if(key==UiText::Thresholds) std::snprintf(row,sizeof(row),label,80.0,78.0);
            else if(key==UiText::Faults) std::snprintf(row,sizeof(row),label,0xfffffffful);
            else std::snprintf(row,sizeof(row),"%s",label);
            assert(lcd_font::length(row)<=29);
        }
    }
    assert(!std::strcmp(language_code(UiLanguage::English),"en"));
    assert(!std::strcmp(language_code(UiLanguage::Czech),"cs"));
    struct { Frame self,peer; bool peer_fresh=false; } snap;
    snap.self.temperature=6525; snap.peer.temperature=5100;
    snap.peer_fresh=true; snap.self.settings.on=6000; snap.self.settings.hysteresis=500;
    for(auto language:{UiLanguage::Czech,UiLanguage::English}) {
        std::vector<std::string> rows;
        std::vector<unsigned char> pixels(240*135*3,0);
        auto draw=[&](int y,const char *label,uint16_t rgb,int scale) {
            assert(y+lcd_font::Height*scale<=135);
            assert(lcd_font::length(label)*8*scale+4<=240); rows.emplace_back(label);
            int x=4;
            while(*label) {
                auto c=lcd_font::next(label);
                for(int row=0;row<lcd_font::Height;++row) for(int col=0;col<8;++col)
                    if(lcd_font::row(c,row)&(1u<<col)) for(int dy=0;dy<scale;++dy) for(int dx=0;dx<scale;++dx) {
                        size_t i=((y+row*scale+dy)*240+x+col*scale+dx)*3;
                        pixels[i]=static_cast<unsigned char>(((rgb>>11)&31)*255/31);
                        pixels[i+1]=static_cast<unsigned char>(((rgb>>5)&63)*255/63);
                        pixels[i+2]=static_cast<unsigned char>((rgb&31)*255/31);
                    }
                x+=8*scale;
            }
        };
        draw_ui(snap,language,false,0,0,language,false,draw);
        const auto path=std::string(argv[1])+"/lcd-"+language_code(language)+".ppm";
        FILE *file=std::fopen(path.c_str(),"wb");assert(file);
        std::fprintf(file,"P6\n240 135\n255\n");assert(std::fwrite(pixels.data(),1,pixels.size(),file)==pixels.size());std::fclose(file);
        assert(rows[1].find(language==UiLanguage::Czech?"65,25":"65.25")!=std::string::npos);
        for(int field=0;field<11;++field) draw_ui(snap,language,true,field,500,language,false,draw);
        snap.self.faults=Sensor; snap.peer_fresh=false; rows.clear();
        draw_ui(snap,language,false,0,0,language,true,draw);
        assert(rows[1].find("--,--")!=std::string::npos || rows[1].find("--.--")!=std::string::npos);
        assert(rows[2].find("--,--")!=std::string::npos || rows[2].find("--.--")!=std::string::npos);
        snap.self.faults=0; snap.peer_fresh=true;
    }
    const char *accent="Č"; assert(lcd_font::next(accent)==0x10c && !*accent);
    assert(lcd_font::row(0x10c,0)!=lcd_font::row('C',0));
    puts("PASS: EN/CZ language validation, UTF-8 LCD bounds and live presentation states and printf arguments");
}
