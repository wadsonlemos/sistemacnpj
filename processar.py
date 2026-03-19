import os
import zipfile
import csv
import sqlite3
import glob

# Configurações
ZIP_DIR = '../Arquivos CNPJ' # Onde estão os zips
DB_PATH = 'cnpj.db'
UFS_DESEJADAS = {'GO', 'DF', 'TO', 'SE', 'AL', 'RN', 'PA'}

def obter_categoria_por_cnae(cnae_str):
    if not cnae_str or not cnae_str.isdigit():
        return 'OUTROS'
    divisao = int(cnae_str[:2])
    if 5 <= divisao <= 39:
        return 'INDUSTRIA'
    elif 45 <= divisao <= 47:
        return 'COMERCIO'
    elif 41 <= divisao <= 43:
        return 'CONSTRUCAO'
    elif divisao <= 3:
        return 'AGROPECUARIA'
    else:
        return 'SERVICOS'

def init_db():
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE empresa (
            cnpj TEXT PRIMARY KEY,
            nome_fantasia TEXT,
            uf TEXT,
            cnae TEXT,
            categoria TEXT
        )
    ''')
    conn.commit()
    return conn

def processar_estabelecimentos(conn):
    padrao = os.path.join(ZIP_DIR, 'Estabelecimentos*.zip')
    arquivos = glob.glob(padrao)
    c = conn.cursor()
    
    total_inseridos = 0
    buffer = []
    
    print(f"Encontrados {len(arquivos)} arquivos de estabelecimentos.")
    for arquivo_zip in arquivos:
        print(f"Processando {arquivo_zip}...")
        try:
            with zipfile.ZipFile(arquivo_zip, 'r') as zf:
                # O zip de dados abertos geralmente tem um unico arquivo com o mesmo nome (ou similar)
                nome_interno = zf.namelist()[0]
                with zf.open(nome_interno, 'r') as f:
                    # Ler como string. Arquivos da Receita usam ISO-8859-1 / cp1252
                    import io
                    text_stream = io.TextIOWrapper(f, encoding='latin1')
                    reader = csv.reader(text_stream, delimiter=';', quotechar='"')
                    
                    for row in reader:
                        if len(row) < 20: 
                            continue
                        
                        situacao_cadastral = row[5]
                        if situacao_cadastral != '02': # 02 = Ativa
                            continue
                        
                        uf = row[19].upper()
                        if uf not in UFS_DESEJADAS:
                            continue
                        
                        cnpj_basico = row[0]
                        cnpj_ordem = row[1]
                        cnpj_dv = row[2]
                        cnpj = f"{cnpj_basico}{cnpj_ordem}{cnpj_dv}"
                        
                        nome_fantasia = row[4]
                        cnae_principal = row[11]
                        
                        categoria = obter_categoria_por_cnae(cnae_principal)
                        
                        buffer.append((cnpj, nome_fantasia, uf, cnae_principal, categoria))
                        
                        if len(buffer) >= 5000:
                            c.executemany("INSERT OR IGNORE INTO empresa (cnpj, nome_fantasia, uf, cnae, categoria) VALUES (?, ?, ?, ?, ?)", buffer)
                            total_inseridos += len(buffer)
                            buffer = []
        except Exception as e:
            print(f"Erro ao processar {arquivo_zip}: {e}")
            
    # Inserir o restante
    if buffer:
        c.executemany("INSERT OR IGNORE INTO empresa (cnpj, nome_fantasia, uf, cnae, categoria) VALUES (?, ?, ?, ?, ?)", buffer)
        total_inseridos += len(buffer)
    
    conn.commit()
    
    # Criar índices para busca rápida
    print("Criando índices...")
    c.execute("CREATE INDEX idx_uf ON empresa(uf);")
    c.execute("CREATE INDEX idx_categoria ON empresa(categoria);")
    conn.commit()
    
    print(f"Processamento concluído. {total_inseridos} registros inseridos.")


if __name__ == '__main__':
    print("Iniciando banco de dados...")
    conn = init_db()
    processar_estabelecimentos(conn)
    conn.close()
