# 1-3.ollama_test_multi_model_rag.py

import requests

URL = "http://localhost:11434/api/generate"

SOURCE_MODELS = [
    "llama3.2:3b",
    "exaone3.5:7.8b",
]

FINAL_MODEL = "gemma4:e4b"

QUESTION = "로컬 LLM 기반 앱 개발을 배우는 이유를 10줄로 설명해줘."


def ask_model(model_name: str, prompt: str, timeout: int = 240) -> str:
    payload = {
        "model": model_name,
        "prompt": prompt,
        "stream": False,
        "options": {
            "temperature": 0.2,
            "top_p": 0.9,
            "num_predict": 1024,
        },
    }

    response = requests.post(URL, json=payload, timeout=timeout)
    response.raise_for_status()

    return response.json().get("response", "").strip()


def build_source_prompt(question: str) -> str:
    return f"""
다음 질문에 대해 답변하라.

작성 조건:
- 정확히 10개 항목으로 작성한다.
- 각 항목은 번호를 붙인다.
- 각 항목은 한 문장으로 작성한다.
- 중복 표현을 피한다.
- 실무 관점에서 구체적으로 작성한다.

질문:
{question}

답변:
"""


def build_extract_prompt(question: str, model_answers: dict[str, str]) -> str:
    return f"""
당신은 RAG 문서 정리 전문가이다.

아래 두 모델의 답변에서 핵심 주장만 추출하라.

작업 규칙:
1. 중복되거나 유사한 내용은 하나의 주장으로 합친다.
2. 너무 추상적인 표현은 구체적인 표현으로 바꾼다.
3. 로컬 LLM 기반 앱 개발 학습 이유와 직접 관련 없는 내용은 제거한다.
4. 최종 답변에 사용할 수 있는 핵심 주장 후보를 12개 이내로 정리한다.
5. 각 항목은 짧은 문장으로 작성한다.

사용자 질문:
{question}

[모델 1: llama3.2:3b 답변]
{model_answers["llama3.2:3b"]}

[모델 2: exaone3.5:7.8b 답변]
{model_answers["exaone3.5:7.8b"]}

핵심 주장 후보:
"""


def build_final_prompt(question: str, extracted_points: str) -> str:
    return f"""
당신은 AI 교육 콘텐츠를 정리하는 전문가이다.

아래 핵심 주장 후보를 바탕으로 최종 통합 답변을 작성하라.

최종 답변 기준:
1. 정확히 10개 항목으로 작성한다.
2. 각 항목은 번호를 붙인다.
3. 각 항목은 한 줄로 작성한다.
4. 중복되거나 유사한 내용은 하나로 합친다.
5. 쉬운 개념 설명과 실무적 필요성을 함께 반영한다.
6. 추상적인 문장보다 실제 앱 개발 학습 이유가 드러나게 작성한다.
7. 모델명, RAG, 참고 답변 같은 내부 처리 표현은 쓰지 않는다.
8. 한국어로 자연스럽고 명확하게 작성한다.

사용자 질문:
{question}

핵심 주장 후보:
{extracted_points}

최종 통합 답변:
"""


def build_review_prompt(question: str, final_answer: str) -> str:
    return f"""
아래 최종 답변을 검토하고 더 좋은 답변으로 다시 작성하라.

검토 기준:
1. 정확히 10개 항목인가?
2. 중복되거나 유사한 내용이 반복되지 않는가?
3. 각 항목이 한 줄로 간결한가?
4. 로컬 LLM 기반 앱 개발을 배우는 이유가 분명한가?
5. 실무성과 학습 가치가 균형 있게 반영되었는가?
6. 불필요한 장식, 이모지, 메타 표현이 없는가?

조건:
- 문제가 있으면 수정해서 다시 작성한다.
- 문제가 없어도 표현을 더 자연스럽게 다듬는다.
- 최종 출력에는 1번부터 10번까지의 답변만 작성한다.

사용자 질문:
{question}

검토 대상 답변:
{final_answer}

개선된 최종 답변:
"""


def main() -> None:
    try:
        model_answers = {}

        # 1단계: 두 모델 답변 생성
        for model in SOURCE_MODELS:
            print("=" * 80)
            print(f"{model} 답변 생성 중...")
            print("=" * 80)

            source_prompt = build_source_prompt(QUESTION)
            answer = ask_model(model, source_prompt)

            model_answers[model] = answer

            print(answer)
            print()

        # 2단계: 두 답변에서 핵심 주장 추출
        print("=" * 80)
        print(f"{FINAL_MODEL} 핵심 주장 추출 중...")
        print("=" * 80)

        extract_prompt = build_extract_prompt(QUESTION, model_answers)
        extracted_points = ask_model(FINAL_MODEL, extract_prompt)

        print(extracted_points)
        print()

        # 3단계: 최종 통합 답변 생성
        print("=" * 80)
        print(f"{FINAL_MODEL} 최종 통합 답변 생성 중...")
        print("=" * 80)

        final_prompt = build_final_prompt(QUESTION, extracted_points)
        final_answer = ask_model(FINAL_MODEL, final_prompt)

        print(final_answer)
        print()

        # 4단계: 최종 답변 자체 검토 및 재작성
        print("=" * 80)
        print(f"{FINAL_MODEL} 최종 답변 검토 및 개선 중...")
        print("=" * 80)

        review_prompt = build_review_prompt(QUESTION, final_answer)
        reviewed_answer = ask_model(FINAL_MODEL, review_prompt)

        print()
        print("최종 통합 답변")
        print("-" * 80)
        print(reviewed_answer)

    except requests.exceptions.ConnectionError:
        print("Ollama 서버에 연결할 수 없습니다. Ollama가 실행 중인지 확인하세요.")

    except requests.exceptions.Timeout:
        print("응답 시간이 초과되었습니다. 모델 로딩 또는 PC 성능 문제일 수 있습니다.")

    except requests.exceptions.HTTPError as e:
        print(f"HTTP 오류가 발생했습니다: {e}")

    except Exception as e:
        print(f"오류 발생: {type(e).__name__}: {e}")


if __name__ == "__main__":
    main()
