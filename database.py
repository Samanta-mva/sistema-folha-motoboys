import sqlite3
from datetime import datetime
import os
import sys

def obter_pasta_base():
    """Retorna a pasta do executável (.exe) ou a pasta do script em desenvolvimento."""
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))

DB_PATH = os.path.join(obter_pasta_base(), "folha_motoboys.db")

class CadastroMotoboy:
    """Gerencia o cadastro permanente de motoboys ('fixo' ou 'extra') no SQLite."""

    def __init__(self, db_path=DB_PATH):
        self.db_path = db_path
        self._criar_tabela()

    def _conectar(self):
        return sqlite3.connect(DB_PATH)

    def _criar_tabela(self):
        conn = self._conectar()
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS cadastro_motoboys (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL,
                tipo TEXT NOT NULL,
                ativo INTEGER DEFAULT 1,
                UNIQUE(nome, tipo)
            )
        """)

        conn.commit()
        conn.close()

    def listar(self, tipo):
        """Retorna os nomes ativos do tipo informado ('fixo' ou 'extra')."""
        conn = self._conectar()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT nome FROM cadastro_motoboys WHERE tipo = ? AND ativo = 1 ORDER BY id ASC",
            (tipo,)
        )
        nomes = [linha[0] for linha in cursor.fetchall()]
        conn.close()
        return nomes

    def sincronizar(self, lista_nomes, tipo):
        """Atualiza no banco os nomes ativos da aba ('fixo' ou 'extra')."""
        conn = self._conectar()
        cursor = conn.cursor()
        cursor.execute("UPDATE cadastro_motoboys SET ativo = 0 WHERE tipo = ?", (tipo,))
        for nome in lista_nomes:
            nome_limpo = nome.strip()
            if nome_limpo:
                cursor.execute("""
                    INSERT INTO cadastro_motoboys (nome, tipo, ativo) VALUES (?, ?, 1)
                    ON CONFLICT(nome, tipo) DO UPDATE SET ativo = 1
                """, (nome_limpo, tipo))
        conn.commit()
        conn.close()


def conectar():
    conn = sqlite3.connect("folha_motoboys.db")
    return conn

def criar_tabela():
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("""CREATE TABLE IF NOT EXISTS fechamentos (id INTEGER PRIMARY KEY AUTOINCREMENT, nome TEXT NOT NULL, data TEXT NOT NULL, taxa REAL NOT NULL, entregas INTEGER NOT NULL, km_total REAL NOT NULL, diaria REAL DEFAULT 0, total REAL NOT NULL, tipo TEXT NOT NULL)""")
    conn.commit()
    conn.close()

def salvar_fechamentos(dados):
    conn = conectar()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id FROM fechamentos
        WHERE LOWER(nome) = LOWER(?) AND data = ? AND tipo = ?
    """, (dados["nome"], dados["data"], dados["tipo"]))
    existente = cursor.fetchone()

    if existente:
        cursor.execute("""
            UPDATE fechamentos
            SET taxa = ?, entregas = ?, km_total = ?, diaria = ?, total = ?
            WHERE id = ?
        """, (
            dados["taxa"],
            dados["entregas"],
            dados["km_total"],
            dados["diaria"],
            dados["total"],
            existente[0]
        ))
    else:
        cursor.execute("""
            INSERT INTO fechamentos (nome, data, taxa, entregas, km_total, diaria, total, tipo)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            dados["nome"],
            dados["data"],
            dados["taxa"],
            dados["entregas"],
            dados["km_total"],
            dados["diaria"],
            dados["total"],
            dados["tipo"]
        ))

    conn.commit()
    conn.close()


def buscar_por_data(data_busca, tipo=None):
    conn = conectar()
    cursor = conn.cursor()

    if tipo:
        cursor.execute("""
            SELECT id, nome, data, taxa, entregas, km_total, diaria, total, tipo
            FROM fechamentos 
            WHERE data = ? AND tipo = ?
        """, (data_busca, tipo))
    else:
        cursor.execute("""
            SELECT id, nome, data, taxa, entregas, km_total, diaria, total, tipo
            FROM fechamentos 
            WHERE data = ?
        """, (data_busca,))

    resultado = cursor.fetchall()
    conn.close()
    return resultado

def buscar_por_periodo(data_inicio, data_fim, tipo='fixo'):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("""
    SELECT * FROM fechamentos 
    WHERE data BETWEEN ? AND ? 
    AND tipo = ? 
    ORDER BY data ASC, tipo ASC""",
    (data_inicio,data_fim, tipo)
                   )
    resultado = cursor.fetchall()
    conn.close()
    return resultado


def consultar_historico_dia(data_busca):
    """Retorna todos os lançamentos (fixos e extras) de uma data específica."""
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT id, nome, data, taxa, entregas, km_total, diaria, total, tipo
        FROM fechamentos
        WHERE data = ?
        ORDER BY tipo ASC, nome ASC
    """, (data_busca,))
    resultados = cursor.fetchall()
    conn.close()
    return resultados


def consultar_semanal_fixos(data_inicio_str, data_fim_str):
    """
    Filtra os registros dos motoboys fixos entre duas datas (DD-MM-AAAA),
    tratando corretamente a virada de mês/ano.
    """
    dt_inicio = datetime.strptime(data_inicio_str, "%d-%m-%Y")
    dt_fim = datetime.strptime(data_fim_str, "%d-%m-%Y")

    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT id, nome, data, taxa, entregas, km_total, diaria, total, tipo
        FROM fechamentos
        WHERE tipo = 'fixo'
    """)
    todos_fixos = cursor.fetchall()
    conn.close()

    filtrados = []
    for reg in todos_fixos:
        try:
            dt_reg = datetime.strptime(reg[2], "%d-%m-%Y")
            if dt_inicio <= dt_reg <= dt_fim:
                filtrados.append(reg)
        except ValueError:
            continue

    # Ordena por data cronológica e depois por nome
    filtrados.sort(key=lambda r: (datetime.strptime(r[2], "%d-%m-%Y"), r[1]))
    return filtrados
