from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import html

OUT=Path(__file__).parent
W,H=1800,1510
im=Image.new('RGB',(W,H),'#f8fafc'); d=ImageDraw.Draw(im)
svg=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><rect width="100%" height="100%" fill="#f8fafc"/>']
ink='#17324d'; blue='#2563eb'; red='#c2413b'; green='#128268'; grey='#64748b'
def text(x,y,s,size=23,c=ink,bold=False):
 f=ImageFont.truetype('C:/Windows/Fonts/'+('arialbd.ttf' if bold else 'arial.ttf'),size)
 d.text((x,y),s,font=f,fill=c)
 svg.append(f'<text x="{x}" y="{y+size*.92}" font-family="Arial,sans-serif" font-size="{size}" font-weight="{700 if bold else 400}" fill="{c}">{html.escape(s)}</text>')
def line(points,c=ink,w=3):
 d.line(points,fill=c,width=w)
 svg.append(f'<polyline points="{" ".join(f"{x},{y}" for x,y in points)}" fill="none" stroke="{c}" stroke-width="{w}"/>')
def box(x,y,w,h,fill='#ffffff',stroke='#cbd5e1'):
 d.rectangle((x,y,x+w,y+h),fill=fill,outline=stroke,width=2)
 svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{stroke}" stroke-width="2"/>')
def dot(x,y,c=ink):
 d.ellipse((x-5,y-5,x+5,y+5),fill=c);svg.append(f'<circle cx="{x}" cy="{y}" r="5" fill="{c}"/>')
def gnd(x,y):
 line([(x,y),(x,y+10)],grey)
 for i,a in enumerate([15,10,5]):line([(x-a,y+10+7*i),(x+a,y+10+7*i)],grey,2)
def resistor(x,y,label):
 line([(x,y),(x+12,y)],blue);box(x+12,y-10,72,20,'#fff',blue);line([(x+84,y),(x+100,y)],blue)
 text(x+5,y-40,label,19)

text(60,36,'ATİ | Elektrik altyapısı ve bağlantı şeması',43,bold=True)
text(60,94,'5 MQ sensörü + BME280 • NUCLEO-F302R8 • Önerilen prototip bağlantısı',25,grey)
text(60,134,'Modül düzeyinde taslak — sensör–pin eşlemesi öneridir; mevcut montajı temsil etmez.',21,grey)
box(60,195,330,110);text(80,213,'Regüle 5,0 V DC / 2 A',25,red,True);text(80,252,'Harici sensör beslemesi',21)
line([(390,250),(470,250)],red,4);box(470,220,150,60);text(489,239,'F1 + S1',24,red,True)
text(443,293,'Sigorta + anahtar',19,grey)
line([(620,250),(720,250),(720,330),(90,330),(90,895)],red,4)
text(760,231,'+5 V → yalnız MQ modülleri',24,red,True)
text(760,270,'F1: kablo ve ölçülen kalkış akımına göre seçilir.',19,grey)
box(1270,195,465,110);text(1290,211,'Bilgisayar → ST-LINK USB',25,bold=True)
text(1290,252,'NUCLEO beslemesi + seri veri (VCP)',21)
line([(1500,305),(1500,370)],blue,4)
box(1180,370,555,545,'#edf5ff',blue)
text(1210,390,'NUCLEO-F302R8',31,blue,True)
text(1210,433,'STM32F302R8 • ADC1 / 3,3 V',23)
text(165,348,'MQ modülleri',22,bold=True)
text(500,348,'Her AO için ayrı bölücü ve filtre',22,bold=True)
rows=[('MQ3','PA0','IN1'),('MQ135','PA1','IN2'),('MQ137','PA4','IN5'),('MQ4','PC0','IN6'),('MQ5','PB0','IN11')]
for i,(name,pin,ch) in enumerate(rows):
 y=500+i*80
 box(160,y-26,235,60);text(176,y-14,name,24,bold=True);text(336,y-10,'AO',19,blue)
 line([(90,y-12),(160,y-12)],red,3);dot(90,y-12,red)
 text(108,y-36,'VCC',15,red)
 line([(160,y+17),(130,y+17)],grey);gnd(130,y+17)
 line([(395,y),(510,y)],blue);resistor(510,y,'12 kΩ / %1')
 line([(610,y),(1180,y)],blue);dot(700,y,blue)
 line([(700,y),(700,y+13)],blue);box(690,y+13,20,28,'#fff',blue);gnd(700,y+41)
 text(729,y+19,'18 kΩ / %1',18)
 dot(925,y,blue);line([(925,y),(925,y+23)],blue)
 line([(910,y+23),(940,y+23)],blue,2);line([(910,y+30),(940,y+30)],blue,2)
 line([(925,y+30),(925,y+41)],blue);gnd(925,y+41);text(955,y+19,'100 nF',18)
 text(1210,y-14,f'{pin}  →  ADC1_{ch}',25,blue,True)
