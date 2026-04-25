import pandas as pd
import mysql.connector

# CONFIGURAÇÃO
DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "25117195",
    "database": "ETL"
}

XLSX_PATH = r"C:\Users\victo\terraform\produtos_gold-_7_.xlsx"


# EXTRAÇÃO
def extract():
    df = pd.read_excel(XLSX_PATH)
    print("Dados carregados do XLSX")
    return df


# TRANSFORMAÇÃO
def transform(df):
    df.columns = [col.strip().lower() for col in df.columns]

    print("Colunas encontradas:", df.columns)

    # garantir colunas
    colunas_esperadas = [
        "produto", "marca", "nome_completo",
        "categoria", "tipo_cabelo", "problema", "tratamento"
    ]

    for col in colunas_esperadas:
        if col not in df.columns:
            df[col] = ""

    # mapear nomes
    df.rename(columns={
        "produto": "nome"
    }, inplace=True)

    # colunas finais na ordem do banco
    df = df[
        ["nome", "marca", "nome_completo",
         "categoria", "tipo_cabelo", "problema", "tratamento"]
    ]

    # limpeza
    df = df.apply(lambda x: x.str.strip() if x.dtype == "object" else x)
    df.fillna("", inplace=True)

    print("Dados transformados")
    return df


# LOAD
def load(df):
    conn = mysql.connector.connect(**DB_CONFIG)
    cursor = conn.cursor()

    sql = """
    INSERT INTO produtos 
    (produto, marca, nome, categoria, tipo_cabelo, problema, tratamento)
    VALUES (%s, %s, %s, %s, %s, %s, %s)
    """

    dados = df.values.tolist()

    cursor.executemany(sql, dados)
    conn.commit()

    print(f"{cursor.rowcount} registros inseridos com sucesso!")

    cursor.close()
    conn.close()


# PIPELINE
def run_etl():
    df = extract()
    df = transform(df)
    load(df)


if __name__ == "__main__":
    run_etl()