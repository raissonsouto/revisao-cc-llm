# Revisor 2 — triagem independente + classificação (título/resumo)

Leia `../protocolo.md` (QP1–QP3, CI1–CI4, CE1–CE6, SEC). Para cada entrada do lote,
SEM conhecer a decisão do revisor 1, registre:

- `decision`: INCLUIR | EXCLUIR | SEC | INCERTO (use INCERTO só se realmente
  impossível decidir pelo resumo).
- `criterion`: CI (se INCLUIR) | CE1..CE6 | SEC | ? .
- `qp`: lista entre ["QP1","QP2","QP3"] a que o estudo responde (vazia se excluído).
  QP1 = provisionamento/orquestração/implantação (Kubernetes, containers, serverless,
  ciclo de vida de VMs: boot, migração, elasticidade, armazenamento, rede, monitoramento)
  e custos de desempenho/operação de CVMs/containers confidenciais.
  QP2 = attestation remota, verificação, liberação/gestão de segredos e chaves,
  identidade de cargas, builds reprodutíveis/atestáveis.
  QP3 = inferência/treino de ML/LLM sobre TEEs (CPU e/ou GPU/acelerador).
- `tee`: lista entre ["SEV-SNP","TDX","SGX","CCA","NVIDIA-CC","Accel-outro","TrustZone","Generico"].
- `contribution`: "sistema" (arquitetura/mecanismo/protótipo) | "caracterizacao"
  (medição/benchmark empírico) | "protocolo-formal" (protocolo ou análise formal) |
  "estudo-empirico" (estudo de vulnerabilidades/práticas, mineração) | "relato" (estudo de
  caso/experiência/arquitetura de referência sem avaliação) .
- `evaluation`: "hardware-real" (experimentos em TEE real) | "emulacao" (simulador/emulação
  ou sem TEE real) | "formal" | "nenhuma" | "nao-informado".
- `new_hw`: true se a proposta exige hardware que não existe comercialmente
  (modificação de CPU/GPU/acelerador, simulador de arquitetura); false caso contrário.
- `operational_core`: true se a CONTRIBUIÇÃO PRINCIPAL responde diretamente a uma QP do
  ponto de vista de quem provisiona/opera (implantação, orquestração, attestation/segredos
  no ciclo de vida, custo/desempenho para decisão de implantação, infraestrutura de
  serving/treino de ML/LLM em TEEs disponíveis). false se é mecanismo interno de TEE sem
  dimensão operacional evidente, proposta de novo hardware, ou algoritmo de ML.
- `note`: ≤ 20 palavras, em inglês, motivo concreto.
