import streamlit as st
import requests
from PIL import Image
import io

st.set_page_config(page_title="AI Virtual Try-On", layout="wide")

st.title("👕 AI Virtual Try-On Service")
st.info("Now optimized for high-quality fabric folds (50 denoise steps).")

col1, col2 = st.columns(2)

with col1:
    st.header("1. Target Body")
    person_file = st.file_uploader("Upload Mannequin/Person", type=["jpg", "png", "jpeg"])
    if person_file:
        st.image(person_file, width=400)

with col2:
    st.header("2. Clothing Item")
    cloth_file = st.file_uploader("Upload Clothing Image", type=["jpg", "png", "jpeg"])
    if cloth_file:
        st.image(cloth_file, width=400)

st.divider()

if st.button("Generate High-Quality Try-On", use_container_width=True):
    if person_file and cloth_file:
        with st.spinner("AI is calculating fabric physics and shadows... (approx. 45-60s)"):
            files = {
                "person_image": person_file.getvalue(),
                "cloth_image": cloth_file.getvalue()
            }
            
            try:
                # Ensure your backend (main.py) is running on port 8000
                response = requests.post("http://localhost:8000/try-on", files=files)
                
                if response.status_code == 200 and "image" in response.headers.get("Content-Type", ""):
                    output_image = Image.open(io.BytesIO(response.content))
                    
                    # Create Side-by-Side Comparison
                    res_col1, res_col2 = st.columns(2)
                    with res_col1:
                        st.subheader("Original")
                        st.image(person_file, caption="Before", use_container_width=True) # Updated parameter
                    with res_col2:
                        st.subheader("Result")
                        st.image(output_image, caption="After (High Detail Folds)", use_container_width=True) # Updated parameter
                    
                    # Download Button
                    buf = io.BytesIO()
                    output_image.save(buf, format="JPEG")
                    st.download_button("Download High-Res Result", buf.getvalue(), "try_on_result.jpg", "image/jpeg")
                
                else:
                    error_data = response.json()
                    st.error(f"Error: {error_data.get('details', 'Unknown AI Error')}")
            
            except Exception as e:
                st.error(f"Connection Error: {e}")
    else:
        st.warning("Please upload both images first!")