import math
import struct
import wave

FREQUENTIE = 1500      # toonhoogte in Hz
DUUR = 0.5             # seconden
SAMPLERATE = 44100
VOLUME = 32000         # max is 32767

with wave.open("geluiden/alarm.wav", "w") as bestand:
    bestand.setnchannels(1)
    bestand.setsampwidth(2)
    bestand.setframerate(SAMPLERATE)
    for i in range(int(SAMPLERATE * DUUR)):
        waarde = int(VOLUME * math.sin(2 * math.pi * FREQUENTIE * i / SAMPLERATE))
        bestand.writeframes(struct.pack("<h", waarde))

print("alarm.wav gemaakt")