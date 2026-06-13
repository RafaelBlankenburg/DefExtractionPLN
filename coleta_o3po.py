import pandas as pd
from ddgs import DDGS
import trafilatura
import time
import random

# LISTA EXPANDIDA O3PO - Organizada para capturar definições técnicas
termos_o3po = [
    # Subsea (Sistema Submarino)
    "Xmas Tree oil well definition",
    "Subsea Manifold function",
    "PLET Pipeline End Termination",
    "Subsea Umbilical cable",
    "Wellhead system offshore",
    
    # Elevação e Escoamento
    "Gas Lift valve operation",
    "ESP Electrical Submersible Pump petroleum",
    "Production Riser types",
    "Flowline offshore engineering",
    
    # Unidades e Processamento
    "FPSO vessel operation",
    "Three-phase separator oil and gas",
    "Slug catcher function",
    "Flare system offshore",
    
    # Segurança e Controle
    "BOP Blowout Preventer function",
    "SSSV Surface Controlled Subsurface Safety Valve",
    "Emergency Shutdown Valve ESDV"
]

def iniciar_extracao_completa():
    base_final = []
    
    # Rotação de User-Agents para dificultar o bloqueio
    user_agents = [
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
    ]

    with DDGS() as ddgs:
        for termo in termos_o3po:
            print(f"\n🔎 Pesquisando: {termo}")
            try:
                # Busca 8 resultados para cada termo para garantir volume
                results = list(ddgs.text(termo, max_results=8))
                
                if not results:
                    print(f"  ⚠️ O buscador não retornou URLs para '{termo}'.")
                    continue

                for r in results:
                    url = r['href']
                    print(f"  📄 Lendo: {url[:60]}...")
                    
                    # Configuração de download
                    downloaded = trafilatura.fetch_url(url)
                    
                    if downloaded:
                        # Extração focada no conteúdo textual
                        content = trafilatura.extract(downloaded)
                        if content:
                            paragrafos = [p.strip() for p in content.split('\n') if len(p) > 65]
                            
                            # Filtro de palavra-chave (pega a primeira palavra técnica do termo)
                            keyword = termo.split()[0].lower()
                            for p in paragrafos:
                                if keyword in p.lower():
                                    base_final.append({
                                        "termo": termo,
                                        "texto": p,
                                        "url": url
                                    })
                    
                    # PAUSA CRÍTICA: 6 a 12 segundos entre sites para evitar novo bloqueio
                    time.sleep(random.uniform(6, 12))
                    
            except Exception as e:
                print(f"  💥 Erro no termo {termo}: {e}")
                time.sleep(30) # Pausa longa se houver erro de rede

    return pd.DataFrame(base_final)

if __name__ == "__main__":
    print("🚀 Iniciando a Grande Coleta O3PO...")
    df_final = iniciar_extracao_completa()
    
    if not df_final.empty:
        # Limpeza final de duplicatas
        df_final = df_final.drop_duplicates(subset=['texto']).reset_index(drop=True)
        
        # Salvando o dataset bruto
        df_final.to_csv('base_para_anotacao.csv', index=False, encoding='utf-8-sig')
        print(f"\n✨ SUCESSO! Dataset gerado com {len(df_final)} frases.")
        print("Arquivo 'base_para_anotacao.csv' pronto para o Ground Truth.")
    else:
        print("\n💔 O processo terminou, mas o arquivo está vazio. Tente mudar para o 4G.")