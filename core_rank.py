# ===============================================
# Ranking PageRank de times via API BO3.gg
# Autor: Vitor Manoel
# ===============================================

import requests
import pandas as pd
import networkx as nx

# ===============================================
# 1️⃣ CONFIGURAÇÕES INICIAIS
# ===============================================

BASE_URL = "https://api.bo3.gg/api/v1/matches"
TEAMS_CACHE = {}  # Cache para armazenar os nomes dos times

# Dicionário de mapeamento de IDs para nomes de times
TEAM_NAMES = {
    '21287': 'ONIC Esports',
    '21249': 'Alter Ego',
    '21361': 'Bigetron Alpha',
    '21247': 'Aura Fire',
    '21248': 'Aura Esports',
    '21171': 'EVOS Legends',
    '21244': 'RRQ Hoshi',
    '21243': 'RRQ Sena',
    '21246': 'RRQ Akira',
    '21241': 'ONIC Esports ID',
    '21264': 'Geek Fam',
    '21140': 'BTR Esports',
    '21175': 'EVOS Icon',
    '21235': 'GEEK Fam ID',
    '21159': 'Aura Esports ID',
    '21251': 'Bigetron Alpha ID',
    '21160': 'BTR Esports ID',
    '21176': 'EVOS Legends ID',
    '21238': 'ONIC Esports SG',
    '21260': 'Geek Fam ID',
    '21280': 'ONIC Esports TH',
    '21288': 'RRQ Hoshi ID',
    '21283': 'RRQ Sena ID',
    '21286': 'RRQ Akira ID',
    '21285': 'RRQ Hoshi TH',
    '21284': 'RRQ Sena TH'
}

# ID do time principal (ex: ONIC = 21287)
TEAM_ID = "21287"
# ID da disciplina (ex: 8 = Mobile Legends)
DISCIPLINE_ID = "8"

params = {
    "page[offset]": 0,
    "page[limit]": 100,  # pode aumentar até 100
    "sort": "-start_date",
    "filter[matches.status][in]": "finished,defwin",
    "filter[matches.team_ids][overlap]": TEAM_ID,
    "filter[matches.discipline_id][eq]": DISCIPLINE_ID,
    "include": "teams"
}

def get_team_name(team_id):
    """Obtém o nome do time a partir do ID"""
    if not team_id:
        return "Time Desconhecido"
    
    # Converter para string para garantir a compatibilidade
    team_id_str = str(team_id)
    
    # Verifica se já temos o nome do time em cache
    if team_id_str in TEAMS_CACHE:
        return TEAMS_CACHE[team_id_str]
    
    # Verifica se temos o nome no dicionário de mapeamento
    if team_id_str in TEAM_NAMES:
        TEAMS_CACHE[team_id_str] = TEAM_NAMES[team_id_str]
        return TEAM_NAMES[team_id_str]
    
    # Se não tivermos o nome em cache nem no mapeamento, tentamos buscar da API
    try:
        # Buscar informações do time diretamente da API
        team_url = f"https://api.bo3.gg/api/v1/teams/{team_id}"
        response = requests.get(team_url)
        
        if response.status_code == 200:
            team_data = response.json()
            if 'data' in team_data and 'attributes' in team_data['data']:
                team_name = team_data['data']['attributes'].get('name', f'Time {team_id}')
                TEAMS_CACHE[team_id_str] = team_name
                return team_name
    except Exception as e:
        print(f"⚠️ Erro ao buscar nome do time {team_id}: {e}")
    
    # Se não encontrou, retorna o ID como nome
    return f'Time {team_id}'

