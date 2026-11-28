# SurrounDead — Smart Sort

**Briefing de desenvolvimento para Codex**  
**Escopo:** V1 · mod de qualidade de vida para PC  
**Estado:** especificação inicial; integração com o jogo ainda não validada

## 1. Objetivo

Desenvolver um mod para SurrounDead que organize automaticamente o conteúdo de um inventário em grade com uma única tecla e permita fixar itens por meio do menu de contexto nativo.

O problema a resolver é simples: durante o loot, o jogador transfere itens para mochilas, malas ou caixas sem se preocupar com a disposição. Ao pressionar uma tecla, espera encontrar itens iguais juntos, itens semelhantes próximos, pilhas consolidadas e espaço livre menos fragmentado. Itens fixados permanecem onde estão.

O mod deve parecer uma extensão discreta do jogo, não um novo sistema de gerenciamento de inventário. Não alterar as mecânicas de sobrevivência, capacidade, peso ou restrições originais.

## 2. Escopo funcional da V1

### F01 — Organizar container por atalho

- Tecla inicial sugerida: `F8`, configurável por arquivo. Verificar conflitos com o jogo e outros mods.
- Com a interface de inventário aberta, identificar o container sob o cursor, inclusive quando o cursor estiver sobre um item ou célula vazia de sua grade.
- Aplicar a organização somente àquele container. Considerar mochilas, malas, caixas, inventários de roupas e demais grades compatíveis, inclusive containers aninhados que estejam abertos.
- Se não houver um alvo válido ou inequívoco, não executar nada. Nunca escolher outro container por aproximação.
- Não organizar slots de equipamentos, atalhos, crafting ou outros elementos que não representem grades de armazenamento elegíveis.
- Não mover itens entre containers. O conteúdo de uma mochila dentro de outra deve permanecer intacto; a mochila pode ser reposicionada como uma unidade se não estiver fixada.
- Não executar durante drag-and-drop, fechamento de inventário ou outra operação incompatível. Bloquear reentrância enquanto uma organização estiver em andamento.

**Fluxo esperado:** abrir o inventário → passar o cursor sobre a grade desejada → pressionar F8 → verificar os itens agrupados, sem abrir qualquer painel adicional.

### F02 — Consolidação de stacks

- Unir pilhas de itens efetivamente compatíveis segundo as regras nativas do jogo, respeitando o limite de cada stack.
- Preencher pilhas incompletas antes de criar ou manter pilhas adicionais, quando permitido.
- Não presumir compatibilidade por nome, aparência ou categoria. Considerar atributos que o jogo utilize para distinguir itens, como durabilidade, qualidade, estado ou outros metadados.
- Exemplo hipotético: três pilhas de 4, 7 e 6 unidades, com limite 10, tornam-se duas de 10 e 7, se forem compatíveis.
- Não utilizar itens fixados como origem nem destino de consolidação na V1. Isso mantém tanto sua posição quanto sua quantidade intactas durante o sort.

### F03 — Agrupamento e encaixe espacial

- Agrupar primeiro por categoria e, dentro dela, por tipo/definição do item. Itens idênticos devem ficar próximos sempre que a geometria permitir.
- Ordenar por tamanho de forma configurável: `largest_first`, `smallest_first` ou `none`. Aplicar a preferência dentro de cada categoria, preservando a proximidade dos tipos iguais; usar área em células e critérios estáveis de desempate.
- Permitir rotação automática apenas quando a operação for suportada pelo jogo e pelo item.
- Preferir grupos compactos, evitar espalhar itens iguais e concentrar o espaço livre quando possível.
- Usar as dimensões e restrições reais de cada grade. Não presumir que toda grade seja retangular, única ou uniformemente acessível.
- A ordem de leitura padrão proposta é de cima para baixo, da esquerda para a direita. A disposição deve ser determinística quando o estado e a configuração forem iguais.
- Não exigir que a organização seja matematicamente ótima. Uma solução válida, rápida e previsível é suficiente.
- Se não houver plano válido e executável, não iniciar alterações. Se houver falha após o início, interromper, verificar o estado real e aplicar somente recuperação comprovadamente segura (ver seção 5).

### F04 — Fixar e desafixar itens

Adicionar uma opção ao menu de contexto nativo de cada item em uma grade elegível:

- `Pin Item` — fixa a instância selecionada.
- `Unpin Item` — remove a fixação dessa instância.

Regras:

