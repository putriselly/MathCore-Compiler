from lexer import Lexer
from parser_ast import Parser
from semantik import SemanticAnalyzer
from intermediate import IntermediateGenerator
from vm import VirtualMachine

if __name__ == "__main__":

    kode = '''
fungsi tambah(a, b)
    return a + b
selesai

simpan x = 5
simpan y = 3
simpan hasil = tambah(x, y)
cetak(hasil)
'''

    # =====================
    # LEXER
    # =====================
    print("=== LEXER ===")
    lexer = Lexer(kode)
    tokens = lexer.tokenize()

    for t in tokens:
        print(t)

    # =====================
    # PARSER
    # =====================
    print("\n=== PARSER ===")
    parser = Parser(tokens)
    ast = parser.parse()

    for node in ast:
        print(node)

    # =====================
    # SEMANTIC
    # =====================
    print("\n=== SEMANTIC ===")
    semantic = SemanticAnalyzer()
    semantic.analisis(ast)
    print("OK")

    # =====================
    # IR
    # =====================
    print("\n=== IR ===")
    ir = IntermediateGenerator()
    instruksi = ir.generate(ast)

    for ins in instruksi:
        print(ins)

    # =====================
    # EXECUTION
    # =====================
    print("\n=== EXECUTION ===")
    vm = VirtualMachine()
    vm.run(instruksi)