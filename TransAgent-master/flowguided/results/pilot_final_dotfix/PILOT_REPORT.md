# Pilot raporu: ICT'ye akış şeması eklemek (Python→Java ve C++→Java)

Tarih: 13 Aralık 2026. Model: `deepseek-coder:6.7b-instruct` (Ollama, Q4_0, CPU), `temperature=0`, `num_ctx=6144`.
Kapsam: yön başına 30 görev (seed 42), yalnızca Initial Code Translator (ICT). SynEF, Code Aligner ve SemEF çalışmadı.

## 1. Özet

- **Akış şeması toplamda fark yaratmadı:** V0 28/60, V1 29/60, V2 24/60.
- **V1'in etkisi yöne göre değişti.** Python→Java'da V0'dan 3 görev önde (14'e 11), C++→Java'da 2 görev geride (15'e 17).
- **V2 iki yönde de V0'ı geçemedi** ve yaklaşık 4 katı süre harcadı.
- **Hiçbir fark istatistiksel olarak anlamlı değil.** 30 görevlik sonuçlar yalnızca yön gösterir.
- **Asıl sorun parametre tipleri.** 77 derleme hatasının 71'inde parametre tipi yanlış. Prompt hedef fonksiyonun yalnızca adını veriyor, Java imzasını vermiyor.

## 2. Başarı oranı (CA)

| Yön | V0 (orijinal prompt) | V1 (+ kod DOT) | V2 (+ pseudocode DOT) | Makalenin ICT çıktıları (fp16), aynı görevler |
|---|---|---|---|---|
| Python→Java | 11/30 (%36,7) | **14/30 (%46,7)** | 11/30 (%36,7) | 14/30 |
| C++→Java | **17/30 (%56,7)** | 15/30 (%50,0) | 13/30 (%43,3) | 21/30 |
| **Toplam** | 28/60 (%46,7) | **29/60 (%48,3)** | 24/60 (%40,0) | 35/60 |

- Python→Java'da 3 görevin V2 şeması üretilemedi; bunlar başarısız sayıldı. Yalnızca V2'nin değerlendirildiği 27 görevde: V0 10, V1 12, V2 11. C++→Java'da 30 şemanın hepsi üretildi.
- V0, makalenin kayıtlı sonucunun iki yönde de altında (3 ve 4 görev). Sıkıştırılmış model (Q4_0) olası bir neden, ama ölçmedik.
- `minDifference` ve `numFactoredBinaryTrees` iki yönde de örnekleme girdi, yani 60 görev 58 farklı problemden oluşuyor.

## 3. Hata türleri

| Yön | Varyant | pass | compile error | wrong output | runtime error | other |
|---|---|---|---|---|---|---|
| Python→Java | V0 (30) | 11 | 13 | 5 | 0 | 1 |
| | V1 (30) | 14 | 11 | 4 | 0 | 1 |
| | V2 (27) | 11 | 9 | 4 | 2 | 1 |
| C++→Java | V0 (30) | 17 | 13 | 0 | 0 | 0 |
| | V1 (30) | 15 | 15 | 0 | 0 | 0 |
| | V2 (30) | 13 | 16 | 1 | 0 | 0 |

**Parametre tipi:** Her çevirinin parametre tipleri referans Java imzasıyla karşılaştırıldı.

| | Py→Java V0 | V1 | V2 | C++→Java V0 | V1 | V2 |
|---|---|---|---|---|---|---|
| Parametre tipi yanlış (hepsi compile error) | 13 | 11 | 9 | 12 | 13 | 13 |
| Parametre tipi doğru | 17 | 19 | 18 | 18 | 17 | 17 |
| Bunlardan geçen | 11 (%65) | 14 (%74) | 11 (%61) | 17 (%94) | 15 (%88) | 13 (%76) |

- Tipik örnek: test `int[]` gönderiyor, model `List<Integer>` yazıyor.
- C++→Java'da V1 ve V2, 4'er görevde parametreye Java'nın `Vector` tipini verdi; V0 bunu hiç yapmadı. Şema C++ tiplerini prompt'ta tekrar ettiği için model kaynağa daha bağlı kalmış olabilir (kanıtlanmadı).
- Parametre tipi doğru olduğu hâlde derlenmeyen 6 C++→Java çevirisinin 4'ünde dönüş tipi yanlış (`divisibilityArray` ×3, `resultArray` V2), 2'sinde Java'da hazır bulunmayan `Pair` sınıfı kullanılmış (`findTheCity` V1 ve V2).

