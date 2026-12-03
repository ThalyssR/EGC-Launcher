# Revisão de publicação — EGC Launcher 0.1.10

## Pacotes
- EGC-GitHub-Fonte-0.1.10.zip: conteúdo para repositório de desenvolvimento inicialmente privado. Somente código do cliente e componentes necessários ao hub local; sem painel admin, configuração do Azure ou binários de terceiros. Extraia em uma pasta vazia. O arquivo community.json contém apenas valores públicos/vazios.
- EGC-Servidor-Privado-0.1.10.zip: servidor, painel e implantação. Envie apenas para sua VM, não aos jogadores. Segredos devem ser criados na VM, nunca no ZIP. O guia interno 0.1.7 continua válido para a arquitetura; use o nome novo do pacote ao enviar por SCP.
- EGC-0110-Correcao.zip: correção manual pequena para 0.1.9. Feche todos os launchers pela bandeja, extraia na pasta existente, substitua arquivos. Não substitui community.json nem dados do usuário.
- EGC-Launcher-Atualizacao-0.1.10.zip: payload para futura Release, renomeie para EGC-Launcher.zip. Não publique como versão pública antes de testar no Windows e concluir auditoria. O EXE nativo foi reaproveitado.

## Resultado da revisão
Inspeção dos ZIPs fonte, atualização e Windows 0.1.9 e servidor 0.1.7: nenhum arquivo admin.json, community-profiles.json, settings.json, .env real, PEM, chave privada ou SQLite encontrado. Busca por formatos comuns de tokens GitHub, JWT, chaves privadas e chaves de nuvem sem correspondências nos arquivos de texto do projeto; não é auditoria exaustiva. O runtime e executáveis não foram auditados binariamente. O fonte original do host WebView2 da versão 0.1.6+ não está disponível, portanto o projeto não é integralmente reproduzível. Verifique licenças de wallpapers e dependências antes de torná-lo público. A MIT se aplica apenas ao código próprio que pode ser licenciado.

A API pública rejeita admin/*, o painel privado escuta 127.0.0.1:37644 e exige chave via Authorization, Host e Origin específicos. O pacote de cliente não contém admin_site.py ou admin_web. Não publique a porta 37644 nem a encaminhe pelo Caddy/NSG. Use túnel SSH. A chave real fica somente no arquivo /etc/egc-hub.env (chmod 600, root), nunca em community.json ou logs. Gere chaves independentes com openssl rand -hex 32. O servidor 0.1.10 rejeita chaves de exemplo/não compatíveis no startup, e o modelo contém campos vazios. Se admin estiver vazio, o painel não inicia. O teste de formato não prova entropia: gere aleatoriamente.

Não envie %LOCALAPPDATA%/EGCLauncher, contas, tokens sociais, bancos, mundos, logs, credenciais de nuvem, .pem, .env, backups nem arquivos de configuração preenchidos com segredos. O .gitignore ajuda, mas não remove segredos já commitados. Rotacione credenciais expostas. Ative MFA/passkey, push protection e secret scanning quando disponíveis. Não publique a pasta instalada. O Client ID Microsoft não é segredo. O convite Discord no arquivo é público.

## Pendências antes de abrir ao público
- Obter fonte C# atual e compilar host com tratamento PermissionRequested: somente origem local exata da sessão, somente microfone, consentimento explícito, respeitar negação e permissões do Windows; não permitir automaticamente qualquer site. Testar no Windows.
- Testar autenticação real, WebRTC/TURN e integração de voz. Proteger registro e sinalização do hub público contra abuso e limitar consumo TURN. Auditar tokens sociais armazenados localmente e logs. Assinar atualizações independentemente; hash do GitHub não substitui assinatura.
- Conferir direitos de redistribuição dos assets, mods e dependências; não disponibilizar código/EXE como integralmente open-source até recuperar fonte do host. Nenhuma publicação foi feita.
