# Java→Python · 1. aşama (Initial Code Translator) · tüm veri seti

Model: deepseek-coder-6.7b-instruct, Ollama 4-bit (Q4) kuantize, CPU (WSL, 12 GB RAM) · temperature 0
Süre: 3.9 saat (207 LLM çağrısı, medyan 60 sn/çağrı)

Veri dosyasında 207 satır var ama `source_Lan` benzersiz 200 örnek; karşılaştırma bu 200 örnek üzerinden.

| | Geçen | Oran |
|---|---|---|
| Canlı (Q4, CPU) | 160 / 200 | **80.0 %** |
| Makalenin kayıtlı çalıştırması (fp16, GPU) | 168 / 200 | **84.0 %** (makalede 207 satır üzerinden 84.5 %) |

Örnek bazında:

| | Makale geçti | Makale kaldı |
|---|---|---|
| **Canlı geçti** | 150 | 10 |
| **Canlı kaldı** | 18 | 22 |

- McNemar kesin testi: p = 0.185 → 4 puanlık fark istatistiksel olarak anlamlı değil.
- Başarısızlık türü (Python'da `compileResult=0` = çalıştırırken hata/çökme):
  canlı 19 çökme + 21 yanlış çıktı; makale 7 çökme + 25 yanlış çıktı.
  Kuantize model daha sık çalışmayan kod üretiyor; yanlış çıktı sayısı benzer.

Dosyalar: `deepseek_7B_inputOutput.jsonl` (her örneğin çevirisi ve sonucu), `llm_calls.jsonl` (tüm prompt/cevaplar), `run.log`.
