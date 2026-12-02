# -*- coding: utf-8 -*-
"""A HOME LEVE (index.html) sai da HOME COMPLETA (home-completa.html). 01/12/2026.

Leandro: «a pagina inicial esta com muita informacao, pode ser que deixe cansativo para quem esta buscando algo; mas
nao quero deixar de ter esta pagina inicial como esta, por vezes entro no site para mostrar alguma coisa aos clientes».
Nomes dele: «home» e «home completa». «Os cards, o mosaico tem que ficar em todas, e o campo de busca tem que ficar em
todas.»

A home completa e a fonte: todo gerador da home (setores.py, guia_setores.py, arcos/insere.py, menu.py, barra.py)
escreve nela. Este script copia a completa e tira o que pesa:
  - a grade «Normas e padroes por setor» da secao Frentes;
  - o Guia (setores atendidos);
  - o mapa de Conhecimento.
Ficam: a tira de cards (o mosaico), o letreiro, logo e busca, «Consultoria de apoio» com o contato, os Diferenciais,
o Contato e o rodape. Sem a grade, logo e busca ficam a esquerda e o texto a direita, na mesma linha.
Cada home aponta para a outra. Idempotente.

    python _ferramentas/home_leve.py       (da raiz do site; depois seo.py e busca.py)
"""
import os, re

SITE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ORIGEM, DESTINO = os.path.join(SITE, 'home-completa.html'), os.path.join(SITE, 'index.html')

CSS = """<style id="home-leve-css">
/* home leve (gerado por _ferramentas/home_leve.py): a secao Frentes sem a grade setor x norma */
@media (min-width:881px){
  body.home-leve .qc-abre-linha{flex-wrap:nowrap;gap:0 56px}
  /* !important: o js/busca.js poe width e flex-basis inline (estica a busca ate a coluna do texto); lado a lado, isso
     empurrava o texto a cada redimensionar ate espreme-lo na borda (01/12/2026, captura do Leandro) */
  body.home-leve .qc-abre-linha>.qc-busca{flex:0 0 40% !important;width:40% !important;max-width:40%;min-width:0;margin-right:0}
  body.home-leve .qc-abre-linha>.qc-abre-texto{order:2;flex:1 1 0;min-width:0;margin:6px 0 0}
  body.home-leve .qc-abre-linha>.qc-abre-cauda{display:none}
}
body.home-leve .qc-abre-texto>.qc-chega{margin-top:28px;min-height:0}
body.home-leve .qc-chega>.qc-contato{margin-top:0}
body.home-leve .qc-logo-liso{position:relative;display:inline-block;margin:0 0 48px}
body.home-leve .qc-logo-liso .qc-abre-logo{margin:0}
@media (max-width:880px){ body.home-leve .qc-logo-liso{margin-bottom:30px} }
/* 02/12/2026, Leandro, na secao Diferenciais: «aqui ficou um espaco muito grande, ajuste, sugira uma configuracao melhor».
   Na leve os tres blocos ficam ALINHADOS no topo (sem os degraus de 16 a 24vh e sem o parallax) e os vaos encurtam:
   titulo a 44 px do rotulo, blocos a 48 px do titulo, 24 px do numero ao nome. A completa segue com os degraus grandes. */
/* «nao gostei do efeito [do botao]… deixe no efeito de letreiro de aeroporto»: sai a placa branca que subia no hover; o
   texto embaralha e se recompoe (.js-scramble, js/barra.js), como «Contato» e «Todos os servicos» */
body.home-leve .df-cta{padding:25px 46px}
@media (min-width:881px){
  body.home-leve .df-grade-titulo{margin-top:44px}
  body.home-leve .df-projetos{margin-top:48px;row-gap:0;padding-bottom:0}
  body.home-leve .df-col{padding-bottom:0}
  /* «deixe a do meio mais alta, como estava antes»: o degrau volta, curto. A do meio fica no topo (24 px) e as dos lados
     descem a mesma diferenca de antes (6vh e 8vh, que sao 22vh e 24vh menos os 16vh da do meio) */
  /* 02/12/2026 (2): «a localizacao do card do meio tem que ser mais pra cima do que os outros, uns 30% mais pra cima»: o do
     meio no topo e os dois dos lados descem 22% da largura da coluna mais 40 px (cerca de 30% da altura do card, de 1.280 a 1.920 px), iguais entre si */
  body.home-leve .df-bloco{margin-top:calc(24px + 22% + 40px);transform:none}
  body.home-leve .df-col:nth-of-type(2) .df-bloco{margin-top:24px}
  /* «o botao: um pouco mais para baixo, e do lado esquerdo, nao no meio» */
  body.home-leve .df-cta-caixa{grid-column:1 / span 4;margin-top:96px}
  body.home-leve .df-secao{padding-bottom:72px}
}
body.home-leve .qc-abre{padding-bottom:clamp(72px,9vw,128px)}
/* os cinco botoes da coluna (Todos os servicos, Home completa, Painel de normas, WhatsApp, E-mail) com a MESMA largura e o mesmo vao */
body.home-leve .qc-botoes{display:flex;flex-wrap:wrap;gap:8px;margin:18px 0 0}
body.home-leve .qc-botoes>.qc-todos{margin:0}
body.home-leve .qc-botoes>.qc-todos,body.home-leve .qc-contato-bt{width:196px;box-sizing:border-box;justify-content:space-between}
body.home-leve .qc-contato-bt{justify-content:flex-start;padding-top:8px;padding-bottom:8px}
body.home-leve .qc-botoes>.qc-todos{padding-left:12px;padding-right:12px}
</style>
"""
SETA = '<svg class="qc-todos-ic" viewBox="0 0 12 8" aria-hidden="true"><path d="M0 3h8V0l4 4-4 4V5H0z"/></svg>'