**"other" satırı (`scoreOfString`, Python→Java):** Bir ortam sorunu. Testin Python kaynağı `more_itertools` istiyor, paket bizim ortamda kurulu değil. Üç varyantın Java çıktısı da referansla aynı. Paket kurulu olsaydı Python→Java 12 / 15 / 12 olurdu; fark değişmezdi. `minimumDistance` görevinde de referans Java kodu aynı `INST_ERROR` durumunu alıyor, yani bu görev şu anki ortamda geçemez; üç varyant orada zaten derlenmiyor. C++→Java'da referans Java kodu 30 görevin hepsinde geçiyor.

## 4. V0 ile eşleştirilmiş karşılaştırma (McNemar exact)

| Yön | Varyant | Ortak görev | İkisi de geçti | Sadece varyant | Sadece V0 | İkisi de kaldı | p |
|---|---|---|---|---|---|---|---|
| Python→Java | V1 | 30 | 9 | 5 | 2 | 14 | 0,453 |
| | V2 | 27 | 7 | 4 | 3 | 13 | 1,000 |
| C++→Java | V1 | 30 | 13 | 2 | 4 | 11 | 0,688 |
| | V2 | 30 | 11 | 2 | 6 | 11 | 0,289 |
| Toplam | V1 | 60 | 22 | 7 | 6 | 25 | 1,000 |
| | V2 | 57 | 18 | 6 | 9 | 24 | 0,607 |

n küçük olduğu için bu testler yalnızca yön gösterir.

**Python→Java**

