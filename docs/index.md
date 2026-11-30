# F1 Dashboard — Documentação Oficial

Bem-vindo à documentação técnica do **F1 Dashboard**, uma aplicação analítica e interativa em **Streamlit** que consome a API aberta **OpenF1** para consultar, processar e exibir as **5 voltas mais rápidas por circuito e sessão** da Fórmula 1.

---

## 🎯 Objetivo do Projeto

Fornecer aos entusiastas e analistas de automobilismo uma interface fluida e intuitiva para consultar telemetria e cronometragem oficial, apresentando:
- Ranking das 5 voltas mais rápidas da sessão com delta de tempo (*gap*) para o líder.
- Segmentação dos tempos nos 3 setores do circuito (`S1`, `S2`, `S3`).
- Velocidade aferida no radar de velocidade (*Speed Trap*).
- Identificação visual dos pilotos e cores oficiais das escuderias.

---

## 🚀 Tecnologias e Padrões

O projeto segue rigorosos padrões de engenharia de software baseados na especificação do projeto:

- **Linguagem:** Python 3.14 (fixado com `.python-version`)
- **Gerenciador de Dependências:** Poetry com ambiente virtual isolado (`.venv`)
- **Qualidade de Código:** Ruff (Linter e Formatador único)
- **Testes Automatizados:** Pytest com medição de cobertura mínima de 50% via `pytest-cov`
- **Validação de Dados:** Pydantic v2 para tipagem e validação estrita dos payloads JSON
- **Camada Visual:** Streamlit com componentes customizados
- **Documentação:** MkDocs Material

---

## 🧭 Navegação da Documentação

- [Arquitetura do Sistema](arquitetura.md): Estrutura em camadas, desacoplamento e fluxo de dados.
- [Guia da API OpenF1](api_openf1.md): Endpoints consumidos, parâmetros e boas práticas de requisição.
- [Guia de Desenvolvimento](desenvolvimento.md): Instruções de instalação, execução do linter, testes e comandos do dia a dia.