def corta(t, ini, fim, inclui_fim=True, nome=''):
    a = t.find(ini); assert a >= 0, 'nao achei o inicio de ' + nome
    b = t.find(fim, a); assert b >= 0, 'nao achei o fim de ' + nome
    return t[:a] + t[b + (len(fim) if inclui_fim else 0):]


def main():
    t = open(ORIGEM, encoding='utf-8', newline='').read()
    crlf = '\r\n' in t; t = t.replace('\r\n', '\n')

    # 1) o que sai
    t = corta(t, '<!-- relacao setor norma -->', '<!-- fim relacao setor norma -->', nome='grade setor x norma')
    t = corta(t, '<!-- guia: tres portas de entrada', '<!-- fim guia -->', nome='Guia')
    t = corta(t, '<section class="ar-sec" id="conhecimento"', '<!-- ===== newsletter e contato ===== -->', inclui_fim=False, nome='Conhecimento')
    t = re.sub(r'\n{4,}', '\n\n', t)

    # 2) a classe da pagina e o CSS dela
    t, n = re.subn(r'<body class="([^"]*)"', lambda m: '<body class="%s home-leve"' % m.group(1), t, count=1); assert n == 1
    t = t.replace('</head>', CSS + '</head>', 1)

    # 3) rotulos em ordem: Frentes [ IM.1 ], Diferenciais [IM.2], Contato [IM.3]
    t = t.replace('<span id="nl-h">Contato</span><span>[IM.4]</span>', '<span id="nl-h">Contato</span><span>[IM.3]</span>')

    # 4) o caminho para a home completa, ao lado de «Todos os servicos»
    m = re.search(r'<a class="qc-todos" href="servicos\.html">.*?</a>', t, re.S); assert m, 'botao Todos os servicos'
    t = t[:m.start()] + '<div class="qc-botoes">' + m.group(0) + '<a class="qc-todos" href="home-completa.html"><span>Home completa</span>' + SETA + '</a>' + '<a class="qc-todos" href="painel-normas.html"><span>Painel de normas</span>' + SETA + '</a></div>' + t[m.end():]

    # 4b) 01/12/2026, Leandro olhando a leve no celular: saem as duas frases («Transformamos requisitos…» e «Construimos
    #     sistemas…») e entra o botao do Painel de normas. Ficam o rotulo, os tres botoes e o contato.
    t, n1 = re.subn(r'\s*<p class="qc-lead" id="qcLead".*?</p>', '', t, count=1, flags=re.S)
    t, n2 = re.subn(r'\s*<p class="qc-lead-sub" id="qcLeadSub">.*?</p>', '', t, count=1, flags=re.S)
    assert n1 == 1 and n2 == 1, 'frases da coluna'

    # 4c) 01/12/2026, Leandro: «eu queria colocar o logo inteiro aqui, porque o logo esta com trama; pra nao ficar esquisito
    #     nessa primeira pagina, eu gostaria que o logo fosse inteiro». Na leve o logo da Frentes e o SVG liso, sem o motor
    #     da trama: sai o data-lum e a camada do passaro (o SVG ja traz o passaro); a classe muda para o motor nao ligar.
    t, n3 = re.subn(r'<span class="qc-logo-trama" data-lum="[^"]*">(<img class="qc-abre-logo"[^>]*>)<img class="qc-logo-passaro"[^>]*>',
                    r'<span class="qc-logo-liso">\1', t, count=1)
    assert n3 == 1, 'logo da Frentes'

    # 4d) 02/12/2026: o botao «Sobre a Ideal Metrics» com o efeito de letreiro de aeroporto (texto direto no <a>, com .js-scramble)
    t, n4 = re.subn(r'<a class="df-cta[^"]*" href="sobre\.html">.*?</a>', '<a class="df-cta js-scramble" href="sobre.html">Sobre a Ideal Metrics</a>', t, count=1, flags=re.S)
    assert n4 == 1, 'botao Sobre a Ideal Metrics'

    # 5) titulo e bloco seo: os da home (o seo.py refaz o bloco)
    t = re.sub(r'<title>.*?</title>', '<title>Ideal Metrics</title>', t, count=1, flags=re.S)

    if crlf: t = t.replace('\n', '\r\n')
    open(DESTINO, 'w', encoding='utf-8', newline='').write(t)
    print('index.html (home leve): %d KB, de %d KB da home completa' % (len(t) // 1024, os.path.getsize(ORIGEM) // 1024))


if __name__ == '__main__':
    main()
