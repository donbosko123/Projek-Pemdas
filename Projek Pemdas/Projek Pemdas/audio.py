# audio.py - Generator & Koleksi Efek Suara Synthesizer
import array
import math
import pygame

# Inisialisasi mixer audio agar suara langsung berbunyi tanpa jeda
pygame.mixer.pre_init(44100, -16, 1, 512)
pygame.mixer.init()


def buat_suara(frekuensi, durasi_ms, volume=0.25, tipe="sine"):
  sample_rate = 44100
  n_samples = int(sample_rate * durasi_ms / 1000)
  buf = array.array("h", [0] * n_samples)
  amplitudo = int(32767 * volume)

  for i in range(n_samples):
    t = i / sample_rate
    envelope = max(0.0, 1.0 - (i / n_samples))
    if tipe == "square":
      val = 1.0 if math.sin(2 * math.pi * frekuensi * t) >= 0 else -1.0
    else:
      val = math.sin(2 * math.pi * frekuensi * t)
    buf[i] = int(amplitudo * val * envelope)

  return pygame.mixer.Sound(buffer=buf)


# Koleksi Efek Suara Permainan
sfx_klik = buat_suara(659.25, 100, 0.20, "square")
sfx_countdown = buat_suara(523.25, 140, 0.25, "sine")
sfx_go = buat_suara(783.99, 250, 0.30, "square")
sfx_flash = buat_suara(659.25, 110, 0.20, "square")
sfx_benar_1 = buat_suara(587.33, 120, 0.25, "sine")
sfx_benar_2 = buat_suara(880.00, 300, 0.30, "sine")
sfx_salah = buat_suara(196.00, 350, 0.30, "square")