# Odoo Teknik Atölye – Real Estate (Emlak) Modülü

27–28 Kasım 2026'da İstanbul Sabahattin Zaim Üniversitesi'nde Odoo Middle East'in düzenlediği **Odoo Teknik Atölye**'de sıfırdan yazdığım Odoo 19 modülü.
Bu modül, Odoo'nun resmi geliştirici eğitimindeki "Real Estate" örneğine dayanıyor.

Bu README, atölyede adım adım ne yaptığımızı ve her parçanın ne işe yaradığını anlatıyor.

---

## 1. Büyük resim: bir Odoo modülü 3 parçadan oluşur

| Parça | Klasör | Benzetme | Ne yapar |
|---|---|---|---|
| **Python (.py)** | `models/` | Mutfak | Veritabanı tabloları, alanlar ve hesaplamalar |
| **XML (.xml)** | `views/` | Salon ve menü | Ekranlar (liste, form), menüler ve aksiyonlar |
| **CSV (.csv)** | `security/` | Kapıdaki görevli | Kim okuyabilir, yazabilir, oluşturabilir, silebilir |

Bunlara ek olarak:
- `__manifest__.py` → modülün kimlik kartı: adı, bağımlılıkları ve **hangi dosyaların hangi sırayla** yükleneceği
- `__init__.py` → Python'a hangi dosyaları import edeceğini söyler

### Zincir

```
Python model   →  "estate.property diye bir tablo var, alanları şunlar"
     ↓
CSV            →  "kullanıcılar bu tabloyu görebilir"
     ↓
XML aksiyon    →  "bu tabloyu liste ve form olarak göster"
     ↓
XML menü       →  "Real Estate menüsüne tıklanınca o aksiyonu aç"
     ↓
Tarayıcı       →  localhost:8069'da menü, liste, form 🎉
```

Bir halka eksikse zincir kopar: model yoksa hata, CSV yoksa ekran görünmez, menü yoksa ekrana ulaşılamaz.

**Her yeni model eklerken 5 adım** (hocanın tahtaya yazdığı liste):
1. Modeli oluştur (`models/xxx.py`)
2. `models/__init__.py` dosyasına ekle
3. `security/ir.model.access.csv` dosyasına yetki satırı ekle
4. `views/` içine ekranı ve aksiyonu yaz
5. `__manifest__.py` içindeki `data` listesine XML dosyasını ekle

---

## 2. Atölyede sırayla yapılanlar

### 1. Gün (27 Kasım)

**a) İlk model: `estate.property`**
Ev ilanı tablosu: `name`, `description`, `date_availability`, `expected_price`, `selling_price`, `bedrooms`, `living_area`, `has_garden`, `garden_area`.
`class EstateProperty(models.Model)` → `models.Model` yazılmazsa Odoo bunun bir tablo olduğunu anlamaz ve **Internal Server Error** verir.

**b) Manifest, CSV ve menü**
`__manifest__.py` içinde `data` sırası önemli: menü dosyası aksiyonu kullandığı için **en sonda** olmalı.

**c) Liste ve form ekranı** (`estate_property_views.xml`)
- `<list>` → tablodaki sütunlar
- `<form>` → `<sheet>`, `<h1>` başlık, `<group>` alan grupları
- `<notebook>` + `<page>` → form içinde sekmeler ("Aciklamalar", "Alici ve Satici Bilgisi", "Teklifler Tablosu")

**d) Hesaplanan alan: Total Area**
```python
total_area = fields.Integer(compute="_compute_total_area")

@api.depends("living_area", "garden_area")
def _compute_total_area(self):
    for record in self:
        record.total_area = record.garden_area + record.living_area
```
- `compute=` → alan elle girilmez, fonksiyonla hesaplanır (formda gri görünür)
- `@api.depends` → bu alanlar değişince yeniden hesapla
- `for record in self` → birden fazla kayıt aynı anda gelebilir, her biri ayrı işlenir

**e) İlişkiler (relational fields)**

| Tür | Örnek | Anlamı |
|---|---|---|
| `Many2one` | `property_type_id`, `buyer_id`, `sales_person_id` | Birçok ilan → **bir** tür / alıcı / emlakçı |
| `One2many` | `offer_ids` | **Bir** ilanın birçok teklifi var (karşı uçta `property_id` Many2one) |
| `Many2many` | `tag_ids` | Bir ilanın birçok etiketi, bir etiketin birçok ilanı olabilir |

- `res.partner` = Odoo'daki kişiler (alıcı), `res.users` = Odoo kullanıcıları (emlakçı)
- `widget="many2many_tags"` + `options="{'color_field': 'color'}"` → etiketler renkli baloncuk olarak görünür

### 2. Gün (28 Kasım)

**f) Durum çubuğu (statusbar)**
```python
state = fields.Selection([...], default='new')
```
```xml
<header>
    <field name="state" widget="statusbar" statusbar_visible="new,offer_recieved,offer_accepted,sold"/>
</header>
```

**g) Butonlar ve iş mantığı**
- `<button name="sell_property" type="object"/>` → tıklanınca Python'daki `sell_property` fonksiyonu çalışır
- `invisible="state in ('sold','cancelled')"` → satılmış/iptal ilanda butonlar gizlenir
- `raise UserError("...")` → kullanıcıya uyarı penceresi gösterir (ör. "satılmış gayrimenkuller iptal edilemez")

