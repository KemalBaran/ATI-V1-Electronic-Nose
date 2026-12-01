"""
ATI Dana Eti Veri Seti - Et tazelik sınıflandırma modeli
=========================================================
Veri : 12 dana kesimi x 2220 dakika, 11 adet MQ gaz sensörü
Hedef: Label (1..4)  -> bakteri sayısına (TVC, log CFU/g) göre tazelik sınıfı
         1: TVC < 3 | 2: 3-4 | 3: 4-5 | 4: >= 5 (bozulmuş)

Tasarım kararları
-----------------
* TVC ve Minute ÖZELLİK OLARAK KULLANILMAZ:
    - Label doğrudan TVC'den türetilmiş (sızıntı olur).
    - Minute de etiketle neredeyse birebir örtüşüyor (zaman aralıkları), model sensörleri
      öğrenmek yerine zamanı ezberler.
* Değerlendirme "Leave-One-Cut-Out" (bir kesimi tamamen test et) ile yapılır.
  Ardışık dakikalar birbirine çok benzediği için rastgele train/test bölmesi
  yapay olarak %99 doğruluk verir; gerçek performansı yansıtmaz.
* Bu yüzden "yeni, hiç görülmemiş bir et parçasında" ne kadar çalışır sorusu ölçülür.

Gerekli paketler: pip install pandas scikit-learn matplotlib joblib openpyxl
Kullanım:  python train_model.py [veri_yolu.xlsx]
"""
import os
import sys
import warnings

import joblib
import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.ensemble import (ExtraTreesClassifier, HistGradientBoostingClassifier,
                              RandomForestClassifier, RandomForestRegressor)
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (ConfusionMatrixDisplay, accuracy_score, confusion_matrix,
                             f1_score, mean_absolute_error, r2_score)
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

warnings.filterwarnings("ignore")

# Excel dosyası varsayılan olarak bu betikle AYNI KLASÖRDE aranır.
# Başka yerdeyse: DATA = r"C:\tam\yol\ATI_Dana_Eti_Veri_Seti.xlsx" yazabilirsin.
BASE = os.path.dirname(os.path.abspath(__file__))
DATA = sys.argv[1] if len(sys.argv) > 1 else os.path.join(BASE, "ATI_Dana_Eti_Veri_Seti.xlsx")
OUT = BASE  # model ve grafik betiğin yanına kaydedilir
SENSORS = ["MQ135", "MQ136", "MQ137", "MQ138", "MQ2", "MQ3", "MQ4", "MQ5", "MQ6", "MQ8", "MQ9"]
CLASS_NAMES = {1: "1 (<3 log)", 2: "2 (3-4)", 3: "3 (4-5)", 4: "4 (>=5, bozuk)"}
CV_STRIDE = 3  # CV eğitiminde her 3. dakika (komşu dakikalar neredeyse aynı; hız için)
SEED = 42

# --------------------------------------------------------------------- veri
xl = pd.ExcelFile(DATA)
frames = []
for sheet in xl.sheet_names:
    d = xl.parse(sheet)
    d["Cut"] = sheet.split(".", 1)[1]
    frames.append(d)
df = pd.concat(frames, ignore_index=True)
X, y, tvc, cuts = df[SENSORS], df["Label"], df["TVC"], df["Cut"]
print(f"Veri: {df.shape[0]} satır, {cuts.nunique()} kesim, eksik değer: {int(df.isna().sum().sum())}")
print("Sınıf dağılımı:", y.value_counts(normalize=True).sort_index().round(3).to_dict())


# ------------------------------------------------- Leave-One-Cut-Out yardımcısı
def loco_predict(make_model, target):
    pred = np.zeros(len(df), dtype=float)
    for c in cuts.unique():
        te = (cuts == c).values
        tr_idx = np.where(~te)[0][::CV_STRIDE]
        m = make_model().fit(X.iloc[tr_idx], target.iloc[tr_idx])
        pred[te] = m.predict(X[te])
    return pred


