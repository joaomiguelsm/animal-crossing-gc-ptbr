# Animal Crossing (GameCube — USA / `GAFE01`) — Tradução PT-BR

Projeto de localização em **português brasileiro** para *Animal Crossing* (Nintendo GameCube, `GAFE01`), testado também no port nativo de PS Vita [ACGC-Vita-Port](https://github.com/Brendonm17/ACGC-Vita-Port) criado por [@Brendonm17](https://github.com/Brendonm17).

A proposta é adaptar piadas, trocadilhos, gírias e expressões para a cultura brasileira, mantendo os nomes de **locais originais** e **NPCs especiais** e localizando nomes de **peixes, insetos e itens** — sempre respeitando os códigos de controle e os limites fixos de buffer do jogo.

> **Aviso legal:** Este repositório contém apenas scripts Python, glossário e arquivos JSON com as traduções autorais. Nenhuma ROM, ISO, VPK, textura ou texto original extraído do jogo é distribuído aqui. Você precisa da sua própria cópia legal de *Animal Crossing (USA, GAFE01)*.

## Créditos ao port de PS Vita

Esta tradução foi preparada e testada para funcionar no port nativo de **Animal Crossing (GameCube) para PS Vita**:

- **Port:** [ACGC-Vita-Port](https://github.com/Brendonm17/ACGC-Vita-Port)
- **Criador:** [Brendonm17](https://github.com/Brendonm17)

Todo o crédito pelo port, otimizações e camada de compatibilidade no PS Vita vai para o **Brendonm17** e os colaboradores listados no repositório oficial do [ACGC-Vita-Port](https://github.com/Brendonm17/ACGC-Vita-Port).

---

## Estrutura

```text
translation_work/
├── ac_codec.py              # Codec lossless (GAFE01), helpers de RARC e tabelas de ponteiros
├── extract.py               # Extrai as 11 tabelas da ISO e verifica round-trip 100% lossless
├── validate_and_inject.py   # Valida tags, acentos e buffers; gera uma nova ISO traduzida
├── GLOSSARY.md              # Diretrizes de localização, locais preservados e glossário PT-BR
└── translations/
    ├── message_data_ptbr.json
    ├── select_data_ptbr.json
    └── string_data_ptbr.json
```

## Progresso atual

| Tabela | Traduzidas | Escopo |
| :--- | ---: | :--- |
| `message_data` | 85 | Abertura ativa do trem com o Rover (`10950–10982`), cópia legada N64 (`1124–1156`) e menu inicial (`5106–5124`) |
| `select_data` | 122 | Opções de escolha do trem, menu inicial e comandos comuns (`0–79`, `111–112`, `116–118`, `195–229`, `435`, `487`) |
| `string_data` | 171 | Tempo, dias da semana, meses, **todos os insetos** e **todos os peixes** (locais e NPCs preservados) |

*(Total do jogo nas 11 tabelas: 23.793 entradas.)*

## Como usar

Requer **Python 3.10+** (apenas biblioteca padrão).

1. Aponte a variável de ambiente `AC_ISO_PATH` para a sua ISO original `Animal Crossing (USA).iso` (ou coloque-a em `Animal Crossing/data/AnimalCrossing/rom/Animal Crossing (USA).iso`):

   ```powershell
   $env:AC_ISO_PATH = "C:\caminho\para\Animal Crossing (USA).iso"
   ```

2. Extraia os textos e confirme o round-trip lossless (`23.793 / 23.793 OK`):

   ```powershell
   python translation_work/extract.py
   ```

3. Valide e gere a ISO traduzida (a ISO original **nunca** é modificada; o output sai em `translation_work/output/Animal Crossing (PT-BR Test).iso`):

   ```powershell
   python translation_work/validate_and_inject.py
   ```

## Notas técnicas

- O codec segue o mapeamento de `ACreTeam/ac-decomp` (`include/m_font.h` e `src/game/m_font_main.c_inc`), incluindo todos os 123 opcodes `0x7F` e tags `0x80`.
- As tabelas `*_table.bin` armazenam offsets de **fim** (`[end_0, end_1, ..., end_{N-1}]`), com `start_0 = 0` implícito.
- O `validate_and_inject.py` exige correspondência exata de sequência de tags `{CC:...}` / `{BTN}` / `{CLEAR}` / `{END}` / `{PLAYER}` / `{TOWN}` entre original e tradução, e respeita o limite individual `mMsg_MSG_BUF_MAX` (1.536 B) e o tamanho alocado de cada `.bin` no `RARC`.

## Referência técnica

- **Encoding e control codes:** [ACreTeam/ac-decomp](https://github.com/ACreTeam/ac-decomp)
