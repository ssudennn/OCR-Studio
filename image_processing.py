import cv2
import numpy as np
from jiwer import cer, wer

def normalize_text(text):
    return " ".join(text.split())

def calculate_metrics(reference, prediction):

    reference = normalize_text(reference)
    prediction = normalize_text(prediction)

    cer_value = cer(reference, prediction) * 100
    wer_value = wer(reference, prediction) * 100

    return cer_value, wer_value

def arka_plan_normalizasyonu(gray, background):
    return cv2.divide(gray, np.maximum(background, 1), scale=255)

def leke_golge_gider(image, kernel_size=101):

    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    background = cv2.GaussianBlur(
        gray, (kernel_size, kernel_size), 0
    )

    result = cv2.divide(
        gray, np.maximum(background, 1), scale=255
    )

    return result

def aci_duzelt(image, angle):

    h, w = image.shape[:2]
    matrix = cv2.getRotationMatrix2D((w / 2, h / 2), angle, 1)

    return cv2.warpAffine(
        image, matrix, (w, h),
        flags=cv2.INTER_LINEAR,
        borderMode=cv2.BORDER_CONSTANT,
        borderValue=255
    )

def hough_aci(image, canny_low=50, canny_high=150,
              hough_threshold=80, max_angle=15):

    edges = cv2.Canny(image, canny_low, canny_high)

    lines = cv2.HoughLinesP(
        edges, 1, np.pi / 180,
        threshold=hough_threshold,
        minLineLength=50,
        maxLineGap=20
    )

    angles = []

    if lines is not None:
        for x1, y1, x2, y2 in lines.reshape(-1, 4):

            angle = np.degrees(np.arctan2(y2-y1, x2-x1))
            angle = (angle + 90) % 180 - 90

            if abs(angle) <= max_angle:
                angles.append(angle)

    return float(np.median(angles)) if angles else 0.0

def projeksiyon_aci(image, max_angle=15, step=0.5):

    _, binary = cv2.threshold(
        image, 0, 255,
        cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU
    )

    best_angle, best_score = 0.0, -1

    for angle in np.arange(-max_angle, max_angle + step, step):

        rotated = aci_duzelt(255 - binary, angle)
        profile = np.sum(rotated < 128, axis=1)
        score = np.var(profile)

        if score > best_score:
            best_score = score
            best_angle = angle

    return float(best_angle)

def egiklik_gider(image, method="Projeksiyon",
                  step=1.0, max_angle=15,
                  canny_low=50, canny_high=150,
                  hough_threshold=50):

    if method == "Hough":
        angle = hough_aci(
            image,
            canny_low=canny_low,
            canny_high=canny_high,
            hough_threshold=hough_threshold,
            max_angle=max_angle
        )
    elif method == "Projeksiyon":
        angle = projeksiyon_aci(
            image, max_angle=max_angle, step=step
        )
    else:
        raise ValueError("Geçersiz yöntem")

    return aci_duzelt(image, angle)

def karakter_korumali_temizle(image, min_area=40,
                              mesafe=5, min_ratio=0.6):

    _, binary = cv2.threshold(
        image, 0, 255,
        cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU
    )

    count, labels, stats, _ = cv2.connectedComponentsWithStats(
        binary, connectivity=8
    )

    areas = stats[:, cv2.CC_STAT_AREA]
    widths = stats[:, cv2.CC_STAT_WIDTH]
    heights = stats[:, cv2.CC_STAT_HEIGHT]

    ratios = np.minimum(widths, heights) / np.maximum(
        np.maximum(widths, heights), 1
    )

    # Gürültü adaylarını belirle
    adaylar = (areas < min_area) & (ratios >= min_ratio)
    adaylar[0] = False

    # Korunacak bileşenleri belirle
    korunacak = ~adaylar
    korunacak[0] = False

    koruma_maskesi = (
        korunacak[labels].astype(np.uint8) * 255
    )

    # Karakter çevresinde koruma bölgesi oluştur
    kernel = cv2.getStructuringElement(
        cv2.MORPH_ELLIPSE,
        (2 * mesafe + 1, 2 * mesafe + 1)
    )

    koruma_bolgesi = cv2.dilate(
        koruma_maskesi, kernel
    )

    # Koruma bölgesine temas eden bileşenleri bul
    yakin_bilesenler = np.unique(
        labels[koruma_bolgesi > 0]
    )

    silinecek = adaylar.copy()
    silinecek[yakin_bilesenler] = False

    result = image.copy()
    result[silinecek[labels]] = 255

    return result

