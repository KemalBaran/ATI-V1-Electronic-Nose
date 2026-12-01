from pathlib import Path
import uuid, json, math

OUT=Path(__file__).resolve().parents[2]/'ATI_KiCad'
OUT.mkdir(exist_ok=True)
NAME='ATI_Elektrik'
root=str(uuid.uuid4())
def uid(): return str(uuid.uuid4())
def q(s): return json.dumps(str(s),ensure_ascii=False)
def mm(v): return f'{v*2.54:.4f}'.rstrip('0').rstrip('.')
def eff(size=1.27,extra=''): return f'(effects (font (size {size} {size})) {extra})'
libs={}; specs={}; items=[]
def prop(name,value,x,y,hidden=False,angle=0):
 return f'(property {q(name)} {q(value)} (at {mm(x)} {mm(y)} {angle}) {eff(extra="(hide yes)" if hidden else "")})'
def library(name,ref,pins,graphics,hide=False):
 specs[name]=pins
 ps=''
 for number,pname,x,y,angle,typ,length in pins:
  ps+=f'(pin {typ} line (at {mm(x)} {mm(y)} {angle}) (length {mm(length)}) (name {q(pname)} {eff()}) (number {q(number)} {eff(1.0)}))'
 libs[name]=f'''(symbol "{name}" (pin_names (offset 0.5) {'(hide yes)' if hide else ''}) {'(pin_numbers (hide yes))' if hide else ''}
 (in_bom yes) (on_board yes)
 {prop('Reference',ref,0,-4)} {prop('Value',name,0,4)}
 (symbol "{name}_0_1" {graphics}) (symbol "{name}_1_1" {ps}))'''
def rect(x1,y1,x2,y2):return f'(rectangle (start {mm(x1)} {mm(y1)}) (end {mm(x2)} {mm(y2)}) (stroke (width 0.254) (type default)) (fill (type background)))'
def poly(points):return '(polyline (pts '+''.join(f'(xy {mm(x)} {mm(y)})' for x,y in points)+') (stroke (width 0.254) (type default)) (fill (type none)))'
library('R','R',[('1','',0,3,270,'passive',1),('2','',0,-3,90,'passive',1)],rect(-.8,2,.8,-2),True)
library('C','C',[('1','',0,3,270,'passive',2.7),('2','',0,-3,90,'passive',2.7)],poly([(-1.2,.3),(1.2,.3)])+poly([(-1.2,-.3),(1.2,-.3)]),True)
library('Fuse','F',[('1','',-3,0,0,'passive',1),('2','',3,0,180,'passive',1)],rect(-2,.6,2,-.6)+poly([(-2,0),(2,0)]),True)
library('Switch','SW',[('1','',-3,0,0,'passive',1),('2','',3,0,180,'passive',1)],poly([(-2,0),(1.7,1.2)]),True)
library('DC_Input','J',[('1','+5V',3,1,180,'passive',2),('2','GND',3,-1,180,'passive',2)],rect(-2,3,1,-3))
library('PWR_FLAG','#FLG',[('1','',0,0,90,'power_out',0)],poly([(0,0),(-1,1),(0,2),(1,1),(0,0)]),True)
library('MQ_Module','U',[
 ('VCC','VCC',-10,2,0,'power_in',2),('GND','GND',-10,-2,0,'power_in',2),
 ('AO','AO',10,0,180,'output',2),('DO','DO',10,-3,180,'output',2)],rect(-8,5,8,-5))
library('NUCLEO_F302R8','A',[
 ('PA0','PA0 / ADC1_IN1',-17,24,0,'input',3),('PA1','PA1 / ADC1_IN2',-17,11,0,'input',3),
 ('PA4','PA4 / ADC1_IN5',-17,-2,0,'input',3),('PC0','PC0 / ADC1_IN6',-17,-15,0,'input',3),
 ('PB0','PB0 / ADC1_IN11',-17,-28,0,'input',3),
 ('PA15','PA15 / SCL',17,11,180,'open_collector',3),('PB7','PB7 / SDA',17,7,180,'bidirectional',3),
 ('3V3','3V3',17,-6,180,'power_out',3),('GND','GND',17,-12,180,'power_in',3)],rect(-14,30,14,-33))
