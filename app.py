import streamlit as st
import PyPDF2
import io
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter


def create_watermark_pdf(line1: str, line2: str) -> io.BytesIO:
    """Create a single-page PDF containing the watermark."""
    packet = io.BytesIO()
    can = canvas.Canvas(packet, pagesize=letter)
    can.setFont("Helvetica", 25)
    can.setFillGray(0.2, 0.2)
    can.rotate(45)
    # First instance
    can.drawCentredString(550, 160, line1)
    can.drawCentredString(550, 120, line2)
    # Repeated instance
    can.drawCentredString(450, 0, line1)
    can.drawCentredString(450, -40, line2)
    can.save()
    packet.seek(0)
    return packet


def add_watermark_to_pdf(input_pdf_bytes: bytes, line1: str, line2: str) -> bytes:
    """Add watermark to all pages of the input PDF and return the result as bytes."""
    reader = PyPDF2.PdfReader(io.BytesIO(input_pdf_bytes))
    writer = PyPDF2.PdfWriter()

    watermark_pdf = create_watermark_pdf(line1, line2)
    watermark_reader = PyPDF2.PdfReader(watermark_pdf)
    watermark_page = watermark_reader.pages[0]

    for page in reader.pages:
        page.merge_page(watermark_page)
        writer.add_page(page)

    output = io.BytesIO()
    writer.write(output)
    output.seek(0)
    return output.getvalue()


# Page config
st.set_page_config(
    page_title="PDF Watermark Tool",
    page_icon="📄",
    layout="centered"
)

# Custom styling
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;700&display=swap');
    
    .stApp {
        background: linear-gradient(135deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%);
        font-family: 'DM Sans', sans-serif;
    }
    
    h1 {
        color: #e94560 !important;
        font-weight: 700 !important;
        letter-spacing: -0.5px;
    }
    
    .stMarkdown p {
        color: #a2a2b2;
    }
    
    .upload-section {
        background: rgba(255, 255, 255, 0.05);
        border: 1px solid rgba(233, 69, 96, 0.3);
        border-radius: 16px;
        padding: 2rem;
        margin: 1.5rem 0;
    }
    
    .stTextInput > div > div > input {
        background: rgba(255, 255, 255, 0.08) !important;
        border: 1px solid rgba(233, 69, 96, 0.4) !important;
        border-radius: 8px !important;
        color: #fff !important;
    }
    
    .stDownloadButton > button {
        background: linear-gradient(90deg, #e94560, #ff6b6b) !important;
        color: white !important;
        border: none !important;
        border-radius: 8px !important;
        padding: 0.75rem 2rem !important;
        font-weight: 600 !important;
        transition: transform 0.2s ease, box-shadow 0.2s ease !important;
    }
    
    .stDownloadButton > button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 8px 25px rgba(233, 69, 96, 0.4) !important;
    }
    
    .success-box {
        background: rgba(46, 213, 115, 0.15);
        border: 1px solid rgba(46, 213, 115, 0.4);
        border-radius: 12px;
        padding: 1rem 1.5rem;
        color: #2ed573;
    }
    
    div[data-testid="stFileUploader"] {
        background: rgba(255, 255, 255, 0.03);
        border-radius: 12px;
        padding: 1rem;
    }
</style>
""", unsafe_allow_html=True)

# Header
st.title("📄 PDF Watermark Tool")
st.markdown("Add confidential watermarks to your PDF documents with ease.")

st.markdown("---")

# Watermark text inputs
col1, col2 = st.columns(2)
with col1:
    line1 = st.text_input(
        "Watermark Line 1",
        value="This document is strictly confidential",
        help="First line of the diagonal watermark"
    )
with col2:
    line2 = st.text_input(
        "Watermark Line 2",
        value="and not for public use.",
        help="Second line of the diagonal watermark"
    )

st.markdown("")

# File uploader
uploaded_file = st.file_uploader(
    "Upload your PDF file",
    type=["pdf"],
    help="Select a PDF file to add watermarks to"
)

if uploaded_file is not None:
    file_bytes = uploaded_file.read()
    
    with st.spinner("Adding watermark to your PDF..."):
        try:
            watermarked_pdf = add_watermark_to_pdf(file_bytes, line1, line2)
            
            st.markdown('<div class="success-box">✅ Watermark added successfully!</div>', unsafe_allow_html=True)
            st.markdown("")
            
            # Generate output filename
            original_name = uploaded_file.name
            if original_name.lower().endswith('.pdf'):
                output_name = original_name[:-4] + "_watermarked.pdf"
            else:
                output_name = original_name + "_watermarked.pdf"
            
            st.download_button(
                label="⬇️ Download Watermarked PDF",
                data=watermarked_pdf,
                file_name=output_name,
                mime="application/pdf"
            )
            
        except Exception as e:
            st.error(f"An error occurred: {str(e)}")

# Footer
st.markdown("---")
st.markdown(
    "<p style='text-align: center; color: #666; font-size: 0.85rem;'>"
    "Watermarks are added diagonally across each page with semi-transparent gray text."
    "</p>",
    unsafe_allow_html=True
)
