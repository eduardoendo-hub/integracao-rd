"""
Registro de campanhas reconhecidas pelo serviço.

Cada entrada mapeia um `campaign_slug` (vindo do payload do Lead) para a configuração
RD CRM correspondente: pipeline (funil), etapa inicial, template do nome do deal e
custom fields a aplicar.

Os IDs de pipeline e stage podem ser descobertos com:

    curl "https://crm.rdstation.com/api/v1/deal_pipelines?token=$RD_CRM_TOKEN"
    curl "https://crm.rdstation.com/api/v1/deal_stages?token=$RD_CRM_TOKEN"

Quando uma nova LP entrar no ar, basta adicionar uma entrada aqui — sem alterar código
de serviço.

Páginas de oferta (www.impacta.com.br/ofertas/<oferta>) + RD Station Marketing
------------------------------------------------------------------------------
Além do negócio no RD CRM, uma campanha pode registrar uma **conversão** no RD
Marketing (serviço `app/services/rd_marketing.py`). Um fluxo de automação do RD
Marketing com entrada "conversão `oferta-<oferta>`" manda o e-mail de
agradecimento e chama o webhook do RD Conversas (template de WhatsApp + fila).

Chaves opcionais por campanha:
  - "oferta":       código estável da oferta, igual ao caminho da página
                    (ex.: "formacao-excel"). Não muda de turma para turma.
  - "rd_source_id" / "rd_campaign_id": IDs da Fonte e da Campanha do RD CRM
                    gravadas no negócio (as rotinas de marketing acham os negócios
                    da página por elas, mesmo depois de renomeados). Todas as
                    ofertas usam a Fonte "Página de oferta (Tech Now)"; cada
                    oferta tem a sua Campanha "[TN] Oferta - <nome>".
  - "rd_marketing": {"conversion_identifier": "oferta-<oferta>[-empresa]",
                     "tags": ["oferta-<oferta>", ...]}  (tags em minúsculas)
                    Sem este bloco a conversão NÃO é enviada (LPs antigas,
                    como as do Curso Claude, continuam iguais).

Para cadastrar uma oferta nova, copie as duas entradas de uma oferta existente
(formacao-excel / formacao-excel-empresa ou formacao-power-bi / -empresa),
troque o código da oferta, o product_label, o nome do negócio e as tags,
e no RD Marketing crie os fluxos de automação com entrada nas conversões
`oferta-<oferta>` e `oferta-<oferta>-empresa`.
"""

from typing import Optional

CampaignConfig = dict


