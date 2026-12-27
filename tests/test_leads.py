"""
Smoke tests do endpoint /api/leads.

Não chamam o RD CRM real — apenas validam o contrato HTTP do serviço (404 para campanha
desconhecida, 422 para payload inválido). Para testar a criação real de Deal no RD CRM,
use o curl do README.md com RD_CRM_TOKEN configurado.
"""

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_healthz():
    r = client.get("/api/healthz")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}


def test_lead_unknown_campaign():
    r = client.post("/api/leads", json={
        "campaign_slug": "campanha-inexistente",
        "name": "Teste",
        "email": "teste@x.com",
    })
    assert r.status_code == 404


def test_lead_missing_email_and_phone():
    r = client.post("/api/leads", json={
        "campaign_slug": "claude-pro-maio-2026",
        "name": "Teste",
    })
    assert r.status_code == 422  # Pydantic validation


def test_get_campaign_config():
    r = client.get("/api/campaigns/claude-pro-maio-2026")
    assert r.status_code == 200
    data = r.json()
    assert "funnel_id" in data
    assert "deal_stage_id" in data
    assert "{name}" in data["deal_name_tpl"]
    assert "LP - Curso Claude" in data["deal_name_tpl"]
    assert "origem:LP-Curso-Claude" in data.get("tags", [])


def test_get_unknown_campaign_404():
    r = client.get("/api/campaigns/nao-existe")
    assert r.status_code == 404


def test_formacao_excel_campaigns():
    """Ofertas da Tech Now: um código por oferta, sem mês; empresa vai pro B2B."""
    pessoa = client.get("/api/campaigns/formacao-excel").json()
    empresa = client.get("/api/campaigns/formacao-excel-empresa").json()
    assert pessoa["funnel_id"] == "6487550c634ed10022505f19"   # B2C - Treinamentos
    assert empresa["funnel_id"] == "6894b0eb767596001722fd1f"  # B2B - Corporativo
    assert "oferta:formacao-excel" in pessoa["tags"]
    assert "b2b" in empresa["tags"]


def test_cors_ofertas_origin():
    r = client.options("/api/leads", headers={
        "Origin": "https://ofertas.technowhub.ai",
        "Access-Control-Request-Method": "POST",
    })
    assert r.headers.get("access-control-allow-origin") == "https://ofertas.technowhub.ai"


def test_description_groups_extra():
    from app.api.leads import _build_lead_description
    from app.models.lead import LeadIn
    lead = LeadIn(campaign_slug="formacao-excel", name="Teste", email="t@x.com", channel="form",
                  extra={"produto": "Formação Excel", "modalidade": "online", "turma_descricao": "Módulo I · Online · 05/12",
                         "gclid": "abc", "campo_novo": "x", "vazio": ""})
    d = _build_lead_description(lead, {"product_label": "Formação Excel"})
    assert "INTERESSE" in d and "Turma escolhida: Módulo I · Online · 05/12" in d
    assert "RASTREAMENTO" in d and "gclid (Google Ads): abc" in d
    assert "OUTROS DADOS" in d and "campo_novo: x" in d
    assert "vazio" not in d


def test_formacao_power_bi_campaigns():
    """Power BI espelha o Excel: B2C pessoa, B2B empresa, mesma regra de tags."""
    pessoa = client.get("/api/campaigns/formacao-power-bi")
    empresa = client.get("/api/campaigns/formacao-power-bi-empresa")
    assert pessoa.status_code == 200 and empresa.status_code == 200
    pessoa, empresa = pessoa.json(), empresa.json()
    excel = client.get("/api/campaigns/formacao-excel").json()
    excel_emp = client.get("/api/campaigns/formacao-excel-empresa").json()
    assert pessoa["oferta"] == empresa["oferta"] == "formacao-power-bi"
    assert (pessoa["funnel_id"], pessoa["deal_stage_id"]) == (excel["funnel_id"], excel["deal_stage_id"])
    assert (empresa["funnel_id"], empresa["deal_stage_id"]) == (excel_emp["funnel_id"], excel_emp["deal_stage_id"])
    assert "LP - Formação Power BI" in pessoa["deal_name_tpl"]
    assert "Empresa" in empresa["deal_name_tpl"]
    assert "oferta:formacao-power-bi" in pessoa["tags"]
    assert "b2b" in empresa["tags"] and "b2b" not in pessoa["tags"]
    assert pessoa["rd_marketing"]["conversion_identifier"] == "oferta-formacao-power-bi"
    assert empresa["rd_marketing"]["conversion_identifier"] == "oferta-formacao-power-bi-empresa"



