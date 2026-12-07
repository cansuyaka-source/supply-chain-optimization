# supply-chain-optimization
# Metal Factory Supply Chain Optimization & Multi-Criteria Decision Analysis (MILP & AHP)

## 1. Proje Hakkında
Bu proje, bir metal fabrikasının tedarik zinciri operasyonlarını iyileştirmek amacıyla geliştirilmiş **Karma Tamsayılı Doğrusal Programlama (Mixed-Integer Linear Programming – MILP)** ve **Analitik Hiyerarşi Süreci (Analytic Hierarchy Process – AHP)** tabanlı bir optimizasyon ve karar destek uygulamasıdır.

Çalışmanın temel amacı; stok yönetimi, yurtiçi ve yurtdışı lojistik sağlayıcı seçimi ve hammadde taşıma stratejisi gibi stratejik kararları matematiksel modeller yardımıyla değerlendirmek ve tedarik zincirinin toplam maliyetini azaltacak en uygun alternatifleri belirlemektir.

Model, birbirini tamamlayan iki yöntemi kullanır:
- **MILP:** Belirlenen karar alternatifleri arasından maliyet ve mesafe açısından en uygun kombinasyonu bulur.
- **AHP:** Alternatifleri maliyet, müşteri, operasyon ve çevresel performans gibi birden fazla kriter üzerinden değerlendirir.

Bu sayede proje yalnızca maliyet odaklı bir optimizasyon sunmakla kalmaz, aynı zamanda stratejik kararların çok kriterli değerlendirilmesini de sağlar.

---

## 2. Problem Tanımı ve Karar Alanları
Model, entegre bir metal fabrikasının tedarik zinciri yapısı esas alınarak oluşturulmuştur. Fabrika, ana üretim tesisinden yurt içindeki **30** ve yurt dışındaki **10** farklı bölgeye (toplam **40** bölge) üç farklı çelik ürününün sevkiyatını gerçekleştirmektedir.

Optimizasyon kapsamında dört temel karar problemi ele alınmıştır:

### 2.1. Stok Politikası Seçimi
Üç farklı stok yönetimi senaryosu karşılaştırılmıştır:
- **Mevcut Durum:** Bölgesel stok noktalarında üç haftalık gözden geçirme periyoduyla yürütülen dağıtık stok yönetimi.
- **Alternatif 1:** Bölgesel depolarda haftalık gözden geçirme periyoduna dayalı dağıtık stok yönetimi.
- **Alternatif 2:** Stokların ana üretim tesisindeki merkezi depoda toplandığı merkezi stok yönetimi.

Merkezi stoklama senaryosunda, talep belirsizliklerinin birleştirilmesinden kaynaklanan **Risk Pooling** etkisi değerlendirilmiştir. Böylece toplam güvenlik stoğu ihtiyacının ve yıllık stok maliyetinin azaltılması hedeflenmiştir.

### 2.2. Yurtdışı Lojistik Firması Seçimi
Uluslararası sevkiyatlar için iki farklı deniz taşımacılığı firması değerlendirilmiştir:
- **Şirket A**
- **Şirket B**

Firmalar, verilen taşıma tarifeleri ve hesaplanan ortalama birim taşıma maliyetleri üzerinden karşılaştırılmıştır. Amaç, uluslararası dağıtım operasyonları için en düşük maliyetli taşıyıcıyı belirlemektir.

### 2.3. Yurtiçi Lojistik Firması Seçimi
Yurtiçi dağıtım operasyonları için üç farklı karayolu taşımacılığı firması değerlendirilmiştir:
- **Şirket 1**
- **Şirket 2**
- **Şirket 3**

Firmaların farklı taşıma miktarlarına göre belirlenen fiyat tarifeleri dikkate alınarak taşıma maliyetleri karşılaştırılmıştır.

### 2.4. Hammadde Taşıma Yöntemi Seçimi
Hammadde tedarikinde iki farklı taşıma stratejisi incelenmiştir:
- **Direct Shipping:** Her tedarikçiden fabrikaya ayrı ayrı taşıma yapılması.
- **Milk-Run:** Birden fazla tedarikçinin tek bir toplama rotası üzerinden ziyaret edilmesi.

