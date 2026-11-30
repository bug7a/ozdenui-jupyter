# 6. Diyaloglar, mesajlar ve dosyalar

## Diyaloglar cevaplarını döndürür

OzdenUI'da bir diyalog, `input()` gibi, cevabı döndüren bir fonksiyon çağrısıdır:

```python
if Dialog.confirm("Dosya silinecek.", title="Silinsin mi?", confirm_text="Sil", cancel_text="Vazgeç", danger=True):
    delete_the_file()

name = Dialog.prompt("Klasör için bir ad:", value="Fotoğraflar", confirm_text="Tamam", cancel_text="Vazgeç")
# name: yazılan metin ya da None (vazgeçildi)
choice = Dialog.ask("Değişiklikler kaydedilsin mi?", buttons=["Kaydet", "Kaydetme", "Vazgeç"])
# choice: tıklanan düğmenin metni ya da None
Dialog.alert("Kopyalama bitti.", title="Bitti", button_text="Tamam")
```

- **Bir diyalog uygulamanın fonksiyonlarında çalışır**: `start()`, bir olay, bir zamanlayıcı, bir `run_in_background()`
  işi. Kodunuz beklerken uygulama çalışmaya devam eder: öbür olaylar ve zamanlayıcılar çalışır, bir saat işlemeyi
  sürdürür. Cevabı yalnız soran fonksiyon bekler.
- **Bir hücrede değil.** Kişinin cevabı çekirdekten geçer, çekirdek de hücrenin bitmesini bekler; bu yüzden bir hücre
  o cevabı bekleyemez (4. bölüm). Soruyu uygulamanın bir fonksiyonuna koyun: soran bir düğme.
- `danger=True` onay düğmesini bir silme düğmesi olarak çizer. `Dialog.ask()` ilk düğmeyi ana düğme yapar.
- Escape ya da dışarıya bir tıklama "hayır"dır: `confirm()` için `False`, öbürleri için `None`.
- Düğmelerin metinleri verilmezse İngilizcedir (`Confirm`, `Cancel`, `OK`), `confirm()`'ün başlığı da
  (`Are you sure?`): yukarıdaki gibi Türkçelerini verin.
- Diyalog defteri değil, uygulamayı örter: hücresindeki uygulama kadar büyüktür.

### Üç sorulu bir liste

```python
from ozdenui_jupyter import App, Dialog, HGroup, ItemList, SmartButton, Toast, VGroup

GROUND = {"light": "#F4F5F7", "dark": "#1C1C1B"}
names = ["satislar.csv", "stok.csv", "siparisler.csv", "notlar.txt"]
view = {}

def start(page):
    page.color = GROUND[page.app.theme]
    with VGroup(gap=12, padding=20, align="left top"):
        with HGroup(hug=True, gap=8):
            SmartButton(text="Yeniden adlandır", on_click=rename)
            SmartButton(text="Sırala", on_click=sort)
            SmartButton(text="Sil", tone="orange", on_click=delete)
        view["list"] = ItemList(items=names, width=320, fill=True)

def chosen_name():
    """Listede seçili ad ya da None (bir toast bir ad ister)."""
    selected = view["list"].selected
    if not selected:
        Toast.warning("Önce listeden bir dosya seçin.")
        return None
    return selected[0]["text"]

def rename():
    name = chosen_name()
    if name is None:
        return
    new_name = Dialog.prompt("Yeni bir ad:", title="Yeniden adlandır", value=name, confirm_text="Tamam",
                             cancel_text="Vazgeç")
    if not new_name:
        return
    names[names.index(name)] = new_name
    view["list"].set_items(names)
    Toast.success(f"{name} artık {new_name}.")

def sort():
    order = Dialog.ask("Dosyalar neye göre sıralansın?", buttons=["Ad", "Uzunluk", "Vazgeç"])
    if order == "Ad":
        names.sort()
    elif order == "Uzunluk":
        names.sort(key=len)
    view["list"].set_items(names)

def delete():
    name = chosen_name()
    if name and Dialog.confirm(f"{name} silinecek.", title="Silinsin mi?", confirm_text="Sil", cancel_text="Vazgeç",
                               danger=True):
        names.remove(name)
        view["list"].set_items(names)

App(start, title="Dosyalar", size=("100%", 460))
```

