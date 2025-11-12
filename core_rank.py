# ===============================================
# Ranking PageRank de times via API BO3.gg
# Autor: Vitor Manoel
# ===============================================

import requests
import pandas as pd
import networkx as nx
import time
from collections import defaultdict

# ===============================================
# 1️⃣ CONFIGURAÇÕES INICIAIS
# ===============================================

BASE_URL = "https://api.bo3.gg/api/v1/matches"
TEAMS_CACHE = {}

# Dicionário de nomes de times conhecidos
TEAM_NAMES = {
    '21287': 'ONIC Esports',
    '21249': 'Alter Ego',
    '21361': 'Bigetron Alpha',
    '21247': 'Aura Fire',
    '21171': 'EVOS Legends',
    '21244': 'RRQ Hoshi',
    '21264': 'Geek Fam',
    '21159': 'Aura Esports ID',
    '21175': 'EVOS Icon',
    '21185': 'BTR Esports',
}

# Time inicial para começar a busca
START_TEAM_ID = "21287"  # ONIC
DISCIPLINE_ID = "8"  # Mobile Legends

# ===============================================
# 2️⃣ FUNÇÕES AUXILIARES
# ===============================================

def get_team_name(team_id):
    """Obtém o nome do time a partir do ID"""
    if not team_id:
        return "Time Desconhecido"
    return TEAM_NAMES.get(str(team_id), f"Time {team_id}")

def fetch_team_matches(team_id, limit=40):
    """Busca partidas de um time específico"""
    params = {
        "page[offset]": 0,
        "page[limit]": limit,
        "sort": "-start_date",
        "filter[matches.status][in]": "finished,defwin",
        "filter[matches.team_ids][overlap]": team_id,
        "filter[matches.discipline_id][eq]": DISCIPLINE_ID,
        "include": "teams"
    }
    
    try:
        print(f"🔍 Buscando partidas para o time {get_team_name(team_id)} (ID: {team_id})")
        print(f"📡 URL: {BASE_URL}")
        print(f"📋 Parâmetros: {params}")
        
        response = requests.get(BASE_URL, params=params)
        print(f"📡 Status Code: {response.status_code}")
        
        # Log response headers for debugging
        print(f"📋 Cabeçalhos da resposta: {response.headers}")
        
        data = response.json()
        
        # Debug: Print first 500 chars of response
        print(f"📥 Resposta (primeiros 500 caracteres): {str(data)[:500]}...")
        
        if 'results' not in data:
            print(f"⚠️ Resposta inesperada da API. Chaves disponíveis: {list(data.keys())}")
            return []
            
        matches = data['results']
        print(f"✅ Encontradas {len(matches)} partidas para o time {get_team_name(team_id)}")
        return matches
        
    except Exception as e:
        print(f"❌ Erro ao buscar partidas do time {team_id}:")
        print(f"   Tipo do erro: {type(e).__name__}")
        print(f"   Mensagem: {str(e)}")
        if 'response' in locals():
            print(f"   Conteúdo da resposta: {response.text[:500]}...")
        return []

def process_match(match_data):
    """Processa os dados de uma partida e retorna informações estruturadas"""
    if not match_data:
        print("⚠️ Dados da partida vazios")
        return None
    
    try:
        # Debug: Log the match data structure
        print(f"\n📝 Processando partida ID: {match_data.get('id')}")
        
        # Extrair informações básicas da partida
        match_id = str(match_data.get('id', ''))
        team1_id = str(match_data.get('team1_id', ''))
        team2_id = str(match_data.get('team2_id', ''))
        winner_team_id = str(match_data.get('winner_team_id', ''))
        
        # Verificar se temos os dados necessários
        if not all([team1_id, team2_id, winner_team_id]):
            print(f"⚠️ Dados incompletos na partida {match_id}")
            return None
            
        # Obter pontuações
        team1_score = int(match_data.get('team1_score', 0))
        team2_score = int(match_data.get('team2_score', 0))
        
        # Determinar vencedor se não estiver definido
        if winner_team_id == 'None' or winner_team_id == '':
            if team1_score > team2_score:
                winner_team_id = team1_id
            elif team2_score > team1_score:
                winner_team_id = team2_id
            else:
                print(f"⚠️ Empate na partida {match_id}")
                return None
        
        # Verificar se o vencedor é um dos times da partida
        if winner_team_id not in [team1_id, team2_id]:
            print(f"⚠️ ID do time vencedor inválido na partida {match_id}")
            return None
            
        # Verificar se o perdedor é o outro time
        loser_team_id = team2_id if winner_team_id == team1_id else team1_id
        
        result = {
            'id': match_id,
            'team1_id': team1_id,
            'team1_score': team1_score,
            'team2_id': team2_id,
            'team2_score': team2_score,
            'winner_team_id': winner_team_id,
            'loser_team_id': loser_team_id,
            'start_date': match_data.get('start_date', '')
        }
        
        print(f"✅ Partida processada: {get_team_name(team1_id)} {team1_score}-{team2_score} {get_team_name(team2_id)}")
        print(f"   Vencedor: {get_team_name(winner_team_id)}")
        return result
        
    except Exception as e:
        print(f"❌ Erro ao processar partida {match_data.get('id', 'desconhecido')}:")
        print(f"   Tipo do erro: {type(e).__name__}")
        print(f"   Mensagem: {str(e)}")
        import traceback
        traceback.print_exc()
        return None