def fetch_matches():
    """Busca partidas da API BO3.gg"""
    print("📡 Buscando partidas da API BO3.gg...")
    
    try:
        # Primeiro, buscamos as partidas
        matches_response = requests.get(BASE_URL, params=params)
        response_data = matches_response.json()
        
        # Verificar se a resposta tem a chave 'results' e se é uma lista
        if 'results' not in response_data or not isinstance(response_data['results'], list):
            print("❌ Formato de resposta inesperado da API.")
            print("Tipo da resposta:", type(response_data))
            print("Chaves disponíveis:", list(response_data.keys()))
            print("Amostra da resposta:", str(response_data)[:500])
            return None
            
        matches = response_data['results']
        
        # Preencher o cache de nomes de times
        team_ids = set()
        for match in matches:
            team1_id = match.get('team1_id')
            team2_id = match.get('team2_id')
            winner_id = match.get('winner_team_id')
            
            if team1_id:
                team_ids.add(team1_id)
            if team2_id:
                team_ids.add(team2_id)
            if winner_id:
                team_ids.add(winner_id)
        
        # Buscar nomes dos times em lote
        for team_id in team_ids:
            if team_id and team_id not in TEAMS_CACHE:
                get_team_name(team_id)
        
        print(f"✅ {len(matches)} partidas obtidas com sucesso!")
        
        # Mostrar informações sobre as primeiras partidas
        if matches:
            print("\nPrimeiras 3 partidas:")
            for i, match in enumerate(matches[:3], 1):
                print(f"\nPartida {i}:")
                print(f"ID: {match.get('id')}")
                
                team1_id = match.get('team1_id')
                team2_id = match.get('team2_id')
                winner_id = match.get('winner_team_id')
                team1_score = match.get('team1_score', '?')
                team2_score = match.get('team2_score', '?')
                
                # Obter nomes dos times usando a função get_team_name
                team1_name = get_team_name(team1_id)
                team2_name = get_team_name(team2_id)
                winner_name = get_team_name(winner_id) if winner_id else 'Indefinido'
                
                print(f"Times: {team1_name} vs {team2_name}")
                print(f"Vencedor: {winner_name}")
                print(f"Placar: {team1_score}-{team2_score}")
        
        return matches
        
    except Exception as e:
        print(f"❌ Erro ao processar a resposta: {e}")
        print("Status Code:", response.status_code)
        print("Headers:", response.headers)
        print("Resposta bruta:", response.text[:1000])  # Mostra os primeiros 1000 caracteres
        return None

def build_ranking_graph(matches):
    """Constrói um grafo de resultados a partir das partidas"""
    if not matches:
        return None
        
    G = nx.DiGraph()
    
    for match in matches:
        try:
            # Extrair informações dos times
            team1_id = match.get('team1_id')
            team2_id = match.get('team2_id')
            winner_team_id = match.get('winner_team_id')
            
            # Obter os nomes dos times do cache
            team1_name = TEAMS_CACHE.get(team1_id, f'Time {team1_id}')
            team2_name = TEAMS_CACHE.get(team2_id, f'Time {team2_id}')
            
            # Verificar se há times e vencedor
            if not all([team1_id, team2_id, winner_team_id]):
                print(f"⚠️ Partida {match.get('id')} não tem informações completas de times/vencedor")
                continue
                
            # Determinar vencedor e perdedor
            if winner_team_id not in [team1_id, team2_id]:
                print(f"⚠️ ID do vencedor não corresponde a nenhum time na partida {match.get('id')}")
                continue
                
            if winner_team_id == team1_id:
                winner, loser = team1_name, team2_name
                winner_id, loser_id = team1_id, team2_id
            else:
                winner, loser = team2_name, team1_name
                winner_id, loser_id = team2_id, team1_id
            
            # Obter placar
            team1_score = match.get('team1_score', '0')
            team2_score = match.get('team2_score', '0')
            
            # Garantir que os scores são números
            try:
                team1_score = int(team1_score) if str(team1_score).isdigit() else 0
                team2_score = int(team2_score) if str(team2_score).isdigit() else 0
            except (ValueError, TypeError):
                team1_score, team2_score = 0, 0
            
            # Adicionar aresta ao grafo: perdedor -> vencedor
            G.add_edge(loser, winner, 
                      score=f"{team1_score}-{team2_score}",
                      date=match.get('start_date', '').split('T')[0],
                      match_id=match.get('id'),
                      winner_id=winner_id,
                      loser_id=loser_id)
                      
            # Mostrar a partida processada
            print(f"Processada: {loser} {team1_score if winner_id == team1_id else team2_score}-{team2_score if winner_id == team1_id else team1_score} {winner}")
                      
        except Exception as e:
            print(f"⚠️ Erro ao processar partida {match.get('id')}: {e}")
            continue
            
    return G

