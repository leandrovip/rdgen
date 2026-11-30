# VIP - build dos clientes Windows (Suporte VIP e VipDesk)

Compila o RustDesk com a marca VIP sem usar o servidor rdgen. Um unico workflow gera os dois apps, conforme o arquivo de configuracao escolhido.

## Como disparar
Actions -> `VIP - build Windows` -> Run workflow -> preencher:
- `config`: `vip/suportevip.json` (Suporte VIP, QuickSupport, so recebe conexao) ou `vip/vipdesk.json` (VipDesk, app dos tecnicos);
- `version`: versao do RustDesk (padrao `1.5.3`).

## Onde baixar
Na pagina da execucao, secao Artifacts: `<filename>-windows` (`suportevip-windows` ou `vipdesk-windows`), com `<filename>.exe` e `<filename>.msi`, guardado por 30 dias.

## Campos do JSON
- Como antes: `server`, `serverPort`, `key`, `apiServer`, `appname`, `filename`, `compname`, `urlLink`, `downloadLink`, `delayFix`, `xOffline`, `removeNewVersionNotif` e o bloco `custom` (vira o `custom_.txt`).
- `icon` (obrigatorio): caminho no repo do PNG do icone (ex.: `vip/icone-256.png`). Sem ele o build falha.
- `logo` (opcional): caminho no repo do PNG do logo da tela inicial. Se vazio ou se o arquivo nao existir, o passo e pulado.
- `privacy` (opcional): caminho no repo do PNG da tela de privacidade (janela topmost). Vazio ou ausente = pula.
- `themeColor`, `themeSurfaceLight`, `themeSurfaceDark`, `themeMeColor` (opcionais): cores hex; vazias = tema padrao do RustDesk.
- `contact` (opcional; so o `suportevip.json` usa): bloco de contato na tela inicial, abaixo da senha. Campos: `text` (texto clicavel), `subtext` (linha menor), `url` (aberta no navegador), `icon` (SVG no repo, ex.: `vip/whatsapp.svg`, obrigatorio quando ha `contact`), `textColor` (hex sem `#`). Sem `contact` o passo e pulado.
- Tema do Suporte VIP: fixo claro via `override-settings.theme = "light"`; o VipDesk nao define `theme` (segue o Windows). Cores aprovadas: `themeColor` C94F00, `themeSurfaceLight` FFF1E6, `themeSurfaceDark` 2A2D36, `themeMeColor` E55C00.
- Dentro de `custom`, para o modo QuickSupport (so recebe): `conn-type: "incoming"`, `disable-settings`, `disable-ab` e `disable-account` = `"Y"`. Nao usar `disable-installation` (precisamos instalar como servico). O VipDesk nao usa nenhum desses (conexoes nos dois sentidos, conta e catalogo ligados).

## Arquivos
- `vip/suportevip.json`, `vip/vipdesk.json`: configuracoes.
- `vip/icone-256.png`, `vip/vipdesk-icone-256.png`: icones (o do VipDesk ainda precisa ser adicionado).
- `vip/logo-suportevip.png`, `vip/logo-vipdesk.png`: logos (opcionais, a adicionar).

## Passos do original alterados
- Removidos: job `setup` (zip criptografado), download-artifact do zip, `Load Secrets`, `Finalize and Cleanup zip/json`, `Set rdgen value` (x2), job `cleanup`.
- Novo passo `Load VIP config`: le o arquivo do input `config` e exporta as mesmas variaveis de ambiente que o original lia do zip, mais as quatro de tema. Copia icone e logo para `RUNNER_TEMP` (o checkout do RustDesk apaga o workspace).
- `magick stuff`: copia o icone em vez de baixar de `/get_png`.
- `logo stuff`: copia o logo local (condicional) em vez de baixar.
- Removidos `zip dlls`, `sign dlls`, `unzip dlls`, `zip exe and msi`, `sign exe and msi`, `unzip exe and msi` (assinatura remota).
- Removidos `send file to rdgen server` e `send file to api server`; entra `upload-artifact` com nome `<filename>-windows`.
- Removido o input `zip_url`; removidas as envs `SIGN_BASE_URL` e `STATUS_URL`.
- `build-RustDeskTempTopMostWindow` chama `suportevip-topmost.yml` (recebe `config`; passo `Privacy screen (optional)` converte o PNG de `privacy` em `img.cpp`).

## Bloco de contato (vip/patches/contato.py)
Passo `contact block (WhatsApp)`, depois de `apply theme colors` e antes do build Flutter. O passo `Load VIP config` copia o SVG e o script para `RUNNER_TEMP` e exporta `VIP_CONTACT_*`. O script:
- copia o SVG para `flutter/assets/whatsapp.svg` (exige `assets/` declarado inteiro no `pubspec.yaml`);
- reescreve `loadPowered` em `flutter/lib/common.dart` (link clicavel com icone + linha secundaria). O widget novo **ignora** `hide-powered-by-me`; por isso o `suportevip.json` mantem `"Y"` (some o "powered by RustDesk") e o contato aparece mesmo assim. No VipDesk nao ha `contact`, o `loadPowered` original segue oculto por essa opcao;
- move o bloco `loadPowered` em `flutter/lib/desktop/pages/desktop_home_page.dart` para depois de `buildPasswordBoard`.

Falha o build (exit 1, mensagem clara) se uma ancora nao for encontrada: funcao `loadPowered` (corpo com `hide-powered-by-me` e `powered_by_me`), imports de `flutter_svg`/`url_launcher` em `common.dart`, `- assets/` no `pubspec.yaml`, o bloco `if (bind.isCustomClient()) Align(... loadPowered ...)` ou a linha `if (!isOutgoingOnly) buildPasswordBoard(context),`. Se uma versao nova do RustDesk mudar esses trechos, ajustar o script. Testado contra o 1.5.3.

## Atencao: nome sem espaco

O `app-name` (em `custom`) **nao pode ter espaco**: o instalador do RustDesk 1.5.3 monta `sc create {app_name} ...` sem aspas (src/platform/windows.rs, get_create_service), e "Suporte VIP" fazia a instalacao falhar sem mensagem (nenhum servico criado). Usar `SuporteVIP` (ou hifen). Vale tambem para `VipDesk`.
