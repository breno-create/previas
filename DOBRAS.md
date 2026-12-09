# Sistema de temas + dobras (especificação aprovada pelo Breno em 09/12/2026 · implementado em 09/12/2026)

Objetivo: cada prévia se adapta ao projeto (visual e seções) **sem aumentar o custo por página**. A ficha JSON ganha só `"tema"` e `"dobras"`.

## Arquitetura (dentro de `_sistema/`)
| Arquivo | Função |
|---|---|
| `base.html` | Esqueleto: head, faixa de prévia, cabeçalho fixo, loop `{% for b in dobras %}{% include 'dobras/' ~ b ~ '.html' %}`, barra fixa no celular, botão flutuante |
| `temas/<tema>.css` | Variáveis e estilo de cada tema (fontes, raios, fundos, botões). Cores sempre via `--c1`/`--c2` do cliente |
| `dobras/<nome>.html` | Um bloco Jinja por seção, independente, com `id` próprio |
| `presets.json` | Tema + ordem de dobras padrão por nicho |
| `montar.py` | Mesma interface de hoje (`python3 montar.py fichas/x.json`). Se a ficha não trouxer `dobras`, usa o preset do nicho. **Remove automaticamente a dobra sem dado** (ex.: `galeria` sem `fotos`). Inline o CSS do tema no HTML final (arquivo único) |
| `temas/_comum.css` | Estrutura comum (grade, celular primeiro, barra fixa, botão flutuante); o tema veste por cima |
| `teste/gerar.py` | Gera as ilustrações SVG usadas só pelas fichas de teste |
| ~~`molde.html`~~ | Removido após o teste dos 4 temas (fica no histórico do Git) |