İki yöntem, toplam taşıma mesafeleri üzerinden karşılaştırılmıştır. Böylece tedarik zincirindeki gereksiz taşıma mesafelerinin azaltılması hedeflenmiştir.

---

## 3. Matematiksel Optimizasyon Modeli (MILP)
Optimizasyon modeli Python programlama dili kullanılarak oluşturulmuş, matematiksel modelin kurulması ve çözülmesi için **PuLP** kütüphanesi ve **CBC (Coin-or Branch and Cut)** çözücüsünden yararlanılmıştır.

Modelde her karar grubu için ikili (*binary*) karar değişkenleri tanımlanmıştır.

### 3.1. Karar Değişkenleri

| Değişken | Açıklama |
| :--- | :--- |
| $x_i$ | $i$. stok politikasının seçilmesini gösterir. |
| $y_j$ | $j$. yurtdışı taşıma firmasının seçilmesini gösterir. |
| $z_k$ | $k$. yurtiçi taşıma firmasının seçilmesini gösterir. |
| $w_m$ | $m$. hammadde taşıma yönteminin seçilmesini gösterir. |

Tüm karar değişkenleri ikili olarak tanımlanmıştır:

$$x_i, y_j, z_k, w_m \in \{0, 1\}$$

Bir alternatif seçildiğinde ilgili değişken `1`, seçilmediğinde `0` değerini alır.

### 3.2. Birinci Aşama: Toplam Yıllık Maliyet Minimizasyonu
İlk aşamada stok yönetimi ve lojistik firma seçimlerinden kaynaklanan toplam yıllık parasal maliyetin minimize edilmesi amaçlanır:

$$\min Z_1 = \sum_i C_i^{\text{stok}} x_i + \sum_j C_j^{\text{yurtdışı}} y_j + \sum_k C_k^{\text{yurtiçi}} z_k$$

Burada:
- $C_i^{\text{stok}}$: İlgili stok politikasının yıllık stok maliyetini,
- $C_j^{\text{yurtdışı}}$: İlgili yurtdışı taşıma firmasının maliyetini,
- $C_k^{\text{yurtiçi}}$: İlgili yurtiçi taşıma firmasının maliyetini ifade eder.

Bu aşamanın sonucunda en düşük yıllık parasal maliyeti sağlayan karar kombinasyonu elde edilir. Bu optimum değer $Z_1^*$ olarak tanımlanır.

### 3.3. İkinci Aşama: Taşıma Mesafesinin Minimizasyonu
İkinci aşamada, birinci aşamada bulunan finansal optimum korunarak hammadde taşıma mesafesinin minimize edilmesi amaçlanır:

$$\min Z_2 = \sum_m D_m w_m$$

Kısıt:

$$Z_1 \le Z_1^* + \varepsilon$$

Burada:
- $D_m$: İlgili hammadde taşıma yönteminin toplam mesafesini,
- $Z_1^*$: Birinci aşamada bulunan minimum maliyet değerini,
- $\varepsilon$: Finansal optimum için izin verilen toleransı ifade eder.

Bu yaklaşım **sözlük sıralı (lexicographic) optimizasyon** olarak adlandırılır. Öncelik maliyet minimizasyonudur; ikinci aşamada ise bu finansal optimum bozulmadan taşıma mesafesi azaltılır.

> **Önemli modelleme notu:** Hammadde taşıma yöntemlerine ait parasal maliyet verisi bulunmuyorsa, taşıma mesafesi birinci aşamadaki dolar bazlı maliyet fonksiyonuna eklenmez. Mesafe, ikinci aşamada ayrı bir amaç fonksiyonu olarak ele alınır.

### 3.4. Model Kısıtları
Her karar grubunda yalnızca bir alternatifin seçilmesi gerekir:

- **Stok politikası seçimi:** $\sum_i x_i = 1$
- **Yurtdışı taşıma firması seçimi:** $\sum_j y_j = 1$
- **Yurtiçi taşıma firması seçimi:** $\sum_k z_k = 1$
- **Hammadde taşıma yöntemi seçimi:** $\sum_m w_m = 1$

