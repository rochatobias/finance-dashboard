# Regras Permanentes do Projeto (`finance-dashboard`)

Estas regras são sempre ativas ao modificar qualquer arquivo neste repositório.

## 1. Dinheiro e Contabilidade
* **Centavos inteiros obrigatórios:** todo valor monetário e cálculo derivado deve usar `int` em centavos (`amount_cents`). Nunca usar `float` para dinheiro (ex.: usar `amount_cents // 20`, nunca `int(0.05 * amount_cents)`).
* **Separação das 3 visões:** nunca misturar **Consumo por data da compra**, **Parcelas por fatura** e **Movimento de caixa**.
* **Resumo == Drill-down:** o total exibido em qualquer card ou barra deve vir da mesma função/query que alimenta o Livro-Razão ao clique, batendo ao centavo.
* **Sem dupla contagem:** `credit_card_payment`, `internal_transfer` e `investment` não entram na soma de consumo. Despesas sem categoria entram em `"Sem categoria"`.

## 2. Privacidade & Repositório Público (MIT)
* **Nunca commitar dados reais ou segredos:** proibido commitar `.env`, `.db`, `.ofx`, `.csv` reais, chaves de API, `chat_id`, e-mail pessoal ou números de conta.
* **Testes e exemplos 100% sintéticos.**
* **Fronteira de IA:** nunca enviar extratos bancários, saldos ou renda para APIs externas de LLM.
* **Pacote leve para Vercel:** `requirements.txt` não pode incluir `scikit-learn`, `scipy`, `pandas` ou `numpy`.

## 3. Ambiente & Qualidade
* **Python fixado em 3.12:** usar `uv venv --python 3.12 .venv` e rodar testes via `.venv\Scripts\pytest.exe`.
* **Windows PowerShell:** usar `npm.cmd` (em vez de `npm`) para evitar bloqueio de ExecutionPolicy em `npm.ps1`.
* **Design *Swiss Financial Ledger*:** fundo *Warm Paper* (`#F6F5F0`), superfícies `#FFFFFF`, bordas `1px #E4E2DA`, texto `#161615`, valores em `JetBrains Mono` com `font-variant-numeric: tabular-nums` alinhados à direita. Proibido gradientes neon, *glassmorphism*, emojis decorativos ou "estrelinhas de IA". Estados sempre identificados também por texto.
