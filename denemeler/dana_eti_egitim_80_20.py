"""ATİ: seçilen modellerle yaklaşık %80 eğitim, %20 test.

Çalıştırma: python dana_eti_egitim_80_20.py
Gerekli paketler: pandas openpyxl scikit-learn joblib
"""

from pathlib import Path

import joblib
import pandas as pd
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, f1_score
from sklearn.model_selection import GroupShuffleSplit
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


# 1. Excel sayfalarını okuyup ölçüm serisinin adını saklıyoruz.
klasor = Path(__file__).resolve().parent
sayfalar = pd.read_excel(klasor / "ATI_Dana_Eti_Veri_Seti.xlsx", sheet_name=None)
tablolar = []
for ad, tablo in sayfalar.items():
    tablo["Seri"] = ad
    tablolar.append(tablo)
veri = pd.concat(tablolar, ignore_index=True)

# 2. Üç sensör donanımımız içindir; 11 sensör yalnız karşılaştırmadır.
sensor_gruplari = {
    "3_sensor": ["MQ3", "MQ135", "MQ137"],
    "11_sensor": ["MQ135", "MQ136", "MQ137", "MQ138", "MQ2", "MQ3",
                  "MQ4", "MQ5", "MQ6", "MQ8", "MQ9"]
}
for sutun in sensor_gruplari["11_sensor"] + ["Label"]:
    veri[sutun] = pd.to_numeric(veri[sutun], errors="coerce")
onceki = len(veri)
veri = veri.dropna(subset=sensor_gruplari["11_sensor"] + ["Label"]).copy()
print("Çıkarılan eksik/geçersiz satır:", onceki - len(veri))
if veri.empty or not veri["Label"].isin([1, 2, 3, 4]).all():
    raise ValueError("Veriyi kontrol edin: Label 1, 2, 3 veya 4 olmalı.")
veri["Label"] = veri["Label"].astype(int)

# 3. Teste seri sayısının %20'sine en yakın tam sayı kadar seri ayırıyoruz.
# 12 x 0.20 = 2.4 -> 2 test serisi, 10 eğitim serisi.
# Eşit uzunluklu serilerde gerçek oran %83.33 / %16.67 olur.
# Tam %80 / %20 uğruna aynı seriyi iki tarafa bölmüyoruz.
test_serisi_sayisi = max(1, round(veri["Seri"].nunique() * 0.20))
ayirici = GroupShuffleSplit(n_splits=1, test_size=test_serisi_sayisi, random_state=42)
egitim_index, test_index = next(ayirici.split(veri, groups=veri["Seri"]))
egitim = veri.iloc[egitim_index]
test = veri.iloc[test_index]
assert set(egitim["Seri"]).isdisjoint(set(test["Seri"]))
if set(egitim["Label"]) != {1, 2, 3, 4} or set(test["Label"]) != {1, 2, 3, 4}:
    raise ValueError("Ayrımda eksik sınıf var; serileri kontrol edin.")
print("Eğitim serileri:", egitim["Seri"].unique().tolist())
print("Test serileri:", test["Seri"].unique().tolist())
print(f"Eğitim: {len(egitim)} satır (%{100 * len(egitim) / len(veri):.2f})")
print(f"Test: {len(test)} satır (%{100 * len(test) / len(veri):.2f})")

# 4. Önceki karşılaştırmada bulunan ayarları sabit tutuyoruz.
# Yeni test sonucuna bakarak ayar araması yapmıyoruz.
sonuc_klasoru = klasor / "output" / "dana_eti_80_20"
sonuc_klasoru.mkdir(parents=True, exist_ok=True)
sinif_adlari = ["Çok iyi", "İyi", "Kabul edilebilir", "Bozulmuş"]
sonuclar = []
for sensor_adi, sensorler in sensor_gruplari.items():
    if sensor_adi == "3_sensor":
        agirlik, yaprak, c = None, 5, 1.0
    else:
        agirlik, yaprak, c = "balanced", 1, 0.1

    modeller = {
        "extra_trees": ExtraTreesClassifier(
            n_estimators=100, class_weight=agirlik, min_samples_leaf=yaprak,
            random_state=42, n_jobs=-1),
        "lojistik_regresyon": make_pipeline(
            StandardScaler(), LogisticRegression(C=c, max_iter=2000))
    }
    for model_adi, model in modeller.items():
        ad = f"{sensor_adi}_{model_adi}"
        print("\nEğitiliyor:", ad, flush=True)
        model.fit(egitim[sensorler], egitim["Label"])
        tahmin = model.predict(test[sensorler])
        dogruluk = accuracy_score(test["Label"], tahmin)
        f1 = f1_score(test["Label"], tahmin, average="macro")
        rapor = classification_report(test["Label"], tahmin, labels=[1, 2, 3, 4],
                                      target_names=sinif_adlari, zero_division=0)
        print(f"Test doğruluğu: %{dogruluk * 100:.2f}; macro F1: {f1:.3f}")
        print(rapor)
        matris = pd.DataFrame(confusion_matrix(test["Label"], tahmin, labels=[1, 2, 3, 4]),
                              index=sinif_adlari, columns=sinif_adlari)
        matris.to_csv(sonuc_klasoru / f"{ad}_matris.csv", encoding="utf-8-sig")
        (sonuc_klasoru / f"{ad}_rapor.txt").write_text(rapor, encoding="utf-8")
        joblib.dump(model, sonuc_klasoru / f"{ad}.joblib")
        sonuclar.append({"Model": ad, "Test_dogruluk": dogruluk, "Test_macro_F1": f1})

# Bölünmeyi ve gerçek oranları sonuçlarla birlikte saklıyoruz.
bolunme = veri[["Seri"]].drop_duplicates().copy()
bolunme["Bolum"] = bolunme["Seri"].apply(
    lambda seri: "egitim" if seri in set(egitim["Seri"]) else "test")
bolunme.to_csv(sonuc_klasoru / "seri_ayrimi.csv", index=False, encoding="utf-8-sig")
ozet = pd.DataFrame(sonuclar)
ozet.to_csv(sonuc_klasoru / "sonuc_ozeti.csv", index=False, encoding="utf-8-sig")
notlar = (f"Hedef yaklaşık %80/%20; gerçek eğitim oranı %{100 * len(egitim) / len(veri):.2f}, "
          f"test oranı %{100 * len(test) / len(veri):.2f}.\n"
          "Bunlar daha önce incelenmiş serilerdir; yeni ve bağımsız test değildir.\n"
          "Test ayrımı değiştiği için önceki yüzdelerle doğrudan iyileşme kıyası yapılmaz.\n"
          "11 sensörlü modeller üç sensörlü donanımda kullanılamaz.\n")
(sonuc_klasoru / "ACIKLAMA.txt").write_text(notlar, encoding="utf-8")
print("\n", ozet.to_string(index=False))
print(notlar)
print("Kayıt klasörü:", sonuc_klasoru)