- Sadece V1 geçti: `longestSubarray`, `maximumSum`, `countPairs2` (V0: compile error); `pickGifts`, `candyShop` (V0: wrong output)
- Sadece V0 geçti (V1'e karşı): `ForYou` (wrong output), `minRectanglesToCoverPoints` (compile error)
- Sadece V2 geçti: `satisfiesConditions`, `longestSubarray`, `pickGifts`, `candyShop`
- Sadece V0 geçti (V2'ye karşı): `ForYou`, `minDifference`, `numberOfSubstrings`

**C++→Java**

- Sadece V1 geçti: `checkIfPrerequisite`, `maxNumberOfAlloys` (V0: compile error)
- Sadece V0 geçti (V1'e karşı): `findKOr`, `triangleType`, `maxArrayValue`, `findTheCity` (hepsi compile error)
- Sadece V2 geçti: `checkIfPrerequisite`, `maxAbsoluteSum`
- Sadece V0 geçti (V2'ye karşı): `findKOr`, `triangleType`, `findTheCity`, `countSubmatrices`, `numFactoredBinaryTrees` (compile error); `maxArrayValue` (wrong output)

## 5. Akış şemaları ve BLOCK uyumu

| | Py→Java V1 | Py→Java V2 | C++→Java V1 | C++→Java V2 |
|---|---|---|---|---|
| Üretilen şema | 30/30 | 27/30 | 30/30 | 30/30 |
| BLOCK yorumlarına uyum (ortalama) | %76 | %71 | %82 | %82 |

- **V2'nin başarısız olduğu 3 görev (Python→Java):** `countPairs2`, `minimumAverage`, `minimumPushes2`. Üçünde de model tek bir bloğu birden çok düğüme böldü, yani yapıyı değiştirdi; yapı kontrolü bunları reddetti.
- **Dönüşüm çağrıları:** Python→Java'da 39 (9 yeniden üretim), C++→Java'da 30 (yeniden üretim yok).
- **Yapı kontrolü anlam hatasını yakalamıyor.** `maxArrayValue`'da (C++) pseudocode etiketi kodun `else` kısmını yanlış anlattı, kontrol yine de geçti (bkz. bölüm 7). Öteki etiketlerin anlamca doğruluğunu sistematik olarak kontrol etmedik.
- **Bilinen kusur:** `minLength` (C++) içindeki bir koşul üç satıra yayılıyor ve Code Aligner'ın blok bölmesi bunu ayırıyor, bu yüzden şeması karışık. Görev üç varyantta da geçti.

## 6. Maliyet

| | Py→Java V0 | V1 | V2 | C++→Java V0 | V1 | V2 |
|---|---|---|---|---|---|---|
| Ortalama prompt token | 532 | 1274 | 1427 | 585 | 1420 | 1493 |
| Çağrı başına ortalama / medyan (sn) | 74 / 67 | 138 / 133 | 139 / 141 | 71 / 61 | 134 / 113 | 137 / 119 |
| Çeviri toplamı (dk) | 37 | 69 | 63 | 35 | 67 | 68 |
| Pseudocode dönüşümü (dk) | - | - | 88 | - | - | 77 |
| **Toplam LLM süresi (dk)** | **37** | **69** (1,9 kat) | **151** (4,1 kat) | **35** | **67** (1,9 kat) | **146** (4,1 kat) |

Joern adımı görev başına ortalama 9 sn (Python) ve 5 sn (C++) sürüyor, LLM kullanmıyor. Süreler bu dizüstü bilgisayara özgüdür.

## 7. Örnekler

**Akış şeması kullanan varyant geçti, V0 kaldı**

1. `candyShop` (Python→Java, V1 ve V2; V0 wrong output). Python: `s = set(el for el in candies)`. V0 boş bir `HashSet` oluşturup doldurmayı atladı. V1 kümeyi bir döngüyle doldurdu.
2. `pickGifts` (Python→Java, V1 ve V2; V0 wrong output). Python, negatif sayılarla min-heap kullanıyor. V0 değerleri negatif yaptı ama kuyruğu da `reverseOrder()` ile ters çevirdi; iki ters çevirme birbirini bozdu. V1 düz `PriorityQueue` kullandı.
3. `checkIfPrerequisite` (C++→Java, V1 ve V2; V0 compile error). V0 `int[][]` yerine `List<List<Integer>>` yazdı. Ayrıca `Collections.nCopies(numCourses, new ArrayList<>())` ile bütün düğümlere aynı listeyi verdi, yani derlense de mantığı yanlış olacaktı. V1 ve V2 her düğüme ayrı liste oluşturdu.

**V0 geçti, akış şeması kullanan varyant kaldı**

1. `maxArrayValue` (C++→Java, V2 wrong output). Kod: `sum = nums[i] <= sum ? nums[i] + sum : nums[i]`. Pseudocode etiketi ise "otherwise, keep `sum` as is" diyor. V2 bu yanlış etikete uydu ve `else` kısmını attı. Hata çeviride değil, pseudocode dönüşümünde başladı.
2. `findTheCity` (C++→Java, V1 ve V2 compile error). V0, C++'taki `pair` yerine iki ayrı değişken kullandı. V1 ve V2 `Pair` sınıfını olduğu gibi taşıdı.
3. `ForYou` (Python→Java, V1 ve V2 wrong output). Python, sıralamadan önce `diff.pop()` ile son elemanı atıyor. V0 bunu `Arrays.sort(diff, 0, n)` ile karşıladı, V1 bütün diziyi sıraladı.

## 8. Yorum

- **V1'in Python→Java'daki üstünlüğü ikinci yönde tekrarlanmadı.** İki yön birlikte 7 görev kazandırdı, 6 görev kaybettirdi.
- **Kazanç ve kayıpların çoğu parametre tipinden geliyor.** C++→Java'da V0 ile V1'in ayrıldığı 6 görevin 5'inde fark, parametre tipinin doğru yazılıp yazılmaması. Bu, şemanın anlattığı kontrol akışıyla ilgili değil.
- **C++→Java'da şemanın düzeltebileceği az hata vardı.** V0'ın parametre ve dönüş tiplerini doğru yazdığı 17 görevin hepsi geçti.
- **Python→Java'da mantık düzeyinde düzelme örnekleri var** (`candyShop`, `pickGifts`), ama sayıları genel bir sonuç için az.
- **V2'de ek bir hata kaynağı var:** etiketleri çeviren de aynı 6.7B model. Flow2Code'un fikri daha güçlü bir modelle farklı sonuç verebilir; bunu ölçmedik.
- Tip hataları, tam TransAgent pipeline'ındaki SynEF'in düzeltmeye çalıştığı türden. ICT'deki farklar tam pipeline'ın sonunda değişebilir.

## 9. Sonuçların güvenilirliği: bulunan ve düzeltilen hatalar

Bu tabloya birkaç düzeltmeden sonra ulaşıldı. Tokenizer düzeltmeleri üç varyanta da aynı şekilde uygulandı. C++→Java baştan düzeltilmiş hâliyle çalıştı.

| Sorun | Etkisi | Çözüm |
|---|---|---|
| Ollama'daki GGUF'ta pre-tokenizer bilgisi eksik | Prompt yanlış token'lara bölünüyordu | Prompt doğru kurallarla token'lanıp `llama-server`'a token id olarak gönderiliyor (`tokfix.py`) |
| Model yanıtın ortasında BOS token'ı üretiyor | `}` kayboluyor ya da yanıt yarıda kesiliyordu | BOS üretimi yasaklandı |
| BOS yasağı 8 çeviride bozuk karakter (`U+FFFD`) bıraktı, 5'i V0'da | V0'ı haksız yere düşürüyordu | Tek başına geçersiz bayt token'ları da yasaklandı, 8 çeviri yeniden üretildi |
| `if …: break` koşullarında yes/no okları tersti (bizim hatamız) | 2 Python görevinin V1/V2 şemaları yanlıştı | `dot_gen.py` düzeltildi, 2 görev yeniden üretildi; geçen/kalan sonucu değişmedi |
| Döngü gövdesinin sonundaki `break` için aynı hata sürüyordu | `matrixConundrum` (C++) şeması yanlıştı | Kural yeniden yazıldı, C++→Java başlamadan önce düzeltildi; Python şemaları değişmedi |

Python→Java için her aşamadaki sonuçlar (geçen görev):

| Koşu | V0 | V1 | V2 |
|---|---|---|---|
| `results/pilot/` (hatalı tokenizer) | 8 | 10 | 10 |
| `results/pilot_fixed/` (tokenizer + BOS yasağı) | 10 | 14 | 11 |
| `results/pilot_final/` (bozuk karakterler düzeldi) | 11 | 14 | 11 |
| **`results/pilot_final_dotfix/` (bu rapor)** | **11** | **14** | **11** |

Son kontrol: iki yöndeki 177 çevirinin hiçbirinde bozuk karakter, eksik parantez, token sınırında kesilme ya da timeout yok. BOS'un neden üretildiği kanıtlanmadı. Makalenin 210 Python→Java çıktısında eksik parantez bulunmadığı için sıkıştırılmış modelden şüpheleniyoruz.

## 10. Plandan sapmalar ve sınırlar

- `num_ctx` planda 8192 idi, 6144 kullanıldı (önceki TransAgent çalıştırmasıyla aynı). En uzun çeviri prompt'u 2444 token olduğu için hiçbir çağrı sınıra yaklaşmadı.
- Pseudocode dönüşümünün çıktı sınırı 1024 yerine 2048 token. Çeviri çağrıları 1024'te kaldı.
- V2 yeniden üretimlerinde reddedilme nedeni prompt'a ekleniyor; aynı prompt tekrar edecekse deneme yapılmıyor.
- Blok numaraları `BLOCK_0`'dan başlıyor (Code Aligner ile aynı). C++ range-for döngüleri `LOOP_<satır>` düğümüyle gösteriliyor.
- Testler veri setinde kayıtlı testlerdir.
- Önceki çalıştırma **Java→Python** yönünde, tüm veri setiyle ama yalnızca ICT (stage 1) idi: 160/200, makalede 168/200. Yönler farklı olduğu için bu pilotla doğrudan karşılaştırılamaz. O çalıştırma da hatalı tokenizer ile yapılmıştı.

## 11. Önerilen sonraki adım

1. **Tam deneye hemen geçmemek.** Pilot, V1 ya da V2'nin V0'dan iyi olduğunu göstermedi.
2. **Önce küçük bir pilot daha:** prompt'a hedef fonksiyonun tam Java imzasını ekleyip V0 ile V1'i aynı 60 görevde karşılaştırmak (yaklaşık 3,5 saat). Tip hataları azalırsa şemanın çeviri mantığına etkisi daha net görülür. Bu, TransAgent'ın orijinal prompt'unu değiştirdiği için ayrı bir varyant olarak raporlanmalı.
3. Tam deney yine de istenirse: **V1**, iki yön birden, önce yalnızca ICT. V2'yi önermiyoruz.

Tam deney başlatılmadı. Kullanıcının karar vermesi gerekenler: hangi varyant, hangi yönler, tam TransAgent pipeline mı yoksa yalnızca ICT mi.

## Dosyalar

Bu klasörde: `<python2java|cpp2java>/<v0|v1|v2>/<görev>.{java,log,json}`, `dot/`, `llm_calls.jsonl`, `summary.csv`, `stats.md`. Görev listeleri: `flowguided/pilot_ids_python2java.json` ve `flowguided/pilot_ids_cpp2java.json` (seed 42). Raporun yalnızca Python→Java içeren eski hâli: `PILOT_REPORT_python2java.md`.
