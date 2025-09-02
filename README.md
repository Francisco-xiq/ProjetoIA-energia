# ProjetoIA-energia

## Como executar o projeto
1. Crie uma venv:
```
python3 -m venv .venv
```

2. Ative a venv e instale as dependências do projeto:
```
source .venv/bin/activate
pip install -r requirements.txt
```

3. Caso ./data/smartufcg_stats.csv esteja faltando, crie:
```
python3 ./src/make_dataset.py
```