## Temas
| Tema | Referência | Visual |
|---|---|---|
| `premium` | LPs Biscuola Groot / Julio Savoldi (aprovadas) | Fundo azul-marinho escuro (#0B1B30 / #10243F) com detalhes dourados (#C9A45C, #E2BE77); quando o cliente tiver cor própria, `--c1` substitui o dourado. Marcellus (títulos) + Manrope. Grade sutil no fundo do topo, foto com moldura fina deslocada, selos em pílula, números em serifa, seções alternando escuro/claro (#F4F6F9) |
| `clinica` | cardiologiasamcordis.com.br | Branco, limpo, cor da marca, muito respiro. Poppins + Inter. Faixa de destaques (nota, horário, endereço, convênios), catálogo em abas, equipe em cards com registro |
| `tecnico` | LP RMA Containers | Archivo 700/800 (títulos) + Inter. Alto contraste, cantos menos arredondados, cara de obra/indústria, faixas com a cor da marca |
| `moderno` | `molde.html` atual | Sora + Inter, claro, cards arredondados, degradê suave no topo |

Regras comuns: celular primeiro; botões de WhatsApp na **cor da marca** (`--c1`, texto com contraste calculado); barra fixa no rodapé no celular; botão flutuante no computador; nada vazando na lateral; `noindex`; faixa "Prévia de proposta criada pela Lex Aquila · não é o site oficial".

## Biblioteca de dobras
| Dobra (`nome`) | Campos da ficha | Entra se |
|---|---|---|
| `topo` | selo, titulo, subtitulo, botao, foto_topo (opcional), beneficios | sempre (variante com foto se houver `foto_topo`) |
| `prova` | nota, total_avaliacoes, horario, endereco, extra (ex.: convênios) | `nota` |
| `numeros` | numeros[] | `numeros` |
| `servicos` | servicos_titulo, servicos_texto, servicos[] (nome, texto, msg) | sempre |
| `catalogo` | catalogo[] (aba, itens[]) | `catalogo` |
| `galeria` | fotos[] | `fotos` (≥ 3) |
| `bairros` | bairros[] | `bairros` |
| `como_funciona` | passos_titulo, passos[3] | sempre |
| `avaliacoes` | nota, total_avaliacoes, avaliacoes[] (só reais do Google) | `avaliacoes` |
| `equipe` | equipe[] (nome, cargo, registro, foto) | `equipe` |
| `sobre` | sobre_titulo, sobre_texto[], foto_sobre | `sobre_texto` |
| `diferenciais` | diferenciais[] | `diferenciais` |
| `pagamento` | pagamento[] (convênios / formas) | `pagamento` |
| `faq` | faq[] (p, r) | `faq` |
| `chamada` | cta_titulo, cta_texto | sempre |
| `contato` | endereco, maps_url (link "Como chegar", sem mapa embutido), horario, telefone, instagram | sempre |

## presets.json (ordem padrão por nicho)
| Nichos | Tema | Dobras |
|---|---|---|
| ar-condicionado, energia solar, vidraçaria, esquadrias, containers | `tecnico` | topo, prova, servicos, bairros, como_funciona, avaliacoes, sobre, faq, chamada, contato |
| móveis planejados, marcenaria, piscinas, paisagismo, cortinas/automação | `premium` | topo, prova, servicos, galeria, como_funciona, avaliacoes, diferenciais, faq, chamada, contato |
| clínicas, estética, odontologia, pet, nutrição | `clinica` | topo, prova, servicos, catalogo, equipe, avaliacoes, como_funciona, faq, chamada, contato |
| outros | `moderno` | topo, prova, servicos, como_funciona, avaliacoes, diferenciais, faq, chamada, contato |

O preset é o ponto de partida; a ficha pode trocar o tema (ex.: marca escura e sofisticada → `premium`) ou a ordem.

## Teste antes de publicar a construção
1. Criar 4 fichas fictícias (`fichas/_teste-<tema>.json`), uma por tema, com dados obviamente fictícios.
2. Renderizar e capturar em 1440 px e 390 px (Playwright) e corrigir quebras.
3. Publicar só `_sistema/` + fichas de teste (não publicar páginas de teste) em um único commit via Composio `GITHUB_COMMIT_MULTIPLE_FILES` (repo `breno-create/previas`, branch `main`).
4. Atualizar `PROCESSO.md` (passo 7: preencher `tema`/`dobras` ou deixar o preset) e `fichas/_exemplo.json`.
5. Entregar ao Breno as 4 capturas de computador lado a lado.

## Como ficou (implementação)
| Item | Comportamento |
|---|---|
| Cores | `montar.py` calcula: texto do botão (`--bt`), cor da marca legível em fundo claro (`--ac`, contraste ≥ 4,5) e em fundo escuro (`--acd`), botão em fundo escuro (`--c1d`) |
| Fundos | Premium e técnico alternam escuro/claro por dobra; clínica e moderno alternam branco/suave automaticamente conforme a ordem |
| Chamada + contato | Se `contato` vier logo depois de `chamada`, os dois viram um bloco só (texto + lista de contatos lado a lado) |
| Serviços | Premium: cartões com algarismo romano · Técnico: o 1º vira destaque escuro quando há 4, 5 ou 7 serviços · Moderno: mosaico com 5 serviços · Clínica: cartões com etiquetas (`itens`) |
| Galeria | 3 a 6 fotos; mosaico sem buracos no computador, carrossel no celular, clique amplia |
| Avaliações | Visual do widget do Google; carrossel no celular |
| Ícones | Sprite SVG único no HTML (página ≈ 55–60 KB sem fotos) |
| Títulos | Palavras com hífen não quebram (ex.: "ar-condicionado") |
| Imagem que não carrega (09/12/2026) | `onerror` em todas as imagens: foto do topo some e entra o painel de benefícios; foto da galeria some e, se sobrarem menos de 3, a dobra inteira sai (e o link do menu); equipe mostra as iniciais; foto do sobre e de serviço somem; logo vira o nome da empresa em texto. Nada de caixa vazia |

## Campos novos na ficha
| Campo | Uso |
|---|---|
| `tema`, `dobras` | Vazios = preset do nicho |
| `artigo` | "a" ou "o" antes do nome curto nos títulos automáticos |
| `nome_curto`, `marca_sub` | Nome no cabeçalho e linha fina abaixo (quando não há logo) |
| `logo_claro` | `true` se o logo funciona sobre fundo escuro (premium) |
| `regiao` | Área atendida (faixa de destaques e painel do topo) |
| `chamada_topo`, `micro` | Frase de chamada acima do botão e texto curto abaixo dos botões |
| `foto_legenda` | Etiqueta sobre a foto do topo |
| `extra_titulo`, `extra` | 4º item da faixa de destaques |
| `servicos[].itens`, `servicos[].foto`, `servicos[].botao` | Etiquetas, foto e texto do botão de cada serviço |
| `catalogo[].aba`, `catalogo[].itens[]` (texto ou `{nome, texto}`) | Abas do catálogo; cada item tem botão de WhatsApp com mensagem própria |
| `fotos[]` (texto ou `{src, legenda}`) | Galeria |
| `avaliacoes[].quando` | "há 2 meses" etc., como no Google |
| `equipe[]` `{nome, cargo, registro, foto}` | Sem foto, mostra as iniciais |
| `sobre_texto[]` (aceita `<b>`), `foto_sobre` | Quem somos |
| `registro_rodape` | Linha extra no rodapé (ex.: responsável técnico + CRO/CRM) |
| `*_titulo`, `*_texto`, `*_rotulo`, `*_botao` | Personalizam títulos e botões de cada dobra |

## Teste (09/12/2026)
4 fichas fictícias em `fichas/_teste-<tema>.json`, capturadas em 1440 px e 390 px, com e sem foto no topo: sem rolagem lateral, sem erro no console. Para ver uma localmente: `python3 _sistema/teste/gerar.py` (ilustrações) e `python3 _sistema/montar.py fichas/_teste-premium.json` (gera `_teste-premium/`). Não publicar as páginas de teste nem os SVGs gerados.
