from token_type import *

# ==== CLASS TOKEN ====
class Token: # untuk isi jenis nilai dan posisi token
    def __init__(self, jenis, nilai, baris, kolom):
        self.jenis = jenis # jenis token
        self.nilai = nilai # isi token
        self.baris = baris # posisi baris token
        self.kolom = kolom # posisi kolom token
    def __repr__(self): # untuk print isi token
        return (
            f'Token({self.jenis}, {self.nilai}, '
            f'baris={self.baris}, kolom={self.kolom})'
        )

# ==== CLASS LEXER ====
class Lexer: # untuk membaca kode
    def __init__(self, kode):
        self.kode   = kode # kode yang mau di baca
        self.posisi = 0    # untuk setiap posisi karakter di dalam kode
        self.baris  = 1    # untuk posisi baris
        self.kolom  = 1    # untuk posisi kolom
        
    def karakterSekarang(self): # untuk lihat karakter sekarang dimana
        if self.posisi < len(self.kode): # cek apakah karakter masih ada
            return self.kode[self.posisi] # return karakter sekarang
        return None # kalau tidak ada return none
    
    def maju(self): # fungsi untuk maju karakter
        if self.karakterSekarang() == '\n': # kalau enter
            self.baris += 1 # baris bertambah
            self.kolom  = 1 # kolom kembali ke awal
        else:
            self.kolom += 1 # kolom maju
        self.posisi += 1 # posisi maju

    def bacaKata(self): # untuk baca kata
        kata = '' # wadah kata
        awalBaris = self.baris # simpan posisi awal baris
        awalKolom = self.kolom # simpan posisi awal kolom
        while self.karakterSekarang() and (
            self.karakterSekarang().isalnum() or
            self.karakterSekarang() == '_'
        ): # selama huruf angka atau underscore
            kata += self.karakterSekarang() # masukan karakter ke kata
            self.maju() # maju ke karakter berikutnya
        if kata in KEYWORDS: # kalau kata termasuk keyword
            return Token(KEYWORD, kata, awalBaris, awalKolom)
        else: # kalau bukan keyword
            return Token(IDENTIFIER, kata, awalBaris, awalKolom)

    def bacaAngka(self): # fungsi untuk baca angka
        angka = '' # wadah angka
        awalBaris = self.baris # simpan posisi awal baris
        awalKolom = self.kolom # simpan posisi awal kolom
        while self.karakterSekarang() and \
              self.karakterSekarang().isdigit(): # selama karakter angka
            angka += self.karakterSekarang() # masukan angka
            self.maju() # maju
        if self.karakterSekarang() == '.': # kalau ketemu titik
            angka += '.' # masukan titik
            self.maju() # maju
            if not self.karakterSekarang() or \
               not self.karakterSekarang().isdigit(): # cek apakah setelah titik ada angka
                raise Exception(
                    f'Error di baris {self.baris} kolom {self.kolom}: '
                    'angka desimal tidak valid'
                )
            while self.karakterSekarang() and \
                  self.karakterSekarang().isdigit(): # selama angka
                angka += self.karakterSekarang() # masukan angka
                self.maju() # maju
        return Token(ANGKA, angka, awalBaris, awalKolom)

    def bacaTeks(self): # untuk baca string
        awalBaris = self.baris # simpan posisi awal baris
        awalKolom = self.kolom # simpan posisi awal kolom
        self.maju() # skip kutip awal
        teks = '' # wadah teks
        while self.karakterSekarang() and \
              self.karakterSekarang() != '"': # selama belum ketemu kutip penutup
            if self.karakterSekarang() == '\\': # kalau escape character
                self.maju() # maju ke karakter berikutnya
                if self.karakterSekarang() == 'n': # kalau enter
                    teks += '\n'
                elif self.karakterSekarang() == 't': # kalau tab
                    teks += '\t'
                elif self.karakterSekarang() == '"': # kalau kutip
                    teks += '"'
                else: # selain itu langsung masukan karakter
                    teks += self.karakterSekarang()
            else:
                teks += self.karakterSekarang() # masukan karakter ke teks
            self.maju() # maju
        if self.karakterSekarang() != '"': # cek apakah string ditutup
            raise Exception(
                f'Error di baris {awalBaris} kolom {awalKolom}: '
                'string tidak ditutup'
            )
        self.maju() # skip kutip penutup
        return Token(TEKS, teks, awalBaris, awalKolom)

    def bacaSimbol(self): # untuk baca simbol
        awalBaris = self.baris # simpan posisi awal baris
        awalKolom = self.kolom # simpan posisi awal kolom
        simbol = self.karakterSekarang() # ambil karakter sekarang
        self.maju() # maju
        karakterBerikutnya = self.karakterSekarang() # ambil karakter berikutnya
        if karakterBerikutnya and \
           simbol + karakterBerikutnya in ['==', '!=', '>=', '<=']: # cek simbol gabungan
            simbol += karakterBerikutnya # gabungkan simbol
            self.maju() # maju
        simbolValid = [
            '+', '-', '*', '/', '%',
            '=', '==', '!=', '>',
            '<', '>=', '<=',
            ',', '(', ')'
        ] # daftar simbol valid
        if simbol not in simbolValid: # cek apakah simbol valid
            raise Exception(
                f'Error di baris {awalBaris} kolom {awalKolom}: '
                f'simbol tidak dikenal {simbol}'
            )
        if simbol == ',': # kalau koma
            return Token(KOMA, simbol, awalBaris, awalKolom) # token koma sendiri
        elif simbol in ['(', ')']: # kalau kurung
            return Token(KURUNG, simbol, awalBaris, awalKolom)
        else: # selain itu operator
            return Token(OPERATOR, simbol, awalBaris, awalKolom)

    def skipKomentar(self): # fungsi untuk skip komentar
        while self.karakterSekarang() and \
              self.karakterSekarang() != '\n': # selama belum enter
            self.maju() # maju terus

    def tokenize(self): # untuk gabungkan semua fungsi
        tokens = [] # wadah token
        while self.posisi < len(self.kode): # selama karakter masih ada
            karakter = self.karakterSekarang() # ambil karakter sekarang
            if karakter in [' ', '\n', '\t']: # kalau spasi enter atau tab
                self.maju() # maju
            elif karakter == '#': # kalau komentar
                self.skipKomentar() # skip komentar
            elif karakter.isalpha() or karakter == '_': # kalau huruf atau underscore
                tokens.append(self.bacaKata()) # panggil baca kata
            elif karakter.isdigit(): # kalau angka
                tokens.append(self.bacaAngka()) # panggil baca angka
            elif karakter == '"': # kalau string
                tokens.append(self.bacaTeks()) # panggil baca teks
            else: # selain itu simbol
                tokens.append(self.bacaSimbol()) # panggil baca simbol
        tokens.append(
            Token(SELESAI, None, self.baris, self.kolom)
        ) # tambahkan token selesai
        return tokens