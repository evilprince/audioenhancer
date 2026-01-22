#!/usr/bin/env python3

import os
import subprocess
import click
import soundfile as sf
import numpy as np
import noisereduce as nr
from pedalboard import Pedalboard, NoiseGate, Compressor, HighpassFilter, LowpassFilter, Gain

@click.command()
@click.argument("input_audio", type=click.Path(exists=True))
@click.option("--output", default="output.wav", help="Final enhanced output file")
def enhance(input_audio, output):

    os.makedirs("tmp", exist_ok=True)
    os.makedirs("demucs_out", exist_ok=True)

    # 1️⃣ Convert input to WAV (fixes torchaudio save bug)
    wav_input = "tmp/input.wav"
    subprocess.run([
        "ffmpeg", "-y",
        "-i", input_audio,
        "-ar", "44100",
        "-ac", "2",
        wav_input
    ], check=True)

    # 2️⃣ Run Demucs on WAV
    click.echo("🎼 Separating vocals using Demucs...")
    subprocess.run([
        "demucs",
        "--two-stems", "vocals",
        "-n", "htdemucs",
        wav_input,
        "-o", "demucs_out"
    ], check=True)

    # 3️⃣ Locate vocals output
    track_name = "input"
    vocals_path = f"demucs_out/htdemucs/{track_name}/vocals.wav"

    if not os.path.exists(vocals_path):
        raise RuntimeError("Demucs did not produce vocals.wav")

    # 4️⃣ Load vocals
    audio, sr = sf.read(vocals_path)

    if audio.ndim > 1:
        audio = np.mean(audio, axis=1)

    # 5️⃣ Noise reduction
    reduced = nr.reduce_noise(y=audio, sr=sr)

    # 6️⃣ Pedalboard enhancement
    board = Pedalboard([
        NoiseGate(threshold_db=-40),
        HighpassFilter(80),
        LowpassFilter(14000),
        Compressor(threshold_db=-18, ratio=3),
        Gain(db=4)
    ])

    enhanced = board(reduced, sr)

    sf.write(output, enhanced, sr)
    click.echo(f"✅ Done! Saved: {output}")

if __name__ == "__main__":
    enhance()

