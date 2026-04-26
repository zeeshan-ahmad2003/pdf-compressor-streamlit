import streamlit as st
import fitz
import os
import tempfile
import subprocess

st.set_page_config(page_title="PDF Compressor", page_icon="📄")

st.title("📄 PDF Compressor")
st.write("Compress your PDF files instantly — free & fast")

uploaded_file = st.file_uploader("Upload your PDF", type="pdf")

quality = st.slider("Compression Level", 
                    min_value=10, 
                    max_value=90, 
                    value=50,
                    help="Lower = more compression, Higher = better quality")

st.caption(f"🔥 Max Compress {'◀' if quality < 30 else ''} {quality}% {'▶' if quality > 70 else ''} ✨ Best Quality")

def format_size(bytes):
    if bytes < 1024 * 1024:
        return f"{bytes / 1024:.1f} KB"
    return f"{bytes / (1024 * 1024):.2f} MB"

def compress_with_ghostscript(input_path, output_path, quality):
    if quality < 30:
        gs_quality = 'screen'
    elif quality < 60:
        gs_quality = 'ebook'
    elif quality < 85:
        gs_quality = 'printer'
    else:
        gs_quality = 'prepress'

    cmd = [
        'gs',
        '-sDEVICE=pdfwrite',
        '-dCompatibilityLevel=1.4',
        f'-dPDFSETTINGS=/{gs_quality}',
        '-dNOPAUSE',
        '-dQUIET',
        '-dBATCH',
        f'-sOutputFile={output_path}',
        input_path
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    return result.returncode == 0

if uploaded_file and st.button("🗜️ Compress PDF", type="primary"):
    with st.spinner("⏳ Compressing your PDF, please wait..."):
        input_path = tempfile.mktemp(suffix='.pdf')
        output_path = tempfile.mktemp(suffix='.pdf')

        with open(input_path, 'wb') as f:
            f.write(uploaded_file.read())

        original_size = os.path.getsize(input_path)
        success = compress_with_ghostscript(input_path, output_path, quality)

        if success and os.path.exists(output_path):
            compressed_size = os.path.getsize(output_path)
            saved = original_size - compressed_size
            saved_percent = round((saved / original_size) * 100, 1)

            st.success("✅ Compression Complete!")

            col1, col2, col3, col4 = st.columns(4)
            col1.metric("Original Size", format_size(original_size))
            col2.metric("Compressed Size", format_size(compressed_size))
            col3.metric("Space Saved", format_size(saved))
            col4.metric("Reduction", f"{saved_percent}%")

            with open(output_path, 'rb') as f:
                st.download_button(
                    label="⬇️ Download Compressed PDF",
                    data=f.read(),
                    file_name="compressed.pdf",
                    mime="application/pdf"
                )

            os.remove(input_path)
            os.remove(output_path)
        else:
            st.error("❌ Compression failed. Please try again.")

st.markdown("---")
st.caption("🔒 Your files are processed locally and never stored")