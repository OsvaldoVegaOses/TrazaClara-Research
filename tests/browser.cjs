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
    env: {...process.env, TRAZACLARA_TOKEN:token, TRAZACLARA_USERS:"{}", TRAZACLARA_DB:join(dir,"test.sqlite3"),
      TRAZACLARA_DATA_DIR:join(dir,"data")},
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
    const operationForm = page.locator("form").filter({has:page.getByRole("button",{name:"Proponer operación",exact:true})});
    const inputs = operationForm.locator("select[name=inputs]");
    await inputs.locator("option").filter({hasText:"comparar funciones"}).waitFor({state:"attached"});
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
    const cognitiveForm = page.locator("form").filter({has:page.getByRole("button",{name:"Preparar operación TCE",exact:true})});
    await cognitiveForm.locator("select[name=subject]").selectOption(question.value);
    await fill("Objetivo de TCE", "Examinar una pregunta de manera simulada");
    await click("Preparar operación TCE");
    const cognitiveTask = page.getByRole("heading",{name:"OP01 · analyst",exact:true}).locator("..");
    await cognitiveTask.getByRole("button",{name:"Ejecutar simulación",exact:true}).click();
    await click("Avances propuestos");
    const cognitiveProposal = page.getByRole("heading",{name:"Problematización simulada",exact:true}).locator("..");
    await cognitiveProposal.getByText(/Propuesto · Versión 1/).waitFor();
    await cognitiveProposal.getByText("Propuesta simulada",{exact:false}).waitFor();
    await click("Triangulación");
    await page.getByRole("heading",{name:"Triangulación",exact:true}).waitFor();
    await click("Fuentes");
    await fill("Contenido", "Publicación consultada durante la prueba");
    await click("Registrar");
    await fill("Localizador del documento", "Resumen editorial de prueba");
    await fill("Procedencia y base de acceso", "Texto de la prueba de navegador");
    await fill("Contenido del documento", "Las oportunidades y las expectativas son distintas.");
    await click("Registrar documento");
    const document = page.getByRole("heading",{name:"Resumen registrado",exact:true}).locator("..");
    await document.getByRole("button",{name:"Ver contenido",exact:true}).click();
    await document.getByText("Las oportunidades y las expectativas son distintas.",{exact:true}).waitFor();
    await fill("Localizador del pasaje", "Resumen, frase 1");
    await fill("Pasaje consultado", "Las oportunidades y las expectativas son distintas.");
    await document.locator("select[name=consulted]").selectOption("yes");
    await click("Registrar pasaje consultado");
    const passage = page.getByRole("heading",{name:"Fragmento",exact:true}).locator("..");
    await passage.getByText("Las oportunidades y las expectativas son distintas.",{exact:true}).waitFor();
    await click("Complejidad");
    await page.locator("form").filter({has:page.getByRole("button",{name:"Guardar perfil epistemológico",exact:true})})
      .locator("select[name=subject]").selectOption(question.value);
    await fill("Alcance territorial", "Comuna del ejercicio");
    await click("Guardar perfil epistemológico");
    await page.getByText("Comuna del ejercicio",{exact:true}).waitFor();
    const uncertainty = page.locator("form").filter({has:page.getByRole("button",{name:"Registrar incertidumbre",exact:true})});
    await uncertainty.locator("select[name=subject]").selectOption(question.value);
    await uncertainty.locator("select[name=kind]").selectOption("contingency");
    await fill("Justificación de la incertidumbre", "La política varía en el tiempo.");
    await fill("Consecuencias de la incertidumbre", "Acotar la inferencia.");
    await fill("Condiciones de revisión de la incertidumbre", "Consultar otra fecha.");
    await click("Registrar incertidumbre");
    await page.getByText(/Contingencia · La política varía en el tiempo/).waitFor();
    const recommendation = page.locator("form").filter({has:page.getByRole("button",{name:"Recomendar movimiento",exact:true})});
    await recommendation.locator("select[name=subject]").selectOption(question.value);
    await fill("Objetivo de la recomendación", "Conservar las lecturas abiertas.");
    await click("Recomendar movimiento");
    await page.getByRole("heading",{name:"Conservar controversias e incertidumbres",exact:true}).waitFor();
    await click("Revisión humana");
    await page.getByRole("heading",{name:"Propuesta epistemológica",exact:true}).first().waitFor();
    await page.getByRole("heading",{name:"Problematización simulada",exact:true}).waitFor();
    assert.deepEqual(errors, []);
    console.log("OK navegador · VEE-001, revisión humana, TCE-001, CE-002, registro documental y CE-004");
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
