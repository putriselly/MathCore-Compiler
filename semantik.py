class SemanticAnalyzer:

    def __init__(self):
        self.simbolTable = [{}] 
        self.dalamFungsi = False

    def scopeSekarang(self):
        return self.simbolTable[-1]

    def masukScope(self):
        self.simbolTable.append({})

    def keluarScope(self):
        self.simbolTable.pop()

    def cariSimbol(self, nama):
        for scope in reversed(self.simbolTable):
            if nama in scope:
                return scope[nama]
        return None 

    def tambahSimbol(self, nama, info):
        self.scopeSekarang()[nama] = info
        
    def analisis(self, ast):
        for pernyataan in ast:
            self.analisisPernyataan(pernyataan)

    def analisisPernyataan(self, pernyataan):
        jenis = pernyataan[0]

        if jenis == 'simpan':
            self.analisisSimpan(pernyataan)

        elif jenis == 'assign':
            self.analisisAssign(pernyataan)

        elif jenis == 'cetak':
            self.analisisCetak(pernyataan)

        elif jenis == 'if':
            self.analisisIf(pernyataan)

        elif jenis == 'while':
            self.analisisWhile(pernyataan)

        elif jenis == 'fungsi':
            self.analisisFungsi(pernyataan)

        elif jenis == 'return':
            self.analisisReturn(pernyataan)

        elif jenis == 'function_call':
            self.analisisFunctionCall(pernyataan)

        else:
            raise Exception(f'Semantic Error: pernyataan tidak dikenal: {jenis}')
        
    def analisisSimpan(self, pernyataan):

        nama  = pernyataan[1]
        nilai = pernyataan[2]

        if nama in self.scopeSekarang():
            raise Exception(
                f'Semantic Error: variabel "{nama}" '
                f'sudah dideklarasikan sebelumnya'
            )

        self.analisisEkspresi(nilai)

        self.tambahSimbol(nama, {
            'jenis': 'variabel'
        })
        
    def analisisAssign(self, pernyataan):
        nama  = pernyataan[1]
        nilai = pernyataan[2]
        if self.cariSimbol(nama) is None:
            raise Exception(
                f'Semantic Error: variabel "{nama}" '
                f'belum dideklarasikan'
            )
        self.analisisEkspresi(nilai)
        
    def analisisCetak(self, pernyataan):
        nilai = pernyataan[1]
        self.analisisEkspresi(nilai)
        
    def analisisEkspresi(self, ekspresi):
        if ekspresi is None or \
           isinstance(ekspresi, bool) or \
           isinstance(ekspresi, float) or \
           isinstance(ekspresi, str):
            return
        if isinstance(ekspresi, tuple):
            jenis = ekspresi[0]
            if jenis == 'variabel':
                nama = ekspresi[1]
                if self.cariSimbol(nama) is None:
                    raise Exception(
                        f'Semantic Error: variabel "{nama}" '
                        f'belum dideklarasikan'
                    )
            elif jenis in ['+', '-', '*', '/', '%',
                           '==', '!=', '>', '<', '>=', '<=',
                           'dan', 'atau']:
                self.analisisEkspresi(ekspresi[1])
                self.analisisEkspresi(ekspresi[2])
                
            elif jenis == 'unary':
                self.analisisEkspresi(ekspresi[2])

            elif jenis == 'tidak':
                self.analisisEkspresi(ekspresi[1])

            elif jenis == 'function_call':
                self.analisisFunctionCall(ekspresi)

            elif jenis == 'masukan':
                self.analisisEkspresi(ekspresi[1])
                
    def analisisIf(self, pernyataan):
        kondisi  = pernyataan[1]
        isi      = pernyataan[2]
        alifList = pernyataan[3]
        isiAl    = pernyataan[4]

        self.analisisEkspresi(kondisi)

        self.analisisBlok(isi)

        for kondisiAlif, isiAlif in alifList:
            self.analisisEkspresi(kondisiAlif)
            self.analisisBlok(isiAlif)

        if isiAl is not None:
            self.analisisBlok(isiAl)
            
    def analisisWhile(self, pernyataan):
        kondisi = pernyataan[1]
        isi     = pernyataan[2]

        self.analisisEkspresi(kondisi)

        self.analisisBlok(isi)
        
    def analisisFungsi(self, pernyataan):
        nama      = pernyataan[1]
        parameter = pernyataan[2]
        isi       = pernyataan[3]
        
        if nama in self.scopeSekarang():
            raise Exception(
                f'Semantic Error: fungsi "{nama}" '
                f'sudah dideklarasikan sebelumnya'
            )

        self.tambahSimbol(nama, {
            'jenis'    : 'fungsi',
            'parameter': parameter
        })

        self.masukScope()

        self.dalamFungsi = True

        for param in parameter:
            self.tambahSimbol(param, {
                'jenis': 'variabel'
            })

        self.analisisBlok(isi)

        self.dalamFungsi = False

        self.keluarScope()
        
    def analisisReturn(self, pernyataan):
        nilai = pernyataan[1]

        if not self.dalamFungsi:
            raise Exception(
                'Semantic Error: return tidak boleh '
                'di luar fungsi'
            )
            
        self.analisisEkspresi(nilai)
        
    def analisisFunctionCall(self, ekspresi):
        nama    = ekspresi[1]
        argumen = ekspresi[2]

        simbol = self.cariSimbol(nama)

        if simbol is None:
            raise Exception(
                f'Semantic Error: fungsi "{nama}" '
                f'belum dideklarasikan'
            )

        if simbol['jenis'] != 'fungsi':
            raise Exception(
                f'Semantic Error: "{nama}" '
                f'bukan sebuah fungsi'
            )

        jumlahParam  = len(simbol['parameter'])
        jumlahArgumen = len(argumen)

        if jumlahArgumen != jumlahParam:
            raise Exception(
                f'Semantic Error: fungsi "{nama}" '
                f'butuh {jumlahParam} argumen, '
                f'tapi diberikan {jumlahArgumen}'
            )

        for arg in argumen:
            self.analisisEkspresi(arg)
            
    def analisisBlok(self, blok):
        for pernyataan in blok:
            self.analisisPernyataan(pernyataan)