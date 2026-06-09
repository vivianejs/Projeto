# Projeto
# ⚖️ Guardião LGPD: Assistente Inteligente de Compliance Regulatório

> Um assistente especialista baseado em IA Generativa projetado para responder a dúvidas complexas sobre a Lei Geral de Proteção de Dados (Lei nº 13.709/2018), eliminando alucinações por meio de RAG (Geração Aumentada por Recuperação) e consultas determinísticas.

[!--- COMPONENTES DA DUPLA ---]
**Desenvolvido por:** Viviane e [Nome do Integrante 2]
**Live Demo:** [COLE AQUI A URL DO SEU STREAMLIT CLOUD DEPOIS DE SUBIR]

---

## 📑 Problem Statement

1. **Qual problema resolve?** Organizações enfrentam sérias dificuldades para interpretar e aplicar as diretrizes da LGPD devido à complexidade jurídica do texto e ao alto custo de consultorias especializadas tradicionais.
2. **Para quem?** Profissionais de privacidade, encarregados de dados (DPOs), desenvolvedores de software e gestores de segurança da informação.
3. **Por que LLM + RAG + Tool-use?** Modelos de linguagem genéricos costumam alucinar (inventar artigos ou prazos inexistentes) ao lidar com legislações. A arquitetura **RAG** garante que as respostas sejam extraídas unicamente do corpus oficial (PDFs da lei indexados), enquanto o **Tool-use (Function Calling)** faz chamadas determinísticas na base para citar artigos fundamentais na íntegra, com precisão cirúrgica de 100%.

---

## 🏗️ Arquitetura e Estratégia de Redução de Custo

A aplicação implementa um pipeline inteligente projetado para otimizar os custos de infraestrutura e tokens da API da seguinte forma:

```mermaid
flowchart TD
    A[Usuário] --> B[Interface Streamlit]
    B --> C{1. Exact Cache?}
    C -->|Hit - 0 tokens| D[Resposta Rápida]
    C -->|Miss| E{2. Semantic Cache?}
    E -->|Hit - 0 tokens| D
    E -->|Miss| F[3. Model Routing Heurístico]
    F -->|Query Curta/Simples| G[Modelo Barato: gemini-2.5-flash-lite]
    F -->|Query Complexa/Exploratória| H[Modelo Premium: gemini-2.5-pro]
    G --> I[Geração da Resposta]
    H --> J[Orquestração RAG + Tool-use]
    J --> I
    I --> D