library('BME280_Module','U',[
 ('SCL','SCL',-10,2,0,'input',2),('SDA','SDA',-10,-2,0,'bidirectional',2),
 ('VDD','VDD/IO',0,10,270,'power_in',3),('GND','GND',0,-10,90,'power_in',3),
 ('CSB','CSB',10,2,180,'input',2),('SDO','SDO',10,-2,180,'input',2)],rect(-8,7,8,-7))

def sym(name,ref,value,x,y,angle=0,field=None):
 u=uid();fx,fy=field or (x,y-5)
 props=prop('Reference',ref,fx,fy,ref.startswith('#'),angle)+prop('Value',value,fx,fy+2,ref.startswith('#'),angle)
 props+=prop('Footprint','',x,y,True)+prop('Datasheet','',x,y,True)
 items.append(f'''(symbol (lib_id "ATI:{name}") (at {mm(x)} {mm(y)} {angle}) (unit 1)
 (in_bom {'no' if ref.startswith('#') else 'yes'}) (on_board {'no' if ref.startswith('#') else 'yes'}) (dnp no) (uuid {u}) {props}
 {''.join(f'(pin {q(p[0])} (uuid {uid()}))' for p in specs[name])}
 (instances (project "{NAME}" (path "/{root}" (reference {q(ref)}) (unit 1)))))''')
 return u
def wire(x,y,a,b):
 if (x,y)==(a,b):return
 items.append(f'(wire (pts (xy {mm(x)} {mm(y)}) (xy {mm(a)} {mm(b)})) (stroke (width 0) (type default)) (uuid {uid()}))')
def label(net,x,y):items.append(f'(label {q(net)} (at {mm(x)} {mm(y)} 0) {eff(extra="(justify left bottom)")} (uuid {uid()}))')
def stub(net,x,y,a,b):wire(x,y,a,b);label(net,a,b)
def junction(x,y):items.append(f'(junction (at {mm(x)} {mm(y)}) (diameter 0) (color 0 0 0 0) (uuid {uid()}))')
def nc(x,y):items.append(f'(no_connect (at {mm(x)} {mm(y)}) (uuid {uid()}))')
def txt(s,x,y,size=1.5):items.append(f'(text {q(s)} (at {mm(x)} {mm(y)} 0) {eff(size,"(justify left)")} (uuid {uid()}))')

txt('ATİ — ELEKTRİK ALTYAPISI',7,7,3)
txt('5 MQ modülü + BME280 | USB beslemeli NUCLEO-F302R8 | Modül bağlantı şeması',7,11,1.6)
txt('Sensör–pin eşlemesi öneridir. Çıplak sensör bağlantısı / üretime hazır PCB değildir.',7,14,1.3)
txt('ANALOG KANALLAR  •  5 V → 3 V / RC FİLTRE',36,19,1.6)
for i,name in enumerate(['MQ3','MQ135','MQ137','MQ4','MQ5']):
 y=25+13*i
 sym('MQ_Module',f'U{i+1}',name+' / 5V modül',21,y,field=(21,y-1))
 stub('+5V_MQ',11,y-2,6,y-2);stub('GND',11,y+2,6,y+2);nc(31,y+3)
 wire(31,y,43,y);label('AO_'+name,35,y)
 sym('R',f'R{2*i+1}','12k / 1%',46,y,90,field=(46,y-5))
 wire(49,y,56,y);wire(56,y,67,y);wire(67,y,85,y);wire(85,y,94,y)
 label('ADC_'+name,78,y);junction(56,y);junction(67,y)
 sym('R',f'R{2*i+2}','18k / 1%',56,y+4,field=(61,y+3))
 wire(56,y,56,y+1);wire(56,y+7,56,y+9)
 sym('C',f'C{i+1}','100n',67,y+4,field=(72,y+3));wire(67,y,67,y+1);wire(67,y+7,67,y+9)
 wire(56,y+9,67,y+9);label('GND',56,y+9)

