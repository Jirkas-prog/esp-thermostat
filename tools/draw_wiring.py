"""Reproducible vector wiring overview; exact wiring notes live in docs/ZAPOJENI.md."""
from html import escape
from pathlib import Path

out = Path(__file__).resolve().parents[1] / 'docs' / 'ZAPOJENI.svg'
parts = ['''<svg xmlns="http://www.w3.org/2000/svg" width="1400" height="1700" viewBox="0 0 1400 1700">
<defs><marker id="arrow" markerWidth="10" markerHeight="10" refX="9" refY="5" orient="auto"><path d="M0 0L10 5L0 10" fill="none" stroke="#25686b" stroke-width="1.6"/></marker></defs>
<style>text{font-family:Arial,sans-serif;fill:#172b3a} .wire{fill:none;stroke:#25686b;stroke-width:3;stroke-linecap:round;stroke-linejoin:round}</style>
<rect width="1400" height="1700" fill="#f5f7fa"/>''']

def text(x, y, value, size=19, weight='normal', color='#172b3a'):
    parts.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" style="fill:{color}">{escape(value)}</text>')

def rect(x, y, w, h, fill='#ffffff', stroke='#b2c6d3', radius=12):
    parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" fill="{fill}" stroke="{stroke}" stroke-width="2"/>')

def wire(points, arrow=False, color='#25686b', dashed=False):
    pts = ' '.join(f'{x},{y}' for x,y in points)
    extra = (' marker-end="url(#arrow)"' if arrow else '') + (' stroke-dasharray="8 6"' if dashed else '')
    parts.append(f'<polyline points="{pts}" class="wire" style="stroke:{color}"{extra}/>')

def dot(x, y):
    parts.append(f'<circle cx="{x}" cy="{y}" r="4" fill="#25686b"/>')

def labelbox(x,y,w,h,title,lines,fill='#ffffff'):
    rect(x,y,w,h,fill); text(x+18,y+30,title,22,'bold')
    for i,line in enumerate(lines): text(x+18,y+60+i*26,line,18)

text(50,48,'ESP Thermostat · Two independent control channels',32,'bold')
text(50,82,'Revision 1 · 29 October 2026 · Primary design with 5 V monostable relays and NC contacts',20)
rect(50,104,1300,47,'#fff3d9','#dfb76b')
text(68,135,'Prototype. Before use, verify mains ratings, install the stove safeguards and complete physical testing.',18)

labelbox(60,180,360,85,'Supply A · 5 V',['Separate protection / GND_A'],'#eaf4f5')
labelbox(980,180,360,85,'Supply B · 5 V',['Separate protection / GND_B'],'#eaf4f5')
wire([(240,265),(240,295)],True); wire([(1160,265),(1160,295)],True)
labelbox(60,295,360,215,'A · LILYGO / TTGO T-Display',[
    'Original ESP32 · ST7789 LCD',
    'Local control + calibration A',
    'TX21 →      ← RX22',
    'Probe 27 · relay 25 · WDI 13',
    'LCD: 19/18/5/16/23/4'], '#ffffff')
labelbox(980,295,360,215,'B · Seeed XIAO ESP32-C6',[
    'Zigbee router · dedicated probe',
    'Local control + calibration B',
    '← RX17/D7      TX16/D6 →',
    'Probe 0/D0 · relay 1/D1',
    'External watchdog WDI18/D10'], '#ffffff')
rect(550,325,300,150,'#eaf4f5','#4e9698')
text(575,356,'ISO7721 · 3.3 V / 3.3 V',21,'bold')
text(580,389,'A → B: TX21 → RX17',18)
text(580,426,'B → A: RX22 ← TX16',18)
text(590,458,'GND_A ≠ GND_B',18,'bold')
wire([(420,385),(550,385)],True); wire([(850,385),(980,385)],True)
wire([(980,425),(850,425)],True); wire([(550,425),(420,425)],True)
text(478,300,'UART 115200 · CRC · two-way echo · 5 s timeout',18)

labelbox(60,550,190,100,'DS18B20 A',['3V3_A / GND_A','DQ → GPIO27'])
labelbox(270,550,230,100,'TTP224 · 3.3 V',['Q1–4 → 32/33/36/39','lock / − / + / save'])
wire([(150,510),(150,550)]); wire([(335,510),(335,530),(385,530),(385,550)])
labelbox(980,550,360,100,'DS18B20 B',['3V3_B / GND_B · DQ → GPIO0', 'Each DQ → 4.7 kΩ → local 3.3 V'])
wire([(1160,510),(1160,550)])
labelbox(550,550,360,100,'Home Assistant',['A: Wi-Fi → MQTT broker', 'B: Zigbee → Z2M → MQTT broker'],'#eef0fb')
wire([(420,480),(515,480),(515,585),(550,585)],True)
wire([(980,480),(945,480),(945,620),(910,620)],True)
text(558,686,'Both routes send both readings and status.',18)
text(558,712,'HA returns an ACK. Control stays local.',18)

