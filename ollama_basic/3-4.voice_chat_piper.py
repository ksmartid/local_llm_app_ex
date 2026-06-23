import asyncio
import edge_tts

EDGE_VOICE = "ko-KR-SunHiNeural"
TEMP_MP3_FILE = VOICE_DIR / "answer3-4.mp3"

async def text_to_speech_with_edge(text: str, mp3_path: Path) -> None:
    if not text.strip():
        raise ValueError("TTS로 변환할 텍스트가 비어 있습니다.")

    mp3_path.parent.mkdir(parents=True, exist_ok=True)

    communicate = edge_tts.Communicate(
        text=text,
        voice=EDGE_VOICE,
        rate="+0%",
        volume="+0%"
    )

    await communicate.save(str(mp3_path))


def convert_mp3_to_wav(mp3_path: Path, wav_path: Path) -> None:
    command = [
        "ffmpeg",
        "-y",
        "-i", str(mp3_path),
        "-ar", "22050",
        "-ac", "1",
        str(wav_path)
    ]

    result = subprocess.run(
        command,
        capture_output=True,
        text=True
    )

    if result.returncode != 0:
        print(result.stderr)
        raise RuntimeError("MP3 → WAV 변환 실패")


def text_to_speech_with_piper(text: str, output_path: Path) -> None:
    """
    기존 Piper 함수명은 유지한다.
    내부 구현만 edge-tts + ffmpeg 방식으로 변경한다.
    """
    print("\nedge-tts TTS 변환 중...")

    asyncio.run(text_to_speech_with_edge(text, TEMP_MP3_FILE))
    convert_mp3_to_wav(TEMP_MP3_FILE, output_path)

    print(f"WAV 파일 저장 완료: {output_path}")