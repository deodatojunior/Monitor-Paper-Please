"""Primeiros nomes que costumam ser de homem ou de mulher. Serve so de pista: nome ambiguo ou desconhecido fica de fora."""
H = """aaron adam adolf adrian albert aldo alek aleksander aleksandr aleksei alexander alexei alfred ali anatoly anders andre andrei
andrew andrey anton antonio aron arthur artur atticus august bart benjamin bernard bogdan boris brian bruno carl carlos casper charles
christian christof christoffer christoph christopher claude constantin damian daniel david denis dieter dimitri dmitri dmitry dominik edgar eduard edward egor
emil enrique eric erik ernst eugene evgeny fabian felix feodor filip francis franz fred frederic frederick frederik fyodor gabriel
georg george gerard gregor gregory grigori gunther gustav hans harald harold heinrich helmut henrik henry herman hugo igor ilya isaac
itticus ivan jacob jacques jakob jakub james jaroslav jerome johan johann johannes john jonas jonathan jorge josef joseph juan julian
jurgen karl kaspar klaus konrad konstantin kristof kristofer kristoffer kristopher kurt lars lazlo laszlo leon leonid leopold lev louis luca lucas ludwig lukas marcel
marco marcus marek mario mark marko markus martin mateo mathias matthew max maxim michael michal miguel mihail mikael mikhail mikkel
miklos milan milos miroslav nathan nicholas nicolai nicolas niels nikolai nikolas nils olaf oleg oliver oscar oskar otto pablo pavel
pawel pedro per peter petko petr philip pierre piotr rafal rafael ralph raymond rene richard robert roger roland roman rudolf ruslan
samuel sean sebastian semyon sergei sergey sergio simon stanislav stefan stephan stephen steven sven tephan theodor thomas timothy tobias
tomas tomasz ulrich vadim valentin vasily victor viktor vincent vitaly vlad vladimir vladislav walter werner wilhelm william wojciech
wolfgang yakov yevgeny yuri yuriy zoltan""".split()
M = """abigail ada adriana agata agnes agnieszka alexandra alexandria alice alicia alina alisa amanda amelia ana anastasia andrea angela
angelina anita anna anne annette anya antonia astrid audrey aurora barbara beata beatrice bianca birgit brigitte carla carmen carol
carolina caroline catherine cecilia celia charlotte chloe christina christine clara claudia cordelia cornelia dagmar daniela danuta daria
diana dominika dora dorothy edith ekaterina elena eleonora elisa elisabeth eliza elizabeth ella elsa emilia emily emma erika esther eva
evelyn ewa fatima felicia fiona florence francesca freda frida gabriela galina gerda gertrude gloria greta hanna hannah heidi helen
helena helga hilda ilona ilsa inga ingrid irena irene irina iris isabel isabella ivana jacqueline jana jane janel janet janina jasmine
jennifer jessica joanna johanna josephine judith julia juliana juliet justina karen karin karina karla katarina katarzyna kate katerina
katherine katrin katrina katya kristen kristin kristina lara larissa laura lena lenka lidia lilia lily linda lisa lori louise lucia lucy
ludmila luisa lydia madeleine magda magdalena malgorzata margaret margarita margot maria marianne marie marina marta martha mary matilda
megan melissa mila milena miranda monica monika nadia nadya nancy naomi natalia natalie natalya natasha nicole nina nora oksana olga olivia
patricia paula paulina petra polina rachel raisa rebecca regina renata rita rosa rosalia rose roza ruth sabina sandra sara sarah selma
silvia simona simone sofia sonia sonja sonya sophia sophie stella stefania stephanie susan svetlana sylvia tamara tanya tatiana teresa
theresa ursula valentina valeria vanessa vera veronica veronika victoria viktoria violet virginia wanda yelena yulia yvonne zofia zoya""".split()
SEXO = {**{n: "M" for n in H}, **{n: "F" for n in M}}
for _n in set(H) & set(M):
    del SEXO[_n]


def sexo_do_nome(nome):
    """'Sobrenome,Nome' -> 'M', 'F' ou None."""
    return SEXO.get(nome.split(",", 1)[1].lower()) if "," in nome else None
