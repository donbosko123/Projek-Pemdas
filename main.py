import random
import audio       # Modul 3: Efek suara synthesizer
import config      # Modul 1: Pengaturan layar, warna, waktu, & nyawa
import game_logic  # Modul 2: Generator soal & database highscore.json
import pygame

# 1. Inisialisasi Pygame
pygame.init()

# 2. Konfigurasi Layar Utama
screen = pygame.display.set_mode((config.WIDTH, config.HEIGHT), pygame.RESIZABLE | pygame.SCALED)
pygame.display.set_caption("Math Disco")

font_raksasa = pygame.font.SysFont("Arial", 92, bold=True)
font_judul_menu = pygame.font.SysFont("Arial", 76, bold=True)
font_besar = pygame.font.SysFont("Arial", 48, bold=True)
font_sedang = pygame.font.SysFont("Arial", 28, bold=True)
font_kecil = pygame.font.SysFont("Arial", 20)

clock = pygame.time.Clock()

# 3. Variabel Navigasi & Data Permainan
state = "MENU"
nama_pemain = ["", ""]
indeks_nama_aktif = 0
jumlah_pemain = 1
leaderboard = game_logic.muat_leaderboard()

ronde = [1, 1]
skor = [0, 0]
nyawa = [config.NYAWA_AWAL, config.NYAWA_AWAL]
pemain_aktif = 0

urutan_soal = []
jawaban_benar = 0
indeks_soal = 0
input_jawaban = ""

waktu_mulai_fase = 0
waktu_terakhir_flash = 0
warna_disko_aktif = config.PALET_DISKO[0]
pesan_hasil = ""
warna_hasil = (255, 255, 255)
rekor_baru = False

# Efek partikel latar
partikel = [
    [
        random.randint(0, config.WIDTH),
        random.randint(0, config.HEIGHT),
        random.randint(3, 6),
        random.choice(config.WARNA_PARTIKEL),
    ]
    for _ in range(28)
]

# 4. Definisi Tombol & Kotak Input (Posisi tombol menu disesuaikan)
btn_satu_pemain = pygame.Rect(
    config.WIDTH // 2 - 255, 310, 235, 62
)
btn_dua_pemain = pygame.Rect(
    config.WIDTH // 2 + 20, 310, 235, 62
)
btn_lb = pygame.Rect(
    config.WIDTH // 2 - 155, 398, 310, 50
)
box_nama = pygame.Rect(
    config.WIDTH // 2 - 180, config.HEIGHT // 2 - 85, 360, 52
)
box_nama_kedua = pygame.Rect(
    config.WIDTH // 2 - 180, config.HEIGHT // 2 - 22, 360, 52
)
btn_lanjut = pygame.Rect(
    config.WIDTH // 2 - 125, config.HEIGHT // 2 + 65, 250, 60
)
btn_kembali = pygame.Rect(20, config.HEIGHT - 55, 125, 38)
btn_main_lagi = pygame.Rect(
    config.WIDTH // 2 - 140, config.HEIGHT // 2 + 115, 280, 58
)


def pilih_mode(jumlah):
  global state, jumlah_pemain, nama_pemain, indeks_nama_aktif
  jumlah_pemain = jumlah
  nama_pemain = ["", ""]
  indeks_nama_aktif = 0
  state = "INPUT_NAMA"


def mulai_sesi_baru():
  global state, nama_pemain, ronde, skor, nyawa, pemain_aktif, rekor_baru
  nama_pemain = [
      nama.strip() if nama.strip() else f"PLAYER {idx + 1}"
      for idx, nama in enumerate(nama_pemain[:jumlah_pemain])
  ]
  nama_pemain.extend([""] * (2 - len(nama_pemain)))
  ronde = [1, 1]
  skor = [0, 0]
  nyawa = [
      config.NYAWA_AWAL if idx < jumlah_pemain else 0
      for idx in range(2)
  ]
  pemain_aktif = 0
  rekor_baru = False
  mulai_ronde()


