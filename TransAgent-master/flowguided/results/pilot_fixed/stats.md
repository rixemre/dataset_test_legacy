# Pilot istatistikleri (otomatik)

## python2java (30 görev)

| Varyant | Değerlendirilen | Geçen | CA (/N) | CA (değerlendirilen) | Derleme hatası | Çalışma zamanı hatası | Yanlış çıktı | Kod yok | Diğer | Ort. prompt token | Ort. süre (sn) | Medyan süre (sn) | Toplam süre (dk) | BLOCK uyumu |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| v0 | 30 | 10 | 33.3% | 33.3% | 15 | 0 | 4 | 0 | 1 | 532 | 74.1 | 67.2 | 37.0 | - |
| v1 | 30 | 14 | 46.7% | 46.7% | 11 | 0 | 4 | 0 | 1 | 1274 | 135.7 | 128.6 | 67.9 | 77% |
| v2 | 27 | 11 | 36.7% | 40.7% | 10 | 2 | 3 | 0 | 1 | 1427 | 142.1 | 140.7 | 64.0 | 72% |

Makalenin kayıtlı ICT çalıştırması (fp16, aynı görevler): 14/30 (46.7%)

### V0 ile eşleştirilmiş karşılaştırma (McNemar exact)

| Varyant | Eşleşen görev | İkisi de geçti | Sadece varyant geçti | Sadece V0 geçti | İkisi de kaldı | p |
|---|---|---|---|---|---|---|
| v1 | 30 | 8 | 6 | 2 | 14 | 0.289 |
|  | `longestSubarray` | varyant geçti, V0 kaldı (compile_error) | | | | |
|  | `pickGifts` | varyant geçti, V0 kaldı (wrong_output) | | | | |
|  | `ForYou` | V0 geçti, varyant kaldı (wrong_output) | | | | |
|  | `candyShop` | varyant geçti, V0 kaldı (wrong_output) | | | | |
|  | `sumOfPower` | varyant geçti, V0 kaldı (compile_error) | | | | |
|  | `countPairs2` | varyant geçti, V0 kaldı (compile_error) | | | | |
|  | `maximumSum` | varyant geçti, V0 kaldı (compile_error) | | | | |
|  | `minRectanglesToCoverPoints` | V0 geçti, varyant kaldı (compile_error) | | | | |
| v2 | 27 | 6 | 5 | 3 | 13 | 0.727 |
|  | `satisfiesConditions` | varyant geçti, V0 kaldı (compile_error) | | | | |
|  | `longestSubarray` | varyant geçti, V0 kaldı (compile_error) | | | | |
|  | `pickGifts` | varyant geçti, V0 kaldı (wrong_output) | | | | |
|  | `ForYou` | V0 geçti, varyant kaldı (wrong_output) | | | | |
|  | `candyShop` | varyant geçti, V0 kaldı (wrong_output) | | | | |
|  | `sumOfPower` | varyant geçti, V0 kaldı (compile_error) | | | | |
|  | `minDifference` | V0 geçti, varyant kaldı (compile_error) | | | | |
|  | `numberOfSubstrings` | V0 geçti, varyant kaldı (runtime_error) | | | | |

### Akış şemaları

- Kod akış şeması (V1): 30/30 üretildi; ortalama 8.2 blok, 79 koşul düğümü, 79 tanesine yes/no etiketi, Joern süresi ortalama 10 sn
- Pseudocode akış şeması (V2): 27/30 yapı kontrolünden geçti, 3 v2_failed; toplam 39 çağrı (9 yeniden üretim), toplam 84.6 dk
  - `countPairs2`: nodes added: BLOCK_2; edges differ; missing BLOCK_1->END; added BLOCK_1->BLOCK_2, BLOCK_2->END | nodes added: BLOCK_2, BLOCK_3, BLOCK_4; edges differ; missing BLOCK_1->END; added BLOCK_1->BLOCK_2, BLOCK_2->BLOCK_1 [no], BLOCK_2->BLOCK_3 [yes], BLOCK_3->BLOC | nodes added: BLOCK_2, BLOCK_3, BLOCK_4; edges differ; missing BLOCK_1->END; added BLOCK_1->BLOCK_2, BLOCK_2->BLOCK_1 [no], BLOCK_2->BLOCK_3 [yes], BLOCK_3->BLOC
  - `minimumAverage`: nodes added: BLOCK_3; edges differ; missing BLOCK_2->END; added BLOCK_2->BLOCK_3, BLOCK_3->END | nodes added: BLOCK_3; edges differ; missing BLOCK_2->END; added BLOCK_2->BLOCK_3, BLOCK_3->END
  - `minimumPushes2`: nodes added: BLOCK_2; edges differ; missing BLOCK_1->END; added BLOCK_1->BLOCK_2, BLOCK_2->END | nodes added: BLOCK_2; edges differ; missing BLOCK_1->END; added BLOCK_1->BLOCK_2, BLOCK_2->END

