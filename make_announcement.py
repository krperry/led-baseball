"""Makes assets/welcome.wav, the opening announcement.

    uv run make_announcement.py                   Windows speech
    uv run make_announcement.py --voice take.wav  your own recording
    uv run make_announcement.py --long            the longer script

The voice is mixed with a ballpark crowd, an organ call, a pitch and hit, and
the game's own "ta ta!". All of those are made here from arithmetic.
"""
import argparse
import subprocess
import tempfile
import wave
from pathlib import Path

import numpy as np

import sounds
from sounds import RATE

ROOT = Path(__file__).parent
SHORT = (
    "Welcome to LED Baseball! The 1978 handheld classic is back, for blind "
    "and sighted players. Listen to the pitch, time your swing, and run the "
    "bases.",
    "Play ball!")
LONG = (
    "Welcome to LED Baseball! In 1978, Mattel Electronics brought America's "
    "favorite pastime into the palm of your hand. With a handful of glowing "
    "red lights, a few buttons, and the sounds of electronic baseball, an "
    "entire ballpark came to life. Now, nearly half a century later, the "
    "classic handheld baseball experience returns, recreated for both blind "
    "and sighted players. Listen to the pitch. Time your swing. Run the "
    "bases. And see if you have what it takes to win the game. Welcome to "
    "LED Baseball.",
    "Play ball!")


def windows_speech(text, voice, rate):
    """Speak into a file with the speech that comes with Windows."""
    with tempfile.TemporaryDirectory() as folder:
        words, out = Path(folder) / "words.txt", Path(folder) / "voice.wav"
        words.write_text(text, encoding="utf-8")
        # Paths and the voice name go in as arguments, not as script text.
        script = Path(folder) / "speak.ps1"
        script.write_text(
            "param($Words, $Out, $Voice, $Rate)\n"
            "Add-Type -AssemblyName System.Speech\n"
            "$s = New-Object System.Speech.Synthesis.SpeechSynthesizer\n"
            "$s.SelectVoice($Voice)\n$s.Rate = $Rate\n"
            "$s.SetOutputToWaveFile($Out)\n"
            "$s.Speak([IO.File]::ReadAllText($Words))\n$s.Dispose()\n")
        subprocess.run(
            ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass",
             "-File", str(script), str(words), str(out), voice, str(rate)],
            check=True)
        return read(out)


def read(path):
    """A 16-bit WAV file as a mono wave at our own rate."""
    with wave.open(str(path)) as file:
        if file.getsampwidth() != 2:
            raise SystemExit(f"{path} must be a 16-bit WAV file")
        data = np.frombuffer(file.readframes(file.getnframes()), "<i2")
        data = data.reshape(-1, file.getnchannels()).mean(axis=1) / 32768
        rate = file.getframerate()
    count = int(len(data) * RATE / rate)
    data = np.interp(np.arange(count) * rate / RATE, np.arange(len(data)),
                     data)
    loud = np.flatnonzero(np.abs(data) > 0.01)
    data = data[loud[0]:loud[-1] + 1]
    return data / np.abs(data).max()


def echo(voice):
    """The stadium loudspeakers answer from across the field."""
    out = np.append(voice, np.zeros(int(RATE * 0.6)))
    for delay, level in ((0.13, 0.22), (0.27, 0.11), (0.41, 0.05)):
        start = int(RATE * delay)
        out[start:start + len(voice)] += voice * level
    return out


def crowd(seconds):
    """A far-off murmur that swells at the end."""
    wave_ = sounds.noise(seconds, 1.0, 0.5, 40)
    t = np.linspace(0, 1, len(wave_))
    sway = 1 + 0.3 * np.sin(2 * np.pi * 0.7 * t * seconds)
    return wave_ * sway * (0.35 + 0.65 * np.clip((t - 0.7) / 0.2, 0, 1))


def organ():
    """A short rising call of our own on a ballpark organ."""
    def chord(root, seconds):
        return sum(sounds.soft(root * part, seconds, 0.2, 0.02)
                   for part in (0.5, 1, 1.25, 1.5, 2))
    return sounds.join(*(chord(root, seconds) for root, seconds in (
        (392, 0.16), (440, 0.16), (523, 0.16), (659, 0.5))))


def place(track, sound, seconds, level):
    start = int(RATE * seconds)
    end = min(len(track), start + len(sound))
    track[start:end] += sound[:end - start] * level


def build(speech, call):
    """Organ, voice, "Play ball!", then a pitch, a hit and a run."""
    speech, call = echo(speech), echo(call)
    speech_at = 1.0
    call_at = speech_at + len(speech) / RATE - 0.4
    pitch_at = call_at + len(call) / RATE - 0.3
    pitch = sounds.whole_pitch("slow ball", 1).mean(axis=1)[
        :int(RATE * 0.33)]                       # up to the plate
    hit_at = pitch_at + 0.33
    track = np.zeros(int(RATE * (hit_at + 1.6)))
    place(track, organ(), 0, 0.6)
    place(track, speech, speech_at, 0.75)
    place(track, call, call_at, 0.9)
    place(track, pitch, pitch_at, 0.5)
    place(track, sounds.crack(), hit_at, 0.6)
    place(track, sounds.tune(), hit_at + 0.25, 0.45)
    track += crowd(len(track) / RATE)[:len(track)] * 0.05
    track *= sounds.envelope(len(track), 0.4)
    return track / np.abs(track).max() * 0.85


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--voice", type=Path, help="a recording of the words "
                        "before \"Play ball!\", as a 16-bit WAV file")
    parser.add_argument("--call", type=Path,
                        help="a recording of \"Play ball!\"")
    parser.add_argument("--long", action="store_true",
                        help="use the longer words")
    parser.add_argument("--speaker", default="Microsoft David Desktop",
                        help="the Windows voice to use")
    parser.add_argument("--rate", type=int, default=1,
                        help="how fast Windows speaks, from -10 to 10")
    parser.add_argument("--out", type=Path,
                        default=ROOT / "assets" / "welcome.wav")
    options = parser.parse_args()
    words, call = LONG if options.long else SHORT
    speech = (read(options.voice) if options.voice else
              windows_speech(words, options.speaker, options.rate))
    shout = (read(options.call) if options.call else
             windows_speech(call, options.speaker, options.rate - 1))
    track = build(speech, shout)
    options.out.parent.mkdir(exist_ok=True)
    with wave.open(str(options.out), "wb") as file:
        file.setnchannels(1)
        file.setsampwidth(2)
        file.setframerate(RATE)
        file.writeframes((track * 32767).astype("<i2").tobytes())
    print(f"{options.out}: {len(track) / RATE:.1f} seconds")


if __name__ == "__main__":
    main()
