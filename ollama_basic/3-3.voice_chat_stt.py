import asyncio
import os
import shutil
import subprocess
from pathlib import Path

import ollama
import edge_tts


OLLAMA_MODEL = "exaone3.5:7.8b"
TTS_VOICE = "ko-KR-SunHiNeural"

VOICE_DIR = Path("./voice")
OUTPUT_MP3_FILE = VOICE_DIR / "answer3.mp3"


messages = [
    {
        "role": "system",
        "content": (
            "너는 한국어로 간결하고 명확하게 답변하는 로컬 AI 비서다. "
            "답변은 음성으로 들었을 때 이해하기 쉽도록 짧고 자연스럽게 작성하라."
        ),
    }
]


def ask_ollama(user_text: str) -> str:
    messages.append({"role": "user", "content": user_text})

    response = ollama.chat(
        model=OLLAMA_MODEL,
        messages=messages,
        options={
            "temperature": 0.3,
            "top_p": 0.9,
            "num_predict": 512,
        },
    )

    try:
        answer = response.message.content
    except AttributeError:
        answer = response["message"]["content"]

    answer = answer.strip()
    messages.append({"role": "assistant", "content": answer})

    return answer


async def text_to_speech(text: str, output_path: Path) -> None:
    if not text.strip():
        raise ValueError("TTS로 변환할 텍스트가 비어 있습니다.")

    output_path.parent.mkdir(parents=True, exist_ok=True)

    communicate = edge_tts.Communicate(
        text=text,
        voice=TTS_VOICE,
        rate="+0%",
        volume="+0%",
    )

    await communicate.save(str(output_path))


def play_audio(audio_path: Path) -> None:
    if shutil.which("mpg123"):
        subprocess.run(["mpg123", "-q", str(audio_path)], check=False)
    else:
        print(f"mpg123이 없어 자동 재생은 생략합니다: {audio_path}")


def main() -> None:
    print("텍스트 입력 → Ollama 답변 → answer3.mp3 생성")
    print("종료하려면 q 입력")

    while True:
        user_text = input("\n질문 입력: ").strip()

        if user_text.lower() == "q":
            print("종료합니다.")
            break

        if not user_text:
            print("질문을 입력하세요.")
            continue

        try:
            print("\nOllama 답변 생성 중...")
            answer = ask_ollama(user_text)

            print("\nAI 답변:")
            print(answer)

            print("\nTTS 변환 중...")
            asyncio.run(text_to_speech(answer, OUTPUT_MP3_FILE))

            print(f"\nMP3 생성 완료: {OUTPUT_MP3_FILE.resolve()}")

            play_audio(OUTPUT_MP3_FILE)

        except Exception as e:
            print("\n오류 발생")
            print(f"{type(e).__name__}: {e}")


if __name__ == "__main__":
    main()