sym('NUCLEO_F302R8','A1','NUCLEO-F302R8',111,49,field=(111,15))
txt('USB ST-LINK ↔ BİLGİSAYAR',99,21,1.5)
txt('Kart beslemesi: USB / U5V',99,23,1.15)
txt('PA2 TX / PA3 RX → ST-LINK VCP',99,29,1.15)
txt('ADC1: 5 kanal, single-ended',99,33,1.15)
stub('+3V3',128,55,134,55);stub('GND',128,61,134,61)
sym('BME280_Module','U6','BME280 / 3V3',146,40,field=(146,23))
wire(128,38,132,38);wire(132,38,136,38);label('I2C_SCL',129,38)
wire(128,42,134,42);wire(134,42,136,42);label('I2C_SDA',129,42)
stub('+3V3',146,30,146,28);stub('GND',146,50,146,52)
stub('+3V3',156,38,158,38);stub('GND',156,42,158,42)
txt('CSB=3V3 / SDO=GND → 0x76',135,56,1.2)
for i,(x,net) in enumerate([(139,'I2C_SCL'),(151,'I2C_SDA')]):
 sym('R',f'R{11+i}','4k7 *',x,66,field=(x+4,65))
 stub('+3V3',x,63,x,61);stub(net,x,69,x,71)
txt('* Modülde varsa tekrar ekleme.',135,75,1.2)
sym('C','C12','100n',146,82,field=(151,81));stub('+3V3',146,79,146,77);stub('GND',146,85,146,87)

txt('HARİCİ MQ BESLEMESİ / YEREL BYPASS',7,91,1.5)
sym('DC_Input','J1','5V DC / 2A',9,99,field=(12,93))
wire(12,98,21,98);sym('Fuse','F1','Akıma göre seç',24,98,field=(24,93))
wire(27,98,35,98);sym('Switch','SW1','Aç / Kapat',38,98,field=(38,93));wire(41,98,46,98)
label('+5V_MQ',46,98);stub('GND',12,100,12,104)
sym('PWR_FLAG','#FLG01','PWR_FLAG',46,98);sym('PWR_FLAG','#FLG02','PWR_FLAG',12,104)
for i,x in enumerate([53,63,73,83,93,103]):
 sym('C',f'C{i+6}','470u / ≥10V' if i==0 else '100n',x,100,field=(x+3,100))
 stub('+5V_MQ',x,97,x,95);stub('GND',x,103,x,105)
txt('C6: 5 V girişinde (+ üstte). C7…C11: her MQ modülünün VCC–GND uçlarında.',7,109,1.2)
txt('UYGULAMA NOTLARI',116,90,1.5)
# Notes placed in free right-bottom area to avoid title block.
txt('VADC = 0,60 × VAO; 5,0 V → 3,0 V. AO doğrudan ADC’ye bağlanmaz.\nGND tüm modüllerde ortaktır. USB 5 V ile harici 5 V birleştirilmez.\nMevcut kod: ilk iki rank aynı diferansiyel IN1. IN1/2/5/6/11 seçilmeli.\nBölücü yükü / örnekleme süresi doğrulanmalı. Kart kapalıyken AO uygulama.\nPin adları işlevseldir; modül sırası ve NUCLEO başlıkları karttan doğrulanır.',116,94,1.2)
txt('ADC ve besleme bağlantıları prototipte ölçülerek doğrulanmalıdır.',7,111,1.2)

