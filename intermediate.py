# ==== CLASS INTERMEDIATE CODE GENERATOR ====
class IntermediateGenerator:

    def __init__(self):

        self.instruksi  = [] # daftar semua instruksi TAC
        self.tempCount  = 0  # counter variabel temporary
        self.labelCount = 0  # counter label

    def tempBaru(self):
        # buat variabel temporary baru t1, t2, t3 dst
        self.tempCount += 1
        return f't{self.tempCount}'

    def labelBaru(self):
        # buat label baru L1, L2, L3 dst
        self.labelCount += 1
        return f'L{self.labelCount}'

    def tambahInstruksi(self, instruksi):
        # tambah instruksi ke daftar
        self.instruksi.append(instruksi)

    # ==== FUNGSI UTAMA ====

    def generate(self, ast):
        # generate seluruh program
        for pernyataan in ast:
            self.generatePernyataan(pernyataan)
        return self.instruksi

    def generatePernyataan(self, pernyataan):
        # tentukan jenis pernyataan lalu panggil fungsi yang sesuai
        jenis = pernyataan[0]

        if jenis == 'simpan':
            self.generateSimpan(pernyataan)

        elif jenis == 'assign':
            self.generateAssign(pernyataan)

        elif jenis == 'cetak':
            self.generateCetak(pernyataan)

        elif jenis == 'if':
            self.generateIf(pernyataan)

        elif jenis == 'while':
            self.generateWhile(pernyataan)

        elif jenis == 'fungsi':
            self.generateFungsi(pernyataan)

        elif jenis == 'return':
            self.generateReturn(pernyataan)

        elif jenis == 'function_call':
            self.generateFunctionCall(pernyataan)

    # ==== SIMPAN DAN ASSIGN ====

    def generateSimpan(self, pernyataan):
        # ('simpan', nama, nilai)
        nama  = pernyataan[1]
        nilai = pernyataan[2]

        # generate ekspresi nilainya dulu
        hasil = self.generateEkspresi(nilai)

        # simpan ke variabel
        self.tambahInstruksi(('ASSIGN', nama, hasil))

    def generateAssign(self, pernyataan):
        # ('assign', nama, nilai)
        nama  = pernyataan[1]
        nilai = pernyataan[2]

        # generate ekspresi nilainya dulu
        hasil = self.generateEkspresi(nilai)

        # assign ke variabel
        self.tambahInstruksi(('ASSIGN', nama, hasil))

    # ==== CETAK ====

    def generateCetak(self, pernyataan):
        # ('cetak', nilai)
        nilai = pernyataan[1]

        # generate ekspresi yang mau dicetak
        hasil = self.generateEkspresi(nilai)

        # tambah instruksi print
        self.tambahInstruksi(('PRINT', hasil))

    # ==== IF ====

    def generateIf(self, pernyataan):
        # ('if', kondisi, isi, alif_list, isi_al)
        kondisi  = pernyataan[1]
        isi      = pernyataan[2]
        alifList = pernyataan[3]
        isiAl    = pernyataan[4]

        # label untuk akhir if
        labelAkhir = self.labelBaru()

        # generate kondisi if
        hasilKondisi = self.generateEkspresi(kondisi)

        # kalau kondisi salah lompat ke label berikutnya
        if alifList or isiAl:
            labelBerikut = self.labelBaru()
        else:
            labelBerikut = labelAkhir

        self.tambahInstruksi(('JUMPIFNOT', hasilKondisi, labelBerikut))

        # generate isi blok if
        for stmt in isi:
            self.generatePernyataan(stmt)

        # lompat ke akhir setelah selesai
        if alifList or isiAl:
            self.tambahInstruksi(('JUMP', labelAkhir))

        # generate setiap al if
        for kondisiAlif, isiAlif in alifList:

            # label untuk al if ini
            self.tambahInstruksi(('LABEL', labelBerikut))

            # buat label berikutnya
            if isiAl or alifList.index((kondisiAlif, isiAlif)) < len(alifList) - 1:
                labelBerikut = self.labelBaru()
            else:
                labelBerikut = labelAkhir

            # generate kondisi al if
            hasilAlif = self.generateEkspresi(kondisiAlif)

            self.tambahInstruksi(('JUMPIFNOT', hasilAlif, labelBerikut))

            # generate isi al if
            for stmt in isiAlif:
                self.generatePernyataan(stmt)

            self.tambahInstruksi(('JUMP', labelAkhir))

        # generate isi al kalau ada
        if isiAl:
            self.tambahInstruksi(('LABEL', labelBerikut))
            for stmt in isiAl:
                self.generatePernyataan(stmt)

        # label akhir if
        self.tambahInstruksi(('LABEL', labelAkhir))

    # ==== WHILE ====

    def generateWhile(self, pernyataan):
        # ('while', kondisi, isi)
        kondisi = pernyataan[1]
        isi     = pernyataan[2]

        # buat dua label
        labelMulai = self.labelBaru() # awal perulangan
        labelAkhir = self.labelBaru() # akhir perulangan

        # label awal — kembali ke sini setiap putaran
        self.tambahInstruksi(('LABEL', labelMulai))

        # generate kondisi
        hasilKondisi = self.generateEkspresi(kondisi)

        # kalau kondisi salah lompat ke akhir
        self.tambahInstruksi(('JUMPIFNOT', hasilKondisi, labelAkhir))

        # generate isi blok while
        for stmt in isi:
            self.generatePernyataan(stmt)

        # lompat kembali ke awal
        self.tambahInstruksi(('JUMP', labelMulai))

        # label akhir — keluar dari while
        self.tambahInstruksi(('LABEL', labelAkhir))

    # ==== FUNGSI ====

    def generateFungsi(self, pernyataan):
        # ('fungsi', nama, parameter, isi)
        nama      = pernyataan[1]
        parameter = pernyataan[2]
        isi       = pernyataan[3]

        # tanda awal fungsi
        self.tambahInstruksi(('FUNC_START', nama))

        # tambah setiap parameter
        for param in parameter:
            self.tambahInstruksi(('PARAM', param))

        # generate isi fungsi
        for stmt in isi:
            self.generatePernyataan(stmt)

        # tanda akhir fungsi
        self.tambahInstruksi(('FUNC_END', nama))

    # ==== RETURN ====

    def generateReturn(self, pernyataan):
        # ('return', nilai)
        nilai = pernyataan[1]

        # generate ekspresi yang dikembalikan
        hasil = self.generateEkspresi(nilai)

        # tambah instruksi return
        self.tambahInstruksi(('RETURN', hasil))

    # ==== FUNCTION CALL ====

    def generateFunctionCall(self, ekspresi):
        # ('function_call', nama, argumen)
        nama    = ekspresi[1]
        argumen = ekspresi[2]

        # generate setiap argumen
        hasilArgumen = []
        for arg in argumen:
            hasil = self.generateEkspresi(arg)
            hasilArgumen.append(hasil)

        # buat variabel temporary untuk hasil fungsi
        temp = self.tempBaru()

        # tambah instruksi call
        self.tambahInstruksi(('CALL', temp, nama, hasilArgumen))

        return temp

    # ==== EKSPRESI ====

    def generateEkspresi(self, ekspresi):
        # kalau None
        if ekspresi is None:
            return 'kosong'

        # kalau boolean
        if isinstance(ekspresi, bool):
            return 'benar' if ekspresi else 'salah'

        # kalau angka
        if isinstance(ekspresi, float):
            return ekspresi

        # kalau string
        if isinstance(ekspresi, str):
            return f'"{ekspresi}"'

        # kalau tuple
        if isinstance(ekspresi, tuple):
            jenis = ekspresi[0]

            # variabel
            if jenis == 'variabel':
                return ekspresi[1]

            # operasi binary + - * / % == != > < >= <= dan atau
            elif jenis in ['+', '-', '*', '/', '%',
                           '==', '!=', '>', '<', '>=', '<=',
                           'dan', 'atau']:
                kiri   = self.generateEkspresi(ekspresi[1])
                kanan  = self.generateEkspresi(ekspresi[2])
                temp   = self.tempBaru()
                self.tambahInstruksi(('BINOP', temp, kiri, jenis, kanan))
                return temp

            # unary minus
            elif jenis == 'unary':
                nilai = self.generateEkspresi(ekspresi[2])
                temp  = self.tempBaru()
                self.tambahInstruksi(('UNARY', temp, '-', nilai))
                return temp

            # tidak / not
            elif jenis == 'tidak':
                nilai = self.generateEkspresi(ekspresi[1])
                temp  = self.tempBaru()
                self.tambahInstruksi(('UNARY', temp, 'tidak', nilai))
                return temp

            # function call
            elif jenis == 'function_call':
                return self.generateFunctionCall(ekspresi)

            # masukan / input
            elif jenis == 'masukan':
                pesan = self.generateEkspresi(ekspresi[1])
                temp  = self.tempBaru()
                self.tambahInstruksi(('INPUT', temp, pesan))
                return temp