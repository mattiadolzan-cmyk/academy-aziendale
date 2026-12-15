import { test, expect, type Page } from "@playwright/test"

async function access(page: Page, admin: boolean) {
  await page.goto("/login")
  await page.getByLabel("Email").fill(admin ? "academy@example.com" : "mario.rossi@example.com")
  await page.getByLabel("Password").fill(admin ? "Academy123!" : "Dipendente123!")
  await page.getByRole("button", { name: "Accedi" }).click()
  await expect(page).toHaveURL(admin ? /academy\/dashboard/ : /dipendente\/dashboard/)
}

async function fillRegistration(page: Page, email: string) {
  await page.getByLabel("Nome", { exact: true }).fill("Sara")
  await page.getByLabel("Cognome").fill("Prova")
  await page.getByLabel("Email").fill(email)
  await page.getByLabel("Password", { exact: true }).fill("TestDemo123!")
  await page.getByLabel("Conferma password").fill("TestDemo123!")
}

test("login e registrazione mobile, validazione e navigazione", async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 })
  const requests: string[] = []
  page.on("request", r => { if (r.url().endsWith("/utenti/signup")) requests.push(r.method()) })
  await page.goto("/login")
  await page.getByRole("link", { name: "Registrati qui" }).click()
  await expect(page).toHaveURL(/\/register$/)
  await expect(page.getByRole("combobox")).toHaveCount(0)
  const submit = page.getByRole("button", { name: "Registrati" })
  await expect(submit).toBeDisabled()
  await expect(page.locator("input:invalid")).toHaveCount(5)
  await checkRules(page, "Registrati")
  await fillRegistration(page, "errore")
  await expect(page.locator("input[type=email]:invalid")).toHaveCount(1)
  await page.getByLabel("Email").fill("prova@example.com")
  await page.getByLabel("Conferma password").fill("Diversa")
  await expect(submit).toBeDisabled()
  await expect(page.getByRole("alert")).toContainText("non coincidono")
  expect(requests).toEqual([])
  expect(await page.evaluate(() => document.body.scrollWidth)).toBeLessThanOrEqual(390)
  await page.getByRole("link", { name: "Accedi qui" }).click()
  await expect(page).toHaveURL(/\/login$/)
})

test("registrazione autonoma, conferma, duplicato e login dipendente", async ({ page }) => {
  const email = "autonomo." + Date.now() + "@example.com"
  await page.goto("/register")
  await fillRegistration(page, email)
  const pending = page.waitForResponse(r => r.url().endsWith("/utenti/signup") && r.request().method() === "POST")
  await page.getByRole("button", { name: "Registrati" }).click()
  const response = await pending
  expect(response.status()).toBe(201)
  expect(Object.keys(response.request().postDataJSON()).sort()).toEqual(["cognome", "email", "nome", "password"])
  expect((await response.json()).ruolo).toBe("DIPENDENTE")
  await expect(page).toHaveURL(/\/login$/)
  await expect(page.getByRole("status")).toHaveText("Registrazione completata con successo")
  await page.getByRole("link", { name: "Registrati qui" }).click()
  await fillRegistration(page, email.toUpperCase())
  await page.getByRole("button", { name: "Registrati" }).click()
  await expect(page.getByRole("alert")).toContainText("Email già registrata")
  await page.getByRole("link", { name: "Accedi qui" }).click()
  await page.getByLabel("Email").fill(email)
  await page.getByLabel("Password").fill("TestDemo123!")
  await page.getByRole("button", { name: "Accedi" }).click()
  await expect(page).toHaveURL(/dipendente\/dashboard/)
  await expect(page.getByRole("heading", { name: "Ciao, Sara" })).toBeVisible()
  await page.goto("/academy/dipendenti")
  await expect(page.getByText(/403/)).toBeVisible()
})

test("il referente mantiene la creazione amministrativa", async ({ page }) => {
  await access(page, true)
  const email = "gestione." + Date.now() + "@example.com"
  await page.goto("/academy/dipendenti")
  await page.getByRole("button", { name: "Nuovo utente" }).click()
  await page.locator("input[name=nome]").fill("Sara")
  await page.locator("input[name=cognome]").fill("Prova")
  await page.locator("input[name=email]").fill(email)
  await checkRules(page, "Crea utente")
  await page.getByLabel("Ruolo").selectOption("DIPENDENTE")
  const pending = page.waitForResponse(r => r.url().endsWith("/utenti/register") && r.request().method() === "POST")
  await page.getByRole("button", { name: "Crea utente" }).click()
  expect((await pending).status()).toBe(201)
  await expect(page.getByRole("status")).toContainText("Operazione completata")
  await page.getByRole("searchbox").fill(email)
  await expect(page.locator("tbody tr")).toHaveCount(1)
  await expect(page.locator("tbody")).toContainText(email)
})

async function checkRules(page: Page, button: string) {
  const password = page.getByLabel("Password", { exact: true })
  const confirm = page.getByLabel("Conferma password")
  const submit = page.getByRole("button", { name: button, exact: true })
  const rules = page.getByRole("list", { name: "Requisiti della password" })
  const cases: [string, boolean[]][] = [
    ["Mario123", [true, true, true]],
    ["Marioabc!", [true, true, true]],
    ["Mario123!", [true, true, true]],
    ["mario123", [true, false, true]],
    ["Marioabc", [true, true, false]],
    ["Mario1", [false, true, true]]
  ]
  for (const [value, expected] of cases) {
    await password.fill(value)
    await confirm.fill(value)
    for (const [index, met] of expected.entries()) {
      await expect(rules.getByRole("listitem").nth(index)).toHaveClass(met ? /text-green/ : /text-red/)
    }
    await expect(submit).toBeEnabled({ enabled: expected.every(Boolean) })
  }
  await password.fill("Mario123")
  await expect(submit).toBeDisabled()
  await expect(page.getByRole("alert")).toContainText("non coincidono")
  await confirm.fill("Mario123")
  await expect(submit).toBeEnabled()
}