def gurultu_temizle(image, esik=0.10,
                    min_area=40, mesafe=5, min_ratio=0.6):

    result = karakter_korumali_temizle(
        image, min_area, mesafe, min_ratio
    )

    oran = np.mean(image != result) * 100

    return result if oran >= esik else image.copy()

def otsu_esikleme(image):

    _, result = cv2.threshold(
        image, 0, 255,
        cv2.THRESH_BINARY + cv2.THRESH_OTSU
    )

    return result

def adaptif_esikleme(image, block_size=31, C=10):

    return cv2.adaptiveThreshold(
        image,
        255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY,
        block_size,
        C
    )

def belge_isle(
    image,
    leke_yontemi="Gaussian",
    egiklik_yontemi="Projeksiyon",
    step=1.0,
    hough_threshold=50,
    gurultu_yontemi="Koşullu",
    min_area=40,
    mesafe=5,
    esikleme_yontemi="Yok",
    adaptif_parametre=(51, 10),
    filtre_boyutu=None
):

    # MODÜL 1 - Leke ve gölge giderme

    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    # Yöntemlere ait varsayılan filtre boyutları
    varsayilan_boyutlar = {
        "Gaussian": 101,
        "Median": 31,
        "Morfolojik": 101,
        "Bölgesel Eşikleme": 31
    }

    if filtre_boyutu is None:
        filtre_boyutu = varsayilan_boyutlar.get(
            leke_yontemi, 101
        )

    if leke_yontemi == "Gaussian":

        result = leke_golge_gider(
            image,
            kernel_size=filtre_boyutu
        )

    elif leke_yontemi == "Median":

        background = cv2.medianBlur(
            gray, filtre_boyutu
        )

        result = arka_plan_normalizasyonu(
            gray, background
        )

    elif leke_yontemi == "Morfolojik":

        kernel = cv2.getStructuringElement(
            cv2.MORPH_RECT,
            (filtre_boyutu, filtre_boyutu)
        )

        background = cv2.morphologyEx(
            gray, cv2.MORPH_CLOSE, kernel
        )

        result = arka_plan_normalizasyonu(
            gray, background
        )

    elif leke_yontemi == "Bölgesel Eşikleme":

        result = cv2.adaptiveThreshold(
            gray,
            255,
            cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            cv2.THRESH_BINARY,
            filtre_boyutu,
            10
        )

    else:
        result = gray.copy()

    # MODÜL 2 - Eğiklik giderme

    if egiklik_yontemi != "Yok":

        result = egiklik_gider(
            result,
            method=egiklik_yontemi,
            step=step,
            hough_threshold=hough_threshold
        )

    # MODÜL 3 - Gürültü ve nokta temizleme

    if gurultu_yontemi == "Koşullu":

        result = gurultu_temizle(
            result,
            esik=0.10,
            min_area=min_area,
            mesafe=mesafe,
            min_ratio=0.6
        )

    elif gurultu_yontemi == "Karakter Korumalı":

        result = karakter_korumali_temizle(
            result,
            min_area=min_area,
            mesafe=mesafe,
            min_ratio=0.6
        )

    # MODÜL 4 - Eşikleme

    if esikleme_yontemi == "Otsu":

        result = otsu_esikleme(result)

    elif esikleme_yontemi == "Adaptif":

        block_size, C = adaptif_parametre

        result = adaptif_esikleme(
            result, block_size, C
        )

    return result