candidates = {
    "Lojistik Regresyon": lambda: make_pipeline(StandardScaler(), LogisticRegression(max_iter=3000)),
    "Random Forest": lambda: RandomForestClassifier(100, min_samples_leaf=3, n_jobs=-1, random_state=SEED),
    "Extra Trees": lambda: ExtraTreesClassifier(100, min_samples_leaf=3, n_jobs=-1, random_state=SEED),
    "Hist. Gradient Boosting": lambda: HistGradientBoostingClassifier(max_depth=4, learning_rate=0.05,
                                                                    max_iter=200, random_state=SEED),
}

print("\n=== Model karşılaştırma (Leave-One-Cut-Out, 12 kat) ===")
results, preds = {}, {}
for name, mk in candidates.items():
    p = loco_predict(mk, y).astype(int)
    preds[name] = p
    results[name] = (accuracy_score(y, p), f1_score(y, p, average="macro"))
    print(f"{name:26s} doğruluk={results[name][0]:.3f}  makro-F1={results[name][1]:.3f}")

best = max(results, key=lambda k: results[k][1])
print(f"\nSeçilen model: {best}")
p_best = preds[best]

print("\nKesim bazında doğruluk (o kesim hiç eğitimde yokken):")
per_cut = pd.Series(p_best == y.values).groupby(cuts.values).mean().sort_values()
print(per_cut.round(3).to_string())
print("\nKarışıklık matrisi (satır=gerçek, sütun=tahmin):")
print(confusion_matrix(y, p_best))
off_by_one = np.mean(np.abs(p_best - y.values) <= 1)
print(f"\n±1 sınıf toleransıyla doğruluk: {off_by_one:.3f}")

# --------------------------------------------------- TVC regresyonu (ek)
print("\n=== Ek: TVC (log CFU/g) regresyonu, Leave-One-Cut-Out ===")
reg_mk = lambda: RandomForestRegressor(80, min_samples_leaf=3, n_jobs=-1, random_state=SEED)
p_tvc = loco_predict(reg_mk, tvc)
print(f"R2={r2_score(tvc, p_tvc):.3f}  MAE={mean_absolute_error(tvc, p_tvc):.3f} log CFU/g")

# ----------------------------------------------------------- final model
print("\nFinal model tüm veriyle eğitiliyor...")
final_clf = candidates[best]().fit(X, y)
final_reg = RandomForestRegressor(150, min_samples_leaf=3, n_jobs=-1, random_state=SEED).fit(X, tvc)
joblib.dump({"classifier": final_clf, "tvc_regressor": final_reg, "features": SENSORS,
             "class_names": CLASS_NAMES}, os.path.join(OUT, "et_tazelik_modeli.joblib"))

# ------------------------------------------------------------- grafikler
fig, ax = plt.subplots(1, 3, figsize=(17, 4.8))
ConfusionMatrixDisplay.from_predictions(
    y, p_best, display_labels=[CLASS_NAMES[i] for i in (1, 2, 3, 4)],
    normalize="true", values_format=".2f", cmap="Blues", ax=ax[0], colorbar=False)
ax[0].set_title(f"{best}\nKarışıklık matrisi (satır-normalize)")
ax[0].tick_params(axis="x", rotation=20)

per_cut.plot.barh(ax=ax[1], color="#4C78A8")
ax[1].set_xlim(0, 1); ax[1].set_xlabel("Doğruluk")
ax[1].set_title("Kesim bazında doğruluk\n(kesim eğitimde yokken)")

if hasattr(final_clf, "feature_importances_"):
    imp = pd.Series(final_clf.feature_importances_, index=SENSORS).sort_values()
    imp.plot.barh(ax=ax[2], color="#F58518")
    ax[2].set_title("Sensör önemleri"); ax[2].set_xlabel("Önem")
else:
    ax[2].axis("off")
plt.tight_layout()
plt.savefig(os.path.join(OUT, "sonuclar.png"), dpi=130)

# --------------------------------------------------------- örnek kullanım
print("\nÖrnek: modeli yükleyip tahmin yapma")
print("  m = joblib.load('et_tazelik_modeli.joblib')")
print("  m['classifier'].predict(yeni_df[m['features']])")
print("Bitti.")