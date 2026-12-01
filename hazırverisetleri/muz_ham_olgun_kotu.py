"""
MUZ: HAM / OLGUN / KÖTÜ (çürümeye yakın)  -  sensörler: MQ3, MQ4, MQ5, MQ135
==========================================================================
Veri : Banana_D1.csv ... Banana_D5.csv  (her biri bir günün 2-4 dk'lık ölçümü)
Etiket: Dosyalarda etiket yok. Günler SENİN VARSAYIMINLA sınıflara eşleniyor:
        D1, D2 -> HAM | D3, D4 -> OLGUN | D5 -> KÖTÜ (çürümeye yakın)
        Farklı eşleme istersen aşağıdaki DAY_TO_CLASS'ı değiştir.

Yöntem: Ham ölçümler 1 saniyelik pencerelerin ortalamasına çevrilir
        (canlı kullanımda da sensör değerlerinin 1 sn ortalamasını vereceksin).

Ölçüm : Her gün tek bir ölçüm oturumu olduğu için iki dürüst test yapılır:
        1) Bir günü tamamen dışarıda bırak (D1-D4 için): model o günü hiç görmeden tahmin eder.
           (D5 sınıfının tek günü olduğundan dışarıda bırakılamaz.)
        2) Aynı günün görülmemiş zaman bloğu (D5 dahil, daha iyimser).

Gerekli paketler: pip install pandas scikit-learn joblib
Kullanım        : python muz_ham_olgun_kotu.py [csv_klasörü]
"""
import os
import re
import sys
import warnings

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, confusion_matrix
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

warnings.filterwarnings("ignore")

# ------------------------------------------------------------ ayarlar
SENSORS = ["MQ3", "MQ4", "MQ5", "MQ135"]          # MQ137 bu veri setinde yok
DAY_TO_CLASS = {1: 0, 2: 0, 3: 1, 4: 1, 5: 2}     # gün -> sınıf
CLASS_NAMES = {0: "HAM", 1: "OLGUN", 2: "KÖTÜ (çürümeye yakın)"}
WINDOW_MS = 1000                                   # 1 saniyelik pencere
SEED = 42

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = sys.argv[1] if len(sys.argv) > 1 else BASE

# ------------------------------------------------------------ veri
def gun_no(path):
    """Dosya adından gün numarasını bul: Banana_D1, banana d2, Muz-3 ... (büyük/küçük harf fark etmez)"""
    m = re.search(r"(?:banana|muz)[^0-9]*?d?[ _-]?(\d+)", os.path.basename(path), re.IGNORECASE)
    return int(m.group(1)) if m else None


adaylar = [os.path.join(kok, ad) for kok, _, adlar in os.walk(DATA_DIR)
           for ad in adlar if ad.lower().endswith(".csv")]
by_day = {}
for f in adaylar:
    g = gun_no(f)
    if g in DAY_TO_CLASS:
        by_day[g] = f
if len(by_day) < len(DAY_TO_CLASS):
    print(f"Aranan klasör: {DATA_DIR}")
    print("Bulunan CSV'ler:", [os.path.basename(f) for f in adaylar] or "hiç CSV yok")
    print("Bulunan günler :", sorted(by_day), "| beklenen:", sorted(DAY_TO_CLASS))
    sys.exit("Eksik muz dosyası var. CSV'leri bu klasöre koy veya klasör yolunu argüman olarak ver.")
files = [by_day[g] for g in sorted(by_day)]

frames = []
for f in files:
    day = gun_no(f)
    d = pd.read_csv(f)
    d["win"] = (d["Ticks"] - d["Ticks"].iloc[0]) // WINDOW_MS
    w = d.groupby("win")[SENSORS].mean()
    w = w[d.groupby("win").size() >= 50]            # eksik/kısa pencereleri at
    w["day"] = day
    w["pos"] = np.linspace(0, 1, len(w), endpoint=False)   # oturum içi zaman konumu
    frames.append(w.reset_index(drop=True))
    print(f"D{day}: {len(d)} satır -> {len(w)} pencere -> sınıf: {CLASS_NAMES[DAY_TO_CLASS[day]]}")
