# 7. Görünüm

En genişinden en küçüğüne üç düzey vardır: uygulamanın **teması** (açık ya da koyu), uygulamanın **stili** (olağan
görünüm ya da sizin renginizdeki minimal görünüm) ve **tek bir bileşenin görünümü** (paketi ve renkleri). Kodunuzun
verdiği bir görünüm, uygulamanın görünümüne her zaman baskın gelir.

## Defterin teması

```python
App(start)                   # theme="auto" (varsayılan): açık bir defterde açık, koyu bir defterde koyu
App(start, theme="dark")     # her zaman koyu; theme="light": her zaman açık
```

- **`"auto"` defteri izler.** JupyterLab, Notebook 7 ve VS Code temalarını söyler; başka yerlerde (Colab) temayı
  defterin metninin rengi söyler. Tema, uygulamanın sayfası yapılırken okunur: JupyterLab'ın temasını değiştirdikten
  sonra hücreyi yeniden çalıştırın.
- Her bileşen koyu görünümünü alır; diyaloglar ve toast'lar da.
- Sayfa, bir `Label`, bir `Box` ve bir `Input` da uyar: koyu bir zemin, açık bir metin.
- Bir `SmartButton`'ın `tone`'u koyu tonuna döner (`"cyan"` → `"cyanDark"`).

### Kendi renkleriniz: page.app.theme

`page.app.theme` `"light"` ya da `"dark"`'tır (`"auto"`dan sonra da). Kendinizin verdiği bir renk iki temada da
aynıdır; bu yüzden her birine iki değer verin ve temaya göre seçin:

```python
TEXT_SOFT = {"light": "#5A6270", "dark": "#9AA3B5"}
Label(text="Bugün güncellendi", text_color=TEXT_SOFT[page.app.theme])
```

Koyu bir defterde beyaz bir kart göz alan bir ışık lekesidir; koyu bir zeminde koyu bir metin görünmez. Bu kitabın her
programı renklerini böyle tutar.

### Uygulama çalışırken temayı değiştirmek

```python
from ozdenui_jupyter import App, HGroup, Label, SmartButton, TextField, VGroup

COLORS = {
    "light": {"page": "#F4F5F7", "card": "#FFFFFF", "soft": "#5A6270"},
    "dark": {"page": "#1C1C1B", "card": "#262625", "soft": "#9AA3B5"},
}
data = {"name": "Ada"}                       # start()'ın dışında: sayfa yeniden yapılınca kalır

def start(page):
    colors = COLORS[page.app.theme]
    page.color = colors["page"]
    with VGroup(gap=16, padding=24, align="left top"):
        with VGroup(width=360, height="auto", padding=20, gap=12, align="left top", color=colors["card"], round=12):
            Label(text="Profil", font_size=18, bold=True)
            Label(text=f"Uygulamanın teması şu an: {page.app.theme}", text_color=colors["soft"])
            TextField(title_text="Ad", text=data["name"], width="100%", on_change=keep_name)
        with HGroup(hug=True, gap=8):
            SmartButton(text="Açık", on_click=lambda: page.app.set_theme("light"))
            SmartButton(text="Koyu", on_click=lambda: page.app.set_theme("dark"))
            SmartButton(text="Defter gibi", on_click=lambda: page.app.set_theme("auto"))

def keep_name(field):
    data["name"] = field.text

App(start, title="Temalar", size=("100%", 380))
```

- `page.app.set_theme("dark")` (`"light"`, `"auto"`): sayfa yeniden yapılır ve **`start()` yeniden çalışır**; böylece
  her nesne yeni görünümünü alır. Programınızın kendi değişkenlerinde tuttukları kalır; nesneler baştan başlar. Burada
  ad `data`'da yaşar; bu yüzden tema değişince yine alandadır.
- `start()`'ta kurulan bir zamanlayıcı orada yeniden kurulur; eskisi durmuştur.

On beş bileşen sayfadayken temasını değiştirebilir (`log.set_theme("dark")`, ayrıca `log.theme = "dark"`): `LogView`,
`ImageView`, `MarkdownView`, `JsonView`, `ChatView`, `RangeSlider`, `StepBar`, `Canvas`, `MenuBar`, `ToolBar`,
`StatusBar`, `Splitter`, `CodeEditor`, `Accordion` ve `GraphBox`. Öbürleri görünümlerini yapılırken alır.

## Sizin renginizde minimal görünüm

```python
App(start, style="minimal")                          # küçük ve çizgilerden yapılmış; temaya göre açık ya da koyu
App(start, style="minimal", accent="#2A78D6")        # aynısı, sizin renginizde
```

**`style="minimal"`** 40 kadar bileşene minimal görünümlerini verir: 28 px denetimler, 13 px metin, kendilerine ait
dolgu ve gölge yok; böylece uygulamanın zeminini alırlar. Bir araç, bir form, bir ayarlar paneli bu görünümde sakin
durur; bir defterin içinde de sessizce yerini alır.

