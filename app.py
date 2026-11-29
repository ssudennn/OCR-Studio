from pathlib import Path
from html import escape
import cv2
import pandas as pd
import pytesseract
import streamlit as st
from image_processing import belge_isle, calculate_metrics
from explanations import web_modul1, web_modul2, web_modul3, web_modul4

st.set_page_config(page_title='OCR Studio', layout='wide')
st.markdown('''<style>
.stApp {background:#D3D8DE;color:#23354D;}
[data-testid="stSidebar"] {background:#23354D;min-width:360px;}
[data-testid="stSidebar"] [data-testid="stSidebarContent"] {padding:12px;}
[data-testid="stSidebar"] [data-testid="stVerticalBlock"] {gap:0.55rem;}
[data-testid="stSidebar"] h3,[data-testid="stSidebar"] label,[data-testid="stSidebar"] label p {color:#F4F2EB !important;}
[data-testid="stSidebar"] h3 {font-size:1rem !important;padding:0 !important;}
[data-testid="stSelectbox"] [data-baseweb="select"] > div {background:#D3D8DE !important;color:#02122F !important;}
[data-testid="stSelectbox"] [data-baseweb="select"] span {white-space:normal !important;}
[data-testid="stSidebar"] .stButton button,.stDownloadButton button {background:#02122F !important;color:#F4F2EB !important;}
[data-testid="stImageCaption"], [data-testid="stCaptionContainer"] {color:#495B7D !important;}
.ocr-text {background:#D8E2EC;color:#02122F;border:1px solid #8BA3C5;border-radius:8px;padding:14px;white-space:pre-wrap;overflow:auto;max-height:280px;min-height:160px;font:inherit;}
.info-box {box-sizing:border-box;width:100%;max-width:100%;min-width:0;overflow-wrap:anywhere;white-space:normal;background:#D8E2EC;color:#23354D;padding:10px;border-radius:8px;font-size:13px;line-height:1.6;}
.info-box .warning:empty {display:none;}
.info-box div {min-width:0;overflow-wrap:anywhere;}
.warning {color:#92400E;margin-top:6px;}
.ocr-header {background:#23354D;color:#F4F2EB;padding:20px;border-radius:12px;margin-bottom:15px;}

[data-testid="stSidebar"] [class*="st-key-card_"] {background:#F4F2EB !important;border:1px solid #8BA3C5 !important;border-radius:10px;padding:12px !important;box-sizing:border-box;min-width:0;overflow:hidden;}
[data-testid="stSidebar"] [class*="st-key-card_"] h3,
[data-testid="stSidebar"] [class*="st-key-card_"] label,
[data-testid="stSidebar"] [class*="st-key-card_"] label p {color:#23354D !important;}
[data-testid="stMain"] [class*="st-key-card_"] {background:#F4F2EB !important;border:1px solid #8BA3C5 !important;border-radius:12px;padding:14px !important;}
</style><div class="ocr-header"><span style="float:right;color:#5EEAD4">● Sistem hazır</span><h1 style="color:#F4F2EB;margin:0">OCR Studio</h1>Belge İyileştirme ve OCR Optimizasyonu</div>''',unsafe_allow_html=True)
ROOT=Path(__file__).resolve().parent
DATA=ROOT/'veri_seti'
DEFAULT=dict(leke='Gaussian',filtre=101,egiklik='Projeksiyon',step=1.0,hough=50,gurultu='Koşullu',alan=40,mesafe=5,esik='Yok',adaptif='51,10')
for k,v in DEFAULT.items():
    if k not in st.session_state: st.session_state[k]=v
# Separate persistent values from widget keys so hidden menus retain selections.
def select(key,label,options,labels=None):
    wk='widget_'+key
    if wk not in st.session_state: st.session_state[wk]=st.session_state[key]
    def changed(): st.session_state[key]=st.session_state[wk]
    return st.selectbox(label,options,key=wk,format_func=lambda x: (labels or {}).get(x,str(x)),on_change=changed)
def reset():
    for k,v in DEFAULT.items():
        st.session_state[k]=v
        st.session_state['widget_'+k]=v

def info(html):
    # HTML açıklamalarını Markdown kod bloğuna dönüşmeden göster.
    st.html(html)
