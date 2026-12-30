"""Generate self-hosted US English audio for all lessons. Requires Piper TTS and FFmpeg.
Usage: python source/render_audio.py /path/to/en_US-ljspeech-medium.onnx
"""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
from collections import defaultdict

from gen import LESSONS
from piper_tts import PiperVoice, SynthesisConfig

# Words the voice reads wrong as written (SIM -> "S-I-M"); page text stays the same.
# To re-record a lesson after adding a word here, delete its MP3 first.
SAY = {'SIM card': 'sim card'}

def spoken(text):
    for word, say in SAY.items():
        text = text.replace(word, say)
    return text

def render(model):
    root = Path(__file__).resolve().parents[1]
    audio = root / 'audio'
    audio.mkdir(exist_ok=True)
    voice = PiperVoice.load(str(model))
    sr = voice.config.sample_rate
    cfg = SynthesisConfig(length_scale=1.04, noise_scale=0.55, volume=.84)
    by_lesson = defaultdict(list)
    for lang, lessons in LESSONS.items():
        for d in lessons:
            by_lesson[d['n']].append((lang, d))
    index = {}
    manifest_path = root / 'source' / 'audio_index.json'
    old = json.loads(manifest_path.read_text()) if manifest_path.exists() else {}
    for n, versions in sorted(by_lesson.items()):
        phrases = list(dict.fromkeys(t for _, d in versions for t in
            [s[2] for s in d['snd']] + [p[0] for _, pp in d['phr'] for p in pp]))
        sequences = {lang: tuple(d[2] for d in lesson['dlg']) for lang, lesson in versions}
        digest = hashlib.sha256(json.dumps([phrases, sequences, 'ljspeech-medium-sprite-v1'],
                                           ensure_ascii=False).encode()).hexdigest()[:12]
        name = f'lesson-{n:02d}-{digest}.mp3'
        prev = old.get(str(n))
        if prev and prev['file'] == name and (audio / name).is_file():
            index[str(n)] = prev
            continue
        pcm = bytearray()
        spans = {}
        cache = {}
        offset = lambda: round(len(pcm) / 2 / sr, 3)
        def pause(seconds):
            pcm.extend(b'\x00' * (2 * round(sr * seconds)))
        def clip(text):
            start = offset()
            pause(.11)
            if text not in cache:
                cache[text] = b''.join(c.audio_int16_bytes for c in voice.synthesize(spoken(text), syn_config=cfg))
                if len(cache[text]) < sr // 3:
                    raise ValueError(f'No valid speech for {text!r}')
            pcm.extend(cache[text])
            pause(.25)
            finish = offset()
            pause(.22)
            spans.setdefault(text, [start, finish])
        for phrase in phrases:
            clip(phrase)
        dialogs, seen = {}, {}
        for lang, sequence in sequences.items():
            if sequence not in seen:
                start = offset()
                for phrase in sequence:
                    clip(phrase)
                seen[sequence] = [start, offset()]
            dialogs[lang] = seen[sequence]
        dest = audio / name
        subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','s16le','-ar',str(sr),'-ac','1',
                        '-i','pipe:0','-c:a','libmp3lame','-b:a','32k', str(dest)], input=pcm, check=True)
        index[str(n)] = {'file':name,'clips':spans,'dialog':dialogs}
        print(f'{n}: {len(spans)} English clips; {len(seen)} complete dialogues; {dest.stat().st_size} bytes', flush=True)
    manifest_path.write_text(json.dumps(index, ensure_ascii=False, indent=1) + '\n')
    used = {v['file'] for v in index.values()}
    for f in audio.glob('lesson-*.mp3'):
        if f.name not in used:
            f.unlink()  # an older recording of a lesson that has changed
            print('removed', f.name)

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('model', type=Path)
    render(parser.parse_args().model)
