<p align="center">
  <img src="docs/banner.svg" alt="Monitor Papers, Please" width="100%">
</p>

<p align="center">
  <a href="https://github.com/deodatojunior/Monitor-Paper-Please/actions/workflows/testes.yml"><img alt="Testes" src="https://img.shields.io/github/actions/workflow/status/deodatojunior/Monitor-Paper-Please/testes.yml?branch=main&style=flat-square&label=testes"></a>
  <img alt="Windows" src="https://img.shields.io/badge/Windows-10%20%7C%2011-3a4a66?style=flat-square">
  <img alt="Python" src="https://img.shields.io/badge/Python-3.14-3a4a66?style=flat-square">
  <img alt="Modo Persistência" src="https://img.shields.io/badge/Modo-Persist%C3%AAncia-227744?style=flat-square">
  <img alt="Documentação nível 4" src="https://img.shields.io/badge/Documenta%C3%A7%C3%A3o-n%C3%ADvel%204-9a6a00?style=flat-square">
  <img alt="Jogo em português" src="https://img.shields.io/badge/Jogo%20em-portugu%C3%AAs-aa2222?style=flat-square">
</p>

Um painel que fica sobre o **Papers, Please**, lê os documentos na sua mesa e diz o que está errado, **o que apontar na inspeção** e se é caso de aprovar, recusar ou deter.

Ele só **olha a tela**. Não altera o jogo, não lê a memória dele e nunca carimba por você: a decisão continua sendo sua.

<p align="center">
  <img src="docs/cidade.png" alt="O painel manda deter: a cidade Bostan não pertence à Federação Unida" width="100%">
</p>

> [!IMPORTANT]
> **Até o momento, funciona somente no Modo Persistência, com a documentação no nível 4.**
> O modo história e os outros níveis têm regras e documentos diferentes, que o monitor ainda não conhece.

## Como rodar

### O que você precisa

