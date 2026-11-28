# AGENTS.md — SurrounDead Smart Sort

Regras para qualquer agente (Claude, Codex ou outro) que trabalhe neste repositório.
A fonte de verdade é `SMART_SORT_CODEX.md`. Em caso de conflito, a especificação prevalece; este
arquivo apenas consolida regras, restrições e metodologia dela e do ambiente local.

## 1. Produto em uma frase

Uma tecla (padrão `F8`) organiza **somente** a grade de inventário sob o cursor: consolida stacks
compatíveis, agrupa itens iguais e semelhantes e encaixa os itens de forma determinística. Itens
fixados pelo menu de contexto nativo (`Pin Item` / `Unpin Item`) não são tocados. Escopo completo em
`SMART_SORT_CODEX.md` §2; o que está fora do escopo, em §3.

## 2. Ambiente verificado (2026-11-27)

| Item | Valor | Evidência |
|---|---|---|
| Jogo | SurrounDead, Steam appid 1645820, buildid 26730515 | `steamapps/appmanifest_1645820.acf` |
| Instalação | `C:\Program Files (x86)\Steam\steamapps\common\SurrounDead` | listagem de diretório |
| Executável | `SurrounDead\Binaries\Win64\SurrounDead-Win64-Shipping.exe` | listagem de diretório |
| Engine | UE 5.6 (`++UE5+Release-5.6-CL-44394996`) | FileVersion do executável |
| Saves | `%LOCALAPPDATA%\SurrounDead\Saved\SaveGames` (Steam Cloud ativo) | listagem + `steam_autocloud.vdf` |
| UE4SS | v4.0.0 zDEV, `Win64\dwmapi.dll` + `Win64\ue4ss\` | SHA256 conferido com o release do GitHub |
| Lua local | nenhum interpretador instalado | `Get-Command lua` |

Atualize esta tabela quando o jogo ou o UE4SS mudarem de versão. Outra versão invalida as
evidências de runtime até que sejam revalidadas.

## 3. Regras invioláveis

1. **Não inventar.** Nenhuma classe, propriedade, função, assinatura, log ou resultado de teste sem
   evidência. Se algo não foi encontrado, escreva "não encontrado".
2. **Rotular a origem** de toda informação em `docs/`:
   - `[OBSERVADO]`: visto por nós nesta instalação (log, Live View, dump local), com data e versão.
   - `[TERCEIROS]`: veio de outro projeto ou mod (SDO, Nexus etc.), com fonte.
   - `[HIPÓTESE]`: inferência ainda não testada.
   Só `[OBSERVADO]` libera uso em código de produção.
3. **Segurança dos saves.**
   - Nunca modificar saves principais, executáveis, `.pak` ou assets do jogo.
   - Antes de qualquer teste que altere itens, exigir save de teste dedicado **e** backup confirmado
     pelo usuário. Backups ficam em `%USERPROFILE%\SurrounDead_SaveBackups\<timestamp>\` com
     `SHA256SUMS.txt`.
   - O Steam Cloud sincroniza saves; lembre o usuário disso antes de testes destrutivos.
4. **Pasta do jogo.** Só o UE4SS (já instalado, ver
   `%USERPROFILE%\SurrounDead_SaveBackups\UE4SS_INSTALL_MANIFEST.txt`) e as pastas de mod implantadas
   por `tools/deploy.ps1`. Não editar `ue4ss\Mods\mods.txt` nem arquivos de outros mods; o carregamento
   usa `enabled.txt` dentro da pasta do mod.
5. **Gates por goal** (§6 da especificação). Não implementar funcionalidade de um goal posterior antes
   de validar as dependências. Não apresentar implementação simulada como real. Bloqueio = registrar
   e parar.
6. **Nada de "aprovado" sem execução.** Um teste só passa com saída real ou evidência fornecida pelo
   usuário. Carregar ou compilar não significa que o mod funciona.
7. **Licenças.** Mods e repositórios de terceiros servem só de referência. Não copiar código nem
   redistribuir assets sem licença compatível (o SDO é AGPL-3.0: não copiar). Não contornar login,
   DRM ou restrições de download.
8. **Publicação.** Nada de push, release ou upload sem autorização explícita do usuário.

## 4. Stack e arquitetura

- UE4SS + Lua. Sem C++, editor Unreal, hooks de baixo nível ou dependências novas sem necessidade
  demonstrada e documentada (evidências + alternativas) antes.
- O **núcleo** (`sorter.lua`, `stacking.lua`) é Lua puro: sem `FindAllOf`, `RegisterHook`, nomes de
  classes Unreal ou qualquer API do UE4SS. Ele recebe um snapshot em tabelas Lua e devolve um plano.
- O **adaptador** (`inventory.lua`, `context_menu.lua`) concentra toda a interação com o jogo.
- `pins.lua` cuida da identidade e da persistência das fixações. Sem identificador persistente
  confiável, a fixação vale só para a sessão, e a limitação fica documentada.
- Não criar abstrações vazias nem arquivos sem uso. Crie cada arquivo de `mod/SmartSort/Scripts/` no
  goal que precisa dele.

Layout atual:

```text
SMART_SORT_CODEX.md        especificação (fonte de verdade, não editar sem pedido do usuário)
AGENTS.md                  este arquivo
docs/GAME_RESEARCH.md      ambiente, versões, métodos de discovery, log de sessões
docs/INVENTORY_API.md      classes/propriedades/funções do inventário, com rótulo de origem
docs/research/             material bruto (leads de terceiros, notas de API do UE4SS)
mod/SmartSort/             o mod (enabled.txt + Scripts/)
tools/deploy.ps1           deploy/remoção explícitos no UE4SS
tools/discovery/           mods somente leitura de discovery (nunca fazem parte da release)
tests/                     testes Lua offline do núcleo (G05)
```

## 5. Algoritmo e execução (resumo de §5)

Prioridades: integridade/restrições > fixações > execução possível > proximidade de tipos iguais >
proximidade de categoria > tamanho/compactação.

- Planejar tudo em memória. Validar o plano (sem sobreposição, nada fora dos limites, nada omitido,
  quantidades e atributos preservados, pins respeitados) **e** uma sequência de operações nativas
  executável antes de tocar em qualquer item.
- Executar só com operações nativas confirmadas, na thread exigida. Nunca apagar e recriar itens nem
  escrever direto em estruturas de inventário.
- Revalidar o snapshot antes de começar. Confirmar cada operação. Abortar se o estado divergir.
- Nunca usar chão, outro container, slot invisível ou armazenamento temporário improvisado.
- Não supor transação, swap, rollback ou batch nativo sem teste.
- Em falha: parar, reler, registrar, recuperar só com ações nativas verificadas.
- Determinismo: mesmo estado + mesma config = mesma disposição.
- Bloquear reentrância; não agir durante drag-and-drop ou com o inventário fechando.

## 6. Metodologia de trabalho

- Ler a especificação e o estado do repositório antes de agir; preservar alterações do usuário.
- Commits pequenos, um ou mais por goal, mensagem com o goal (`G01: ...`).
- **Sem coautoria de agentes.** Nenhum commit, PR ou release pode ter `Co-Authored-By` de agente,
  trailer "Generated with..." ou outra atribuição a IA. Autor e committer são sempre o usuário.
- Ao fechar cada goal, entregar: o que foi feito, comandos/testes executados com resultados reais,
  arquivos modificados, riscos, pendências e proposta do próximo goal.
- Quando um teste exigir o jogo, dar ao usuário passos curtos, resultado esperado e onde coletar logs
  (`Win64\ue4ss\UE4SS.log`).
- Divisão entre agentes: cada agente escreve só nos arquivos atribuídos a ele na tarefa; não editar
  arquivos que outro agente está alterando. Pesquisa bruta vai para `docs/research/`; a consolidação
  em `docs/INVENTORY_API.md` é revisada antes de ser tratada como referência.

## 7. Estado dos goals

| Goal | Estado |
|---|---|
| G01 Ambiente UE4SS | **aprovado** em 2026-11-27 (evidências em `docs/GAME_RESEARCH.md` §6) |
| G02 Discovery | em andamento: pesquisa de terceiros + mod de discovery somente leitura |
| G03–G10 | não iniciados |
