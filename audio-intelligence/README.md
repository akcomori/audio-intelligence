# Audio Intelligence 🎙️

Sistema de captura e análise comportamental de áudio que transforma gravações diárias em insights acionáveis sobre pessoas usando análise psicológica multi-dimensional (DISC, MBTI, Enneagram).

## 🎯 Visão Geral

Audio Intelligence processa gravações de áudio longo/contínuo do PLAUD (ou DJI) e gera:

- **Perfis Comportamentais:** DISC, MBTI, Enneagram, padrões cognitivos
- **Insights de Relacionamento:** Como comunicar, conectar e aprofundar com cada pessoa
- **Relatórios Automáticos:** Sumários diários em Markdown
- **Dashboard Visual:** Visualizações e trends
- **Tarefas Acionáveis:** Integração com AIOS task system

## 🚀 Quick Start

### Pré-requisitos

- Python 3.8+
- Node.js 18+
- ~4GB RAM (preferível 8GB para Whisper)

### Instalação

```bash
# 1. Instalar dependências Python
pip install -r requirements.txt

# 2. Instalar dependências Node.js
npm install

# 3. Download do modelo Whisper (base - ~140MB)
python -c "import whisper; whisper.load_model('base')"
```

### Uso Básico

```bash
# Processar áudio
npm run process-audio -- data/audio/raw/seu-audio.m4a

# Ver dashboard
npm run dashboard

# Executar análise comportamental
npm run analyze -- data/profiles/
```

## 📁 Estrutura

```
audio-intelligence/
├── squads/behavioral-analysis/     # Squad AIOS com agentes e tarefas
│   ├── agents/                     # 5 agentes especializados
│   ├── tasks/                      # 8 tarefas de processamento
│   ├── workflows/                  # Pipeline de orquestração
│   ├── schemas/                    # Schemas JSON para validação
│   ├── templates/                  # Templates Markdown/Handlebars
│   ├── data/                       # Knowledge bases (DISC, MBTI, Enneagram)
│   └── scripts/                    # Implementação core
├── data/
│   ├── audio/                      # Arquivos de áudio (raw, segments, archive)
│   ├── transcripts/                # Transcrições JSON/Markdown
│   ├── sessions/                   # Análise por sessão
│   ├── profiles/                   # Perfis de pessoa (YAML/Markdown)
│   ├── reports/                    # Relatórios diários/semanais
│   ├── dashboard/                  # Arquivos do dashboard
│   └── tasks/                      # Tarefas extraídas (YAML)
├── docs/                           # Documentação do projeto
└── tests/                          # Testes e validação
```

## 🔄 Pipeline de 7 Fases

1. **Ingest & Segment:** VAD (Voice Activity Detection) quebra áudio longo em sessões
2. **Transcribe:** Whisper converte áudio em texto com timestamps
3. **Diarize:** Identifica speakers ("Speaker 1, 2, 3...")
4. **Analyze:** Extrai padrões DISC, MBTI, Enneagram, emoções
5. **Profile:** Cria/atualiza perfis de pessoa com histórico
6. **Insights:** Gera recomendações de relacionamento e action items
7. **Export:** Produz múltiplos formatos (profiles, reports, dashboard, tasks)

## 🧠 Análises Comportamentais

### DISC
- **Dominância:** Orientado para resultados, decisivo, rápido
- **Influência:** Orientado para pessoas, entusiasmado, social
- **Estabilidade:** Orientado para apoio, paciente, confiável
- **Conscienciosidade:** Orientado para processos, detalhista, analítico

### MBTI
- Dimensões: Extroversão/Introversão, Intuição/Sensação, Pensamento/Sentimento, Julgamento/Percepção
- 16 tipos de personalidade únicos
- Padrões linguísticos e comportamentais detectados automaticamente

### Enneagram
- 9 tipos principais com 2 asas cada (ex: 8w7)
- Motivações, stressores, padrões de crescimento
- Identificação por padrões de fala e comportamento

## 📊 Dashboard

O dashboard fornece:
- Overview de sessions processadas
- Cards de pessoas com perfis comportamentais
- Timeline de sessões do dia
- Gráficos de trends (DISC, sentimentos, tópicos)
- Action items prioritizados
- Recomendações de comunicação

Acesse em: `npm run dashboard`

## 📝 Formatos de Saída

### Perfil de Pessoa
```yaml
# data/profiles/john-doe/profile.yaml
id: john-doe
name: John Doe
disc:
  dominance: 75
  influence: 55
  primaryStyle: D
mbti:
  type: ENTJ
enneagram:
  primaryType: 8
relationshipInsights:
  howToCommunicate: "Seja direto e focado em resultados..."
  howToConnect: "Discuta desafios estratégicos..."
```

### Relatório Diário
```markdown
# Daily Behavioral Analysis Report
**Date:** 2026-02-03
**Sessions Analyzed:** 6

## Executive Summary
...

## Person Updates
...

## Extracted Tasks
- [ ] Follow up with John on Q2 strategy
- [ ] Send design mockups to Jane
```

## ⚙️ Configuração Avançada

### Modelos Whisper

- `tiny`: 39M - 5x mais rápido, ~90% accuracy
- `base`: 140M - Recomendado (balance speed/quality)
- `small`: 244M - Melhor accuracy, mais lento
- `medium`: 769M - Excelente accuracy, requer GPU

Configure em `squads/behavioral-analysis/squad.yaml`:

```yaml
integration:
  whisper:
    model: base  # Mude conforme necessário
    device: cpu  # ou 'cuda' se tiver GPU NVIDIA
```

### VAD Segmentation

Customize em `scripts/audio-segmenter.py`:

```python
MIN_SILENCE = 2.0  # segundos de silêncio para quebrar sessão
MAX_SEGMENT = 30 * 60  # máximo 30 minutos por segmento
```

## 🔮 Roadmap

### Fase 2 (Próxima)
- Dashboard com gráficos interativos
- Voice fingerprinting (identifica pessoas por voz)
- Notificações de insights críticos

### Fase 3
- Integração com calendário (correlaciona com meetings)
- Sugestões proativas baseadas em AIOS
- Export para CRM

### Fase 4 (B2B)
- API REST
- Multi-tenant
- Integração com Salesforce, HubSpot
- Compliance (GDPR, LGPD)

## 🐛 Troubleshooting

### "Whisper is too slow"
→ Use modelo `tiny` ou `small` em vez de `base`
→ Se tiver GPU NVIDIA, ative CUDA em squad.yaml

### "Poor transcription quality"
→ Verifique qualidade do áudio do PLAUD
→ Experimente modelo `small` ou `medium`
→ Adicione noise reduction pre-processing

### "Diarization is wrong"
→ MVP: corija manualmente mapeando Speaker_1 → pessoa
→ Fase 2: voice fingerprinting automático

### "Profiles not accurate"
→ Requer múltiplas sessões para convergência (~3-5)
→ Confidence scores indicam nível de certeza
→ Permite edição manual de perfis

## 📖 Documentação Completa

Veja `/docs` para:
- Arquitetura detalhada
- Schemas de dados
- Guia de desenvolvimento
- Contribuição

## 📄 Licença

MIT

## 👤 Autor

Você

---

**Última atualização:** 2026-02-03
**Status:** Fase 1.5 (MVP em desenvolvimento)