| | |
|---|---|
| **Sistema** | Windows 10 ou 11 |
| **Jogo** | Papers, Please da Steam, em **português** |
| **Modo** | Persistência, documentação nível 4 |
| **Resolução** | Jogo em **1920 x 1080** (outras ainda não funcionam) |
| **Python** | [python.org](https://www.python.org/downloads/): na instalação, marque **Add Python to PATH**. Testado no 3.14 |

### Instalação

**1.** Baixe o projeto em **Code → Download ZIP** e extraia, ou use o Git:

```powershell
git clone https://github.com/deodatojunior/Monitor-Paper-Please.git
```

**2.** Dentro da pasta do projeto, instale o monitor (a única dependência é o Pillow):

```powershell
python -m pip install -e .
```

**3.** Abra o jogo e dê dois cliques em **`Abrir monitor.bat`**. Pelo terminal, o comando é `monitor-papers`.

O painel aparece sobre o mapa, à direita da cabine. O megafone, o relógio, a pontuação e a mesa ficam livres.

### Teclas

| Tecla | O que faz |
|:---:|---|
| **F8** | Oculta ou mostra o painel (útil para ver o mapa durante um ataque) |
| **F9** | Marca um erro: guarda a tela em `dados/correcoes/` para corrigir depois |
| **X** | Fecha o monitor |

## Como usar

1. Chame a pessoa e **abra todos os documentos na mesa**, um de cada vez se faltar espaço.
2. Abra o **cartaz de procurados** e deixe a foto do passaporte visível.
3. Abra o **áudio transcrito**, para ele conferir a entrevista.
4. Siga os passos do painel.

| Veredito | Significado |
|---|---|
| 🟢 **APROVAR** | Tudo o que ele consegue ler confere. Falta só você olhar o rosto |
| 🔵 **FALTA LER** | Ainda há documento fechado ou coberto |
| 🟠 **CONFERIR** | Suspeita: ele diz quais dois itens comparar |
| 🔴 **RECUSAR** | Falha certa: aponte, carimbe a RAZÃO e depois RECUSADO |
| 🔴 **DETER** | Documento falso ou contrabando, ou o botão DETER já está na mesa |

Quando você compara dois itens e o jogo responde **OS DADOS CONFEREM**, o aviso correspondente some sozinho.

<table>
  <tr>
    <td width="50%"><img src="docs/aprovar.png" alt="Painel verde: aprovar"></td>
    <td width="50%"><img src="docs/deter.png" alt="Painel vermelho: deter por selo falso"></td>
  </tr>
  <tr>
    <td align="center">Tudo confere</td>
    <td align="center">Selo falso: mistura os dois selos válidos</td>
  </tr>
</table>

## O que ele confere

- **Dados:** nome, número, validade e nacionalidade entre todos os documentos
- **Origem:** cidade emissora de cada país e distrito da identidade
- **Selos:** licença, visto de trabalho e garantia de asilo
- **Vacina:** pólio em dia
- **Pessoa:** rosto e foto, sexo, altura, peso e parte das descrições físicas
- **Digitais:** comparação com o registro e nomes alternativos
- **Procurados:** semelhança com as fotos do cartaz
- **Entrevista:** motivo e tempo de estadia contra a licença
- **Revista:** sexo e objetos escondidos, nos corpos que ele já conhece
- **Documento faltando:** qual regra do livro apontar

**Documentos:** passaportes dos sete países, identidade, licença de entrada, visto de trabalho, cartão de vacinação, autorização diplomática, garantia de asilo e registro de digitais.

## Limitações

- Só lê o que está **aberto e visível** na mesa.
- Barba, óculos e outros detalhes do rosto ficam para você conferir.
- As letras **Q** e **X** da identidade ainda não foram aprendidas: aparecem como `?`.
- O selo da autorização diplomática precisa ser comparado a olho.
- Ele pode errar. Na dúvida, inspecione antes de carimbar.

## Como funciona

```mermaid
flowchart LR
    A[Janela do jogo] --> B[Foto da tela]
    B --> C[Leitura dos documentos]
    B --> D[Rosto, digitais e revista]
    C --> E[Regras do livro]
    D --> E
    E --> F[Veredito e passos no painel]
```

O jogo é feito em pixel art, então cada letra tem sempre o mesmo desenho. O monitor reduz a tela ao tamanho original de 570 x 320 pixels e **reconhece cada letra pixel por pixel**, sem inteligência artificial e sem internet. Letra desconhecida vira `?`, e nunca um palpite.

## Estrutura do projeto

```text
Monitor-Paper-Please/
├── Abrir monitor.bat        atalho para abrir
├── pyproject.toml           configuração e dependências
├── src/monitor_papers/      o monitor
│   ├── monitor.py           ciclo principal
│   ├── sessao.py            o que se sabe da pessoa na cabine
│   ├── painel.py            painel sobre o jogo
│   ├── captura.py           foto da janela do jogo
│   ├── leitor.py            leitura das letras
│   ├── documentos.py        posição dos campos em cada documento
│   ├── regras.py            regras do livro
│   ├── veredito.py          decisão e passos
│   ├── pessoa.py, avisos_pessoa.py             medidas da pessoa e o que elas dizem
│   ├── rostos.py, procurados.py, aparencia.py, revista.py, digitais.py
│   ├── selos.py, nomes.py, entrevista.py, comparacao.py, advertencia.py
│   ├── pendencias.py, gravacao.py              o que falta ler e o que fica gravado
│   └── recursos/            letras e marcas que ele reconhece
├── testes/                  testes e telas reais de partidas
├── ferramentas/             aprender letras novas e gravar partidas
├── dados/                   o que o monitor grava enquanto você joga
└── docs/                    imagens deste README
```

### Testes

```powershell
python testes/testar.py
```

Deve terminar com `TODOS OS TESTES PASSARAM`. Cada assunto tem o seu arquivo e pode rodar sozinho: `python testes/testar.py rostos`. Eles também rodam sozinhos no GitHub a cada envio.

Para ensinar uma letra nova, acrescente a tela em `testes/telas/capturas/` e o texto certo em `ferramentas/treinar.py`, e rode `python ferramentas/treinar.py`.

## Encontrou um erro?

Aperte **F9** com o erro na tela e abra uma [issue](https://github.com/deodatojunior/Monitor-Paper-Please/issues) com a imagem criada em `dados/correcoes/` e o que o jogo respondeu.

## Licença

O código está sob a [licença MIT](LICENSE): pode usar, modificar e compartilhar, mantendo o aviso de autoria. Ela **não vale para as imagens do jogo** usadas nos testes e no reconhecimento, que pertencem ao criador do jogo.

---

<sub>Projeto de fã, sem vínculo com o criador do jogo. <b>Papers, Please</b> e suas imagens pertencem a Lucas Pope / 3909 LLC. É preciso ter o jogo para usar o monitor.</sub>