`examples/dialogs.ipynb` her diyaloğu ve her toast'u gösterir.

## Kısa mesajlar: Toast

```python
Toast.success("Kaydedildi.")
Toast.error("Dosya kaydedilemedi.", title="Hata")
Toast.warning("Disk dolmak üzere.")
Toast.info("3 yeni mesaj", duration=0)      # ms; 0: kapatılana kadar kalır
```

Bir toast uygulamanın bir köşesinde belirir ve kendiliğinden gider. Hiç beklemez; bu yüzden bir hücre de bir toast
gösterebilir: toast en son yapılan uygulamaya gider.

## Balonlar: Tooltip

```python
Tooltip(target=save_button, text="Dosyayı kaydeder")            # fare üstündeyken
bubble = Tooltip.show(save_button, "Kaydedildi.", time=2000)    # şimdi, düğmenin yanında, 2 sn
```

Bir popover, açık kalan ve nesne tutan bir balondur; her açılışında nesnelerini sizin fonksiyonunuz yapar:

```python
def make_filters():
    CheckBox(text="Yalnız yeniler")
    CheckBox(text="Resmi olanlar")

filters = Tooltip.popover(filter_button, make_filters)   # düğmeye bir tıklama onu açar ve kapatır
filters.close()                                           # ayrıca: filters.open(), filters.is_open
```

`position` (`"top"`, `"bottom"`, `"left"`, `"right"`) bir tooltip'in yerini seçer; `side` aynısını `show()` ve
`popover()` için yapar.

## Çalışırken bir örtü: LoadingScreen

```python
from ozdenui_jupyter import App, Label, LoadingScreen, VGroup, run_in_background
import time

view = {}

def start(page):
    with VGroup(gap=8):
        Label(text="Bu ayın siparişleri", font_size=15)
        view["result"] = Label(text="…", font_size=40, bold=True)
    view["loading"] = LoadingScreen(title_text="Satışlar", message_text="Siparişler okunuyor…")
    run_in_background(read_orders)

def read_orders():
    for step in range(1, 6):
        time.sleep(0.4)                              # yavaş bir iş: bir indirme, büyük bir dosya
        view["loading"].set_progress(step / 5)       # 0'dan 1'e: dönen simgenin altında bir çubuk
    view["result"].text = "1.204"
    view["loading"].close()                          # yavaşça kaybolur

App(start, title="Yükleniyor", size=("100%", 260))
```

- Ekran bütün uygulamayı örter (`cover=box`: yalnız o kutuyu). `set_message(text)` metnini değiştirir, `open()` onu
  yeniden gösterir.
- İş kendi iş parçacığında çalışır; bu yüzden uygulama örtünün altında canlı kalır (4. bölüm).

## Dosyalar: iki bilgisayar

Bir defterin, aynı bilgisayar olsalar bile, iki bilgisayarı vardır:

- tarayıcının çalıştığı ve defterin gösterildiği **kişinin bilgisayarı**;
- Python'un çalıştığı **çekirdeğin bilgisayarı**.

Kendi bilgisayarınızdaki JupyterLab'da ikisi aynı bilgisayardır. Colab'de, bir okulun ya da bir şirketin sunucusunda
birbirlerinden uzaktırlar: kodunuzdaki bir yol her zaman çekirdeğin bir yoludur ve tarayıcı Python'a kişinin
bilgisayarındaki bir yolu veremez. Bu yüzden dosyalar için üç araç vardır:

| | dosya nerede | Python'da elinize geçen |
|---|---|---|
| `FilePicker` | kişinin bilgisayarında | çekirdekte onun bir kopyası: `file["path"]` |
| `open_file()`, `save_file()`, `choose_folder()` | çekirdeğin bilgisayarında | gerçek bir yol ya da `None` |
| `download(data, name)` | çekirdeğin bilgisayarında (ya da bellekte) | hiçbir şey: tarayıcı onu kişi için kaydeder |