Bu kısıtlar, modelin her karar alanı için yalnızca bir alternatif seçmesini garanti eder.

---

## 4. Stok Optimizasyonu ve Risk Pooling Yaklaşımı
Stok maliyetlerinin hesaplanmasında talep belirsizliği, güvenlik stoğu, gözden geçirme periyodu ve tedarik süresi dikkate alınmıştır.

Güvenlik stoğu aşağıdaki formülle hesaplanmıştır:

$$SS = z \sigma \sqrt{T + L}$$

Burada:
- $SS$: Güvenlik stoğu miktarı,
- $z$: Hedef hizmet seviyesine karşılık gelen standart normal dağılım katsayısı,
- $\sigma$: Talep standart sapması,
- $T$: Stok gözden geçirme periyodu,
- $L$: Tedarik süresidir.

Merkezi stoklama senaryosunda 40 bölgenin talep belirsizliği birleştirilerek **Risk Pooling** etkisi değerlendirilmiştir:

$$\sigma_c = \sqrt{40} \cdot \sigma$$

Bu yaklaşım, bağımsız talep değişkenliği varsayımı altında merkezi stok sisteminin güvenlik stoğu ihtiyacını hesaplamak için kullanılmıştır.

### Stok Optimizasyonu Sonuçları

| Stok Senaryosu | Yıllık Stok Maliyeti |
| :--- | :--- |
| Mevcut Durum | 5.706.000 $ |
| Alternatif 1 – Haftalık Dağıtık Stok | 2.679.053,25 $ |
| Alternatif 2 – Merkezi Stok | 1.441.439 $ |

Sonuçlara göre merkezi stoklama senaryosu, mevcut sisteme kıyasla yıllık stok maliyetinde önemli bir azalma sağlamıştır.

---

## 5. Taşıma ve Lojistik Optimizasyonu

### 5.1. Yurtdışı Taşıma
Yurtdışı sevkiyatlarda Şirket A ve Şirket B'nin kademeli taşıma fiyat tarifeleri değerlendirilmiştir.

| Firma | Hesaplanan Ortalama Birim Maliyet | Toplam Taşıma Maliyeti |
| :--- | :--- | :--- |
| Şirket A | 2,08 $ | 1.248.000 $ |
| Şirket B | 2,47 $ | 1.482.000 $ |

Verilen ortalama maliyet varsayımlarına göre **Şirket A** daha düşük taşıma maliyeti sunmaktadır.

### 5.2. Yurtiçi Taşıma
Yurtiçi karayolu taşımacılığında üç firma karşılaştırılmıştır.

| Firma | Hesaplanan Ortalama Birim Maliyet | Toplam Taşıma Maliyeti |
| :--- | :--- | :--- |
| Şirket 1 | 2,58 $ | 1.550.000 $ |
| Şirket 2 | 1,933 $ | 1.159.800 $ |
| Şirket 3 | 2,00 $ | 1.200.000 $ |

Hesaplanan ortalama maliyetlere göre **Şirket 2** en düşük maliyetli yurtiçi taşıma alternatifi olarak belirlenmiştir.

> **Not:** Taşıma maliyetleri, çalışmada kullanılan ortalama birim maliyet ve toplam sevkiyat miktarı varsayımlarına dayanmaktadır.

### 5.3. Hammadde Taşıma Stratejisi
Hammadde tedarikinde iki taşıma yöntemi mesafe açısından karşılaştırılmıştır.

| Taşıma Yöntemi | Toplam Mesafe |
| :--- | :--- |
| Direct Shipping | 36 birim |
| Milk-Run | 19 birim |

**Milk-Run** yöntemi, toplam taşıma mesafesini yaklaşık **%47,2** oranında azaltmaktadır:

$$\text{Mesafe Azalışı} = \frac{36 - 19}{36} \times 100 \approx 47,2\%$$

Bu sonuç, Milk-Run yönteminin rota konsolidasyonu sayesinde taşıma mesafesini azaltma potansiyelini göstermektedir.

