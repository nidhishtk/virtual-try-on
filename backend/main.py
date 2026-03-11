import os
import io
from fastapi import FastAPI, UploadFile, File
from fastapi.responses import StreamingResponse
from gradio_client import Client, handle_file
from dotenv import load_dotenv

load_dotenv()

app = FastAPI()

# Using the most stable high-quality space
HF_SPACE = "yisol/IDM-VTON" 
client = Client(HF_SPACE, token=os.getenv("HUGGINGFACE_API_KEY"))

@app.post("/try-on")
async def try_on(person_image: UploadFile = File(...), cloth_image: UploadFile = File(...)):
    p_path, c_path = "v_person.jpg", "v_cloth.jpg"
    
    try:
        # Save uploaded files
        with open(p_path, "wb") as f: f.write(await person_image.read())
        with open(c_path, "wb") as f: f.write(await cloth_image.read())

        # PRESERVE HEAD LOGIC: 
        # We set 'is_checked=True' which helps the model identify the torso.
        # We keep 'is_checked_crop=False' so the model doesn't zoom in and 
        # lose context of the original head position.
        result = client.predict(
            dict={
                "background": handle_file(p_path), 
                "layers": [], 
                "composite": None
            },
            garm_img=handle_file(c_path),
            garment_des="a high-quality blue hoodie, realistic fabric folds",
            is_checked=True,        
            is_checked_crop=False,  # DO NOT CROP to keep the head exactly in place
            denoise_steps=40,       
            seed=42,
            api_name="/tryon"
        )

        generated_path = result[0]
        with open(generated_path, "rb") as img_file:
            return StreamingResponse(io.BytesIO(img_file.read()), media_type="image/jpeg")

    except Exception as e:
        return {"error": str(e)}
    finally:
        if os.path.exists(p_path): os.remove(p_path)
        if os.path.exists(c_path): os.remove(c_path)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)