"""
Dana eti: TAZE / RİSKLİ sınıflandırması  (5 sensör: MQ3, MQ4, MQ5, MQ135, MQ137)
=================================================================================
Hedef : Label 1-2 -> TAZE (0)   |   Label 3-4 -> RİSKLİ (1)
Ölçüm : Leave-One-Cut-Out. Her turda bir et parçası tamamen test için ayrılır,
        model onu hiç görmeden tahmin eder (gerçek kullanıma en yakın ölçüm).
        Rastgele bölme ardışık dakikalar yüzünden yapay olarak ~%99 çıkar.

Not: Veri setinde sıcaklık/nem yok. Kendi verinde 'Sicaklik' sütunu eklersen
betik onu otomatik özellik olarak kullanır (BME280 için).

Gerekli paketler: pip install pandas scikit-learn joblib openpyxl
Kullanım        : python dana_eti_taze_riskli.py [veri.xlsx]
"""
import glob
import os
import sys
import warnings

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score, precision_score, recall_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

warnings.filterwarnings("ignore")

BASE = os.path.dirname(os.path.abspath(__file__))
if len(sys.argv) > 1:
    DATA = sys.argv[1]
else:
    found = sorted(glob.glob(os.path.join(BASE, "ATI_Dana_Eti_Veri_Seti*.xlsx")))
    if not found:
        sys.exit("Excel dosyası bulunamadı. Dosyayı betikle aynı klasöre koy veya yolu argüman ver.")
    DATA = found[0]

SENSORS = ["MQ3", "MQ4", "MQ5", "MQ135", "MQ137"]
NAMES = {0: "TAZE", 1: "RİSKLİ"}
CV_STRIDE = 3
SEED = 42

# ------------------------------------------------------------------ veri
xl = pd.ExcelFile(DATA)
frames = []
for sheet in xl.sheet_names:
    d = xl.parse(sheet)
    d["Cut"] = sheet.split(".", 1)[1] if "." in sheet else sheet
    frames.append(d)
df = pd.concat(frames, ignore_index=True)

FEATURES = SENSORS + (["Sicaklik"] if "Sicaklik" in df.columns else [])
X = df[FEATURES]
y = (df["Label"].astype(int) >= 3).astype(int)   # 0=taze, 1=riskli
cuts = df["Cut"]
print(f"Dosya: {os.path.basename(DATA)} | {len(df)} satır, {cuts.nunique()} et parçası | Özellikler: {FEATURES}")
print(f"Dağılım: taze %{(y == 0).mean() * 100:.1f}, riskli %{(y == 1).mean() * 100:.1f}")

# ---------------------------------------------------------------- modeller
candidates = {
    "Lojistik Regresyon": lambda: make_pipeline(StandardScaler(), LogisticRegression(max_iter=3000)),
    "Random Forest": lambda: RandomForestClassifier(100, min_samples_leaf=3, n_jobs=-1, random_state=SEED),
    "Hist. Gradient Boosting": lambda: HistGradientBoostingClassifier(
        max_depth=4, learning_rate=0.05, max_iter=150, random_state=SEED),
}


def loco_proba(make_model):
    """Her et parçası için, o parça eğitimde yokken RİSKLİ olasılığı."""
    proba = np.zeros(len(df))
    for c in cuts.unique():
        te = (cuts == c).values
        tr = np.where(~te)[0][::CV_STRIDE]
        proba[te] = make_model().fit(X.iloc[tr], y.iloc[tr]).predict_proba(X[te])[:, 1]
    return proba


print("\n=== Başarı (Leave-One-Cut-Out, 12 kat) ===")
probas, f1s = {}, {}
for name, mk in candidates.items():
    pr = loco_proba(mk)
    p = (pr >= 0.5).astype(int)
    probas[name], f1s[name] = pr, f1_score(y, p)
    print(f"\n{name}")
    print(f"  Doğruluk                          : %{accuracy_score(y, p) * 100:.1f}")
    print(f"  Riskli eti yakalama (recall)      : %{recall_score(y, p) * 100:.1f}   <- en önemli")
    print(f"  'Riskli' dediğinde haklı (precision): %{precision_score(y, p) * 100:.1f}")
    print(f"  F1                                : {f1_score(y, p):.3f}")

best = max(f1s, key=f1s.get)
pr = probas[best]
print(f"\nSeçilen model: {best}")

p = (pr >= 0.5).astype(int)
cm = confusion_matrix(y, p)
print("\nKarışıklık matrisi (satır=gerçek, sütun=tahmin):")
print("                 tahmin TAZE   tahmin RİSKLİ")
print(f"  gerçek TAZE    {cm[0, 0]:>10}   {cm[0, 1]:>12}")
print(f"  gerçek RİSKLİ  {cm[1, 0]:>10}   {cm[1, 1]:>12}")

# Güvenlik odaklı eşik: riskli eti kaçırmamak için eşiği düşür
print("\nEşik ayarı (eşik düştükçe riskli eti daha çok yakalarsın, ama taze eti daha çok riskli sanar):")
print("  eşik   doğruluk   riskli-yakalama   taze-yanlış-alarm")
for th in (0.5, 0.4, 0.3, 0.2):
    q = (pr >= th).astype(int)
    fa = np.mean(q[y.values == 0] == 1)
    print(f"  {th:.1f}    %{accuracy_score(y, q) * 100:5.1f}      %{recall_score(y, q) * 100:5.1f}            %{fa * 100:5.1f}")

print("\nEt parçası bazında doğruluk (parça eğitimde yokken):")
print(pd.Series(p == y.values).groupby(cuts.values).mean().sort_values().round(3).to_string())

# ------------------------------------------------------------ final model
final = candidates[best]().fit(X, y)
out = os.path.join(BASE, "et_taze_riskli.joblib")
joblib.dump({"model": final, "features": FEATURES, "names": NAMES, "threshold": 0.5}, out, compress=3)
print(f"\nModel kaydedildi: {out}")


# ------------------------------------------------------------ tahmin örneği
def tahmin_et(olcum: dict, esik: float = 0.5):
    """olcum: {'MQ3':..,'MQ4':..,'MQ5':..,'MQ135':..,'MQ137':..}"""
    m = joblib.load(out)
    row = pd.DataFrame([olcum])[m["features"]]
    risk = float(m["model"].predict_proba(row)[0, 1])
    return ("RİSKLİ" if risk >= esik else "TAZE"), risk


ornek = df[SENSORS].iloc[[100]].iloc[0].to_dict()   # veri setinden örnek bir ölçüm
sonuc, risk = tahmin_et(ornek)
print(f"\nÖrnek tahmin -> {sonuc} (riskli olasılığı: %{risk * 100:.0f}) | gerçek etiket: {NAMES[int(y.iloc[100])]}")