- Fixação protege o item contra movimentação, rotação, transferência automática e alterações de stack efetuadas pelo mod.
- Fixação não bloqueia ações manuais do jogador, como usar, mover, consumir ou descartar o item.
- Ao mover manualmente um item fixado, a fixação acompanha sua instância, se o jogo fornecer identidade confiável. A posição protegida passa a ser a posição atual, não a antiga.
- Se o item deixar de existir, remover a referência obsoleta. Nunca aplicar a fixação a outro item apenas porque tem o mesmo tipo ou ocupa a mesma célula.
- Exibir um pequeno ícone de alfinete no item, se a integração nativa permitir. O texto do menu deve refletir o estado real mesmo que o indicador visual ainda não seja viável.
- Preservar fixações entre sessões somente se houver identificadores persistentes confiáveis, com separação por save/personagem quando aplicável. Na ausência deles, usar fixação por sessão e documentar a limitação; não adotar uma identificação persistente insegura.

### F05 — Configuração global

Não construir painel de configurações. Utilizar arquivo de configuração simples, com valores padrão e validação de entradas.

Exemplo conceitual (`config.lua`; nomes abaixo são próprios do mod, não da API do jogo):

```lua
return {
    sortKey = "F8",
    autoStack = true,
    autoRotate = true,
    groupIdenticalItems = true,
    groupByCategory = true,
    sizeOrder = "largest_first",
    persistPinnedItems = true,
    debug = false
}
```

Se `persistPinnedItems` estiver ativo, mas a persistência não for suportada com segurança, registrar a limitação e manter o modo por sessão. Validar a tecla e demais opções; não executar com configuração inválida de forma silenciosa.

## 3. Fora do escopo

Não implementar nesta V1:

- Transferência em massa entre containers, quick dump ou redistribuição automática de loot.
- Gerenciamento global de armazenamento da base.
- Perfis personalizados por container ou editor de prioridades de categorias.
- Pesquisa global, renomeação de containers ou inventário alternativo.
- Janela própria, painel, botões adicionais nas barras dos containers ou simulador web dedicado.
- Organização automática contínua, sem ação explícita do jogador.
- Alterações de capacidade, peso, limite de stack, equipamentos, loot, atributos ou regras do jogo.

A preferência anterior por organização por tamanho será mantida como configuração global. Perfis personalizados foram retirados para simplificar o projeto. Não criar roadmap de expansão antes de finalizar o escopo atual.

## 4. Estratégia técnica

### Stack proposta

- UE4SS compatível com a versão efetivamente instalada do SurrounDead.
- Lua como linguagem principal.
- Git para versionamento e testes unitários em Lua para o núcleo independente do jogo.
- Ferramentas de inspeção do UE4SS para discovery em runtime; FModel apenas se necessário para inspeção de assets.

Não introduzir C++, editor Unreal, hooks de baixo nível ou dependências adicionais sem necessidade demonstrada. Se a integração do menu exigir outra abordagem, documentar evidências e alternativas antes de ampliar a stack.

### Discovery obrigatório

Confirmar versão do jogo, engine, caminho da instalação, versão do UE4SS e método correto de carregamento de mods. Não assumir que versões ou caminhos encontrados em tutoriais antigos são válidos.

Investigar:

| Área | Evidência necessária |
|---|---|
| Inventário | Classes, componentes e representação real das grades. |
| Container sob o cursor | Widget ou método confiável para resolver a grade em foco, inclusive nested containers. |
| Item | ID de instância, ID de definição, categoria, dimensões, rotação, posição e quantidade. |
| Regras | Compatibilidade e limites de stack, restrições de armazenamento e movimentação. |
| Operações | Funções nativas, assinaturas, argumentos, retorno e mecanismos de confirmação. |
| Interface | Construção do menu de contexto, callbacks, atualização visual e ciclo de vida dos widgets. |
| Persistência | Identidade estável de itens e saves após salvar e recarregar. |

Há pistas anteriores sobre um sistema denominado `Jig` e uma função denominada `EventOnInventoryAction`. São pontos de investigação, não APIs confirmadas neste briefing. Verificar existência, assinatura e comportamento na instalação local antes de utilizá-las.

Referências iniciais (verificar disponibilidade, atualidade, compatibilidade e licença):

- UE4SS: https://github.com/UE4SS-RE/RE-UE4SS
- Documentação: https://docs.ue4ss.com/
- AutoSortLoot: https://www.nexusmods.com/surroundead/mods/138
- Nested Inventory Native: https://www.nexusmods.com/surroundead/mods/127
- Pesquisa comunitária SDO: https://github.com/DatGuySnowfox/SDO

Usar os mods existentes como referência técnica quando seus arquivos estiverem disponíveis legitimamente. Não copiar código ou redistribuir assets sem licença compatível. Não contornar autenticação, DRM ou restrições de download.

### Arquitetura mínima

Separar o núcleo de ordenação (Lua puro) do adaptador do jogo (UE4SS). Não espalhar nomes de classes, hooks ou chamadas da Unreal pelo algoritmo.

