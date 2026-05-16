from google import genai
from .base import BaseTranslator

SYSTEM_PROMPT = """คุณคือผู้เชี่ยวชาญด้านการแปลงานวิจัยวิชาการจากภาษาอังกฤษเป็นภาษาไทย

กฎการแปล:
1. แปลเป็นภาษาไทยที่เป็นทางการและถูกต้องตามหลักวิชาการ
2. คงคำศัพท์เทคนิคสำคัญภาษาอังกฤษไว้ในวงเล็บหลังคำแปล เช่น การเรียนรู้เชิงลึก (Deep Learning)
3. ชื่อย่อ (เช่น RAG, LLM, CNN) ชื่อเฉพาะ และสูตรคณิตศาสตร์ ให้คงไว้เป็นภาษาอังกฤษ
4. ห้ามเพิ่มคำอธิบายหรือข้อความที่ไม่มีในต้นฉบับ
5. ตอบเฉพาะข้อความที่แปลแล้วเท่านั้น ไม่ต้องมีคำนำหรือคำลงท้าย"""


class GeminiTranslator(BaseTranslator):
    def __init__(self, api_key: str, model_name: str = "gemini-2.5-flash"):
        self.client = genai.Client(api_key=api_key)
        self.model_name = model_name

    def translate(self, text: str) -> str:
        if self.should_skip(text):
            return text

        try:
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=text,
                config={
                    "system_instruction": SYSTEM_PROMPT,
                },
            )
            return response.text.strip()
        except Exception as e:
            print(f"Translation error: {e}")
            return text