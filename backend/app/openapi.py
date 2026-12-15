"""Esempi e risposte comuni applicati alle operazioni generate da FastAPI."""
from . import config

person = dict(id=1, nome="Elena", cognome="Villa", email="academy@example.com", ruolo="REFERENTE_ACADEMY")
employee = dict(id=3, nome="Mario", cognome="Rossi", email="mario.rossi@example.com", ruolo="DIPENDENTE")
tokens = dict(access_token="JWT_ACCESS_TOKEN", refresh_token="JWT_REFRESH_TOKEN",
              token_type="bearer", expires_in=config.minutes * 60)
course = dict(titolo="Laboratorio Swagger", descrizione="Prova delle API aziendali.",
              categoria="Laboratorio API", durata_ore=2, obbligatorio=False, attivo=True)
assignment = dict(corso_id=11, dipendente_id=3, data_assegnazione="2026-12-15", data_scadenza="2026-12-29")
signup = dict(nome="Sara", cognome="Prova", email="sara.signup@example.com", password="SoloTest123!")
inputs = {
    "Login": dict(email=person["email"], password="Academy123!"),
    "RefreshRequest": dict(refresh_token="JWT_REFRESH_TOKEN"),
    "Signup": signup,
    "Register": dict(signup, email="sara.admin@example.com", ruolo="DIPENDENTE"),
    "CourseCreate": course, "CourseEdit": dict(course, durata_ore=3.5),
    "AssignmentCreate": assignment, "AssignmentEdit": dict(assignment, data_scadenza="2027-01-05"),
}
outputs = {
    "LoginResult": dict(tokens, user=person), "TokenPair": tokens, "Person": employee,
    "CourseOut": dict(course, id=11, durata_ore="2.00"),
    "Summary": dict(mese="2026-12", categoria=course["categoria"], numeroAssegnazioni=1,
                    numeroCompletamenti=1, percentualeCompletamento=100.0)
}
outputs["AssignmentOut"] = dict(assignment, id=45, stato="ASSEGNATO", giorni=14,
                                data_completamento=None, dipendente=employee, corso=outputs["CourseOut"])
messages = {401: "Sessione scaduta o non valida", 403: "Operazione non autorizzata",
            404: "Risorsa non trovata", 409: "Dati in conflitto con un record esistente",
            422: "Valore mancante o non valido", 500: "Errore interno del server"}


def describe(schema):
    tags = {"utenti": "Autenticazione e utenti", "dipendenti": "Dipendenti", "corsi": "Catalogo corsi",
            "assegnazioni-corsi": "Assegnazioni", "statistiche": "Statistiche"}
    for path, methods in schema["paths"].items():
        if path == "/health":
            methods["get"]["responses"]["200"]["content"]["application/json"]["example"] = {"status": "ok"}
            continue
        group = path.split("/")[2]
        for method, op in methods.items():
            name = op["operationId"].split("_api_")[0]
            op["tags"] = [tags[group]]
            responses = op["responses"]
            errors = {500}
            if "security" in op or name in {"login", "refresh", "logout"}:
                errors.add(401)
            if method != "get" or name not in {"me", "corso", "corsi"}:
                errors.add(403)
            if "{id}" in path or name == "assegna":
                errors.add(404)
            if name in {"signup", "registra", "elimina", "assegna", "modifica", "annulla", "completa"}:
                errors.add(409)
            if "422" in responses:
                errors.add(422)
            for code in sorted(errors):
                message = messages[code]
                if code == 401 and name in {"refresh", "logout"}:
                    message = "Refresh token scaduto, revocato o non valido"
                if code == 401 and name == "login":
                    message = "Credenziali non valide"
                if code == 403 and "security" not in op:
                    message = "Origine non consentita"
                if code == 409 and name in {"signup", "registra"}:
                    message = "Email già registrata"
                responses[str(code)] = {"description": message, "content": {"application/json": {
                    "schema": {"$ref": "#/components/schemas/ApiError"}, "example": {"detail": message}}}}
                if code == 401 and "security" in op:
                    responses["401"]["headers"] = {"WWW-Authenticate": {"schema": {"type": "string", "example": "Bearer"}}}

            if "requestBody" in op:
                body = op["requestBody"]["content"]["application/json"]
                body["example"] = inputs[body["schema"]["$ref"].split("/")[-1]]
            result = responses.get("200") or responses.get("201")
            if not result:
                continue
            media = result["content"]["application/json"]
            model = media["schema"]
            example = outputs[model.get("items", model)["$ref"].split("/")[-1]].copy()
            if name == "me":
                example = person
            elif name in {"signup", "registra"}:
                example.update({k: v for k, v in body["example"].items() if k != "password"}, id=9)
            elif name == "disattiva":
                example.update(attivo=False)
            elif name == "modifica_corso":
                example.update(durata_ore="3.50")
            elif name == "modifica":
                example.update(data_scadenza="2027-01-05", giorni=21)
            elif name == "completa":
                example.update(stato="COMPLETATO", data_completamento="2026-12-15")
            elif name == "annulla":
                example.update(stato="ANNULLATO")
            media["example"] = [example] if "items" in model else example
    return schema
