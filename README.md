<div align="center">
  <img src="web/cat.svg" alt="Logo EGC Launcher" width="96" height="96" />
  <h1>EGC Launcher</h1>
  <p><strong>ElGatoCarioca · Minecraft Java Edition</strong></p>
  <p>Seus modpacks, suas instâncias, sua comunidade.<br />Your modpacks, your instances, your community.</p>
  <p>
    <img alt="Versão 0.1.23" src="https://img.shields.io/badge/vers%C3%A3o-0.1.23-a6ee66?style=flat-square&labelColor=17261b" />
    <img alt="Windows" src="https://img.shields.io/badge/platform-Windows-0078d4?style=flat-square" />
    <img alt="Licença MIT para o código próprio" src="https://img.shields.io/badge/code-MIT-a6ee66?style=flat-square&labelColor=17261b" />
    <img alt="Em desenvolvimento" src="https://img.shields.io/badge/status-in%20development-d6a85f?style=flat-square" />
  </p>
  <p><a href="#português-brasil">🇧🇷 Português (Brasil)</a> · <a href="#english">🇺🇸 English</a> · <a href="https://discord.gg/JVU9FdFrXY">Discord</a></p>
</div>

> **NÃO É UM PRODUTO OU SERVIÇO OFICIAL DO MINECRAFT. NÃO É APROVADO PELA MOJANG OU MICROSOFT NEM ASSOCIADO A ELAS.**
>
> **NOT AN OFFICIAL MINECRAFT PRODUCT OR SERVICE. NOT APPROVED BY OR ASSOCIATED WITH MOJANG OR MICROSOFT.**

<div align="center">
  <img src="web/forest.jpg" alt="Wallpaper do launcher: floresta e portal" width="48%" />
  <img src="web/meadow.jpg" alt="Wallpaper do launcher: vale e montanhas" width="48%" />
  <p><sub>Planos de fundo utilizados no launcher · Launcher backgrounds (not screenshots)</sub></p>
</div>

---

## Português (Brasil)

Launcher independente para Minecraft Java Edition, desenvolvido pela comunidade ElGatoCarioca.

**Em desenvolvimento / candidata à análise pública — sem aprovação ou endosso da Mojang ou da Microsoft.**

### <img src="web/block.svg" alt="" width="24" /> Sobre o projeto

O EGC Launcher é um projeto gratuito criado para facilitar a instalação de modpacks, o gerenciamento de instâncias, as atualizações e o acesso aos servidores da comunidade. A versão candidata pública está disponível para desenvolvimento e análise, e não como uma versão pronta para produção.

### Funcionalidades e situação atual

> **Status da candidata:** login Microsoft aguarda autorização e testes reais. Amigos, party e voz permanecem desativados.

| Funcionalidade | Situação |
| --- | --- |
| Catálogo de modpacks e gerenciamento de instâncias | **Implementado**; hospedagem do hub remoto pendente |
| Configuração de RAM por instância | **Implementada** |
| Perfis de visitante | **Limitados** a funções do launcher que não envolvem jogar, como consultar o catálogo |
| Autenticação Microsoft | **Implementada**; testes reais e autorização das APIs do Minecraft pendentes |
| Verificação de propriedade do Minecraft | **Implementada**; validação real pendente |
| Inicialização do jogo completo | **Exige licença válida** do Minecraft e perfil autenticado correspondente |
| Amigos, party e comunicação por voz | **Desativados** na candidata pública até a análise das permissões e requisitos de segurança do Xbox |
| Convites integrados de servidor e Quick Play | **Desativados** até a confirmação dos requisitos aplicáveis do Xbox |
| Atualizações automáticas do launcher | Dependem da configuração do repositório e da validação de segurança antes da distribuição |

### Autenticação e segurança dos jogadores

O login Microsoft utiliza o navegador do sistema e OAuth 2.0 com PKCE. O launcher não coleta senhas de contas Microsoft. O armazenamento de tokens previsto para Windows utiliza DPAPI; isso não protege um computador comprometido contra todas as ameaças.

O fluxo de inicialização verifica a licença e o perfil autenticado por meio dos serviços do Minecraft. Perfis de visitante não podem iniciar o jogo completo pela candidata. A alternativa de autenticação offline foi removida do fluxo de inicialização. Se a verificação da licença falhar, a inicialização do jogo deve ser bloqueada.

As funções sociais estão desativadas no backend do launcher e no hub da candidata até que seja estabelecido o acesso autorizado às permissões relevantes de privacidade, comunicação e multiplayer. A candidata pública não oferece serviço integrado de voz ou party. Os testes privados de desenvolvimento devem permanecer separados e não podem contornar as licenças do Minecraft nem as proteções das contas.

### Desenvolvimento e segurança

