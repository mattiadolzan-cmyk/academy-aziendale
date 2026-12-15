from datetime import date, timedelta
from collections import Counter
import pytest
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from conftest import login

U="/api/utenti"
C="/api/corsi"
A="/api/assegnazioni-corsi"
S="/api/statistiche/academy"
course=dict(titolo="Prova",categoria="Test",durata_ore=2)
today=date.today()
def iso(days):
    return (today+timedelta(days=days)).isoformat()

def assignment(c):
    return dict(corso_id=next(x["id"] for x in c.get(C).json() if x["attivo"]),
        dipendente_id=next(x["id"] for x in c.get("/api/dipendenti").json() if x["email"]=="mario.rossi@example.com"),
        data_assegnazione=iso(-10),data_scadenza=iso(0))

def test_auth(client):
    for path in (C,A,S,U+"/me"):
        assert client.get(path).status_code==401
    for email in ("academy","assente"):
        assert client.post(U+"/login",json=dict(email=email+"@example.com",password="x")).status_code==401
    user=login(client,"academy")
    assert client.get(U+"/me").json()==user
    assert client.post(U+"/logout",headers={"origin":"https://invalid.example"}).status_code==403
    assert client.post(U+"/logout", json={"refresh_token":client.refresh_token}).status_code==204
    assert client.get(U+"/me").status_code==200
    del client.headers["Authorization"]
    assert client.get(U+"/me").status_code==401

def test_roles(mario):
    uid=mario.get(U+"/me").json()["id"]
    mine=mario.get(A).json()
    assert mine and all(x["dipendente_id"]==uid for x in mine)
    assert {x["id"] for x in mario.get(C).json()}=={x["corso_id"] for x in mine}
    assert mario.get(A+"?dipendenteId=1").status_code==403
    assert mario.get(S).status_code==403
    assert mario.get("/api/dipendenti").status_code==403
    for path in (C,A,U+"/register"):
        assert mario.post(path,json={"ruolo":"REFERENTE_ACADEMY"}).status_code==403
    login(mario,"academy")
    rows=mario.get(A).json()
    assert len(rows)>=42
    other=A+"/"+str(next(x["id"] for x in rows if x["dipendente_id"]!=uid))
    login(mario,"mario.rossi")
    assert mario.get(other).status_code==403
    assert mario.put(other+"/completa").status_code==403
    assert mario.put(other+"/annulla").status_code==403

def test_register(admin):
    data=dict(nome="Test",cognome="Test",email="TEST@example.com",password="Mario123")
    r=admin.post(U+"/register",json=data)
    assert r.status_code==201 and r.json()["email"]=="test@example.com"
    assert admin.post(U+"/register",json=data).status_code==409

@pytest.mark.parametrize("change",[{"titolo":"  "},{"categoria":""},{"durata_ore":0},{"durata_ore":-1},{"attivo":"yes"}])
def test_bad_course(admin,change):
    assert admin.post(C,json=course|change).status_code==422

def test_catalog(admin):
    for key in ("titolo","categoria"):
        assert admin.post(C,json={k:v for k,v in course.items() if k!=key}).status_code==422
    r=admin.post(C,json=course)
    assert r.status_code==201
    url=C+"/"+str(r.json()["id"])
    body=course|dict(titolo="Altro",attivo=True,obbligatorio=True)
    assert admin.put(url,json=body).json()["titolo"]=="Altro"
    assert not admin.put(url+"/disattiva").json()["attivo"]
    assert admin.post(A,json=assignment(admin)|{"corso_id":r.json()["id"]}).status_code==409
    assert admin.delete(url).status_code==204
    linked=admin.get(A).json()[0]["corso_id"]
    assert admin.delete(C+"/"+str(linked)).status_code==409

def test_assignment(admin):
    body=assignment(admin)
    for change,status in [({"dipendente_id":2147483647},404),({"corso_id":2147483647},404),
        ({"dipendente_id":admin.get(U+"/me").json()["id"]},422),
        ({"data_scadenza":iso(-11)},422),({"stato":"COMPLETATO"},422)]:
        assert admin.post(A,json=body|change).status_code==status
    r=admin.post(A,json=body|{"data_scadenza":iso(-1)})
    assert r.status_code==201 and r.json()["stato"]=="SCADUTO"
    url=A+"/"+str(r.json()["id"])
    assert admin.put(url,json=body).json()["stato"]=="ASSEGNATO"
    filtered=admin.get(A,params=dict(stato="ASSEGNATO",corsoId=body["corso_id"],
        dipendenteId=body["dipendente_id"],scadenzaDa=iso(0),scadenzaA=iso(0))).json()
    assert r.json()["id"] in [x["id"] for x in filtered]
    other=A+"/"+str(admin.post(A,json=body).json()["id"])
    assert admin.put(other+"/annulla").json()["stato"]=="ANNULLATO"
    assert admin.put(other,json=body).status_code==409
    login(admin,"mario.rossi")
    assert admin.put(other+"/completa").status_code==409
    assert admin.put(url+"/completa").json()["data_completamento"]==iso(0)
    assert admin.put(url+"/completa").status_code==409

def test_groups(admin):
    body=assignment(admin)
    uid=body["dipendente_id"]
    rows=admin.get(A,params={"dipendenteId":uid}).json()
    def counts(done=False):
        return Counter((a["data_assegnazione"][:7],a["corso"]["categoria"]) for a in rows
            if a["stato"]!="ANNULLATO" and (not done or a["stato"]=="COMPLETATO"))
    totals,completed=counts(),counts(True)
    groups=admin.get(S,params={"dipendenteId":uid}).json()
    assert len(groups)==len(totals)>1
    for g in groups:
        key=(g["mese"],g["categoria"])
        assert g["numeroAssegnazioni"]==totals[key]
        assert g["numeroCompletamenti"]==completed[key]
        assert g["percentualeCompletamento"]==round(100*completed[key]/totals[key],2)
        assert admin.get(S,params=dict(mese=key[0],categoria=key[1],dipendenteId=uid)).json()==[g]
    assert admin.get(S+"?dataDa=1900-01-01&dataA=1900-02-01").json()==[]
    assert admin.get(S+"?mese=2026-13").status_code==422
    assert admin.get(S+"?dataDa=2026-02-01&dataA=2026-01-01").status_code==422

@pytest.mark.parametrize("sql",[
    "update utenti set email='duplicate@example.com'",
    "update corsi_academy set durata_ore=-1",
    "update assegnazioni_corsi set corso_id=-1",
    "update assegnazioni_corsi set data_scadenza=data_assegnazione-1",
    "update assegnazioni_corsi set stato='COMPLETATO',data_completamento=null"])
def test_constraints(db,sql):
    with pytest.raises(IntegrityError):
        db.execute(text(sql))
        db.commit()
    db.rollback()
    assert db.scalar(text("select count(*) from utenti"))>=8