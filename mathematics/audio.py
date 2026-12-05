
import ast
import math
import os
import time
from array import array
from pathlib import Path

import pygame


SAMPLE_RATE = 44100
MIN_MIDI_NOTE = 60
MAX_MIDI_NOTE = 96

# FluidSynth installation
FLUIDSYNTH_DLL_DIR = Path(
    r"C:\Users\farru\Downloads\fluidsynth-v2.6.3-win10-x64-cpp11"
    r"\fluidsynth-v2.6.3-win10-x64-cpp11\bin"
)
_fluidsynth_dll_handle = None

# -----------------------------
# NEXUS SoundFont directory
# -----------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

SOUNDFONT_DIR = BASE_DIR / "soundfonts"

DUDUK_SOUNDFONT = (
    SOUNDFONT_DIR / "duduk" / "Clar-Duduk.sf2"
)

TRIBAL_FLUTE_SOUNDFONT = (
    SOUNDFONT_DIR / "tribal_flute" / "Mell Flutes.sf2"
)


# -----------------------------
# Safe mathematical evaluation
# -----------------------------

FUNCTIONS = {
    "sin": math.sin,
    "cos": math.cos,
    "tan": math.tan,
    "sqrt": math.sqrt,
    "log": math.log,
    "log10": math.log10,
    "exp": math.exp,
    "abs": abs,
    "asin": math.asin,
    "acos": math.acos,
    "atan": math.atan,
}

BINARY_OPERATORS = {
    ast.Add: lambda a, b: a + b,
    ast.Sub: lambda a, b: a - b,
    ast.Mult: lambda a, b: a * b,
    ast.Div: lambda a, b: a / b,
    ast.Pow: lambda a, b: a ** b,
    ast.Mod: lambda a, b: a % b,
}

UNARY_OPERATORS = {
    ast.UAdd: lambda a: a,
    ast.USub: lambda a: -a,
}


def evaluate_expression(expression, x):
    expression = expression.replace("^", "**")
    tree = ast.parse(expression, mode="eval")

    def evaluate(node):
        if isinstance(node, ast.Expression):
            return evaluate(node.body)

        if isinstance(node, ast.Constant):
            if isinstance(node.value, (int, float)):
                return float(node.value)
            raise ValueError("Invalid constant")

        if isinstance(node, ast.Name):
            if node.id == "x":
                return x
            if node.id == "pi":
                return math.pi
            if node.id == "e":
                return math.e
            raise ValueError(f"Unknown variable: {node.id}")

        if isinstance(node, ast.BinOp):
            operation = BINARY_OPERATORS.get(type(node.op))
            if operation is None:
                raise ValueError("Unsupported mathematical operator")

            return operation(
                evaluate(node.left),
                evaluate(node.right)
            )

        if isinstance(node, ast.UnaryOp):
            operation = UNARY_OPERATORS.get(type(node.op))
            if operation is None:
                raise ValueError("Unsupported unary operator")

            return operation(evaluate(node.operand))

        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            function = FUNCTIONS.get(node.func.id)
            if function is None:
                raise ValueError(
                    f"Unsupported function: {node.func.id}"
                )

            return function(*[evaluate(arg) for arg in node.args])

        raise ValueError("Unsupported mathematical expression")

    return float(evaluate(tree))


# -----------------------------
# Graph to MIDI conversion
# -----------------------------

def midi_to_frequency(note):
    return 440.0 * (2 ** ((note - 69) / 12))


# -----------------------------
# Pygame audio setup
# -----------------------------

def initialize_audio():
    current = pygame.mixer.get_init()

    if current and current[2] != 2:
        pygame.mixer.quit()
        current = None

    if not current:
        pygame.mixer.init(
            frequency=SAMPLE_RATE,
            size=-16,
            channels=2,
            buffer=512
        )


# -----------------------------
# Basic synthesizer
# -----------------------------