**h) Teklif kabul / ret** (`estate_property_offer.py`)
- `accept_offer` → teklifi kabul eder ve ilana `write()` ile alıcıyı, satış fiyatını ve `offer_accepted` durumunu yazar
- `refuse_offer` → kabul edilmiş teklif reddedilemez

**i) Kısıtlar (constraints)**
- **SQL kısıtı** (Odoo 19'un yeni yazımı):
  ```python
  _check_expected_price = models.Constraint('CHECK(expected_price > 0)', 'beklenen fiyat 0 dan buyuk olmalı')
  ```
- **Python kısıtı**: satış fiyatı, beklenen fiyatın %90'ından düşük olamaz
  ```python
  @api.constrains(...)
  def check_valid_selling_price(self): ...  # float_compare / float_is_zero ile
  ```

---

## Atölyeden ekran görüntüleri

Eğitmenin Google Meet'te paylaştığı ekrandan alındı. Sadece paylaşılan ekran bırakıldı, katılımcılar kırpıldı.

### 1. Gün

**Yeni model eklerken izlenecek 5 adım** (`estate_property.py` ilk hali)
![Yeni model adımları](ekran-goruntuleri/01-yeni-model-adimlari.jpg)

**Menü** (`estate_menus.xml`)
![Menü XML](ekran-goruntuleri/02-menu-xml.jpg)

**Aksiyon ve liste ekranı** (`estate_property_views.xml`)
![Liste ekranı](ekran-goruntuleri/03-liste-ekrani.jpg)

**Form, notebook ve "Aciklamalar" sekmesi**
![Form sekmeler](ekran-goruntuleri/04-form-sekmeler.jpg)

**Sonuç: Odoo'da ilan formu** (`localhost:8069`)
![Odoo form](ekran-goruntuleri/05-odoo-form-sonuc.jpg)

**Hesaplanan alan: Total Area** (`@api.depends`)
![Total area](ekran-goruntuleri/06-total-area-compute.jpg)

**"Alici ve Satici Bilgisi" sekmesi**
![Alıcı satıcı](ekran-goruntuleri/07-alici-satici-sekmesi.jpg)

**Teklif modeli** (`estate_property_offer.py`)
![Teklif modeli](ekran-goruntuleri/08-teklif-modeli.jpg)

### 2. Gün

**Etiketler: Many2many + `many2many_tags` widget**
![Etiketler](ekran-goruntuleri/09-etiketler-many2many.jpg)

**Tüm alanlar ve `state` Selection alanı**
![State selection](ekran-goruntuleri/10-state-selection.jpg)

**Durum çubuğu (statusbar)**
![Statusbar](ekran-goruntuleri/11-statusbar.jpg)

**Teklif reddetme: `refuse_offer` + `UserError`**
![Refuse offer](ekran-goruntuleri/12-refuse-offer.jpg)

**Teklif kabul etme: `accept_offer` + `write()`**
![Accept offer](ekran-goruntuleri/13-accept-offer.jpg)

---

## 3. Çalıştırma

1. Odoo 19 kaynak kodu + PostgreSQL kurulu olmalı
2. `odoo.conf` içindeki `addons_path`'e bu modülün bulunduğu klasörü ekle
3. VS Code'da `Ctrl + F5` (Run Without Debugging), `launch.json` içinde `-u estate` olduğu için modül her başlatmada güncellenir
4. Tarayıcıda `localhost:8069` → Apps → "Real Estate"

**Yeniden başlat / durdur:** Odoo VS Code'dan çalışırken üstte çıkan çubuktaki 🔄 (`Cmd+Shift+F5`) ve ⏹ (`Shift+F5`).

| Ne değişti? | Ne yapmalı? |
|---|---|
| Python (.py) | Kaydet + yeniden başlat |
| XML / CSV | Kaydet + yeniden başlat + modülü **Upgrade** et (`-u estate` varsa otomatik) |

---

## 4. Atölyede en sık yaşanan hatalar (ve dersleri)

| Hata | Sebep | Çözüm |
|---|---|---|
| Internal Server Error | `class X():` içinde `models.Model` yok | `class X(models.Model):` |
| `Field "state" does not exist` / Oops | View'da kullanılan alan modelde tanımlı değil | Önce modele alanı ekle |
| Menü "aksiyon bulunamadı" | Yeni XML manifest'e eklenmemiş ya da sırası yanlış | `data` listesine ekle, menü en sonda |
| Model hiç görünmüyor | CSV'de yetki satırı yok | `ir.model.access.csv`'ye satır ekle |
| `Address already in use` | Odoo zaten başka yerde çalışıyor (port 8069 dolu) | Diğerini durdur, tek yerden çalıştır |
| Kod değişti ama etkisi yok | VS Code'da dosya **kaydedilmemiş** (sekmede ●) | `Cmd + S`; Odoo her zaman diskteki dosyayı okur |

---

## 5. Bilinen küçük hatalar (düzeltilecek)

Kod atölyedeki haliyle duruyor. Fark edilen yazım hataları:
- `estate_property.py`: `@api.constrains("exptected_price", ...)` → `expected_price` olmalı
- `estate_property.py`: ikinci SQL kısıtının mesajı "beklenen fiyat" diyor, "satış fiyatı" olmalı
- `estate_property_views.xml`: `'cancalled'` → `'cancelled'` olmalı
- `estate_property_type.py`: `_unique_selling_price` kısıtı sınıfın dışında kalmış (girintisi yok), bu yüzden etkisiz
