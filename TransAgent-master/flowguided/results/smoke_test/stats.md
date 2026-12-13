# Pilot istatistikleri (otomatik)

## python2java (2 görev)

| Varyant | Değerlendirilen | Geçen | CA (/N) | CA (değerlendirilen) | Derleme hatası | Çalışma zamanı hatası | Yanlış çıktı | Kod yok | Diğer | Ort. prompt token | Ort. süre (sn) | Medyan süre (sn) | Toplam süre (dk) | BLOCK uyumu |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| v0 | 2 | 0 | 0.0% | 0.0% | 2 | 0 | 0 | 0 | 0 | 575 | 918.2 | 918.2 | 30.6 | - |
| v1 | 2 | 2 | 100.0% | 100.0% | 0 | 0 | 0 | 0 | 0 | 1302 | 1082.0 | 1082.0 | 36.1 | 86% |
| v2 | 2 | 2 | 100.0% | 100.0% | 0 | 0 | 0 | 0 | 0 | 1388 | 2288.2 | 2288.2 | 76.3 | 86% |

Makalenin kayıtlı ICT çalıştırması (fp16, aynı görevler): 2/2 (100.0%)

### V0 ile eşleştirilmiş karşılaştırma (McNemar exact)

| Varyant | Eşleşen görev | İkisi de geçti | Sadece varyant geçti | Sadece V0 geçti | İkisi de kaldı | p |
|---|---|---|---|---|---|---|
| v1 | 2 | 0 | 2 | 0 | 0 | 0.500 |
|  | `distMoney` | varyant geçti, V0 kaldı (compile_error) | | | | |
|  | `chocolateDistribution` | varyant geçti, V0 kaldı (compile_error) | | | | |
| v2 | 2 | 0 | 2 | 0 | 0 | 0.500 |
|  | `distMoney` | varyant geçti, V0 kaldı (compile_error) | | | | |
|  | `chocolateDistribution` | varyant geçti, V0 kaldı (compile_error) | | | | |

### Akış şemaları

- Kod akış şeması (V1): 2/2 üretildi; ortalama 7.0 blok, 4 koşul düğümü, 4 tanesine yes/no etiketi, Joern süresi ortalama 6 sn
- Pseudocode akış şeması (V2): 2/2 yapı kontrolünden geçti, 0 v2_failed; toplam 2 çağrı (0 yeniden üretim), toplam 5.5 dk

