# Real Estate: Odoo 19 Emlak Yönetimi Modülü

![Odoo](https://img.shields.io/badge/Odoo-19.0-714B67?logo=odoo&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-15-4169E1?logo=postgresql&logoColor=white)
![License](https://img.shields.io/badge/License-LGPL--3-blue)

Emlak ilanlarını, gelen teklifleri ve satış sürecini yöneten bir Odoo 19 modülü.
**Odoo Middle East** tarafından **İstanbul Sabahattin Zaim Üniversitesi**'nde düzenlenen *Odoo Teknik Atölye* (27–28 Kasım 2026) kapsamında sıfırdan geliştirildi.

![İlan listesi](docs/screenshots/property-list.png)

## Özellikler

- **İlan yönetimi:** fiyat, oda sayısı, alan, bahçe ve müsaitlik tarihi bilgileriyle liste ve form ekranları
- **Otomatik hesaplama:** toplam alan, yaşam alanı ile bahçe alanının toplamı olarak anlık hesaplanır (`@api.depends`)
- **İlişkisel veri:** ilan türü (`Many2one`), renkli etiketler (`Many2many`), alıcı ve emlakçı, teklif listesi (`One2many`)
- **Satış süreci:** `Yeni → Teklif Alındı → Teklif Kabul Edildi → Satıldı` durum çubuğu, **Sat** ve **İptal Et** butonları
- **Teklif akışı:** tek tıkla kabul ve ret. Kabul edilen teklif ilanın alıcısını ve satış fiyatını otomatik doldurur
- **İş kuralları ve doğrulamalar:**
  - SQL kısıtları: beklenen fiyat ve teklif fiyatı pozitif olmalı, tür adı benzersiz olmalı
  - Python kısıtı: satış fiyatı, beklenen fiyatın %90'ının altında olamaz
  - Satılmış ilan iptal edilemez, iptal edilmiş ilan satılamaz

## Ekran Görüntüleri

| İlan formu | Teklifler |
|---|---|
| ![İlan formu](docs/screenshots/property-form.png) | ![Teklifler](docs/screenshots/offers.png) |
| **Satılmış ilan** | **Doğrulama hatası (%90 kuralı)** |
| ![Satılmış ilan](docs/screenshots/property-sold.png) | ![Doğrulama](docs/screenshots/validation-error.png) |

## Veri Modeli

```mermaid
erDiagram
    ESTATE_PROPERTY }o--|| ESTATE_PROPERTY_TYPE : "property_type_id"
    ESTATE_PROPERTY }o--o{ ESTATE_PROPERTY_TAG : "tag_ids"
    ESTATE_PROPERTY ||--o{ ESTATE_PROPERTY_OFFER : "offer_ids"
    ESTATE_PROPERTY }o--o| RES_PARTNER : "buyer_id"
    ESTATE_PROPERTY }o--o| RES_USERS : "sales_person_id"
    ESTATE_PROPERTY_OFFER }o--|| RES_PARTNER : "partner_id"
```

| Model | Açıklama |
|---|---|
| `estate.property` | İlan: fiyatlar, alanlar, durum, satış butonları |
| `estate.property.type` | İlan türü (Daire, Villa, Müstakil Ev…) |
| `estate.property.tag` | Renkli etiketler (Deniz Manzaralı, Havuzlu…) |
| `estate.property.offer` | İlana verilen teklifler, kabul ve ret işlemleri |

## Proje Yapısı

```
estate/
├── __manifest__.py
├── models/
│   ├── estate_property.py          # Ana model, hesaplanan alan, butonlar, kısıtlar
│   ├── estate_property_offer.py    # Teklif modeli, kabul ve ret mantığı
│   ├── estate_property_tag.py
│   └── estate_property_type.py
├── security/
│   └── ir.model.access.csv         # Erişim yetkileri
└── views/
    ├── estate_property_views.xml   # Liste, form, durum çubuğu
    ├── estate_property_offer_views.xml
    ├── estate_property_tag_views.xml
    ├── estate_property_type_views.xml
    └── estate_menus.xml
```

## Kurulum

1. Odoo 19 kaynak kodunu ve PostgreSQL'i kurun.
2. Bu depoyu klonlayın ve klasörü `addons_path`'e ekleyin:
   ```bash
   git clone https://github.com/azadaygun65-byte/odoo-teknik-atolye.git
   ```
   ```ini
   addons_path = /path/to/odoo/addons,/path/to/odoo-teknik-atolye
   ```
3. Modülü kurun:
   ```bash
   ./odoo-bin -c odoo.conf -d estate -i estate
   ```
4. Tarayıcıda `http://localhost:8069` adresine gidin ve **Real Estate** uygulamasını açın.

## Atölye Notları

Modülün atölyede adım adım nasıl yazıldığını, Python, XML ve CSV dosyalarının görevlerini, karşılaşılan hataları ve atölyeden ekran görüntülerini Türkçe olarak [docs/ATOLYE_NOTLARI.md](docs/ATOLYE_NOTLARI.md) dosyasında bulabilirsiniz.

## Teşekkür

Atölyeyi düzenleyen **Odoo Middle East** ekibine ve eğitmen **Süleyman Mammadov**'a teşekkürler.

---

**Azad Aygün** · Bilgisayar Mühendisliği, İstanbul Sabahattin Zaim Üniversitesi