---

## 6. Çok Kriterli Karar Analizi (AHP)
MILP modeli, tanımlanan parasal maliyetler ve mesafe hedefi üzerinden optimum karar kombinasyonunu belirler. Ancak tedarik zinciri kararları yalnızca maliyet üzerinden değerlendirilmemelidir.

Bu nedenle projede MILP sonuçlarını stratejik açıdan değerlendirmek amacıyla **Analitik Hiyerarşi Süreci (AHP)** kullanılmıştır. AHP kapsamında:
1. Karar problemi hiyerarşik bir yapıya ayrılmıştır.
2. Ana kriterler ve alt kriterler belirlenmiştir.
3. Kriterlerin göreli önem dereceleri ikili karşılaştırma matrisleriyle hesaplanmıştır.
4. Kriter ağırlıkları elde edilmiştir.
5. Alternatifler ağırlıklı puanları üzerinden değerlendirilmiştir.
6. İkili karşılaştırma matrislerinin tutarlılığı, **Tutarlılık Oranı (CR)** ile kontrol edilmiştir.

Tutarlılık oranının kabul edilebilir sınırda olması, karşılaştırmaların iç tutarlılığını değerlendirmek için kullanılmıştır. AHP, MILP'nin yerine geçen bir optimizasyon modeli değildir; MILP'nin maliyet odaklı sonuçlarını daha geniş bir karar perspektifinden değerlendiren tamamlayıcı bir çok kriterli karar verme yöntemidir.

### AHP Alternatif Değerlendirme Sonuçları

| Alternatif | AHP Puanı |
| :--- | :--- |
| Mevcut Durum | 4,78 |
| Alternatif 1 | 6,67 |
| Alternatif 2 | 8,20 |

AHP değerlendirmesinde en yüksek puanı **Alternatif 2 – Merkezi Stoklama** almıştır.

---

## 7. Genel Sonuçlar
Çalışmada geliştirilen MILP modeli ve AHP değerlendirmesi sonucunda aşağıdaki bulgular elde edilmiştir:
- **Stok Yönetimi:** Merkezi stoklama, yıllık stok maliyetini **5.706.000 $** seviyesinden **1.441.439 $** seviyesine düşürmüştür.
- **Yurtdışı Lojistik:** Verilen ortalama maliyet varsayımlarına göre **Şirket A** en uygun alternatif olarak belirlenmiştir.
- **Yurtiçi Lojistik:** **Şirket 2**, en düşük hesaplanan ortalama taşıma maliyetini sunmuştur.
- **Hammadde Tedariki:** **Milk-Run** yöntemi, Direct Shipping'e kıyasla toplam taşıma mesafesini yaklaşık **%47,2** azaltmıştır.
- **AHP Değerlendirmesi:** Merkezi stoklama senaryosu **8,20** puan ile en yüksek alternatif skorunu elde etmiştir.

Genel olarak sonuçlar, merkezi stok yönetimi ve uygun lojistik sağlayıcı seçiminin tedarik zinciri maliyetlerini azaltma potansiyelini ortaya koymaktadır. AHP sonuçları da merkezi stoklama alternatifinin çok kriterli değerlendirmede öne çıktığını göstermektedir.

---

## 8. Kullanılan Teknolojiler
- **Python:** Model geliştirme ve hesaplama süreçleri
- **PuLP:** Karma tamsayılı doğrusal programlama modelinin kurulması
- **CBC Solver:** Optimizasyon probleminin çözülmesi
- **AHP:** Çok kriterli karar analizi
- **Matematiksel Modelleme:** Maliyet minimizasyonu ve karar değişkenlerinin oluşturulması

---

## 9. Kurulum ve Çalıştırma
Projeyi yerel bilgisayarınızda çalıştırmak için aşağıdaki adımları izleyebilirsiniz:

1. Depoyu klonlayın:
   ```bash
   git clone [https://github.com/](https://github.com/)<kullanici-adin>/metal-plant-supply-chain-milp.git
   cd metal-plant-supply-chain-milp
