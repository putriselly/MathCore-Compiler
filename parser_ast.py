from token_type import *

# ==== CLASS PARSER ====
class Parser:

    def __init__(self, tokens): # untuk isi token

        self.tokens = tokens # simpan token
        self.posisi = 0      # posisi token sekarang

    def tokenSekarang(self): # perbaikan: konsisten pakai tokenSekarang 

        return self.tokens[self.posisi]

    def maju(self): # untuk maju token

        if self.posisi < len(self.tokens) - 1: # selama token masih ada

            self.posisi += 1 # posisi maju

    def cocokkan(self, jenis, nilai=None): # perbaikan: konsisten pakai cocokkan

        token = self.tokenSekarang() # ambil token sekarang

        if token.jenis == jenis: # cek jenis token

            if nilai is None or token.nilai == nilai: # cek nilai token

                self.maju() # maju ke token berikutnya

                return token # return token

        raise Exception( # kalau tidak cocok tampilkan error
            f'Error di baris {token.baris} kolom {token.kolom}: '
            f'expected {jenis} {nilai}, '
            f'got {token.jenis} {token.nilai}'
        )

    def parse(self): # untuk mulai parse

        hasil = [] # wadah hasil parse

        while self.tokenSekarang().jenis != SELESAI: # selama belum selesai

            pernyataan = self.parsePernyataan() # parse pernyataan

            hasil.append(pernyataan) # masukan ke hasil

        return hasil # perbaikan: return hasil

    def parsePernyataan(self): # untuk parse pernyataan

        token = self.tokenSekarang() # ambil token sekarang

        if token.jenis == KEYWORD:

            if token.nilai == 'simpan': # kalau simpan

                return self.parseSimpan()

            elif token.nilai == 'cetak': # kalau cetak

                return self.parseCetak()

            elif token.nilai == 'if': # kalau if

                return self.parseIf()

            elif token.nilai == 'while': # kalau while

                return self.parseWhile()

            elif token.nilai == 'fungsi': # kalau fungsi

                return self.parseFungsi()

            elif token.nilai == 'return': # kalau return

                return self.parseReturn()

        elif token.jenis == IDENTIFIER: # kalau identifier

            return self.parseAssignmentAtauFunctionCall()

        raise Exception(
            f'Error di baris {token.baris} kolom {token.kolom}: '
            f'pernyataan tidak dikenal: {token.nilai}'
        )

    def parseAssignmentAtauFunctionCall(self): # untuk parse assignment atau function call

        nama = self.cocokkan(IDENTIFIER) # ambil identifier

        if self.tokenSekarang().jenis == OPERATOR and \
           self.tokenSekarang().nilai == '=': # kalau assignment

            self.maju() # skip =

            nilai = self.parseEkspresi() # parse nilai

            return ('assign', nama.nilai, nilai)

        elif self.tokenSekarang().jenis == KURUNG and \
             self.tokenSekarang().nilai == '(': # kalau function call

            self.maju() # skip (

            argumen = self.parseArgumen() # parse argumen

            self.cocokkan(KURUNG, ')') # cek )

            return ('function_call', nama.nilai, argumen)

        raise Exception(
            f'Error di baris {nama.baris} kolom {nama.kolom}: '
            'syntax identifier tidak valid'
        )

    def parseArgumen(self): # untuk parse argumen

        argumen = [] # wadah argumen

        if not (
            self.tokenSekarang().jenis == KURUNG and
            self.tokenSekarang().nilai == ')'
        ): # kalau belum ketemu )

            argumen.append(self.parseEkspresi()) # parse argumen pertama

            while self.tokenSekarang().jenis == KOMA: # perbaikan: cek KOMA bukan OPERATOR

                self.maju() # skip koma

                argumen.append(self.parseEkspresi()) # parse argumen berikutnya

        return argumen

    def parseSimpan(self): # untuk parse deklarasi variabel

        self.cocokkan(KEYWORD, 'simpan') # cek keyword simpan

        nama = self.cocokkan(IDENTIFIER) # cek identifier

        self.cocokkan(OPERATOR, '=') # cek operator =

        nilai = self.parseEkspresi() # parse nilai

        return ('simpan', nama.nilai, nilai)

    def parseEkspresi(self): # untuk parse ekspresi utama

        return self.parseLogika()

    def parseLogika(self): # untuk parse operator logika dan atau

        kiri = self.parsePerbandingan() # parse sisi kiri

        while self.tokenSekarang().jenis == KEYWORD and \
            self.tokenSekarang().nilai in ['dan', 'atau']:

            operator = self.tokenSekarang().nilai # ambil operator logika

            self.maju() # maju

            kanan = self.parsePerbandingan() # parse sisi kanan

            kiri = (operator, kiri, kanan) # gabungkan

        return kiri


    def parsePerbandingan(self): # untuk parse operator perbandingan

        kiri = self.parsePenjumlahan() # parse sisi kiri

        while self.tokenSekarang().jenis == OPERATOR and \
            self.tokenSekarang().nilai in [
                '==', '!=', '>', '<', '>=', '<='
            ]:

            operator = self.tokenSekarang().nilai # ambil operator

            self.maju() # maju

            kanan = self.parsePenjumlahan() # parse sisi kanan

            kiri = (operator, kiri, kanan) # gabungkan

        return kiri

    def parsePenjumlahan(self): # untuk parse + dan -

        kiri = self.parsePerkalian() # parse sisi kiri

        while self.tokenSekarang().jenis == OPERATOR and \
              self.tokenSekarang().nilai in ['+', '-']: # selama + atau -

            operator = self.tokenSekarang().nilai # ambil operator

            self.maju() # maju

            kanan = self.parsePerkalian() # parse sisi kanan

            kiri = (operator, kiri, kanan) # gabungkan

        return kiri

    def parsePerkalian(self): # untuk parse * / %

        kiri = self.parseUnary() # parse sisi kiri

        while self.tokenSekarang().jenis == OPERATOR and \
              self.tokenSekarang().nilai in ['*', '/', '%']: # selama operator perkalian

            operator = self.tokenSekarang().nilai # ambil operator

            self.maju() # maju

            kanan = self.parseUnary() # parse sisi kanan

            kiri = (operator, kiri, kanan) # gabungkan

        return kiri

    def parseUnary(self): # untuk parse unary operator

        if self.tokenSekarang().jenis == OPERATOR and \
           self.tokenSekarang().nilai == '-': # kalau unary -

            operator = self.tokenSekarang().nilai # ambil operator

            self.maju() # maju

            nilai = self.parseUnary() # parse nilai

            return ('unary', operator, nilai)

        elif self.tokenSekarang().jenis == KEYWORD and \
             self.tokenSekarang().nilai == 'tidak': # kalau unary tidak

            self.maju() # maju

            nilai = self.parseUnary() # parse nilai

            return ('tidak', nilai)

        return self.parseNilai()

    def parseNilai(self): # untuk parse nilai

        token = self.tokenSekarang() # ambil token sekarang

        if token.jenis == ANGKA: # kalau angka

            self.maju() # maju

            return float(token.nilai) # return sebagai float

        elif token.jenis == TEKS: # kalau teks

            self.maju() # maju

            return token.nilai # langsung kembalikan isinya

        elif token.jenis == IDENTIFIER: # kalau identifier

            nama = token.nilai # simpan nama identifier

            self.maju() # maju

            if self.tokenSekarang().jenis == KURUNG and \
               self.tokenSekarang().nilai == '(': # kalau function call

                self.maju() # skip (

                argumen = self.parseArgumen() # parse argumen

                self.cocokkan(KURUNG, ')') # cek )

                return ('function_call', nama, argumen)

            return ('variabel', nama) # kalau variabel biasa

        elif token.jenis == KEYWORD and \
             token.nilai in ['benar', 'salah']: # kalau boolean

            self.maju() # maju

            return token.nilai == 'benar' # return True atau False

        elif token.jenis == KEYWORD and \
             token.nilai == 'kosong': # kalau kosong

            self.maju() # maju

            return None # return None

        elif token.jenis == KEYWORD and \
             token.nilai == 'masukan': # kalau masukan

            return self.parseMasukan()

        elif token.jenis == KURUNG and \
             token.nilai == '(': # kalau kurung

            self.maju() # skip (

            hasil = self.parseEkspresi() # parse isi kurung

            self.cocokkan(KURUNG, ')') # cek )

            return hasil

        raise Exception(
            f'Error di baris {token.baris} kolom {token.kolom}: '
            f'nilai tidak dikenal: {token.nilai}'
        )

    def parseMasukan(self): # untuk parse input

        self.cocokkan(KEYWORD, 'masukan') # cek keyword masukan

        self.cocokkan(KURUNG, '(') # cek (

        pesan = self.parseEkspresi() # parse pesan

        self.cocokkan(KURUNG, ')') # cek )

        return ('masukan', pesan)

    def parseCetak(self): # untuk parse cetak

        self.cocokkan(KEYWORD, 'cetak') # cek keyword cetak

        self.cocokkan(KURUNG, '(') # cek (

        nilai = self.parseEkspresi() # parse nilai

        self.cocokkan(KURUNG, ')') # cek )

        return ('cetak', nilai)

    def parseIf(self): # untuk parse if

        self.cocokkan(KEYWORD, 'if') # cek keyword if

        kondisi = self.parseEkspresi() # parse kondisi

        self.cocokkan(KEYWORD, 'maka') # cek keyword maka

        isi = self.parseBlok() # parse isi blok

        alif_list = [] # wadah al if

        while self.tokenSekarang().jenis == KEYWORD and \
              self.tokenSekarang().nilai == 'al': # selama ketemu al

            self.maju() # skip al

            if self.tokenSekarang().jenis == KEYWORD and \
               self.tokenSekarang().nilai == 'if': # kalau al if

                self.maju() # skip if

                kondisi_alif = self.parseEkspresi() # parse kondisi

                self.cocokkan(KEYWORD, 'maka') # cek maka

                isi_alif = self.parseBlok() # parse isi

                alif_list.append((kondisi_alif, isi_alif))

            else: # kalau else

                isi_al = self.parseBlok() # parse isi else

                self.cocokkan(KEYWORD, 'selesai') # cek selesai

                return ('if', kondisi, isi, alif_list, isi_al)

        self.cocokkan(KEYWORD, 'selesai') # cek selesai

        return ('if', kondisi, isi, alif_list, None)

    def parseBlok(self): # untuk parse blok

        pernyataan_list = [] # wadah pernyataan

        while self.tokenSekarang().jenis != SELESAI and \
              not (
                  self.tokenSekarang().jenis == KEYWORD and
                  self.tokenSekarang().nilai in ['selesai', 'al']
              ): # selama belum akhir blok

            pernyataan = self.parsePernyataan() # parse pernyataan

            pernyataan_list.append(pernyataan) # masukan ke list

            if pernyataan[0] == 'return': # perbaikan: kalau return langsung berhenti
                break

        return pernyataan_list

    def parseWhile(self): # untuk parse while

        self.cocokkan(KEYWORD, 'while') # cek keyword while

        kondisi = self.parseEkspresi() # parse kondisi

        self.cocokkan(KEYWORD, 'maka') # cek keyword maka

        isi = self.parseBlok() # parse isi blok

        self.cocokkan(KEYWORD, 'selesai') # cek selesai

        return ('while', kondisi, isi)

    def parseFungsi(self): # untuk parse fungsi

        self.cocokkan(KEYWORD, 'fungsi') # cek keyword fungsi

        nama = self.cocokkan(IDENTIFIER) # cek nama fungsi

        self.cocokkan(KURUNG, '(') # cek (

        parameter = self.parseParameter() # parse parameter

        self.cocokkan(KURUNG, ')') # cek )

        isi = self.parseBlok() # parse isi fungsi

        self.cocokkan(KEYWORD, 'selesai') # cek selesai

        return ('fungsi', nama.nilai, parameter, isi)

    def parseParameter(self): # untuk parse parameter

        parameter = [] # wadah parameter

        if self.tokenSekarang().jenis == IDENTIFIER: # kalau ada parameter

            param = self.cocokkan(IDENTIFIER) # cek parameter pertama

            parameter.append(param.nilai) # masukan parameter

            while self.tokenSekarang().jenis == KOMA: # perbaikan: cek KOMA bukan OPERATOR

                self.maju() # skip koma

                param = self.cocokkan(IDENTIFIER) # cek parameter berikutnya

                parameter.append(param.nilai) # masukan parameter

        return parameter

    def parseReturn(self): # untuk parse return

        self.cocokkan(KEYWORD, 'return') # cek keyword return

        nilai = self.parseEkspresi() # parse nilai return

        return ('return', nilai)