def calculate_pagerank(graph):
    """Calcula o ranking PageRank a partir do grafo"""
    if not graph or len(graph.nodes()) == 0:
        print("❌ Grafo vazio ou inválido para cálculo do PageRank")
        return None
        
    print(f"\n🏆 Calculando ranking PageRank para {len(graph.nodes())} times...")
    ranking = nx.pagerank(graph, alpha=0.85)
    
    # Converter para DataFrame e ordenar
    df = pd.DataFrame(list(ranking.items()), columns=["Time", "Score"])
    df = df.sort_values("Score", ascending=False).reset_index(drop=True)
    
    return df

def save_ranking(df, top_n=10, filename_base="ranking_esports"):
    """
    Salva o ranking em dois arquivos CSV:
    - Um com o top N times (para exibição rápida)
    - Outro com o ranking completo
    """
    if df is None or df.empty:
        print("❌ Nenhum dado para salvar")
        return
    
    try:
        # Adicionar coluna com o nome do time
        df_export = df.copy()
        df_export['Nome do Time'] = df_export['Time'].apply(lambda x: TEAMS_CACHE.get(int(x.split()[-1]), x))
        
        # Reordenar colunas
        df_export = df_export[['Nome do Time', 'Time', 'Score']]
        
        # Salvar ranking completo
        full_filename = f"{filename_base}_completo.csv"
        df_export.to_csv(full_filename, index=False, encoding="utf-8-sig")
        print(f"💾 Ranking completo salvo em '{full_filename}'")
        
        # Salvar apenas o top N
        if len(df_export) > top_n:
            top_filename = f"{filename_base}_top{top_n}.csv"
            df_export.head(top_n).to_csv(top_filename, index=False, encoding="utf-8-sig")
            print(f"💾 Top {top_n} times salvo em '{top_filename}'")
            
    except Exception as e:
        print(f"❌ Erro ao salvar o ranking: {e}")
        raise

def display_top_teams(df, top_n=10):
    """Exibe os times mais bem classificados"""
    if df is None or df.empty:
        print("❌ Nenhum dado para exibir")
        return
    
    # Obter o maior nome de time para formatação
    max_name_length = 30  # Valor padrão
    
    print(f"\n🏆 TOP {min(top_n, len(df))} Times 🏆")
    print("-" * (max_name_length + 20))
    
    # Exibir o ranking formatado
    for i, (_, row) in enumerate(df.head(top_n).iterrows(), 1):
        team_name = get_team_name(int(row['Time'].split()[-1]))
        # Garantir que o nome não ultrapasse o comprimento máximo
        display_name = (team_name[:max_name_length-3] + '...') if len(team_name) > max_name_length else team_name
        print(f"{i:2d}. {display_name.ljust(max_name_length)} | Pontuação: {row['Score']:.6f}")
    
    print("-" * (max_name_length + 20))

if __name__ == "__main__":
    print("🚀 Iniciando análise de ranking de times...")
    
    # 1. Buscar partidas da API
    print("\n🔍 Buscando partidas...")
    matches = fetch_matches()
    
    if not matches:
        print("❌ Nenhuma partida encontrada. Verifique sua conexão ou parâmetros.")
        exit(1)
    
    # 2. Construir grafo de resultados
    print("\n🔄 Construindo grafo de resultados...")
    G = build_ranking_graph(matches)
    
    if not G or len(G.nodes) == 0:
        print("❌ Não foi possível construir o grafo de partidas")
        exit(1)
    
    # 3. Calcular ranking PageRank
    print(f"\n📊 Calculando ranking para {len(G.nodes)} times...")
    ranking_df = calculate_pagerank(G)
    
    if ranking_df is not None:
        # 4. Exibir resultados (apenas top 10 no console)
        display_top_teams(ranking_df, top_n=10)
        
        # 5. Salvar resultados em arquivos
        save_ranking(ranking_df, top_n=10, filename_base="ranking_esports")
    
    print("\n✅ Análise concluída!")

