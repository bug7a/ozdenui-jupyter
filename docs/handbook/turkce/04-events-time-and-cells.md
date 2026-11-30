# 4. Olaylar, zaman ve hücreler

## Bir olay bir fonksiyondur

```python
Button(text="Kaydet", on_click=save)        # yapılırken
button.on_click = save                      # sonra: öncekinin yerini alır
remove = button.on("click", log_click)      # bir işleyici daha; remove() onu kaldırır
```

Sayfanın her olayı çalışır: `on_click`, `on_dblclick`, `on_mouse_enter`, `on_mouse_leave`, `on_key_down`, `on_input`,
`on_focus`, `on_blur`... `on()` içinde sayfanın yazdığı gibi yazılır: `"click"`, `"mouseenter"`, `"keydown"`.

### İşleyici ne gerekiyorsa onu alır

```python
def save(): ...                     # hiçbir şey
def save(button): ...               # nesneyi
def save(button, event): ...        # nesneyi ve olayı: bir sözlük
```

Olayın değerleri yalnızca varsayılan değeri olmayan parametrelere gider. **Bir döngüde değeri varsayılan değer
saklar**, başka araçlarda olduğu gibi:

```python
for number in range(1, 6):
    SmartButton(text=str(number), on_click=lambda number=number: pick(number))
```

`functools.partial(pick, number)` da aynısını yapar.

Olay sözlüğünde olayın bildikleri vardır:

| Anahtar | Ne zaman |
|---|---|
| `key`, `code` | bir tuş: `"Enter"`, `"a"`, `"ArrowLeft"`; `code` tuşun klavyedeki yeridir (`"KeyA"`) |
| `shift`, `ctrl`, `alt`, `meta` | bir tuş: basılı tutulurken `True` (`meta`, Mac'te Cmd'dir) |
| `x`, `y` | fare, uygulamanın sol üst köşesinden px olarak |
| `text` | bir `Input`: metni |

```python
from ozdenui_jupyter import App, Box, Label, VGroup

QUIET = {"light": "#5A6270", "dark": "#9AA3B5"}

def start(page):
    with VGroup(gap=14):
        pressed = Label(text="Buraya tıklayın, sonra bir tuşa basın", font_size=24, bold=True)
        spot = Box(width=160, height=60, color="#5BBAC1", round=10)
        where = Label(text="", font_size=14, text_color=QUIET[page.app.theme])

    page.on("keydown", lambda page_, event: show_key(pressed, event))
    spot.on("mouseenter", lambda: spot.set(color="#E0A038"))
    spot.on("mouseleave", lambda: spot.set(color="#5BBAC1"))
    spot.on("click", lambda box, event: where.set(text=f"Tıklanan yer: {event['x']}, {event['y']}"))

def show_key(label, event):
    held = [name for name in ("ctrl", "alt", "shift", "meta") if event.get(name)]
    label.text = " + ".join(held + [event["key"]])

App(start, title="Olaylar", size=("100%", 300))
```

`page.on("keydown", ...)` uygulamadaki her tuşu duyar; odaktaki bir alan kendi tuşlarını da duyar. **Tuşlar,
uygulamaya bir tıklamadan sonra gider**: ondan önce deftere giderler. Uygulamanın dışına bir tıklama onları deftere geri
verir. `examples/game.ipynb` bir kutuyu ok tuşlarıyla hareket ettirir; `examples/calculator.ipynb` de bir tıklamadan
sonra klavyenin tuşlarını alır.

## Tek iş parçacığı: kilit yok

`start()`, her olay ve her zamanlayıcı **sırayla, tek bir iş parçacığında** (uygulamanın iş parçacığında) çalışır. İki
tıklama hiçbir zaman aynı anda çalışmaz ve okuduğunuz bir değer şu anın değeridir. Kilide gerek yoktur.

Bunun öbür yüzü: bir fonksiyon çalışırken uygulama bekler. 3 saniye süren bir fonksiyon uygulamayı 3 saniye dondurur.
Bir olayda hiçbir zaman `time.sleep()` kullanmayın: sizin yerinize bir zamanlayıcı bekler (aşağıda), yavaş bir iş de
arka plana gider.

Defterin hücreleri başka bir iş parçacığında, çekirdeğin ana iş parçacığında çalışır. Bu bölümün son kısmı onlar
hakkındadır.

## Zaman: every() ve after()

```python
from ozdenui_jupyter import App, Label, SmartButton, VGroup, after, every
import time

view = {}

def start(page):
    with VGroup(gap=12):
        view["clock"] = Label(text=time.strftime("%H:%M:%S"), font_size=48, bold=True)
        SmartButton(text="Saati durdur", on_click=stop_clock)
    view["stop"] = every(1000, tick)          # tekrar tekrar, her 1000 ms'de
    after(5000, lambda: print("5 sn geçti"))  # bir kez

def tick():
    view["clock"].text = time.strftime("%H:%M:%S")

def stop_clock():
    view["stop"]()

App(start, title="Saat", size=("100%", 220))
```

