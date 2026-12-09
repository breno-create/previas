# Processo diário de prévias — Lex Aquila

Responder sempre em português do Brasil, com tabelas e pouco texto. Gastar o mínimo de tokens.

## Objetivo
Todo dia útil: escolher **5 empresas** com site fraco na Grande São Paulo (DDD 11), montar uma prévia de landing page para cada uma, publicar e entregar ao Breno a mensagem pronta de WhatsApp.

## Onde fica tudo
| Item | Local |
|---|---|
| Repositório | GitHub `breno-create/previas`, branch `main` (publicar via Composio: `GITHUB_COMMIT_MULTIPLE_FILES`) |
| Temas e dobras | `_sistema/base.html` + `_sistema/temas/<tema>.css` + `_sistema/dobras/<dobra>.html` (ver `DOBRAS.md`) |
| Presets por nicho | `_sistema/presets.json` |
| Montagem | `_sistema/montar.py` (`pip install jinja2 --break-system-packages`) |
| Ficha de exemplo | `fichas/_exemplo.json` (fichas de teste por tema: `fichas/_teste-<tema>.json`) |
| Controle (evita repetir empresa) | `controle.csv` + `vistas.csv` |
| Endereço público | `https://previa.lexaquila.com.br/<slug>/` (ex.: `/fernando-ar-condicionado/`, sem código, nome amigável) |

## Regiões (uma por lote, em rodízio: pegar a seguinte à `regiao` do último lote no `controle.csv`; depois da 7ª volta à 1ª)
1. Alphaville / Barueri / Santana de Parnaíba
2. Granja Viana / Cotia
3. Moema / Brooklin / Campo Belo (SP)
4. Morumbi / Vila Nova Conceição / Itaim (SP)
5. Tatuapé / Anália Franco (SP)
6. Santo André / São Caetano do Sul
7. Jundiaí / Atibaia (só se o WhatsApp for DDD 11)

## Nichos (em ordem de prioridade; variar entre os 5 do dia)
1. Piscinas (construção, reforma, manutenção)
2. Móveis planejados / marcenaria
3. Energia solar
4. Vidraçaria, box e esquadrias
5. Ar-condicionado (instalação e manutenção)
6. Paisagismo e jardinagem
7. Cortinas, persianas e automação residencial

Motivo: o dono atende o próprio WhatsApp, cada cliente vale muito e os sites costumam ser fracos.

## Passo a passo
1. **Anti-repetição:** ler `controle.csv` (empresas que receberam prévia) e `vistas.csv` (empresas já avaliadas e descartadas). Uma empresa conta como **já vista** se bater **qualquer um** destes: mesmo `place_id` do Google, mesmo WhatsApp (só dígitos) ou mesmo domínio do site (sem `www.`). Empresa do `controle.csv` nunca volta. Empresa do `vistas.csv` só pode ser reavaliada depois de 90 dias. Se o slug já existir para outra empresa, acrescentar a cidade (ex.: `fernando-ar-condicionado-barueri`).
2. Buscar no Google Maps (Composio `GOOGLE_MAPS_TEXT_SEARCH`, campos `displayName,formattedAddress,rating,userRatingCount,websiteUri,nationalPhoneNumber,googleMapsUri,businessStatus,id`) por "<nicho> <região>". Só `OPERATIONAL`. Remover já as **já vistas** (passo 1) antes de qualquer outra análise, para não gastar com elas.
3. Pré-filtro (sem abrir site): nota ≥ 4,5, ≥ 30 avaliações, tem site, telefone com DDD 11 que pareça celular (9 dígitos começando com 9). Descartar franquias e redes.
4. Abrir só o site das ~8 melhores (WebFetch) pedindo: textos principais, serviços, cores, URL absoluta do logo, se tem botão de WhatsApp, se parece antigo / ruim no celular, nome do dono se aparecer.
5. Nota de 0 a 10: avaliações fortes (3) · serviço caro (2) · site fraco (3) · sem botão de WhatsApp (1) · Instagram ativo (1). Escolher as **5 maiores**.
6. Pegar até 6 avaliações reais com texto (Composio `GOOGLE_MAPS_GET_PLACE_DETAILS`, campo `reviews`). Nunca inventar.
7. Escrever a ficha JSON de cada uma em `fichas/<slug>.json` seguindo o exemplo. `tema` e `dobras`: deixar vazios para usar o preset do nicho; trocar só quando fizer sentido (ex.: marca escura e sofisticada → `"tema":"premium"`). Preencher o máximo de campos reais (foto_topo, fotos, bairros, equipe…): dobra sem dado sai sozinha.
8. Rodar `python3 _sistema/montar.py fichas/<arquivo>.json` → gera `<slug>/index.html` (arquivo único, CSS embutido) e imprime tema, dobras usadas, dobras removidas e a mensagem.
9. Publicar em **um único commit**: as 5 páginas + 5 fichas + `controle.csv` atualizado + `vistas.csv` com **todas** as empresas avaliadas e não escolhidas neste lote (com o motivo).
10. Apagar (no mesmo commit) as pastas de prévia listadas no `controle.csv` com mais de 15 dias e status diferente de `fechou`.

## Regras de copy
- Se o texto do site atual for bom: **aproveitar** e só melhorar (títulos mais claros, foco em benefício, chamada para o WhatsApp).
- Se for fraco: reescrever com as informações reais da empresa.
- Título com benefício + `<em>` no trecho principal. Subtítulo com serviço + região.
- Nunca inventar números, anos de mercado, garantias ou depoimentos. Sem dado = tirar o item.
- Botões levam ao WhatsApp **da própria empresa**.
- Cor 1 = cor principal do logo/site (pode ser clara: o montador calcula a cor do texto do botão e versões legíveis em fundo claro/escuro). Cor 2 = cor de apoio (no tema técnico, a cor 2 escura vira o fundo do topo).
- Logo: `logo_url` absoluto. No tema premium (cabeçalho escuro) o logo ganha uma placa branca; se o logo já for claro, usar `"logo_claro": true`.
- `artigo`: "a" ou "o" conforme o nome ("a Clínica…", "o Ateliê…").

## Entrega ao Breno (resposta final)
Tabela: empresa · nicho · cidade · nota/avaliações · por que foi escolhida · link da prévia · **link de envio** (o `link_envio` do script, que abre o WhatsApp da empresa já com a mensagem). Mensagem assinada "Breno, da Lex Aquila".

## controle.csv (empresas que receberam prévia)
Colunas: `data,slug,empresa,nicho,regiao,whatsapp,place_id,dominio,url,status` (status: pronto para enviar / enviado / respondeu / fechou / descartado).

## vistas.csv (empresas avaliadas e não escolhidas)
Colunas: `data,empresa,place_id,whatsapp,dominio,motivo` (ex.: nota baixa, fixo sem celular, site já bom, franquia).
