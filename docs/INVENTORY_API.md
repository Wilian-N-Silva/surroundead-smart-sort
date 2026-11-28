# API do inventário — referência consolidada

Rótulos: `[OBSERVADO]` visto por nós nesta instalação (data + versão) · `[TERCEIROS]` fonte externa ·
`[HIPÓTESE]` não testado. Somente `[OBSERVADO]` libera uso em código de produção.

Versão alvo: Steam build 26730515, UE 5.6, UE4SS v4.0.0 (ver `GAME_RESEARCH.md`).
Material bruto: `research/THIRD_PARTY_LEADS.md` (SDO/Nexus) e `research/UE4SS_NOTES.md`.

## Estado por área (spec §4, "Discovery obrigatório")

| Área | Estado | Melhor pista atual | Como validar |
|---|---|---|---|
| Inventário (classes, grades) | não observado | [TERCEIROS] grade = widget `JSIContainer_C`; item = widget `JSI_Slot_C`; estado autoritativo em `BP_JigComponent_C` (`MainJigContainers`) | CXX dump local (Ctrl+H) + F7 do discovery |
| Container sob o cursor | não observado | [TERCEIROS] `JSI_Slot_C.MouseEnter?`/`OnMouseEnter`, `ContainerMother`; `JSIContainer_C.CurrentSlotIndex` | F7 sobre item, célula vazia e grade aninhada; hook de `OnMouseEnter` |
| Item | não observado | [TERCEIROS] `ItemUniqueID` (FGuid), `JigDataAsset`/`ItemId`, `ItemType` (tag), `ItemDim`, `ItemRotated?`, `SlotIndex`, `ItemCount` | F7 + comparação com a UI |
| Regras (stack, restrições) | não observado | [TERCEIROS] `MaxStack`, `CanStack?`, `AbleToStackTo?`, `CompareItems`, `SupportedItemTypes`, `IsLocked?` | Observar stack manual (hooks) e itens com durabilidade diferente |
| Operações nativas | não observado | [TERCEIROS] UI: `MoveItemToIndexByItemRef`, `TrySwapItems`, `CombineItemRequest`; componente: `EventOnInventoryAction`, `SERVER_SameContainer_MoveToIndex`, `SERVER_RequestStackItem` | Hooks durante drag manual: qual caminho o próprio jogo usa e como confirma |
| Interface (menu de contexto) | não observado | [TERCEIROS] `JigContextMenuComp_C.OnJigItemRightClick`/`ProcessMenuOptions`; `JigContextMenuW_C.OptionsVB`, botões predefinidos por tag | Hook no clique direito; Live View do widget do menu |
| Persistência (identidade) | não observado | [TERCEIROS] `UniqueServerID` em `FContainerPickupsInfo`, salvo por `BP_JigMPComponentSave_C` | Comparar GUIDs antes/depois de salvar e recarregar (save de teste, G08) |

## Riscos identificados nas pistas

1. **Widget × estado autoritativo.** As funções do widget (`JSIContainer_C`) podem mudar só a UI. O
   componente (`BP_JigComponent_C`) tem caminhos SERVER/CLIENT/MC e `PendingRequests`. Mover pelo
   widget pode dessincronizar ou ser sobrescrito. O G04 deve usar o mesmo caminho que o drag manual
   usa, depois de observado.
2. **Widgets existem só com a UI aberta.** O snapshot depende de o inventário estar aberto, o que é
   compatível com o F01 (o sort só roda com o inventário aberto).
3. **Compatibilidade de stack.** `FindBestStackingItem` recebe apenas `ItemId`. Não serve como prova
   de compatibilidade por instância (durabilidade, stats, `CustomData`).
4. **Menu de contexto com botões fixos.** O dump mostra botões nomeados (`UseBtn`, `DropBtn`...) e
   nenhum ponto óbvio de extensão. Inserir `Pin Item` pode exigir criar um botão em `OptionsVB` em
   runtime. Ver a viabilidade no G07, documentando antes de ampliar a stack.

## Observações em runtime

_Nenhuma ainda. Preenchido após a sessão G02 (roteiro em `research/UE4SS_NOTES.md`)._
