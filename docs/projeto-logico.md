# Projeto lógico do banco de dados — Vida Sem Fumaça

> Equipe Banco (Daniel e Leonardo) · Atualizado em 01/12/2026 (Sprint 5)
>
> Este documento descreve o banco **como ele está no código** (`backend/app/models.py`). O
> dicionário de dados (seção 5) foi gerado a partir do próprio `models.py`, então não pode
> divergir dele. Se uma tabela mudar, o documento muda no mesmo Pull Request.

## 1. Visão geral

- **SGBD:** SQLite no desenvolvimento (arquivo `backend/vida_sem_fumaca.db`) e **PostgreSQL 16**
  no Amazon RDS na entrega. O código não muda: só a `DATABASE_URL` do `.env`
  (`postgresql://usuario:senha@endereco-do-rds:5432/vida_sem_fumaca`). O driver é o `psycopg` 3.
- **Conferido no PostgreSQL (Sprint 5):** os mesmos testes automáticos rodam nos dois bancos
  (`TESTES_DATABASE_URL=... pytest`), e o `criar_banco.py` (com a migração simples) e o
  `dados_iniciais.py` funcionam igual. O PostgreSQL é mais rígido que o SQLite: recusa texto maior
  que o tamanho da coluna e já vem com as chaves estrangeiras ligadas.
- **Mapeamento objeto-relacional:** SQLAlchemy 2. Cada classe do `models.py` é uma tabela; as
  tabelas associativas (N:N) são objetos `Table`.
- **Criação:** `python criar_banco.py` (tabelas) e depois `python dados_iniciais.py` (dados fixos).
- **15 tabelas:** 10 principais e 5 associativas.

| Grupo | Tabelas | Requisitos |
| --- | --- | --- |
| Conta e plano | `usuario`, `meta`, `gatilho_usuario` | RF01, RF02, RF04, RF05 |
| Diário e crises | `registro_consumo`, `registro_crise` | RF03, RF04, RF08 |
| Saúde | `conquista`, `usuario_conquista` | RF06, RF07 |
| Rede de apoio do SUS | `unidade_saude`, `usuario_unidade` | RF09 |
| Comunidade | `publicacao`, `comentario`, `apoio`, `seguidor` | RF10 |
| Conteúdos | `conteudo`, `usuario_conteudo` | RF11 |

## 2. Diagrama entidade-relacionamento (DER)

O GitHub desenha o diagrama abaixo sozinho. A mesma figura está em [`der.png`](der.png), para usar
no documento do PI (atualização do DER e do Quadro 8, agora com `apoio` e `seguidor`).

```mermaid
erDiagram
    usuario ||--o{ meta : "define"
    usuario ||--o{ gatilho_usuario : "tem"
    usuario ||--o{ registro_consumo : "registra"
    usuario ||--o{ registro_crise : "enfrenta"
    usuario ||--o{ publicacao : "publica"
    usuario ||--o{ comentario : "escreve"
    publicacao ||--o{ comentario : "recebe"
    usuario ||--o{ usuario_conquista : ""
    conquista ||--o{ usuario_conquista : ""
    usuario ||--o{ usuario_unidade : "salva"
    unidade_saude ||--o{ usuario_unidade : ""
    usuario ||--o{ usuario_conteudo : "salva"
    conteudo ||--o{ usuario_conteudo : ""
    usuario ||--o{ apoio : "apoia"
    publicacao ||--o{ apoio : ""
    usuario ||--o{ seguidor : "segue"
    usuario ||--o{ seguidor : "é seguido"

    usuario {
        int id_usuario PK
        string email UK
        string senha_hash
        string apelido
        string perfil "fuma | parou"
        datetime data_inicio
        datetime data_cadastro
        text motivo
        text foto_motivo "nulo"
        text foto_perfil "nulo"
        bool lembretes
    }
    meta {
        int id_meta PK
        int id_usuario FK
        string tipo "reducao | manutencao"
        int consumo_inicial
        int meta_diaria "nulo"
        decimal preco_maco
        int cigarros_por_maco
        date data_alvo "nulo"
        string status "ativa | encerrada"
    }
    gatilho_usuario {
        int id_gatilho_usuario PK
        int id_usuario FK
        string gatilho
    }
    registro_consumo {
        int id_registro PK
        int id_usuario FK
        string tipo "cigarro | vontade"
        datetime data_hora
        int quantidade
        string gatilho "nulo"
        int nivel_vontade "1 a 5, nulo"
    }
    registro_crise {
        int id_crise PK
        int id_usuario FK
        datetime data_hora
        int intensidade "1 a 5"
        string estrategia
        string resultado "venceu | fumou"
    }
    conquista {
        int id_conquista PK
        string titulo
        text descricao
        string tipo
        string criterio "segundos"
    }
    usuario_conquista {
        int id_usuario PK, FK
        int id_conquista PK, FK
        datetime data_obtida
    }
    publicacao {
        int id_publicacao PK
        int id_usuario FK
        string texto
        datetime data_hora
        string categoria "conquista | ajuda"
        text foto "nulo"
    }
    comentario {
        int id_comentario PK
        int id_publicacao FK
        int id_usuario FK
        string texto
        datetime data_hora
    }
    apoio {
        int id_usuario PK, FK
        int id_publicacao PK, FK
    }
    seguidor {
        int id_seguidor PK, FK
        int id_seguido PK, FK
    }
    unidade_saude {
        int id_unidade PK
        string nome
        string tipo "UBS | CAPS AD"
        string endereco
        string telefone "nulo"
        float latitude
        float longitude
    }
    usuario_unidade {
        int id_usuario PK, FK
        int id_unidade PK, FK
    }
    conteudo {
        int id_conteudo PK
        string titulo
        string categoria
        text resumo
        date data_publicacao "nulo"
        string fonte "nulo"
        string link "nulo"
    }
    usuario_conteudo {
        int id_usuario PK, FK
        int id_conteudo PK, FK
    }
```

