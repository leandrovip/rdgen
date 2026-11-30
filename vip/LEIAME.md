# Suporte VIP - build do cliente Windows

Compila o RustDesk com a marca Suporte VIP sem usar o servidor rdgen.

## Como disparar
Actions -> `suportevip-windows` -> Run workflow -> informar a versao (padrao `1.5.3`) -> Run.

## Onde baixar
Na pagina da execucao, secao Artifacts: `suportevip-windows` (contem `suportevip.exe` e `suportevip.msi`, guardado por 30 dias).

## Configuracao
- `vip/suportevip.json`: servidor, chave, API, nome do app e o bloco `custom` (vira o `custom_.txt`). Senha permanente vazia (definida por maquina na instalacao).
- `vip/icone-256.png`: icone do cliente.

## Passos do original alterados
- Removidos: job `setup` (zip criptografado), download-artifact do zip, `Load Secrets`, `Finalize and Cleanup zip/json`, `Set rdgen value` (x2), job `cleanup`.
- Novo passo `Load Suporte VIP config`: le `vip/suportevip.json` e exporta as mesmas variaveis de ambiente que o original lia do zip.
- `magick stuff`: copia `vip/icone-256.png` em vez de baixar de `/get_png`.
- Removido `logo stuff` (sem logo customizado).
- Removidos `zip dlls`, `sign dlls`, `unzip dlls`, `zip exe and msi`, `sign exe and msi`, `unzip exe and msi` (assinatura remota).
- Removidos `send file to rdgen server` e `send file to api server`; entra `upload-artifact`.
- Removido o input `zip_url`; removidas as envs `SIGN_BASE_URL` e `STATUS_URL`.
- `build-RustDeskTempTopMostWindow` agora chama `suportevip-topmost.yml` (copia do original sem zip/GENURL/tela de privacidade).


## Atenção: nome sem espaço

O `app-name` (em `custom`) **não pode ter espaço**: o instalador do RustDesk 1.5.3 monta `sc create {app_name} ...` sem aspas (src/platform/windows.rs, get_create_service), e "Suporte VIP" fazia a instalação falhar sem mensagem (nenhum serviço criado). Usar `SuporteVIP` (ou hífen).
