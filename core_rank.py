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

# ID do time (ex: ONIC = 21287)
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
    "with": "teams"
}

def fetch_matches():
    """Busca partidas da API BO3.gg"""
    print("📡 Buscando partidas da API BO3.gg...")
    response = requests.get(BASE_URL, params=params)
    
    try:
        # A API retorna um dicionário com a chave 'results' contendo a lista de partidas
        response_data = response.json()
        
        # Verificar se a resposta tem a chave 'results' e se é uma lista
        if 'results' not in response_data or not isinstance(response_data['results'], list):
            print("❌ Formato de resposta inesperado da API.")
            print("Tipo da resposta:", type(response_data))
            print("Chaves disponíveis:", list(response_data.keys()))
            print("Amostra da resposta:", str(response_data)[:500])
            return None
            
        matches = response_data['results']
            
        print(f"✅ {len(matches)} partidas obtidas com sucesso!")
        
        # Debug: Mostrar informações sobre as primeiras partidas
        if matches:
            print("\nPrimeiras 3 partidas:")
            for i, match in enumerate(matches[:3], 1):
                print(f"\nPartida {i}:")
                print(f"ID: {match.get('id')}")
                
                # Extrair informações dos times
                team1_id = match.get('team1_id')
                team2_id = match.get('team2_id')
                winner_id = match.get('winner_team_id')
                team1_score = match.get('team1_score', '?')
                team2_score = match.get('team2_score', '?')
                
                print(f"Times: Time {team1_id} vs Time {team2_id}")
                print(f"Vencedor: Time {winner_id if winner_id else 'Indefinido'}")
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
            # Extrair informações dos times diretamente do objeto da partida
            team1_id = match.get('team1_id')
            team2_id = match.get('team2_id')
            winner_team_id = match.get('winner_team_id')
            
            # Obter os nomes dos times
            team1_name = f"Time {team1_id}"
            team2_name = f"Time {team2_id}"
            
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
            else:
                winner, loser = team2_name, team1_name
                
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
                      match_id=match.get('id'))
                      
            # Debug: Mostrar a partida processada
            print(f"Processada: {loser} {team1_score}-{team2_score} {winner}")
                      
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

def save_ranking(df, filename="ranking_esports.csv"):
    """Salva o ranking em um arquivo CSV"""
    if df is None or df.empty:
        print("❌ Nenhum dado para salvar")
        return
        
    try:
        df.to_csv(filename, index=False, encoding="utf-8-sig")
        print(f"\n💾 Ranking salvo em '{filename}'")
    except Exception as e:
        print(f"❌ Erro ao salvar o ranking: {e}")

def display_top_teams(df, top_n=10):
    """Exibe os times mais bem classificados"""
    if df is None or df.empty:
        print("❌ Nenhum dado para exibir")
        return
        
    print(f"\nTOP {top_n} Times:")
    print(df.head(top_n).to_string(index=False))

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
        # 4. Exibir resultados
        display_top_teams(ranking_df, top_n=10)
        
        # 5. Salvar resultados
        save_ranking(ranking_df)
    
    print("\n✅ Análise concluída!")