Leitura da notação (pé de galinha): `||` = exatamente um; `o{` = zero ou muitos. Exemplo:
`usuario ||--o{ registro_consumo` = um usuário tem zero ou muitos registros, e cada registro
pertence a exatamente um usuário.

## 3. Relacionamentos

| Relacionamento | Cardinalidade | Como foi implementado |
| --- | --- | --- |
| Usuário define Meta | 1:N | FK `meta.id_usuario`. A API usa a meta `ativa` mais recente. No MVP, trocar de perfil atualiza essa mesma meta (`tipo` e `data_alvo`); o `status = 'encerrada'` fica reservado para guardar histórico no futuro |
| Usuário tem Gatilhos | 1:N | FK `gatilho_usuario.id_usuario` (atributo multivalorado virou tabela) |
| Usuário registra Consumo | 1:N | FK `registro_consumo.id_usuario` |
| Usuário enfrenta Crise | 1:N | FK `registro_crise.id_usuario` |
| Usuário publica Publicação | 1:N | FK `publicacao.id_usuario` |
| Publicação recebe Comentário | 1:N | FK `comentario.id_publicacao` (e `comentario.id_usuario` para o autor) |
| Usuário conquista Marco | N:N | Tabela `usuario_conquista`, com o atributo do relacionamento `data_obtida` |
| Usuário salva Unidade de saúde | N:N | Tabela `usuario_unidade` |
| Usuário salva Conteúdo | N:N | Tabela `usuario_conteudo` |
| Usuário apoia Publicação | N:N | Tabela `apoio`. A chave composta impede apoiar duas vezes |
| Usuário segue Usuário | N:N (autorrelacionamento) | Tabela `seguidor`, com as duas FKs apontando para `usuario` |

## 4. Decisões de projeto

**Normalização (3ª forma normal).**
- Os gatilhos são uma lista por usuário: em vez de uma coluna com "Café, Estresse" (que fere a
  1FN), cada gatilho é uma linha de `gatilho_usuario`.
- **Dados que podem ser calculados não viram coluna:** a quantidade de apoios é `COUNT` da tabela
  `apoio`; a de comentários, `COUNT` de `comentario`; tempo sem fumar, economia e cigarros
  evitados são calculados pela API a partir de `usuario`, `meta` e `registro_consumo`. Guardar
  esses números criaria o risco de o valor salvo ficar diferente do real.
- Preço do maço e consumo ficam em `meta`, não em `usuario`: são dados do plano, e o modelo já
  permite guardar mais de um plano por pessoa (1:N) quando o histórico for implementado.