libtext='(kicad_symbol_lib (version 20231120) (generator "ati_schema")\n'+'\n'.join(libs.values())+'\n)'
(OUT/'ATI.kicad_sym').write_text(libtext,encoding='utf-8')
(OUT/'sym-lib-table').write_text('(sym_lib_table (version 7) (lib (name "ATI") (type "KiCad") (uri "${KIPRJMOD}/ATI.kicad_sym") (options "") (descr "ATI modül bağlantı sembolleri")))',encoding='utf-8')
embedded='\n'.join(v.replace(f'(symbol "{n}"',f'(symbol "ATI:{n}"',1) for n,v in libs.items())
sch=f'''(kicad_sch (version 20250114) (generator "ati_schema") (uuid {root}) (paper "A3")
(title_block (title "ATI - Elektrik Altyapisi") (date "2026-11-22") (rev "1.0") (company "Akilli Tazelik Izleme") (comment 1 "Modul baglanti semasi / prototip"))
(lib_symbols {embedded})
{chr(10).join(items)}
(sheet_instances (path "/" (page "1"))) (embedded_fonts no))'''
(OUT/(NAME+'.kicad_sch')).write_text(sch,encoding='utf-8')
pro=OUT/(NAME+'.kicad_pro')
if not pro.exists():pro.write_text(json.dumps({'meta':{'filename':NAME+'.kicad_pro','version':1}},indent=2),encoding='utf-8')
(OUT/'BAGLANTI_NOTLARI.txt').write_text('''ATİ — KiCad bağlantı şeması
Ana dosya: ATI_Elektrik.kicad_pro; şema: ATI_Elektrik.kicad_sch
ATI.kicad_sym ve sym-lib-table proje ile birlikte tutulmalıdır.

Bu proje, önceki çizimin düzenlenebilir modül bağlantı şemasıdır.
PCB tasarımı değildir. NUCLEO ve sensör modülleri işlevsel bağlantı uçlarıyla
gösterilmiştir; pin numaraları fiziksel konnektör sıra numaraları değildir.
Footprint atanmamıştır. Satın alınan modüldeki uç sırası doğrulanmalıdır.
MQ modülleri 5 V VCC/GND/AO/DO arayüzlü varsayılmıştır; çıplak altı bacaklı
MQ sensörünün devresi değildir. DO uçları kullanılmaz.

Önerilen eşleme:
MQ3 -> 12k/18k bölücü + 100n -> PA0 / ADC1_IN1
MQ135 -> 12k/18k bölücü + 100n -> PA1 / ADC1_IN2
MQ137 -> 12k/18k bölücü + 100n -> PA4 / ADC1_IN5
MQ4 -> 12k/18k bölücü + 100n -> PC0 / ADC1_IN6
MQ5 -> 12k/18k bölücü + 100n -> PB0 / ADC1_IN11
BME280 SCL -> PA15; SDA -> PB7; VDD ve VDDIO -> 3V3; GND -> GND.
CSB -> 3V3; SDO -> GND (0x76). Pull-up dirençleri modülde varsa eklenmez.
NUCLEO USB/ST-LINK ile beslenir; harici 5 V kartın 5 V ucuna bağlanmaz.
Tüm GND uçları ortaktır. Bilgisayarla seri bağlantı kartın ST-LINK VCP
yolunu kullanır (USART2 PA2/PA3); kart köprü ayarları kontrol edilmelidir.

5 V / 2 A başlangıç güç bütçesidir. Gerçek modül akımları ve kalkış akımı
ölçülmeli; F1 kablo ve yüke uygun seçilmelidir. C6 470 uF, en az 10 V;
elektrolitikse artı ucu +5V_MQ hattına bağlanır. Diğer C'ler 100 nF.
Bölücü sensör AO çıkışını yükler; kalibrasyon ve ADC yerleşme süresi
kontrol edilmelidir. NUCLEO enerjisizken AO gerilimi uygulanmamalıdır.

Mevcut ati_v1 kodu değiştirilmedi. İlk iki ADC rank aynı IN1 diferansiyel
kanalında. Önerilen devre için 1,2,5,6,11 kanalları single-ended seçilmeli.
ERC sonucu yalnız sembol/net tutarlılığını kontrol eder; donanım doğrulaması değildir.

Kaynaklar:
ati_v1/ati_v1.ioc ve Core/Src/main.c
output/elektrik_semasi/ATI_elektrik_semasi.png
https://www.st.com/resource/en/datasheet/stm32f302r8.pdf
https://www.st.com/resource/en/user_manual/um1724-stm32-nucleo64-boards-mb1136-stmicroelectronics.pdf
https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bme280-ds002.pdf
''',encoding='utf-8')
print(OUT)
