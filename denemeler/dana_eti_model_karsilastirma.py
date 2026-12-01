"""ATİ - Dana eti tazeliği için başlangıç eğitim kodu.

Kurulum: python -m pip install pandas openpyxl scikit-learn joblib
Çalıştırma: python dana_eti_model_karsilastirma.py
"""

from pathlib import Path

import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier, ExtraTreesClassifier, HistGradientBoostingClassifier
from sklearn.neighbors import KNeighborsClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.naive_bayes import GaussianNB
from sklearn.dummy import DummyClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, f1_score
from sklearn.model_selection import GroupShuffleSplit, GroupKFold, GridSearchCV
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC


# 1. Excel dosyası bu Python dosyasıyla aynı klasörde olmalı.
klasor = Path(__file__).resolve().parent
dosya = klasor / "ATI_Dana_Eti_Veri_Seti.xlsx"
sayfalar = pd.read_excel(dosya, sheet_name=None)

# Her Excel sayfası ayrı bir ölçüm serisi. Sayfa adını da saklıyoruz.
tablolar = []
for sayfa_adi, tablo in sayfalar.items():
    tablo["Seri"] = sayfa_adi
    tablolar.append(tablo)

veri = pd.concat(tablolar, ignore_index=True)

# 2. Üç sensörlü düzenek ve 11 sensörlü karşılaştırma hazırlıyoruz.
# TVC ve Minute modele verilmez. Label ise tahmin edilecek sonuçtur.
sensorler = ["MQ3", "MQ135", "MQ137"]
tum_sensorler = ["MQ135", "MQ136", "MQ137", "MQ138", "MQ2", "MQ3",
                 "MQ4", "MQ5", "MQ6", "MQ8", "MQ9"]
gerekli_sutunlar = tum_sensorler + ["Label"]
for sutun in gerekli_sutunlar:
    veri[sutun] = pd.to_numeric(veri[sutun], errors="coerce")

onceki_satir = len(veri)
veri = veri.dropna(subset=gerekli_sutunlar).copy()
print("Eksik veya sayısal olmayan veriden dolayı çıkarılan satır:", onceki_satir - len(veri))
if veri.empty or not veri["Label"].isin([1, 2, 3, 4]).all():
    raise ValueError("Verileri kontrol edin: Label değerleri 1, 2, 3 veya 4 olmalı.")
veri["Label"] = veri["Label"].astype(int)

X = veri[sensorler]
y = veri["Label"]
gruplar = veri["Seri"]

# 3. Serilerin yaklaşık %25'i test için ayrılıyor (12 seriden 3'ü).
# Rastgele satır ayırmak, birbirine çok benzeyen ölçümleri iki tarafa
# dağıtır ve başarıyı olduğundan yüksek gösterebilir.
ayirici = GroupShuffleSplit(n_splits=1, test_size=0.25, random_state=42)
egitim_index, test_index = next(ayirici.split(X, y, groups=gruplar))

X_egitim = X.iloc[egitim_index]
X_test = X.iloc[test_index]
y_egitim = y.iloc[egitim_index]
y_test = y.iloc[test_index]

print("Eğitim serileri:", gruplar.iloc[egitim_index].unique())
print("Test serileri:", gruplar.iloc[test_index].unique())
print("Eğitim satırı:", len(X_egitim), "Test satırı:", len(X_test))
print("Sınıf dağılımı:\n", pd.DataFrame({
    "Eğitim": y_egitim.value_counts(), "Test": y_test.value_counts()
}).fillna(0).sort_index())
if set(y_egitim) != {1, 2, 3, 4} or set(y_test) != {1, 2, 3, 4}:
    raise ValueError("Bu ayrımda dört sınıfın tamamı bulunmuyor; seri ayrımını inceleyin.")

