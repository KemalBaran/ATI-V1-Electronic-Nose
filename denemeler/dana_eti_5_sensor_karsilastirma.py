"""MQ4 ve MQ5 etkisi: kayitli seri ayrimi ve sabit model ayarlari."""
from pathlib import Path
import json
import pandas as pd
import sklearn
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import accuracy_score, f1_score, classification_report, confusion_matrix

root = Path(__file__).resolve().parent
out = root / 'output' / 'dana_eti_5_sensor_karsilastirma'
out.mkdir(parents=True, exist_ok=True)
sheets = pd.read_excel(root / 'ATI_Dana_Eti_Veri_Seti.xlsx', sheet_name=None)
data = pd.concat([df.assign(Seri=name) for name, df in sheets.items()], ignore_index=True)
all_sensors = ['MQ135', 'MQ136', 'MQ137', 'MQ138', 'MQ2', 'MQ3', 'MQ4', 'MQ5', 'MQ6', 'MQ8', 'MQ9']
for col in all_sensors + ['Label']:
    data[col] = pd.to_numeric(data[col], errors='coerce')
before = len(data)
data = data.dropna(subset=all_sensors + ['Label']).copy()
assert data.Label.isin([1, 2, 3, 4]).all()
data.Label = data.Label.astype(int)
split = pd.read_csv(root / 'output/dana_eti_80_20/seri_ayrimi.csv')
assert split.Seri.is_unique and set(split.Seri) == set(data.Seri)
assert set(split.Bolum) == {'egitim', 'test'}
train_names = set(split.loc[split.Bolum == 'egitim', 'Seri'])
test_names = set(split.loc[split.Bolum == 'test', 'Seri'])
assert train_names.isdisjoint(test_names)
train = data[data.Seri.isin(train_names)]
test = data[data.Seri.isin(test_names)]
assert set(train.Label) == set(test.Label) == {1, 2, 3, 4}
groups = {'3_sensor': ['MQ3', 'MQ135', 'MQ137'],
          '5_sensor': ['MQ3', 'MQ135', 'MQ137', 'MQ4', 'MQ5']}
names = ['Çok iyi', 'İyi', 'Kabul edilebilir', 'Bozulmuş']
rows = []
details = {}
for group, sensors in groups.items():
    models = {
        'extra_trees': ExtraTreesClassifier(n_estimators=100, class_weight=None,
            min_samples_leaf=5, random_state=42, n_jobs=-1),
        'lojistik_regresyon': make_pipeline(StandardScaler(), LogisticRegression(C=1.0, max_iter=2000))
    }
    for name, model in models.items():
        key = f'{group}_{name}'
        print('Training:', key, flush=True)
        model.fit(train[sensors], train.Label)
        pred = model.predict(test[sensors])
        row = dict(model=key, accuracy=accuracy_score(test.Label, pred),
                   macro_f1=f1_score(test.Label, pred, average='macro'))
        rows.append(row)
        details[key] = classification_report(test.Label, pred, labels=[1,2,3,4],
            target_names=names, zero_division=0, output_dict=True)
        report = classification_report(test.Label, pred, labels=[1,2,3,4], target_names=names, zero_division=0)
        (out / f'{key}_rapor.txt').write_text(report, encoding='utf-8')
        details[key]['confusion_matrix'] = confusion_matrix(test.Label, pred, labels=[1,2,3,4]).tolist()
        print(row, flush=True)

previous = pd.read_csv(root / 'output/dana_eti_80_20/sonuc_ozeti.csv').set_index('Model')
for row in rows[:2]:
    assert abs(row['accuracy'] - previous.loc[row['model'], 'Test_dogruluk']) < 1e-10
    assert abs(row['macro_f1'] - previous.loc[row['model'], 'Test_macro_F1']) < 1e-10
metadata = dict(sklearn_version=sklearn.__version__, train_rows=len(train), test_rows=len(test),
    dropped_rows=before-len(data), train_series=sorted(train_names), test_series=sorted(test_names),
    sensors=groups, results=rows, reports=details,
    note='Same previously inspected test series; exploratory comparison, not a new independent test. Fixed settings from the three-sensor baseline; no tuning on test data. No hardware validation.')
(out / 'sonuclar.json').write_text(json.dumps(metadata, ensure_ascii=False, indent=2), encoding='utf-8')
pd.DataFrame(rows).to_csv(out / 'sonuc_ozeti.csv', index=False, encoding='utf-8-sig')
print('Verified previous baseline; results saved:', out)
