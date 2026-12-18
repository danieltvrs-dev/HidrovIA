# ADR-0011 — Mapas com vector tiles gerados pelo PostGIS

- **Status:** Proposto
- **Data:** 2026-12-18

## Contexto

O mapa precisa exibir 100 mil hidrômetros, 300 trechos, 500 sensores e 50 setores, com estilos dinâmicos
por indicador. Enviar tudo como GeoJSON é inviável no navegador. Também é preciso um mapa base (ruas, relevo).

## Alternativas (camadas de dados)

| Opção | Prós | Contras |
|-------|------|---------|
| **A. `ST_AsMVT` no PostGIS servido por endpoint da API** | Sem serviço extra; mesma autorização e RLS da API | Precisa de cache para não sobrecarregar o banco |
| B. Servidor de tiles dedicado (Martin, pg_tileserv) | Muito eficiente | Mais um serviço; autorização por organização mais complexa |
| C. GeoJSON com agrupamento no cliente | Simples | Não escala para 100 mil pontos com atributos |

## Decisão

- **Camadas de dados:** opção A — `GET /api/v1/geo/tiles/{layer}/{z}/{x}/{y}.mvt`, com cache HTTP e cache em memória por versão do cadastro. Camadas pequenas (setores) podem ir como GeoJSON. Indicadores dinâmicos (risco, suspeitas) são unidos no cliente por `id` via *feature-state*, evitando regenerar tiles.
- **Mapa base:** provedor de tiles vetoriais gratuito e compatível com MapLibre (ex.: OpenFreeMap ou tiles próprios em PMTiles), respeitando atribuição OpenStreetMap. Escolha final na Fase 4. Os tiles públicos do OpenStreetMap.org **não** serão usados diretamente (política de uso).

## Consequências

- Se a carga de tiles crescer, migrar para opção B sem alterar o frontend (mesmo formato MVT).
- Dependência externa do mapa base — mitigável com PMTiles servidos do object storage.
