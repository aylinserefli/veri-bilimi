| Senaryo | Doğruluk | Recall | F1 | ROC-AUC |
|---|---|---|---|---|
| Tekrarlar dahil (118.986 satır) | 0,798 | 0,552 | 0,669 | 0,886 |
| Tekrarlar silinmiş (78.173 satır) | 0,750 | 0,221 | 0,341 | 0,802 |

Veride yaklaşık %34 oranında birebir tekrar eden kayıt bulunmaktadır. Tekrarlı veriyle elde edilen skorlar iyimser olabilir; tekrarlar silindiğinde ROC-AUC 0,802'ye, recall 0,221'e düşmektedir. Gerçek performans muhtemelen iki senaryo arasındadır. Modelin eşik değeri (0,5) iptal yakalama oranı için optimize edilmemiştir, olasılıklar kalibre edilmemiştir.