# ===============================================
# 3️⃣ CONSTRUÇÃO DO GRAFO
# ===============================================

def build_team_graph(start_team_id, max_depth=1):
    """Constrói um grafo de vitórias/derrotas a partir de um time inicial"""
    print(f"🏁 Construindo grafo a partir de {get_team_name(start_team_id)} (profundidade: {max_depth})")
    
    G = nx.DiGraph()
    visited_teams = set()
    queue = [(start_team_id, 0)]  # (team_id, depth)
    total_matches = 0
    
    while queue:
        current_team, depth = queue.pop(0)
        current_team = str(current_team)  # Garantir que o ID seja string
        
        if current_team in visited_teams:
            continue
            
        print(f"\n🔍 Analisando time {get_team_name(current_team)} (profundidade {depth})")
        visited_teams.add(current_team)
            
        # Buscar partidas do time atual
        matches_data = fetch_team_matches(current_team)
        
        for match_data in matches_data:
            match = process_match(match_data)
            if not match:
                continue
                
            total_matches += 1
            
            # Adicionar nós (times) ao grafo se não existirem
            team1_id = str(match['team1_id'])
            team2_id = str(match['team2_id'])
            winner_id = str(match['winner_team_id'])
            
            # Determinar perdedor
            if winner_id == team1_id:
                loser_id = team2_id
            else:
                loser_id = team1_id
            
            # Calcular peso baseado na diferença de placar
            score_diff = abs(match['team1_score'] - match['team2_score'])
            weight = 1.0 + (score_diff * 0.1)  # Peso mínimo de 1.0
            
            # Adicionar aresta do perdedor para o vencedor
            if G.has_edge(loser_id, winner_id):
                # Se a aresta já existe, aumentar o peso
                G[loser_id][winner_id]['weight'] += weight
            else:
                G.add_edge(loser_id, winner_id, weight=weight)
            
            # Adicionar times à fila para análise (se ainda não visitados e dentro da profundidade máxima)
            if depth < max_depth:
                for team_id in [team1_id, team2_id]:
                    if team_id not in visited_teams and team_id not in [t[0] for t in queue]:
                        queue.append((team_id, depth + 1))
                        
    print(f"\n✅ Grafo construído com {len(G.nodes)} times e {total_matches} partidas processadas")
    
    # Adicionar nós isolados para times que não tiveram partidas processadas
    all_teams = set()
    for match in G.edges():
        all_teams.add(match[0])
        all_teams.add(match[1])
    
    for team_id in all_teams:
        if team_id not in G:
            G.add_node(team_id)
    
    return G

# ===============================================
# 4️⃣ CÁLCULO DO RANKING
# ===============================================

def calculate_ranking(graph):
    """Calcula o ranking usando PageRank"""
    if not graph or len(graph) == 0:
        print("❌ Grafo vazio ou inválido")
        return None
        
    print("\n📊 Calculando ranking...")
    
    # Calcular PageRank
    pr = nx.pagerank(graph, alpha=0.85, weight='weight')
    
    # Criar DataFrame com os resultados
    ranking = pd.DataFrame({
        'team_id': pr.keys(),
        'score': pr.values()
    })
    
    # Adicionar nomes dos times
    ranking['team_name'] = ranking['team_id'].apply(get_team_name)
    
    # Ordenar por pontuação
    ranking = ranking.sort_values('score', ascending=False).reset_index(drop=True)
    
    # Normalizar pontuações para facilitar leitura
    ranking['score'] = (ranking['score'] / ranking['score'].max() * 100).round(2)
    
    return ranking[['team_name', 'team_id', 'score']]