CAMPAIGNS: dict[str, CampaignConfig] = {
    # Lançamento Maio/2026 da Formação Claude Pro
    "claude-pro-maio-2026": {
        "product_label": "Curso Claude Pro",
        "funnel_id":     "6487550c634ed10022505f19",  # "B2C - Treinamentos"
        "deal_stage_id": "6487550c634ed10022505f1a",  # "Aguardando atendimento" (DENTRO do B2C - Treinamentos)
        # Nome do deal no RD CRM. Inclui o canal de origem entre colchetes para
        # vendas distinguir de cara se veio do formulário, do clique no WhatsApp,
        # etc. Placeholders suportados: {name}, {channel_label}, {perfil}, {utm.*}.
        "deal_name_tpl": "LP - Curso Claude [{channel_label}] — {name}",
        # Tags fixas + dinâmica (canal). A tag canal:{channel} é adicionada
        # automaticamente pelo serviço; aqui ficam as fixas + uma de origem
        # legível para vendas filtrar todos os leads dessa campanha.
        "tags":          [
            "origem:LP-Curso-Claude",
            "lp:claude-pro",
            "campanha:maio-2026",
        ],
        # Custom fields ficam vazios por padrão. UTMs e demais metadados vão para o
        # IRIS via webhook (POST /api/webhook/rd) — onde são salvos no model `Lead`
        # e exibidos no painel comercial. Para anexar custom fields ao deal RD CRM:
        #   1. Em RD CRM → Configurações → Campos personalizados → criar campos
        #      (ex.: "UTM Source", "Perfil") e copiar os IDs.
        #   2. Adicionar abaixo no formato {"<custom_field_id>": "{utm.source}"}
        #      (placeholders {field} são interpolados pelo serviço).
        "custom_fields": {},
    },
    # Lançamento Julho/2026 da Formação Claude Pro (Turma 2 — clone da de maio).
    # A LP (tracking-config.json) passou a enviar este slug; sem esta entrada
    # /api/leads retornaria 404 "Campanha desconhecida" e os leads parariam.
    # Mesmo funil/etapa da maio — só muda a tag de campanha pra vendas filtrar.
    "claude-pro-julho-2026": {
        "product_label": "Curso Claude Pro",
        "funnel_id":     "6487550c634ed10022505f19",  # "B2C - Treinamentos"
        "deal_stage_id": "6487550c634ed10022505f1a",  # "Aguardando atendimento"
        "deal_name_tpl": "LP - Curso Claude [{channel_label}] — {name}",
        "tags":          [
            "origem:LP-Curso-Claude",
            "lp:claude-pro",
            "campanha:julho-2026",
        ],
        "custom_fields": {},
    },
    # Turma 3 (Agosto/2026) da Formação Claude Pro — remarcação (início 03/08/2026).
    # LEGADO: turma encerrada; mantida para leads em voo não caírem em 404.
    # Mesmo funil/etapa das anteriores — só muda a tag de campanha.
    "claude-pro-agosto-2026": {
        "product_label": "Curso Claude Pro",
        "funnel_id":     "6487550c634ed10022505f19",  # "B2C - Treinamentos"
        "deal_stage_id": "6487550c634ed10022505f1a",  # "Aguardando atendimento"
        "deal_name_tpl": "LP - Curso Claude [{channel_label}] — {name}",
        "tags":          [
            "origem:LP-Curso-Claude",
            "lp:claude-pro",
            "campanha:agosto-2026",
        ],
        "custom_fields": {},
    },
    # Lançamento Setembro/2026 da Formação Claude Pro (Turma 4, 14–18/09).
    # Mesmo funil/etapa das turmas anteriores — só muda a tag de campanha.
    "claude-pro-setembro-2026": {
        "product_label": "Curso Claude Pro",
        "funnel_id":     "6487550c634ed10022505f19",  # "B2C - Treinamentos"
        "deal_stage_id": "6487550c634ed10022505f1a",  # "Aguardando atendimento"
        "deal_name_tpl": "LP - Curso Claude [{channel_label}] — {name}",
        "tags":          [
            "origem:LP-Curso-Claude",
            "lp:claude-pro",
            "campanha:setembro-2026",
        ],
        "custom_fields": {},
    },
    # Lançamento Outubro/2026 da Formação Claude Pro (Turma 5, 19–23/10).
    # Mesmo funil/etapa das turmas anteriores — só muda a tag de campanha.
    "claude-pro-outubro-2026": {
        "product_label": "Curso Claude Pro",
        "funnel_id":     "6487550c634ed10022505f19",  # "B2C - Treinamentos"
        "deal_stage_id": "6487550c634ed10022505f1a",  # "Aguardando atendimento"
        "deal_name_tpl": "LP - Curso Claude [{channel_label}] — {name}",
        "tags":          [
            "origem:LP-Curso-Claude",
            "lp:claude-pro",
            "campanha:outubro-2026",
        ],
        "custom_fields": {},
    },
    # Lançamento Novembro/2026 da Formação Claude Pro (Turma 6, 23–27/11).
    # Nova vaga Engaged (irihaohzhc), turma_id 175459. Mesmo funil/etapa.
    "claude-pro-novembro-2026": {
        "product_label": "Curso Claude Pro",
        "funnel_id":     "6487550c634ed10022505f19",  # "B2C - Treinamentos"
        "deal_stage_id": "6487550c634ed10022505f1a",  # "Aguardando atendimento"
        "deal_name_tpl": "LP - Curso Claude [{channel_label}] — {name}",
        "tags":          [
            "origem:LP-Curso-Claude",
            "lp:claude-pro",
            "campanha:novembro-2026",
        ],
        "custom_fields": {},
    },
    # Turma de Dezembro/2026 da Formação Claude Pro (14–18/12). Mesmo funil/etapa.
    # Turma encerrada; mantida para leads em voo não caírem em 404.
    "claude-pro-dezembro-2026": {
        "product_label": "Curso Claude Pro",
        "funnel_id":     "6487550c634ed10022505f19",  # "B2C - Treinamentos"
        "deal_stage_id": "6487550c634ed10022505f1a",  # "Aguardando atendimento"
        "deal_name_tpl": "LP - Curso Claude [{channel_label}] — {name}",
        "tags":          [
            "origem:LP-Curso-Claude",
            "lp:claude-pro",
            "campanha:dezembro-2026",
        ],
        "custom_fields": {},
    },
    # Turma de Janeiro/2027 da Formação Claude Pro (11–15/01), turma_id 175460.
    # A LP já envia este código: sem a entrada, /api/leads responde 404 e o lead se perde.
    "claude-pro-janeiro-2027": {
        "product_label": "Curso Claude Pro",
        "funnel_id":     "6487550c634ed10022505f19",  # "B2C - Treinamentos"
        "deal_stage_id": "6487550c634ed10022505f1a",  # "Aguardando atendimento"
        "deal_name_tpl": "LP - Curso Claude [{channel_label}] — {name}",
        "tags":          [
            "origem:LP-Curso-Claude",
            "lp:claude-pro",
            "campanha:janeiro-2027",
        ],
        "custom_fields": {},
    },
    # Lançamento Junho/2026 do Código Zero (Python, IA e Automação p/ Não Programadores)
    # LEGADO: turma remarcada para 03/08/2026 — a LP agora envia
    # "codigozero-agosto-2026". Entrada mantida por compat com leads em voo.
    "codigozero-junho-2026": {
        "product_label": "Código Zero",
        # Reaproveita o funil "B2C - Treinamentos" do Claude Pro. Vendas pode
        # apontar um funil/etapa dedicados — basta trocar os dois IDs abaixo.
        "funnel_id":     "6487550c634ed10022505f19",  # "B2C - Treinamentos"
        "deal_stage_id": "6487550c634ed10022505f1a",  # "Aguardando atendimento"
        "deal_name_tpl": "LP - Código Zero [{channel_label}] — {name}",
        "tags":          [
            "origem:LP-Codigo-Zero",
            "lp:codigozero",
            "campanha:junho-2026",
        ],
        "custom_fields": {},
    },
    # Turma Agosto/2026 do Código Zero (remarcação da de junho — início 03/08/2026).
    # LEGADO: turma remarcada de novo para 28/09/2026 — a LP agora envia
    # "codigozero-setembro-2026". Entrada mantida por compat com leads em voo.
    "codigozero-agosto-2026": {
        "product_label": "Código Zero",
        "funnel_id":     "6487550c634ed10022505f19",  # "B2C - Treinamentos"
        "deal_stage_id": "6487550c634ed10022505f1a",  # "Aguardando atendimento"
        "deal_name_tpl": "LP - Código Zero [{channel_label}] — {name}",
        "tags":          [
            "origem:LP-Codigo-Zero",
            "lp:codigozero",
            "campanha:agosto-2026",
        ],
        "custom_fields": {},
    },
    # Turma Setembro/2026 do Código Zero (remarcação da de agosto — início 28/09/2026).
    # A LP (index.html) passou a enviar este slug; sem esta entrada /api/leads
    # retornaria 404 "Campanha desconhecida" e os leads parariam. Mesmo funil/etapa
    # das anteriores — só muda a tag de campanha pra vendas filtrar.
    "codigozero-setembro-2026": {
        "product_label": "Código Zero",
        "funnel_id":     "6487550c634ed10022505f19",  # "B2C - Treinamentos"
        "deal_stage_id": "6487550c634ed10022505f1a",  # "Aguardando atendimento"
        "deal_name_tpl": "LP - Código Zero [{channel_label}] — {name}",
        "tags":          [
            "origem:LP-Codigo-Zero",
            "lp:codigozero",
            "campanha:setembro-2026",
        ],
        "custom_fields": {},
    },
    # Lançamento Junho/2026 do ADV-IA (Inteligência Artificial aplicada ao Direito)
    "advia-junho-2026": {
        "product_label": "ADV-IA",
        # Reaproveita o funil "B2C - Treinamentos". Vendas pode apontar um
        # funil/etapa dedicados — basta trocar os dois IDs abaixo.
        "funnel_id":     "6487550c634ed10022505f19",  # "B2C - Treinamentos"
        "deal_stage_id": "6487550c634ed10022505f1a",  # "Aguardando atendimento"
        "deal_name_tpl": "LP - ADV-IA [{channel_label}] — {name}",
        "tags":          [
            "origem:LP-ADV-IA",
            "lp:advia",
            "campanha:junho-2026",
            "publico:advogados",
        ],
        "custom_fields": {},
    },
    # Hub Corporativo (B2B) — corporate.technowhub.ai / impacta.com.br/corporate.
    # "Igual ao Claude": reaproveita o funil "B2C - Treinamentos". Pra um funil
    # B2B dedicado, troque só os 2 IDs (funnel_id + deal_stage_id) abaixo.
    "corporativo": {
        "product_label": "Corporativo",
        "funnel_id":     "6894b0eb767596001722fd1f",  # "B2B - Corporativo"
        "deal_stage_id": "6894b0eb767596001722fd21",  # "Aguardando Atendimento" (etapa de entrada)
        "deal_name_tpl": "LP - Corporativo [{channel_label}] — {name}",
        "tags":          [
            "origem:LP-Corporativo",
            "lp:corporativo",
            "b2b",
        ],
        "custom_fields": {},
    },
    # Páginas de oferta da Tech Now (www.impacta.com.br/ofertas/<nome>).
    # Um código por OFERTA, sem mês/turma: a turma escolhida vai nos dados do
    # negócio e o vendedor trata no funil. "-empresa" = "É para minha empresa"
    # no formulário → funil B2B - Corporativo.
    "formacao-excel": {
        "oferta":        "formacao-excel",
        # Fonte e Campanha do negócio no RD CRM: ficam mesmo quando o vendedor renomeia.
        "rd_source_id":   "6b099eeb48755b0022513d17",  # Fonte "Página de oferta (Tech Now)"
        "rd_campaign_id": "6b099eec12453d001d538055",  # Campanha "[TN] Oferta - Formação Excel"
        "product_label": "Formação Excel com IA e Copilot",
        "funnel_id":     "6487550c634ed10022505f19",  # "B2C - Treinamentos"
        "deal_stage_id": "6487550c634ed10022505f1a",  # "Aguardando atendimento"
        "deal_name_tpl": "LP - Formação Excel [{channel_label}] — {name}",
        "tags":          [
            "origem:LP-Formacao-Excel",
            "lp:formacao-excel",
            "oferta:formacao-excel",
        ],
        "custom_fields": {},
        # Conversão no RD Marketing → e-mail de agradecimento + WhatsApp (RD Conversas).
        "rd_marketing": {
            "conversion_identifier": "oferta-formacao-excel",
            "tags": ["oferta-formacao-excel"],
        },
    },
    "formacao-excel-empresa": {
        "oferta":        "formacao-excel",
        # Fonte e Campanha do negócio no RD CRM: ficam mesmo quando o vendedor renomeia.
        "rd_source_id":   "6b099eeb48755b0022513d17",  # Fonte "Página de oferta (Tech Now)"
        "rd_campaign_id": "6b099eec12453d001d538055",  # Campanha "[TN] Oferta - Formação Excel"
        "product_label": "Formação Excel com IA e Copilot (empresa)",
        "funnel_id":     "6894b0eb767596001722fd1f",  # "B2B - Corporativo"
        "deal_stage_id": "6894b0eb767596001722fd21",  # "Aguardando Atendimento"
        "deal_name_tpl": "LP - Formação Excel · Empresa [{channel_label}] — {name}",
        "tags":          [
            "origem:LP-Formacao-Excel",
            "lp:formacao-excel",
            "oferta:formacao-excel",
            "b2b",
        ],
        "custom_fields": {},
        "rd_marketing": {
            "conversion_identifier": "oferta-formacao-excel-empresa",
            "tags": ["oferta-formacao-excel", "b2b"],
        },
    },
    # Formação Power BI com IA e Copilot (www.impacta.com.br/ofertas/formacao-power-bi).
    # Espelho exato do Excel: mesmo funil/etapa, mesmas regras de tag e conversão
    # no RD Marketing própria (fluxos "[Ofertas] Formação Power BI – Agradecimento").
    "formacao-power-bi": {
        "oferta":        "formacao-power-bi",
        # Fonte e Campanha do negócio no RD CRM: ficam mesmo quando o vendedor renomeia.
        "rd_source_id":   "6b099eeb48755b0022513d17",  # Fonte "Página de oferta (Tech Now)"
        "rd_campaign_id": "6b099eec65144b001f8904f1",  # Campanha "[TN] Oferta - Formação Power BI"
        "product_label": "Formação Power BI com IA e Copilot",
        "funnel_id":     "6487550c634ed10022505f19",  # "B2C - Treinamentos"
        "deal_stage_id": "6487550c634ed10022505f1a",  # "Aguardando atendimento"
        "deal_name_tpl": "LP - Formação Power BI [{channel_label}] — {name}",
        "tags":          [
            "origem:LP-Formacao-Power-BI",
            "lp:formacao-power-bi",
            "oferta:formacao-power-bi",
        ],
        "custom_fields": {},
        "rd_marketing": {
            "conversion_identifier": "oferta-formacao-power-bi",
            "tags": ["oferta-formacao-power-bi"],
        },
    },
    "formacao-power-bi-empresa": {
        "oferta":        "formacao-power-bi",
        # Fonte e Campanha do negócio no RD CRM: ficam mesmo quando o vendedor renomeia.
        "rd_source_id":   "6b099eeb48755b0022513d17",  # Fonte "Página de oferta (Tech Now)"
        "rd_campaign_id": "6b099eec65144b001f8904f1",  # Campanha "[TN] Oferta - Formação Power BI"
        "product_label": "Formação Power BI com IA e Copilot (empresa)",
        "funnel_id":     "6894b0eb767596001722fd1f",  # "B2B - Corporativo"
        "deal_stage_id": "6894b0eb767596001722fd21",  # "Aguardando Atendimento"
        "deal_name_tpl": "LP - Formação Power BI · Empresa [{channel_label}] — {name}",
        "tags":          [
            "origem:LP-Formacao-Power-BI",
            "lp:formacao-power-bi",
            "oferta:formacao-power-bi",
            "b2b",
        ],
        "custom_fields": {},
        "rd_marketing": {
            "conversion_identifier": "oferta-formacao-power-bi-empresa",
            "tags": ["oferta-formacao-power-bi", "b2b"],
        },
    },
    # AI 360 · assinatura de IA da Impacta com o Olhar Digital (www.impacta.com.br/ofertas/ai-360).
    # Mesmo desenho do Excel e do Power BI. O interesse escolhido no formulário (só o AI 360
    # ou combo com Claude Pro, n8n ou Power BI) chega em turma_descricao e vai na descrição do negócio.
    "ai-360": {
        "oferta":        "ai-360",
        # Fonte e Campanha do negócio no RD CRM: ficam mesmo quando o vendedor renomeia.
        "rd_source_id":   "6b099eeb48755b0022513d17",  # Fonte "Página de oferta (Tech Now)"
        "rd_campaign_id": "6b0c87e724abf1001d526ee8",  # Campanha "[TN] Oferta - AI 360"
        "product_label": "AI 360 · Assinatura de IA",
        "funnel_id":     "6487550c634ed10022505f19",  # "B2C - Treinamentos"
        "deal_stage_id": "6487550c634ed10022505f1a",  # "Aguardando atendimento"
        "deal_name_tpl": "LP - AI 360 [{channel_label}] — {name}",
        "tags":          [
            "origem:LP-AI-360",
            "lp:ai-360",
            "oferta:ai-360",
        ],
        "custom_fields": {},
        "rd_marketing": {
            "conversion_identifier": "oferta-ai-360",
            "tags": ["oferta-ai-360"],
        },
    },
    "ai-360-empresa": {
        "oferta":        "ai-360",
        # Fonte e Campanha do negócio no RD CRM: ficam mesmo quando o vendedor renomeia.
        "rd_source_id":   "6b099eeb48755b0022513d17",  # Fonte "Página de oferta (Tech Now)"
        "rd_campaign_id": "6b0c87e724abf1001d526ee8",  # Campanha "[TN] Oferta - AI 360"
        "product_label": "AI 360 · Assinatura de IA (empresa)",
        "funnel_id":     "6894b0eb767596001722fd1f",  # "B2B - Corporativo"
        "deal_stage_id": "6894b0eb767596001722fd21",  # "Aguardando Atendimento"
        "deal_name_tpl": "LP - AI 360 · Empresa [{channel_label}] — {name}",
        "tags":          [
            "origem:LP-AI-360",
            "lp:ai-360",
            "oferta:ai-360",
            "b2b",
        ],
        "custom_fields": {},
        "rd_marketing": {
            "conversion_identifier": "oferta-ai-360-empresa",
            "tags": ["oferta-ai-360", "b2b"],
        },
    },
    # Formação Analista de Dados com IA (www.impacta.com.br/ofertas/formacao-analista-dados-ia).
    # Mesmo desenho do Excel e do Power BI. O diagnóstico de nivelamento da página chega em
    # extra.perfil_diagnostico (perfil|achou-erro-ia|select-N) e aparece na nota do negócio.
    "formacao-analista-dados-ia": {
        "oferta":        "formacao-analista-dados-ia",
        # Fonte e Campanha do negócio no RD CRM: ficam mesmo quando o vendedor renomeia.
        "rd_source_id":   "6b099eeb48755b0022513d17",  # Fonte "Página de oferta (Tech Now)"
        "rd_campaign_id": "6b15c70f3cafdc001d067716",  # Campanha "[TN] Oferta - Formação Analista de Dados com IA"
        "product_label": "Formação Analista de Dados com IA",
        "funnel_id":     "6487550c634ed10022505f19",  # "B2C - Treinamentos"
        "deal_stage_id": "6487550c634ed10022505f1a",  # "Aguardando atendimento"
        "deal_name_tpl": "LP - Formação Analista de Dados [{channel_label}] — {name}",
        "tags":          [
            "origem:LP-Formacao-Analista-Dados-IA",
            "lp:formacao-analista-dados-ia",
            "oferta:formacao-analista-dados-ia",
        ],
        "custom_fields": {},
        "rd_marketing": {
            "conversion_identifier": "oferta-formacao-analista-dados-ia",
            "tags": ["oferta-formacao-analista-dados-ia"],
        },
    },
    "formacao-analista-dados-ia-empresa": {
        "oferta":        "formacao-analista-dados-ia",
        # Fonte e Campanha do negócio no RD CRM: ficam mesmo quando o vendedor renomeia.
        "rd_source_id":   "6b099eeb48755b0022513d17",  # Fonte "Página de oferta (Tech Now)"
        "rd_campaign_id": "6b15c70f3cafdc001d067716",  # Campanha "[TN] Oferta - Formação Analista de Dados com IA"
        "product_label": "Formação Analista de Dados com IA (empresa)",
        "funnel_id":     "6894b0eb767596001722fd1f",  # "B2B - Corporativo"
        "deal_stage_id": "6894b0eb767596001722fd21",  # "Aguardando Atendimento"
        "deal_name_tpl": "LP - Formação Analista de Dados · Empresa [{channel_label}] — {name}",
        "tags":          [
            "origem:LP-Formacao-Analista-Dados-IA",
            "lp:formacao-analista-dados-ia",
            "oferta:formacao-analista-dados-ia",
            "b2b",
        ],
        "custom_fields": {},
        "rd_marketing": {
            "conversion_identifier": "oferta-formacao-analista-dados-ia-empresa",
            "tags": ["oferta-formacao-analista-dados-ia", "b2b"],
        },
    },
    # Formação Claude Pro com Agentes de IA (claude.impacta.com.br). Códigos fixos: não mudam a
    # cada turma, como os claude-pro-<mês>, que ficam para a página anterior e leads em voo.
    # A tarefa escolhida na página chega em extra.perfil_diagnostico e aparece na nota do negócio.
    "formacao-claude-pro": {
        "oferta":        "formacao-claude-pro",
        "rd_source_id":   "6b099eeb48755b0022513d17",  # Fonte "Página de oferta (Tech Now)"
        "rd_campaign_id": "6b312243d2f655001d24fec2",  # Campanha "[TN] Oferta - Formação Claude Pro"
        "product_label": "Formação Claude Pro",
        "funnel_id":     "6487550c634ed10022505f19",  # "B2C - Treinamentos"
        "deal_stage_id": "6487550c634ed10022505f1a",  # "Aguardando atendimento"
        "deal_name_tpl": "LP - Formação Claude Pro [{channel_label}] — {name}",
        "tags":          [
            "origem:LP-Formacao-Claude-Pro",
            "lp:formacao-claude-pro",
            "oferta:formacao-claude-pro",
        ],
        "custom_fields": {},
        "rd_marketing": {
            "conversion_identifier": "oferta-formacao-claude-pro",
            "tags": ["oferta-formacao-claude-pro"],
        },
    },
    "formacao-claude-pro-empresa": {
        "oferta":        "formacao-claude-pro",
        "rd_source_id":   "6b099eeb48755b0022513d17",  # Fonte "Página de oferta (Tech Now)"
        "rd_campaign_id": "6b312243d2f655001d24fec2",  # Campanha "[TN] Oferta - Formação Claude Pro"
        "product_label": "Formação Claude Pro (empresa)",
        "funnel_id":     "6894b0eb767596001722fd1f",  # "B2B - Corporativo"
        "deal_stage_id": "6894b0eb767596001722fd21",  # "Aguardando Atendimento"
        "deal_name_tpl": "LP - Formação Claude Pro · Empresa [{channel_label}] — {name}",
        "tags":          [
            "origem:LP-Formacao-Claude-Pro",
            "lp:formacao-claude-pro",
            "oferta:formacao-claude-pro",
            "b2b",
        ],
        "custom_fields": {},
        "rd_marketing": {
            "conversion_identifier": "oferta-formacao-claude-pro-empresa",
            "tags": ["oferta-formacao-claude-pro", "b2b"],
        },
    },
    # Página de IA Corporativa — ia-corporate / impacta.com.br/ia-corporate.
    "corporativo-ia": {
        "product_label": "IA Corporativa",
        "funnel_id":     "6894b0eb767596001722fd1f",  # "B2B - Corporativo" (mesmo do hub)
        "deal_stage_id": "6894b0eb767596001722fd21",  # "Aguardando Atendimento" (etapa de entrada)
        "deal_name_tpl": "LP - IA Corporativa [{channel_label}] — {name}",
        "tags":          [
            "origem:LP-IA-Corporativa",
            "lp:corporativo-ia",
            "b2b",
            "tema:ia",
        ],
        "custom_fields": {},
    },
}


def get_campaign(slug: str) -> Optional[CampaignConfig]:
    return CAMPAIGNS.get(slug)
