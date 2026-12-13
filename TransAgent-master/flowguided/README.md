# flowguided: akış şeması güdümlü ilk çeviri (pilot)

TransAgent'ın Initial Code Translator (ICT) adımına kaynak kodun akış şemasını (Graphviz DOT) eklemenin ilk çeviriyi iyileştirip iyileştirmediğini ölçen pilot. Görev tanımı: `TransAgent_Flow2Code_Plan.md`. Sonuçlar ve yorum: `results/pilot_final_dotfix/PILOT_REPORT.md`.

`results/pilot/` ve `dot/` hatalı tokenizer ile yapılan ilk koşuya aittir (yalnızca Python→Java); karşılaştırma için saklanıyor, yeni sonuçlarla karıştırılmamalı. `results/pilot_tokfix/` yalnızca tokenizer'ı düzeltilmiş, BOS yasağı olmayan yarım koşudur (9 V0 görevi). `results/pilot_fixed/` BOS yasaklı ara koşudur: yasak 8 çeviride bozuk karakter (U+FFFD) bıraktı. `results/pilot_final_dotfix/` bu 8 çeviriyi yeniden üretir, kalanları `pilot_fixed`'den aynen alır; ayrıca `break`/`continue` koşullarındaki ters yes/no etiketleri düzeltilmiş iki görevin (`findMinimumTime`, `numberOfSubstrings`) V1/V2 sonuçlarını yeniler. Raporun dayandığı klasör budur. `results/pilot_final/` etiket düzeltmesinden önceki hâlidir.

Orijinal TransAgent dosyalarına dokunulmaz. Kod WSL'deki yamalı çalışma kopyasını (`~/transagent`, bkz. `live_run/`) içe aktarır: prompt'lar, örnek seçimi, kod çıkarma (`responseDeal`), derleme/çalıştırma (`Compile_and_Run`) ve blok bölme (`BasicBlock`, Code Aligner'ın kullandığı) oradan gelir.

| Dosya | Görev |
|---|---|
| `common.py` | Yollar, pipeline içe aktarma, Ollama istemcisi (`temperature=0`, `seed=0`, `num_ctx=6144`), veri yükleme, pilot görev seçimi (seed 42) |
| `tokfix.py` | Ollama'nın GGUF'undaki eksik pre-tokenizer bilgisini telafi eder: prompt'u DeepSeek-Coder'ın doğru tokenizer kurallarıyla token'lara böler, Ollama'nın `llama-server`'ına token id olarak gönderir; modelin yanıt ortasında ürettiği hatalı BOS token'ını yasaklar |
| `dot_gen.py` | V1: Joern CFG + Code Aligner blokları → kod akış şeması DOT |
| `pseudo.py` | V2: Flow2Code Ek Şekil 11 prompt'unun uyarlamasıyla etiketleri doğal dile çevirme + yapı kontrolü (en fazla 3 yeniden üretim) |
| `ict_flow.py` | V0/V1/V2 ICT prompt'ları ve repo'nun değerlendirmesi |
| `run_pilot.py` | Hepsini sırayla çalıştırır; kaldığı yerden devam eder |
| `report.py` | `summary.csv` ve `stats.md` |
| `start_pilot.sh` | Tam pilotu ön planda çalıştırır (terminal açık kalmalı; WSL kapanınca arka plan işleri ölüyor) |

WSL'de çalıştırma (pilot bittiğinde aynı komut eksik kalanları tamamlar):

```bash
bash "/mnt/c/Users/urald/OneDrive/Desktop/masaüstü/7. dönem ders notları/Software Engineering/TransAgent-master/flowguided/start_pilot.sh"
```

Çıktılar: `pilot_ids_<yön>.json`, `results/pilot_final_dotfix/dot/<yön>/<görev>.{code,pseudo}.dot`, `results/pilot_final_dotfix/` altında `<yön>/<varyant>/<görev>.{java,log,json}`, `llm_calls.jsonl`, `summary.csv`, `stats.md`.