with st.sidebar:
    with st.container(border=True, key="card_belge"):
        st.markdown('### Veri setinden belge seç')
        ad=st.selectbox('Veri setindeki belgeler',[f'belge_{i:02d}' for i in range(1,46)],index=27)
    with st.container(border=True, key="card_m1"):
        st.markdown('### 01 · Leke ve Gölge Giderme')
        leke=select('leke','Yöntem',['Yok','Gaussian','Median','Morfolojik','Bölgesel Eşikleme'],{'Yok':'İşlem yok','Gaussian':'Gaussian + Normalizasyon (Önerilen)','Median':'Median + Normalizasyon','Morfolojik':'Morfolojik kapama + Normalizasyon'})
        if leke!='Yok': select('filtre','Filtre boyutu',[31,51,101])
        info(web_modul1(leke,st.session_state.filtre)[1])
    with st.container(border=True, key="card_m2"):
        st.markdown('### 02 · Eğiklik Giderme')
        egiklik=select('egiklik','Yöntem',['Yok','Projeksiyon','Hough'],{'Yok':'İşlem yok','Projeksiyon':'Projeksiyon profili (Önerilen)','Hough':'Canny + Hough dönüşümü'})
        if egiklik=='Projeksiyon': select('step','Açı adımı',[0.5,1.0],{0.5:'0,5°',1.0:'1°'})
        if egiklik=='Hough': select('hough','Hough eşik değeri',[50,80,120])
        info(web_modul2(egiklik,st.session_state.step,st.session_state.hough)[2])
    with st.container(border=True, key="card_m3"):
        st.markdown('### 03 · Gürültü ve Nokta Temizleme')
        gurultu=select('gurultu','Yöntem',['Koşullu','Karakter Korumalı','Yok'],{'Koşullu':'Karakter korumalı – Koşullu (Önerilen)','Karakter Korumalı':'Karakter korumalı – Koşulsuz','Yok':'İşlem yok'})
        if gurultu!='Yok':
            select('alan','Minimum alan (px²)',[40,80]); select('mesafe','Mesafe (px)',[5,10])
        info(web_modul3(gurultu,st.session_state.alan,st.session_state.mesafe)[2])
    with st.container(border=True, key="card_m4"):
        st.markdown('### 04 · Eşikleme')
        esik=select('esik','Yöntem',['Yok','Otsu','Adaptif'],{'Yok':'Eşikleme yok (Önerilen)','Otsu':'Otsu eşikleme','Adaptif':'Yerel adaptif eşikleme'})
        if esik=='Adaptif': select('adaptif','Pencere boyutu ve C',['15,5','31,5','31,10','51,10'],{x:f'{x.split(",")[0]} × {x.split(",")[0]}, C = {x.split(",")[1]}' for x in ['15,5','31,5','31,10','51,10']})
        info(web_modul4(esik,st.session_state.adaptif)[1])
    st.button('Varsayılan ayarlara dön',on_click=reset,use_container_width=True)
    st.markdown('<div style="color:#C6D2E3;font-size:12px">Öneriler mevcut veri setindeki deneylere dayanır. Tüm modüller arası kombinasyonlar ayrı ayrı doğrulanmamıştır.</div>',unsafe_allow_html=True)

@st.cache_data(max_entries=45,show_spinner=False)
def read_doc(ad):
    image=cv2.imread(str(DATA/'degraded'/f'{ad}_degraded.jpg'))
    if image is None: raise ValueError('Belge bulunamadı.')
    ref=(DATA/'ground_truth'/f'{ad}.txt').read_text(encoding='utf-8-sig')
    return image,ref

def ocr(image): return pytesseract.image_to_string(image,lang='tur+eng',config='--oem 3 --psm 3')
@st.cache_data(max_entries=45,show_spinner=False)
def baseline(ad):
    image,ref=read_doc(ad)
    raw=calculate_metrics(ref,ocr(cv2.cvtColor(image,cv2.COLOR_BGR2RGB)))
    result=belge_isle(image)
    default=calculate_metrics(ref,ocr(result))
    return raw,default,result
