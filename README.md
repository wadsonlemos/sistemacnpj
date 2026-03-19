# Sistema de Filtragem de CNPJ

Um sistema moderno e rápido para filtrar dados abertos de CNPJs (Estabelecimentos e Empresas) por UF e Segmento de atuação, criado com uma interface Web rica (Glassmorphism) e uma API em Python (FastAPI).

## Como funciona?
O banco de dados completo da Receita Federal possui dezenas de gigabytes de dados espalhados em arquivos `.zip`. A arquitetura deste projeto usa uma abordagem de "ETL" local:
1. Você processa os dados gigantes localmente usando `processar.py`.
2. O script extrai as UFs desejadas (GO, DF, TO, SE, AL, RN, PA) e categoriza pela CNAE principal (Indústria, Comércio, etc).
3. O resultado é salvo em um banco de dados **SQLite** muito mais leve e indexado (`cnpj.db`).
4. A API (`api/index.py`) e o Frontend (`public/`) consomem esse banco de dados rápido.

## Como gerar o banco de dados?
1. Certifique-se de ter os arquivos `Estabelecimentos*.zip` baixados da Receita Federal em uma pasta.
2. Altere o caminho `ZIP_DIR` no arquivo `processar.py` para apontar para a sua pasta.
3. Rode na pasta do projeto:
   ```bash
   python processar.py
   ```
   *Nota: Isso pode demorar vários minutos dependendo da sua máquina, pois ele está analisando dezenas de milhões de linhas*.

## Como rodar localmente?
1. Instale as dependências:
   ```bash
   pip install -r requirements.txt
   ```
2. Inicialize o servidor FastAPI:
   ```bash
   uvicorn api.index:app --reload
   ```
3. Abra o arquivo `public/index.html` em seu navegador ou use uma extensão de Live Server (como no VS Code) apontando a interface para a API. (Pela Vercel o roteamento seria automático).

## Deploy na Vercel
Este projeto já possui o `vercel.json` configurado:
- `/api/*` encaminha requisições para o FastAPI (`api/index.py`).
- O Front-end é servido de forma estática da pasta `/public`.

**Importante sobre a Vercel:**
A Vercel tem um limite de **250 MB** para as funções Serverless (e repositórios muito grandes). O banco de dados SQLite (`cnpj.db`), contendo 7 estados do Brasil, poderá facilmente passar de 500 MB. Se isso ocorrer, o deploy falhará!
*Soluções caso o DB fique > 250 MB:*
1. Gerar apenas os dados parciais que caibam no limite da Vercel.
2. Alterar o projeto para usar um banco de dados externo compatível com SQLite/Serverless, como o **Turso** (onde você pode subir o `.db` pra lá e alterar a conexão em `api/index.py`).