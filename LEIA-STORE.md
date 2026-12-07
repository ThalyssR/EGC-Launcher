# EGC Launcher — Microsoft Store (candidato)

Este ZIP contém apenas os arquivos para adicionar ao repositório **Oficial** (`ThalyssR/EGC-Launcher`). Não é o pacote MSIX compilado. Não use na DEV. Não substitua a pasta do projeto por este ZIP inteiro: extraia sobre os fontes atuais, preservando os arquivos existentes. A edição EXE continua com seu workflow `main.yml` e seu sistema de atualizações.

## Gerar o MSIX pelo GitHub (recomendado)

1. Extraia este ZIP na raiz do repositório Oficial, ao lado de `common.py`.
2. No GitHub Desktop, confira as alterações, faça Commit to main e Push origin. Não publique a pasta `python/` nem arquivos de contas. A pasta `.github` deve ser incluída. O workflow normal do EXE pode também iniciar com o push; ele mantém suas regras de publicação existentes.
3. Abra https://github.com/ThalyssR/EGC-Launcher/actions e selecione **EGC Launcher Microsoft Store** (não EGC Launcher CI).
4. Clique **Run workflow**, branch `main`, e confirme. Ao concluir com sucesso, abra essa execução e baixe o artifact **EGC-Launcher-Store-MSIX**.
5. Extraia o artifact. Para a versão 0.1.24, o arquivo de envio é `EGC-Launcher-Store-0.1.24-x64.msix`. O `.sha256` é só para verificação, não para enviar à Store.

O workflow não publica na Store e não cria uma Release do EXE. O MSIX é gerado sem assinatura para o Partner Center. A Microsoft assinará o pacote aprovado para distribuição pela loja; isso não assina o EXE comum. Não distribua esse pacote não assinado como instalador para amigos.

## Gerar localmente (opcional)

O projeto precisa de `python/python.exe` e `python/pythonw.exe` 3.12 x64, dependências de `requirements.txt`, SDK WebView2 e Windows SDK com MakeAppx.exe, além do compilador .NET Framework. O ZIP original fornecido tem o runtime Python e os DLLs WebView2. Execute `Criar-MSIX.cmd`; o resultado fica em `dist/store/`. Se o Windows impedir a execução do script, prefira o Actions. Não desative proteções de segurança. O script verifica a presença do runtime e compila a janela nativa e o ponto de entrada sem reutilizar o bootstrap que extrai binários em AppData.

## Identidade e versão

- Name: `EgcDEV.EGCLauncher`
- Publisher: `CN=95FB5F67-574C-4579-949A-885F7EDF6E09`
- PublisherDisplayName: `EgcDEV`
- Store ID: `9NJBSZDWPT31`
- Plataforma: Windows Desktop x64; Windows 10 build 19041 ou posterior; requer WebView2 Runtime.
- Versão exibida do launcher: a do `common.py`.
- Versão do pacote Store: `major+1.minor.patch.0` (a Microsoft exige o primeiro número diferente de zero e o quarto zero para esta modalidade). Exemplo: launcher `0.1.24` → pacote `1.1.24.0`. O mapeamento permanece monotônico e não precisa ser editado manualmente. Não reutilize números de pacote já enviados para a mesma arquitetura.

## Diferenças da edição Store

A preparação ocorre em diretório temporário e não altera os fontes do EXE normal. A edição Store inicia o runtime empacotado, ignora `active.json` e não instala atualizações do launcher pelo GitHub. Não registra inicialização automática no registro do Windows. Os arquivos de usuário ficam na área de dados própria `EGCLauncher-Store` (o Windows pode redirecionar AppData dentro do pacote). A instalação da loja não migra contas, mundos ou modpacks da edição EXE. Evite executar ambas simultaneamente: a autenticação e a interface local usam as mesmas portas 37643/37644. O código de jogo e a verificação de licença Microsoft/Minecraft são preservados. As dependências Python necessárias vêm no pacote; não há fallback de instalação de código via pip nessa edição. A instalação dos modpacks ainda usa o catálogo original e deve ser validada.

O arquivo `tests/friend-online.test.cjs` também repõe o teste ausente chamado pelo workflow `main.yml` do ZIP recebido. Não foi necessário alterar o workflow normal.

## Partner Center — antes de enviar para certificação

- Inicie o rascunho de envio e carregue o MSIX na seção Pacotes após a compilação e validação no Windows. Faça uma distribuição de teste/flight se disponível, ou teste localmente com um certificado de teste legítimo, sem enfraquecer a proteção do Windows. Não confunda um certificado de teste com assinatura pública da Store.
- Preencha preço gratuito, idiomas realmente suportados, screenshots reais, URL da política de privacidade atualizada e termos de uso. Informe que o EGC é independente de Mojang/Microsoft e exige licença válida de Minecraft Java para jogar; conexão de internet e WebView2 Runtime são necessários. Descreva claramente downloads de Java, mods e jogo e a conta externa Microsoft. Confira a classificação de categoria (a Store tem regras específicas para produtos que entregam versões de jogos de uma única franquia) e a classificação etária.
- Capacidade restrita `runFullTrust`: necessária para o launcher desktop iniciar o processo Python, hospedar a janela WebView2, armazenar instâncias locais e iniciar o Java/Minecraft. Executa como usuário atual, sem elevação solicitada. A Microsoft precisa aprovar o uso; descreva o comportamento real e não omita downloads, integração social ou voz.
- Verifique direitos de distribuição dos mods, imagens, sons e bibliotecas, termos do Minecraft e regras de modding/UGC (incluindo denúncia e moderação). Valide o hub social, permissões de voz/multiplayer e privacidade. O pacote preserva essas funcionalidades atuais, não certifica que elas estejam autorizadas. Revise consentimento e Rich Presence. Se não estiverem conformes, devem ser adequadas antes de enviar.
- Valide instalação limpa, abertura da interface, login Microsoft e callback local, licença, modpack, Java, áudio, amigos/party, encerramento, reinstalação e atualização pela Store. Verifique o pacote com Windows App Certification Kit (WACK). Nenhuma dessas verificações reais de Windows foi executada neste ambiente Linux.

Documentação oficial:
https://learn.microsoft.com/windows/apps/publish/publish-your-app/msix/app-package-requirements
https://learn.microsoft.com/windows/apps/publish/publish-your-app/msix/upload-app-packages
https://learn.microsoft.com/windows/apps/publish/store-readiness-checklist
https://learn.microsoft.com/windows/apps/publish/store-policies

## Validação feita nesta entrega

Fonte Oficial recebido: 44 testes Python executados (41 aprovados, 3 exclusivos DEV ignorados). Teste de presença: 8 casos passaram. Preparação do staging usando o runtime fornecido, sintaxe Python/JavaScript, estrutura XML e YAML, identidade, dimensões dos PNG e bloqueio da atualização interna e do pip verificados. O MakeAppx, compilador C#, assinatura, WACK, instalação e submissão não foram executados: exigem ambiente Windows/Partner Center. Candidato não certificado.