- `every(ms, fn)` onu durduran bir fonksiyon döndürür; `after(ms, fn)` onu iptal eden bir fonksiyon.
- Bunlar ve uygulamanın öbür fonksiyonları (aşağıdaki `run_in_background()`, 6. bölümdeki `open_file()`)
  `ozdenui_jupyter`'den gelir ve uygulamanın her fonksiyonunda çalışır. Uygulamada da vardırlar:
  `page.app.every(1000, tick)`.
- Bir zamanlayıcı da bir olaydır: uygulamanın iş parçacığında, tıklamaların arasında çalışır.
- **Zamanlayıcıları `start()`'ta kurun.** Sayfa yeniden yapılınca (1. bölüm) her zamanlayıcı durur ve `start()` yeniden
  çalışır; böylece `start()`'ın zamanlayıcıları geri gelir. Bir tıklamada kurulan bir zamanlayıcı gelmez.
- `examples/dashboard.ipynb` kartlarını ve grafiğini bir zamanlayıcıyla değiştirir.

## Yavaş bir iş: run_in_background()

```python
from ozdenui_jupyter import App, Label, ProgressBar, SmartButton, VGroup, run_in_background
import time

GROUND = {"light": "#F4F5F7", "dark": "#1C1C1B"}
view = {}

def start(page):
    page.color = GROUND[page.app.theme]
    with VGroup(gap=14):
        view["bar"] = ProgressBar(title_text="Çalışıyor", value=0, width=320)
        view["button"] = SmartButton(text="Başlat", tone="cyan", on_click=begin)
        view["result"] = Label(text="", font_size=16)

def begin():
    view["button"].waiting = True        # düğmede bir saat: şimdi tıklama almaz
    run_in_background(work, 100)

def work(steps):
    for step in range(1, steps + 1):
        time.sleep(0.03)                   # yavaş kısım: büyük bir dosya, bir indirme, bir model
        view["bar"].value = step
    view["button"].waiting = False
    view["result"].text = "Bitti."

App(start, title="Yavaş bir iş", size=("100%", 260))
```

- `run_in_background(job, *args)`, `job(*args)`'ı kendi iş parçacığında çalıştırır; uygulama çalışmaya devam eder.
- İş nesneleri değiştirebilir (yukarıdaki çubuk) ve bir diyaloğu bekleyebilir (6. bölümdeki `Dialog.confirm()`).
- Sayfaya soru soramaz (`measure()`, `ask()`): gerekenleri başlamadan önce ona verin.
- `examples/chat.ipynb` cevaplarını böyle bir işten parça parça yazar.

### Kendi iş parçacığınız

Kendi başlattığınız bir iş parçacığı (bir sunucu, bir soket) değişikliklerini uygulamanın iş parçacığına `call_soon()`
ile verir:

```python
call_soon(lambda: status.set(text="Bir mesaj geldi"))
```

## Uygulamanın altındaki satırlar

Uygulamanın bir fonksiyonunun (`start()`, bir olay, bir zamanlayıcı, bir iş) yazdırdıkları, o an çalıştırdığınız
hücreye değil, **uygulamanın altına**, çıktısının satırlarına gider. Bir tıklamanın hatası da oradadır: kırmızı, onu
veren kod satırınızla; uygulama sürer. O satırların "Clear" düğmesi onları boşaltır.

```python
def save():
    print("Kaydediliyor:", len(rows), "satır")    # uygulamanın altında bir satır
```

Bir değişiklikten sonra o satırları okuyun: yanlış yazılmış bir ad da orada söylenir
(`ozdenui: In[3]:12: Label: "txet" is not a param of Label`). Bir hücrenin yazdırdıkları, her zamanki gibi o hücreye
gider.

## Olayların sırası

Olaylar Python'a oldukları sırayla ulaşır; çoğu birden geldiğinde de (hızlı yazarken). Hızlı ve sürekli bir olay
(farenin hareketi, bir sürükleme) her hareketi Python'a gönderir: bunları sayfaya bırakın (9. bölüm nasıl olduğunu
gösterir), siz yalnız başını ve sonunu dinleyin.

## Defterin öbür hücreleri

Uygulama, hücresinden sonra da sürer. Sonra çalıştırdığınız hücreler defterin değişkenlerini paylaşır; bu yüzden
uygulamaya onların üstünden ulaşabilirler: bu kitabın programlarında `view` üstünden.

### Sonraki bir hücre uygulamayı değiştirir

```python
view["result"].text = "Başka bir hücreden değiştirildi"
view["bar"].value = 70
```

Uygulama değişikliği hemen gösterir. Bu, **bir hücrenin uzun bir döngüsünün içinde bile** çalışır: hücre daha
çalışırken her değişiklik sayfadadır. Bir hücre, kendi ilerlemesinin raporu olarak uygulamayı sürebilir:

```python
from ozdenui_jupyter import App, Label, ProgressBar, VGroup

GROUND = {"light": "#F4F5F7", "dark": "#1C1C1B"}
view = {}

def start(page):
    page.color = GROUND[page.app.theme]
    with VGroup(gap=12):
        view["bar"] = ProgressBar(title_text="Sonraki hücre", value=0, width=360)
        view["status"] = Label(text="Sonraki hücreyi çalıştırın.", font_size=16)

App(start, title="İlerleme", size=("100%", 200))
```

