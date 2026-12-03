"""Generate the lesson 9 situation recordings with Yandex SpeechKit."""
import argparse
import os
from pathlib import Path
from tempfile import TemporaryDirectory

from dotenv import load_dotenv

from api.lesson9_listening import AGE_AND_FAMILY_SITUATIONS, GIFT_STORY, SITUATIONS
from api.lesson9_listening import ABOUT_ME_QUESTIONS, SCHOOL_JOKE, SCHOOL_QUESTIONS
from .generate_yandex_dictation_audio import ROOT, SAMPLE_RATE, save_audio, synthesize, validate_audio
from .generate_yandex_reading_audio import reading_chunks


def main():
    tasks = {
        'AI_9_13': ('listening_situations', SITUATIONS),
        'AI_9_14': ('listening_age_family', AGE_AND_FAMILY_SITUATIONS),
        'AI_9_16': ('listening_school_joke', tuple((SCHOOL_JOKE, *question) for question in SCHOOL_QUESTIONS)),
        'AI_9_17': ('about_me_dialogue', tuple(('', *question) for question in ABOUT_ME_QUESTIONS)),
    }
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('task', choices=(*tasks, 'AI_9_15'), nargs='?', default='AI_9_13')
    task = parser.parse_args().task
    if task == 'AI_9_15':
        directory = ROOT / 'tasks/lesson9/listening_gift'
        recordings = [('reference.wav', GIFT_STORY)]
    else:
        folder, situations = tasks[task]
        directory = ROOT / 'tasks/lesson9' / folder / 'audio'
        recordings = [
            (f'{index:02d}.wav', f'{situation} {question}'.strip())
            for index, (situation, question, _, _) in enumerate(situations, 1)
        ]
    load_dotenv(ROOT / '.env', override=False)
    key = os.getenv('YANDEX_SPEECHKIT_API_KEY', '').strip()
    if not key:
        raise SystemExit('YANDEX_SPEECHKIT_API_KEY is missing')
    voice = os.getenv('YANDEX_SPEECHKIT_VOICE', 'marina')
    role = os.getenv('YANDEX_SPEECHKIT_ROLE', 'friendly')
    speed = float(os.getenv('YANDEX_SPEECHKIT_SPEED', '.7'))
    directory.mkdir(parents=True, exist_ok=True)

    with TemporaryDirectory(dir=directory, prefix='.speechkit-') as staging:
        staged = Path(staging)
        pause = b'\0\0' * round(SAMPLE_RATE * .35)
        for filename, text in recordings:
            chunks = [text] if len(text) <= 180 else reading_chunks(text)
            pcm = pause.join(synthesize(chunk, key, voice, role, speed) for chunk in chunks)
            recording = staged / filename
            save_audio(recording, pcm)
            validate_audio(recording)
            print(f'{filename} ready', flush=True)
        for recording in sorted(staged.glob('*.wav')):
            recording.replace(directory / recording.name)


if __name__ == '__main__':
    main()