def mulai_ronde():
  global state, urutan_soal, jawaban_benar, indeks_soal, input_jawaban
  global waktu_mulai_fase, waktu_terakhir_flash, warna_disko_aktif
  urutan_soal, jawaban_benar = game_logic.buat_soal(ronde[pemain_aktif])
  indeks_soal = 0
  input_jawaban = ""
  waktu_mulai_fase = pygame.time.get_ticks()
  waktu_terakhir_flash = waktu_mulai_fase
  warna_disko_aktif = random.choice(config.PALET_DISKO)
  audio.sfx_countdown.play()
  state = "COUNTDOWN"


def evaluasi_jawaban(waktu_sekarang):
  global state, pesan_hasil, warna_hasil, waktu_mulai_fase
  global leaderboard, rekor_baru

  pemain = pemain_aktif
  try:
    tebakan = int(input_jawaban)
  except ValueError:
    tebakan = None

  if tebakan == jawaban_benar:
    poin = 100 * ronde[pemain]
    skor[pemain] += poin
    pesan_hasil = f"BENAR! +{poin} POIN"
    warna_hasil = (46, 204, 113)
    audio.sfx_benar_1.play()
    audio.sfx_benar_2.play()
  else:
    nyawa[pemain] -= 1
    if tebakan is None:
      pesan_hasil = f"WAKTU HABIS! JAWABAN: {jawaban_benar}"
    else:
      pesan_hasil = f"SALAH! JAWABANNYA: {jawaban_benar}"
    warna_hasil = (231, 76, 60)
    audio.sfx_salah.play()

  waktu_mulai_fase = waktu_sekarang
  if all(nyawa[idx] <= 0 for idx in range(jumlah_pemain)):
    skor_tertinggi_lama = leaderboard[0]["skor"] if len(leaderboard) > 0 else 0
    skor_tertinggi = max(skor[:jumlah_pemain])
    if skor_tertinggi > skor_tertinggi_lama and skor_tertinggi > 0:
      rekor_baru = True
    for idx, nama in enumerate(nama_pemain[:jumlah_pemain]):
      leaderboard = game_logic.simpan_ke_leaderboard(nama, skor[idx])
    state = "GAME_OVER"
  else:
    state = "HASIL_RONDE"