def test_ai_360_campaigns():
    """AI 360 segue o desenho do Excel e do Power BI: B2C pessoa, B2B empresa."""
    pessoa = client.get("/api/campaigns/ai-360")
    empresa = client.get("/api/campaigns/ai-360-empresa")
    assert pessoa.status_code == 200 and empresa.status_code == 200
    pessoa, empresa = pessoa.json(), empresa.json()
    excel = client.get("/api/campaigns/formacao-excel").json()
    excel_emp = client.get("/api/campaigns/formacao-excel-empresa").json()
    assert pessoa["oferta"] == empresa["oferta"] == "ai-360"
    assert (pessoa["funnel_id"], pessoa["deal_stage_id"]) == (excel["funnel_id"], excel["deal_stage_id"])
    assert (empresa["funnel_id"], empresa["deal_stage_id"]) == (excel_emp["funnel_id"], excel_emp["deal_stage_id"])
    assert "LP - AI 360" in pessoa["deal_name_tpl"] and "Empresa" in empresa["deal_name_tpl"]
    assert "oferta:ai-360" in pessoa["tags"]
    assert "b2b" in empresa["tags"] and "b2b" not in pessoa["tags"]
    assert pessoa["rd_marketing"]["conversion_identifier"] == "oferta-ai-360"
    assert empresa["rd_marketing"]["conversion_identifier"] == "oferta-ai-360-empresa"

def test_formacao_analista_dados_ia_campaigns():
    """Analista de Dados com IA segue o desenho do Excel e do Power BI: B2C pessoa, B2B empresa."""
    pessoa = client.get("/api/campaigns/formacao-analista-dados-ia")
    empresa = client.get("/api/campaigns/formacao-analista-dados-ia-empresa")
    assert pessoa.status_code == 200 and empresa.status_code == 200
    pessoa, empresa = pessoa.json(), empresa.json()
    excel = client.get("/api/campaigns/formacao-excel").json()
    excel_emp = client.get("/api/campaigns/formacao-excel-empresa").json()
    assert pessoa["oferta"] == empresa["oferta"] == "formacao-analista-dados-ia"
    assert (pessoa["funnel_id"], pessoa["deal_stage_id"]) == (excel["funnel_id"], excel["deal_stage_id"])
    assert (empresa["funnel_id"], empresa["deal_stage_id"]) == (excel_emp["funnel_id"], excel_emp["deal_stage_id"])
    assert "b2b" in empresa["tags"] and "b2b" not in pessoa["tags"]
    assert pessoa["rd_marketing"]["conversion_identifier"] == "oferta-formacao-analista-dados-ia"
    assert empresa["rd_marketing"]["conversion_identifier"] == "oferta-formacao-analista-dados-ia-empresa"


def test_cors_www_impacta_origin():
    """A página em www.impacta.com.br/ofertas/ chama a integração direto do navegador."""
    r = client.options("/api/leads", headers={
        "Origin": "https://www.impacta.com.br",
        "Access-Control-Request-Method": "POST",
    })
    assert r.headers.get("access-control-allow-origin") == "https://www.impacta.com.br"


