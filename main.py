import sys

from dataprocessor.main import main
from dataprocessor.interfaces.menu import menu_principal

if __name__ == "__main__":
    # sem argumentos abre o menu; com argumentos (--clientes, --transacoes, --config) roda a CLI
    if len(sys.argv) == 1:
        menu_principal()
    else:
        sys.exit(main())