**Integridade.**
- **CHECK no banco** para todos os valores fechados (`fuma`/`parou`, `cigarro`/`vontade`, notas
  de 1 a 5, `UBS`/`CAPS AD` etc.). A API já valida, mas o banco confere de novo: é a **defesa em
  profundidade**. Nem um erro no código consegue gravar dado inválido.
- **`ON DELETE CASCADE`** em toda FK para `usuario`: excluir a conta apaga junto os dados da
  pessoa (direito de eliminação da LGPD, art. 18). No SQLite isso só vale porque o `database.py`
  liga `PRAGMA foreign_keys=ON` a cada conexão.
- `seguidor` tem o CHECK `id_seguidor <> id_seguido`: ninguém segue a si mesmo.

**Segurança e privacidade.**
- `senha_hash` guarda **só o hash bcrypt** (com salt). A senha nunca é gravada.
- Datas em **UTC** no banco; a API converte para o horário de São Paulo ao responder.
- O app pode ser usado de forma anônima: na comunidade aparece só o `apelido`.

**Evolução do modelo (migração simples).**
- O `create_all` só cria tabelas que não existem. Quando o modelo ganha uma **coluna opcional**
  (na Sprint 4: `conteudo.fonte` e `conteudo.link`), o `criar_banco.py` roda
  `ALTER TABLE ... ADD COLUMN` nas tabelas que já existem. Assim ninguém perde os dados de teste.
- Mudança maior (renomear, apagar ou tornar obrigatória uma coluna) ainda exige apagar o banco e
  criar de novo. No deploy com dados reais, isso será feito com uma ferramenta de migração
  (Alembic), que guarda o histórico de cada alteração.

**Desempenho.**
- Índices nas consultas mais comuns: `(id_usuario, data_hora)` em `registro_consumo` e
  `registro_crise` ("registros desta pessoa neste período"), `email` (login) e `data_hora` de
  `publicacao` (feed).

## 5. Dicionário de dados

Tipos como o SQLAlchemy os cria (no PostgreSQL, `DATETIME` vira `TIMESTAMP`).

### `apoio`

| Coluna | Tipo | Nulo? | Chave | Observação |
| --- | --- | --- | --- | --- |
| `id_usuario` | INTEGER | não | PK, FK → `usuario.id_usuario` (CASCADE) |  |
| `id_publicacao` | INTEGER | não | PK, FK → `publicacao.id_publicacao` (CASCADE) |  |

### `comentario`

| Coluna | Tipo | Nulo? | Chave | Observação |
| --- | --- | --- | --- | --- |
| `id_comentario` | INTEGER | não | PK |  |
| `id_publicacao` | INTEGER | não | FK → `publicacao.id_publicacao` (CASCADE) |  |
| `id_usuario` | INTEGER | não | FK → `usuario.id_usuario` (CASCADE) |  |
| `texto` | VARCHAR(300) | não |  |  |
| `data_hora` | DATETIME | não |  | padrão: agora |

Índices: `ix_comentario_id_publicacao (id_publicacao)`

### `conquista`

| Coluna | Tipo | Nulo? | Chave | Observação |
| --- | --- | --- | --- | --- |
| `id_conquista` | INTEGER | não | PK |  |
| `titulo` | VARCHAR(80) | não |  |  |
| `descricao` | TEXT | não |  |  |
| `tipo` | VARCHAR(20) | não |  | padrão 'saude' |
| `criterio` | VARCHAR(80) | não |  |  |

### `conteudo`

| Coluna | Tipo | Nulo? | Chave | Observação |
| --- | --- | --- | --- | --- |
| `id_conteudo` | INTEGER | não | PK |  |
| `titulo` | VARCHAR(120) | não |  |  |
| `categoria` | VARCHAR(40) | não |  |  |
| `resumo` | TEXT | não |  |  |
| `data_publicacao` | DATE | sim |  |  |
| `fonte` | VARCHAR(120) | sim |  |  |
| `link` | VARCHAR(300) | sim |  |  |

### `gatilho_usuario`

| Coluna | Tipo | Nulo? | Chave | Observação |
| --- | --- | --- | --- | --- |
| `id_gatilho_usuario` | INTEGER | não | PK |  |
| `id_usuario` | INTEGER | não | FK → `usuario.id_usuario` (CASCADE) |  |
| `gatilho` | VARCHAR(40) | não |  |  |

Índices: `ix_gatilho_usuario_id_usuario (id_usuario)`

### `meta`