def generate_tone(frequency, duration, volume=0.25):
    sample_count = int(SAMPLE_RATE * duration)
    samples = array("h")

    fade_length = max(1, int(SAMPLE_RATE * 0.01))

    for i in range(sample_count):
        t = i / SAMPLE_RATE

        envelope = 1.0

        if i < fade_length:
            envelope = i / fade_length

        if i >= sample_count - fade_length:
            envelope = min(
                envelope,
                (sample_count - i) / fade_length
            )

        fundamental = math.sin(2 * math.pi * frequency * t)
        harmonic = 0.15 * math.sin(
            2 * math.pi * frequency * 2 * t
        )

        sample = int(
            (fundamental + harmonic)
            * volume
            * envelope
            * 32767
        )

        sample = max(-32767, min(32767, sample))

        # Stereo output
        samples.append(sample)
        samples.append(sample)

    return pygame.mixer.Sound(buffer=samples.tobytes())


# -----------------------------
# Real FluidSynth Duduk
# -----------------------------

def load_fluidsynth():
    global _fluidsynth_dll_handle

    if not FLUIDSYNTH_DLL_DIR.exists():
        raise FileNotFoundError(
            f"FluidSynth DLL folder not found: {FLUIDSYNTH_DLL_DIR}"
        )

    # Add the DLL folder to Windows PATH.
    dll_path = str(FLUIDSYNTH_DLL_DIR)

    if dll_path not in os.environ["PATH"].split(os.pathsep):
        os.environ["PATH"] = (
            dll_path + os.pathsep + os.environ["PATH"]
        )

    # Keep the DLL directory handle alive.
    if _fluidsynth_dll_handle is None:
        _fluidsynth_dll_handle = os.add_dll_directory(dll_path)

    import fluidsynth

    return fluidsynth

def create_soundfont_synth(soundfont_path, instrument_name):
    fluidsynth = load_fluidsynth()

    if not soundfont_path.exists():
        raise FileNotFoundError(
            f"{instrument_name} SoundFont not found: {soundfont_path}"
        )

    synth = fluidsynth.Synth(
        gain=0.8,
        samplerate=SAMPLE_RATE
    )

    try:
        sfid = synth.sfload(str(soundfont_path))

        if sfid < 0:
            raise RuntimeError(
                f"Could not load {instrument_name} SoundFont"
            )

        result = synth.program_select(0, sfid, 0, 0)

        if result != 0:
            raise RuntimeError(
                f"Could not select {instrument_name} preset"
            )

        print(f"[NEXUS] {instrument_name} SoundFont loaded!")

        return synth, fluidsynth

    except Exception:
        synth.delete()
        raise


def create_duduk_synth():
    return create_soundfont_synth(
        DUDUK_SOUNDFONT,
        "Real Duduk"
    )


def create_tribal_flute_synth():
    return create_soundfont_synth(
        TRIBAL_FLUTE_SOUNDFONT,
        "Tribal Flute"
    )

def generate_fluidsynth_tone(
    synth,
    fluidsynth,
    note,
    duration,
    velocity=110
):
    sample_count = max(1, int(SAMPLE_RATE * duration))
    release_count = int(SAMPLE_RATE * 0.10)

    synth.noteon(0, note, velocity)

    try:
        samples = synth.get_samples(sample_count)
    finally:
        synth.noteoff(0, note)

    # Capture the SoundFont's release tail.
    tail = synth.get_samples(release_count)

    audio_data = (
        fluidsynth.raw_audio_string(samples)
        + fluidsynth.raw_audio_string(tail)
    )

    return pygame.mixer.Sound(buffer=audio_data)


# -----------------------------
# Main NEXUS audio function
# -----------------------------


