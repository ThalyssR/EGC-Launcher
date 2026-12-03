# EGC 0.1.11 — candidata, NÃO aprovada
- Feche os launchers e extraia o patch em uma cópia da 0.1.10; reconfigure community.json se necessário. O Client ID público está preenchido. Não execute junto da DEV (portas locais iguais).
- O código remove credenciais offline residuais e consulta perfil e entitlements Minecraft. Assinaturas/benefícios específicos podem ser rejeitados até validação real. O teste real depende da aprovação do Client ID.
- A API pública serve somente o catálogo; amigos, chat, party, integração plugin e Quick Play estão desativados. Clientes antigos não ganham acesso ao chat mesmo se tentarem chamar a API. O jogo oficial conserva seus controles nativos. Não distribua mods de chat que burlem tais controles. O painel administrativo privado continua separado.
- A aprovação do Minecraft não garante acesso às APIs Xbox de privacidade. Solicite orientação oficial antes de habilitar recursos sociais. Não declare que a integração foi concluída.
- Fonte sem binário nativo C#; recuperação e auditoria de licenças continuam pendentes. Não publique o ZIP de servidor, credenciais, tokens, dados ou logs.

Teste de Windows/WebView, autenticação real e hospedagem ainda pendentes.