@st.cache_data(max_entries=12,show_spinner=False)
def selected(ad,params):
    image,ref=read_doc(ad)
    result=belge_isle(image,leke_yontemi=params['leke'],filtre_boyutu=params['filtre'],egiklik_yontemi=params['egiklik'],step=params['step'],hough_threshold=params['hough'],gurultu_yontemi=params['gurultu'],min_area=params['alan'],mesafe=params['mesafe'],esikleme_yontemi=params['esik'],adaptif_parametre=tuple(map(int,params['adaptif'].split(','))))
    text=ocr(result)
    return result,text,calculate_metrics(ref,text)
try:
    with st.spinner('Görüntü işleniyor ve OCR hesaplanıyor…'):
        image,_=read_doc(ad)
        raw,default,_=baseline(ad)
        result,text,metrics=selected(ad,{k:st.session_state[k] for k in DEFAULT})
    with st.container(border=True, key="card_images"):
        st.subheader('Görüntü karşılaştırması')
        a,b=st.columns(2)
        a.markdown('**Orijinal görüntü**')
        a.image(cv2.cvtColor(image,cv2.COLOR_BGR2RGB),use_container_width=True)
        b.markdown('**İşlenmiş görüntü**')
        b.image(result,use_container_width=True)
    with st.container(border=True, key="card_metrics"):
        st.subheader('OCR başarı karşılaştırması')
        st.dataframe(pd.DataFrame([raw,default,metrics],columns=['CER (%)','WER (%)'],index=['İşlenmemiş görüntü','Varsayılan ayarlar','Seçilen ayarlar']).round(2),use_container_width=True)
        dc,dw=[x-y for x,y in zip(metrics,default)]
        msg=f'CER farkı: {dc:+.2f} yüzde puan · WER farkı: {dw:+.2f} yüzde puan'
        if max(dc,dw)>1e-6: st.warning(msg+' — En az bir hata oranı arttı.')
        elif min(dc,dw)<-1e-6: st.success(msg+' — OCR başarısı arttı.')
        else: st.info(msg+' — OCR başarısı değişmedi.')
        st.caption('Varsayılan OCR sonucu bu sunucuda aynı algoritmalarla yeniden hesaplanır.')
    with st.container(border=True, key="card_ocr"):
        st.subheader('OCR metni')
        st.markdown('**Tesseract OCR sonucu**')
        st.html(f'<div class="ocr-text">{escape(text)}</div>')
        a,b=st.columns(2)
        a.download_button('İşlenmiş görüntüyü indir',cv2.imencode('.png',result)[1].tobytes(),f'{ad}_islenmis.png','image/png')
        b.download_button('OCR metnini indir',text,f'{ad}_ocr.txt','text/plain')
except Exception as exc:
    st.error(f'İşlem tamamlanamadı: {exc}')

    # Geçici - OCR ortamı doğrulama

import sys
import cv2
import numpy as np
import pytesseract
from importlib.metadata import version

with st.expander("OCR ortamı doğrulama"):
    st.write("Python:", sys.version)
    st.write("OpenCV:", cv2.__version__)
    st.write("NumPy:", np.__version__)
    st.write("Tesseract:", str(pytesseract.get_tesseract_version()))
    st.write("Pytesseract:", version("pytesseract"))
    st.write("JiWER:", version("jiwer"))
    st.write("OCR dilleri:", pytesseract.get_languages(config=""))

import subprocess

with st.expander("Tesseract paket kontrolü"):
    sonuc = subprocess.run(
        ["apt-cache", "policy",
         "tesseract-ocr",
         "tesseract-ocr-tur",
         "tesseract-ocr-eng"],
        capture_output=True,
        text=True
    )
    st.code(sonuc.stdout or sonuc.stderr)
with st.expander("Tesseract dil dosyaları kontrolü"):
    sonuc = subprocess.run(
        [
            "sha256sum",
            "/usr/share/tesseract-ocr/5/tessdata/tur.traineddata",
            "/usr/share/tesseract-ocr/5/tessdata/eng.traineddata"
        ],
        capture_output=True,
        text=True
    )
    st.code(sonuc.stdout + sonuc.stderr)
with st.expander("Tesseract sistem bağımlılıkları"):
    sonuc = subprocess.run(
        ["ldd", "/usr/bin/tesseract"],
        capture_output=True,
        text=True
    )
    st.code(sonuc.stdout + sonuc.stderr)