Sonra, sonraki hücrede:

```python
import time

view["status"].text = "Çalışıyor..."
for step in range(1, 101):
    time.sleep(0.05)                # hücrenin işi: bir model, büyük bir dosya
    view["bar"].value = step        # uygulama her adımı hemen gösterir
view["status"].text = "Bitti."
```

`examples/long_cell.ipynb` bunu yapar ve aynı işi üçüncü bir hücrede `run_in_background()`'a verir: o hücre hemen
biter, uygulama da kendi kendine sürer.

### Run All: sonraki hücreler hemen gelir

`App(...)`, hücresi devam etmeden önce `start()`'ı çalıştırır; bu yüzden nesneler, "Run All" ile uygulamanın sayfası
daha çizilmemişken de sonraki hücreler için hazırdır: sonraki hücredeki `view["bar"].value = 40` çalışır, sayfa da
gelir gelmez bunu gösterir.

Bir durum uygulamayı iki kez çizer: bir çekirdeğin `theme="auto"` olan ilk uygulaması, **koyu** bir defterde.
`start()` önce açık temada çalışır (çekirdek defterin temasını sayfadan öğrenir), sayfa gelince de koyu temada yeniden
çalışır; sonraki bir hücrenin bundan önce yaptığı bir değişiklik gider. Sonraki bir hücrenin değiştirdiğini veride de
tutun ve `start()` ondan çizsin:

```python
progress = {"step": 0}               # uygulamanın hücresinin başında

def show(step):
    progress["step"] = step          # veri: start() çubuğu bundan çizer
    view["bar"].value = step         # ve şimdi sayfa
```

`start()` da, ne zaman çalışırsa çalışsın, çubuğu `progress["step"]`'te çizer. `examples/todo.ipynb` sonraki bir
hücreden bir görevi böyle ekler.

### Sonraki bir hücre uygulamayı okur

Bileşenler durumlarını Python'da tutar; bu yüzden bir hücre onu hemen okur:

```python
name = view["name"].text            # bir alanda şu an ne yazılı
size = view["size"].value           # bir SelectBox, bir Slider...
done = view["remember"].checked     # bir CheckBox
```

Bir hücre nesne de yapabilir: `with view["list"]: Label(text="Bir hücreden")` uygulamanın bir kutusuna bir etiket
koyar. Sayfa yeniden yapılınca bunlar gider, çünkü onları `start()` yapmaz. Uygulamanın gösterdiklerini veride tutun ve
`start()`'ta çizin.

Bir hücre, en son yapılan uygulamayla konuşur. `with app:` (bir değişkende saklanan bir `App`) bloğunun nesnelerini
başka bir uygulamaya verir.

### Bir hücrenin yapamadıkları

Bazı şeyler sayfanın cevabını bekler: `measure()`, `ask()`, `evaluate()`, bir `Dialog` ve dosya pencereleri
(`open_file()`, `save_file()`, `choose_folder()`). Cevap çekirdekten geçer, çekirdek de hücreyi bekler; bu yüzden bir
hücre o cevabı bekleyemez. Bunlar yalnız uygulamanın fonksiyonlarında çalışır: `start()`, bir olay, bir zamanlayıcı.
(`run_in_background()`'un bir işi bir diyaloğu bekleyebilir, ama `measure()`, `ask()` ya da `evaluate()`'i bekleyemez.)

Bir hücrede `measure()`, `ask()`, `evaluate()`, bir `Dialog` ve dosya pencereleri bunu söyleyen bir hatayla durur:
onları uygulamanın bir olayına koyun (soran bir düğme); orada olmaları gerektiği gibi beklerler.

### Bir hücre çalışırken tıklamalar bekler

Uygulamadaki bir tıklama, bir tuş ya da yazılan bir metin çekirdeğe bir mesajdır; çekirdek onu hücre bitince alır. Bu
yüzden bir hücre çalışırken (uzun bir döngü, öğrenen bir model) uygulama her değişikliği çizer ama tıklamaları bekler;
hücre bitince hepsi çalışır. Uygulamanın zamanlayıcıları sürer, çünkü sayfadan gelmezler.

- Uygulamayı çalışır bırakması gereken uzun bir iş bir hücreye değil, `run_in_background()`'a gider.
- Uygulamanın bir tıklamasını bir döngüde bekleyen bir hücre sonsuza kadar bekler: tıklama hücreden sonra gelir. Onun
  yerine uygulamanın bir olayını kullanın.

### Bir uygulamayı yeniden göstermek

Başka bir hücrenin son satırındaki `app`, uygulamayı oraya taşır: yeni çıktı onu gösterir, `start()` yeniden çalışır,
eski çıktı da "This app is shown in another output." der. Uygulamanın hücresini yeniden çalıştırmak yeni bir uygulama
yapar (1. bölüm).

## Sonraki

[5. bölüm: Bileşenler](05-components.md): bir uygulamanın hazır parçaları.