### Kişinin dosyaları: FilePicker

`FilePicker`, dosya bırakılan ya da tıklayınca tarayıcının dosya penceresini açan bir yerdir. Her dosya baytlarıyla
çekirdeğe gelir; sonra fonksiyonunuz çalışır:

```python
from ozdenui_jupyter import App, FilePicker, ItemList, SmartButton, VGroup, download
import csv

view = {"summary": []}

def start(page):
    with VGroup(gap=12, padding=20, align="left top"):
        FilePicker(accept=".csv", multiple=True, title_text="CSV dosyalarını buraya bırakın",
                   description_text="ya da seçmek için tıklayın", width="100%", on_change=read_files)
        view["list"] = ItemList(items=view["summary"], empty_text="Henüz dosya yok.", width="100%", fill=True)
        SmartButton(text="Özeti indir", on_click=give_summary)

def read_files(picker):
    view["summary"] = []
    for file in picker.files:
        with open(file["path"], newline="", encoding="utf-8") as opened:
            rows = sum(1 for _row in csv.reader(opened)) - 1      # başlıkların satırı olmadan
        view["summary"].append({"text": file["name"], "description": f"{rows} satır, {file['size_text']}"})
    view["list"].set_items(view["summary"])

def give_summary():
    lines = [f"{item['text']}: {item['description']}" for item in view["summary"]]
    download("\n".join(lines), "ozet.txt")

App(start, title="CSV dosyaları", size=("100%", 440))
```

- Bir dosya bir sözlüktür: `name`, `path`, `size`, `size_text`, `type`, `extension`, `last_modified`. `picker.paths`
  yalnız yollardır.
- **`file["path"]`, çekirdeğin bilgisayarında, kendine ait bir klasördeki bir kopyadır**: `open()`, `pd.read_csv()` ve
  `Image.open()` onu okur. Klasör çekirdek durunca silinir: saklamak istediğiniz bir dosyayı kopyalayın
  (`shutil.copy(file["path"], "veri/")`).
- `on_change(picker)` yeni dosyaların hepsi gelince çalışır. Büyük bir dosya zaman alır: baytlar tarayıcıdan çekirdeğe
  gider, çekirdek uzaktaysa internet üstünden.
- `accept=".pdf,.txt"` ya da `"image/*"`; `max_size` (bayt) ve `max_files`: geçemeyenler `on_error(picker, errors)`'a
  gider ve çekirdeğe hiç gelmez.
- `multiple=True` listeye ekler; bu olmadan yeni dosya eskisinin yerini alır. `directory=True`: bir tıklama bir klasör
  seçer ve onun dosyaları gelir. `picker.remove_file(0)` ve `picker.clear()` listeyi değiştirir;
  `picker.add_paths([...])` çekirdeğin bilgisayarında zaten bulunan dosyaları ekler.
- **Tarayıcı dosya penceresini yalnız kişinin bir tıklamasından sonra açar.** Seçicinin üstüne bir tıklama her zaman
  çalışır; kodunuzdaki `picker.open()` yalnız bir tıklamanın hemen ardından (bir düğmenin fonksiyonunda) çalışır, hiçbir
  zaman bir zamanlayıcıdan ya da bir hücreden değil.
- `title_text`, `description_text`: metinleri (verilmezse İngilizcedir, yukarıdaki gibi Türkçelerini verin);
  `icon_file`: simgesinin yerinde sizin bir resminiz.

`examples/upload.ipynb` bir CSV dosyasını pandas ile okur ve yeni bir dosya geri verir.

### Çekirdeğin dosyaları: open_file, save_file, choose_folder

Bu üçü **uygulamanın içinde** bir diyalog gösterir: çekirdeğin bilgisayarındaki klasörleri ve dosyaları gösteren bir
kart. Gerçek bir yol döndürürler; bu yüzden `open()` ve `pathlib` onunla çalışır:

```python
path = open_file(file_types=("Resimler (*.png;*.jpg)", "Tüm dosyalar (*.*)"))  # bir yol ya da None
paths = open_file(multiple=True)                                               # bir liste ya da None
target = save_file(file_name="rapor.csv", file_types=("CSV (*.csv)",))         # nereye kaydedilecek ya da None
folder = choose_folder(directory="veri")                                       # bir klasör ya da None
```

- Diyalog çekirdeğin klasöründe (çoğunlukla defterin klasörü) başlar; `directory=` onu başka bir yerde başlatır.
- `save_file()` var olan bir dosyanın yerine yazmadan önce sorar.
- Her diyalog gibi bunlar da bir hücrede değil, uygulamanın fonksiyonlarında çalışır (bir hücre açık bir hata alır).
- Bir sunucuda sunucunun dosyalarını gösterirler: kişi yalnız çekirdeğin okuyabildiklerini görür.
- Kartın kendi metinleri İngilizcedir (`Open a file`, `Open`, `Cancel`...).

### Küçük bir düzenleyici

```python
from ozdenui_jupyter import App, Dialog, HGroup, SmartButton, TextAreaField, Toast, VGroup, open_file, save_file
from pathlib import Path

GROUND = {"light": "#F4F5F7", "dark": "#1C1C1B"}
FILE_TYPES = ("Metin dosyaları (*.txt;*.md)", "Tüm dosyalar (*.*)")
view = {"path": None}

def start(page):
    page.color = GROUND[page.app.theme]
    with VGroup(gap=12, padding=20, align="left top"):
        with HGroup(hug=True, gap=8):
            SmartButton(text="Aç", on_click=open_note)
            SmartButton(text="Kaydet", tone="cyan", on_click=save_note)
            SmartButton(text="Temizle", tone="orange", on_click=clear_note)
        view["note"] = TextAreaField(title_text="Not", width="100%", height=240)

def open_note():
    path = open_file(file_types=FILE_TYPES)
    if not path:
        return
    view["note"].text = Path(path).read_text(encoding="utf-8")
    view["path"] = path
    view["note"].title_text = Path(path).name

def save_note():
    path = view["path"] or save_file(file_name="not.txt", file_types=FILE_TYPES)
    if not path:
        return
    Path(path).write_text(view["note"].text, encoding="utf-8")
    view["path"] = path
    Toast.success("Kaydedildi.", title=Path(path).name)

def clear_note():
    if Dialog.confirm("Uygulamadaki metin silinecek.", title="Not temizlensin mi?", confirm_text="Temizle",
                      cancel_text="Vazgeç", danger=True):
        view["note"].text = ""

App(start, title="Not", size=("100%", 380))
```

`examples/files.ipynb` çekirdeğin bir klasörünün ağacını ve üç diyaloğu gösterir.

### Kişiye bir dosya: download

`download(data, name)` bir dosyayı tarayıcıya verir; tarayıcı da onu, bir web sayfasından indirilen bir dosya gibi,
kişinin bilgisayarına kaydeder:

```python
download(df.to_csv(index=False), "rapor.csv")     # bir metin (UTF-8 olarak kaydedilir)
download("sonuclar/cizim.png")                    # çekirdeğin bir dosyası, yoluyla: adını korur
download(buffer.getvalue(), "cizim.png")          # bytes
```

- `data` bir yoldur (bir metin ya da bir `pathlib.Path`), bytes ya da bir metindir. Var olan bir dosyanın yolu olan
  bir metin, o dosya olarak okunur.
- Ad, kişi için dosyanın adıdır; tarayıcı nereye kaydedileceğini sorabilir ya da dosyayı İndirilenler klasörüne
  koyabilir.
- Uygulamanın bir fonksiyonunda da bir hücrede de çalışır (dosyayı en son yapılan uygulama verir).

## Sonraki

[7. bölüm: Görünüm](07-looks.md): defterin teması, minimal görünüm ve sizin renkleriniz.
