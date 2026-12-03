"""Generate the AI_10_1 reading sample with Yandex SpeechKit."""
import json
import os
import tempfile
import wave
from pathlib import Path

from dotenv import load_dotenv

from generate_yandex_dictation_audio import ROOT, SAMPLE_RATE, synthesize, validate_audio
from generate_yandex_reading_audio import reading_chunks


def main():
    load_dotenv(ROOT / '.env', override=False)
    key = os.getenv('YANDEX_SPEECHKIT_API_KEY', '').strip()
    if not key:
        raise SystemExit('YANDEX_SPEECHKIT_API_KEY is missing')

    directory = ROOT / 'tasks/lesson10/bon_appetit'
    source = json.loads((directory / 'source.json').read_text(encoding='utf-8'))
    sentence_pause = b'\0\0' * round(SAMPLE_RATE * .2)
    paragraph_pause = b'\0\0' * round(SAMPLE_RATE * .5)
    sections = [source['title'], *source['paragraphs']]
    paragraphs = []
    for index, section in enumerate(sections, 1):
        marked = section.replace('с Даней', 'с Д+аней').replace('Даня', 'Д+аня')
        paragraphs.append(sentence_pause.join(
            synthesize(sentence, key, 'marina', 'friendly', .7)
            for sentence in reading_chunks(marked, limit=230)
        ))
        print(f'Audio section {index}/{len(sections)} ready', flush=True)

    with tempfile.TemporaryDirectory(prefix='.speechkit-', dir=directory) as staging:
        sample = Path(staging) / 'reference.wav'
        with wave.open(str(sample), 'wb') as audio:
            audio.setparams((1, 2, SAMPLE_RATE, 0, 'NONE', 'not compressed'))
            audio.writeframes(paragraph_pause.join(paragraphs))
        validate_audio(sample)
        sample.replace(directory / 'reference.wav')


if __name__ == '__main__':
    main()
