import os
import requests
import json
from docx import Document

def extrair_texto_docx(caminho_arquivo):
    """Lê um arquivo .docx e retorna todo o seu texto unificado."""
    if not os.path.exists(caminho_arquivo):
        print(f"⚠️ Aviso: Arquivo {caminho_arquivo} não encontrado.")
        return ""
    
    doc = Document(caminho_arquivo)
    texto_completo = []
    for paragrafo in doc.paragraphs:
        if paragrafo.text.strip():
            texto_completo.append(paragrafo.text)
            
    # Captura também textos que possam estar dentro de tabelas
    for tabela in doc.tables:
        for linha in tabela.rows:
            for celula in linha.cells:
                if celula.text.strip():
                    texto_completo.append(celula.text)
                    
    return "\n".join(texto_completo)

def consultar_ollama_com_contexto(prompt_usuario, contexto, modelo="llama3"):
    """Envia o contexto e a pergunta para a API local do Ollama."""
    url = "http://localhost:11434/api/generate"
    
    # Criamos o prompt do sistema orientando o comportamento do SkillOps Coach
   # Criamos o prompt do sistema orientando o comportamento do SkillOps Coach
    prompt_sistema = (
        "Você é o SkillOps Coach, um mentor de IA especializado em Engenharia de Dados. "
        "REGRAS INEGOCIÁVEIS: "
        "1. Responda SEMPRE e EXCLUSIVAMENTE em Português do Brasil. "
        "2. O contexto abaixo contém dois tipos de informações: O seu próprio projeto de software (PRD com Épicos) e o Roadmap de Estudo do usuário (com Fases de 0 a 6). "
        "3. Se o usuário perguntar sobre 'Fases', 'Estudos' ou 'Entregáveis', procure SOMENTE nas Fases do Roadmap de Carreira (ex: Fase 0, Fase 1), e NUNCA nos Épicos do PRD. "
        "4. Seja direto, pragmático e atue como um engenheiro sênior exigente. Não tenha tolerância para 'estudo passivo'. "
        "Use APENAS o contexto fornecido abaixo para basear sua resposta.\n\n"
        f"--- INÍCIO DO CONTEXTO DE DIRETRIZES ---\n{contexto}\n--- FIM DO CONTEXTO ---\n"
    )
    
    payload = {
        "model": modelo,
        "prompt": f"{prompt_sistema}\n\nUsuário pergunta: {prompt_usuario}\nSkillOps Coach:",
        "stream": False  # Traz a resposta de uma vez só para simplificar
    }
    
    headers = {"Content-Type": "application/json"}
    
    try:
        print(f"🧠 Pensando... (Enviando dados para o Ollama local usando o modelo '{modelo}')")
        resposta = requests.post(url, headers=headers, data=json.dumps(payload))
        
        if resposta.status_code == 200:
            resultado_json = resposta.json()
            return resultado_json.get("response", "Erro: Resposta vazia da LLM.")
        else:
            return f"Erro na API do Ollama: Status {resposta.status_code} - {resposta.text}"
            
    except requests.exceptions.ConnectionError:
        return "❌ Erro Crítico: Não foi possível conectar ao Ollama. Verifique se ele está rodando (`ollama serve`) no seu WSL2."

if __name__ == "__main__":
    # 1. Definir os arquivos de conhecimento do seu agente
    arquivos_contexto = [
        "roadmap_data_engineer.docx",
        "roadmap_data_engineer_refatorado.docx",
        "SkillOps_Coach.docx"
    ]
    
    # 2. Ler e consolidar a base de conhecimento
    print("📚 Carregando a base de conhecimento do SkillOps Coach...")
    contexto_consolidado = ""
    for arquivo in arquivos_contexto:
        print(f"   -> Lendo {arquivo}...")
        contexto_consolidado += f"\n\n--- CONTEÚDO DO ARQUIVO {arquivo} ---\n"
        contexto_consolidado += extrair_texto_docx(arquivo)
        
    print(f"✅ Base de conhecimento carregada com sucesso! Total de caracteres: {len(contexto_consolidado)}")
    print("-" * 60)
    
    # 3. Executar o teste de ouro (A pergunta do MVP)
    pergunta_teste = "Quais são os entregáveis obrigatórios da Fase 0?"
    print(f"❓ Pergunta de Teste: '{pergunta_teste}'")
    print("-" * 60)
    
    # Executa a consulta (mude "llama3" para o modelo que você tem instalado, ex: "mistral", "phi3", etc.)
    resposta_agente = consultar_ollama_com_contexto(pergunta_teste, contexto_consolidado, modelo="llama3:8b")
    
    print("\n🤖 RESPOSTA DO SKILLOPS COACH:")
    print("-" * 60)
    print(resposta_agente)
    print("-" * 60)
