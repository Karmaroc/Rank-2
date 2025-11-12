# Análise de Ranking de Times de eSports

Este projeto realiza a análise de desempenho de times de eSports utilizando o algoritmo PageRank, baseado nos resultados de partidas obtidas da API do BO3.gg.

## 🚀 Funcionalidades

- Coleta de dados de partidas através da API do BO3.gg
- Cálculo de ranking utilizando o algoritmo PageRank
- Geração de relatórios em CSV
- Suporte a múltiplos jogos (através do parâmetro `DISCIPLINE_ID`)

## 📋 Pré-requisitos

- Python 3.8+
- Conta no GitHub (para clonar e enviar atualizações)

## 🛠️ Instalação

1. Clone o repositório:
   ```bash
   git clone https://github.com/seu-usuario/Rank.git
   cd Rank
   ```

2. Crie e ative um ambiente virtual (recomendado):
   ```bash
   python -m venv .venv
   .venv\Scripts\activate  # Windows
   ```

3. Instale as dependências:
   ```bash
   pip install -r requirements.txt
   ```

## 🚦 Como usar

1. Configure as variáveis no arquivo `core_rank.py` conforme necessário:
   - `TEAM_ID`: ID do time principal para análise
   - `DISCIPLINE_ID`: ID do jogo (ex: 8 para Mobile Legends)
   - `params`: Parâmetros adicionais da API

2. Execute o script:
   ```bash
   python core_rank.py
   ```

3. Os resultados serão salvos em:
   - `ranking_esports_completo.csv`: Ranking completo
   - `ranking_esports_top10.csv`: Apenas os 10 melhores times

## 📊 Saída

O script gera dois arquivos CSV:

1. `ranking_esports_completo.csv`: Contém o ranking completo de todos os times analisados
2. `ranking_esports_top10.csv`: Contém apenas os 10 melhores times

Cada arquivo contém as seguintes colunas:
- `Time`: Nome do time
- `Score`: Pontuação calculada pelo PageRank (0 a 1)

## 🤝 Contribuição

1. Faça um Fork do projeto
2. Crie uma Branch para sua Feature (`git checkout -b feature/FeatureIncrivel`)
3. Adicione suas mudanças (`git add .`)
4. Comite suas mudanças (`git commit -m 'Adicionando uma Feature incrível!`)
5. Faça o Push da Branch (`git push origin feature/FeatureIncrivel`)
6. Abra um Pull Request

## 📄 Licença

Este projeto está sob a licença MIT - veja o arquivo [LICENSE](LICENSE) para detalhes.

## 🙏 Agradecimentos

- [BO3.gg](https://bo3.gg) pela disponibilização da API
- Desenvolvedores das bibliotecas Python utilizadas

---

Desenvolvido com ❤️ por [Seu Nome] - [@seu-usuario](https://github.com/seu-usuario)
