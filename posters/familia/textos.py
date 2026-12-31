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

    importa='**Por que importa?** Com menos filhos, a população envelhece, e isso muda escolas, saúde e aposentadoria.',

    sec1='Hipóteses',
    h_base='Esperamos que:',
    h=['a fecundidade tenha caído em quase todos os países;',
       'o grupo do país em 1950 mude o ano em que ele fica abaixo de 2,1;',
       'mais filhos em 1950 atrasem esse ano, e vida mais longa antecipe.'],
    por_que_h='**Por que essas hipóteses?** Em geral, a mortalidade cai primeiro e a fecundidade, depois.¹',
    por_que='**Por que 2,1?** É o nível de reposição: abaixo dele, cada geração tende a ser menor que a anterior, sem contar a migração.',

    sec2='Dados e método',
    met_dados='**Dados:** ONU, World Population Prospects 2024. São {paises} países e áreas, com estimativas até 2023 e projeções até 2100 (variante Média).',
    met_grupos='**Grupos:** k-means (k = 4) com fecundidade, expectativa de vida, mortalidade infantil e idade mediana padronizadas, em sete marcos (1950, 1970, 1990, 2010, 2030, 2050, 2100). Em 1950, os países estavam em 3 desses grupos (Fig. 1).',
    met_testes='**Testes:** Wilcoxon pareado (H1), log-rank (H2) e modelo de Cox conjunto (H3), em Python.',

    sec3='Resultados',
    brasil='Brasil',
    grupos=['Transição avançada', 'Transição inicial', 'Alta fecundidade'],
    projecao='projeção',

    f1='Fig. 1 · Onde os países estavam em 1950 e quando ficam abaixo de 2,1',
    f1_rot=['Grupo em 1950', '1º ano abaixo de 2,1: {ate2023} até 2023'],
    f1_leg=['até 1999', '2000–2023', '2024–2100 (proj.)', 'não até 2100 (proj.)'],
    f1_br='Brasil, {br}',

    f2='A fecundidade caiu em {caiu} de {paises} países',
    f2_y='filhos por mulher (grupos: mediana; Brasil: valor do país)',
    f2_nota='Mediana dos {paises} países (1950–2023): de {m50} para {m23} (Wilcoxon, **p < 0,001**).',

    f3='Quem tinha famílias maiores em 1950 chega depois a 2,1',
    f3_y='% dos países já abaixo de 2,1 (log-rank, p < 0,001, mesmo só com anos observados)',
    f3_leia='Metade de cada grupo já tinha chegado em {m1}, {m2} e {m3} (projeção).',
    f3_n='{} países', f3_fora='fora: {ja} já abaixo em 1950', f3_dif='{dif} anos',

    f4='O número de filhos e a duração da vida em 1950 pesam',
    f4_tfr='**Com {dp_tfr} filho a mais (+1 DP) em 1950,** o ritmo médio de chegada abaixo de 2,1 cai pela metade (razão de risco; IC 95%: {hr_tfr_a}–{hr_tfr_b}).',
    f4_lex='**Com {dp_lex} anos de vida a mais (+1 DP) em 1950,** o ritmo de chegada quase dobra (razão de risco; IC 95%: {hr_lex_a}–{hr_lex_b}).',

    f4_nota='Modelo de Cox conjunto (concordância = 0,77); o efeito da fecundidade inicial é mais forte nas primeiras décadas.',
    f5='Fig. 5 · Dos 20 países mais parecidos com o Brasil em 1950, só a Tailândia chegou antes',
    f5_leg=['observado', 'projeção'], f5_nao='não até 2100',
    f5_sub='mais próximos nas quatro medidas padronizadas em 1950',
    nomes={76: 'Brasil', 764: 'Tailândia', 212: 'Dominica', 796: 'Turks e Caicos', 784: 'Emirados Árabes', 170: 'Colômbia', 792: 'Turquia',
           634: 'Catar', 132: 'Cabo Verde', 222: 'El Salvador', 484: 'México', 218: 'Equador', 604: 'Peru', 638: 'Reunião', 710: 'África do Sul',
           748: 'Essuatíni', 72: 'Botsuana', 426: 'Lesoto', 288: 'Gana', 894: 'Zâmbia', 768: 'Togo'},

    sec4='Conclusão',
    fim='1950 pesa, mas não decide sozinho',
    fim_texto='**Sim, demoram mais:** {dif} anos separam os grupos extremos. Mas países parecidos em 1950 tiveram destinos diferentes (Fig. 5): '
              'o Brasil chegou em {br}; a África do Sul deve chegar em {africa}; Togo, não até 2100.',
    limites='**Limitações:** {projetadas} das {chegadas} chegadas pós-1950 vêm da projeção Média ({nunca} países não chegam até 2100). Em 1950 havia sub-registro de nascimentos. Os dados são médias nacionais e associação não prova causa.',
    proximo='**Próximo passo:** testar escolaridade feminina, urbanização e acesso à televisão. No Brasil, a fecundidade foi menor onde a novela chegava.²',
    refs='Dados: ONU, World Population Prospects 2024, population.un.org/wpp. ¹ Lee (2003), J. Econ. Perspectives 17(4). ² La Ferrara, Chong e Duryea (2012), AEJ: Applied 4(4). '
         'Fotos: Wikimedia Commons, CC0 (família Xavier de Almeida, 1945; Thiago Cerqueira, 2017; Wilfredo Rodríguez, 2014). Mapa: Natural Earth. '
         '**Declaração de uso de IA:** Durante o desenvolvimento do projeto, a equipe utilizou as ferramentas Claude (Anthropic) e ChatGPT (OpenAI) como apoio na escrita de código, no layout, na revisão e na tradução dos textos. '
         'A pergunta de pesquisa, as escolhas metodológicas, as análises, as conclusões e a concepção visual foram definidas e revisadas pelos estudantes, sob orientação docente.',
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

    importa='**Why does it matter?** With fewer children, the population ages, and that changes schools, health care and pensions.',

    sec1='Hypotheses',
    h_base='We expect:',
    h=['fertility to have fallen in almost every country;',
       'a country’s group in 1950 to change the year it falls below 2.1;',
       'more children in 1950 to delay that year, and longer lives to hasten it.'],
    por_que_h='**Why these hypotheses?** In general, mortality falls first and fertility follows.¹',
    por_que='**Why 2.1?** It is the replacement level: below it, each generation tends to be smaller than the last, leaving migration aside.',

    sec2='Data and method',
    met_dados='**Data:** UN, World Population Prospects 2024. It covers {paises} countries and areas, with estimates to 2023 and projections to 2100 (Medium variant).',
    met_grupos='**Groups:** k-means (k = 4) on standardized fertility, life expectancy, infant mortality and median age, at seven time points (1950, 1970, 1990, 2010, 2030, 2050, 2100). In 1950, countries were in 3 of these groups (Fig. 1).',
    met_testes='**Tests:** paired Wilcoxon (H1), log-rank (H2) and joint Cox model (H3), in Python.',

    sec3='Results',
    brasil='Brazil',
    grupos=['Advanced transition', 'Early transition', 'High fertility'],
    projecao='projection',

    f1='Fig. 1 · Where countries stood in 1950 and when they fall below 2.1',
    f1_rot=['Group in 1950', 'First year below 2.1: {ate2023} by 2023'],
    f1_leg=['to 1999', '2000–2023', '2024–2100 (proj.)', 'not by 2100 (proj.)'],
    f1_br='Brazil, {br}',

    f2='Fertility fell in {caiu} of {paises} countries',
    f2_y='children per woman (group medians and Brazil’s value)',
    f2_nota='Median of the {paises} countries (1950–2023): from {m50} to {m23} (Wilcoxon, **p < 0.001**).',

    f3='Countries with larger families in 1950 fall below 2.1 later',
    f3_y='% of countries already below 2.1 (log-rank, p < 0.001, even with observed years only)',
    f3_leia='Half of each group had reached 2.1 by {m1}, {m2} and {m3} (projection).',
    f3_n='{} countries', f3_fora='out: {ja} below in 1950', f3_dif='{dif} years',

    f4='Family size and length of life in 1950 both matter',
    f4_tfr='**With {dp_tfr} more children (+1 SD) in 1950,** the average pace of falling below 2.1 is halved (hazard ratio; 95% CI: {hr_tfr_a}–{hr_tfr_b}).',
    f4_lex='**With {dp_lex} more years of life (+1 SD) in 1950,** the pace almost doubles (hazard ratio; 95% CI: {hr_lex_a}–{hr_lex_b}).',

    f4_nota='Joint Cox model (concordance = 0.77); the effect of initial fertility is stronger in the first decades.',
    f5='Fig. 5 · Of the 20 countries most like Brazil in 1950, only Thailand reached 2.1 earlier',
    f5_leg=['observed', 'projection'], f5_nao='not by 2100',
    f5_sub='closest on the four standardized measures in 1950',
    nomes={76: 'Brazil', 764: 'Thailand', 212: 'Dominica', 796: 'Turks and Caicos', 784: 'UAE', 170: 'Colombia', 792: 'Türkiye',
           634: 'Qatar', 132: 'Cabo Verde', 222: 'El Salvador', 484: 'Mexico', 218: 'Ecuador', 604: 'Peru', 638: 'Réunion', 710: 'South Africa',
           748: 'Eswatini', 72: 'Botswana', 426: 'Lesotho', 288: 'Ghana', 894: 'Zambia', 768: 'Togo'},

    sec4='Conclusion',
    fim='1950 matters, but it does not decide alone',
    fim_texto='**Yes, they take longer:** {dif} years separate the extreme groups. But countries that were alike in 1950 went different ways (Fig. 5): '
              'Brazil reached 2.1 in {br}; South Africa is expected to do so in {africa}; Togo, not by 2100.',
    limites='**Limitations:** {projetadas} of the {chegadas} post-1950 crossings come from the Medium projection ({nunca} countries do not reach 2.1 by 2100). Births were under-registered in 1950. Data are national averages, and association does not prove cause.',
    proximo='**Next step:** test female schooling, urbanization and access to television. In Brazil, fertility was lower where soap operas reached.²',
    refs='Data: UN, World Population Prospects 2024, population.un.org/wpp. ¹ Lee (2003), J. Econ. Perspectives 17(4). ² La Ferrara, Chong and Duryea (2012), AEJ: Applied 4(4). '
         'Photos: Wikimedia Commons, CC0 (Xavier de Almeida family, 1945; Thiago Cerqueira, 2017; Wilfredo Rodríguez, 2014). Map: Natural Earth. '
         '**AI use statement:** During the project, the team used the tools Claude (Anthropic) and ChatGPT (OpenAI) as support in writing code, in the layout, and in revising and translating the texts. '
         'The research question, methodological choices, analyses, conclusions and poster design were defined and reviewed by the students, under faculty guidance.',
)
