# D Chat — versão local com contas e mensagens persistentes

Esta é uma aplicação de demonstração executável localmente com:
- cadastro e login de usuários;
- senhas armazenadas como hash;
- mensagens privadas persistidas em SQLite;
- atualização automática de mensagens entre usuários conectados;
- interface responsiva para computador e celular;
- integração opcional com API compatível com OpenAI (configuração padrão para xAI/Grok).

## Requisitos
- Python 3.10 ou mais recente
- Conexão com internet somente para instalar Flask e, se habilitada, chamar a API de IA.

## Instalação no Windows
1. Extraia o ZIP em uma pasta.
2. Abra a pasta no VS Code.
3. Abra o terminal integrado (`Terminal > Novo Terminal`).
4. Execute:

   ```powershell
   py -m venv .venv
   .venv\Scripts\activate
   python -m pip install -r requirements.txt
   python app.py
   ```
5. Abra `http://127.0.0.1:5000` no navegador.

Se `py` não funcionar, tente `python` no lugar de `py`.

## Primeiros passos
- Crie uma conta própria na tela inicial.
- Para testar mensagens entre contas no mesmo computador, abra uma janela normal e outra anônima e entre com contas diferentes.
- Contas de demonstração iniciais: `ana / ana123`, `lucas / lucas123`, `camila / camila123`. Troque essas senhas antes de qualquer uso além de testes.
- Os dados ficam em `dchat.db`, criado automaticamente na primeira execução.

## Habilitar IA (opcional)
Por padrão, a integração aponta para a API xAI/Grok, mas a IA só funciona quando você configura uma chave válida. Não coloque a chave dentro do código nem compartilhe o arquivo `.env` ou terminal com outras pessoas.

No PowerShell, antes de executar `python app.py`:

```powershell
$env:DCHAT_AI_API_KEY="SUA_CHAVE_API"
$env:DCHAT_AI_BASE_URL="https://api.x.ai/v1"
$env:DCHAT_AI_MODEL="grok-3-mini"
python app.py
```

Para outro provedor compatível com a API OpenAI, ajuste `DCHAT_AI_BASE_URL` e `DCHAT_AI_MODEL` conforme a documentação do provedor. A chave da API é cobrada pelo provedor conforme o seu plano e uso.

## Observações importantes de segurança
- Esta versão é para desenvolvimento e uso local. O servidor escuta somente em `127.0.0.1`.
- Não exponha o servidor diretamente à internet nem use dados confidenciais sem revisar segurança, HTTPS, proteção contra abuso, limitação de tentativas de login, gestão de sessões e configuração de produção.
- Para disponibilizar para várias pessoas pela internet, será necessário hospedar a aplicação em um servidor e configurar HTTPS, segredo persistente (`DCHAT_SECRET_KEY`), backups e controles de segurança.
- Chamadas de voz/vídeo e envio de arquivos reais não estão implementados. A atualização de mensagens é feita por consulta periódica, não por WebSocket.