text(1210,871,'Tüm kanallar: single-ended',22,blue,True)
text(170,918,'DO uçları boş • AO: analog çıkış • Her modülün GND ucu ortak GND’ye',21,grey)
box(60,975,700,200,'#ecfdf5',green)
text(85,992,'BME280 • I²C ortam sensörü',27,green,True)
text(85,1036,'VDD / VDDIO → NUCLEO 3V3    |    GND → ortak GND',21)
text(85,1076,'CSB → 3V3    |    SDO → GND (adres 0x76)',21)
text(85,1116,'SCL ve SDA: her biri 4,7 kΩ ile 3V3’e çekilir.*',21)
line([(760,1035),(1180,1035)],green);text(794,1004,'SCL → PA15',23,green,True)
line([(760,1110),(1180,1110)],green);text(794,1079,'SDA → PB7',23,green,True)
box(1180,975,555,200,'#edf5ff',blue)
text(1205,997,'NUCLEO bağlantıları',25,blue,True)
text(1205,1040,'I²C1: PA15 / PB7 (mevcut .ioc)',22)
text(1205,1080,'USART2: PA2 TX / PA3 RX → ST-LINK',21)
text(1205,1120,'3V3 → BME280    |    GND → ortak GND',21)
line([(60,1210),(1735,1210)],grey,4);gnd(1735,1210)
text(70,1183,'ORTAK GND: adaptör (−), tüm MQ modülleri, bölücüler, NUCLEO ve BME280',20,grey)
text(60,1255,'BAĞLANTI NOTLARI',23,bold=True)
notes=[
'1  Bölücü: VADC = 0,60 × VAO; 5,0 V → 3,0 V. MQ analog çıkışını ADC’ye doğrudan bağlama.',
'2  NUCLEO USB’den beslenir (U5V seçimi). Harici +5 V ile kartın +5 V hattını bu düzende birleştirme.',
'3  Mevcut kodda ilk iki rank aynı IN1 / diferansiyel. Öneri: IN1, IN2, IN5, IN6, IN11; tümü single-ended.',
'4  Bölücü yüklemesi ve ADC yerleşme süresi ölçülmeli; gerekirse tampon eklenmeli. Kart kapalıyken AO uygulama.',
'5  MQ başına VCC–GND’ye 100 nF; 5 V dağıtımına ör. 470 µF. *Modülde I²C pull-up varsa paralel ekleme.',
'6  Çizim 5 V / AO / GND uçlu MQ modüllerini varsayar. Çıplak sensörün 6 bacaklı bağlantısı farklıdır.'
]
for i,n in enumerate(notes):text(60,1297+i*30,n,20)
svg.append('</svg>')
(OUT/'ATI_elektrik_semasi.svg').write_text('\n'.join(svg),encoding='utf-8')
im.save(OUT/'ATI_elektrik_semasi.png')
print(OUT.resolve())
