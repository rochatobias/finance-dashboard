# Arquitetura & Especificação Técnica — `finance-dashboard` (*Swiss Financial Ledger*)

> Fonte única da verdade (*Single Source of Truth*) para implementação incremental por marcos do projeto `finance-dashboard` (Licença MIT).

---

## 0. Compromisso Arquitetural

* **Arquitetura alvo:** **Vercel (React PWA + Python 3.12 FastAPI) + Turso (SQLite na nuvem)**.
* **Runtime Python fixado:** **`Python 3.12`** via `uv venv --python 3.12 .venv` (alinhado ao runtime da Vercel e validado em teste automatizado).
* **Fronteira de privacidade e dados:**
  * O histórico financeiro estruturado mora no banco **SQLite** (local em desenvolvimento; **Turso** em produção com TLS e criptografia em repouso), protegido por autenticação de usuário único no FastAPI.
  * O upload web processa extratos OFX/CSV em memória no próprio FastAPI; o CLI offline processa extratos localmente com `scikit-learn` e sincroniza apenas lançamentos limpos.
  * **Nenhum dado de extrato, saldo ou renda jamais é enviado a qualquer modelo de IA externo.** O parsing começa 100% determinístico (`LLM_PROVIDER=none`), com providers externos opcionais via `.env`.
* **Regra de repositório público (MIT):** nenhum segredo, `.env`, `.db`, `.ofx`, `.csv` real, `chat_id`, e-mail pessoal ou número de conta entra no Git.

---

## 1. Regras Contábeis Inegociáveis

* **Dinheiro 100% inteiro em centavos (`int`):** nunca usar `float` para valores monetários ou cálculos derivados (inclusive tolerâncias: `amount_cents // 20`, nunca `int(0.05 * amount_cents)`).
* **Consistência entre Resumo e Livro-Razão:** toda métrica exibida na interface compartilha a mesma função/query de filtragem do Livro-Razão e abre, ao clique, **exatamente** os lançamentos que somam aquele valor ao centavo.

### 1.1. Separação Estrita das 3 Visões Financeiras

| Critério de Visualização | Regra Contábil (Exemplo: compra de **R$ 100,00 em 3×** no cartão) |
| :--- | :--- |
| **1. Consumo por data da compra** *(Padrão)* | Mostra **R$ 100,00** na data da compra. Exclui pagamento de fatura, transferências internas e investimentos. Estornos (`refund`) abatem consumo. Despesa bancária sem categoria entra no total sob `"Sem categoria"`. |
| **2. Parcelas por fatura** | Mostra **R$ 33,34**, **R$ 33,33** e **R$ 33,33** nas respectivas faturas (`divmod(10000, 3)` com resto na 1ª parcela). |
| **3. Movimento de caixa** | Entradas e saídas efetivas de conta (incluindo pagamento de fatura). O consumo total permanece **R$ 100,00**. |

### 1.2. Conciliação Conservadora 1:1 & Totais em Cada Estado (Marco 2)

* **Vínculo 1:1 garantido no banco via índices únicos parciais do SQLite:**
  ```sql
  CREATE UNIQUE INDEX idx_recon_unique_active_manual
      ON reconciliation_links(manual_entry_id)
      WHERE status IN ('auto_matched', 'confirmed');

  CREATE UNIQUE INDEX idx_recon_unique_active_statement
      ON reconciliation_links(statement_entry_id)
      WHERE status IN ('auto_matched', 'confirmed');
  ```
* **Tolerância 100% inteira (apenas sugestão, nunca auto-conciliação):**
  `tolerance_cents = min(100 + (amount_cents // 20), 2000)` *(teto de R$ 20,00)*.
* **Totais exatos na conciliação pendente** *(exemplo: anotação manual de **R$ 40,00** + linha bancária de **R$ 41,00**)*:
  1. Em revisão (`suggested`): **`R$ 41,00`** provisórios;
  2. Após `Vincular` (`confirmed`): **`R$ 41,00`**;
  3. Após `Manter separados` (`rejected_separate`): **`R$ 81,00`**;
  4. Após `Desfazer`: restaura exatamente o estado anterior.
* Duas compras legítimas de mesmo valor no mesmo dia permanecem duas compras.

### 1.3. Cobertura de Extratos por Intervalos (Marco 2)

Calculada a partir dos intervalos `(period_start, period_end)` efetivamente importados em `import_batches` por conta:
* Sem lotes no período → **`Sem extrato no período`**;
* Cobertura parcial (ex.: dias 20 a 30/11) → **`Cobertura parcial · 20 a 30/11`** (percentual **`só no extrato`** calculado apenas nos dias cobertos);
* Cobertura total → **`Extrato completo · 01 a 30/11`**.

### 1.4. Saldos Verificáveis com Origem (Marco 2)

`saldo_disponivel_cents = opening_balance + topups - expenses + refunds + manual_adjustments` (após a âncora mais recente).
* Carteiras separadas: **`Alelo VA`**, **`Alelo VR`**, **`BTG Benefícios (VR)`** e contas bancárias.
* Distinção visual e textual obrigatória: **`R$ 0,00`** (zero real) vs. **`Saldo desconhecido`** (sem âncora, mostrando gasto no período) vs. **`Sem extrato no período`**.

---

## 2. Entrega Incremental por Marcos

1. **Marco 1 — Cadastro Manual Ponta-a-Ponta (SQLite Vazio → Navegador):**
   * SQLite vazio + cadastro manual de despesas (`POST /api/entries`) + resumo (*Consumo por data da compra*) + drill-down no Livro-Razão + persistência após `F5` (R$ 40,00 + R$ 10,00 → R$ 50,00 → clique abre os 2 lançamentos).
2. **Marco 2 — Parcelamento 3×, Saldos Verificáveis, Extratos OFX/CSV & Conciliação Conservadora:**
   * Parcelas por fatura (`33,34 / 33,33 / 33,33`), Movimento de caixa, saldos verificáveis, índices únicos parciais 1:1, cobertura parcial por intervalos, revisão lado a lado (`R$ 41 / R$ 81 / Desfazer`), teste de `R$ 40 conciliados + R$ 10 só no extrato = R$ 50 / 20%`, reimportação idempotente, backup/restore e CLI offline (`scikit-learn`).
3. **Marco 3 — Parser Determinístico & Ingestão Multi-Item (Telegram):**
   * Parser determinístico local (`"almoço 43,50 Alelo VR"`, `"43,50 VR"` abrindo escolha Alelo vs BTG), idempotência `(telegram_message_id, telegram_item_index)` e `evals/` 100% sintético (`LLM_PROVIDER=none` padrão + fallback opcional via `.env`).
4. **Marco 4 — Produção 24/7 (Auth, Turso HTTP, Webhook Telegram & Deploy Vercel):**
   * Login usuário único com rate-limit persistido (`auth_login_attempts`), adaptador HTTP Turso, `vercel.json`, CORS estrito, PWA completo e deploy via `git push`.
