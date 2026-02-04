# Audio Intelligence - Quick Start 🚀

## Setup Completo ✅

- [x] Estrutura de pastas criada
- [x] Python 3.14 com Whisper base modelo (139MB)
- [x] Node.js com dependências
- [x] Scripts Python (segmentação, transcrição)
- [x] Scripts Node.js (análise, perfis)
- [x] Pipeline de teste

## Teste Rápido (5 minutos)

### 1. Prepare um áudio

**Opção A: Use gravação do PLAUD**
- Gravar 1-5 minutos com seu PLAUD
- Conectar PLAUD ao computador
- Copiar arquivo para qualquer lugar

**Opção B: Use áudio existente**
- Qualquer arquivo `.m4a`, `.mp3`, ou `.wav`
- Duração: 30 segundos a 1 hora (vai ser segmentado)

### 2. Rodar o pipeline

```bash
cd audio-intelligence
./test-pipeline.sh /caminho/para/seu/audio.m4a "Seu Nome"
```

Exemplos:
```bash
./test-pipeline.sh ~/Downloads/plaud-recording.m4a "João Silva"
./test-pipeline.sh ./sample-audio.wav "Maria"
```

### 3. Ver resultados

O script vai criar automaticamente:

```
data/
├── audio/
│   ├── raw/              ← seu áudio original
│   └── segments/         ← áudio quebrado em sessões
├── transcripts/          ← transcrições em JSON + Markdown
├── profiles/
│   └── seu-nome/
│       ├── profile.yaml  ← dados estruturados
│       ├── profile.md    ← perfil legível
│       └── history/      ← histórico de sessões
```

### 4. Verificar perfil

```bash
# Ver perfil formatado
cat data/profiles/seu-nome/profile.md

# Ver análise comportamental
cat data/transcripts/*.json | jq '.[]' | less

# Ver histórico
ls -la data/profiles/seu-nome/history/
```

---

## O que o Pipeline Faz

```
🎙️  Audio.m4a
   ↓
[1] Segmentação VAD (quebra em sessões)
   ↓
🎵 Audio-seg001.wav, Audio-seg002.wav, ...
   ↓
[2] Transcrição Whisper (speech-to-text)
   ↓
📝 transcript-seg001.md, transcript-seg002.json, ...
   ↓
[3] Análise Comportamental
   ↓
📊 DISC, MBTI, Enneagram, Emoções, Cognição
   ↓
[4] Perfil de Pessoa
   ↓
👤 profile.yaml + profile.md + history
```

---

## Resultados Esperados

**Transcrição (Markdown)**
```markdown
# Transcription: seu-audio

**Language:** Portuguese
**Duration:** 120s
**Words:** 245
**Model:** Whisper base

## Full Transcript
[texto completo da sua fala]

## Segments
| Time | Text |
|------|------|
| 0.0s - 10.5s | texto do primeiros 10 segundos |
| ...
```

**Perfil (Markdown)**
```markdown
# Você - Behavioral Profile

**DISC:** Type D (Dominante)
- Dominance: 78%
- Influence: 45%
- Steadiness: 32%
- Conscientiousness: 55%

**MBTI:** ENTJ

**Enneagram:** Type 8

## How to Communicate
Seja direto e focado em resultados...

## Core Patterns
- **Motivations:** Alcance de metas, Controle, Eficiência
- **Stressors:** Ineficiência, Falta de autonomia
```

---

## Troubleshooting

### "Error: No such file or directory"
- Verifique o caminho do arquivo de áudio
- Use caminho absoluto se tiver espaços: `/Users/você/my audio.m4a`

### "Whisper error / Model not found"
```bash
python3 -c "import whisper; whisper.load_model('base')"
```

### "Audio file format not supported"
Converta para WAV:
```bash
ffmpeg -i seu-audio.m4a seu-audio.wav
./test-pipeline.sh seu-audio.wav
```

### "Node module not found"
```bash
npm install
```

### "Transcrição muito lenta"
- Seu computador está processando (CPU intensive)
- Primeira vez pode demorar mais (carregando modelo)
- Para próximas: mais rápido
- Se muito lento: ajuste em `squad.yaml`:
  ```yaml
  whisper:
    model: tiny  # em vez de base (5x mais rápido)
  ```

---

## Próximos Passos

Depois de testar:

### Adicionar mais gravações
```bash
./test-pipeline.sh audio2.m4a "Seu Nome"
```
→ Perfil vai se refinar com mais dados

### Deixar gravando o dia inteiro
Salve múltiplos arquivos de áudio:
```bash
./test-pipeline.sh session-morning.m4a "Você"
./test-pipeline.sh session-afternoon.m4a "Você"
./test-pipeline.sh session-with-john.m4a "John"
```

### Acessar dados estruturados
```bash
# JSON da transcrição
cat data/transcripts/transcript-seg001.json | jq

# YAML do perfil
cat data/profiles/seu-nome/profile.yaml | yq

# Histórico
ls data/profiles/seu-nome/history/
```

---

## Arquitetura Atual (Fase 1.5 MVP)

✅ **Implementado:**
- Segmentação VAD (Voice Activity Detection)
- Transcrição Whisper local (grátis)
- Análise DISC/MBTI/Enneagram baseada em padrões
- Perfis de pessoa com histórico
- Relatórios markdown

⏳ **Próximo (Fase 2):**
- Dashboard visual interativo
- Diarização automática de speakers
- Insight generation com IA
- Sincronização com AIOS tasks
- Voice fingerprinting para identificação automática

---

## Comandos Úteis

```bash
# Processar um áudio
./test-pipeline.sh /caminho/audio.wav

# Ver transcrição
cat data/transcripts/*.md | less

# Ver análise comportamental (JSON)
cat data/transcripts/*-analyzed.json | jq '.disc'

# Listar todos os perfis
ls data/profiles/

# Ver todos os perfis criados
for profile in data/profiles/*/profile.md; do
  echo "=== $(dirname $profile) ==="
  head -10 $profile
done
```

---

**Status:** Audio Intelligence Fase 1.5 MVP 🎯
**Última atualização:** 2026-02-03