def save_ranking(ranking_df, filename="ranking_teams.csv"):
    """Salva o ranking em um arquivo CSV e exibe a classificação completa
    
    Args:
        ranking_df: DataFrame com as colunas 'team_name', 'team_id' e 'score'
        filename: Nome do arquivo para salvar o ranking
    """
    if ranking_df is None or ranking_df.empty:
        print("❌ Nenhum ranking para salvar")
        return None
    
    try:
        # Fazer uma cópia para não modificar o DataFrame original
        df = ranking_df.copy()
        
        # Garantir que as colunas necessárias existam
        if 'team_name' not in df.columns:
            df['team_name'] = df['team_id'].apply(get_team_name)
            
        # Ordenar por pontuação se ainda não estiver ordenado
        if 'score' in df.columns:
            df = df.sort_values('score', ascending=False).reset_index(drop=True)
        
        # Exibir classificação completa
        print("\n🏆 CLASSIFICAÇÃO COMPLETA DOS TIMES 🏆")
        print("=" * 80)
        print(f"{'#':<4} {'TIME':<30} {'ID':<10} {'PONTUAÇÃO':>10}")
        print("-" * 60)
        
        for idx, row in df.iterrows():
            print(f"{idx+1:<4} {row['team_name']:<30} {row['team_id']:<10} {row['score']:>10.2f}")
            
        print("\n" + "=" * 80)
        print(f"✅ Total de times: {len(df)}")
        
        # Exibir estatísticas
        print("\n📊 ESTATÍSTICAS DO RANKING")
        print("-" * 40)
        print(f"Maior pontuação: {df['score'].max():.2f}")
        print(f"Menor pontuação: {df['score'].min():.2f}")
        print(f"Média de pontuação: {df['score'].mean():.2f}")
        print("\n" + "=" * 80)
        
        return df
        
    except Exception as e:
        print(f"❌ Erro ao salvar o ranking: {e}")
        import traceback
        traceback.print_exc()
        return None

def display_complete_ranking(ranking_df):
    """Exibe a classificação completa dos times com formatação"""
    if ranking_df is None or ranking_df.empty:
        print("❌ Nenhum dado de ranking para exibir")
        return
    
    # Garantir que temos as colunas necessárias
    if 'team_name' not in ranking_df.columns:
        ranking_df['team_name'] = ranking_df['team_id'].apply(get_team_name)
    
    # Ordenar por pontuação
    ranking_df = ranking_df.sort_values('score', ascending=False).reset_index(drop=True)
    
    # Exibir cabeçalho
    print("\n" + "=" * 80)
    print("🏆 CLASSIFICAÇÃO COMPLETA DOS TIMES 🏆".center(80))
    print("=" * 80)
    print(f"{'#':<4} {'TIME':<40} {'ID':<10} {'PONTUAÇÃO':>10}")
    print("-" * 70)
    
    # Exibir cada time
    for idx, row in ranking_df.iterrows():
        print(f"{idx+1:<4} {row['team_name']:<40} {row['team_id']:<10} {row['score']:>10.2f}")
    
    # Estatísticas
    print("\n" + "📊 ESTATÍSTICAS".center(80))
    print("-" * 80)
    print(f"Total de times: {len(ranking_df)}")
    print(f"Maior pontuação: {ranking_df['score'].max():.2f}")
    print(f"Menor pontuação: {ranking_df['score'].min():.2f}")
    print(f"Média de pontuação: {ranking_df['score'].mean():.2f}")
    print("=" * 80 + "\n")

# ===============================================
# 5️⃣ EXECUÇÃO PRINCIPAL
# ===============================================

if __name__ == "__main__":
    print("🚀 Iniciando análise de ranking de times...\n")
    
    # Construir grafo de vitórias/derrotas
    G = build_team_graph(START_TEAM_ID, max_depth=1)
    
    if G and len(G.nodes) > 0:
        # Calcular ranking
        ranking = calculate_ranking(G)
        
        if ranking is not None:
            # Salvar resultados
            output_file = "ranking_teams.csv"
            ranking.to_csv(output_file, index=False, encoding='utf-8-sig')
            
            # Exibir classificação completa
            display_complete_ranking(ranking)
            
            # Exibir também o top 10
            print("\n🏆 TOP 10 TIMES 🏆")
            print("=" * 80)
            print(ranking.head(10).to_string(index=False))
            print("\n" + "=" * 80)
            print(f"\n✅ Análise concluída! Resultados completos salvos em '{output_file}'")
    else:
        print("❌ Não foi possível construir o grafo de partidas. Verifique os logs para mais detalhes.")