# 4. Ayarları yalnız eğitim serileri içinde karşılaştıracağız.
# GroupKFold, eğitimdeki 9 seriyi 3 gruba ayırır. Sırayla bir grup
# doğrulama için tutulur. Testteki 3 seri bu işleme hiç katılmaz.
# Kullanıcının hedefi doğruluk olduğu için ayarlar doğrulama doğruluğuna
# göre seçilir. Macro F1 da az sayıdaki sınıfları izlemek için raporlanır.
dogrulama = GroupKFold(n_splits=3)
egitim_gruplari = gruplar.iloc[egitim_index]
assert set(egitim_gruplari).isdisjoint(set(gruplar.iloc[test_index]))
for a, b in dogrulama.split(X_egitim, y_egitim, egitim_gruplari):
    assert set(egitim_gruplari.iloc[a]).isdisjoint(set(egitim_gruplari.iloc[b]))
    if set(y_egitim.iloc[a]) != {1, 2, 3, 4} or set(y_egitim.iloc[b]) != {1, 2, 3, 4}:
        raise ValueError("Doğrulama gruplarında eksik sınıf var; ayrımı inceleyin.")

# 5. Sonuçları yeni bir klasöre kaydederek önceki denemeyi koruyoruz.
siniflar = [1, 2, 3, 4]
sinif_adlari = ["Çok iyi", "İyi", "Kabul edilebilir", "Bozulmuş"]
sonuc_klasoru = klasor / "output" / "dana_eti_farkli_modeller"
sonuc_klasoru.mkdir(parents=True, exist_ok=True)
sonuclar = []

# Her zaman eğitimdeki en kalabalık sınıfı söyleyen basit karşılaştırma.
basit_model = DummyClassifier(strategy="most_frequent")
basit_model.fit(X_egitim, y_egitim)
basit_tahmin = basit_model.predict(X_test)
print(f"\nBasit yöntem doğruluğu: %{accuracy_score(y_test, basit_tahmin) * 100:.2f}")
sonuclar.append({"Sensor": "3_sensor", "Model": "hep_cogunluk",
                 "Test_dogruluk": accuracy_score(y_test, basit_tahmin),
                 "Test_macro_F1": f1_score(y_test, basit_tahmin, average="macro")})

