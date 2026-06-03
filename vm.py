class VirtualMachine:
    def __init__(self):
        self.env = {}
        self.labels = {}
        self.functions = {}

        self.call_stack = []
        self.ip = 0

    def run(self, instruksi):
        i = 0
        while i < len(instruksi):
            ins = instruksi[i]
            if ins[0] == 'LABEL':
                self.labels[ins[1]] = i  
            elif ins[0] == 'FUNC_START':
                self.functions[ins[1]] = i  
            i += 1

        self.ip = 0
        while self.ip < len(instruksi):
            ins = instruksi[self.ip]
            op  = ins[0]

            if op == 'FUNC_START':
                func_name = ins[1]
                self.ip += 1
                while instruksi[self.ip][0] != 'FUNC_END':
                    self.ip += 1
                self.ip += 1
                continue

            if op == 'ASSIGN':
                _, nama, nilai = ins
                self.env[nama] = self.resolve(nilai)

            elif op == 'BINOP':
                _, temp, kiri, operator, kanan = ins
                kiri  = self.resolve(kiri)
                kanan = self.resolve(kanan)
                if operator == '+':   self.env[temp] = kiri + kanan
                elif operator == '-': self.env[temp] = kiri - kanan
                elif operator == '*': self.env[temp] = kiri * kanan
                elif operator == '/': self.env[temp] = kiri / kanan
                elif operator == '%': self.env[temp] = kiri % kanan
                elif operator == '==':  self.env[temp] = kiri == kanan
                elif operator == '!=':  self.env[temp] = kiri != kanan
                elif operator == '>':   self.env[temp] = kiri > kanan
                elif operator == '<':   self.env[temp] = kiri < kanan
                elif operator == '>=':  self.env[temp] = kiri >= kanan
                elif operator == '<=':  self.env[temp] = kiri <= kanan
                elif operator == 'dan': self.env[temp] = kiri and kanan
                elif operator == 'atau':self.env[temp] = kiri or kanan

            elif op == 'UNARY':
                _, temp, operator, nilai = ins
                nilai = self.resolve(nilai)
                if operator == '-':     self.env[temp] = -nilai
                elif operator == 'tidak': self.env[temp] = not nilai

            elif op == 'PRINT':
                _, val = ins
                hasil = self.resolve(val)
                if isinstance(hasil, str) and \
                hasil.startswith('"') and hasil.endswith('"'):
                    hasil = hasil[1:-1]
                print(hasil)

            elif op == 'INPUT':
                _, temp, pesan = ins
                pesan = self.resolve(pesan)
                if isinstance(pesan, str) and \
                pesan.startswith('"') and pesan.endswith('"'):
                    pesan = pesan[1:-1]
                hasil = input(pesan)
                try:
                    self.env[temp] = float(hasil)
                except:
                    self.env[temp] = hasil

            elif op == 'LABEL':
                pass 

            elif op == 'JUMP':
                _, label = ins
                self.ip = self.labels[label]  
                continue                       

            elif op == 'JUMPIFNOT':
                _, kondisi, label = ins
                nilai = self.resolve(kondisi)
                if not nilai:                 
                    self.ip = self.labels[label]  
                    continue                      

            elif op == 'CALL':
                _, temp, nama, args = ins
                func_start = self.functions[nama]
                param_list = []
                j = func_start + 1
                while instruksi[j][0] == 'PARAM':
                    param_list.append(instruksi[j][1])
                    j += 1
                self.call_stack.append({
                    'return_ip': self.ip,
                    'env'      : self.env.copy(),
                    'temp'     : temp
                })
                func_env = {}
                for p, a in zip(param_list, args):
                    func_env[p] = self.resolve(a)
                self.env = func_env
                self.ip  = j
                continue

            elif op == 'RETURN':
                _, val = ins
                ret = self.resolve(val)
                if not self.call_stack:
                    raise Exception('RETURN di luar function CALL')
                frame        = self.call_stack.pop()
                self.env     = frame['env']
                self.ip      = frame['return_ip']
                self.env[frame['temp']] = ret
                self.ip += 1
                continue

            self.ip += 1

    def resolve(self, x):
        if isinstance(x, str) and not x.startswith('"') and x in self.env:
            return self.env[x]
        return x

    def resolve(self, x):
        if isinstance(x, str) and x in self.env:
            return self.env[x]
        return x