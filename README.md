# OCR Studio – Belge İyileştirme ve OCR Optimizasyonu

## Projenin Amacı

Bu proje, bozulmuş belge görüntülerinin klasik görüntü işleme yöntemleriyle iyileştirilmesini ve optik karakter tanıma (OCR) başarısının artırılmasını amaçlamaktadır. Farklı yöntemler ve parametreler karşılaştırılarak OCR hata oranlarının azaltılması hedeflenmiştir.

## Projenin İşlem Zinciri

Proje, birbirini tamamlayan dört modülden oluşan bütünleşik bir görüntü işleme sistemi olarak tasarlanmıştır. Her görüntü işleme aşamasının çıktısı bir sonraki aşamanın girdisi olarak kullanılır.

Modüller tek başlarına belirli iyileştirmeler sağlasa da nihai hedef, yöntemlerin sıralı ve bütünleşik biçimde uygulanmasıyla OCR başarısının artırılmasıdır.

**Bozulmuş Belge → Leke ve Gölge Giderme → Eğiklik Giderme → Gürültü ve Nokta Temizleme → İsteğe Bağlı Eşikleme → OCR → CER/WER Değerlendirmesi**

Optimizasyon arayüzü sayesinde her modülün yöntemi ve parametreleri ayrı ayrı değiştirilerek işlem zincirinin nihai çıktısı üzerindeki etkileri incelenebilir.

## Proje Modülleri

| Modül | Kullanılan yöntemler |
|---|---|
| Modül 1 – Leke ve Gölge Giderme | Gaussian filtre, medyan filtre, morfolojik kapama, arka plan normalizasyonu ve bölgesel eşikleme |
| Modül 2 – Eğiklik Giderme | Canny kenar tespiti, Hough dönüşümü ve projeksiyon profili |
| Modül 3 – Gürültü ve Nokta Temizleme | Morfolojik işlemler, medyan filtre, bağlı bileşen analizi ve karakter korumalı koşullu temizleme |
| Modül 4 – Optimizasyon Arayüzü | Otsu eşikleme, yerel adaptif eşikleme, etkileşimli parametre seçimi ve OCR karşılaştırması |

**Yöntem güncellemesi:** Ara raporda Modül 1 için planlanan morfolojik açma işlemi yerine, koyu renkli metin ve açık renkli arka plan yapısına uygun olarak morfolojik kapama işlemi kullanılmıştır. Bu değişiklik, metin bölgelerinin arka plan tahmini üzerindeki etkisini azaltmak amacıyla yapılmıştır.

## Veri Seti

Proje kapsamında ekip tarafından yapay zekâ destekli sentetik bir belge veri seti oluşturulmuştur. Veri seti, farklı belge bozulmalarının görüntü işleme yöntemleri ve OCR başarısı üzerindeki etkilerini incelemek amacıyla hazırlanmıştır.

- 45 temiz belge görüntüsü
- 45 bozulmuş belge görüntüsü
- 45 referans metin (Ground Truth)
- Toplam 135 dosya

Belgelerde leke, gölge, eğiklik, gürültü ve bulanıklık gibi farklı görüntü bozulmaları bulunmaktadır.

Yapay zekâ desteği veri setinin oluşturulmasında kullanılmıştır. Belge iyileştirme aşamalarında klasik görüntü işleme algoritmaları uygulanmıştır.

## Deney Sonuçları

OCR başarısı, Karakter Hata Oranı (CER) ve Kelime Hata Oranı (WER) metrikleri kullanılarak değerlendirilmiştir.

### Google Colab Deney Sonuçları

| İşlem aşaması | Ortalama CER (%) | Ortalama WER (%) |
|---|---:|---:|
| İşlenmemiş belgeler | 25,50 | 32,40 |
| Modül 1 sonrası | 14,92 | 22,03 |
| Modül 2 sonrası | 4,55 | 12,42 |
| Modül 3 sonrası | 2,76 | 9,68 |
| Modül 4 – Önerilen ayarlar | 2,76 | 9,68 |

Nihai işlem zincirinde başlangıç değerlerine göre:

- **CER oranında %89,18 azalma**
- **WER oranında %70,12 azalma**

Yöntem ve parametre seçimleri mevcut veri setindeki deneylere dayanmaktadır.

## Kullanılan Teknolojiler

- Python, OpenCV, NumPy
- Pandas, Matplotlib
- Tesseract OCR, Pytesseract, JiWER
- IPyWidgets, Google Colab
- Streamlit, GitHub

## Projenin Kullanımı

### Google Colab

`OCR_Projesi_Nihai.ipynb` dosyası Google Colab ortamında açılarak algoritmalar, yöntem karşılaştırmaları, deney sonuçları, grafikler ve optimizasyon arayüzü incelenebilir.

### Web Uygulaması

OCR Studio üzerinden:

- Veri setindeki belgeler seçilebilir.
- Görüntü işleme yöntemleri ve parametreleri değiştirilebilir.
- Orijinal ve işlenmiş görüntüler karşılaştırılabilir.
- CER ve WER değerleri incelenebilir.
- İşlenmiş görüntüler ve OCR metinleri indirilebilir.

**Canlı uygulama:** https://ocr-studio-group16.streamlit.app/

### Yerel Çalıştırma

Tesseract OCR ve Türkçe/İngilizce dil paketleri kurulduktan sonra aşağıdaki komutlar çalıştırılır:

`pip install -r requirements.txt`

`streamlit run app.py`

## Proje Ekibi

Grup 16 – Görüntü İşleme Dersi