sensor_gruplari = {"3_sensor": sensorler, "11_sensor": tum_sensorler}
for sensor_adi, secilen_sensorler in sensor_gruplari.items():
    X_egitim = veri.iloc[egitim_index][secilen_sensorler]
    X_test = veri.iloc[test_index][secilen_sensorler]

    # None: normal ağırlık; balanced: az olan sınıflara daha çok ağırlık.
    # Çok fazla ayar yerine başlangıç için dört seçenek deniyoruz.
    rf = RandomForestClassifier(n_estimators=100, random_state=42, n_jobs=-1)
    rf_ayarlar = {"class_weight": [None, "balanced"],
                  "max_depth": [8, None]}

    # Ölçekleme her doğrulama adımında sadece eğitim bölümünden öğrenilir.
    svm = make_pipeline(StandardScaler(), SVC(kernel="rbf"))
    svm_ayarlar = {"svc__class_weight": [None, "balanced"],
                   "svc__C": [1.0, 10.0]}

    # Yeni modeller için de küçük ve anlaşılır bir ayar listesi kullanıyoruz.
    modeller = {
        "random_forest": (rf, rf_ayarlar),
        "svm": (svm, svm_ayarlar),
        "extra_trees": (
            ExtraTreesClassifier(n_estimators=100, random_state=42, n_jobs=-1),
            {"class_weight": [None, "balanced"], "min_samples_leaf": [1, 5]}),
        "hist_gradient_boosting": (
            HistGradientBoostingClassifier(max_iter=100, early_stopping=False, random_state=42),
            {"max_leaf_nodes": [15, 31], "class_weight": [None, "balanced"]}),
        "knn": (make_pipeline(StandardScaler(), KNeighborsClassifier()),
                {"kneighborsclassifier__n_neighbors": [5, 25],
                 "kneighborsclassifier__weights": ["uniform", "distance"]}),
        "lojistik_regresyon": (
            make_pipeline(StandardScaler(), LogisticRegression(max_iter=2000)),
            {"logisticregression__C": [0.1, 1.0],
             "logisticregression__class_weight": [None, "balanced"]}),
        "karar_agaci": (DecisionTreeClassifier(random_state=42),
                        {"max_depth": [5, 10], "class_weight": [None, "balanced"]}),
        "naive_bayes": (make_pipeline(StandardScaler(), GaussianNB()),
                        {"gaussiannb__var_smoothing": [1e-9, 1e-5]})
    }
    for model_adi, (model, ayarlar) in modeller.items():
        ad = f"{sensor_adi}_{model_adi}"
        print("\nAyarlar deneniyor:", ad, flush=True)
        arama = GridSearchCV(model, ayarlar, cv=dogrulama,
                            scoring={"dogruluk": "accuracy", "macro_F1": "f1_macro"},
                            refit="dogruluk", n_jobs=1, error_score="raise", verbose=2)
        arama.fit(X_egitim, y_egitim, groups=egitim_gruplari)
        # Test verisi model ve ayar seçmek için kullanılmaz.
        en_iyi_model = arama.best_estimator_
        tahmin = en_iyi_model.predict(X_test)
        print("Seçilen ayarlar:", arama.best_params_)
        cv_f1 = arama.cv_results_["mean_test_macro_F1"][arama.best_index_]
        cv_std = arama.cv_results_["std_test_dogruluk"][arama.best_index_]
        print(f"Doğrulama doğruluğu: %{arama.best_score_ * 100:.2f}")
        print(f"Doğrulama macro F1: {cv_f1:.3f}")
        print(f"Test doğruluğu: %{accuracy_score(y_test, tahmin) * 100:.2f}")
        rapor = classification_report(y_test, tahmin, labels=siniflar,
                                      target_names=sinif_adlari, zero_division=0)
        print(rapor)
        matris = pd.DataFrame(confusion_matrix(y_test, tahmin, labels=siniflar),
                              index=sinif_adlari, columns=sinif_adlari)
        print("Karışıklık matrisi (satır: gerçek, sütun: tahmin):\n", matris)

        joblib.dump(en_iyi_model, sonuc_klasoru / f"{ad}.joblib")
        (sonuc_klasoru / f"{ad}_rapor.txt").write_text(rapor, encoding="utf-8")
        matris.to_csv(sonuc_klasoru / f"{ad}_matris.csv", encoding="utf-8-sig")
        pd.DataFrame(arama.cv_results_).to_csv(
            sonuc_klasoru / f"{ad}_ayarlar.csv", index=False, encoding="utf-8-sig")
        sonuclar.append({"Sensor": sensor_adi, "Model": model_adi,
                         "Dogrulama_dogruluk": arama.best_score_,
                         "Dogrulama_dogruluk_std": cv_std,
                         "Dogrulama_macro_F1": cv_f1,
                         "Test_dogruluk": accuracy_score(y_test, tahmin),
                         "Test_macro_F1": f1_score(y_test, tahmin, average="macro"),
                         "Ayarlar": str(arama.best_params_)})
        # Uzun çalışma sırasında tamamlanan sonuçlar da kaybolmasın.
        pd.DataFrame(sonuclar).to_csv(sonuc_klasoru / "sonuc_ozeti.csv",
                                     index=False, encoding="utf-8-sig")

ozet = pd.DataFrame(sonuclar)
ozet = ozet.sort_values(["Sensor", "Dogrulama_dogruluk"], ascending=[True, False])
ozet.to_csv(sonuc_klasoru / "sonuc_ozeti.csv", index=False, encoding="utf-8-sig")
print("\nSonuç özeti (değerler 0 ile 1 arasında):\n", ozet.to_string(index=False))
for sensor_adi in sensor_gruplari:
    adaylar = ozet[ozet["Sensor"] == sensor_adi].dropna(subset=["Dogrulama_dogruluk"])
    secilen = adaylar.iloc[0]
    print(f"\n{sensor_adi} için doğrulamaya göre seçilen model: {secilen['Model']}")
    print(f"Doğrulama: %{secilen['Dogrulama_dogruluk'] * 100:.2f}; "
          f"test: %{secilen['Test_dogruluk'] * 100:.2f}")
print("\nSonuç klasörü:", sonuc_klasoru)
print("11 sensör sonucu yalnız karşılaştırmadır; üç sensörlü donanımda kullanılamaz.")
print("Bu test daha önce incelendi; sonuçlar geliştirme karşılaştırmasıdır.")
print("Son başarıyı değerlendirmek için yeni, bağımsız ölçüm serileri gerekir.")
