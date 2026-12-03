# EGC Launcher 0.1.11

Independent launcher for Minecraft Java Edition, developed by the ElGatoCarioca community.

**Development / public review candidate — not approved or endorsed by Mojang or Microsoft.**

**NOT AN OFFICIAL MINECRAFT PRODUCT OR SERVICE. NOT APPROVED BY OR ASSOCIATED WITH MOJANG OR MICROSOFT.**

## About

EGC Launcher is a free project designed to simplify modpack installation, instance management, updates and access to community servers. The public candidate is published for development and review, not as a production-ready release.

## Features and current status

| Feature | Status |
| --- | --- |
| Modpack catalog and instance management | Implemented; remote hub deployment pending |
| Per-instance RAM settings | Implemented |
| Guest profiles | Limited to non-game launcher functions, such as browsing the catalog |
| Microsoft authentication | Implemented; live testing and Minecraft API authorization pending |
| Minecraft ownership verification | Implemented; live validation pending |
| Full game launch | Requires a valid Minecraft entitlement and matching authenticated profile |
| Friends, parties and voice communication | Disabled in the public candidate pending Xbox permission and safety review |
| Integrated server invites and Quick Play | Disabled pending applicable Xbox requirements |
| Automatic launcher updates | Requires repository configuration and security validation before distribution |

## Authentication and player safety

Microsoft sign-in uses the system browser and OAuth 2.0 with PKCE. The launcher does not collect Microsoft account passwords. The intended Windows token storage uses DPAPI; this does not protect a compromised computer against every threat.

The launch path checks the Minecraft entitlement and authenticated profile through Minecraft Services. Guest profiles cannot launch the full game through the candidate. Offline authentication fallback has been removed from the launch path. Game launch must fail if entitlement verification fails.

Social functionality is disabled at the launcher backend and candidate hub until authorized access to the relevant privacy, communication and multiplayer permissions has been established. The public candidate does not offer an integrated voice chat or party service. Any private development testing must remain separate and must not bypass Minecraft licensing or account safety controls.

## Development and security status

- Microsoft application registration has been created; Minecraft API access is pending review.
- Windows and real-account sign-in tests, cloud deployment and end-to-end testing remain outstanding.
- The private administration panel and its credentials are not part of this public source package.
- The native Windows host source from version 0.1.6 onward is not included in the available source snapshot. A reproducible native build and code signing are pending.
- Do not publish credentials, tokens, account data, server keys, private server packages or local application data.
- Review third-party dependencies, visual assets and mod redistribution rights before distributing binaries or modpacks. Only authorized game download sources may be used.

## Community and contact

Project maintainer: ElGatoCarioca community (GitHub: [ThalyssR](https://github.com/ThalyssR)).

Project repository: https://github.com/ThalyssR/EGC-Launcher

Community Discord: https://discord.gg/JVU9FdFrXY

Public development contact email: to be supplied by the maintainer before public distribution.

## License

The project's own code is licensed under the [MIT License](LICENSE). Third-party code, game assets, images and dependencies retain their respective rights and licenses. Minecraft and associated trademarks belong to their respective owners.

- [Minecraft EULA](https://www.minecraft.net/en-us/eula)
- [Minecraft Usage Guidelines](https://www.minecraft.net/en-us/usage-guidelines)
