# Pilot raporu: ICT'ye akış şeması eklemek (Python→Java)

Tarih: 12 Aralık 2026. Model: `deepseek-coder:6.7b-instruct` (Ollama, Q4_0, CPU), `temperature=0`, `num_ctx=6144`.
Kapsam: yalnızca Initial Code Translator (ICT). SynEF, Code Aligner ve SemEF çalışmadı.

> **Eksik:** Plandaki ikinci yön olan **C++→Java çalıştırılmadı**. Bu rapor yalnızca Python→Java'nın 30 görevini kapsar.

## 1. Özet

- **V1 (kod akış şeması) en yüksek sonucu verdi: 14/30.** V0 ve V2 11/30'da kaldı.
- **Fark istatistiksel olarak anlamlı değil** (McNemar exact p = 0,45). 30 görevlik bu sonuç yalnızca yön gösterir.
- **V2 (pseudocode akış şeması) fayda göstermedi** ve toplamda V0'ın yaklaşık 4 katı süre harcadı.
- **Derleme hatalarının hepsinde (33/33) parametre tipi yanlış.** Prompt hedef fonksiyonun yalnızca adını veriyor, tiplerini vermiyor. Akış şeması da bu bilgiyi eklemiyor.

## 2. Başarı oranı (CA)

| Yön | V0 (orijinal prompt) | V1 (+ kod DOT) | V2 (+ pseudocode DOT) |
|---|---|---|---|
| Python→Java | 11/30 (%36,7) | **14/30 (%46,7)** | 11/30 (%36,7) |
| C++→Java | çalıştırılmadı | çalıştırılmadı | çalıştırılmadı |

- V2'de 3 görevin akış şeması üretilemedi; bunlar 30 üzerinden başarısız sayıldı. Yalnızca değerlendirilen 27 görevde: V0 10, V1 12, V2 11.
- V2 üretilemeyen görevlerde V0 kullanılsaydı sonuç 12/30 olurdu.
- Referans: makalenin kayıtlı ICT çıktıları (fp16 model) aynı 30 görevde 14/30 geçiyor.

## 3. Hata türleri

| Varyant | pass | compile error | wrong output | runtime error | other |
|---|---|---|---|---|---|
| V0 (30) | 11 | 13 | 5 | 0 | 1 |
| V1 (30) | 14 | 11 | 4 | 0 | 1 |
| V2 (27) | 11 | 9 | 4 | 2 | 1 |

**Parametre tipi:** Her çevirinin parametre tipleri referans Java imzasıyla karşılaştırıldı.

| | V0 | V1 | V2 |
|---|---|---|---|
| Parametre tipi yanlış | 13 | 11 | 9 |
| Bunlardan compile error | 13 | 11 | 9 |
| Parametre tipi doğru | 17 | 19 | 18 |
| Bunlardan geçen | 11 (%65) | 14 (%74) | 11 (%61) |

Tipik örnek: test `int[][]` gönderiyor, model `List<List<Integer>>` yazıyor. Bazı çevirilerde tip hatasına ek olarak başka derleme hataları da var.

**"other" satırı (`scoreOfString`):** Bir ortam sorunu. Testin Python kaynağı `more_itertools` istiyor, paket bizim ortamda kurulu değil. Üç varyantın Java çıktısı da referansla aynı. Paket kurulu olsaydı sonuçlar 12 / 15 / 12 olurdu; fark değişmezdi. `minimumDistance` görevinde de referans Java kodu aynı `INST_ERROR` durumunu alıyor, yani bu görev de şu anki ortamda geçemez. Üç varyant orada zaten derlenmiyor.

## 4. V0 ile eşleştirilmiş karşılaştırma (McNemar exact)

| Varyant | Ortak görev | İkisi de geçti | Sadece varyant | Sadece V0 | İkisi de kaldı | p |
|---|---|---|---|---|---|---|
| V1 | 30 | 9 | 5 | 2 | 14 | 0,453 |
| V2 | 27 | 7 | 4 | 3 | 13 | 1,000 |

n = 30 küçük olduğu için bu testler yalnızca yön gösterir.