| Coluna | Tipo | Nulo? | Chave | Observação |
| --- | --- | --- | --- | --- |
| `id_meta` | INTEGER | não | PK |  |
| `id_usuario` | INTEGER | não | FK → `usuario.id_usuario` (CASCADE) |  |
| `tipo` | VARCHAR(20) | não |  |  |
| `consumo_inicial` | INTEGER | não |  |  |
| `meta_diaria` | INTEGER | sim |  |  |
| `preco_maco` | NUMERIC(6, 2) | não |  |  |
| `cigarros_por_maco` | INTEGER | não |  | padrão 20 |
| `data_alvo` | DATE | sim |  |  |
| `status` | VARCHAR(20) | não |  | padrão 'ativa' |

Regras (CHECK): `consumo_inicial BETWEEN 1 AND 100` · `status IN ('ativa', 'encerrada')` · `preco_maco > 0` · `tipo IN ('reducao', 'manutencao')` · `cigarros_por_maco > 0`

Índices: `ix_meta_id_usuario (id_usuario)`

### `publicacao`

| Coluna | Tipo | Nulo? | Chave | Observação |
| --- | --- | --- | --- | --- |
| `id_publicacao` | INTEGER | não | PK |  |
| `id_usuario` | INTEGER | não | FK → `usuario.id_usuario` (CASCADE) |  |
| `texto` | VARCHAR(500) | não |  |  |
| `data_hora` | DATETIME | não |  | padrão: agora |
| `categoria` | VARCHAR(20) | não |  |  |
| `foto` | TEXT | sim |  |  |

Regras (CHECK): `categoria IN ('conquista', 'ajuda')`

Índices: `ix_publicacao_id_usuario (id_usuario)` · `ix_publicacao_data_hora (data_hora)`

### `registro_consumo`

| Coluna | Tipo | Nulo? | Chave | Observação |
| --- | --- | --- | --- | --- |
| `id_registro` | INTEGER | não | PK |  |
| `id_usuario` | INTEGER | não | FK → `usuario.id_usuario` (CASCADE) |  |
| `tipo` | VARCHAR(10) | não |  |  |
| `data_hora` | DATETIME | não |  | padrão: agora |
| `quantidade` | INTEGER | não |  | padrão 0 |
| `gatilho` | VARCHAR(40) | sim |  |  |
| `nivel_vontade` | INTEGER | sim |  |  |

Regras (CHECK): `quantidade >= 0` · `nivel_vontade IS NULL OR nivel_vontade BETWEEN 1 AND 5` · `tipo IN ('cigarro', 'vontade')`

Índices: `ix_registro_usuario_data (id_usuario, data_hora)`

### `registro_crise`

| Coluna | Tipo | Nulo? | Chave | Observação |
| --- | --- | --- | --- | --- |
| `id_crise` | INTEGER | não | PK |  |
| `id_usuario` | INTEGER | não | FK → `usuario.id_usuario` (CASCADE) |  |
| `data_hora` | DATETIME | não |  | padrão: agora |
| `intensidade` | INTEGER | não |  |  |
| `estrategia` | VARCHAR(60) | não |  |  |
| `resultado` | VARCHAR(30) | não |  |  |

Regras (CHECK): `resultado IN ('venceu', 'fumou')` · `intensidade BETWEEN 1 AND 5` · `estrategia IN ('respiracao', 'agua', 'jogo', 'cvv', 'outra')`

Índices: `ix_crise_usuario_data (id_usuario, data_hora)`

### `seguidor`

| Coluna | Tipo | Nulo? | Chave | Observação |
| --- | --- | --- | --- | --- |
| `id_seguidor` | INTEGER | não | PK, FK → `usuario.id_usuario` (CASCADE) |  |
| `id_seguido` | INTEGER | não | PK, FK → `usuario.id_usuario` (CASCADE) |  |

Regras (CHECK): `id_seguidor <> id_seguido`

### `unidade_saude`

| Coluna | Tipo | Nulo? | Chave | Observação |
| --- | --- | --- | --- | --- |
| `id_unidade` | INTEGER | não | PK |  |
| `nome` | VARCHAR(120) | não |  |  |
| `tipo` | VARCHAR(10) | não |  |  |
| `endereco` | VARCHAR(200) | não |  |  |
| `telefone` | VARCHAR(20) | sim |  |  |
| `latitude` | FLOAT | não |  |  |
| `longitude` | FLOAT | não |  |  |