df = pd.concat(frames, ignore_index=True)
df["y"] = df["day"].map(DAY_TO_CLASS)
X, y = df[SENSORS], df["y"]
print("Toplam pencere:", len(df), "| sınıf dağılımı:", {CLASS_NAMES[k]: int(v) for k, v in y.value_counts().sort_index().items()})

candidates = {
    "Lojistik Regresyon": lambda: make_pipeline(StandardScaler(), LogisticRegression(max_iter=3000, class_weight="balanced")),
    "Random Forest": lambda: RandomForestClassifier(300, min_samples_leaf=2, class_weight="balanced", n_jobs=-1, random_state=SEED),
    "Hist. Gradient Boosting": lambda: HistGradientBoostingClassifier(max_depth=3, learning_rate=0.05, max_iter=150, random_state=SEED),
}

# ------------------------------------------------ test 1: bir günü tamamen çıkar
print("\n=== Test 1: Bir gün tamamen dışarıda (model o günü hiç görmedi) ===")
res1 = {}
for name, mk in candidates.items():
    row = {}
    for day in (1, 2, 3, 4):
        tr, te = df.day != day, df.day == day
        m = mk().fit(X[tr], y[tr])
        row[day] = accuracy_score(y[te], m.predict(X[te]))
    res1[name] = row
    ort = np.mean(list(row.values()))
    print(f"{name:24s} " + "  ".join(f"D{d}=%{a * 100:5.1f}" for d, a in row.items()) + f"   ortalama=%{ort * 100:.1f}")

# ------------------------------------------------ test 2: zaman bloğu
print("\n=== Test 2: Aynı günün görülmemiş zaman bloğu (5 blok, D5 dahil; iyimser) ===")
res2, preds2 = {}, {}
for name, mk in candidates.items():
    pred = np.full(len(df), -1)
    for k in range(5):
        te = (df.pos >= k / 5) & (df.pos < (k + 1) / 5)
        tr = (df.pos < k / 5 - 0.1) | (df.pos >= (k + 1) / 5 + 0.1)   # komşu bloklara sızmayı önle
        pred[te.values] = mk().fit(X[tr], y[tr]).predict(X[te])
    preds2[name] = pred
    res2[name] = accuracy_score(y, pred)
    print(f"{name:24s} doğruluk=%{res2[name] * 100:.1f}")

best = max(res2, key=res2.get)   # Test 1 hepsinde çok düşük olduğundan seçim Test 2'ye göre
print(f"\nSeçilen model: {best}")
print("\n!! UYARI: Test 1 (yeni gün) sonuçları çok düşük. Model şu an 'bilinen oturumların",
      "\n   başka anlarını' tanıyor; YENİ bir muz/gün için güvenilir DEĞİL. Test 2 oranı iyimserdir.",
      "\n   Gerçek bir sonuç için farklı muzlarla/günlerde, gerçek durumuna göre etiketli yeni ölçüm gerekir.")
print("\nKarışıklık matrisi (Test 2, satır=gerçek, sütun=tahmin: HAM, OLGUN, KÖTÜ):")
print(confusion_matrix(y, preds2[best]))

# ------------------------------------------------ final model
final = candidates[best]().fit(X, y)
out = os.path.join(BASE, "muz_ham_olgun_kotu.joblib")
joblib.dump({"model": final, "features": SENSORS, "class_names": CLASS_NAMES}, out, compress=3)
print(f"\nModel kaydedildi: {out}")


def tahmin_et(olcum: dict):
    """olcum: sensörlerin ~1 saniyelik ORTALAMASI -> {'MQ3':..,'MQ4':..,'MQ5':..,'MQ135':..}"""
    m = joblib.load(out)
    row = pd.DataFrame([olcum])[m["features"]]
    p = m["model"].predict_proba(row)[0]
    k = int(np.argmax(p))
    return m["class_names"][k], {m["class_names"][i]: round(float(v), 2) for i, v in enumerate(p)}


ornek = df[SENSORS].iloc[len(df) // 2].to_dict()
print("Örnek tahmin:", tahmin_et(ornek), "| gerçek:", CLASS_NAMES[int(y.iloc[len(df) // 2])])
