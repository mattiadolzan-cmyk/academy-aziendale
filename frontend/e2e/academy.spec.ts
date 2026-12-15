import { test, expect, type Page } from "@playwright/test"

async function login(page: Page, admin = true) {
  await page.goto("/login")
  await page.getByLabel("Email").fill((admin ? "academy" : "mario.rossi") + "@example.com")
  await page.getByLabel("Password").fill(admin ? "Academy123!" : "Dipendente123!")
  await page.getByText("Accedi", { exact: true }).last().click()
  await expect(page.getByRole("heading", { name: /Ciao,/ })).toBeVisible()
}

test("protezione pagine e navigazione mobile", async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 })
  await page.goto("/academy/dashboard")
  await expect(page).toHaveURL(/login/)
  await page.getByLabel("Email").fill("academy@example.com")
  await page.getByLabel("Password").fill("errata")
  await page.getByRole("button", { name: "Accedi" }).click()
  await expect(page.getByRole("alert")).toContainText("Credenziali")
  await login(page, false)
  await page.reload()
  await page.getByLabel("Menu").click()
  await page.getByText("Scadenze", { exact: true }).first().click()
  await expect(page.getByRole("heading", { name: "Scadenze" })).toBeVisible()
  expect(await page.evaluate(() => document.body.scrollWidth)).toBeLessThanOrEqual(390)
  await page.goto("/academy/statistiche")
  await expect(page.getByText(/403/)).toBeVisible()
})

test("catalogo e ciclo delle assegnazioni", async ({ page }) => {
  const name = "Corso " + Date.now()
  const button = (name: string) => page.getByRole("button", { name, exact: true })
  const link = (name: string) => page.getByRole("link", { name, exact: true })
  page.on("dialog", dialog => dialog.accept())
  await login(page)
  await link("Catalogo corsi").click()
  await link("Nuovo corso").click()
  await page.getByLabel("Titolo").fill(name)
  await page.getByLabel("Categoria").fill(name)
  await page.getByLabel("Durata in ore").fill("3")
  await button("Salva").click()
  await link(name).click()
  await link("Modifica").click()
  await page.getByLabel("Durata in ore").fill("4")
  await button("Salva").click()
  await page.getByLabel("Titolo").fill(name)
  await expect(page.getByRole("row").last()).toContainText("4 h")
  await link("Assegnazioni").click()
  for (let i = 0; i < 2; i++) {
    await link("Nuova assegnazione").click()
    await page.locator('select[name="dipendente_id"]').selectOption({ label: "Mario Rossi · mario.rossi@example.com" })
    await page.locator('select[name="corso_id"]').selectOption({ label: name })
    await page.getByLabel("Data di scadenza").fill("2099-12-30")
    await button("Salva").click()
    await link(name).first().click()
    if (!i) {
      await link("Modifica").click()
      await page.getByLabel("Data di scadenza").fill("2099-12-31")
      await button("Salva").click()
      await link(name).click()
      await button("Annulla assegnazione").click()
      await expect(page.locator(".badge")).toHaveText("annullato")
    }
    await link("Assegnazioni").click()
  }
  await button("Logout").click()
  await expect(page).toHaveURL(/login/)
  await login(page, false)
  await link("I miei corsi").click()
  await page.getByLabel("Stato").selectOption("ASSEGNATO")
  await link(name).click()
  await button("Segna come completato").click()
  await expect(page.locator(".badge")).toHaveText("completato")
  await button("Logout").click()
  await expect(page).toHaveURL(/login/)
  await login(page)
  await link("Statistiche").click()
  await page.getByLabel("Categoria").selectOption({ label: name })
  await expect(page.locator("tbody")).toContainText("100,00%")
  await link("Catalogo corsi").click()
  await link(name).click()
  await button("Disattiva").click()
  await expect(page.locator(".badge")).toHaveText("inattivo")
  await expect(button("Elimina")).toHaveCount(0)
})

test("eliminazione senza storico", async ({ page }) => {
  await login(page)
  const name = "Elimina " + Date.now()
  await page.goto("/academy/corsi/nuovo")
  await page.getByLabel("Titolo").fill(name)
  await page.getByLabel("Categoria").fill("Test")
  await page.getByLabel("Durata in ore").fill("1")
  await page.getByRole("button", { name: "Salva" }).click()
  await page.getByRole("link", { name }).click()
  page.once("dialog", dialog => dialog.accept())
  await page.getByRole("button", { name: "Elimina" }).click()
  await expect(page.getByRole("heading", { name: "Catalogo corsi" })).toBeVisible()
  await expect(page.getByRole("link", { name })).toHaveCount(0)
})
test("Bearer, rinnovo condiviso, 403 e sessione scaduta", async ({ page }) => {
  await login(page)
  let renewals = 0
  let original = ""
  let denied = 0
  page.on("request", r => {
    if (r.url().endsWith("/utenti/refresh") && r.method() === "POST") renewals++
  })
  const retried = page.waitForResponse(r => r.url().endsWith("/api/corsi") && r.status() === 200)
  await page.route("**/api/**", async route => {
    const r = route.request()
    if (r.method() === "GET") {
      const header = r.headers().authorization
      expect(header?.startsWith("Bearer ")).toBe(true)
      original ||= header
      if (header === original) {
        denied++
        return route.fulfill({ status: 401, json: { detail: "Scaduto" } })
      }
    }
    await route.continue()
  })
  await page.getByRole("link", { name: "Catalogo corsi" }).click()
  await expect(page.getByRole("heading", { name: "Catalogo corsi" })).toBeVisible()
  await expect.poll(() => renewals).toBe(1)
  await retried
  expect(denied).toBeGreaterThan(1)
  expect(renewals).toBe(1)
  await page.route("**/api/corsi", route => route.fulfill({ status: 403, json: { detail: "Vietato" } }))
  await page.getByRole("link", { name: "Assegnazioni" }).click()
  await expect(page.getByRole("alert")).toContainText("Vietato")
  expect(renewals).toBe(1)
  await page.evaluate(() => sessionStorage.setItem("academy.refresh", "invalid"))
  await page.reload()
  await expect(page).toHaveURL(/login$/)
  await expect(page.getByRole("alert")).toContainText("Sessione scaduta")
  expect(await page.evaluate(() => sessionStorage.getItem("academy.refresh") === null)).toBe(true)
})
