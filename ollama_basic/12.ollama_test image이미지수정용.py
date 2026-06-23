import requests
import base64

url = "http://localhost:11434/v1/images/edits"

input_image = "/home/aiuser/local_llm_app_ex/ollama_basic/imgs/img01.jpg"

with open(input_image, "rb") as f:
    image_base64 = base64.b64encode(f.read()).decode("utf-8")

payload = {
    "model": "x/flux2-klein",
    "image": image_base64,
    "prompt": "Change the image background to a blue ocean background. Keep the main subject unchanged.",
    "size": "1024x1024",
    "n": 1
}

try:
    response = requests.post(url, json=payload, timeout=300)
    response.raise_for_status()

    data = response.json()
    result_base64 = data["data"][0]["b64_json"]

    with open("img02.jpg", "wb") as f:
        f.write(base64.b64decode(result_base64))

    print("이미지 수정 완료: img02.jpg")

except requests.exceptions.HTTPError as e:
    print("HTTP 오류:", e)
    print(response.text)
except Exception as e:
    print("오류:", e)