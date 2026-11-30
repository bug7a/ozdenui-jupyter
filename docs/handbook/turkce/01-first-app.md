# 1. İlk uygulama

## Kurulum

```
pip install ozdenui-jupyter
```

Onu Jupyter'in ortamına, çekirdeğinin çalıştığı yere kurun. Defterin bir hücresinde `%pip install ozdenui-jupyter`
bunu sizin için yapar. Colab'de bir hücrede `!pip install ozdenui-jupyter` çalıştırın.

Python 3.9 ya da daha yenisi gerekir. Uygulamayı bir hücrenin çıktısında gösteren [anywidget](https://anywidget.dev/)'ı
da getirir; derlenecek ya da açılacak bir eklenti yoktur. JupyterLab, Notebook 7, VS Code (Jupyter eklentisiyle) ve
Colab'de çalışır. Kurulum sırasında açık olan bir JupyterLab, sayfası tarayıcıda yeniden yüklenince uygulamayı gösterir.

## Sayaçlı bir uygulama

Bunu bir hücreye yapıştırıp çalıştırın:

```python
from ozdenui_jupyter import App, HGroup, Label, SmartButton, VGroup

GROUND = {"light": "#F4F5F7", "dark": "#1C1C1B"}

def start(page):
    page.color = GROUND[page.app.theme]
    with VGroup(gap=16):
        count = Label(text="0", font_size=64, bold=True)
        with HGroup(hug=True, gap=12):
            SmartButton(text="−", on_click=lambda: change(count, -1))
            SmartButton(text="+", tone="cyan", on_click=lambda: change(count, +1))

def change(count, step):
    count.text = str(int(count.text) + step)

App(start, title="Sayaç", size=(400, 320))
```

Aşağıdan yukarı okuyun:

- **`App(start, title=..., size=...)`** uygulamadır. Hücrenin son satırı olunca, bir tablo ya da bir çizim gibi
  hücrenin altında gösterilir. `size=(400, 320)` 400 px genişlik ve 320 px yüksekliktir.
- **`start(page)`** nesneleri yapar. `App(...)` onu hemen, hücre devam etmeden çalıştırır; çizimi, sayfa gelince
  sayfaya gider. `page` uygulamanın zeminidir: `color`, `width` ve `height` değerleri vardır; kendi kutusu olmayan her
  nesne onun üstündedir.
- **`GROUND[page.app.theme]`**: uygulama defterin temasını alır, bu yüzden açık da olabilir koyu da. `page.app.theme`
  hangisi olduğunu söyler (`"light"` ya da `"dark"`), sözlükte de her biri için bir zemin rengi vardır. Düğmeler ve
  metin renklerini kendiliğinden değiştirir; kendi renklerinizi siz seçersiniz (7. bölüm).
- **`with VGroup(gap=16):`** bir grup açar: bloğun içinde yapılan nesneler ona girer, alt alta ve 16 px aralıkla.
  İçindeki `HGroup` iki düğmeyi yan yana koyar; `hug=True` onu yalnız düğmeleri kadar büyük yapar.
- **`Label(text="0", font_size=64, bold=True)`** bir metindir. Değerleri anahtar kelimeli argümanlardır.
- **`on_click=lambda: change(count, -1)`** olaydır: bir tıklama fonksiyonu Python'da çalıştırır.
- **`count.text = ...`** etiketi değiştirir. `count.text` onu sayfaya sormadan geri de okur.

Paketin `examples/counter.ipynb`'si bu hücredir.

## Nasıl çalışır

Python kodunuzu çekirdek çalıştırır. Uygulamanın sayfası tarayıcıda, hücrenin çıktısındaki kendi çerçevesinde çalışır;
içinde basic.js ve bileşenleri vardır. Paket onları yanında getirir: internetten hiçbir şey yüklenmez.

```
bir hücre ──▶ çekirdek: Python kodunuz ──komutlar──▶ uygulamanın sayfası (basic.js), hücrenin çıktısında
                   ▲                                           │
                   └─────────────── olaylar (bir tıklama) ◀────┘
```

- Python'daki her nesne, sayfaya komut gönderen küçük bir nesnedir. Bir fonksiyonun (`start`, bir olay, bir
  zamanlayıcı) bütün komutları birlikte, tek bir mesajda gider.
- Sayfadaki bir tıklama, çekirdekteki Python fonksiyonunuzu çağırır; yaptığı değişiklikler hemen sayfaya döner.
- Bir uygulamanın sayfası önce basic.js'i ve yazı tiplerini alır; JupyterLab, Notebook 7 ve VS Code'da defterin öbür
  uygulamaları bunları ilkinden alır. Bir bileşenin dosyası ilk nesnesiyle gelir; bu yüzden üç bileşen kullanan bir
  uygulama üç dosya yükler.
- Kodunuz Python'da, çekirdekte çalışır, istediğiniz her kütüphaneyle: pandas, numpy, matplotlib, dosyalar,
  veritabanları, `requests`, bir yapay zekâ istemcisi.

## App

```python
App(start,
    size=("100%", 480),     # genişlik: px ya da bir CSS metni ("100%": hücrenin genişliği); yükseklik: px
    resizable=True,         # uygulamanın altındaki bir tutamak yüksekliğini değiştirir; False onu kaldırır
    theme="auto",           # "auto" (defterin teması), "light" ya da "dark": 7. bölüm
    style="",               # "" ya da "minimal": 7. bölüm
    accent="",              # minimal görünümün rengi, "#2A78D6": 7. bölüm
    language="en",          # sayfanın dili: "tr" Türkçenin büyük harflerini (İ) doğru yazar
    title="OzdenUI",        # ekran okuyucu için uygulamanın adı
    components=(),          # başta yüklenecek başka bileşenler: 5. bölüm
    debug=False)            # True: çekirdek ile sayfa arasındaki her mesaj tarayıcının konsolunda
```