# 5. Main Game Loop
running = True
while running:
  sekarang = pygame.time.get_ticks()
  posisi_mouse = pygame.mouse.get_pos()

  # A. Event Handling
  for event in pygame.event.get():
    if event.type == pygame.QUIT:
      running = False

    if event.type == pygame.MOUSEBUTTONDOWN:
      if state != "MENU" and btn_kembali.collidepoint(event.pos):
        audio.sfx_klik.play()
        leaderboard = game_logic.muat_leaderboard()
        state = "MENU"
        continue

      if state == "MENU":
        if btn_satu_pemain.collidepoint(event.pos):
          audio.sfx_klik.play()
          pilih_mode(1)
        elif btn_dua_pemain.collidepoint(event.pos):
          audio.sfx_klik.play()
          pilih_mode(2)
        elif btn_lb.collidepoint(event.pos):
          audio.sfx_klik.play()
          leaderboard = game_logic.muat_leaderboard()
          state = "LEADERBOARD"

      elif state == "INPUT_NAMA":
        if btn_lanjut.collidepoint(event.pos):
          audio.sfx_klik.play()
          mulai_sesi_baru()
        elif box_nama.collidepoint(event.pos):
          indeks_nama_aktif = 0
        elif box_nama_kedua.collidepoint(event.pos):
          indeks_nama_aktif = 1

      elif state == "GAME_OVER":
        if btn_main_lagi.collidepoint(event.pos):
          audio.sfx_klik.play()
          mulai_sesi_baru()

    if event.type == pygame.KEYDOWN:
      if state == "MENU" and event.key == pygame.K_SPACE:
        audio.sfx_klik.play()
        pilih_mode(1)
      elif state == "MENU" and event.key == pygame.K_1:
        audio.sfx_klik.play()
        pilih_mode(1)
      elif state == "MENU" and event.key == pygame.K_2:
        audio.sfx_klik.play()
        pilih_mode(2)
      elif state == "INPUT_NAMA":
        if event.key == pygame.K_ESCAPE:
          state = "MENU"
        elif event.key == pygame.K_RETURN:
          if jumlah_pemain == 2 and indeks_nama_aktif == 0:
            indeks_nama_aktif = 1
          else:
            audio.sfx_klik.play()
            mulai_sesi_baru()
        elif event.key == pygame.K_BACKSPACE:
          nama_pemain[indeks_nama_aktif] = nama_pemain[indeks_nama_aktif][:-1]
        elif event.unicode.isprintable() and event.unicode != "":
          if len(nama_pemain[indeks_nama_aktif]) < 12:
            nama_pemain[indeks_nama_aktif] += event.unicode.upper()

      elif state == "LEADERBOARD" and event.key == pygame.K_ESCAPE:
        state = "MENU"

      elif state == "INPUT_JAWAB":
        if event.key == pygame.K_RETURN and input_jawaban != "":
          evaluasi_jawaban(sekarang)
        elif event.key == pygame.K_BACKSPACE:
          input_jawaban = input_jawaban[:-1]
        elif event.unicode.isdigit():
          if len(input_jawaban) < 7:
            input_jawaban += event.unicode
        elif event.unicode == "-" and len(input_jawaban) == 0:
          input_jawaban = "-"

      elif state == "GAME_OVER" and event.key == pygame.K_RETURN:
        audio.sfx_klik.play()
        mulai_sesi_baru()

  # B. Pembaruan Logika Otomatis Berdasarkan Waktu
  if state == "COUNTDOWN":
    selisih = sekarang - waktu_mulai_fase
    if selisih >= 2400:
      audio.sfx_flash.play()
      waktu_terakhir_flash = sekarang
      state = "TAMPIL_SOAL"
    elif (selisih // 800) != ((selisih - 16) // 800) and selisih < 2400:
      audio.sfx_countdown.play()

  elif state == "TAMPIL_SOAL":
    kecepatan_ronde = config.JEDA_WAKTU
    if sekarang - waktu_terakhir_flash >= kecepatan_ronde:
      indeks_soal += 1
      waktu_terakhir_flash = sekarang
      if indeks_soal < len(urutan_soal):
        warna_disko_aktif = random.choice(config.PALET_DISKO)
        audio.sfx_flash.play()
      else:
        audio.sfx_go.play()
        waktu_mulai_fase = sekarang
        state = "INPUT_JAWAB"

  elif state == "INPUT_JAWAB":
    if sekarang - waktu_mulai_fase >= config.BATAS_WAKTU_JAWAB:
      evaluasi_jawaban(sekarang)

  elif state == "HASIL_RONDE":
    if sekarang - waktu_mulai_fase >= 1700:
      ronde[pemain_aktif] += 1
      pemain_selanjutnya = game_logic.pemain_berikutnya(pemain_aktif, nyawa)
      if pemain_selanjutnya is not None:
        pemain_aktif = pemain_selanjutnya
        mulai_ronde()
      else:
        skor_tertinggi_lama = leaderboard[0]["skor"] if len(leaderboard) > 0 else 0
        if max(skor) > skor_tertinggi_lama and max(skor) > 0:
          rekor_baru = True
        for idx, nama in enumerate(nama_pemain[:jumlah_pemain]):
          leaderboard = game_logic.simpan_ke_leaderboard(nama, skor[idx])
        state = "GAME_OVER"

  # C. Rendering Tampilan Layar
  if state == "TAMPIL_SOAL":
    screen.fill(warna_disko_aktif)
  else:
    screen.fill(config.WARNA_LATAR)

  # Animasi Partikel Disko
  for p in partikel:
    p[1] -= 1
    if p[1] < 0:
      p[1] = config.HEIGHT
      p[0] = random.randint(0, config.WIDTH)
    pygame.draw.circle(screen, p[3], (p[0], p[1]), p[2])

  # Header HUD saat sedang bermain
  if state in ["COUNTDOWN", "TAMPIL_SOAL", "INPUT_JAWAB", "HASIL_RONDE"]:
    hati = "♥ " * nyawa[pemain_aktif] + "♡ " * (
        config.NYAWA_AWAL - nyawa[pemain_aktif]
    )
    hud = font_kecil.render(
        f"GILIRAN: {nama_pemain[pemain_aktif]}   |   Ronde: {ronde[pemain_aktif]}   |   Skor: {skor[pemain_aktif]}   |   Nyawa: {hati.strip()}",
        True,
        (0, 255, 255),
    )
    screen.blit(hud, hud.get_rect(center=(config.WIDTH // 2, 32)))

  if state == "MENU":
    # 1. Teks TOP SCORE di bagian atas tengah
    top_score = leaderboard[0]["skor"] if len(leaderboard) > 0 else 0
    txt_top = font_kecil.render(
        f"TOP SCORE: {top_score}", True, (0, 200, 200)
    )
    screen.blit(txt_top, txt_top.get_rect(center=(config.WIDTH // 2, 58)))

    # 2. Judul Besar MATH DISCO
    judul = font_judul_menu.render("MATH DISCO", True, (241, 196, 15))
    screen.blit(
        judul,
        judul.get_rect(center=(config.WIDTH // 2, 175)),
    )

    # 3. Subjudul PILIH MODE BERMAIN
    sub = font_sedang.render("PILIH MODE BERMAIN", True, (255, 255, 255))
    screen.blit(
        sub, sub.get_rect(center=(config.WIDTH // 2, 255))
    )

    # 4. Tombol 1 PLAYER (Biru)
    w_1p = (
        (52, 152, 219)
        if btn_satu_pemain.collidepoint(posisi_mouse)
        else (36, 123, 180)
    )
    pygame.draw.rect(screen, w_1p, btn_satu_pemain, border_radius=14)
    pygame.draw.rect(
        screen, (255, 255, 255), btn_satu_pemain, width=2, border_radius=14
    )
    txt_1p = font_sedang.render("1 PLAYER", True, (255, 255, 255))
    screen.blit(txt_1p, txt_1p.get_rect(center=btn_satu_pemain.center))

    # 5. Tombol 2 PLAYERS (Magenta / Ungu Kemerahan)
    w_2p = (
        (210, 50, 145)
        if btn_dua_pemain.collidepoint(posisi_mouse)
        else (176, 30, 118)
    )
    pygame.draw.rect(screen, w_2p, btn_dua_pemain, border_radius=14)
    pygame.draw.rect(
        screen, (255, 255, 255), btn_dua_pemain, width=2, border_radius=14
    )
    txt_2p = font_sedang.render("2 PLAYERS", True, (255, 255, 255))
    screen.blit(txt_2p, txt_2p.get_rect(center=btn_dua_pemain.center))

    # 6. Tombol LEADERBOARD TOP 5 (Oranye)
    w_lb = (
        (235, 115, 20) if btn_lb.collidepoint(posisi_mouse) else (204, 85, 0)
    )
    pygame.draw.rect(screen, w_lb, btn_lb, border_radius=12)
    pygame.draw.rect(screen, (255, 255, 255), btn_lb, width=2, border_radius=12)
    txt_lb = font_kecil.render("LEADERBOARD TOP 5", True, (255, 255, 255))
    screen.blit(txt_lb, txt_lb.get_rect(center=btn_lb.center))

  elif state == "INPUT_NAMA":
    judul_n = font_sedang.render("MASUKKAN NAMA PEMAIN", True, (241, 196, 15))
    screen.blit(
        judul_n,
        judul_n.get_rect(center=(config.WIDTH // 2, config.HEIGHT // 2 - 135)),
    )

    kotak_nama_pemain = [box_nama, box_nama_kedua]
    for idx in range(jumlah_pemain):
      kotak_nama = kotak_nama_pemain[idx]
      warna_bingkai = (0, 255, 255) if idx == indeks_nama_aktif else (100, 110, 130)
      pygame.draw.rect(screen, (35, 38, 55), kotak_nama, border_radius=10)
      pygame.draw.rect(
          screen, warna_bingkai, kotak_nama, width=3, border_radius=10
      )
      nama_tampilan = nama_pemain[idx] + ("_" if idx == indeks_nama_aktif else "")
      txt_nama = font_sedang.render(
          f"PEMAIN {idx + 1}: {nama_tampilan}", True, (255, 255, 255)
      )
      screen.blit(txt_nama, (kotak_nama.x + 15, kotak_nama.y + 10))

    w_lanjut = (
        (46, 204, 113)
        if btn_lanjut.collidepoint(posisi_mouse)
        else (39, 174, 96)
    )
    pygame.draw.rect(screen, w_lanjut, btn_lanjut, border_radius=12)
    txt_lanjut = font_sedang.render("MULAI!", True, (255, 255, 255))
    screen.blit(txt_lanjut, txt_lanjut.get_rect(center=btn_lanjut.center))

  elif state == "LEADERBOARD":
    judul_lb = font_sedang.render("LEADERBOARD TOP 5", True, (241, 196, 15))
    screen.blit(judul_lb, judul_lb.get_rect(center=(config.WIDTH // 2, 75)))

    kotak_lb = pygame.Rect(config.WIDTH // 2 - 250, 120, 500, 310)
    pygame.draw.rect(screen, (30, 33, 50), kotak_lb, border_radius=14)
    pygame.draw.rect(
        screen, (0, 255, 255), kotak_lb, width=2, border_radius=14
    )

    if len(leaderboard) == 0:
      kosong_txt = font_kecil.render(
          "Belum ada skor tersimpan.", True, (180, 180, 200)
      )
      screen.blit(kosong_txt, kosong_txt.get_rect(center=kotak_lb.center))
    else:
      warna_peringkat = [
          (241, 196, 15),
          (220, 225, 230),
          (205, 127, 50),
          (255, 255, 255),
          (255, 255, 255),
      ]
      for idx, item in enumerate(leaderboard):
        y_pos = 155 + idx * 52
        w_teks = warna_peringkat[idx]
        baris_nama = font_sedang.render(
            f"#{idx + 1}  {item['nama']}", True, w_teks
        )
        baris_skor = font_sedang.render(f"{item['skor']}", True, w_teks)
        screen.blit(baris_nama, (kotak_lb.x + 30, y_pos))
        screen.blit(
            baris_skor,
            (kotak_lb.right - baris_skor.get_width() - 30, y_pos),
        )

  elif state == "COUNTDOWN":
    sisa_angka = 3 - ((sekarang - waktu_mulai_fase) // 800)
    teks_cd = str(max(1, sisa_angka))
    info_cd = font_kecil.render(
        f"GILIRAN {nama_pemain[pemain_aktif]} - RONDE {ronde[pemain_aktif]}",
        True,
        (241, 196, 15),
    )
    angka_cd = font_raksasa.render(teks_cd, True, (255, 255, 255))
    screen.blit(
        info_cd, info_cd.get_rect(center=(config.WIDTH // 2, config.HEIGHT // 2 - 80))
    )
    screen.blit(
        angka_cd, angka_cd.get_rect(center=(config.WIDTH // 2, config.HEIGHT // 2 + 10))
    )

  elif state == "TAMPIL_SOAL":
    step_info = font_kecil.render(
        f"Langkah {indeks_soal + 1} dari {len(urutan_soal)}",
        True,
        (220, 220, 240),
    )
    screen.blit(step_info, step_info.get_rect(center=(config.WIDTH // 2, 95)))

    angka_aktif = urutan_soal[indeks_soal]
    txt_angka = font_raksasa.render(angka_aktif, True, (255, 255, 255))
    screen.blit(
        txt_angka, txt_angka.get_rect(center=(config.WIDTH // 2, config.HEIGHT // 2))
    )

  elif state == "INPUT_JAWAB":
    tanya = font_sedang.render("BERAPA HASIL AKHIRNYA?", True, (241, 196, 15))
    screen.blit(
        tanya, tanya.get_rect(center=(config.WIDTH // 2, config.HEIGHT // 2 - 105))
    )

    kotak_jwb = pygame.Rect(
        config.WIDTH // 2 - 160, config.HEIGHT // 2 - 45, 320, 62
    )
    pygame.draw.rect(screen, (35, 38, 55), kotak_jwb, border_radius=12)
    pygame.draw.rect(
        screen, (0, 255, 255), kotak_jwb, width=3, border_radius=12
    )
    txt_jwb = font_besar.render(input_jawaban + "_", True, (255, 255, 255))
    screen.blit(txt_jwb, txt_jwb.get_rect(center=kotak_jwb.center))

    # Bar Sisa Waktu
    rasio = max(
        0.0,
        1.0 - ((sekarang - waktu_mulai_fase) / config.BATAS_WAKTU_JAWAB),
    )
    bar_bg = pygame.Rect(
        config.WIDTH // 2 - 160, config.HEIGHT // 2 + 45, 320, 14
    )
    bar_fg = pygame.Rect(
        config.WIDTH // 2 - 160,
        config.HEIGHT // 2 + 45,
        int(320 * rasio),
        14,
    )
    warna_bar = (46, 204, 113) if rasio > 0.35 else (231, 76, 60)
    pygame.draw.rect(screen, (50, 55, 75), bar_bg, border_radius=7)
    pygame.draw.rect(screen, warna_bar, bar_fg, border_radius=7)

    petunjuk = font_kecil.render(
        "Ketik angka lalu tekan ENTER", True, (190, 190, 210)
    )
    screen.blit(
        petunjuk,
        petunjuk.get_rect(center=(config.WIDTH // 2, config.HEIGHT // 2 + 88)),
    )

  elif state == "HASIL_RONDE":
    txt_hasil = font_sedang.render(pesan_hasil, True, warna_hasil)
    screen.blit(
        txt_hasil,
        txt_hasil.get_rect(center=(config.WIDTH // 2, config.HEIGHT // 2)),
    )

  elif state == "GAME_OVER":
    go_title = font_besar.render("GAME OVER", True, (231, 76, 60))
    screen.blit(
        go_title,
        go_title.get_rect(center=(config.WIDTH // 2, config.HEIGHT // 2 - 145)),
    )

    for idx in range(jumlah_pemain):
      skor_akhir = font_sedang.render(
          f"{nama_pemain[idx]}: {skor[idx]} poin",
          True,
          (255, 255, 255),
      )
      screen.blit(
          skor_akhir,
          skor_akhir.get_rect(
              center=(
                  config.WIDTH // 2,
                  config.HEIGHT // 2 - 75 + idx * 50,
              )
          ),
      )

    if jumlah_pemain == 2:
      if skor[0] == skor[1]:
        nama_pemenang = "SERI!"
      else:
        nama_pemenang = f"PEMENANG: {nama_pemain[skor.index(max(skor))]}"
      pemenang_txt = font_sedang.render(nama_pemenang, True, (241, 196, 15))
      screen.blit(
          pemenang_txt,
          pemenang_txt.get_rect(
              center=(config.WIDTH // 2, config.HEIGHT // 2 + 25)
          ),
      )

    if rekor_baru:
      rekor_txt = font_kecil.render(
          "★ REKOR TERTINGGI BARU! ★", True, (241, 196, 15)
      )
      screen.blit(
          rekor_txt,
          rekor_txt.get_rect(center=(config.WIDTH // 2, config.HEIGHT // 2 + 65)),
      )

    deret_asli = " ".join(urutan_soal) + f" = {jawaban_benar}"
    info_soal = font_kecil.render(
        f"Soal Terakhir: {deret_asli}", True, (180, 180, 200)
    )
    screen.blit(
        info_soal,
        info_soal.get_rect(center=(config.WIDTH // 2, config.HEIGHT // 2 + 95)),
    )

    w_lagi = (
        (46, 204, 113)
        if btn_main_lagi.collidepoint(posisi_mouse)
        else (39, 174, 96)
    )
    pygame.draw.rect(screen, w_lagi, btn_main_lagi, border_radius=12)
    txt_lagi = font_sedang.render("MAIN LAGI", True, (255, 255, 255))
    screen.blit(txt_lagi, txt_lagi.get_rect(center=btn_main_lagi.center))

  # Tombol Kembali (muncul selain di MENU)
  if state != "MENU":
    w_kembali = (
        (231, 76, 60)
        if btn_kembali.collidepoint(posisi_mouse)
        else (160, 45, 45)
    )
    pygame.draw.rect(screen, w_kembali, btn_kembali, border_radius=8)
    txt_kembali = font_kecil.render("< MENU", True, (255, 255, 255))
    screen.blit(txt_kembali, txt_kembali.get_rect(center=btn_kembali.center))

  pygame.display.flip()
  clock.tick(config.FPS)

pygame.quit()