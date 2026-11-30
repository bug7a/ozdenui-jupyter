# 2. Nesneler

Her uygulama beş düz nesneden yapılır: `Box`, `Label`, `Button`, `Input` ve `Icon`. 5. bölümün bileşenleri de
bunlardan yapılmıştır.

| Nesne | Nedir | Kendi değerleri |
|---|---|---|
| `Box` | bir dikdörtgen; başka nesneleri tutan tek nesne | `color`, `border`, `round`, `scroll_y` |
| `Label` | bir metin | `text`, `html`, `font_size`, `bold`, `text_color`, `text_align` |
| `Button` | basic.js'in düz düğmesi (daha güzeli `SmartButton`) | `text` |
| `Input` | tek satırlık bir metin alanı | `text`, `placeholder`, `on_enter` |
| `Icon` | bir resim | `picture` (bir yol, bytes, bir Pillow resmi, bir matplotlib figürü) |

## Yer ve boyut

Bir grubun dışındaki nesnenin kendi yeri vardır: `left`, `top`, `width`, `height`, px olarak. Bunları en başta ve bu
sırayla verin ya da adlarıyla yazın:

```python
Box(20, 20, 100, 100, color="orangered")
Box(left=20, top=20, width=100, height=100, color="orangered")    # aynısı
```

Bir boyut metin de olabilir: `width="100%"` (içinde olduğu kutunun genişliği), `height="auto"` (içeriği kadar yüksek).
Yeri verilmemiş bir nesne, kutusunun sol üst köşesinden başlar.

## Değerler

Bir değer, nesne yapılırken bir argümandır, sonra bir öznitelik:

```python
title = Label(text="Rapor", font_size=24, bold=True)
title.text = "Aylık rapor"                                  # sayfada değiştirir
title.set(text="Yıllık rapor", font_size=28, bold=False)    # birden çoğunu bir kerede
print(title.text)                                           # "Yıllık rapor": Python'dan okunur, sayfaya sorulmaz
```

- **Adlar:** Python `font_size` yazar, basic.js `fontSize`; ikisi de kabul edilir.
- **Sayılar ve açık / kapalı değerler:** px olarak bir boyut bir sayıdır; `bold=True` ile `bold=1` aynıdır.
- **Renkler:** her CSS rengi: `"red"`, `"#2A78D6"`, `"rgba(0, 0, 0, 0.5)"`.
- **Olmayan bir ad** (`Label(txet="Merhaba")`), hücresi ve satırıyla uygulamanın altında söylenir:
  `ozdenui: In[3]:5: Label: "txet" is not a param of Label (did you mean "text"?)`.

Her nesnede olan değerler:

| Değer | Örnek |
|---|---|
| `color` | zemin: `color="#FFFFFF"`, `color="transparent"` |
| `border`, `border_color` | `border=1, border_color="#DDD"` |
| `round` | köşeler: `round=8`; `round=100` bir kareden daire yapar |
| `opacity` | `opacity=0.5` |
| `visible` | `visible=False` gizler; bir grupta öbürleri boşluğu kapatır |
| `clickable` | fareyi dinleyen bir nesne tıklamaları kendiliğinden alır; `clickable=False` onları geçirir |
| `css` | CSS'in başka her şeyi: `css={"cursor": "pointer"}` |

Koyu bir uygulamada (7. bölüm) bir `Box`, bir `Label` ve bir `Input` kendiliğinden koyu renkler alır; sizin verdiğiniz
bir değer baskın gelir.

### Vermediğiniz bir değer

`title.text` cevabı Python'dan verir, çünkü onu kodunuz verdi. Sayfanın belirlediği bir değer, ör. `width="auto"` olan
bir etiketin genişliği, `measure()` ile sorulur:

```python
width = title.measure("width")      # şu an sayfadaki genişlik, px olarak
```

Hiç verilmemiş bir değeri okumak, `measure()`'ı anan bir hata verir. `measure()` sayfayı bekler: onu bir döngüde
değil, gerektiğinde kullanın. Yalnız uygulamanın fonksiyonlarında (`start()`, bir olay, bir zamanlayıcı) çalışır: bir
hücrede bir hatayla durur, çünkü sayfanın cevabı çekirdekten geçer, çekirdek de hücreyi bekler (4. bölüm).

### Metin ve HTML

Bir `Label`'ın ya da bir `Button`'ın `text`'i tam yazıldığı gibi gösterilir; bu yüzden bir kullanıcının yazdığı ya da
bir dosyadan okunan metin olduğu gibi verilir (bir `<b>`, `<b>` olarak kalır). HTML, `html` ile verilir:

```python
note.text = typed_text
title.html = "<b>3</b> yeni"
```

basic.js'te `text` HTML'dir; Python'da basic.js'in `plainText`'idir (`plain_text` da çalışır). Bileşenlerin metinleri
de yazıldığı gibi gösterilir (`SmartButton(text=yazilan)`); `allow_html=True` onları HTML yapar.

## Bir Box'ın içindeki nesneler

`with box:` bloğun nesnelerini kutunun içinde yapar. Yerleri kutunun köşesinden sayılır:

```python
from ozdenui_jupyter import App, Box, Button, Icon, Input, Label

CHECK = (b'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><circle cx="12" cy="12" r="11" fill="white"/>'
         b'<path d="M7.5 12.5l3 3 6-7" fill="none" stroke="#2B2B2B" stroke-width="2.4"/></svg>')
GROUND = {"light": "#F4F5F7", "dark": "#1C1C1B"}
view = {}

def start(page):
    page.color = GROUND[page.app.theme]
    with Box(20, 20, 320, 110, color="#5BBAC1", round=12) as view["card"]:
        Icon(20, 25, 60, 60, picture=CHECK)
        view["label"] = Label(100, 36, 200, 38, text="Merhaba", font_size=26, bold=True, text_color="white")
    view["input"] = Input(20, 150, 200, 40, placeholder="Bir metin yazın", on_enter=change)
    Button(230, 150, 110, 40, text="Değiştir", on_click=change)

def change():
    view["label"].text = view["input"].text.strip() or "Merhaba"

App(start, title="Bir kart", size=("100%", 220))
```

- `with Box(...) as view["card"]:` kutuyu tek satırda hem saklar hem açar.
- **Nesne yalnız bir `Box`'ın (ve kutu olan grupların) içinde durur.** `with Label():` hata verir. Bir düğmenin üstüne
  bir şey koymak için onu düğmeyle aynı kutuda, aynı yerde yapın.
- `Icon(picture=...)` burada bir SVG'nin bytes'ını alır; bir dosya yolu, bir Pillow resmi ya da bir matplotlib figürü de
  aynı çalışır. Bir yol, çekirdeğin bilgisayarındaki bir dosyadır (Colab'de Colab'in bilgisayarı); paket resmi sayfaya
  gönderir.
- `on_enter=change`: alanda Enter, düğmenin yaptığını yapar.

## Silmek

```python
view["card"].remove()       # kart ve içindeki bütün nesneler
```

Silinen bir nesne gitmiştir: yeniden göstermek için yenisini yapın. Bir şeyi bir süre gizlemek için `visible=False`
kullanın.

## Bir kutuya sığmayınca

`scroll_y=True` bir kutunun içeriğini aşağı yukarı kaydırır (`scroll_x=True` yana). Bir grubun içinde 3. bölümün
`ScrollArea()`'sı aynı işi yapar ve kendisine verilen yeri alır.

## Sonraki

[3. bölüm: Yerleşim](03-layout.md): gruplar nesneleri sizin yerinize yerleştirir.