labelbox(60,685,360,100,'Driver Q_A + 5 V coil K_A',['GPIO25 · active HIGH', 'LOW or loss of 5 V → NC closes'],'#eaf4f5')
labelbox(980,685,360,100,'Driver Q_B + 5 V coil K_B',['GPIO1 · active HIGH', 'LOW or loss of 5 V → NC closes'],'#eaf4f5')
wire([(60,480),(36,480),(36,725),(60,725)],True)
wire([(1340,480),(1364,480),(1364,725),(1340,725)],True)
text(60,825,'Keep the 5 V supplies and grounds separate. Both relay contacts must use the same protected mains circuit.',20,'bold')

rect(50,865,1300,350,'#ffffff')
text(75,904,'Mains circuit · Rate each relay for the full pump load',24,'bold')
text(80,945,'L from UPS',19,'bold'); rect(190,927,110,30,'#fff3d9'); text(201,948,'Protection',17)
wire([(80,962),(190,962),(190,942)]); wire([(300,942),(355,942),(355,1125)])
# Four independent parallel contact branches, all from the SAME protected L.
for y, caption, normally_closed in [(955,'K_A · COM–NC',True),(1005,'K_B · COM–NC',True),(1065,'T_HAV · closes at high temperature',False),(1125,'S_ON · manual continuous run',False)]:
    wire([(355,y),(550,y)]); dot(355,y); dot(550,y); dot(650,y)
    wire([(550,y),(650,y if normally_closed else y-20)])
    wire([(650,y),(1000,y)]); dot(1000,y)
    text(670,y-12,caption,18)
wire([(1000,955),(1000,1125)]); wire([(1000,1005),(1090,1005)])
rect(1090,963,205,125,'#eaf4f5'); text(1110,999,'PUMP',24,'bold');text(1110,1028,'L  /  N  /  PE',19)
text(80,1160,'N, same circuit',18); wire([(260,1155),(1190,1155),(1190,1088)],color='#3b73a5')
text(80,1192,'Continuous PE',18); wire([(280,1187),(1230,1187),(1230,1088)],color='#59823c')

rect(50,1240,635,360,'#ffffff'); text(75,1278,'5 V coil driver · One per channel',23,'bold')
text(470,1315,'+5 V_i',19,'bold'); wire([(490,1322),(490,1345)])
rect(470,1345,40,70,'#eaf4f5','#25686b',0); text(525,1383,'Coil K_i',18)
wire([(490,1415),(490,1443)]); dot(490,1432)
# Flyback diode path, explicitly labeled orientation.
wire([(490,1335),(620,1335),(620,1360)])
wire([(610,1360),(630,1360)])
parts.append('<path d="M620 1360 L610 1386 L630 1386 Z" fill="none" stroke="#25686b" stroke-width="2.5"/>')
wire([(620,1386),(620,1432),(490,1432)])
text(534,1455,'D · K at top',16)
text(530,1477,'A below',16)
text(75,1375,'GPIO RELAY1',18); text(75,1397,'A25 / B1 / C3:4',17)
wire([(80,1420),(230,1420)]); rect(230,1408,65,24,'#ffffff','#25686b',0);text(237,1400,'100 Ω',17)
wire([(295,1420),(380,1420),(380,1465),(425,1465)]); wire([(425,1437),(425,1493)])
wire([(450,1443),(450,1454)]); wire([(450,1460),(450,1470)]); wire([(450,1476),(450,1487)])
wire([(490,1443),(450,1443)]); wire([(450,1487),(490,1487),(490,1515)])
text(335,1375,'Q: MOSFET',18);text(335,1395,'3.3 V logic',16)
dot(345,1420); wire([(345,1420),(345,1453)]);rect(333,1453,24,40,'#ffffff','#25686b',0)
text(285,1478,'10k',17);wire([(345,1493),(345,1515),(490,1515)])
wire([(470,1515),(510,1515)]); wire([(478,1523),(502,1523)]);wire([(486,1531),(494,1531)])
text(465,1554,'GND_i',18)
text(75,1577,'Watchdog option · Insert CMD AND WD_OK before the gate.',17)

rect(710,1240,640,360,'#fff8ed','#dfb76b')
text(735,1278,'Alternative latching relay',23,'bold')
text(735,1319,'PE014F12 · 12 V coil between OUT1 and OUT2.',20)
text(735,1353,'Use a 12 V rated bridge such as the DRV8871.',19)
text(735,1387,'DRV8833 from the lights project · 10.8 V max. Never use 12 V.',19,'bold','#a84220')
text(735,1421,'RELAY1 / RELAY2 → IN1 / IN2 · Reverse polarity to reset.',19)
text(735,1455,'50 ms pulse · ≥2.1 s between pulses · External pulse limiter.',19)
text(735,1489,'The contact may stay OFF after a power failure.',19,'bold')
text(735,1523,'An independent emergency thermostat is still required.',19)
text(735,1563,'See ZAPOJENI.md for requirements, GPIOs and instructions.',18)

text(55,1637,'Isolate 230 V mains from SELV. The diagram cannot confirm actual flow or safe heat dissipation.',19,'bold')
text(55,1668,'Specify the pump, relays and protection, then perform acceptance tests. Firmware 0.1.0 is for testing only.',18)
parts.append('</svg>')
out.write_text('\n'.join(parts), encoding='utf-8')
print(out)