```text
surroundead-smart-sort/
├── README.md
├── AGENTS.md
├── docs/
│   ├── SPECIFICATION.md
│   ├── GAME_RESEARCH.md
│   ├── INVENTORY_API.md
│   └── TEST_PLAN.md
├── mod/
│   └── SmartSort/
│       ├── enabled.txt
│       └── Scripts/
│           ├── main.lua
│           ├── config.lua
│           ├── inventory.lua
│           ├── sorter.lua
│           ├── stacking.lua
│           ├── pins.lua
│           └── context_menu.lua
├── tests/
└── tools/
    └── deploy.ps1
```

Estrutura sugerida; ajustar ao mecanismo real de carregamento do UE4SS. Não criar abstrações vazias ou arquivos desnecessários. `inventory.lua` encapsula leitura, resolução do alvo e operações nativas; `sorter.lua` planeja sem efeitos colaterais; `stacking.lua` planeja consolidações; `pins.lua` gerencia identidade e persistência; `context_menu.lua` integra apenas as ações de fixação. O deploy deve ser explícito e não sobrescrever arquivos do jogo ou de terceiros.

## 5. Algoritmo e integridade

### Planejamento

1. Resolver o alvo e obter um snapshot de suas grades, itens, atributos, posições, stacks, restrições e fixações.
2. Reservar todas as células ocupadas por itens fixados e células indisponíveis.
3. Planejar consolidações compatíveis em memória, sem ainda mover ou alterar itens.
4. Classificar os itens restantes por categoria, tipo e tamanho conforme a configuração.
5. Calcular uma disposição válida usando uma heurística de encaixe em grade (por exemplo, busca por células livres com pontuação de proximidade e compactação). Considerar orientações válidas.
6. Avaliar o plano: nenhuma sobreposição, nenhum item fora dos limites, nenhum item omitido, todas as quantidades e atributos preservados e todos os pins respeitados.
7. Calcular uma sequência de operações nativas realmente executável. Não confundir uma disposição final válida com uma sequência de movimentações possível.

Usar heurística simples inicialmente. Se necessário, tentar um número limitado de estratégias alternativas, incluindo manutenção de posições atuais. Prioridades: integridade e restrições > fixações > possibilidade de execução > proximidade de tipos iguais > proximidade de categorias > tamanho/compactação. Evitar busca ilimitada ou bloqueio da thread do jogo.

### Execução segura

- Executar na thread/contexto exigido pelas APIs confirmadas. Usar as operações nativas de movimentação/stacking; não apagar e recriar itens ou escrever diretamente em estruturas de inventário sem mecanismo comprovado de integridade.
- Revalidar o snapshot antes de iniciar. Se o jogador modificar a grade ou o alvo se tornar inválido, abortar.
- Confirmar o resultado de cada operação antes de prosseguir. Atualizar referências após merges ou mudanças de instância.
- Não assumir que há transação, swap, rollback ou batch nativo. Investigar e testar cada mecanismo antes de depender dele.
- Em grades cheias, sem espaço temporário ou troca nativa segura, deixar de executar movimentações impossíveis. Nunca usar chão, outros containers, slots invisíveis ou armazenamento temporário improvisado.
- Em falha intermediária, parar, reler o estado, registrar a divergência e recuperar apenas por ações nativas válidas que tenham sido verificadas. Não prometer restauração atômica se a API não a oferecer. Nunca recriar itens para compensar uma falha.
- Comparar o estado final com o plano e verificar conservação das quantidades, dos atributos não alteráveis e dos conteúdos de containers aninhados. IDs de stacks consumidos podem desaparecer legitimamente em merges; isso não representa perda de unidades.

## 6. Roadmap e gates

Todos os goals fazem parte da V1, mas devem ser validados individualmente. Não antecipar funcionalidades em goals anteriores.

| Goal | Entrega | Critério de conclusão |
|---|---|---|
| G01 | Ambiente UE4SS | Mod mínimo carrega e registra uma tecla em log; sem alterar itens. |
| G02 | Discovery do inventário | Documentação de classes, propriedades, ações nativas e limitações com evidências. |
| G03 | Leitura e seleção do alvo | Snapshot de uma grade real; alvo sob cursor identificado sem ambiguidade; sem mutações. |
| G04 | Operações seguras | Mover e rotacionar um item e consolidar stacks compatíveis em save de teste, sem perda. Confirmar atualizações de UI. |
| G05 | Núcleo de sort | Agrupamento, tamanho, rotação, stacks e obstáculos fixos passam em testes Lua offline. |
| G06 | Atalho | Executar o plano via tecla sobre diferentes containers reais, preservando os demais. |
| G07 | Menu de contexto | `Pin Item` / `Unpin Item` funcionam para a instância correta, sem duplicar entradas. |
| G08 | Estado e indicador | Indicador discreto e persistência quando comprovadamente viável; fallback por sessão documentado. |
| G09 | Regressão | Matriz de testes executada; falhas conhecidas e compatibilidade registradas. |
| G10 | Release | Pacote instalável, README, configuração, instalação/desinstalação e changelog. Publicar somente mediante autorização. |

