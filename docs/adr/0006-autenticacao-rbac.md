# ADR-0006 — Autenticação própria com JWT, RBAC por permissões, OIDC futuro

- **Status:** Aceito com ressalvas
- **Data:** 2026-12-18
- **Revisão:** 2026-12-18 — aprovado pelo responsável pelo produto (decisão Q3). Ver [Ressalvas](#ressalvas-da-aprovação).

## Contexto

O MVP precisa de login de usuários, autorização por papel e chaves de API para integrações.
Clientes corporativos futuros exigirão SSO.

## Alternativas

| Opção | Prós | Contras |
|-------|------|---------|
| **A. Autenticação própria (Argon2id + JWT curto + refresh rotativo)** | Sem serviço extra; controle total; suficiente para demo | Responsabilidade de implementar com cuidado |
| B. Keycloak (ou similar) self-hosted | SSO, MFA, federação prontos | Mais um serviço pesado; configuração complexa para o MVP |
| C. Provedor gerenciado (Auth0, Cognito etc.) | Pronto e seguro | Dependência externa e custo; credenciais externas no ambiente de demo |

## Decisão

**Opção A no MVP**, com interface preparada para OIDC.

- Senhas com Argon2id; *access token* JWT de até 15 min; *refresh token* opaco, rotativo, armazenado como hash e revogável; no navegador, *refresh token* em cookie `HttpOnly`, `Secure`, `SameSite=Strict`.
- Chaves de API: formato `hv_live_<prefix>_<secret>`, hash armazenado, escopos, expiração, revogação.
- RBAC: papéis são conjuntos de **permissões** (`incidents:write`, `suspicions:triage`...); o código verifica permissões, nunca nomes de papéis.
- Bibliotecas consolidadas para JWT e hashing — nenhuma criptografia implementada manualmente.
- Login e ingestão com *rate limiting*; ações sensíveis auditadas.

## Consequências

- Introduzir OIDC depois adiciona um provedor de identidade sem mudar o modelo de autorização.
- MFA e SSO ficam fora do MVP e são pré-requisitos de qualquer piloto com dados reais.

## Ressalvas da aprovação

A aprovação (Q3) vale para o **MVP** e está condicionada a:

1. **Nenhum mecanismo criptográfico próprio:** hashing de senha (Argon2id), assinatura e verificação de JWT e geração de segredos usam exclusivamente bibliotecas consolidadas e mantidas. As bibliotecas concretas são escolhidas e justificadas na F1.
2. **Parâmetros seguros documentados:** algoritmo de assinatura do JWT, duração dos tokens, parâmetros do Argon2id e rotação de *refresh tokens* registrados na documentação da F1.
3. **RBAC por permissões** verificado no backend, com testes de autorização para cada papel da matriz em [03-requisitos.md](../03-requisitos.md#matriz-rbac-inicial).
4. **SSO/OIDC e MFA** obrigatórios antes de qualquer uso com dados reais; a autenticação própria é uma solução para o MVP e a demonstração.