Yukarıdaki değerler varsayılanlardır: `App(start)`, hücre kadar geniş ve 480 px yüksek bir uygulamadır. Bir defterin
kendi yüksekliği yoktur; bu yüzden yükseklik her zaman bir sayıdır.

Fonksiyonlarınızın içinde `page.app` aynı `App`'tir:

```python
page.app.theme                  # "light" ya da "dark": uygulamanın şu an çizildiği tema
page.app.size                   # (genişlik, yükseklik): tutamağın verdiği yükseklik de
page.app.set_size(height=600)   # hücrede yeni bir boyut
page.app.set_theme("dark")      # uygulama başka bir temada yeniden: 7. bölüm
page.app.close()                # uygulamayı bitirir: yeri kapandığını söyler
```

## Hücre uygulamayı gösterir

Hücrenin son satırı, her değeri gösterdiği gibi uygulamayı da gösterir:

```python
App(start)              # son satır: uygulama hücrenin altında gösterilir

app = App(start)        # bir değişkende saklanır...
app                     # ...ve son satırda gösterilir

App(start).run()        # run() da gösterir ve hemen döner
app.show()              # run() ile aynı
```

`run()`, `App(...).run()` ile biten bir OzdenUI for Python programı bir hücrede olduğu gibi çalışsın diye vardır. Bir
yol seçin, ikisini birden değil: `app.run()` ve ardından son satırda `app`, uygulamayı iki kez gösterir. Tek başına
`app = App(start)` hiçbir şey göstermez: `start()` çalışır ve nesneleri vardır, ama uygulama gösterilene kadar onları
hiçbir sayfa çizmez.

Hücre hemen biter; uygulama onun altında sürer. Siz başka hücrelerde çalışırken tıklamaları ve zamanlayıcıları
geldikçe çalışır. (Başka bir hücre çalışırken tıklamalar onu bekler: 4. bölüm.)

## Birden çok fonksiyonlu bir program

Çoğu program, sonradan değiştireceği nesneleri saklar. Hücrenin başındaki bir sözlük bunun en basit yeridir:

```python
from ozdenui_jupyter import App, Label, SmartButton, TextField, VGroup

GROUND = {"light": "#F4F5F7", "dark": "#1C1C1B"}
view = {}

def start(page):
    page.color = GROUND[page.app.theme]
    with VGroup(gap=14, padding=40):
        view["name"] = TextField(title_text="Adınız ne?", placeholder="Ada", width=300, on_enter=greet)
        SmartButton(text="Selamla", tone="cyan", on_click=greet)
        view["answer"] = Label(text="", font_size=18)

def greet():
    typed = view["name"].text.strip()
    view["answer"].text = f"Merhaba, {typed}!" if typed else "Önce adınızı yazın."

App(start, title="Selamlama", size=("100%", 320))
```

`view["name"].text` her zaman alandaki metindir: sayfa onu her tuşta gönderir. Bir `Label` yazılan metni olduğu gibi
gösterir (bir `<b>`, `<b>` olarak kalır).

Bir defterin hücreleri değişkenlerini paylaşır; bu yüzden `view` sonraki hücrede de vardır. Alana bir ad yazın, sonra
yeni bir hücrede bunu çalıştırın:

```python
view["name"].text
```

Cevap, alanda şu an ne yazılıysa odur. 4. bölüm başka hücrelerden daha fazlasını yapar. `examples/greeting.ipynb` bu
uygulamadır.

Bir sınıf da aynı iyi çalışır (`self.name = TextField(...)`, sonra `App(Greeting().start)`); 9. bölüm bir sınıfla kendi
bileşeninizi yapar.

## Hücreyi yeniden çalıştırmak

Hücreyi yeniden çalıştırmak, o hücrenin daha önce yaptığı uygulamayı kapatır ve yenisini başlatır. Eski uygulama durur,
zamanlayıcıları da.

Hücrenin her satırı da yeniden çalışır: `view = {}` yeni bir sözlüktür, hücrenin başındaki bir veri listesi de yeniden
boştur. Yeni bir çalıştırmadan sonra da kalması gereken veri, uygulamanın hücresinin üstünde kendi hücresine gider.

`page.app.close()` bir uygulamayı koddan kapatır; yeri bunu söyler, hücresi de onu yeniden başlatır.

## Sayfa yeniden yapılınca

Bir uygulamanın sayfası, uygulama sürerken bazen yeniden yapılır:

- çekirdek çalışırken defter yeniden açıldı (tarayıcı sayfası yeniden yüklendi),
- hücre defterde taşındı,
- `page.app.set_theme()` uygulamayı başka bir temada çizer.

O zaman yeni sayfada **`start()` yeniden çalışır**. Her nesne yeniden yapılır; bu yüzden bir alana yazılmış olan gider.
Veriyi `start()`'ın dışındaki değişkenlerde tutun ve `start()`'ta onlardan çizin: uygulama olduğu gibi geri gelir.

```python
names = []                       # start()'ın dışında: kalır

def start(page):
    with VGroup(gap=8):
        for name in names:       # her seferinde veriden çizilir
            Label(text=name, font_size=15)
```

Çekirdek durduktan sonra (ya da çekirdek yeniden başlatıldıktan sonra) açılan bir defterin çıktılarının arkasında
uygulama yoktur: hücrelerini yeniden çalıştırın. Kaydedilmiş defterleri gösteren bir görüntüleyici (GitHub, nbviewer)
bir uygulamanın yerinde bir metin satırı gösterir.

## Sonraki

[2. bölüm: Nesneler](02-objects.md): beş düz nesne ve değerleri.
