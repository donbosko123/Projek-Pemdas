import json
import os
import random

FOLDER_SCRIPT = os.path.dirname(os.path.abspath(__file__))
FILE_HIGHSCORE = os.path.join(FOLDER_SCRIPT, "highscore.json")


def muat_leaderboard():
  if os.path.exists(FILE_HIGHSCORE):
    try:
      with open(FILE_HIGHSCORE, "r", encoding="utf-8") as f:
        data = json.load(f)
        return data.get("leaderboard", [])
    except Exception:
      return []
  return []


def simpan_ke_leaderboard(nama, skor_baru):
  lb = muat_leaderboard()
  if skor_baru > 0:
    nama_bersih = nama.strip() if nama.strip() != "" else "PLAYER 1"
    lb.append({"nama": nama_bersih, "skor": skor_baru})
    # Urutkan dari skor tertinggi ke terendah dan ambil 5 teratas
    lb = sorted(lb, key=lambda x: x["skor"], reverse=True)[:5]
    with open(FILE_HIGHSCORE, "w", encoding="utf-8") as f:
      json.dump({"leaderboard": lb}, f, indent=2)
  return lb


def pemain_berikutnya(indeks_pemain, nyawa_pemain):
  indeks_lawan = 1 - indeks_pemain
  if nyawa_pemain[indeks_lawan] > 0:
    return indeks_lawan
  if nyawa_pemain[indeks_pemain] > 0:
    return indeks_pemain
  return None


def buat_soal(ronde):
  angka_awal = random.randint(5, 15)
  urutan_operasi = [str(angka_awal)]
  total = angka_awal

  # Jumlah langkah dibuat lebih ramah (mulai dari 3 langkah, maksimal 6 langkah)
  jumlah_langkah = min(4 + ronde, 6)

  for _ in range(jumlah_langkah):
    # Perkalian (x 2) hanya boleh muncul jika total saat ini <= 80 agar hasil tetap aman di bawah 250
    pilihan_op = ["+", "-"]
    if total <= 80 and total > 0:
      pilihan_op.append("x")

    op = random.choice(pilihan_op)

    if op == "+":
      # Pastikan penambahan tidak membuat total menyentuh 250
      batas_tambah = min(15, 249 - total)
      if batas_tambah >= 2:
        n = random.randint(2, batas_tambah)
        total += n
        urutan_operasi.append(f"+ {n}")
      else:
        n = random.randint(2, 10)
        total -= n
        urutan_operasi.append(f"- {n}")

    elif op == "-":
      # Pastikan pengurangan tidak membuat hasil menjadi minus (negatif)
      if total > 5:
        n = random.randint(1, min(12, total - 1))
        total -= n
        urutan_operasi.append(f"- {n}")
      else:
        n = random.randint(3, 12)
        total += n
        urutan_operasi.append(f"+ {n}")

    elif op == "x":
      total *= 2
      urutan_operasi.append("x 2")

  return urutan_operasi, total