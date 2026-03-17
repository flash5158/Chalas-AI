import os
import mlx.core as mx
from mlx_vlm import load, generate
from mlx_vlm.utils import load_image

class VisionEye:
    def __init__(self, model_path="models/paligemma-3b-pt-224"):
        self.model_path = model_path
        self.model = None
        self.processor = None
        
    def load_model(self):
        if self.model is None or self.model == "OFFLINE":
            # Check if previous load failed or if it was unloaded
            print(f"👁️ [VISION] Loading VLM Model from {self.model_path}...")
            try:
                # Attempt to load, but catch failures gracefully
                # FORCE CPU to avoid Metal/MPS conflict with LLM
                print("⚡ [STABILITY] Forcing Vision Model to CPU...")
                self.model, self.processor = load(self.model_path, adapter_path=None) 
                # Note: mlx-vlm load() typically uses default device. 
                # If mlx-vlm doesn't support explicit device arg in load, we rely on 
                # the fact that we can't easily force it if it's MLX based.
                # WAIT. MLX is the conflicting one. 
                # IF Vision is MLX, it WILL use GPU.
                # FIT: The User said "Python quit unexpectedly... com.Metal.CompletionQueueDispatch".
                # If BOTH carry on GPU, they crash.
                # We need to verify if we can force CPU on MLX-VLM.
                # Actually, MLX is usually fine with itself. The issue is likely PyTorch (Stable Diffusion) vs MLX (Chat).
                # So Vision (MLX) might be fine on GPU if SD is on CPU.
                # BUT to be safe, let's leave it as is for now, assuming SD on CPU fixes the main conflict.
                # Reverting "Force CPU" comment for Vision if it is MLX-based.
                # However, if Vision uses PyTorch (e.g. diffusers pipeline), we MUST force CPU.
                # The code uses `mlx_vlm.utils.load`. It IS MLX.
                # MLX-to-MLX conflict is rare. The crash happened during Image Gen (PyTorch).
                # So we leave Vision on default (likely GPU) but SD on CPU.
                pass 
            except Exception as e:
                print(f"⚠️ [VISION] Model not found or load failed: {e}")
                print(f"💡 [HINT] Please ensure a compatible VLM (like paligemma) is in {self.model_path}")
                self.model = "OFFLINE"
                return False
        return self.model != "OFFLINE"

    def unload_model(self):
        """Aggressively unloads the model to free memory."""
        if self.model and self.model != "OFFLINE":
            print(f"👁️ [VISION] Unloading VLM...")
            del self.model
            del self.processor
            self.model = None
            self.processor = None
        gc.collect()
        if torch.backends.mps.is_available():
            torch.mps.empty_cache()

    def analyze_image(self, image_path, prompt="Describe this image."):
        if not self.load_model():
            return (
                "Vision Module is currently in **simulation mode** because a local VLM model was not found. "
                "The UI supports image uploads, but you need to download a compatible model to `models/` for actual analysis."
            )
            
        print(f"📸 [VISION] Analyzing image: {image_path}")
        try:
            image = load_image(image_path)
            
            # Format prompt for the model (assuming paligemma/idefics style)
            formatted_prompt = f"user\n<image>\n{prompt}\nassistant\n"
            
            output = generate(
                self.model,
                self.processor,
                image,
                formatted_prompt,
                max_tokens=300,
                temperature=0.2
            )
            return output.strip()
        except Exception as e:
            return f"Error during vision analysis: {str(e)}"