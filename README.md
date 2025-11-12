# 🎮 Rank de Times de eSports

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

Este projeto implementa um sistema avançado de ranking para times de eSports, utilizando o algoritmo PageRank do NetworkX. O sistema coleta dados de partidas de uma API, constrói um grafo direcionado de vitórias/derrotas e calcula a classificação dos times com base em seu desempenho e força dos adversários.

## ✨ Recursos

- Coleta automática de dados de partidas via API
- Construção de grafo de relacionamentos entre times
- Cálculo de ranking usando PageRank personalizado
- Exibição detalhada de estatísticas
- Exportação para CSV
- Suporte a cache de nomes de times

## 📋 Pré-requisitos

- Python 3.8+
- pip (gerenciador de pacotes do Python)
- Acesso à internet (para requisições à API)

## 🚀 Instalação Rápida

1. Clone o repositório:
   ```bash
   git clone https://github.com/Karmaroc/Rank.git
   cd Rank
   ```

2. Crie e ative um ambiente virtual (recomendado):
   ```bash
   # Windows
   python -m venv .venv
   .venv\Scripts\activate
   
   # Linux/MacOS
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. Instale as dependências:
   ```bash
   pip install -r requirements.txt
   ```

## 🎯 Como Usar

1. Execute o script principal:
   ```bash
   python core_rank.py
   ```

2. O script irá:
   - Coletar dados de partidas da API do bo3.gg
   - Construir o grafo de relacionamentos entre times
   - Calcular o ranking usando PageRank
   - Exibir a classificação completa no console
   - Salvar os resultados em `ranking_teams.csv`

## 📊 Exemplo de Saída

```
🏆 CLASSIFICAÇÃO COMPLETA DOS TIMES 🏆
================================================================================
#    TIME                                     ID          PONTUAÇÃO
----------------------------------------------------------------------
1    Time 21241                               21241          100.00
2    Geek Fam                                 21264           92.59
3    ONIC Esports                             21287           44.35
4    EVOS Icon                                21175           44.13
5    Time 21238                               21238           38.38
...

📊 ESTATÍSTICAS
--------------------------------------------------------------------------------
Total de times: 66
Maior pontuação: 100.00
Menor pontuação: 1.86
Média de pontuação: 10.87
```

## 🛠️ Estrutura do Projeto

- `core_rank.py`: Script principal com a lógica de ranking
- `requirements.txt`: Dependências do projeto
- `ranking_teams.csv`: Ranking completo gerado
- `.venv/`: Ambiente virtual (não versionado)

## 🔧 Personalização

Você pode personalizar o comportamento do script modificando as seguintes constantes em `core_rank.py`:

- `START_TEAM_ID`: ID do time inicial para busca (padrão: ONIC Esports)
- `DISCIPLINE_ID`: ID da modalidade esportiva (padrão: 8 para Mobile Legends)
- `MAX_DEPTH`: Profundidade máxima de busca de partidas (padrão: 1)

## 🤝 Como Contribuir

1. Faça um Fork do projeto
2. Crie uma Branch para sua Feature (`git checkout -b feature/NovaFeature`)
3. Adicione suas mudanças (`git add .`)
4. Comite suas mudanças (`git commit -m 'Adiciona nova funcionalidade'`)
5. Faça o Push da Branch (`git push origin feature/NovaFeature`)
6. Abra um Pull Request

## 📄 Licença

Distribuído sob a licença MIT. Veja `LICENSE` para mais informações.

## ✉️ Contato

Vitor - [@seu_twitter](https://twitter.com/seu_twitter) - seu.email@exemplo.com

Link do Projeto: [https://github.com/Karmaroc/Rank](https://github.com/Karmaroc/Rank)
