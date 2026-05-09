# 🤖 Multi-Agent Setup — Claude Code

Estrutura de agentes para desenvolvimento full-stack com QA automatizado.

## Estrutura de pastas

```
/projeto
  CLAUDE.md          ← Orquestrador (você inicia aqui)
  api-contract.md    ← Contrato gerado pelo Orquestrador
  /backend
    CLAUDE.md        ← Backend Agent
    /src
    /tests
  /frontend
    CLAUDE.md        ← Frontend Agent
    /src
    /tests
  /qa
    CLAUDE.md        ← QA Agent
```

## Como usar

### 1. Configure as skills (MCPs) uma vez só

No terminal do Claude Code:
```bash
# Para todos os agentes
claude mcp add context7

# Para Backend
claude mcp add postgres  # ou sqlite

# Para Frontend e QA
claude mcp add playwright
claude mcp add browser-tools

# Opcional
claude mcp add sequential-thinking
claude mcp add figma  # se usar Figma
```

### 2. Inicie sempre pelo Orquestrador

Abra o Claude Code **na raiz do projeto** (onde está o `CLAUDE.md` do Orquestrador) e descreva o que quer construir:

```
Quero construir um sistema de cadastro e login de usuários
com JWT, tela de perfil e listagem de usuários para admin.
```

O Orquestrador irá:
1. Gerar o `api-contract.md`
2. Acionar o Backend Agent (navegando para `/backend`)
3. Acionar o Frontend Agent (navegando para `/frontend`)
4. Acionar o QA Agent (navegando para `/qa`)
5. Gerenciar o loop de correção automaticamente

### 3. Acompanhe pelos prefixos

Cada agente se identifica nas mensagens:
- `[ORQUESTRADOR]` → coordenação
- `[BACKEND]` → implementação da API
- `[FRONTEND]` → implementação da UI
- `[QA]` → testes e bug reports
- `[ESCALAÇÃO]` → precisa da sua decisão

### 4. Intervença apenas quando escalado

Você só precisa agir quando ver `[ESCALAÇÃO]`.
Nos demais casos, os agentes se resolvem sozinhos.

## Fluxo completo

```
Você → Orquestrador (requisito)
  ↓
Orquestrador → gera api-contract.md
  ↓
Backend Agent → implementa API → [BACKEND] PRONTO
  ↓
Frontend Agent → implementa UI → [FRONTEND] PRONTO
  ↓
QA Agent → testa tudo
  ├── ✅ tudo passou → [QA] SISTEMA APROVADO → fim
  └── ❌ falhou → emite bug report → agente corrige → QA re-testa
                  (até 3 tentativas, depois [ESCALAÇÃO])
```

## Personalizando as skills dos agentes

Cada `CLAUDE.md` tem uma seção `## Stack` — ajuste para sua stack real antes de começar.

Exemplo no `backend/CLAUDE.md`:
```markdown
## Stack
- Runtime: Node.js
- Framework: Fastify       ← troque para o seu
- Banco: PostgreSQL        ← troque para o seu
- ORM: Prisma              ← troque para o seu
```
