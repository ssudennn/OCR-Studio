class gr:
    @staticmethod
    def update(**kwargs):
        return kwargs

def web_bilgi(metin, uyari=""):

    return f"""
    <div class="info-box">
        {metin}
        <div class="warning">{uyari}</div>
    </div>
    """

def web_modul1(yontem, boyut):

    aciklamalar = {
        "Yok": "Leke ve gölge giderme işlemi uygulanmaz.",

        "Gaussian":
            "Gaussian filtre ile arka plan tahmin edilir "
            "ve normalizasyon uygulanır.",

        "Median":
            "Medyan filtre ile arka plan tahmin edilir "
            "ve normalizasyon uygulanır.",

        "Morfolojik":
            "Morfolojik kapama ile arka plan tahmin edilir "
            "ve normalizasyon uygulanır.",

        "Bölgesel Eşikleme":
            "Görüntünün farklı bölgelerine yerel "
            "eşikleme uygulanır."
    }

    onerilen = {
        "Gaussian": 101,
        "Median": 31,
        "Morfolojik": 101,
        "Bölgesel Eşikleme": 31
    }

    metin = aciklamalar[yontem]
    uyari = ""

    if yontem != "Yok":

        metin += (
            f"<br><b>Önerilen filtre boyutu:</b> "
            f"{onerilen[yontem]} × {onerilen[yontem]}"
        )

        if yontem == "Bölgesel Eşikleme":
            metin += "<br><b>Sabit C değeri:</b> 10"

        if boyut != onerilen[yontem]:
            uyari = "Önerilen filtre boyutundan farklı bir değer seçildi."

    if yontem != "Gaussian":
        uyari += (
            " Genel deneylerde Gaussian yöntemi "
            "daha başarılı sonuç vermiştir."
        )

    return (
        gr.update(visible=yontem != "Yok"),
        web_bilgi(metin, uyari)
    )

def web_modul2(yontem, step, hough):

    uyari = ""

    if yontem == "Projeksiyon":

        metin = """
        Farklı açılarda yatay piksel dağılımları
        incelenerek belgenin en uygun düzeltme
        açısı belirlenir.

        <br><b>Önerilen açı adımı:</b> 1°
        <br><b>Açı aralığı:</b> ±15°

        <br>Açı adımı, projeksiyon profili hesaplanırken
        denenen açılar arasındaki farkı belirler.
        """

        if step != 1.0:
            uyari = (
                "0,5° daha hassas tarama sağlar ancak "
                "örnek deneylerde 1° daha başarılıdır."
            )

    elif yontem == "Hough":

        metin = """
        Canny ile kenarlar tespit edilir.
        Hough dönüşümü ile çizgilerin açıları
        belirlenerek belgenin eğikliği düzeltilir.

        <div style="
            display:grid;
            grid-template-columns:1fr 1fr;
            gap:8px;
            margin:10px 0;
        ">
            <div><b>Önerilen Hough eşiği:</b> 50</div>
            <div><b>Canny alt eşik:</b> 50</div>
            <div><b>Canny üst eşik:</b> 150</div>
            <div><b>Açı aralığı:</b> ±15°</div>
        </div>

        Canny eşikleri ve açı aralığı sabittir.

        <br>Hough eşik değeri, çizgi tespiti için
        gereken minimum oy sayısını belirler.
        """

        if hough != 50:
            uyari = (
                "Örnek deneylerde Hough eşik değeri "
                "50 daha başarılı sonuç vermiştir."
            )

    else:

        metin = "Eğiklik giderme işlemi uygulanmaz."

    return (
        gr.update(visible=yontem == "Projeksiyon"),
        gr.update(visible=yontem == "Hough"),
        web_bilgi(metin, uyari)
    )

def web_modul3(yontem, alan, mesafe):

    uyari = ""

    if yontem == "Koşullu":

        metin = """
        Karakterlerin yapısını ve harf noktalarını
        koruyarak gürültüyü temizlemeyi amaçlar.

        Temizleme işlemi, piksel değişim oranı
        %0,10 veya üzerinde olduğunda uygulanır.

        Böylece gereksiz müdahalelerin önüne
        geçilmesi hedeflenir.
        """

    elif yontem == "Karakter Korumalı":

        metin = """
        Karakterlerin yapısını ve harf noktalarını
        koruyarak gürültüyü temizlemeyi amaçlar.

        Temizleme sonucu, piksel değişim oranına
        bağlı bir koşul olmadan kullanılır.
        """

        uyari = (
            "Toplu deneylerde koşulsuz temizleme "
            "ortalama WER değerini artırmıştır."
        )

    else:

        metin = "Gürültü ve nokta temizleme işlemi uygulanmaz."

    if yontem != "Yok":

        metin += """
        <br><b>Önerilen minimum alan:</b> 40 px²
        <br><b>Önerilen mesafe:</b> 5 px
        <br><b>Sabit oran:</b> 0,6
        """

        if alan != 40 or mesafe != 5:

            uyari += (
                " Önerilen parametrelerden farklı "
                "bir kombinasyon seçildi."
            )

            if yontem == "Koşullu":

                uyari += (
                    " Bu kombinasyon koşullu yöntemle "
                    "ayrıca toplu olarak doğrulanmamıştır."
                )

    return (
        gr.update(visible=yontem != "Yok"),
        gr.update(visible=yontem != "Yok"),
        web_bilgi(metin, uyari)
    )

def web_modul4(yontem, parametre):

    uyari = ""

    if yontem == "Yok":

        metin = """
        Önceki modüllerde iyileştirilen belgeye
        ek eşikleme uygulanmaz.

        Toplu deneylerde en düşük ortalama CER
        ve WER değerleri bu seçenekle elde edilmiştir.
        """

    elif yontem == "Otsu":

        metin = """
        Piksel yoğunluklarının dağılımına göre
        görüntünün tamamı için otomatik bir
        eşik değeri belirler.
        """

    else:

        metin = """
        Görüntünün farklı bölgeleri için yerel
        eşik değerleri hesaplar.

        Değişken aydınlatma koşullarında alternatif
        bir yöntem olarak kullanılabilir.

        <br><b>Önerilen adaptif kombinasyon:</b>
        51 × 51, C = 10

        <br>Pencere boyutu, yerel eşik hesabında
        kullanılan bölgenin büyüklüğünü belirler.

        <br>C, hesaplanan yerel eşik değerinden
        çıkarılan sabittir.
        """

    if yontem != "Yok":

        uyari = (
            "Genel deney sonuçlarına göre eşikleme "
            "yapılmaması daha başarılıdır. Seçilen yöntem "
            "belgeye özel iyileşme sağlayabilir."
        )

    if yontem == "Adaptif" and parametre != "51,10":

        uyari += (
            " Bu kombinasyon örnek belgelerde denenmiş "
            "ancak nihai toplu deneyde kullanılmamıştır."
        )

    return (
        gr.update(visible=yontem == "Adaptif"),
        web_bilgi(metin, uyari)
    )