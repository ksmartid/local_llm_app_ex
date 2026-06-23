import requests
import base64

url = "http://localhost:11434/v1/images/generations"

payload = {
    "model": "x/flux2-klein",
    "prompt": "A beautiful blue ocean background, realistic, high quality",
    "size": "1024x1024",
    "n": 1
}

try:
    response = requests.post(url, json=payload, timeout=300)
    response.raise_for_status()

    data = response.json()
    image_base64 = data["data"][0]["b64_json"]

    with open("img02.jpg", "wb") as f:
        f.write(base64.b64decode(image_base64))

    print("이미지 생성 완료: img02.jpg")

except requests.exceptions.ConnectionError:
    print("Ollama 서버에 연결할 수 없습니다.")
except requests.exceptions.Timeout:
    print("요청 시간이 초과되었습니다.")
except requests.exceptions.HTTPError as e:
    print("HTTP 오류:", e)
    print(response.text)
except Exception as e:
    print("알 수 없는 오류:", e)