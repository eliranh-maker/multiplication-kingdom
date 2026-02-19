import io
import logging

from openai import AsyncOpenAI

from app.config import settings

logger = logging.getLogger(__name__)


async def transcribe_audio(audio_data: bytes) -> str:
    """Transcribe audio data using OpenAI Whisper API with Hebrew language hint."""
    client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)

    audio_file = io.BytesIO(audio_data)
    audio_file.name = "voice_message.ogg"

    response = await client.audio.transcriptions.create(
        model=settings.WHISPER_MODEL,
        file=audio_file,
        language="he",
    )

    return response.text
