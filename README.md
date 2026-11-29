# OCR Studio
Belge iyileştirme ve OCR optimizasyonu. Dört klasik görüntü işleme modülü, 45 bozulmuş belge ve CER/WER karşılaştırması.

## Yayınlama
GitHub deposuna bu klasörün içeriğini (gizli .streamlit klasörü dahil) yükleyin. Streamlit Community Cloud'da ana dosya olarak app.py seçin. packages.txt Tesseract ve Türkçe/İngilizce dil paketlerini kurar.

Yerel kullanım: Tesseract ve tur/eng dil paketlerini kurduktan sonra `pip install -r requirements.txt` ve `streamlit run app.py`.

Varsayılan sonuçlar sunucuda yeniden hesaplanır; Tesseract/OpenCV sürümleri Colab'dan farklıysa metrikler değişebilir. Öneriler aynı deney veri setinden seçilmiştir; bağımsız test sonucu değildir.

Veri seti: proje ekibinin sağladığı veri_seti_son(1).zip. Özgün kaynak ve paylaşım izni yayınlamadan önce ekip tarafından doğrulanmalıdır.
