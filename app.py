import streamlit as st
import tempfile
import os

from pdf_processor.extractor import extract_text_blocks
from pdf_processor.writer import write_translated_pdf
from translator.gemini import GeminiTranslator

# ---- Page config ----
st.set_page_config(
    page_title="Research Paper Translator",
    page_icon="translate",
    layout="centered",
)

st.title("Research Paper Translator")
st.caption("แปลงานวิจัยภาษาอังกฤษเป็นภาษาไทย โดยรักษา layout ต้นฉบับ")

# ---- Sidebar: settings ----
with st.sidebar:
    st.header("Settings")
    api_key = st.text_input("Gemini API Key", type="password", help="ใส่ API Key จาก Google AI Studio")
    model_name = st.selectbox(
        "Model",
        options=["gemini-2.5-flash", "gemini-2.5-pro"],
        index=0,
        help="Flash = เร็วและถูก | Pro = คุณภาพสูงกว่า",
    )

# ---- Main: upload ----
uploaded_file = st.file_uploader(
    "อัปโหลดไฟล์ PDF (ภาษาอังกฤษ)",
    type=["pdf"],
    help="รองรับงานวิจัย บทความวิชาการ และเอกสารทั่วไป",
)

if not api_key:
    st.info("กรุณาใส่ Gemini API Key ในแถบด้านซ้ายก่อนเริ่มแปล")

if uploaded_file and api_key:
    st.divider()

    col1, col2 = st.columns(2)
    with col1:
        st.metric("ชื่อไฟล์", uploaded_file.name)
    with col2:
        size_kb = uploaded_file.size / 1024
        st.metric("ขนาดไฟล์", f"{size_kb:.1f} KB")

    if st.button("เริ่มแปล", type="primary", use_container_width=True):
        with tempfile.TemporaryDirectory() as tmp_dir:
            input_path = os.path.join(tmp_dir, "input.pdf")
            output_path = os.path.join(tmp_dir, "output_thai.pdf")

            # Save uploaded file to disk
            with open(input_path, "wb") as f:
                f.write(uploaded_file.getbuffer())

            try:
                # Step 1: Extract
                with st.status("กำลังอ่าน PDF...", expanded=True) as status:
                    blocks = extract_text_blocks(input_path)
                    status.update(label=f"อ่าน PDF สำเร็จ พบ {len(blocks)} บล็อกข้อความ", state="complete")

                # Step 2: Translate
                translator = GeminiTranslator(api_key=api_key, model_name=model_name)
                translations = []

                st.write("กำลังแปลข้อความ...")
                progress_bar = st.progress(0, text="เริ่มแปล...")

                for i, block in enumerate(blocks):
                    translated = translator.translate(block.text)
                    translations.append(translated)

                    percent = (i + 1) / len(blocks)
                    progress_bar.progress(
                        percent,
                        text=f"แปลแล้ว {i + 1}/{len(blocks)} บล็อก ({percent*100:.0f}%)",
                    )

                progress_bar.empty()
                st.success(f"แปลข้อความครบทั้ง {len(blocks)} บล็อกแล้ว")

                # Step 3: Write PDF
                with st.status("กำลังสร้าง PDF ภาษาไทย...", expanded=True) as status:
                    write_translated_pdf(input_path, blocks, translations, output_path)
                    status.update(label="สร้าง PDF สำเร็จ", state="complete")

                # Step 4: Download
                with open(output_path, "rb") as f:
                    output_bytes = f.read()

                st.divider()
                st.download_button(
                    label="ดาวน์โหลด PDF ภาษาไทย",
                    data=output_bytes,
                    file_name=f"translated_{uploaded_file.name}",
                    mime="application/pdf",
                    use_container_width=True,
                    type="primary",
                )

            except FileNotFoundError as e:
                st.error(str(e))
            except Exception as e:
                st.error(f"เกิดข้อผิดพลาด: {e}")