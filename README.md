# Research Paper Translator (EN -> TH)

แปลงานวิจัยภาษาอังกฤษเป็นภาษาไทย โดยรักษา layout ต้นฉบับ

---

## Setup (ครั้งแรกครั้งเดียว)

### 1. ติดตั้ง dependencies
```bash
pip install -r requirements.txt
```

### 2. ดาวน์โหลด Thai Font
- ไปที่ https://fonts.google.com/specimen/Sarabun
- กด "Download family"
- แตกไฟล์ แล้วคัดลอก `Sarabun-Regular.ttf` ไปวางในโฟลเดอร์ `fonts/`

### 3. รัน app
```bash
streamlit run app.py
```

---

## วิธีใช้งาน

1. เปิดเบราว์เซอร์ที่ `http://localhost:8501`
2. ใส่ Gemini API Key ในแถบซ้าย (ได้จาก https://aistudio.google.com/)
3. อัปโหลดไฟล์ PDF ภาษาอังกฤษ
4. กด "เริ่มแปล"
5. ดาวน์โหลด PDF ภาษาไทย

---

## โครงสร้างโปรเจกต์

```
research-translator/
├── app.py                        # Streamlit UI
├── translator/
│   ├── base.py                   # BaseTranslator (abstract)
│   └── gemini.py                 # GeminiTranslator
├── pdf_processor/
│   ├── extractor.py              # อ่าน PDF + ดึง text blocks
│   └── writer.py                 # เขียน PDF ภาษาไทย
├── fonts/
│   └── Sarabun-Regular.ttf       # (ต้องดาวน์โหลดเอง)
└── requirements.txt
```

---

## การเพิ่ม Translation Model ใหม่ (ในอนาคต)

สร้างไฟล์ใหม่ใน `translator/` เช่น `claude.py`:

```python
from .base import BaseTranslator

class ClaudeTranslator(BaseTranslator):
    def __init__(self, api_key: str):
        # setup claude client
        ...

    def translate(self, text: str) -> str:
        if self.should_skip(text):
            return text
        # call claude api
        ...
```

แล้ว import ใน `app.py` ได้เลย ไม่ต้องแก้ส่วนอื่น