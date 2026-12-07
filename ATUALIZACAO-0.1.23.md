# EGC Launcher 0.1.23 — DEV

- Consulta manual usa manifesto estático publicado como asset; não usa `api.github.com`. Cache local de 60 s compartilhado entre instâncias, inclusive para falhas. Botão bloqueado durante consulta.
- SHA-256 e URL versionada validados. Mantém separação dos canais e autenticação existente. Não altera dados do usuário.
- Corrige mensagem de Java/pasta ausente no lançamento. Não confirma a origem do WinError 2 original.
- Diagnóstico: `%LOCALAPPDATA%\EGCLauncher-DEV\diagnostics`. Registra requisições observáveis a api.github.com via urllib/requests depois de carregar o motor, e localização de falhas de jogo. Não registra tokens, headers completos ou URLs. Não captura outros processos, todos os retries internos da biblioteca ou tráfego do hub. A causa das 60 requisições na 0.1.21 permanece não confirmada: os fontes anexados são 0.1.22, e nestes só há uma chamada direta ao endpoint de releases, manual. Catálogo remoto, dependência externa e IP compartilhado são hipóteses a verificar.
- Publicação cria assets com nome estável, manifesto e release `vX.Y.Z`. Não sobrescreve release existente. Aumente VERSION em common.py a cada release. Não precisa editar o nome do EXE no PowerShell.

## Publicar
Copie o conteúdo do ZIP para o repositório correspondente, incluindo `.github`. Não copie a pasta externa como subpasta. Preserve `.git` e seus arquivos locais. Envie commit ao main. O build gera artefatos; para publicar a DEV, execute manualmente o workflow com `publicar_dev` marcado, após testar. O fluxo DEV existente precisa suportar o asset; se o repo for privado, o cliente precisa de serviço de distribuição autenticado (não altere a visibilidade).

Usuários com a versão antiga podem precisar baixar o novo EXE manualmente uma única vez (o updater antigo ainda consulta a API e, na Oficial, o outro repositório). Não desinstale nem apague AppData. Verifique no Windows se o novo EXE inicia e reconhece instalações existentes. A compilação nativa não foi executada neste ambiente.
