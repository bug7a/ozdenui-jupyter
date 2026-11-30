# 8. Veri ve resimler

Defter, verinin zaten bulunduğu yerdir: bir DataFrame, bir numpy dizisi, bir matplotlib çizimi. Bu bölüm onları bir
uygulamaya koyar: süzüp tıklayabileceğiniz bir tablo, hareket eden bir grafik, bir kaydırıcıyı izleyen bir çizim.
Hiçbiri sayfada başka bir kütüphane istemez ve veri Python'da kalır.

## Bir tabloda bir DataFrame

`SmartTable` sütunları ve satırları alır; bir DataFrame ikisini de verir:

```python
SmartTable(columns=[{"key": name, "title": name} for name in df.columns], rows=df.to_dict("records"), height=300)
```

- Bir satır, sütunların anahtarlarıyla bir sözlüktür. Bir sütun olmayan bir anahtar (`"id": 7`) satırla birlikte gider
  ve `on_select(table, row)`'da geri gelir: DataFrame'in indeksini orada tutun ve bütün satırı `df.loc[row["id"]]` ile
  yeniden bulun.
- **Bir sütun sayılarını kendisi biçimlendirir: `number_format`** (`{"key": "price", "number_format": {"style":
  "currency", "currency": "TRY", "locale": "tr-TR"}}` 1200'ü "₺1.200,00" gösterir) ve yine sayıya göre sıralar.
  Python'da biçimlendirdiğiniz bir sayı (`df["price"].map("{:,.2f}".format)`) metin olarak sıralanır; diğer değerler
  metin olarak gösterilir.
- Bir değer bir metin, bir sayı, `True` / `False` ya da `None` olmalıdır. Bir pandas tarihi bunlardan biri değildir:
  onu önce metin olarak yazın (`df["day"].dt.strftime("%Y-%m-%d")`); yoksa tablonun satırı için
  `a Timestamp can not go to the page` hatası yazılır.
- Eksik bir değer (`NaN`, sonsuz bir değer de) boş gösterilir. Başka bir şey görünsün isterseniz önce doldurun:
  `df.fillna("-")` ya da `df.fillna(0)`.
- **`SmartTable`** yalnız görünen satırları yapar; bu yüzden büyük bir DataFrame'le de hızlı kalır: 100000 satır,
  hücreleri çalıştıktan 1,6 sn sonra çizildi (Mac'te JupyterLab). Bir süzgeç kutusu ve başlıklarında sıralaması vardır.
  Ona px olarak bir `height` verin: satırlarını ona göre çizer. **`DataTable`** birkaç yüz satıra kadar içindir:
  sütunları metinlerine göre genişler.

### Süzmek ve seçmek

```python
from ozdenui_jupyter import App, HGroup, Label, SelectBox, SmartTable, VGroup
import pandas as pd

COLORS = {"light": {"page": "#F4F5F7", "soft": "#5A6270"}, "dark": {"page": "#1C1C1B", "soft": "#9AA3B5"}}
ALL_CITIES = "Bütün şehirler"
sales = pd.DataFrame({
    "city": ["Ankara", "İzmir", "Bursa", "Ankara", "İzmir", "Antalya", "Bursa", "Antalya", "Ankara", "İzmir"],
    "product": ["Çay", "Kahve", "Çay", "Kek", "Çay", "Kahve", "Kek", "Çay", "Kahve", "Kek"],
    "units": [120, 85, 64, 40, 99, 70, 52, 33, 91, 27],
    "price": [2.5, 3.2, 2.4, 4.75, 2.6, 3.1, 4.5, 2.55, 3.3, 4.6],
})
sales["total"] = sales["units"] * sales["price"]
COLUMNS = [{"key": "city", "title": "Şehir"}, {"key": "product", "title": "Ürün"},
           {"key": "units", "title": "Adet", "type": "integer"}, {"key": "price", "title": "Fiyat"},
           {"key": "total", "title": "Toplam"}]
view = {}

def start(page):
    colors = COLORS[page.app.theme]
    page.color = colors["page"]
    with VGroup(gap=10, padding=16, align="left top"):
        with HGroup(height=44, gap=12, align="left center"):
            cities = [ALL_CITIES] + sorted(sales["city"].unique())
            view["city"] = SelectBox(options=cities, value=ALL_CITIES, width=180, on_change=show_rows)
            view["count"] = Label(text="", font_size=13, text_color=colors["soft"])
        view["table"] = SmartTable(columns=COLUMNS, rows=[], height=300, on_select=show_row, all_titles_text="HEPSİ",
                                   no_data_found_alert="Satış yok.", search_input_params={"placeholder": "Filtrele"})
        view["detail"] = Label(text="Bir satıra tıklayın.", font_size=14, height=24)
    show_rows()

def rows_of(frame):
    """Tablonun satırları: metin olarak fiyatlar ve "id" olarak DataFrame'in indeksi."""
    shown = frame.assign(price=frame["price"].map("{:.2f}".format), total=frame["total"].map("{:,.2f}".format))
    rows = shown.to_dict("records")
    for row, index in zip(rows, frame.index):
        row["id"] = index
    return rows

def show_rows():
    city = view["city"].value
    frame = sales if city == ALL_CITIES else sales[sales["city"] == city]
    view["table"].rows = rows_of(frame)
    view["count"].text = f"{len(frame)} satış, {frame['units'].sum()} adet"

def show_row(table, row):
    sale = sales.loc[row["id"]]
    view["detail"].text = f"{sale['city']}: {sale['units']} × {sale['product']}, toplam {sale['total']:,.2f}"

App(start, title="Satışlar", size=("100%", 460))
```

- DataFrame olduğu gibi kalır; tablo onun göz için yapılmış bir kopyasını alır. Süzmek pandas'ın işidir: uygulama
  yalnız sonucu gösterir (`table.rows = ...`).
- Tablonun kendi metinleri verilmezse İngilizcedir (`Filter`, `ALL`, `No data found!`): yukarıdaki gibi Türkçelerini
  verin.
- `examples/dataframe.ipynb`'de bir arama, bir süzgeç ve bir satırın ayrıntısı vardır; `examples/dashboard.ipynb` bir
  tabloyu, bir grafiği ve birkaç sayıyı bir araya getirir.

## Grafikler: GraphBox

```python
by_city = sales.groupby("city")["total"].sum()
GraphBox(type="bar", labels=list(by_city.index), values=by_city, format_value="{:,.0f}")
```

- `type`: `"line"`, `"area"`, `"bar"`, `"pie"`, `"doughnut"`, `"radar"`, `"scatter"`, `"bubble"`.
- **Değerler listeler, numpy dizileri ya da bir pandas Series olabilir.** Etiketler metindir: `list(series.index)`,
  tarihler için de `df["day"].dt.strftime("%d %b")`.
- Daha çok çizgi ya da çubuk, her sütun için bir tane:
  `datasets=[{"label": name, "data": df[name]} for name in ["Çay", "Kahve"]]`.
- numpy'dan bir saçılım grafiği: `data=[{"x": x, "y": y} for x, y in zip(xs.tolist(), ys.tolist())]`.
- `format_value` bir fonksiyon değil bir biçim metnidir, çünkü sayfa çizerken bir sayının metnine ihtiyaç duyar:
  `"{}"`, `"{:.2f}"`, `"{:,}"`, `"{:,.0f} TL"`, `"{:.1%}"`.
- Sonra: `graph.set_values([...])`, `graph.set_labels([...])`, `graph.set_type("line")`, `graph.add_value("Nis", 15)`.
  `on_click(graph, item)`: `item["label"]`, `item["value"]`.

### Canlı bir grafik ve bir kayıt

```python
from ozdenui_jupyter import App, GraphBox, LogView, VGroup, every
import random
import time

POINTS = 30
history = [round(20 + random.uniform(-3, 3), 1) for _ in range(12)]   # start()'ın dışında: kalır

def start(page):
    with VGroup(gap=12, padding=16):
        chart = GraphBox(type="area", title_text="Sıcaklık", labels=[""] * len(history), values=history,
                         curve="smooth", show_points=False, max_count=POINTS, format_value="{:.1f}°",
                         width="100%", height=220)
        log = LogView(fill=True)
    every(1000, lambda: measure(chart, log))

def measure(chart, log):
    value = round(20 + random.uniform(-3, 3), 1)
    history.append(value)
    del history[:-POINTS]                               # grafik POINTS değer tutar: liste de
    chart.add_value(time.strftime("%H:%M:%S"), value)   # POINTS değerden sonra en eskisi gider
    if value > 22:
        log.warn(f"Sıcak: {value}°")
    else:
        log.info(f"{value}°")

App(start, title="Bir sensör", size=("100%", 480))
```

- `max_count` büyüyen bir grafiğin son değerlerini tutar; `start()`'ta kurulan `every()` sayfa yeniden yapılınca
  yeniden kurulur.
- `examples/charts.ipynb`'de tıklanabilen çubuklar, bir halka grafik ve bir DataFrame'in grafiği vardır.

## matplotlib çizimleri

Bir `ImageView` bir matplotlib figürünü gösterir; `view.set_image(figure)` onun yerine yenisini koyar. Aynı boyda yeni
bir resim yakınlığı korur ve göz kırpmaz; bu yüzden bir çizim bir kaydırıcıyı izleyebilir:

```python
from ozdenui_jupyter import App, HGroup, ImageView, Label, Slider, VGroup
from matplotlib.figure import Figure
import numpy as np

PLOT = {"light": {"ground": "#FFFFFF", "ink": "#30343B", "line": "#2A78D6"},
        "dark": {"ground": "#1C1C1B", "ink": "#D8DCE3", "line": "#7FB6DE"}}
view = {"frequency": 3}

def start(page):
    view["colors"] = PLOT[page.app.theme]
    page.color = view["colors"]["ground"]
    with VGroup(gap=10, padding=16, align="left top"):
        with HGroup(height=36, gap=12, align="left center"):
            Label(text="Frekans", font_size=14)
            Slider(value=view["frequency"], min_value=1, max_value=10, step=1, width=240, on_change_end=change)
            view["number"] = Label(text=str(view["frequency"]), font_size=14, bold=True)
        view["plot"] = ImageView(width="100%", fill=True, show_toolbar=False)
    draw()

def change(slider):
    view["frequency"] = int(slider.value)
    view["number"].text = str(view["frequency"])
    draw()

def draw():
    colors = view["colors"]
    figure = Figure(figsize=(8, 3), dpi=100, facecolor=colors["ground"])
    axes = figure.add_subplot(facecolor=colors["ground"])
    x = np.linspace(0, 2 * np.pi, 400)
    axes.plot(x, np.sin(view["frequency"] * x), color=colors["line"], linewidth=2)
    axes.tick_params(colors=colors["ink"])
    for edge in axes.spines.values():
        edge.set_color(colors["ink"])
    view["plot"].set_image(figure)

App(start, title="Bir çizim", size=("100%", 420))
```

- **Figürleri `pyplot` ile değil, `matplotlib.figure.Figure` ile yapın.** Bir `Figure` yalnız kodunuza aittir: onu
  bıraktığınızda gider ve defterin her hücresinin paylaştığı durum olan pyplot onu hiç görmez.
- `pyplot` ile (`fig, ax = plt.subplots()`) `set_image(fig)`'den sonra `plt.close(fig)` çağırın. Yoksa pyplot,
  uygulamanın yaptığı her figürü o paylaşılan durumda tutar; kaydırıcının her hareketinde bir tane daha, onları bir şey
  kapatana kadar.
- `on_change_end` kaydırıcı bırakılınca çizer; `on_change` o hareket ederken çizer (yapılması uzun süren bir çizim elin
  gerisinde kalır).
- Çizime, buradaki gibi, temanın renklerini verin: koyu bir uygulamada beyaz bir çizim göz alan bir ışık lekesidir.
- `examples/plot_explorer.ipynb`'de daha çok kaydırıcı ve bir çizim seçimi vardır.

## Resimler

Bir resim bir dosya yolu, bytes, bir Pillow resmi, bir matplotlib figürü ya da bir adres olabilir:

```python
Icon(width=48, height=48, picture="logo.png")               # çekirdeğin bir dosyası
view = ImageView(height=400, image=Image.open("foto.jpg"))  # Pillow resmi: tekerlekle yakınlaşır, sürükleyince kayar
view.set_image(open("tarama.png", "rb").read())             # bytes
```

- Bir yol çekirdeğin bir yoludur (6. bölüm): kişinin bir resmi bir `FilePicker` ile gelir.
- Bir resim sayfaya çağrının içinde, çekirdeğin bağlantısından gider: çekirdek uzaktaysa büyük bir resim zaman alır.
  Önce onu Python'da küçültün (`image.thumbnail((800, 800))`).
- `picture_address(picture)` bir resmin adresini bir kez verir; çok kez gösterdiğiniz bir resim için kullanın.

### Python'da yapılmış bir galeri

```python
from ozdenui_jupyter import App, ItemList, VGroup
from PIL import Image, ImageOps

COLORS = [("Deniz", "#0B3D60", "#5FB7E5"), ("Kum", "#8A5A20", "#F2D49B"), ("Orman", "#123B1E", "#7CC47F"),
          ("Gül", "#5A1030", "#F29BB8"), ("Gece", "#101020", "#6A6AD0"), ("Güneş", "#7A3000", "#FFC04D")]

def tile(dark, light):
    """Bir Pillow resmi: yukarıdan gelen yumuşak bir ışık."""
    ground = Image.linear_gradient("L").resize((240, 160))
    return ImageOps.colorize(ground, black=light, white=dark)

pictures = [{"text": name, "icon_file": tile(dark, light)} for name, dark, light in COLORS]

def start(page):
    with VGroup(padding=16):
        ItemList(items=pictures, layout="grid", style_name="gallery", width="100%", fill=True)

App(start, title="Galeri", size=("100%", 420))
```

`ItemList(layout="grid", style_name="gallery")` çok sayıda resmi karolar olarak gösterir (koyu bir uygulamada koyu
ikizi). `examples/photos.ipynb` bir klasörün fotoğraflarını gösterir.

## Kayıtlar: LogView

```python
log = LogView(height=300)
log.info("Dosya okunuyor")
log.success("Bitti")
log.error("Dosya orada değil")
log.capture_print()                                     # print() onun içine gider (hatalar da, hata olarak)
logging.getLogger().addHandler(log.logging_handler())   # logging modülü de
```

- Uygulamanın bir fonksiyonunun yazdırdıkları zaten uygulamanın altına gider (10. bölüm); `capture_print()` onları
  bunun yerine, uygulamanın bir parçası olan `LogView`'e gönderir.
- Görünüm, okuyan kişi yukarı kaydırana kadar son satırı izler. Bir metin hiçbir zaman HTML olarak okunmaz.

## Metinler, JSON ve kod

| | |
|---|---|
| `MarkdownView(text="# Bir rapor\n\nBirkaç **kalın** kelime")` | `view.append_text(piece)` sona ekler: bir yapay zekânın geldikçe yazdığı cevap; `view.load_file("notlar.md")` |
| `JsonView(value=data, height=400, on_select=fn)` | her değer, bir milyon öğe de; bir tıklama yolunu söyler: `view.selected_path_text` (`users[0].name`), `view.selected_value` |
| `JsonEditor(value=rows, height=360, on_change=fn)` | bir tabloda yazılan JSON listesi ya da sözlüğü; `on_change(editor, value)` değerin bütününü alır |
| `CodeEditor(value="x = 1", language="python", height=300, on_change=fn)` | Python, JavaScript, JSON, HTML, CSS, SQL, Bash; `editor.value` |
| `ChatView(empty_text="Bir şey sorun", on_send=answer)` | bir yapay zekâyla konuşma: `on_send(chat, text)`; bir cevap Markdown'dır: `key = chat.add_message(role="assistant")`, sonra `chat.append_text(key, piece)` |
| `WebView(html=df.to_html(), height=300)` | betikleriyle bir HTML metni: bir pandas tablosu, bir plotly grafiği (`fig.to_html()`) |

- Bir Markdown metni hiçbir zaman HTML olarak okunmaz ve içindeki hiçbir betik çalışmaz. `![Bir çizim](plot.png)`
  çekirdeğin bir dosyasını okur; bir matplotlib figürü `f"![Bir çizim]({picture_address(figure)})"` olarak girer.
- Bir `JsonEditor` yalnız JSON verisi alır (metinler, sayılar, True / False, None, listeler ve sözlükler): bir tarih,
  `json` modülünde olduğu gibi reddedilir.
- Bir `ChatView` cevabının parçaları bir arka plan işinden gelebilir (`run_in_background`): uygulama çalışmaya devam
  eder (`examples/chat.ipynb`).
- `examples/documents.ipynb` metin görünümlerini gösterir.

## Sonraki bir hücre, yeni veri

Uygulama hücresinden sonra da sürer ve sonraki bir hücre onu değiştirebilir: nesneler Python nesneleridir, komutlar da
sayfaya sırayla gider.

```python
# sonraki bir hücre, "Süzmek ve seçmek"in uygulamasının altında: yeni bir satış, uygulama da onu gösterir
from ozdenui_jupyter import call_soon

sales.loc[len(sales)] = ["Konya", "Çay", 80, 2.7, 216.0]
call_soon(show_rows)                        # uygulamanın bir fonksiyonu, uygulamanın iş parçacığında
view["detail"].text = "Konya yeni."         # bir nesne hemen değişir
```

- **Nesneleri doğrudan değiştirin** (`label.text = ...`, `table.rows = ...`, `chart.set_values(...)`) ya da uygulamanın
  bir fonksiyonunu **`call_soon(fn)`**'e verin: fonksiyon uygulamanın iş parçacığında, tıklamalarla sırayla, her
  seferinde tek başına çalışır.
- **Python'un tuttuklarını okuyun**: `select.value`, `table.rows`, `field.text`, `slider.value`. Açıklamasında sayfaya
  sorulduğu yazan bir değer (bir `SmartTable`'ın `table.selected_row`'u, bir `CodeEditor`'ün `editor.value`'su),
  `measure()` gibi, yalnız uygulamanın fonksiyonlarında çalışır.
- **Uzun bir hücre uygulamayı sürebilir**: her adımda `bar.value = ...` veren bir döngü her adımı hemen gösterir (bir
  hesabın ilerlemesi). Bu arada uygulamanın tıklamaları hücreyi bekler. `examples/long_cell.ipynb`.
- **Run All** çalışır: `App(...)`, hücresi devam etmeden önce `start()`'ı çalıştırır; bu yüzden `view["detail"]`
  sonraki hücreler için hazırdır (koyu bir defterin tek durumunu 4. bölümün "Run All" kısmı anlatır).
- Bir hücre bir kez çalışır; sürekli değişen veriyi izlemek için uygulamaya bir zamanlayıcı (`every()`) ya da
  `run_in_background()`'da bir iş koyun.

## Sonraki

[9. bölüm: Kendi bileşeniniz](09-your-own-component.md).
