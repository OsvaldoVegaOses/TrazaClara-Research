const assert = require("node:assert/strict");
const { spawn } = require("node:child_process");
const { once } = require("node:events");
const { randomBytes } = require("node:crypto");
const { mkdtemp, rm } = require("node:fs/promises");
const { tmpdir } = require("node:os");
const { join } = require("node:path");

const { chromium } = require(process.env.TRAZACLARA_PLAYWRIGHT || "playwright");

async function main() {
  const dir = await mkdtemp(join(tmpdir(), "trazaclara-browser-"));
  const token = randomBytes(32).toString("hex");
  const server = spawn(process.env.TRAZACLARA_PYTHON || "python", ["-B","server.py","--port","0","--seed-vee"], {
    env: {...process.env, TRAZACLARA_TOKEN:token, TRAZACLARA_USERS:"{}", TRAZACLARA_DB:join(dir,"test.sqlite3")},
    stdio:["ignore","pipe","inherit"]
  });
  let browser;
  try {
    const [output] = await once(server.stdout, "data", {signal: AbortSignal.timeout(10000)});
    const url = output.toString().match(/http:\/\/127\.0\.0\.1:\d+/)[0];
    browser = await chromium.launch({executablePath:process.env.TRAZACLARA_CHROMIUM});
    const page = await browser.newPage();
    const errors = [];
    page.on("pageerror", error => errors.push(error.message));
    await page.goto(url);
    const click = name => page.getByRole("button",{name,exact:true}).click();
    const fill = (name, value) => page.getByLabel(name,{exact:true}).fill(value);
    await fill("Token local", token);
    await click("Entrar");
    await click("El futuro restringido");
    await click("Avances propuestos");
    const pilot = page.getByRole("heading",{name:"VEE-001 · Tres dimensiones del horizonte vital"}).locator("..");
    await pilot.getByText(/KE-VEE-001 · Propuesto/).waitFor();
    await pilot.getByText(/p\. 68 impresa/).first().click();
    const sourceLink = pilot.getByRole("link",{name:"Abrir documento consultado"}).first();
    await sourceLink.waitFor();
    assert.match(await sourceLink.getAttribute("href"), /worldbank\.org/);
    await page.locator("input[name=title]").fill("Proyecto de prueba en navegador");
    await click("Crear proyecto");
    await click("Preguntas e hipótesis");
    await fill("Contenido", "¿Qué cambia al comparar funciones?");
    await click("Registrar");
    await page.getByText("¿Qué cambia al comparar funciones?",{exact:true}).waitFor();
    await click("Cuaderno");
    await fill("Contenido", "Reflexión sintética sobre la comparación de funciones.");
    await click("Registrar");
    await click("Solicitar análisis");
    await page.getByText("analyst · Simulación",{exact:true}).waitFor();
    await click("Avances propuestos");
    const proposal = page.getByRole("heading",{name:"Propuesta simulada",exact:true}).locator("..");
    await proposal.getByLabel("Motivo",{exact:true}).fill("Incorporar como memo exploratorio de prueba.");
    await proposal.getByRole("button",{name:"Guardar decisión humana"}).click();
    await page.getByText(/Incorporado · Versión 2/).waitFor();
    await click("Historial");
    await page.getByText(/Incorporar como memo exploratorio de prueba/).waitFor();
    await click("Operaciones");
    await page.getByRole("combobox",{name:"Operación",exact:true}).selectOption("OP01");
    await fill("Objetivo", "Delimitar el contraste");
    await fill("Técnica", "Ejercicio conceptual");
    const inputs = page.locator('select[name="inputs"]');
    const values = await inputs.locator("option").evaluateAll(options =>
      options.map(option => ({label:option.textContent,value:option.value})));
    const question = values.find(option => option.label.includes("comparar funciones"));
    assert.ok(question, "La pregunta debe aparecer en los insumos: " + JSON.stringify(values));
    await inputs.selectOption(question.value);
    await click("Proponer operación");
    const operation = page.getByRole("heading",{name:"Problematización · Delimitar el contraste"}).locator("..");
    await operation.getByLabel("Motivo",{exact:true}).fill("Iniciar el contraste en el ejercicio.");
    await operation.getByRole("button",{name:"Guardar operación"}).click();
    await operation.getByLabel("Resultado",{exact:true}).fill("Precisar las funciones a comparar.");
    await operation.getByLabel("Motivo",{exact:true}).fill("Registrar el resultado.");
    await operation.getByLabel("Justificación analítica",{exact:true}).fill("La formulación requiere delimitación.");
    await operation.getByLabel("Pregunta original",{exact:true}).fill("¿Qué cambia al comparar funciones?");
    await operation.getByLabel("Límites",{exact:true}).fill("Funciones sociales.");
    await operation.getByLabel("Preguntas alternativas (uno por línea)",{exact:true}).fill("¿En qué período cambian?");
    await operation.getByRole("button",{name:"Guardar operación"}).click();
    await operation.getByText(/Resultados para revisión · v3/).waitFor();
    await click("Triangulación");
    await page.getByRole("heading",{name:"Triangulación",exact:true}).waitFor();
    assert.deepEqual(errors, []);
    console.log("OK navegador · flujo principal, operación hasta revisión y navegación CE-002");
  } finally {
    try {
      if (browser) await browser.close();
    } finally {
      if (server.exitCode === null && server.signalCode === null) {
        const exited = once(server,"exit");
        server.kill();
        await exited;
      }
      await rm(dir,{recursive:true,force:true});
    }
  }
}

main().catch(error => { console.error(error); process.exitCode = 1; });