Regras (CHECK): `tipo IN ('UBS', 'CAPS AD')`

### `usuario`

| Coluna | Tipo | Nulo? | Chave | Observação |
| --- | --- | --- | --- | --- |
| `id_usuario` | INTEGER | não | PK |  |
| `email` | VARCHAR(120) | não | único |  |
| `senha_hash` | VARCHAR(255) | não |  |  |
| `apelido` | VARCHAR(40) | não |  |  |
| `perfil` | VARCHAR(10) | não |  |  |
| `data_inicio` | DATETIME | não |  |  |
| `data_cadastro` | DATETIME | não |  | padrão: agora |
| `motivo` | TEXT | não |  |  |
| `foto_motivo` | TEXT | sim |  |  |
| `foto_perfil` | TEXT | sim |  |  |
| `lembretes` | BOOLEAN | não |  | padrão False |

Regras (CHECK): `perfil IN ('fuma', 'parou')`

Índices: `ix_usuario_email (email)`

### `usuario_conquista`

| Coluna | Tipo | Nulo? | Chave | Observação |
| --- | --- | --- | --- | --- |
| `id_usuario` | INTEGER | não | PK, FK → `usuario.id_usuario` (CASCADE) |  |
| `id_conquista` | INTEGER | não | PK, FK → `conquista.id_conquista` (CASCADE) |  |
| `data_obtida` | DATETIME | não |  | padrão: agora |

### `usuario_conteudo`

| Coluna | Tipo | Nulo? | Chave | Observação |
| --- | --- | --- | --- | --- |
| `id_usuario` | INTEGER | não | PK, FK → `usuario.id_usuario` (CASCADE) |  |
| `id_conteudo` | INTEGER | não | PK, FK → `conteudo.id_conteudo` (CASCADE) |  |

### `usuario_unidade`

| Coluna | Tipo | Nulo? | Chave | Observação |
| --- | --- | --- | --- | --- |
| `id_usuario` | INTEGER | não | PK, FK → `usuario.id_usuario` (CASCADE) |  |
| `id_unidade` | INTEGER | não | PK, FK → `unidade_saude.id_unidade` (CASCADE) |  |

## 6. Dados iniciais

O `backend/dados_iniciais.py` grava os dados fixos do app. Pode rodar quantas vezes quiser: não
duplica, e atualiza o que mudou.

| Tabela | Conteúdo | Sprint |
| --- | --- | --- |
| `conquista` | 6 marcos de saúde (20 min, 12 h, 2 dias, 2 semanas, 3 meses, 1 ano) | 2 |
| `unidade_saude` | 479 UBS e 35 CAPS AD da cidade de São Paulo, do arquivo `backend/dados/unidades_saude.csv` | 3 |
| `conteudo` | 5 conteúdos educativos, cada um com `fonte` e `link` oficiais (INCA e Prefeitura de SP), escritos no `CONTEUDOS` do próprio script | 4 |

De onde veio cada dado das unidades e o que ainda falta conferir: [`backend/dados/FONTES.md`](../backend/dados/FONTES.md).

## 7. Consultas de exemplo (SQL)

Para conferir os dados no SQLite Viewer do VS Code ou no `psql`.

```sql
-- Cigarros fumados por dia por um usuário (equivale ao gráfico de 7 dias)
SELECT date(data_hora) AS dia, SUM(quantidade) AS cigarros
FROM registro_consumo
WHERE id_usuario = 1 AND tipo = 'cigarro'
GROUP BY date(data_hora)
ORDER BY dia DESC;

-- Estratégias que mais ajudaram a vencer crises (todos os usuários, sem identificar ninguém)
SELECT estrategia, COUNT(*) AS vezes
FROM registro_crise
WHERE resultado = 'venceu'
GROUP BY estrategia
ORDER BY vezes DESC;

-- Quantas unidades de cada tipo existem
SELECT tipo, COUNT(*) FROM unidade_saude GROUP BY tipo;

-- Publicações com a quantidade de apoios (contagem, não coluna)
SELECT p.id_publicacao, p.texto, COUNT(a.id_usuario) AS qtd_apoios
FROM publicacao p
LEFT JOIN apoio a ON a.id_publicacao = p.id_publicacao
GROUP BY p.id_publicacao
ORDER BY p.data_hora DESC;
```