- O aplicativo já foi registrado na Microsoft; o acesso às APIs do Minecraft aguarda análise.
- Os testes no Windows, o login com contas reais, a implantação na nuvem e os testes de ponta a ponta ainda estão pendentes.
- O painel administrativo privado e suas credenciais não fazem parte deste pacote público de código-fonte.
- O código-fonte da janela nativa do Windows, a partir da versão 0.1.6, não está incluído na cópia disponível do fonte. Uma compilação nativa reproduzível e a assinatura do código estão pendentes.
- Não publique credenciais, tokens, dados de contas, chaves do servidor, pacotes privados do servidor ou dados locais do aplicativo.
- Revise as licenças das dependências, dos recursos visuais e os direitos de redistribuição dos mods antes de distribuir executáveis ou modpacks. Utilize somente fontes autorizadas de download do jogo.

### Comunidade e contato

Responsável pelo projeto: comunidade ElGatoCarioca (GitHub: [ThalyssR](https://github.com/ThalyssR)).

Repositório: https://github.com/ThalyssR/EGC-Launcher

Discord da comunidade: https://discord.gg/JVU9FdFrXY

E-mail público de contato do projeto: a ser informado pelo responsável antes da distribuição pública.

### Licença

O código próprio do projeto é licenciado sob a [licença MIT](LICENSE). Códigos de terceiros, recursos do jogo, imagens e dependências mantêm seus respectivos direitos e licenças. Minecraft e suas marcas associadas pertencem aos respectivos titulares.

- [EULA do Minecraft](https://www.minecraft.net/pt-br/eula)
- [Diretrizes de uso do Minecraft](https://www.minecraft.net/pt-br/usage-guidelines)

---

## English

Independent launcher for Minecraft Java Edition, developed by the ElGatoCarioca community.

**Development / public review candidate — not approved or endorsed by Mojang or Microsoft.**

### <img src="web/block.svg" alt="" width="24" /> About

EGC Launcher is a free project designed to simplify modpack installation, instance management, updates and access to community servers. The public candidate is published for development and review, not as a production-ready release.

### Features and current status

> **Candidate status:** Microsoft sign-in is pending API authorization and live testing. Friends, parties and voice remain disabled.

| Feature | Status |
| --- | --- |
| Modpack catalog and instance management | **Implemented**; remote hub deployment pending |
| Per-instance RAM settings | **Implemented** |
| Guest profiles | **Limited** to non-game launcher functions, such as browsing the catalog |
| Microsoft authentication | **Implemented**; live testing and Minecraft API authorization pending |
| Minecraft ownership verification | **Implemented**; live validation pending |
| Full game launch | **Requires a valid Minecraft entitlement** and matching authenticated profile |
| Friends, parties and voice communication | **Disabled** in the public candidate pending Xbox permission and safety review |
| Integrated server invites and Quick Play | **Disabled** pending applicable Xbox requirements |
| Automatic launcher updates | Requires repository configuration and security validation before distribution |

### Authentication and player safety

Microsoft sign-in uses the system browser and OAuth 2.0 with PKCE. The launcher does not collect Microsoft account passwords. The intended Windows token storage uses DPAPI; this does not protect a compromised computer against every threat.

The launch path checks the Minecraft entitlement and authenticated profile through Minecraft Services. Guest profiles cannot launch the full game through the candidate. Offline authentication fallback has been removed from the launch path. Game launch must fail if entitlement verification fails.

Social functionality is disabled at the launcher backend and candidate hub until authorized access to the relevant privacy, communication and multiplayer permissions has been established. The public candidate does not offer an integrated voice chat or party service. Any private development testing must remain separate and must not bypass Minecraft licensing or account safety controls.

### Development and security status

- Microsoft application registration has been created; Minecraft API access is pending review.
- Windows and real-account sign-in tests, cloud deployment and end-to-end testing remain outstanding.
- The private administration panel and its credentials are not part of this public source package.
- The native Windows host source from version 0.1.6 onward is not included in the available source snapshot. A reproducible native build and code signing are pending.
- Do not publish credentials, tokens, account data, server keys, private server packages or local application data.
- Review third-party dependencies, visual assets and mod redistribution rights before distributing binaries or modpacks. Only authorized game download sources may be used.

### Community and contact

Project maintainer: ElGatoCarioca community (GitHub: [ThalyssR](https://github.com/ThalyssR)).

Project repository: https://github.com/ThalyssR/EGC-Launcher

Community Discord: https://discord.gg/JVU9FdFrXY

Public development contact email: to be supplied by the maintainer before public distribution.

### License

The project's own code is licensed under the [MIT License](LICENSE). Third-party code, game assets, images and dependencies retain their respective rights and licenses. Minecraft and associated trademarks belong to their respective owners.

- [Minecraft EULA](https://www.minecraft.net/en-us/eula)
- [Minecraft Usage Guidelines](https://www.minecraft.net/en-us/usage-guidelines)

---

<div align="center">
  <img src="web/cat.svg" width="32" height="32" alt="EGC" />
  <p><strong>EGC Launcher · ElGatoCarioca</strong></p>
  <p><a href="https://github.com/ThalyssR/EGC-Launcher">GitHub</a> · <a href="https://discord.gg/JVU9FdFrXY">Discord</a></p>
</div>
