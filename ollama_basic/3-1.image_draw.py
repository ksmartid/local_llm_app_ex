from pathlib import Path
import torch
from diffusers import AutoPipelineForText2Image

OUTPUT_DIR = Path("img_output")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

MODEL_ID = "stabilityai/sd-turbo"

prompt = (
    "A clean modern todo app landing page, "
    "soft green background, minimal UI, "
    "readable text saying TODO APP, "
    "flat design, high quality"
)

pipe = AutoPipelineForText2Image.from_pretrained(
    MODEL_ID,
    torch_dtype=torch.float16 if torch.cuda.is_available() else torch.float32,
)

pipe = pipe.to("cuda" if torch.cuda.is_available() else "cpu")

image = pipe(
    prompt=prompt,
    num_inference_steps=4,
    guidance_scale=0.0,
    width=512,
    height=512,
).images[0]

output_path = OUTPUT_DIR / "todo_app3-1.png"
image.save(output_path)

print("이미지 생성 완료:", output_path.resolve())