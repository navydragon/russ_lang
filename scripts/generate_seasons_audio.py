"""Generate the lesson 9 reading sample with the project's SpeechKit pipeline."""
import os
import sys
from pathlib import Path

from dotenv import load_dotenv

from generate_yandex_reading_audio import reading_chunks
from generate_yandex_dictation_audio import synthesize, save_audio, validate_audio

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from api.seasons import REFERENCE_TEXT


def main():
    load_dotenv(ROOT / '.env', override=False)
    key = os.getenv('YANDEX_SPEECHKIT_API_KEY', '').strip()
    if not key:
        raise SystemExit('YANDEX_SPEECHKIT_API_KEY is missing')
    fragments = []
    chunks = reading_chunks(REFERENCE_TEXT)
    for index, chunk in enumerate(chunks, 1):
        fragments.append(synthesize(chunk, key, 'marina', 'friendly', .7))
        print(f'Phrase {index}/{len(chunks)} ready', flush=True)
    target = ROOT / 'tasks/lesson9/seasons/reference.wav'
    save_audio(target, (b'\0\0' * 6615).join(fragments))
    validate_audio(target)
    print('Reading sample ready')


if __name__ == '__main__':
    main()