- **Sadece V1 geçti:** `longestSubarray`, `maximumSum`, `countPairs2` (V0: compile error); `pickGifts`, `candyShop` (V0: wrong output)
- **Sadece V0 geçti (V1'e karşı):** `ForYou` (wrong output), `minRectanglesToCoverPoints` (compile error)
- **Sadece V2 geçti:** `satisfiesConditions`, `longestSubarray`, `pickGifts`, `candyShop`
- **Sadece V0 geçti (V2'ye karşı):** `ForYou`, `minDifference`, `numberOfSubstrings`

## 5. Akış şemaları ve BLOCK uyumu

| | V1 | V2 |
|---|---|---|
| Üretilen şema | 30/30 | 27/30 |
| BLOCK yorumlarına uyum (ortalama) | %76 | %71 |

**V2'nin başarısız olduğu 3 görev:** `countPairs2`, `minimumAverage`, `minimumPushes2`. Üçünde de model tek bir bloğu (ilk ikisinde tek satırlık bir comprehension, `minimumPushes2`'de iki satırlık bir blok) birden çok düğüme böldü, yani yapıyı değiştirdi. Yapı kontrolü bunları reddetti. 30 görev için toplam 39 dönüşüm çağrısı yapıldı (9 yeniden üretim).

## 6. Maliyet

| | V0 | V1 | V2 |
|---|---|---|---|
| Ortalama prompt token | 532 | 1274 | 1427 |
| Çağrı başına ortalama / medyan süre | 74 / 67 sn | 138 / 133 sn | 139 / 141 sn |
| Çeviri toplamı | 37 dk | 69 dk | 63 dk |
| Pseudocode dönüşümü | - | - | 88 dk |
| **Toplam LLM süresi** | **37 dk** | **69 dk** (1,9 kat) | **151 dk** (4,1 kat) |

V1'in Joern adımı görev başına ortalama 9 sn sürüyor ve LLM kullanmıyor. Süreler bu dizüstü bilgisayara özgüdür.

## 7. Örnekler

**Akış şeması yardımcı oldu**

1. `candyShop` (V1 ve V2 geçti, V0 wrong output). Python: `s = set(el for el in candies)`. V0 boş bir `HashSet` oluşturup doldurmayı atladı, sonuç hep `2147483647` çıktı. V1 kümeyi bir döngüyle doldurdu.
2. `pickGifts` (V1 ve V2 geçti, V0 wrong output). Python, negatif sayılarla min-heap kullanıyor. V0 değerleri negatif yaptı ama kuyruğu da `reverseOrder()` ile ters çevirdi; iki ters çevirme birbirini bozdu. V1 düz `PriorityQueue` kullandı.
3. `longestSubarray` (V1 ve V2 geçti, V0 compile error). V0 `List<Integer> arr`, V1 ve V2 `int[] arr` yazdı. Akış şemasında tip bilgisi bulunmadığından bu kazanç şemanın içeriğinden değil, prompt'un değişmesinden kaynaklanıyor olabilir.

**Akış şeması zarar verdi**

1. `ForYou` (V0 geçti, V1 ve V2 wrong output). Python, sıralamadan önce `diff.pop()` ile son elemanı atıyor. V0 bunu `Arrays.sort(diff, 0, n)` ile karşıladı. V1 bütün diziyi sıraladı. V2'nin şeması "Remove the last element of `diff`" dediği hâlde çeviri yine yanlış çıktı.
2. `numberOfSubstrings` (V0 ve V1 geçti, V2 runtime error). V2 listeyi sabit boyutlu bir `int[]` yaptı, sona `n` eklemeyi atladı ve `i` değişkenini sıfırlamadan yeniden kullandı.

## 8. Yorum

- V1 umut verici, ama üstünlüğü 7 farklı görevdeki 5'e 2'lik sonuca dayanıyor. Bu, şansla açıklanabilecek bir fark.
- V1'in kazandığı 5 görevin 3'ü doğru parametre tipinden geliyor. Şema tip bilgisi taşımadığı için bu kazancın büyük örneklemde korunacağı kesin değil. `candyShop` ve `pickGifts` ise mantık düzeyinde düzelmeler.
- V2'nin doğal dil etiketleri bu modelde ek fayda göstermedi. Etiketleri çeviren de aynı 6.7B model olduğundan ayrıntı kaybolabiliyor. Flow2Code daha güçlü bir modelle farklı sonuç verebilir; bunu ölçmedik.
- Parametre tipi hataları, tam TransAgent pipeline'ındaki SynEF'in düzeltmeye çalıştığı türden hatalar. Yani ICT'deki fark, tam pipeline'ın sonunda küçülebilir.

## 9. Sonuçların güvenilirliği: bulunan ve düzeltilen hatalar

Bu tabloya birkaç düzeltmeden sonra ulaşıldı. Düzeltmeler üç varyanta da aynı şekilde uygulandı.

| Sorun | Etkisi | Çözüm |
|---|---|---|
| Ollama'daki GGUF'ta pre-tokenizer bilgisi eksik | Prompt yanlış token'lara bölünüyordu | Prompt doğru kurallarla token'lanıp `llama-server`'a token id olarak gönderiliyor (`tokfix.py`) |
| Model yanıtın ortasında BOS token'ı üretiyor | `}` kayboluyor ya da yanıt yarıda kesiliyordu | BOS üretimi yasaklandı |
| BOS yasağı 8 çeviride bozuk karakter (`U+FFFD`) bıraktı, 5'i V0'da | V0'ı haksız yere düşürüyordu | Tek başına geçersiz bayt token'ları da yasaklandı, 8 çeviri yeniden üretildi |
| `if …: break` koşullarında yes/no okları tersti (bizim hatamız) | 2 görevin V1/V2 şemaları yanlıştı | `dot_gen.py` düzeltildi, 2 görev yeniden üretildi; geçen/kalan sonucu değişmedi |

Her aşamadaki sonuçlar (geçen görev):

| Koşu | V0 | V1 | V2 |
|---|---|---|---|
| `results/pilot/` (hatalı tokenizer) | 8 | 10 | 10 |
| `results/pilot_fixed/` (tokenizer + BOS yasağı) | 10 | 14 | 11 |
| `results/pilot_final/` (bozuk karakterler düzeldi) | 11 | 14 | 11 |
| **`results/pilot_final_dotfix/` (bu rapor)** | **11** | **14** | **11** |

Son kontrol: 87 çevirinin hiçbirinde bozuk karakter, eksik parantez, token sınırında kesilme ya da timeout yok. BOS'un neden üretildiği kanıtlanmadı. Makalenin 210 Python→Java çıktısında eksik parantez bulunmadığı için sıkıştırılmış modelden şüpheleniyoruz.

## 10. Plandan sapmalar ve sınırlar

- **C++→Java çalıştırılmadı.**
- `num_ctx` planda 8192 idi, 6144 kullanıldı (önceki TransAgent çalıştırmasıyla aynı). En uzun prompt 2368 token olduğu için hiçbir çağrı sınıra yaklaşmadı.
- Pseudocode dönüşümünün çıktı sınırı 1024 yerine 2048 token. Çeviri çağrıları 1024'te kaldı.
- V2 yeniden üretimlerinde reddedilme nedeni prompt'a ekleniyor; aynı prompt tekrar edecekse deneme yapılmıyor.
- Blok numaraları `BLOCK_0`'dan başlıyor (Code Aligner ile aynı).
- Testler veri setinde kayıtlı testlerdir.
- Önceki tam TransAgent çalıştırması **Java→Python** idi (stage 1: 160/200). Yönler farklı olduğu için bu pilotla doğrudan karşılaştırılamaz. O çalıştırma da hatalı tokenizer ile yapılmıştı.

## 11. Önerilen sonraki adım

1. Önce **C++→Java pilotunu** çalıştırmak (30 görev, V0/V1/V2; Python→Java hızıyla yaklaşık 4,5 saat). V1'in önde olması ikinci yönde de görülürse sonuç daha inandırıcı olur.
2. Tam deneye geçilirse varyant olarak **V1**. V2 daha pahalı ve bu pilotta fayda göstermedi.
3. Ayrı bir fikir olarak: prompt'a hedef fonksiyonun tam imzasını eklemek, akış şemasından daha fazla görev kurtarabilir. Ancak bu TransAgent'ın orijinal prompt'unu değiştirir, o yüzden ayrı bir varyant olarak ölçülmeli.

Tam deney başlatılmadı.

## Dosyalar

Bu klasörde: `python2java/<v0|v1|v2>/<görev>.{java,log,json}`, `dot/python2java/`, `llm_calls.jsonl`, `summary.csv`, `stats.md`. Görev listesi: `flowguided/pilot_ids_python2java.json` (seed 42).