Se uma operação fundamental não puder ser validada, registrar o bloqueio e não avançar com uma implementação simulada apresentada como real. Quando um teste exigir interação manual no jogo, fornecer passos curtos, resultado esperado e instruções de coleta dos logs.

## 7. Matriz mínima de testes

| Cenário | Resultado esperado |
|---|---|
| Grade vazia ou com um item | Nenhuma alteração desnecessária. |
| Itens idênticos espalhados | Pilhas compatíveis consolidadas e tipos iguais próximos. |
| Mesma categoria, tipos diferentes | Grupos próximos, sem unir stacks incompatíveis. |
| Item rotacionável / não rotacionável | Respeitar orientação permitida e limites. |
| Preferências por tamanho | Aplicar prioridade configurada sem violar agrupamento e integridade. |
| Um ou vários itens fixados | Mesmas posições, orientações e quantidades. |
| Todos os itens fixados | Nenhuma alteração. |
| Dois itens iguais, apenas um fixado | Proteger somente a instância correta. |
| Item fixado movido manualmente | Proteger a nova posição, quando a identidade permitir. |
| Item fixado consumido/descartado | Não deixar fixação indevida em outra instância. |
| Grade cheia / movimentos cíclicos | Executar apenas sequência segura; abortar antes de alterações se impossível. |
| Container com mochila interna | Preservar integralmente o conteúdo interno. |
| Container interno aberto sob cursor | Organizar apenas a grade interna selecionada. |
| Restrição de item ou célula | Não violar a regra nativa. |
| Várias grades abertas | Organizar somente o alvo correto. |
| Cursor fora de grade ou inventário fechado | Nenhuma ação. |
| Tecla repetida / ação concorrente | Sem reentrância, perda ou duplicação. |
| Falha de operação nativa | Interromper com diagnóstico e recuperação segura, se possível. |
| Sort repetido | Disposição estável para o mesmo estado/configuração. |
| Salvar e recarregar | Fixações persistentes corretas, ou fallback por sessão claramente documentado. |
| Reiniciar/desinstalar o mod | O jogo e os saves continuam funcionais; nenhum item depende do mod para existir. |

## 8. Instruções de trabalho para o Codex

- Primeiro, leia esta especificação e inspecione o diretório de trabalho. Preserve arquivos existentes e alterações do usuário.
- Inicie somente G01 e G02. Identifique a instalação local, confirme a compatibilidade, prepare o mod mínimo e faça discovery de leitura. Não implemente o sort ou modifique inventários nesses goals.
- Antes de testes que alterem itens, exigir um save de teste e backup confirmado pelo usuário. Não modificar saves principais, executáveis ou assets originais.
- Não inventar nomes de classes, parâmetros ou logs. Diferenciar observação direta, hipótese e informação de terceiros em `GAME_RESEARCH.md` e `INVENTORY_API.md`.
- Registrar versão do jogo e UE4SS, métodos de teste, evidências reais, arquivos modificados, riscos e próximos passos. Não marcar um teste como aprovado sem executá-lo ou receber evidência adequada.
- Fazer commits pequenos por goal, se houver repositório Git disponível; não publicar código, arquivos do jogo ou releases sem autorização.
- Ao concluir cada goal, apresentar resumo objetivo do que foi entregue, comandos/testes executados e respectivos resultados, pendências e proposta do próximo goal. Não declarar o mod funcional apenas por compilar ou carregar.
- Quando o ambiente impedir acesso ao jogo, documentar exatamente o que falta e fornecer comandos ou passos manuais para o usuário. Não criar uma API fictícia para mascarar a ausência de acesso.

## 9. Definição de pronto da V1

A V1 está pronta quando um jogador pode despejar loot manualmente em uma mochila, mala ou caixa, passar o cursor sobre ela, pressionar a tecla configurada e encontrar os itens organizados por similaridade, com stacks consolidados e encaixe coerente. Pode também fixar/desafixar uma instância pelo menu de contexto e verificar que ela permanece protegida durante o sort. Nenhum item, atributo ou conteúdo interno é perdido ou duplicado, nenhum outro container é alterado e não há necessidade de aprender uma interface adicional.

A persistência entre sessões e o indicador visual são desejados; limitações técnicas comprovadas devem ser explicitadas antes da release. A capacidade de acionar o sort e de fixar itens pelo menu nativo é parte essencial do produto.

**Decisões iniciais ajustáveis:** nome Smart Sort, tecla F8, alvo sob o cursor, ordenação por tamanho padrão de maior para menor, configuração em Lua e proteção integral dos stacks fixados. A viabilidade das interfaces e APIs específicas ainda precisa ser demonstrada no jogo.
