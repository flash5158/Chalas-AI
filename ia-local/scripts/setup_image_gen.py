
import os
import torch
from diffusers import StableDiffusionPipeline

def download_sd():
    print("Downloading Stable Diffusion v1-5 for Local Offline Use...")
    try:
        model_id = "runwayml/stable-diffusion-v1-5"
        pipe = StableDiffusionPipeline.from_pretrained(model_id, torch_dtype=torch.float16)
        pipe.save_pretrained("models/stable-diffusion-v1-5")
        print("SUCCESS: Model weights saved to 'models/stable-diffusion-v1-5'")
    except Exception as e:
        print(f"Error downloading model: {e}")

if __name__ == "__main__":
    if not os.path.exists("models/stable-diffusion-v1-5"):
        download_sd()
    else:
        print("Model already exists locally at 'models/stable-diffusion-v1-5'")
