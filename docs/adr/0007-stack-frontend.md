# ADR-0007 — Stack do frontend

- **Status:** Proposto
- **Data:** 2026-12-18

## Contexto

O prompt define React + TypeScript + Tailwind, uma biblioteca de componentes consistente e uma biblioteca de
mapas adequada a dados geográficos. A interface precisa de mapas com até 100 mil pontos, gráficos de séries
temporais longas e aparência Enterprise SaaS com identidade própria.

## Decisões e alternativas

| Necessidade | Escolha | Alternativas consideradas | Motivo |
|-------------|---------|--------------------------|--------|
| Build/dev | **Vite** | Next.js | SPA autenticada, sem necessidade de SSR/SEO; Vite é mais simples |
| Componentes | **shadcn/ui** (Radix + Tailwind) | MUI, Ant Design, Mantine | Código dos componentes no repositório, tema totalmente controlável, acessibilidade do Radix; evita aparência "genérica" de MUI/AntD |
| Mapas | **MapLibre GL JS** (via `react-map-gl`) | Leaflet, Mapbox GL, OpenLayers | Renderização WebGL e *vector tiles* nativos (100 mil pontos), open source, sem token proprietário |
| Gráficos | **Apache ECharts** | Recharts, Chart.js, Plotly | Desempenho com séries longas (*sampling*, *dataZoom*), canvas; Recharts degrada com muitos pontos |
| Dados do servidor | **TanStack Query** + cliente gerado do OpenAPI | Redux, SWR | Cache, invalidação e estados de carregamento; tipos sincronizados com o backend |
| Rotas | **React Router** | TanStack Router | Maturidade; trocar é barato |
| Formulários | React Hook Form + Zod | Formik | Desempenho e validação tipada |
| Testes | Vitest + Testing Library; Playwright depois | Jest | Integrado ao Vite |

## Consequências

- Tokens de design (paleta HidrovIA, severidades, tipografia) definidos uma vez em Tailwind e usados pelos componentes.
- Necessário um provedor de mapa base (tiles/estilo) — ver [ADR-0011](0011-mapas-vector-tiles.md).
- Cliente de API gerado evita divergência entre frontend e backend (RNF-36).
