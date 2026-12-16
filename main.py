from database import criar_tabela
from fechamento_diario import AppFolhaMotoboy

if __name__ == "__main__":
    criar_tabela()
    app = AppFolhaMotoboy()
    app.mainloop()