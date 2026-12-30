"""Todos os textos do pôster ficam aqui. Reescreva à vontade, com as palavras da equipe.

{chaves} são preenchidas com números dos dados: não digite resultados à mão.
**assim** fica em negrito. Ao rodar gerar.py, o programa avisa se um texto não couber.
"""

PT = dict(
    titulo='A FAMÍLIA ENCOLHEU',
    encolhe=8,                                   # quantas letras finais vão diminuindo
    sub='A queda da fecundidade no Brasil e no mundo, de 1950 a 2100',
    rot_pergunta='Pergunta de pesquisa',
    pergunta='Países que tinham famílias maiores em 1950 demoram mais para chegar a menos de 2,1 filhos por mulher?',
    antes='**filhos por mulher** no Brasil em 1950',
    hoje='**filho por mulher** no Brasil em 2023',
    foto_antes='foto de 1945', foto_hoje='foto de 2017',

    objetivo='**Objetivo:** medir quanto a situação em 1950 pesa no ano em que o país fica abaixo de 2,1 filhos.',

    sec1='Hipóteses',
    h_base='Esperamos que:',
    h=['a fecundidade tenha caído em quase todos os países;',
       'o grupo do país em 1950 mude o ano em que ele fica abaixo de 2,1;',
       'mais filhos em 1950 atrasem esse ano, e vida mais longa antecipe.'],
    por_que_h='**Por que essas hipóteses?** Em geral, a mortalidade cai primeiro e a fecundidade, depois.¹',
    por_que='**Por que 2,1?** É o nível de reposição: abaixo dele, cada geração tende a ser menor que a anterior, sem contar a migração.',

    sec2='Dados e método',
    met_dados='**Dados:** ONU, World Population Prospects 2024. São {paises} países e áreas, com estimativas até 2023 e projeções até 2100.',
    met_grupos='**Grupos:** k-means com fecundidade, expectativa de vida, mortalidade infantil e idade mediana. Usamos o grupo de cada país em 1950.',
    met_testes='**Testes:** Wilcoxon pareado (H1), log-rank (H2) e razão de risco do modelo de Cox (H3).',

    sec3='Resultados',
    brasil='Brasil',
    grupos=['Transição avançada', 'Transição inicial', 'Alta fecundidade'],
    projecao='projeção',

    f1='Fig. 1 · Até 2023, {ate2023} de {paises} países já tinham ficado abaixo de 2,1',
    f1_rot='1º ano abaixo de 2,1',
    f1_leg=['até 1974', '1975–1999', '2000–2023', '2024–2050 (proj.)', '2051–2100 (proj.)', 'não até 2100'],
    f1_br='Brasil, {br}',

    f2='A fecundidade caiu em {caiu} de {paises} países, e no Brasil mais que no seu grupo',
    f2_y='filhos por mulher (mediana de cada grupo)',
    f2_nota='Mediana: de {m50} para {m23} (Wilcoxon, **p < 0,001**).',

    f3='Quem tinha famílias maiores em 1950 chega depois a 2,1',
    f3_y='% dos países já abaixo de 2,1 (log-rank, p < 0,001, mesmo só com anos observados)',
    f3_n='{} países', f3_fora='fora: {ja} já abaixo em 1950', f3_dif='{dif} anos',

    f4='O número de filhos e a duração da vida em 1950 pesam',
    f4_tfr='**Um país com {dp_tfr} filho a mais que outro em 1950** tem metade da chance dele de ficar abaixo de 2,1 em cada ano (IC\u00a095%\u00a0{hr_tfr_a}–{hr_tfr_b}).',
    f4_lex='**Um país com {dp_lex} anos de vida a mais que outro em 1950** tem quase o dobro da chance dele de ficar abaixo de 2,1 em cada ano (IC\u00a095%\u00a0{hr_lex_a}–{hr_lex_b}).',

    f5='Fig. 5 · Dos 20 países mais parecidos com o Brasil em 1950, só a Tailândia chegou antes',
    f5_leg=['observado', 'projeção'], f5_nao='não até 2100',
    f5_sub='mais próximos nas quatro medidas dos grupos',
    nomes={76: 'Brasil', 764: 'Tailândia', 212: 'Dominica', 796: 'Turks e Caicos', 784: 'Emirados Árabes', 170: 'Colômbia', 792: 'Turquia',
           634: 'Catar', 132: 'Cabo Verde', 222: 'El Salvador', 484: 'México', 218: 'Equador', 604: 'Peru', 638: 'Reunião', 710: 'África do Sul',
           748: 'Essuatíni', 72: 'Botsuana', 426: 'Lesoto', 288: 'Gana', 894: 'Zâmbia', 768: 'Togo'},

    sec4='Conclusão',
    fim='1950 pesa, mas não decide sozinho',
    fim_texto='**Sim, demoram mais:** {dif} anos separam os grupos extremos. Mas países parecidos em 1950 tiveram destinos diferentes: '
              'o Brasil chegou em {br}; a África do Sul deve chegar em {africa}; Togo, não até 2100.',
    limites='**Limites:** {projetadas} das {chegadas} chegadas são projeções. Em 1950, muitos países não registravam todos os nascimentos. Associação não prova causa.',
    proximo='**Próximo passo:** testar escolaridade e televisão. No Brasil, a fecundidade foi menor onde a novela chegava.²',
    refs='Dados: ONU, World Population Prospects 2024, population.un.org/wpp. ¹ Lee (2003), J. Econ. Perspectives 17(4). ² La Ferrara, Chong e Duryea (2012), AEJ: Applied 4(4). '
         'Fotos: Wikimedia Commons, CC0 (família Xavier de Almeida, 1945; Thiago Cerqueira, 2017; Wilfredo Rodríguez, 2014). Mapa: Natural Earth. Uso de IA declarado na inscrição.',
)