def test_whatsapp_click_repassa_wa_ref(monkeypatch):
    """O código da mensagem do WhatsApp e a atribuição do clique chegam ao IRIS; fbc/fbp não."""
    from app.services import iris_webhook
    enviados = []
    monkeypatch.setattr(iris_webhook, "emit", lambda ev, payload: enviados.append((ev, payload)))
    r = client.post("/api/leads/whatsapp-click", json={
        "campaign_slug": "formacao-power-bi",
        "source_page": "https://www.impacta.com.br/ofertas/formacao-power-bi?utm_source=meta",
        "utm": {"source": "meta", "medium": "cpc", "campaign": "powerbi-m2-rmkt"},
        "wa_ref": "29HCUZ", "placement": "hero", "oferta": "formacao-power-bi", "lead_id": "abc",
        "extra": {"wa_ref": "29HCUZ", "fbclid": "IwAR123", "clique_tipo": "fbclid", "utm_id": "120",
                  "fbc": "fb.1.x", "fbp": "fb.1.y", "ga_client_id": "1.2", "gclid": None},
    })
    assert r.status_code == 200
    ev, p = enviados[0]
    assert ev == "whatsapp.click"
    assert p["wa_ref"] == "29HCUZ" and p["placement"] == "hero" and p["oferta"] == "formacao-power-bi"
    assert p["atribuicao"] == {"fbclid": "IwAR123", "clique_tipo": "fbclid", "utm_id": "120"}
    assert p["utm"]["campaign"] == "powerbi-m2-rmkt"


def test_whatsapp_click_sem_wa_ref_continua_ok(monkeypatch):
    """Página antiga (sem wa_ref/extra) segue funcionando."""
    from app.services import iris_webhook
    monkeypatch.setattr(iris_webhook, "emit", lambda ev, payload: None)
    r = client.post("/api/leads/whatsapp-click", json={"campaign_slug": "claude-pro-dezembro-2026"})
    assert r.status_code == 200


def test_turmas_do_claude_pro_cadastradas():
    """A LP do Claude troca de código a cada turma: sem o cadastro, o lead se perde em 404."""
    for slug in ("claude-pro-dezembro-2026", "claude-pro-janeiro-2027"):
        assert client.get(f"/api/campaigns/{slug}").status_code == 200


def test_formacao_claude_pro_campaigns():
    """Claude Pro com código fixo por oferta: B2C pessoa, B2B empresa. Os códigos por turma continuam."""
    pessoa = client.get("/api/campaigns/formacao-claude-pro")
    empresa = client.get("/api/campaigns/formacao-claude-pro-empresa")
    assert pessoa.status_code == 200 and empresa.status_code == 200
    pessoa, empresa = pessoa.json(), empresa.json()
    excel = client.get("/api/campaigns/formacao-excel").json()
    excel_emp = client.get("/api/campaigns/formacao-excel-empresa").json()
    assert pessoa["oferta"] == empresa["oferta"] == "formacao-claude-pro"
    assert (pessoa["funnel_id"], pessoa["deal_stage_id"]) == (excel["funnel_id"], excel["deal_stage_id"])
    assert (empresa["funnel_id"], empresa["deal_stage_id"]) == (excel_emp["funnel_id"], excel_emp["deal_stage_id"])
    assert "b2b" in empresa["tags"] and "b2b" not in pessoa["tags"]
    assert pessoa["rd_marketing"]["conversion_identifier"] == "oferta-formacao-claude-pro"
    assert empresa["rd_marketing"]["conversion_identifier"] == "oferta-formacao-claude-pro-empresa"
    assert pessoa["rd_campaign_id"] == empresa["rd_campaign_id"] == "6b312243d2f655001d24fec2"
    assert client.get("/api/campaigns/claude-pro-janeiro-2027").status_code == 200


def test_sem_rotas_de_debug():
    """A API só expõe saúde, leads e pixel."""
    assert client.get("/api/debug/deals/000000000000000000000000").status_code == 404
    assert client.get("/api/debug/contacts/000000000000000000000000").status_code == 404
    assert not [r.path for r in client.app.routes if "debug" in getattr(r, "path", "")]
