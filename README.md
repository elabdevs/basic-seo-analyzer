# SEO Analyzer CLI

Basit bir URL için temel SEO denetimi yapar: başlık, meta açıklama, H1, canonical, robots, Open Graph, sayımsal metrikler vb.

## Kurulum
```bash
python -m venv .venv && source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Kullanım
```bash
python seo_analyzer.py https://www.ornek.com --timeout 15 --json out.json
```

## Parametreler
- `url` (zorunlu): İncelenecek sayfa.
- `--timeout` (varsayılan 10s): İstek zaman aşımı.
- `--json`: Sonuçları JSON dosyasına yaz.
- `--headers`: Özel header (çoklu kullanılabilir), ör: `--headers "User-Agent=ELabDevsBot/1.0"`

## Çıktı Örnek Alanlar
- `status_code`, `elapsed_ms`
- `title`, `title_len`
- `meta_description`, `meta_description_len`
- `h1_count`, `canonical`, `robots_meta`
- `og_tags`: mevcut OG anahtarları
- `word_count`, `internal_links`, `external_links`