EN = dict(
    titulo='THE FAMILY SHRANK',
    encolhe=6,
    sub='The fall in fertility in Brazil and the world, 1950 to 2100',
    rot_pergunta='Research question',
    pergunta='Do countries that had larger families in 1950 take longer to fall below 2.1 children per woman?',
    antes='**children per woman** in Brazil in 1950',
    hoje='**children per woman** in Brazil in 2023',
    foto_antes='1945 photo', foto_hoje='2017 photo',

    objetivo='**Aim:** to measure how much the situation in 1950 weighs on the year a country falls below 2.1 children.',

    sec1='Hypotheses',
    h_base='We expect:',
    h=['fertility to have fallen in almost every country;',
       'a country’s group in 1950 to change the year it falls below 2.1;',
       'more children in 1950 to delay that year, and longer lives to hasten it.'],
    por_que_h='**Why these hypotheses?** In general, mortality falls first and fertility follows.¹',
    por_que='**Why 2.1?** It is the replacement level: below it, each generation tends to be smaller than the last, leaving migration aside.',

    sec2='Data and method',
    met_dados='**Data:** UN, World Population Prospects 2024. It covers {paises} countries and areas, with estimates to 2023 and projections to 2100.',
    met_grupos='**Groups:** k-means on fertility, life expectancy, infant mortality and median age. We use each country’s group in 1950.',
    met_testes='**Tests:** paired Wilcoxon (H1), log-rank (H2) and Cox model hazard ratio (H3).',

    sec3='Results',
    brasil='Brazil',
    grupos=['Advanced transition', 'Early transition', 'High fertility'],
    projecao='projection',

    f1='Fig. 1 · By 2023, {ate2023} of {paises} countries had already fallen below 2.1',
    f1_rot='First year below 2.1',
    f1_leg=['to 1974', '1975–1999', '2000–2023', '2024–2050 (proj.)', '2051–2100 (proj.)', 'not by 2100'],
    f1_br='Brazil, {br}',

    f2='Fertility fell in {caiu} of {paises} countries, and in Brazil more than in its group',
    f2_y='children per woman (median of each group)',
    f2_nota='Median: from {m50} to {m23} (Wilcoxon, **p < 0.001**).',

    f3='Countries with larger families in 1950 get below 2.1 later',
    f3_y='% of countries already below 2.1 (log-rank, p < 0.001, even with observed years only)',
    f3_n='{} countries', f3_fora='excluded: {ja} below in 1950', f3_dif='{dif} years',

    f4='Family size and length of life in 1950 both matter',
    f4_tfr='**A country with {dp_tfr} more children than another in 1950** has half the other’s chance of falling below 2.1 each year (95%\u00a0CI\u00a0{hr_tfr_a}–{hr_tfr_b}).',
    f4_lex='**A country with {dp_lex} more years of life than another in 1950** has almost double the other’s chance of falling below 2.1 each year (95%\u00a0CI\u00a0{hr_lex_a}–{hr_lex_b}).',

    f5='Fig. 5 · Of the 20 countries most like Brazil in 1950, only Thailand arrived earlier',
    f5_leg=['observed', 'projection'], f5_nao='not by 2100',
    f5_sub='closest on the four measures of the groups',
    nomes={76: 'Brazil', 764: 'Thailand', 212: 'Dominica', 796: 'Turks and Caicos', 784: 'UAE', 170: 'Colombia', 792: 'Türkiye',
           634: 'Qatar', 132: 'Cabo Verde', 222: 'El Salvador', 484: 'Mexico', 218: 'Ecuador', 604: 'Peru', 638: 'Réunion', 710: 'South Africa',
           748: 'Eswatini', 72: 'Botswana', 426: 'Lesotho', 288: 'Ghana', 894: 'Zambia', 768: 'Togo'},

    sec4='Conclusion',
    fim='1950 matters, but it does not decide alone',
    fim_texto='**Yes, they take longer:** {dif} years separate the extreme groups. But countries that were alike in 1950 went different ways: '
              'Brazil arrived in {br}; South Africa is expected in {africa}; Togo, not by 2100.',
    limites='**Limits:** {projetadas} of the {chegadas} arrivals are projections. In 1950, many countries did not register every birth. Association is not proof of cause.',
    proximo='**Next step:** test schooling and television. In Brazil, fertility was lower where soap operas reached.²',
    refs='Data: UN, World Population Prospects 2024, population.un.org/wpp. ¹ Lee (2003), J. Econ. Perspectives 17(4). ² La Ferrara, Chong and Duryea (2012), AEJ: Applied 4(4). '
         'Photos: Wikimedia Commons, CC0 (Xavier de Almeida family, 1945; Thiago Cerqueira, 2017; Wilfredo Rodríguez, 2014). Map: Natural Earth. AI use declared at registration.',
)