def play_graph(
    expression,
    tempo=120,
    note_count=24,
    x_min=-2 * math.pi,
    x_max=2 * math.pi,
    instrument="synth"
):
    if tempo <= 0:
        raise ValueError("Tempo must be greater than zero")

    if note_count < 2:
        raise ValueError("note_count must be at least 2")

    if x_min >= x_max:
        raise ValueError("x_min must be smaller than x_max")

    instrument = instrument.lower().strip()

    if instrument not in ("synth", "duduk", "tribal_flute"):
        raise ValueError(f"Unknown instrument: {instrument}")

    print()
    print("================================")
    print("       NEXUS GRAPH PLAYER")
    print("================================")
    print(f"Expression: y = {expression}")
    print(f"Tempo:      {tempo} BPM")
    print(f"Notes:      {note_count}")
    print(f"Instrument: {instrument}")
    print()

    values = []

    for i in range(note_count):
        progress = i / (note_count - 1)
        x = x_min + progress * (x_max - x_min)

        try:
            y = evaluate_expression(expression, x)

            if not math.isfinite(y):
                y = None

        except (ValueError, ArithmeticError, OverflowError):
            y = None

        values.append(y)

    valid_values = [v for v in values if v is not None]

    if not valid_values:
        raise ValueError("The graph has no playable points")

    minimum = min(valid_values)
    maximum = max(valid_values)

    notes = []

    for y in values:
        if y is None:
            notes.append(None)
            continue

        if abs(maximum - minimum) < 0.000001:
            note = (MIN_MIDI_NOTE + MAX_MIDI_NOTE) // 2
        else:
            normalized = (y - minimum) / (maximum - minimum)

            note = round(
                MIN_MIDI_NOTE
                + normalized * (MAX_MIDI_NOTE - MIN_MIDI_NOTE)
            )

        notes.append(note)

    initialize_audio()

    note_duration = 60.0 / tempo
    clock = pygame.time.Clock()

    synth = None
    fluidsynth = None

    try:
        # Select the requested real SoundFont.
        if instrument == "duduk":
            synth, fluidsynth = create_duduk_synth()

        elif instrument == "tribal_flute":
            synth, fluidsynth = create_tribal_flute_synth()

        # Real SoundFont playback.
        if instrument in ("duduk", "tribal_flute"):

            print("[NEXUS] Rendering continuous melody...")

            audio_chunks = []

            release_count = int(SAMPLE_RATE * 0.25)
            sustain_count = int(SAMPLE_RATE * note_duration)

            for index, note in enumerate(notes):

                if note is None:
                    silence_frames = int(
                        SAMPLE_RATE * note_duration
                    )
                    audio_chunks.append(bytes(silence_frames * 4))
                    continue

                frequency = midi_to_frequency(note)

                print(
                    f"Note {index + 1:02}/{note_count} "
                    f"| MIDI {note:02} "
                    f"| {frequency:.1f} Hz"
                )

                synth.noteon(0, note, 110)

                samples = synth.get_samples(sustain_count)

                synth.noteoff(0, note)

                release = synth.get_samples(release_count)

                audio_chunks.append(
                    fluidsynth.raw_audio_string(samples)
                )

                audio_chunks.append(
                    fluidsynth.raw_audio_string(release)
                )

            melody = pygame.mixer.Sound(
                buffer=b"".join(audio_chunks)
            )

            channel = melody.play()

            while channel is not None and channel.get_busy():
                clock.tick(120)

        # Built-in synthesizer playback.
        else:

            print("[NEXUS] Playing graph...")

            for index, note in enumerate(notes):

                if note is None:
                    time.sleep(note_duration)
                    continue

                frequency = midi_to_frequency(note)

                tone = generate_tone(
                    frequency,
                    note_duration
                )

                print(
                    f"Note {index + 1:02}/{note_count} "
                    f"| MIDI {note:02} "
                    f"| {frequency:.1f} Hz"
                )

                channel = tone.play()

                while channel is not None and channel.get_busy():
                    clock.tick(120)

    finally:
        if synth is not None:
            synth.delete()

    print()
    print("[NEXUS] Audio playback complete!")
    print("================================")
    print()