**`accent`** minimal görünüme tek bir renk verir (`style="minimal"` ister). Renk, görünümün mürekkebini çizdiği
yerlere gider: açık bir anahtar, işaretli bir kutu, bir kaydırıcının ve bir ilerleme çubuğunun dolgusu, seçili sekme,
satır ve adım, yazarken bir alanın kenarı ve ana düğme. Çizgiler, metinler ve odak halkası oldukları gibi kalır.

```python
from ozdenui_jupyter import App, CheckBox, HGroup, Label, ProgressBar, SmartButton, Tabs, Toggle, VGroup

ACCENT = "#2A78D6"         # beyaz üstünde okunan bir renk: seçili sekmenin metni de bu renktir
GROUND = {"light": "#FFFFFF", "dark": "#1A1A19"}

def start(page):
    page.color = GROUND[page.app.theme]
    with VGroup(gap=14, padding=30, align="left top"):
        Label(text="Hesap", font_size=18, bold=True)
        Tabs(tabs=["Genel", "Gizlilik", "Gelişmiş"], panels=False, width=300)
        CheckBox(text="Beni hatırla", checked=True)
        with HGroup(hug=True, gap=10):
            Toggle(value=True)
            Label(text="Sesler", font_size=13)
        ProgressBar(title_text="Yükleniyor", value=62, width=260)
        with HGroup(hug=True, gap=8):
            SmartButton(text="İptal")
            SmartButton(text="Kaydet", tone="accent")
            SmartButton(text="Sil", style_name="minimalDanger")

App(start, title="Minimal", size=("100%", 380), style="minimal", accent=ACCENT)
```

- **`tone="accent"`** her uygulamanın ana işlemidir: burada vurgu rengi, vurgusuz minimal görünümde görünümün
  mürekkebi, olağan görünümde `"cyan"`.
- **`style_name="minimalDanger"`**: minimal görünümde bir silme düğmesi (koyu bir uygulamada koyu ikizi).
- **Koyu bir uygulamada** renk, koyu zeminde okunana kadar açılır. `accent_dark="#7FB6DE"` onu sizin seçmenizi sağlar.
- **Rengin üstündeki metin** (seçili bir gün, ana düğme) beyaz ya da koyudur; hangisi daha iyi okunuyorsa.
- Minimal görünümü olmayan bir bileşen olağan görünümünü korur. `examples/minimal_theme.ipynb` onları gösterir.

## Tek bir bileşenin görünümü

### Bir paket: style_name

Çoğu bileşenin paket denen birkaç görünümü vardır. Bir sınıfın açıklaması paketlerini sayar (bir hücrede
`help(CheckBox)`):

```python
CheckBox(text="Beni hatırla", style_name="modern")
ItemList(items=photos, layout="grid", style_name="gallery")
SmartButton(text="İleri", style_name="pill", tone="blue")
```

Adını verdiğiniz bir paket iki temada da kalır; koyu bir uygulamada, koyu ikizi olan açık bir paket ikizini alır
(`"gallery"` → `"galleryDark"`, `"minimalDanger"` → `"minimalDangerDark"`).

### Sizin renkleriniz: style

`style` bir bileşenin parçalarını değiştirir. Anahtarları, her parametre gibi, snake_case yazılabilir:

```python
SmartButton(text="Git", style={"box": {"color": "#2A78D6"}, "hover": {"color": "#2367BA"},
                               "label": {"text_color": "white"}})
ItemList(items=fruits, style={"box": {"color": CARD[page.app.theme]}})
Toggle(value=True, background_style={"selected_color": "#6AC966"})
```

- `style={...}` paketin üstüne gelir: verdiğiniz kazanır, kalanı kalır. Burada verdiğiniz bir renk iki temada da
  sizindir: onu yukarıdaki gibi `page.app.theme`'e göre seçin.
- Parçaların adları (`box`, `hover`, `label`...) bileşenin basic.js'teki adlarıdır;
  [katalog](https://bug7a.github.io/js-components/) her bileşenin kodunu gösterir.
- Adı `_style` ile biten bir parametre (`background_style`, `button_style`) de bir stildir.
- `framed=False` bileşenin çerçevesini kaldırır (kutusunda kenarlık ve yuvarlak köşe yok): iki çubuğun arasını
  dolduran bir `LogView` ya da `CodeEditor`. Tek kelimeyle `style={"box": {"border": 0, "round": 0}}`.

### Düz nesneler

Bir `Box`, bir `Label`, bir grup renklerini değerlerinden alır (`color`, `text_color`, `border_color`):
[2. bölüm](02-objects.md). Bir hücrenin renklerini, her tema için bir değeri olan adlar olarak hücrenin başında tutun;
böylece bir değişiklik tek satır olur:

```python
COLORS = {
    "light": {"page": "#F4F5F7", "card": "#FFFFFF", "soft": "#5A6270"},
    "dark": {"page": "#1C1C1B", "card": "#262625", "soft": "#9AA3B5"},
}
```

## Sonraki

[8. bölüm: Veri ve resimler](08-data-and-pictures.md): DataFrame'ler, grafikler, çizimler ve bir uygulamadaki resimler.
