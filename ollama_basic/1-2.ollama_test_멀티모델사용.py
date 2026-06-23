import requests

url = "http://localhost:11434/api/generate"

models = [
    "llama3.2:3b",
    "exaone3.5:7.8b",
]

prompt = """
로컬 LLM 기반 앱 개발을 배우는 이유를 10줄로 설명해줘.
각 줄은 번호를 붙여서 작성해줘.
"""

def ask_ollama(model_name: str, prompt_text: str) -> str:
    payload = {
        "model": model_name,
        "prompt": prompt_text,
        "stream": False,
        "options": {
            "temperature": 0.3,
            "top_p": 0.9,
            "num_predict": 512
        }
    }

    response = requests.post(url, json=payload, timeout=180)
    response.raise_for_status()

    data = response.json()
    return data.get("response", "").strip()


for model in models:
    print("=" * 80)
    print(f"모델명: {model}")
    print("=" * 80)

    try:
        answer = ask_ollama(model, prompt)

        print(answer)

    except requests.exceptions.ConnectionError:
        print("Ollama 서버에 연결할 수 없습니다. Ollama가 실행 중인지 확인하세요.")

    except requests.exceptions.Timeout:
        print("요청 시간이 초과되었습니다. 모델 로딩 또는 PC 성능 문제일 수 있습니다.")

    except requests.exceptions.HTTPError as e:
        print(f"HTTP 오류가 발생했습니다: {e}")

    except Exception as e:
        print(f"알 수 없는 오류가 발생했습니다: {e}")

    print()