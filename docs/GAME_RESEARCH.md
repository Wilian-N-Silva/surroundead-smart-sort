# Pesquisa do jogo — ambiente e método

Rótulos: `[OBSERVADO]` visto por nós nesta instalação · `[TERCEIROS]` fonte externa · `[HIPÓTESE]` não testado.

## 1. Ambiente (coletado em 2026-11-27, sem executar o jogo)

| Item | Valor | Rótulo / como foi obtido |
|---|---|---|
| Steam appid | 1645820 | [OBSERVADO] `appmanifest_1645820.acf` |
| Steam buildid | 26730515 | [OBSERVADO] idem |
| Depot manifest | 1645821 / 2307694283398894605 | [OBSERVADO] idem |
| Instalação | `C:\Program Files (x86)\Steam\steamapps\common\SurrounDead` | [OBSERVADO] informado pelo usuário e listado |
| Executável | `SurrounDead\Binaries\Win64\SurrounDead-Win64-Shipping.exe` (168 461 312 bytes, 2026-11-17) | [OBSERVADO] |
| SHA256 do executável | `2ED11BF39288E48B440D377C52ED7CF2B26E247A3D9A5AB3D52E85EB27991508` | [OBSERVADO] `Get-FileHash` |
| Engine | UE 5.6, `++UE5+Release-5.6-CL-44394996` | [OBSERVADO] FileVersion/ProductVersion |
| Conteúdo | um único `SurrounDead-Windows.pak` (1,6 GB), sem IoStore `.utoc/.ucas` | [OBSERVADO] |
| Mods prévios | nenhum (sem `dwmapi.dll`, `ue4ss`, `~mods` ou `LogicMods` antes da instalação) | [OBSERVADO] |
| Saves | `%LOCALAPPDATA%\SurrounDead\Saved\SaveGames\` (`SaveSlot\` com Player, PlayerInfo, Level...) | [OBSERVADO] |
| Steam Cloud | ativo (`steam_autocloud.vdf`) | [OBSERVADO] |

Observação: o SDO afirma que o jogo migrou de UE 5.3 para 5.6.1 em 2026-09-24 [TERCEIROS]. O executável
local foi modificado em 2026-11-17, então pode haver patch posterior ao dump deles.

## 2. Backup dos saves

- [OBSERVADO] Cópia integral de `SaveGames\` em
  `C:\Users\Wilian\SurrounDead_SaveBackups\20261127-221817\`, com `SHA256SUMS.txt` (11 arquivos).
- Somente cópia; nenhum save foi alterado.

## 3. UE4SS

| Item | Valor |
|---|---|
| Versão | v4.0.0 (release de 2026-11-12), build zDEV (inclui PDB, Types.lua, Docs, KismetDebugger, EventViewer) |
| Origem | `gh release download v4.0.0 -R UE4SS-RE/RE-UE4SS` |
| SHA256 | `02401c207b8fecfa0f38e8bf4df1d83ee87d7e190af2f02ca5d4bc7cd7c2ef8c` (igual ao digest publicado) |
| Compatibilidade declarada | Release notes: "Added support for UE Version 5.6 (#977)" [TERCEIROS] |
| Layout | `Win64\dwmapi.dll` (proxy) + `Win64\ue4ss\` (DLL, settings, Mods) |
| Desinstalação | apagar os dois itens; ou iniciar com `--disable-ue4ss` |
| Manifesto | `C:\Users\Wilian\SurrounDead_SaveBackups\UE4SS_INSTALL_MANIFEST.txt` |
| Settings | padrão do pacote (GUI console ativa, tecla `O`; hot reload desligado) |
| Carregamento do mod | pasta em `ue4ss\Mods\<Nome>\Scripts\main.lua` + `enabled.txt` (doc `installing-a-c++-mod.md`; `mods.txt` não é editado) |

**Ainda não verificado em runtime:** se o UE4SS v4.0.0 inicializa nesta build (scan de AOB/assinaturas).
Esse é o primeiro passo do G01.

## 4. Procedimento de teste G01 (manual, pelo usuário)

1. Com o jogo fechado: `powershell -ExecutionPolicy Bypass -File tools\deploy.ps1`
2. Iniciar o jogo pela Steam. A janela do console/GUI do UE4SS deve abrir junto.
3. No menu principal, pressionar `F8` duas vezes. Depois carregar um save, abrir o inventário e
   pressionar `F8` de novo.
4. Fechar o jogo e enviar
   `...\Win64\ue4ss\UE4SS.log` (ou as linhas com `[SmartSort]`, mais as primeiras ~80 linhas do log).

Resultado esperado: linhas `[SmartSort] loaded (version 0.0.1-g01)`, `[SmartSort] keybind registered: F8`
e `[SmartSort] key F8 pressed (#n)` para cada toque. Anotar também se `F8` dispara alguma ação do
próprio jogo.

## 5. Log de sessões de runtime

| Data | Versão jogo / UE4SS | O que foi feito | Resultado |
|---|---|---|---|
| 2026-11-27 22:23–22:25 | build 26730515 / UE4SS v4.0.0 (Git SHA 30afe5ff) | G01: usuário iniciou o jogo, apertou F8 no menu e em jogo com inventário aberto | **Aprovado** (ver §6) |

## 6. Evidências G01 — [OBSERVADO] `ue4ss\UE4SS.log`, 2026-11-27

- UE4SS inicializou nesta build: `[PS] Found EngineVersion: 5.6`, `Found BuildConfiguration: Shipping`,
  `PS scan successful`, `FName constructor verified`, `[HashTables] Self test passed`.
- Carregamento via `enabled.txt` funciona sem editar `mods.txt`:
  `Mod 'SmartSort' has enabled.txt, starting mod.`
- `[Lua] [SmartSort] loaded (version 0.0.1-g01)` e `[Lua] [SmartSort] keybind registered: F8`.
- 13 linhas `[Lua] [SmartSort] key F8 pressed (#1..#13)` entre 22:24:22 e 22:25:45 (menu e em jogo).
- `IsKeyBindRegistered(Key.F8)` não emitiu o aviso: nenhum outro mod do UE4SS havia registrado F8.
- Saves: os SHA256 dos 10 `.sav` depois da sessão são idênticos aos do backup `20261127-221817`.
- Aviso inofensivo do UE4SS: `Failed to expose size of 'class RC::Unreal::FObjectPtrProperty'`; só
  importa se o mod usar `FObjectPtrProperty` diretamente.

Efeitos colaterais observados do pacote UE4SS (não do Smart Sort):
- `BPModLoaderMod` criou a pasta vazia `SurrounDead\Content\Paks\LogicMods\` (registrada no manifesto).
- `CheatManagerEnablerMod` (habilitado por padrão) ativou o CheatManager:
  `[CheatManagerEnabler] Enabled CheatManager`. **Recomendado desabilitar** em `mods.txt` para não
  alterar o jogo; decisão do usuário, porque o arquivo pertence ao UE4SS.
- `ConsoleEnablerMod` ligou o console do UE em `Tilde` e `F10`.

Pendente: o usuário precisa confirmar se o próprio jogo reage ao F8 (o log não mostra isso).
