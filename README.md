# Revisão sistemática — computação confidencial para LLMs (POI/PPGCC-UFCG)

Provisionamento e operação de infraestrutura para computação confidencial aplicada a LLMs.
Artigo no template SBC: `main.tex` / `main.pdf` (10 páginas de texto). Artefatos da revisão: `protocolo/`.

## Compilar

```sh
cd protocolo && python3 stats.py && python3 build_bib.py && cd ..
pdflatex main && bibtex main && pdflatex main && pdflatex main
```

- `stats.py` gera as macros com as contagens do texto (`secoes/numeros.tex`) e as Tabelas 1, 3 e 5
  (`secoes/tab_relacionados_resumo.tex`, `tab_duplicatas.tex`, `tab_nucleo.tex`). Valores relatados pelos
  próprios estudos e alguns percentuais derivados estão escritos no texto.
- `build_bib.py` monta `references.bib` com as entradas citadas em `main.tex`: estudos do corpus a partir dos
  metadados do Semantic Scholar e do Crossref (cache em `crossref_cache.json`), demais entradas de
  `foundation.bib` e `protocolo/related.bib`.

## Reproduzir a revisão (`protocolo/`)

| Etapa | Script / arquivo | Saída |
|---|---|---|
| Protocolo | `protocolo.md`, `strings.py` | QPs, critérios, strings S1–S4 e R |
| Busca | `search_s2.py` | `raw_S*.jsonl`, `raw_R.jsonl`, `search_meta.json` |
| Buscas piloto e validação | `seeds.json`, `recall.py`, `diag.py` | revocação; os 6 estudos com `controle_final` formam o conjunto de controle |
| Duplicatas (pré-triagem) | `dedup.py` | `screening.csv`, `candidates.json`, `duplicates_versions.json` |
| Triagem | `triagem/` (lotes e decisões por lote), `merge_screening.py` | `screening.csv` |
| Duplicatas (pós-triagem) | `dedup_pass2.py` | `duplicates_versions.json` |
| Decisão final e facetas | `build_corpus.py` | `screening_final.csv`, `corpus.csv` (266 elegíveis) |
| Síntese temática | `sintese/QP*_entrada.txt`, `sintese/QP*_sintese.json` | temas e contagens sobre os elegíveis |
| Núcleo e qualidade | `nucleo.json`, `sintese/qa_nucleo.json`, `sintese/qa_QP*.json` | 14 estudos e notas Q1–Q6 com evidência |
| Trabalhos relacionados | `related_ids.txt`, `related.bib`, `related_coverage_final.json` | Tabela 1 |

## Aviso

A triagem, a síntese e a avaliação de qualidade foram executadas com assistência de LLM (Claude), com
decisões e justificativas registradas por item. Ver a Seção 6 e a declaração de uso de IA do artigo.
