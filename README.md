<div dir="rtl">

# واژه‌نامه مترادف و متضاد فارسی مخصوص RAG و جستجو (نسخه ۳)

![Entries](https://img.shields.io/badge/Entries-17,385-blue)
![Synonyms](https://img.shields.io/badge/Synonyms-51,874-brightgreen)
![Cap](https://img.shields.io/badge/Max%20Synonyms%2FSense-5-orange)
![QA](https://img.shields.io/badge/QA%20Tests-0%20Failures-success)
![Data License](https://img.shields.io/badge/Data%20License-CC%20BY%204.0-lightgrey)

یک واژه‌نامه‌ی پالایش‌شده و استاندارد از مترادف‌ها و متضادهای فارسی معاصر که به‌طور اختصاصی برای **جستجوی RAG، موتورهای BM25 / Hybrid Search و Elasticsearch / OpenSearch** بهینه‌سازی شده است.

## چرا این دیتاست ساخته شد؟

بیشتر فایل‌های مترادف فارسی موجود در وب مستقیم از فرهنگ‌های سنتی استخراج شده‌اند و در سیستم‌های جستجوی واقعی سه مشکل جدی ایجاد می‌کنند:

1. **مسمومیت هم‌نویسه‌ها (Homographs):** در فارسی بدون اعراب، واژه‌ای مثل «ملک» هم به معنای **مِلک (دارایی/زمین)** است، هم **مَلِک (پادشاه)** و هم **مَلَک (فرشته)**؛ یا بسط دادن «آپارتمان» به «مسکن» باعث می‌شود اسناد دارویی (**مُسَکِّن**) هم در نتایج جستجو بیایند.
2. **نویز واژگان مهجور و استعاری:** کلمات ادبیِ منسوخ و معانی کنایی باعث انفجار کوئری (Query Expansion Drift) و افت دقت بازیابی می‌شوند.
3. **ناهماهنگی نیم‌فاصله:** وجود هم‌زمان دو املا مثل `فرهنگ‌نامه` و `فرهنگنامه` باعث خطای تطبیق در توکنایزرهای کلیدواژه‌ای می‌شود.

این دیتاست در **سه دور بازبینی زبانی مدخل‌به‌مدخل** (بدون حذف هیوریستیک/رگکسی) پاکسازی شده و با مجموعه‌ی تست خودکار رگرسیون و بنچمارک ۵۰ کوئری واقعی اعتبارسنجی شده است.

## آمار مقایسه و کیفیت (از فایل خام تا نسخه ۳)

| شاخص | فایل خام | نسخه `v1` | نسخه `v2` | نسخه `v3` (نهایی) |
| --- | ---: | ---: | ---: | ---: |
| تعداد مدخل | ۱۹٬۲۴۵ | ۱۸٬۱۰۲ | ۱۷٬۴۳۰ | **17,385** |
| تعداد مترادف | ۱۱۵٬۶۳۵ | ۶۰٬۸۸۷ | ۵۳٬۸۰۵ | **51,874** (۵۵.۱٪ حذف) |
| تعداد متضاد | ۱۰٬۶۵۶ | ۷٬۲۶۴ | ۶٬۸۱۲ | **6,794** (۳۶.۱٪ حذف) |
| سقف مترادف در هر معنا | نامحدود | ۲۳ | ۵ | **۵** |
| مدخل‌های بالای ۸ مترادف کل | — | ۳۹۶+ | ۱۹۴ | **۰** (۱۰۰٪ رفع) |
| تعارض‌های نیم‌فاصله | — | — | ۲۷۲ جفت | **۲ جفت** (۹۹.۳٪ رفع) |
| نشت هم‌نویسه در مترادف مقصد | — | — | ۱٬۲۸۱ پیوند | **۶۳ پیوند** (۹۵.۱٪ حذف) |

### نتیجه‌ی بنچمارک ۵۰ کوئری واقعی فارسی (۱۰ تله‌ی هم‌نویسه + ۴۰ کوئری معاصر)

| نسخه | هم‌نویسه‌ی نشت‌کرده | واژگان نویزی هم‌نویسه | پوشش کوئری‌های معاصر | میانگین مترادف هر کوئری |
| --- | ---: | ---: | ---: | ---: |
| خام | ۱۰ / ۱۰ | ۲۴۲ | ۳۸ / ۴۰ | ۷.۶ |
| `v1` | ۹ / ۱۰ | ۱۰۲ | ۳۵ / ۴۰ | ۳.۷ |
| `v2` | ۰ / ۱۰ | ۰ | ۳۴ / ۴۰ | ۳.۵ |
| **`v3`** | **۰ / ۱۰** | **۰** | **۳۷ / ۴۰** | **۳.۴** |

## ساختار مخزن (Single Source of Truth)

برای سادگی نگهداری و جلوگیری از ناهماهنگی، فقط یک فایل اصلیِ منبع (`JSON`) در مخزن قرار دارد:

- `data/synonyms_antonyms_rag_v3.json` — فایل اصلیِ ساختاریافته (`word`، `synonyms`، `antonyms`)
- `examples/rag_query_expander.py` — کلاس پایتون بدون وابستگی برای بسط کوئری + خروجی گرفتن برای Elasticsearch
- `tests/validate_rag_lexicon.py` — اسکریپت تست خودکار (اسکیما، سقف ۵، تست قناری هم‌نویسه‌ها و واژگان معاصر)
- `DATASET_CARD.md` — کارت آماده‌ی انتشار در Hugging Face

## شروع سریع

</div>

### Python (Query Expansion)
```python
from examples.rag_query_expander import PersianQueryExpander

expander = PersianQueryExpander("data/synonyms_antonyms_rag_v3.json")
print(expander.expand_query("مقایسه آپارتمان و قرارداد"))
```

### Convert to Elasticsearch / OpenSearch `.txt` (3 lines)
```python
from examples.rag_query_expander import PersianQueryExpander

expander = PersianQueryExpander("data/synonyms_antonyms_rag_v3.json")
expander.export_elasticsearch_txt("elasticsearch_synonyms_v3.txt")
```

### Run Automated QA Tests
```bash
python3 tests/validate_rag_lexicon.py data/synonyms_antonyms_rag_v3.json --max-syn-per-sense 5 --check-homographs
python3 examples/rag_query_expander.py
```

<div dir="rtl">

## مرجع اصلی، استناد و لایسنس

- **اثر اصلی:** *فرهنگ جامع واژگان مترادف و متضاد زبان فارسی*، تألیف **استاد فرج‌الله خداپرستی** (۱۳۷۶، شیراز: مؤسسه فرهنگی پژوهشی دانشنامه فارس).
- **منبع دیجیتال بالادستی:** این دیتاست بر پایه‌ی نسخه‌ی دیجیتال منتشرشده توسط **دبیرخانهٔ شورای عالی اطلاع‌رسانی** در [پایگاه پیکره‌گان (`D3911124a`)](https://www.peykaregan.ir/dataset/%D9%81%D8%B1%D9%87%D9%86%DA%AF-%D8%AC%D8%A7%D9%85%D8%B9-%D9%88%D8%A7%DA%98%DA%AF%D8%A7%D9%86-%D9%85%D8%AA%D8%B1%D8%A7%D8%AF%D9%81-%D9%88-%D9%85%D8%AA%D8%B6%D8%A7%D8%AF-%D9%81%D8%A7%D8%B1%D8%B3%DB%8C) که تحت مجوز **`Creative Commons Attribution`** عرضه شده، پالایش و برای کاربردهای RAG بازسازی شده است.
- **لایسنس:** فایل دیتای `data/synonyms_antonyms_rag_v3.json` با حفظ کامل حقوق معنوی و ذکر منبعِ اثر اصلی تحت **CC BY 4.0** و کدها و تست‌های `examples/` و `tests/` تحت **MIT** منتشر می‌شوند.
- **یادداشت احترام به حقوق پدیدآورندگان:** چنانچه مؤلف محترم یا ناشر قانونی در خصوص شرایط انتشار یا ارجاع نکته‌ای داشته باشند، با ثبت Issue در همین مخزن، اصلاح یا اقدام لازم با اولویت کامل انجام خواهد شد.

</div>

---

## English Summary

**Persian RAG Synonyms & Antonyms Lexicon (v3)** is a precision-curated Persian (Farsi) lexicon (17,385 entries, 51,874 synonyms, 6,794 antonyms) derived from Farajollah Khodaparasti's *Comprehensive Dictionary of Persian Synonyms and Antonyms* (1997 / 1376 SH, Shiraz: Daneshnameh-ye Fars) via the upstream **Creative Commons Attribution** digital release hosted on [Peykaregan (`D3911124a`)](https://www.peykaregan.ir/dataset/%D9%81%D8%B1%D9%87%D9%86%DA%AF-%D8%AC%D8%A7%D9%85%D8%B9-%D9%88%D8%A7%DA%98%DA%AF%D8%A7%D9%86-%D9%85%D8%AA%D8%B1%D8%A7%D8%AF%D9%81-%D9%88-%D9%85%D8%AA%D8%B6%D8%A7%D8%AF-%D9%81%D8%A7%D8%B1%D8%B3%DB%8C) by the Secretariat of the Supreme Council of Information and Communication Technology (SCICT).

- **Homograph-Safe:** Removes ambiguous unvocalized Persian homographs (e.g., `ملک`, `مسکن`, `پست`, `سیر`, `خرد`) from headwords and prunes 95.1% of target-side homograph leaks (`آپارتمان` → `خانه, منزل` without leaking `مسکن`).
- **Hard Cap <= 5 Synonyms/Sense:** Prevents query expansion drift and keeps average query expansion at `3.4` contemporary terms.
- **Standardized Persian ZWNJ:** Resolves 99.3% of ZWNJ/spacing conflicts across the vocabulary.
- **Single Source of Truth:** Ships as one canonical JSON file (`data/synonyms_antonyms_rag_v3.json`) under **CC BY 4.0** (code under **MIT**) with a zero-dependency Python helper (`examples/rag_query_expander.py`) to expand queries or export Elasticsearch `.txt` format on demand.
