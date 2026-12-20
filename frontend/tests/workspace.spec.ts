import { test, expect } from '@playwright/test';
import type { Page } from '@playwright/test';
import { spawn, spawnSync } from 'node:child_process';
import type { ChildProcess } from 'node:child_process';
import { randomBytes } from 'node:crypto';
import { copyFile, mkdtemp, readFile, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const frontend = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const root = resolve(frontend, '..');
const observed = process.env.UX001_OBSERVATION_DB;
const project = 'piloto-futuro-restringido';
const credentials = Object.fromEntries(
  ['local', 'contributor', 'visitor', 'first', 'second', 'retry', 'refresh', 'isolated', 'questions', 'reviewer', 'library', 'library-compat', 'bib',
    'delivery', 'review-owner', 'delivery-reviewer', 'delivery-reader', 'replay', 'recapture', 'pmc-history', 'memory',
    'pair-one', 'pair-two']
    .map(name => [name, randomBytes(32).toString('hex')]),
);
const python = process.env.TRAZACLARA_PYTHON || 'python';
const processes: ChildProcess[] = [];
let directory: string;
let url: string;
let versionProject: string;

const seed = `
import json, sys
from research import Research
from vee001 import load_vee001
r = Research(sys.argv[1])
project = 'piloto-futuro-restringido'
with r.transaction(write=False) as db:
    seeded = db.execute('select 1 from projects where id=?', (project,)).fetchone()
if not seeded:
    load_vee001(r, 'local')
with r.transaction() as db:
    db.execute('insert into members(project,actor,role) values (?,?,?)', (project, 'contributor', 'researcher'))
    aux = r.project(db, 'local', 'Versiones UX', '')
    question = r.object(db, aux['id'], 'local', dict(kind='question', text='Pregunta inicial de prueba'))
    r.object(db, aux['id'], 'local', dict(id=question['id'], version=1, kind='question', text='Pregunta revisada de prueba'))
    r.event(db, aux['id'], 'local', dict(title='Avance de prueba UX', types=['AV02'], kind='concept',
            transformation='Propuesta conceptual de prueba', argument='Fundamento de la prueba aislada', refs=[question]))
    historical = r.project(db, 'pmc-history', 'Cita PMC histórica')
    project_id = historical['id']
    source = r.object(db, project_id, 'pmc-history', dict(kind='source', text='Ficha PMC de prueba'))
    source_ref = r.references(db, project_id, [source])[0]
    text = 'Pasaje PMC histórico de prueba.'
    doc = r.put(db, 'documents', project_id, 'pmc-history', dict(
        origin='pubmed_central', level='full_text', text=text, source=source_ref, locator='PMC1234'))
    r.put(db, 'objects', project_id, 'pmc-history', dict(kind='fragment', text=text, state='original',
        provenance='external_verified', refs=[source_ref], documentary=dict(document=doc['id'], version=1,
        level='full_text', locator='Línea 1', consulted_by='pmc-history')))
    r.object(db, project_id, 'pmc-history', dict(kind='source', text=source['text'], id=source['id'], version=1,
        verification='Verificación posterior de la ficha.'))
    print(json.dumps(aux['id']))
`;

async function endpoint(command: string, args: string[], cwd: string, env: NodeJS.ProcessEnv) {
  const child = spawn(command, args, { cwd, env, stdio: ['ignore', 'pipe', 'pipe'], windowsHide: true });
  processes.push(child);
  return new Promise<string>((resolve, reject) => {
    let output = '';
    const done = (error?: Error, address?: string) => {
      clearTimeout(timer);
      if (error) reject(error);
      else resolve(address!);
    };
    const timer = setTimeout(() => done(new Error(`Servidor de prueba no disponible. ${output}`)), 12_000);
    child.on('error', error => done(error));
    child.on('exit', code => done(new Error(`Servidor de prueba terminó (${code}). ${output}`)));
    child.stderr.on('data', chunk => { output += chunk.toString(); });
    child.stdout.on('data', chunk => {
      output += chunk.toString();
      const match = output.match(/http:\/\/127\.0\.0\.1:\d+/);
      if (match) done(undefined, match[0]);
    });
  });
}

test.beforeAll(async () => {
  directory = await mkdtemp(join(tmpdir(), 'trazaclara-ux001-'));
  const db = join(directory, 'test.sqlite3');
  if (observed) await copyFile(resolve(observed), db);
  const prepared = spawnSync(python, ['-B', '-c', seed, db], { cwd: root, encoding: 'utf8', windowsHide: true });
  if (prepared.status !== 0) throw new Error(prepared.stderr || String(prepared.error));
  versionProject = JSON.parse(prepared.stdout.trim());
  const backend = await endpoint(python, ['-B', 'server.py', '--port', '0'], root,
    { ...process.env, TRAZACLARA_TOKEN: '', TRAZACLARA_USERS: JSON.stringify(credentials), TRAZACLARA_DB: db,
      TRAZACLARA_DATA_DIR: join(directory, 'biblioteca-local') });
  url = await endpoint(process.execPath, [join(frontend, 'node_modules/vite/bin/vite.js'), '--host', '127.0.0.1', '--port', '0'], frontend,
    { ...process.env, TRAZACLARA_API: backend, NO_COLOR: '1' });
});

test.afterAll(async () => {
  for (const child of [...processes].reverse()) {
    if (child.exitCode === null) {
      const ended = new Promise<void>(resolve => child.once('exit', () => resolve()));
      if (child.kill()) await ended;
    }
  }
  if (directory) await rm(directory, { recursive: true, force: true, maxRetries: 4, retryDelay: 200 });
});

async function login(page: Page, actor = 'local') {
  await page.goto(url);
  await page.getByLabel('Token local').fill(credentials[actor]);
  await page.getByRole('button', { name: 'Entrar al escritorio' }).click();
}

const nav = (page: Page, name: string) => page.getByRole('navigation').getByRole('link', { name, exact: true });
const newProject = (page: Page) => page.getByRole('dialog', { name: 'Nuevo proyecto' });
const newQuestion = (page: Page) => page.getByRole('dialog', { name: 'Nueva pregunta' });
const firstProject = (page: Page) => page.getByRole('main').getByRole('button', { name: 'Crear proyecto', exact: true });
const collection = '**/api/projects';
const headersFor = (actor: string) => ({ Authorization: `Bearer ${credentials[actor]}` });

async function post(page: Page, path: string, data: object, actor: string) {
  const response = await page.request.post(`${url}/api/projects${path}`, { headers: headersFor(actor), data });
  expect(response.ok(), `${path}: ${await response.text()}`).toBe(true);
  return response.json();
}

async function reviewFixture(page: Page, grouped: boolean) {
  const owner = 'review-owner';
  const project = await post(page, '', { title: grouped ? 'Revisión agrupada de prueba' : 'Revisión independiente de prueba' }, owner);
  const base = `/${project.id}`;
  await post(page, base + '/members', { actor: 'delivery-reviewer', role: 'reviewer', reason: 'Revisión de prueba' }, owner);
  const question = await post(page, base + '/objects', { kind: 'question', text: '¿Qué cambia en este caso ficticio?' }, owner);
  if (!grouped) {
    const task = await post(page, base + '/cognitive', { subject: question, objective: 'Delimitar un ejemplo local' }, owner);
    const run = await post(page, base + `/tasks/${task.id}/run`, { propose: false }, owner);
    expect(run.events).toEqual([]);
    return { base, project, run };
  }
  await post(page, base + '/charter', { purpose: 'Ensayo local', questions: [question], epistemology: 'Interpretativa',
    methodology: 'Contraste documental', scope: 'Ejemplo', ethics: 'Datos ficticios', review: 'Humana', reason: 'Fixture',
    policy: { level: 'AU1', catalogs: ['crossref'] } }, owner);
  let cycle = await post(page, base + '/cycles', { trigger: question }, owner);
  const cyclePath = base + `/cycles/${cycle.id}`;
  const source = await post(page, base + '/objects',
    { kind: 'source', text: 'Fuente ficticia para revisión', verification: 'Edición ficticia confirmada' }, owner);
  const document = await post(page, base + '/documents/manual',
    { source, level: 'abstract', text: 'Dos vías plausibles.', locator: 'p. 1', rights: 'Ficticio', text_origin: 'publication' }, owner);
  const passage = await post(page, base + '/documents/passage', {
    document: document.id, version: document.version, excerpt: 'Dos vías plausibles.', locator: 'p. 1', subjects: [question], consulted: true,
  }, owner);
  cycle = await post(page, cyclePath + '/assess', { version: cycle.version, passages: [passage], purpose: 'Delimitar conceptos.' }, owner);
  cycle = await post(page, cyclePath + '/prepare', { version: cycle.version, operation: 'OP01', mode: 'simulation', reason: 'Ensayo de revisión' }, owner);
  const run = await post(page, base + `/tasks/${cycle.task}/run`, { propose: false }, owner);
  expect(run.events).toHaveLength(1);
  return { base, project, run, cyclePath };
}

async function projectSnapshot(page: Page, path: string, actor: string) {
  const response = await page.request.get(`${url}/api/projects${path}`, { headers: headersFor(actor) });
  expect(response.ok()).toBe(true);
  return response.json();
}

test('reintenta proyecto, pregunta y memo si la respuesta se pierde tras guardar', async ({ page }) => {
  const actor = 'replay';
  const lostOnce = async (path: string) => {
    const sent: string[] = [];
    await page.route(path, async route => {
      if (route.request().method() !== 'POST') return route.continue();
      sent.push(route.request().postDataJSON().request_id);
      if (sent.length !== 1) return route.continue();
      expect((await route.fetch()).ok()).toBe(true);
      await route.abort('connectionreset');
    });
    return sent;
  };
  const sameKey = (keys: string[]) => {
    expect(keys).toHaveLength(2);
    expect(keys[0]).toBeTruthy();
    expect(keys[1]).toBe(keys[0]);
  };
  const retry = async (submit: ReturnType<Page['getByRole']>, dialog: ReturnType<Page['getByRole']>) => {
    await submit.click();
    await expect(dialog.getByRole('alert')).toContainText('No se pudo conectar con TrazaClara');
    await submit.click();
    await expect(dialog).toHaveCount(0);
  };
  await login(page, actor);
  const projects = await lostOnce(`${url}/api/projects`);
  await firstProject(page).click();
  const dialog = newProject(page);
  await dialog.getByLabel('Nombre del proyecto').fill('Proyecto con respuesta perdida');
  await retry(dialog.getByRole('button', { name: 'Crear proyecto', exact: true }), dialog);
  sameKey(projects);
  await expect(page.getByLabel('Proyecto activo').getByRole('option')).toHaveCount(1);
  const id = await page.getByLabel('Proyecto activo').inputValue();
  const objects = `${url}/api/projects/${id}/objects`;
  await nav(page, 'Cuaderno').click();
  let requests = await lostOnce(objects);
  await page.getByRole('button', { name: 'Nueva pregunta', exact: true }).click();
  await newQuestion(page).getByLabel('Pregunta de investigación').fill('Pregunta con respuesta perdida');
  await retry(newQuestion(page).getByRole('button', { name: 'Guardar pregunta' }), newQuestion(page));
  sameKey(requests);
  await page.unroute(objects);
  requests = await lostOnce(objects);
  await page.getByRole('button', { name: 'Nuevo memo', exact: true }).click();
  const memo = page.getByRole('dialog', { name: 'Nuevo memo' });
  await memo.getByLabel('Contenido del memo').fill('Memo con respuesta perdida');
  await retry(memo.getByRole('button', { name: 'Guardar memo' }), memo);
  sameKey(requests);
  const result = await projectSnapshot(page, `/${id}`, actor);
  expect(result.objects.map((item: { kind: string }) => item.kind)).toEqual(['question', 'memo']);
  expect(result.activity.map((item: { kind: string }) => item.kind))
    .toEqual(['project.created', 'object.recorded', 'object.recorded']);
});

for (const grouped of [false, true]) {
  test(`reformula y reenvía una propuesta ${grouped ? 'agrupada' : 'independiente'} con su motivo`, async ({ page }) => {
    const owner = 'review-owner';
    const reviewer = 'delivery-reviewer';
    const fixture = grouped ? await reviewFixture(page, true) : undefined;
    const project = fixture?.project ?? await post(page, '', { title: 'Reformulación independiente' }, owner);
    const base = `/${project.id}`;
    if (!grouped) await post(page, base + '/members', { actor: reviewer, role: 'reviewer', reason: 'Ensayo' }, owner);
    const event = fixture?.run.events[0] ?? (await post(page, base + '/events', {
      title: 'Propuesta que puede reformularse', types: ['AV02'], kind: 'concept', transformation: 'Distinción inicial',
      argument: 'Argumento inicial', refs: [],
    }, owner)).id;
    const decide = base + `/events/${typeof event === 'string' ? event : event.id}/review`;
    await login(page, reviewer);
    await page.getByLabel('Proyecto activo').selectOption(project.id);
    await nav(page, 'Revisión epistemológica').click();
    const proposal = page.locator('section.panel').filter({ has: page.getByRole('heading', { name: 'Decisión sobre KnowledgeEvent' }) });
    if (grouped) {
      const evaluation = page.locator('section.panel').filter({ has: page.getByRole('heading', { name: 'Evaluación de la operación' }) });
      await evaluation.getByLabel('Decisión', { exact: true }).selectOption('accept_result');
      await evaluation.getByLabel('Adecuación', { exact: true }).selectOption('limited');
      await evaluation.getByLabel('Justificación').fill('Evaluación previa de la operación.');
      await evaluation.getByRole('button', { name: 'Registrar evaluación de la operación' }).click();
      await expect(evaluation.getByText('Evaluación previa de la operación.')).toBeVisible();
    }
    await proposal.getByLabel('Decisión', { exact: true }).selectOption('reformulate');
    await proposal.getByLabel('Justificación').fill('Delimitar el alcance.');
    await proposal.getByRole('button', { name: 'Registrar decisión del KnowledgeEvent' }).click();
    await expect(proposal.getByText('Delimitar el alcance.', { exact: true })).toBeVisible();

    if (grouped) {
      await expect(page.getByText('Las propuestas en reformulación seguirán abiertas en la bandeja de revisión después del cierre.')).toBeVisible();
      await page.getByLabel('Motivo del cierre').fill('Cerrar la evaluación con la propuesta aún en reformulación.');
      await page.getByRole('button', { name: 'Cerrar ciclo', exact: true }).click();
      await expect(page.getByRole('heading', { name: 'Ciclo cerrado', exact: true })).toBeVisible();
    }

    await proposal.getByLabel('Argumento reformulado').fill('Argumento conservado en el borrador.');
    await proposal.getByLabel('Transformación reformulada').fill('Transformación delimitada.');
    await proposal.getByLabel('Motivo del reenvío').fill('Se restringió la atribución.');
    if (!grouped) {
      await post(page, decide, { action: 'resubmit', version: 2, reason: 'Otra sesión',
        argument: 'Argumento concurrente', transformation: 'Transformación concurrente' }, owner);
      await post(page, decide, { action: 'reformulate', version: 3, reason: 'Revisar versión concurrente' }, owner);
      const rejected = page.waitForResponse(response => response.url().endsWith(decide) && response.status() === 409);
      await proposal.getByRole('button', { name: 'Reenviar propuesta' }).click();
      await rejected;
      await expect(proposal.getByText('Revisar versión concurrente', { exact: true })).toBeVisible();
      await expect(proposal.getByLabel('Argumento reformulado')).toHaveValue('Argumento conservado en el borrador.');
      await expect(proposal.getByLabel('Motivo del reenvío')).toHaveValue('Se restringió la atribución.');
      await expect(proposal.getByRole('button', { name: 'Reenviar propuesta' })).toBeDisabled();
      await page.getByRole('button', { name: 'Ya revisé la versión actual' }).click();
    }
    const changed = page.waitForResponse(response => response.url().endsWith(decide) && response.ok());
    await proposal.getByRole('button', { name: 'Reenviar propuesta' }).click();
    const version = grouped ? 3 : 5;
    expect(await (await changed).json()).toMatchObject({ version, state: 'proposed' });
    await login(page, reviewer);
    await page.getByLabel('Proyecto activo').selectOption(project.id);
    await nav(page, 'Revisión epistemológica').click();
    await expect(proposal.getByRole('heading', { name: new RegExp(`v${version}$`) })).toBeVisible();
    await expect(proposal.getByText('Se restringió la atribución.', { exact: true })).toBeVisible();
    if (grouped) {
      const snapshot = await projectSnapshot(page, base, reviewer);
      expect(snapshot.review_queue).toEqual([expect.objectContaining({ kind: 'event', state: 'proposed' })]);
      await page.getByRole('button', { name: /^Ciclo cerrado/ }).click();
      await expect(page.getByText('Evaluación previa de la operación.', { exact: true })).toBeVisible();
    }
  });
}

test('entrega 2 · una propuesta agrupada se puede revisar desde su ciclo', async ({ page }) => {
  const fixture = await reviewFixture(page, true);
  await page.setViewportSize({ width: 390, height: 844 });
  await login(page, 'delivery-reviewer');
  await page.getByLabel('Proyecto activo').selectOption(fixture.project.id);
  await nav(page, 'Revisión epistemológica').click();
  const evaluation = page.locator('section.panel').filter({ has: page.getByRole('heading', { name: 'Evaluación de la operación' }) });
  const proposal = page.locator('section.panel').filter({ has: page.getByRole('heading', { name: 'Decisión sobre KnowledgeEvent' }) });
  await expect(proposal).toBeVisible();
  await expect(proposal.getByText('Simulación', { exact: true })).toBeVisible();
  await expect(evaluation.getByText('Limitaciones generales', { exact: true })).toBeVisible();
  await expect(evaluation.getByText('Limitaciones del resultado', { exact: true })).toBeVisible();
  await expect(evaluation.getByText('Limitaciones de esta sugerencia', { exact: true })).toBeVisible();
  await expect(page.getByText('Resuelve las propuestas pendientes antes de cerrar el ciclo.')).toBeVisible();
  await expect(page.getByRole('button', { name: 'Cerrar ciclo', exact: true })).toHaveCount(0);
  const jump = page.getByRole('button', { name: /Revisar Problematización simulada/ });
  await jump.focus();
  await page.keyboard.press('Enter');
  await expect(proposal.getByRole('heading', { name: /Problematización simulada/ })).toBeFocused();
  const before = await projectSnapshot(page, fixture.base, 'delivery-reviewer');

  await evaluation.getByLabel('Decisión', { exact: true }).selectOption('accept_result');
  await evaluation.getByLabel('Adecuación', { exact: true }).selectOption('limited');
  await evaluation.getByLabel('Justificación').fill('La salida permite continuar el ejemplo local.');
  await evaluation.getByLabel('Elegir acción 1').check();
  await evaluation.getByLabel('Texto de la acción 1').fill('Contrastar el alcance de la distinción.');
  await evaluation.getByRole('button', { name: 'Añadir acción' }).click();
  await evaluation.getByLabel('Texto de la acción 2').fill('Revisar el localizador.');
  await evaluation.getByRole('button', { name: 'Añadir acción' }).click();
  await evaluation.getByLabel('Texto de la acción 3').fill('Acción descartada.');
  await evaluation.getByRole('button', { name: 'Quitar acción 3' }).click();
  await evaluation.getByRole('button', { name: 'Añadir acción' }).click();
  await evaluation.getByLabel('Texto de la acción 3').fill('Acción sin elegir.');
  await evaluation.getByLabel('Elegir acción 3').uncheck();
  const evaluated = page.waitForResponse(response => response.url().endsWith('/evaluate') && response.ok());
  await evaluation.getByRole('button', { name: 'Registrar evaluación de la operación' }).click();
  expect((await evaluated).request().postDataJSON().follow_up).toEqual([
    'Contrastar el alcance de la distinción.', 'Revisar el localizador.',
  ]);
  await expect(evaluation.getByRole('heading', { name: 'Resultado evaluado' })).toBeVisible();
  const after = await projectSnapshot(page, fixture.base, 'delivery-reviewer');
  for (const key of ['objects', 'events', 'tasks', 'runs']) expect(after[key]).toEqual(before[key]);

  await login(page, 'delivery-reviewer');
  await page.getByLabel('Proyecto activo').selectOption(fixture.project.id);
  await nav(page, 'Revisión epistemológica').click();
  await expect(evaluation.getByText('Contrastar el alcance de la distinción.', { exact: true })).toBeVisible();
  await expect(evaluation.getByText('Revisar el localizador.', { exact: true })).toBeVisible();
  await expect(evaluation.getByText('delivery-reviewer', { exact: true })).toBeVisible();
  await proposal.getByLabel('Decisión', { exact: true }).selectOption('accept');
  await expect(proposal.getByRole('button', { name: 'Registrar decisión del KnowledgeEvent' })).toBeDisabled();
  await proposal.getByLabel('Decisión', { exact: true }).selectOption('reject');
  await proposal.getByLabel('Justificación').fill('Se conserva la salida simulada como ejercicio.');
  await proposal.getByRole('button', { name: 'Registrar decisión del KnowledgeEvent' }).click();
  await expect(page.getByText('Rechazado', { exact: true })).toBeVisible();

  let closeAttempts = 0;
  await page.route(`${url}/api/projects${fixture.cyclePath}/decide`, async route => {
    closeAttempts++;
    if (closeAttempts !== 1) return route.continue();
    const body = route.request().postDataJSON();
    const response = await route.fetch({ postData: { ...body, version: body.version - 1 } });
    expect(response.status()).toBe(409);
    await route.fulfill({ response });
  });
  await page.getByLabel('Motivo del cierre').fill('Se completó la revisión del caso ficticio.');
  const close = page.getByRole('button', { name: 'Cerrar ciclo', exact: true });
  await close.click();
  await expect(page.getByRole('alert')).toContainText('Revisa los datos actualizados');
  await expect(close).toBeDisabled();
  await expect(page.getByLabel('Motivo del cierre')).toHaveValue('Se completó la revisión del caso ficticio.');
  await page.getByRole('button', { name: 'Ya revisé la versión actual' }).click();
  expect(closeAttempts).toBe(1);
  await close.click();
  await expect(page.getByRole('heading', { name: 'Ciclo cerrado' })).toBeVisible();
  await expect(page.getByText('Sin revisiones en bandeja')).toBeVisible();
  expect(closeAttempts).toBe(2);
  const ids = await page.locator('form[id]').evaluateAll(forms => forms.map(form => form.id));
  expect(new Set(ids).size).toBe(ids.length);
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(390);
});

test('entrega 2 · una ejecución sin evento se evalúa y permanece consultable al salir de la bandeja', async ({ page }) => {
  const fixture = await reviewFixture(page, false);
  await login(page, 'delivery-reviewer');
  await page.getByLabel('Proyecto activo').selectOption(fixture.project.id);
  await nav(page, 'Revisión epistemológica').click();
  await expect(page.getByText(/Sugerencia de la salida/)).toBeVisible();
  await expect(page.getByRole('button', { name: 'Registrar decisión del KnowledgeEvent' })).toHaveCount(0);
  const before = await projectSnapshot(page, fixture.base, 'delivery-reviewer');
  await page.getByLabel('Decisión', { exact: true }).selectOption('request_follow_up');
  await page.getByLabel('Adecuación', { exact: true }).selectOption('adequate');
  await page.getByLabel('Justificación').fill('Evaluación independiente.');
  await page.getByRole('button', { name: 'Añadir acción' }).click();
  await page.getByLabel('Texto de la acción 2').fill('Nota para una eventual revisión.');
  await page.getByRole('button', { name: 'Registrar evaluación de la operación' }).click();
  await expect(page.getByText('Sin revisiones en bandeja')).toBeVisible();
  await page.reload();
  await page.getByLabel('Token local').fill(credentials['delivery-reviewer']);
  await page.getByRole('button', { name: 'Entrar al escritorio' }).click();
  await page.getByLabel('Proyecto activo').selectOption(fixture.project.id);
  await expect(page.getByRole('button', { name: /Ejecución independiente evaluada/ })).toBeVisible();
  await expect(page.getByText('Nota para una eventual revisión.', { exact: true })).toBeVisible();
  await expect(page.getByText('delivery-reviewer', { exact: true })).toBeVisible();
  await expect(page.getByRole('button', { name: 'Registrar decisión del KnowledgeEvent' })).toHaveCount(0);
  const after = await projectSnapshot(page, fixture.base, 'delivery-reviewer');
  expect(after.events).toEqual([]);
  expect(after.objects).toEqual(before.objects);
  expect(after.tasks).toEqual(before.tasks);
  expect(after.runs.slice(0, -1)).toEqual(before.runs);
  expect(after.runs.at(-1).assessment.follow_up).toEqual(['Nota para una eventual revisión.']);
});

test('entrega 1 · desde una sesión vacía se escribe y se recupera el origen exacto de la interpretación', async ({ page }) => {
  const actor = 'delivery';
  const first = 'Trabajo de campo ficticio';
  const original = '¿Cómo cambia un compromiso inicial?';
  const excerpt = 'El compromiso se mantuvo dos meses.';
  const captureText = 'Resumen preparado para la prueba. ' + excerpt;
  const reading = 'Mi interpretación distingue duración y expectativa.';
  await page.setViewportSize({ width: 390, height: 844 });
  await login(page, actor);
  await expect(page.getByText('No hay proyectos accesibles')).toBeVisible();
  await firstProject(page).focus();
  await page.keyboard.press('Enter');
  const projectForm = newProject(page);
  await projectForm.getByLabel('Nombre del proyecto').fill(first);
  await projectForm.getByRole('button', { name: 'Crear proyecto', exact: true }).click();
  await expect(page.getByRole('heading', { name: first })).toBeVisible();
  const id = await page.getByLabel('Proyecto activo').inputValue();
  const base = `/${id}`;

  await nav(page, 'Cuaderno').click();
  await page.getByRole('button', { name: 'Nueva pregunta', exact: true }).click();
  await newQuestion(page).getByLabel('Pregunta de investigación').fill(original);
  await newQuestion(page).getByRole('button', { name: 'Guardar pregunta' }).click();
  await expect(page.getByText('Pregunta registrada.')).toBeVisible();
  const question = (await projectSnapshot(page, base, actor)).objects[0];
  await page.getByRole('button', { name: 'Nuevo memo', exact: true }).click();
  const memo = page.getByRole('dialog', { name: 'Nuevo memo' });
  await memo.getByLabel('Contenido del memo').fill('Nota de método para esta pregunta.');
  await memo.getByLabel('Pregunta relacionada').selectOption(`${question.id}@1`);
  await memo.getByRole('button', { name: 'Guardar memo' }).click();
  await expect(page.getByText('Memo registrado.')).toBeVisible();

  await nav(page, 'Biblioteca').click();
  let captures = 0;
  await page.route(`${url}/api/projects${base}/documents/manual`, route => {
    captures++;
    return captures === 1 ? route.fulfill({ status: 503, json: { error: 'Captura interrumpida.' } }) : route.continue();
  });
  await page.getByRole('button', { name: 'Registrar documento', exact: true }).click();
  const capture = page.getByRole('dialog', { name: 'Registrar documento' });
  await capture.getByLabel('Título de la fuente').fill('Publicación de prueba de campo');
  await capture.getByLabel('Tipo de contenido').selectOption('abstract');
  await capture.getByLabel('Autoría del contenido').selectOption('publication');
  await capture.getByLabel('Localizador del documento').fill('Resumen, sección 1');
  await capture.getByLabel('Procedencia y base de acceso').fill('Material ficticio de uso libre');
  await capture.getByLabel('Contenido del documento').fill(captureText);
  const saveDocument = capture.getByRole('button', { name: 'Guardar documento' });
  await saveDocument.dblclick();
  await expect(capture.getByRole('alert')).toHaveText('Captura interrumpida.');
  await expect(capture.getByLabel('Contenido del documento')).toHaveValue(captureText);
  await saveDocument.click();
  await expect(page.getByText('Documento registrado.')).toBeVisible();
  expect(captures).toBe(2);
  await page.getByText(captureText, { exact: true }).evaluate((element, excerpt) => {
    const range = document.createRange();
    const node = element.firstChild!;
    const start = node.textContent!.indexOf(excerpt);
    range.setStart(node, start);
    range.setEnd(node, start + excerpt.length);
    window.getSelection()!.removeAllRanges();
    window.getSelection()!.addRange(range);
  }, excerpt);
  const passageButton = page.getByRole('button', { name: 'Registrar pasaje', exact: true });
  await passageButton.focus();
  await page.keyboard.press('Enter');
  const passage = page.getByRole('dialog', { name: 'Registrar pasaje consultado' });
  await expect(passage.getByLabel('Pasaje literal')).toHaveValue(excerpt);
  await passage.getByLabel('Localizador del pasaje').fill('Resumen, frase 2');
  await passage.getByLabel('Pregunta relacionada').selectOption(`${question.id}@1`);
  await passage.getByRole('checkbox').check();
  await passage.getByRole('button', { name: 'Guardar pasaje' }).click();
  await expect(page.getByText('Pasaje registrado.')).toBeVisible();
  const inspector = page.getByRole('complementary', { name: 'Inspector y contexto' });
  await page.getByRole('button', { name: /^El compromiso se mantuvo/ }).click();
  await inspector.getByRole('button', { name: 'Registrar interpretación' }).click();
  const interpretation = page.getByRole('dialog', { name: 'Registrar interpretación' });
  await interpretation.getByLabel('Interpretación', { exact: true }).fill(reading);
  await interpretation.getByRole('button', { name: 'Guardar interpretación' }).click();
  await expect(inspector.getByText('Interpretación registrada en el Cuaderno.')).toBeVisible();
  await inspector.getByRole('button', { name: 'Cerrar inspector' }).click();

  await nav(page, 'Cuaderno').click();
  await page.getByRole('button', { name: /^¿Cómo cambia un compromiso inicial/ }).click();
  await inspector.getByRole('button', { name: 'Revisar pregunta' }).click();
  const edit = page.getByRole('dialog', { name: 'Revisar pregunta' });
  await edit.getByLabel('Pregunta de investigación').fill('¿Cómo cambia su duración tras la interrupción?');
  await post(page, base + '/objects', { kind: 'question', id: question.id, version: 1, text: 'Versión escrita en otra sesión.' }, actor);
  const rejected = page.waitForResponse(response => response.url().endsWith('/objects') && response.status() === 409);
  await edit.getByRole('button', { name: 'Guardar pregunta' }).click();
  await rejected;
  await expect(edit.getByLabel('Pregunta de investigación')).toHaveValue('¿Cómo cambia su duración tras la interrupción?');
  await expect(edit.getByRole('button', { name: 'Guardar pregunta' })).toBeDisabled();
  await edit.getByRole('button', { name: 'Consultar versión vigente' }).click();
  await expect(edit.getByText('Versión escrita en otra sesión.')).toBeVisible();
  await edit.getByRole('button', { name: /Usar v2 como base/ }).click();
  await edit.getByRole('button', { name: 'Guardar pregunta' }).click();
  await expect(page.getByText('Nueva versión de la pregunta registrada.')).toBeVisible();
  await expect(inspector.getByLabel('Versión del objeto')).toHaveValue('3');
  await inspector.getByLabel('Versión del objeto').selectOption('1');
  await expect(inspector.getByText(original, { exact: true })).toBeVisible();

  const other = await post(page, '', { title: 'Segundo proyecto de prueba' }, actor);
  await post(page, base + '/members', { actor: 'delivery-reader', role: 'reviewer', reason: 'Consulta de prueba' }, actor);
  expect((await page.request.get(`${url}/api/projects/${other.id}`, { headers: headersFor('delivery-reader') })).status()).toBe(404);
  await page.getByRole('button', { name: 'Cerrar sesión' }).click();
  await page.getByLabel('Token local').fill(credentials[actor]);
  await page.getByRole('button', { name: 'Entrar al escritorio' }).click();
  await page.getByLabel('Proyecto activo').selectOption(id);
  await nav(page, 'Cuaderno').click();
  await page.getByRole('button', { name: /^Mi interpretación distingue/ }).click();
  await expect(inspector.getByText('Interpretación del investigador · v1', { exact: true })).toBeVisible();
  await inspector.getByRole('button', { name: /^El compromiso se mantuvo/ }).click();
  await expect(inspector.getByText(excerpt, { exact: true })).toBeVisible();
  await expect(inspector.getByText('Resumen, frase 2')).toBeVisible();
  await expect(inspector.getByText('Material ficticio de uso libre')).toBeVisible();
  await inspector.getByText('Texto capturado · v1', { exact: true }).click();
  await expect(inspector.getByText(captureText, { exact: true })).toBeVisible();
  await inspector.getByRole('button', { name: /^¿Cómo cambia un compromiso inicial/ }).click();
  await expect(inspector.getByLabel('Versión del objeto')).toHaveValue('1');
  await expect(inspector.getByText(original, { exact: true })).toBeVisible();
  await nav(page, 'Orquestador').click();
  await expect(page.getByText('En cola', { exact: true })).toBeVisible();
  await expect(page.getByText('Sin ejecuciones registradas', { exact: true })).toBeVisible();
  const projectUrl = `${url}/api/projects${base}`;
  let release!: () => void;
  const pending = new Promise<void>(resolve => { release = resolve; });
  await page.route(projectUrl, async route => {
    await pending;
    await route.continue();
  }, { times: 1 });
  const refreshing = page.waitForRequest(projectUrl);
  await page.getByRole('button', { name: 'Actualizar datos' }).click();
  try {
    await refreshing;
    await page.getByLabel('Proyecto activo').selectOption(other.id);
    await nav(page, 'Cuaderno').click();
    await expect(page.getByRole('main').getByText(other.title, { exact: true })).toBeVisible();
  } finally {
    release();
  }
  await expect(page.getByText(reading)).toHaveCount(0);
  await expect(inspector.getByText(original, { exact: true })).toHaveCount(0);
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(390);
  const snapshot = await projectSnapshot(page, base, actor);
  expect(snapshot.objects.filter((item: { kind: string }) => item.kind === 'source')).toHaveLength(1);
  expect(snapshot.documents).toHaveLength(1);
  expect(snapshot.runs).toEqual([]);
  expect(snapshot.events).toEqual([]);
});

test('A y C · la primera creación abre el Escritorio y asigna propietario', async ({ page }) => {
  const requests: string[] = [];
  page.on('request', request => {
    const path = new URL(request.url()).pathname;
    if (path.startsWith('/api/projects')) requests.push(`${request.method()} ${path}`);
  });
  await login(page, 'first');
  await expect(page.getByText('No hay proyectos accesibles')).toBeVisible();
  expect(requests).toEqual(['GET /api/projects']);
  await firstProject(page).click();
  const form = newProject(page);
  await expect(form.getByLabel('Nombre del proyecto')).toBeFocused();
  await form.getByLabel('Nombre del proyecto').fill('  Investigación territorial  ');
  await form.getByLabel('Descripción (opcional)').fill('  Agenda de trabajo  ');
  const saved = page.waitForResponse(response =>
    response.url().endsWith('/api/projects') && response.request().method() === 'POST');
  await form.getByRole('button', { name: 'Crear proyecto', exact: true }).click();
  const response = await saved;
  expect(response.ok()).toBe(true);
  expect(response.request().postDataJSON()).toEqual({
    title: 'Investigación territorial', subtitle: 'Agenda de trabajo', request_id: expect.any(String),
  });
  const { id } = await response.json();
  await expect(form).toHaveCount(0);
  await expect(page.getByLabel('Proyecto activo')).toHaveValue(id);
  await expect(nav(page, 'Escritorio')).toHaveAttribute('aria-current', 'page');
  await expect(page.getByRole('heading', { name: 'Investigación territorial', exact: true })).toBeVisible();
  await expect(page.getByText('Agenda de trabajo', { exact: true })).toBeVisible();
  await expect(page.getByText('Propietario', { exact: true })).toBeVisible();
  await expect(page.getByRole('heading', { name: 'Aún no hay una pregunta registrada' })).toBeVisible();
  expect(requests.slice(0, 4)).toEqual(['GET /api/projects', 'POST /api/projects', 'GET /api/projects', `GET /api/projects/${id}`]);
  const detail = await page.request.get(`${url}/api/projects/${id}`, { headers: headersFor('first') });
  expect((await detail.json()).role).toBe('owner');
});

test('B · el selector conserva los proyectos existentes y vuelve al Escritorio', async ({ page }) => {
  const original = await page.request.post(`${url}/api/projects`, {
    headers: headersFor('second'), data: { title: 'Proyecto existente' },
  });
  expect(original.ok()).toBe(true);
  const { id } = await original.json();
  await login(page, 'second');
  await nav(page, 'Cuaderno').click();
  await expect(page.getByRole('heading', { name: 'Cuaderno', exact: true })).toBeVisible();
  await page.getByRole('button', { name: 'Crear proyecto', exact: true }).click();
  const form = newProject(page);
  await form.getByLabel('Nombre del proyecto').fill('Segundo proyecto');
  await form.getByRole('button', { name: 'Crear proyecto', exact: true }).click();
  await expect(page.getByRole('heading', { name: 'Segundo proyecto', exact: true })).toBeVisible();
  await expect(page).toHaveURL(/#escritorio$/);
  const picker = page.getByLabel('Proyecto activo');
  await expect(picker.getByRole('option')).toHaveText(['Proyecto existente', 'Segundo proyecto']);
  await picker.selectOption(id);
  await expect(page.getByRole('heading', { name: 'Proyecto existente', exact: true })).toBeVisible();
  await picker.selectOption({ label: 'Segundo proyecto' });
  await expect(page.getByRole('heading', { name: 'Segundo proyecto', exact: true })).toBeVisible();
});

test('D · el nombre vacío o con espacios se valida y el diálogo se puede cancelar', async ({ page }) => {
  const sent: string[] = [];
  page.on('request', request => {
    if (request.method() === 'POST') sent.push(request.url());
  });
  await login(page, 'visitor');
  const opener = firstProject(page);
  await opener.click();
  const form = newProject(page);
  const name = form.getByLabel('Nombre del proyecto');
  const submit = form.getByRole('button', { name: 'Crear proyecto', exact: true });
  await submit.click();
  expect(await name.evaluate(input => (input as HTMLInputElement).validity.valueMissing)).toBe(true);
  await name.fill('   ');
  await submit.click();
  await expect(form.getByRole('alert')).toHaveText('Escribe un nombre para el proyecto.');
  expect(sent).toEqual([]);
  await page.keyboard.press('Escape');
  await expect(form).toHaveCount(0);
  await expect(opener).toBeFocused();
});

test('E · una interrupción al crear conserva el formulario y permite reintentar', async ({ page }) => {
  await login(page, 'retry');
  await expect(page.getByText('No hay proyectos accesibles')).toBeVisible();
  let attempts = 0;
  let release!: () => void;
  const pending = new Promise<void>(resolve => { release = resolve; });
  await page.route(collection, async route => {
    if (route.request().method() !== 'POST') return route.continue();
    attempts += 1;
    if (attempts === 1) {
      await pending;
      return route.fulfill({ status: 503, json: { error: 'Servidor interrumpido temporalmente.' } });
    }
    if (attempts === 2) return route.abort('connectionrefused');
    return route.continue();
  });
  await firstProject(page).click();
  const form = newProject(page);
  const name = form.getByLabel('Nombre del proyecto');
  const description = form.getByLabel('Descripción (opcional)');
  await name.fill('Proyecto tras una interrupción');
  await description.fill('Descripción conservada');
  const submit = form.getByRole('button', { name: 'Crear proyecto', exact: true });
  await submit.click();
  try {
    await expect(form.getByRole('button', { name: 'Creando proyecto…' })).toBeDisabled();
    await form.locator('form').dispatchEvent('submit');
  } finally {
    release();
  }
  await expect(form.getByRole('alert')).toHaveText('Servidor interrumpido temporalmente.');
  expect(attempts).toBe(1);
  await submit.click();
  await expect(form.getByRole('alert')).toContainText('No se pudo conectar con TrazaClara');
  await expect(name).toHaveValue('Proyecto tras una interrupción');
  await expect(description).toHaveValue('Descripción conservada');
  await submit.click();
  await expect(form).toHaveCount(0);
  await expect(page.getByRole('heading', { name: 'Proyecto tras una interrupción', exact: true })).toBeVisible();
  expect(attempts).toBe(3);
  await expect(page.getByLabel('Proyecto activo').getByRole('option')).toHaveCount(1);
});

test('E · si se guardó el proyecto, reintentar el listado no repite el POST', async ({ page }) => {
  await login(page, 'refresh');
  await expect(page.getByText('No hay proyectos accesibles')).toBeVisible();
  const methods: string[] = [];
  await page.route(collection, route => {
    methods.push(route.request().method());
    return methods.length === 2
      ? route.fulfill({ status: 503, json: { error: 'Listado temporalmente indisponible.' } })
      : route.continue();
  });
  await firstProject(page).click();
  const form = newProject(page);
  await form.getByLabel('Nombre del proyecto').fill('Proyecto ya guardado');
  await form.getByRole('button', { name: 'Crear proyecto', exact: true }).click();
  await expect(form.getByRole('alert')).toHaveText('Listado temporalmente indisponible.');
  await expect(form.getByText('El proyecto se guardó.', { exact: false })).toBeVisible();
  await form.getByRole('button', { name: 'Reintentar consulta' }).click();
  await expect(page.getByRole('heading', { name: 'Proyecto ya guardado', exact: true })).toBeVisible();
  expect(methods).toEqual(['POST', 'GET', 'GET']);
  await expect(page.getByLabel('Proyecto activo').getByRole('option')).toHaveCount(1);
});

test('F · crear un proyecto respeta el acceso y los datos de otras identidades', async ({ page }) => {
  const list = `${url}/api/projects`;
  const other = `${list}/${versionProject}`;
  const snapshot = async (path: string) => (await page.request.get(path, { headers: headersFor('local') })).json();
  const before = await snapshot(other);
  const others = await snapshot(list);
  await login(page, 'isolated');
  await firstProject(page).click();
  const form = newProject(page);
  await form.getByLabel('Nombre del proyecto').fill('Proyecto aislado');
  await form.getByRole('button', { name: 'Crear proyecto', exact: true }).click();
  await expect(page.getByRole('heading', { name: 'Proyecto aislado', exact: true })).toBeVisible();
  await expect(page.getByLabel('Proyecto activo').getByRole('option')).toHaveText(['Proyecto aislado']);
  const own = await page.getByLabel('Proyecto activo').inputValue();
  const forbidden = await page.request.get(other, { headers: headersFor('isolated') });
  expect(forbidden.status()).toBe(404);
  const hidden = await page.request.get(`${list}/${own}`, { headers: headersFor('local') });
  expect(hidden.status()).toBe(404);
  expect(await snapshot(list)).toEqual(others);
  expect(await snapshot(other)).toEqual(before);
});

test('registra la primera pregunta desde el Escritorio y otra desde el Cuaderno', async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await login(page, 'questions');
  await firstProject(page).click();
  await newProject(page).getByLabel('Nombre del proyecto').fill('Horizonte vital');
  await newProject(page).getByRole('button', { name: 'Crear proyecto', exact: true }).click();
  await expect(page.getByRole('heading', { name: 'Aún no hay una pregunta registrada' })).toBeVisible();
  const projectId = await page.getByLabel('Proyecto activo').inputValue();
  const detailUrl = `${url}/api/projects/${projectId}`;
  const objectsUrl = detailUrl + '/objects';
  const requests: unknown[] = [];
  page.on('request', request => {
    if (request.url() === objectsUrl && request.method() === 'POST') requests.push(request.postDataJSON());
  });

  const add = page.getByRole('button', { name: 'Nueva pregunta', exact: true });
  const dialog = newQuestion(page);
  const field = dialog.getByLabel('Pregunta de investigación');
  const save = dialog.getByRole('button', { name: 'Guardar pregunta' });
  await add.click();
  await expect(dialog).toHaveAccessibleDescription('Horizonte vital');
  await expect(field).toBeFocused();
  await field.fill('   ');
  await save.click();
  await expect(dialog.getByRole('alert')).toHaveText('Escribe una pregunta de investigación.');
  expect(requests).toEqual([]);
  await page.keyboard.press('Escape');
  await expect(dialog).toHaveCount(0);
  await expect(add).toBeFocused();

  const first = '¿Cómo cambia el horizonte vital cuando se debilitan las capacidades sociales del Estado?';
  await add.click();
  await field.fill(`  ${first}  `);
  await save.click();
  await expect(dialog).toHaveCount(0);
  await expect(page.getByText('Pregunta registrada.', { exact: true })).toBeVisible();
  await expect(page.getByRole('heading', { name: first, exact: true })).toBeVisible();
  expect(requests).toEqual([{ kind: 'question', text: first, request_id: expect.any(String) }]);
  await page.getByRole('button', { name: 'Examinar pregunta' }).click();
  const inspector = page.getByRole('complementary', { name: 'Inspector y contexto' });
  await expect(inspector.getByText('Pregunta · v1', { exact: true })).toBeVisible();
  await expect(inspector.getByText('Registro interno', { exact: true })).toBeVisible();
  await inspector.getByRole('button', { name: 'Cerrar inspector' }).click();

  await nav(page, 'Cuaderno').click();
  await page.getByLabel('Filtrar objetos').fill('sin coincidencias');
  await expect(page.getByText('Sin coincidencias')).toBeVisible();
  const second = '¿Qué estrategias despliegan las familias ante esa transferencia de riesgos?';
  await page.route(objectsUrl, route => route.fulfill({ status: 503, json: { error: 'Registro temporalmente indisponible.' } }), { times: 1 });
  await add.click();
  await field.fill(second);
  await save.click();
  await expect(dialog.getByRole('alert')).toHaveText('Registro temporalmente indisponible.');
  await expect(field).toHaveValue(second);
  await save.click();
  await expect(dialog).toHaveCount(0);
  await expect(page.getByLabel('Filtrar objetos')).toHaveValue('sin coincidencias');
  await page.getByLabel('Filtrar objetos').fill('');
  await expect(page.getByText(first, { exact: true })).toBeVisible();
  await expect(page.getByText(second, { exact: true })).toBeVisible();
  await nav(page, 'Escritorio').click();
  await expect(page.getByRole('heading', { name: first, exact: true })).toBeVisible();
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(390);

  const detail = await page.request.get(detailUrl, { headers: headersFor('questions') });
  const data = await detail.json();
  expect(data.objects.map((row: { text: string }) => row.text)).toEqual([first, second]);
  expect(data.objects).toEqual([first, second].map(text => expect.objectContaining({
    text, kind: 'question', version: 1, state: 'exploratory', provenance: 'internal', actor: 'questions',
  })));
  expect(data.charters).toEqual([]);
  expect(data.events).toEqual([]);
  expect(data.tasks).toEqual([]);
  expect(data.runs).toEqual([]);
});

test('un investigador puede registrar preguntas y un revisor puede consultarlas', async ({ page }) => {
  const created = await page.request.post(`${url}/api/projects`, {
    headers: headersFor('local'), data: { title: 'Proyecto compartido de preguntas' },
  });
  expect(created.ok()).toBe(true);
  const { id } = await created.json();
  const detailUrl = `${url}/api/projects/${id}`;
  for (const [actor, role] of [['contributor', 'researcher'], ['reviewer', 'reviewer']]) {
    const membership = await page.request.post(detailUrl + '/members', {
      headers: headersFor('local'), data: { actor, role, reason: 'Membresía de prueba.' },
    });
    expect(membership.ok()).toBe(true);
  }

  const add = page.getByRole('button', { name: 'Nueva pregunta', exact: true });
  await login(page, 'contributor');
  await page.getByLabel('Proyecto activo').selectOption(id);
  await add.click();
  const text = '¿Cuál es la evidencia disponible?';
  await newQuestion(page).getByLabel('Pregunta de investigación').fill(text);
  await newQuestion(page).getByRole('button', { name: 'Guardar pregunta' }).click();
  await expect(page.getByRole('heading', { name: text, exact: true })).toBeVisible();
  await login(page, 'reviewer');
  await expect(page.getByRole('heading', { name: text, exact: true })).toBeVisible();
  await expect(add).toHaveCount(0);
  await nav(page, 'Cuaderno').click();
  await expect(page.getByText(text, { exact: true })).toBeVisible();
  await expect(add).toHaveCount(0);
  const forbidden = await page.request.post(detailUrl + '/objects', {
    headers: headersFor('reviewer'), data: { kind: 'question', text: 'Pregunta sin permiso de escritura' },
  });
  expect(forbidden.status()).toBe(403);
});

test('Biblioteca registra un documento desde cero y un pasaje de la versión consultada', async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  const headers = headersFor('library');
  const created = await page.request.post(`${url}/api/projects`, { headers, data: { title: 'Biblioteca de prueba' } });
  expect(created.ok()).toBe(true);
  const { id } = await created.json();
  const base = `${url}/api/projects/${id}`;
  const question = await (await page.request.post(base + '/objects', {
    headers, data: { kind: 'question', text: '¿Qué cambios se documentaron?' },
  })).json();
  await login(page, 'library');
  await nav(page, 'Biblioteca').click();
  await expect(page.getByText('Sin documentos registrados')).toBeVisible();
  const register = page.getByRole('button', { name: 'Registrar documento', exact: true });
  await register.click();
  const form = page.getByRole('dialog', { name: 'Registrar documento', exact: true });
  await expect(form.getByLabel('Título de la fuente')).toBeFocused();
  await page.keyboard.press('Escape');
  await expect(register).toBeFocused();
  await register.click();

  const title = 'Informe de trabajo local';
  const excerpt = 'Las familias ampliaron las redes de apoyo.';
  const content = 'El informe presenta un registro de entrevistas. ' + excerpt;
  await form.getByLabel('Título de la fuente').fill(title);
  await form.getByLabel('Tipo de contenido').selectOption('full_text');
  await form.getByLabel('Autoría del contenido').selectOption('publication');
  await form.getByLabel('Localizador del documento').fill('Informe de prueba, capítulo 2');
  await form.getByLabel('Procedencia y base de acceso').fill('Material propio para la prueba');
  await form.getByLabel('Contenido del documento').fill(content);
  await page.route(base + '/documents/manual', route => route.fulfill({
    status: 503, json: { error: 'Biblioteca temporalmente indisponible.' },
  }), { times: 1 });
  const save = form.getByRole('button', { name: 'Guardar documento' });
  await save.click();
  await expect(form.getByRole('alert')).toHaveText('Biblioteca temporalmente indisponible.');
  await expect(form.getByLabel('Contenido del documento')).toHaveValue(content);
  await save.click();
  await expect(page.getByText('Documento registrado.', { exact: true })).toBeVisible();
  await expect(page.getByText(content, { exact: true })).toBeVisible();
  const changes = await (await page.request.get(base, { headers })).json();
  const [captured] = changes.documents;
  expect(changes.documents).toHaveLength(1);
  expect(captured).toMatchObject({ level: 'full_text', version: 1, origin: 'human_import', rights: 'Material propio para la prueba' });
  expect(captured.text).toBeUndefined();
  expect(changes.objects.filter((item: { kind: string }) => item.kind === 'source')).toEqual([
    expect.objectContaining({ id: captured.source.id, version: 1, text: title, provenance: 'external_pending' }),
  ]);

  await page.getByLabel('Filtrar objetos').fill('texto fuera del filtro');
  await expect(page.getByText('Sin coincidencias')).toBeVisible();
  await page.getByRole('button', { name: 'Registrar pasaje', exact: true }).click();
  const passage = page.getByRole('dialog', { name: 'Registrar pasaje consultado' });
  await passage.getByLabel('Localizador del pasaje').fill('Cap. 2, párr. 1');
  await passage.getByLabel('Pasaje literal').fill('Texto ausente en esta versión.');
  await passage.getByLabel('Pregunta relacionada (opcional)').selectOption(`${question.id}@1`);
  await passage.getByRole('checkbox', { name: /Confirmo que consulté/ }).check();
  const savePassage = passage.getByRole('button', { name: 'Guardar pasaje' });
  await savePassage.click();
  await expect(passage.getByRole('alert')).toHaveText('El pasaje no se encuentra en la versión del documento.');
  await passage.getByLabel('Pasaje literal').fill(excerpt);
  await passage.getByLabel('Paráfrasis (opcional)').fill('Se identifican nuevas redes de apoyo familiar.');
  await savePassage.click();
  await expect(page.getByText('Pasaje registrado.', { exact: true })).toBeVisible();
  await expect(page.getByLabel('Filtrar objetos')).toHaveValue('');
  await page.getByRole('button', { name: /^Las familias ampliaron/ }).click();
  const inspector = page.getByRole('complementary', { name: 'Inspector y contexto' });
  await expect(inspector.getByText('Cap. 2, párr. 1', { exact: true })).toBeVisible();
  await expect(inspector.getByText('Se identifican nuevas redes de apoyo familiar.', { exact: true })).toBeVisible();
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(390);
  const result = await (await page.request.get(base, { headers })).json();
  expect(result.objects.find((item: { kind: string }) => item.kind === 'fragment')).toMatchObject({
    refs: [expect.objectContaining({ id: captured.source.id, version: 1 }), expect.objectContaining({ id: question.id, version: 1 })],
    documentary: { document: captured.id, version: 1, consulted_by: 'library' },
  });
  expect(result.runs).toEqual([]);
  expect(result.events).toEqual([]);
  await nav(page, 'Historial').click();
  await expect(page.getByText('Documento capturado', { exact: true })).toBeVisible();
  await expect(page.getByText('Pasaje consultado', { exact: true })).toBeVisible();
});

test('Biblioteca vincula una fuente existente y restringe la escritura al rol contribuyente', async ({ page }) => {
  const owner = headersFor('local');
  const created = await page.request.post(`${url}/api/projects`, { headers: owner, data: { title: 'Biblioteca compartida' } });
  expect(created.ok()).toBe(true);
  const { id } = await created.json();
  const base = `${url}/api/projects/${id}`;
  const source = await (await page.request.post(base + '/objects', {
    headers: owner, data: { kind: 'source', text: 'Fuente bibliográfica existente' },
  })).json();
  for (const [actor, role] of [['contributor', 'researcher'], ['reviewer', 'reviewer']]) {
    const membership = await page.request.post(base + '/members', {
      headers: owner, data: { actor, role, reason: 'Membresía de prueba documental.' },
    });
    expect(membership.ok()).toBe(true);
  }

  await login(page, 'contributor');
  await page.getByLabel('Proyecto activo').selectOption(id);
  await nav(page, 'Biblioteca').click();
  const register = page.getByRole('button', { name: 'Registrar documento', exact: true });
  await register.click();
  const form = page.getByRole('dialog', { name: 'Registrar documento' });
  await form.getByLabel('Fuente de origen').selectOption(`${source.id}@1`);
  await expect(form.getByLabel('Título de la fuente')).toHaveCount(0);
  await form.getByLabel('Tipo de contenido').selectOption('abstract');
  await form.getByLabel('Autoría del contenido').selectOption('publication');
  await form.getByLabel('Localizador del documento').fill('Resumen, p. 1');
  await form.getByLabel('Procedencia y base de acceso').fill('Material propio');
  await form.getByLabel('Contenido del documento').fill('Extracto de prueba para una identidad revisora.');
  await form.getByRole('button', { name: 'Guardar documento' }).click();
  await expect(page.getByText('Documento registrado.', { exact: true })).toBeVisible();
  const snapshot = await (await page.request.get(base, { headers: owner })).json();
  expect(snapshot.documents).toEqual([expect.objectContaining({
    level: 'abstract', actor: 'contributor', source: expect.objectContaining({ id: source.id, version: 1 }),
  })]);
  expect(snapshot.objects).toHaveLength(1);

  await login(page, 'reviewer');
  await page.getByLabel('Proyecto activo').selectOption(id);
  await nav(page, 'Biblioteca').click();
  await expect(register).toHaveCount(0);
  await expect(page.getByRole('button', { name: 'Importar archivo', exact: true })).toHaveCount(0);
  await expect(page.getByRole('button', { name: 'Carpeta de entrada', exact: true })).toHaveCount(0);
  const open = page.getByRole('button', { name: 'Abrir documento: Fuente bibliográfica existente' });
  await open.click();
  await expect(page.getByText('Extracto de prueba para una identidad revisora.', { exact: true })).toBeVisible();
  await expect(page.getByRole('button', { name: 'Registrar pasaje', exact: true })).toHaveCount(0);
  const forbidden = await page.request.post(base + '/documents/manual', {
    headers: headersFor('reviewer'), data: { source_title: 'Fuente sin permiso de escritura' },
  });
  expect(forbidden.status()).toBe(403);
});

test('distingue las recapturas manuales y conserva la autoría del resumen', async ({ page }) => {
  const actor = 'recapture';
  const { id } = await post(page, '', { title: 'Recapturas ficticias' }, actor);
  const base = `/${id}`;
  const source = await post(page, base + '/objects', { kind: 'source', text: 'Formulario ficticio' }, actor);
  await login(page, actor);
  await nav(page, 'Biblioteca').click();
  await page.getByRole('button', { name: /Formulario ficticio.*Fuente/ }).click();
  const inspector = page.getByRole('complementary', { name: 'Inspector y contexto' });
  await inspector.getByRole('button', { name: 'Verificar fuente' }).click();
  const verification = page.getByRole('dialog', { name: 'Verificar fuente' });
  await verification.getByLabel('Cómo verificaste la fuente').fill('Edición y contenido sintéticos cotejados.');
  await verification.getByRole('button', { name: 'Registrar verificación' }).click();
  await expect(inspector.getByText('Fuente externa verificada')).toBeVisible();
  await inspector.getByRole('button', { name: 'Cerrar inspector' }).click();
  const capture = async (locator: string, rights: string, status: string) => {
    await page.getByRole('button', { name: 'Registrar documento', exact: true }).click();
    const form = page.getByRole('dialog', { name: 'Registrar documento' });
    await form.getByLabel('Fuente de origen').selectOption(`${source.id}@2`);
    await form.getByLabel('Tipo de contenido').selectOption('abstract');
    await form.getByLabel('Autoría del contenido').selectOption('researcher_summary');
    await form.getByLabel('Localizador del documento').fill(locator);
    await form.getByLabel('Procedencia y base de acceso').fill(rights);
    await form.getByLabel('Contenido del documento').fill('Redacción propia de la investigadora.');
    await form.getByRole('button', { name: 'Guardar documento' }).click();
    await expect(page.getByText(status, { exact: true })).toBeVisible();
  };
  await capture('Línea 1', 'Material propio', 'Documento registrado.');
  await capture('Línea 7', 'Solo uso interno', 'Documento registrado.');
  await capture('Línea 7', 'Solo uso interno', 'Esta captura ya está registrada.');
  await expect(page.getByRole('button', { name: /Abrir documento: Formulario ficticio.*Línea 1/ })).toBeVisible();
  await expect(page.getByText('Solo uso interno', { exact: true })).toBeVisible();
  await expect(page.getByText('Resumen del investigador · recapture', { exact: true })).toBeVisible();
  const result = await projectSnapshot(page, base, actor);
  expect(result.documents).toHaveLength(2);
  expect(result.documents.map((item: { rights: string }) => item.rights)).toEqual(['Material propio', 'Solo uso interno']);
});

test('Biblioteca conserva la referencia de la fuente al reintentar la captura', async ({ page }) => {
  const headers = headersFor('library-compat');
  const created = await page.request.post(`${url}/api/projects`, { headers, data: { title: 'Biblioteca compatible' } });
  expect(created.ok()).toBe(true);
  const { id } = await created.json();
  const base = `${url}/api/projects/${id}`;
  const sourceRequests: string[] = [];
  await page.route(base + '/objects', async route => {
    sourceRequests.push(route.request().postDataJSON().capture_request);
    if (sourceRequests.length !== 1) return route.continue();
    expect((await route.fetch()).ok()).toBe(true);
    await route.abort('connectionreset');
  });
  const submitted: { source?: { id: string; version: number }; source_title?: string }[] = [];
  await page.route(base + '/documents/manual', route => {
    const request = route.request().postDataJSON();
    submitted.push(request);
    if (submitted.length === 1) return route.fulfill({ status: 503, json: { error: 'Captura interrumpida.' } });
    return route.continue();
  });

  await login(page, 'library-compat');
  await nav(page, 'Biblioteca').click();
  await page.getByRole('button', { name: 'Registrar documento', exact: true }).click();
  const form = page.getByRole('dialog', { name: 'Registrar documento' });
  await form.getByLabel('Título de la fuente').fill('Informe compatible');
  await form.getByLabel('Tipo de contenido').selectOption('abstract');
  await form.getByLabel('Autoría del contenido').selectOption('publication');
  await form.getByLabel('Localizador del documento').fill('Resumen, p. 1');
  await form.getByLabel('Procedencia y base de acceso').fill('Texto propio');
  await form.getByLabel('Contenido del documento').fill('Resumen para la prueba de compatibilidad.');
  const save = form.getByRole('button', { name: 'Guardar documento' });
  await save.click();
  await expect(form.getByRole('alert')).toContainText('No se pudo conectar con TrazaClara');
  await expect(form.getByLabel('Contenido del documento')).toHaveValue('Resumen para la prueba de compatibilidad.');
  await save.click();
  await expect(form.getByRole('alert')).toHaveText('Captura interrumpida.');
  await expect(form.getByText('Fuente registrada · Informe compatible (v1)', { exact: true })).toBeVisible();
  await expect(form.getByLabel('Contenido del documento')).toHaveValue('Resumen para la prueba de compatibilidad.');
  await save.click();
  await expect(page.getByText('Documento registrado.', { exact: true })).toBeVisible();
  const result = await (await page.request.get(base, { headers })).json();
  expect(result.objects).toHaveLength(1);
  expect(result.documents).toHaveLength(1);
  expect(result.activity.filter((item: { kind: string }) => item.kind === 'source.registered')).toHaveLength(1);
  expect(sourceRequests).toHaveLength(2);
  expect(sourceRequests[0]).toBeTruthy();
  expect(sourceRequests[1]).toBe(sourceRequests[0]);
  expect(submitted.map(({ source, source_title }) => source ?? source_title)).toEqual([
    { id: result.objects[0].id, version: 1 }, { id: result.objects[0].id, version: 1 },
  ]);
});

test('el inspector aplica la verificación de la fuente citada en un pasaje PMC histórico', async ({ page }) => {
  await login(page, 'pmc-history');
  await nav(page, 'Biblioteca').click();
  await page.getByRole('button', { name: /^Pasaje PMC histórico de prueba/ }).click();
  const inspector = page.getByRole('complementary', { name: 'Inspector y contexto' });
  await expect(inspector.getByText('Fuente externa por verificar', { exact: true })).toBeVisible();
  await expect(inspector.getByText('Pendiente de verificación · v1', { exact: true })).toBeVisible();
  await expect(inspector.getByText('Texto o resumen publicado', { exact: true })).toBeVisible();
  await expect(inspector.getByText(/Procedencia inscrita en esta versión histórica/)).toContainText('Fuente externa verificada');
});

test('BIB-001 importa, lee y vincula un original desde el navegador y la carpeta de entrada', async ({ page }, testInfo) => {
  const headers = headersFor('bib');
  const created = await page.request.post(`${url}/api/projects`, { headers, data: { title: 'BIB-001 · Proyecto' } });
  expect(created.ok()).toBe(true);
  const { id } = await created.json();
  const base = `${url}/api/projects/${id}`;
  const question = await (await page.request.post(base + '/objects', {
    headers, data: { kind: 'question', text: '¿Cómo se describe el hallazgo?' },
  })).json();
  await login(page, 'bib');
  await nav(page, 'Biblioteca').click();
  const importFile = page.getByRole('button', { name: 'Importar archivo', exact: true });
  await importFile.click();
  const upload = page.getByRole('dialog', { name: 'Importar archivo' });
  const raw = Buffer.from('Primera sección del documento.\n\nSegundo hallazgo registrado.');
  await upload.getByLabel('Archivo PDF, DOCX o TXT').setInputFiles({
    name: 'texto de investigación.txt', mimeType: 'text/plain', buffer: raw,
  });
  await upload.getByLabel('Procedencia y base de acceso').fill('Archivo sintético propio.');
  await upload.getByLabel('Autoría del contenido').selectOption('publication');
  await upload.getByText('Ficha bibliográfica opcional').click();
  await upload.getByLabel('Título bibliográfico').fill('Primera ficha BIB-001');
  await upload.getByLabel('Autoría (una persona por línea)').fill('Autora de prueba');
  await upload.getByLabel('Año', { exact: true }).fill('2026');
  await upload.getByRole('button', { name: 'Importar documento' }).click();
  await expect(page.getByText('Documento registrado.', { exact: true })).toBeVisible();
  await expect(page.getByText('Autora de prueba', { exact: true })).toBeVisible();
  const list = await (await page.request.get(base, { headers })).json();
  expect(list.documents[0]).toMatchObject({ filename: 'texto de investigación.txt', origin: 'local_file', extraction_status: 'extracted' });

  const downloadReady = page.waitForEvent('download');
  await page.getByRole('button', { name: 'Descargar original' }).click();
  const download = await downloadReady;
  expect(download.suggestedFilename()).toBe('texto de investigación.txt');
  const original = testInfo.outputPath('original-verificado.txt');
  await download.saveAs(original);
  expect(await readFile(original)).toEqual(raw);

  await page.getByLabel('Página o localizador').selectOption('line-3');
  await expect(page.getByText('Segundo hallazgo registrado.', { exact: true })).toBeVisible();
  await page.getByRole('button', { name: 'Registrar pasaje', exact: true }).click();
  const passage = page.getByRole('dialog', { name: 'Registrar pasaje consultado' });
  await expect(passage.getByText('Línea 3 · v1', { exact: true })).toBeVisible();
  await passage.getByLabel('Pasaje literal').fill('Segundo hallazgo registrado.');
  await passage.getByLabel('Pregunta relacionada (opcional)').selectOption(`${question.id}@1`);
  await passage.getByRole('checkbox').check();
  await passage.getByRole('button', { name: 'Guardar pasaje' }).click();
  await page.getByRole('button', { name: /^Segundo hallazgo registrado/ }).click();
  const inspector = page.getByRole('complementary', { name: 'Inspector y contexto' });
  await inspector.getByRole('button', { name: 'Registrar interpretación', exact: true }).click();
  const interpretation = page.getByRole('dialog', { name: 'Registrar interpretación' });
  await interpretation.getByLabel('Interpretación', { exact: true }).fill('Interpretación sintética del segundo hallazgo.');
  await interpretation.getByRole('button', { name: 'Guardar interpretación' }).click();
  await expect(inspector.getByText('Interpretación registrada en el Cuaderno.')).toBeVisible();
  await inspector.getByRole('button', { name: 'Proponer OP08' }).click();
  const operation = page.getByRole('dialog', { name: 'Proponer interpretación OP08' });
  await operation.getByLabel('Objetivo de la operación').fill('Interpretar el hallazgo.');
  await operation.getByLabel('Técnica de interpretación').fill('Lectura localizada.');
  await operation.getByRole('button', { name: 'Guardar propuesta' }).click();
  await expect(inspector.getByText('Operaciones que citan este pasaje', { exact: true })).toBeVisible();
  const result = await (await page.request.get(base, { headers })).json();
  const fragment = result.objects.find((row: { kind: string }) => row.kind === 'fragment');
  expect(fragment.documentary).toMatchObject({ document: list.documents[0].id, version: 1, location: 'line-3' });
  expect(fragment.refs).toContainEqual(expect.objectContaining({ id: question.id, version: 1 }));
  expect(result.operations[0]).toMatchObject({ definition: 'OP08', state: 'proposed',
    inputs: [expect.objectContaining({ id: fragment.id, version: 1 })] });
  expect(result.runs).toEqual([]);
  expect(result.events).toEqual([]);
  await inspector.getByRole('button', { name: 'Cerrar inspector' }).click();

  const inboxData = await (await page.request.get(base + '/documents/inbox', { headers })).json();
  const inboxFilename = ' entrada.txt';
  await writeFile(join(inboxData.directory, inboxFilename), 'Documento preparado en la carpeta local.');
  await page.getByRole('button', { name: 'Carpeta de entrada', exact: true }).click();
  const inbox = page.getByRole('dialog', { name: 'Importar desde la carpeta de entrada' });
  await inbox.getByLabel('Archivo de la carpeta').selectOption(inboxFilename);
  await inbox.getByLabel('Procedencia y base de acceso').fill('Material sintético para el corpus.');
  await inbox.getByLabel('Autoría del contenido').selectOption('unclassified');
  await inbox.getByRole('button', { name: 'Importar documento' }).click();
  await expect(page.getByText('Documento preparado en la carpeta local.', { exact: true })).toBeVisible();
  const after = await (await page.request.get(base, { headers })).json();
  expect(after.documents).toHaveLength(2);
  expect(after.documents[1].received_via).toBe('inbox');
  expect(after.documents[1].filename).toBe(inboxFilename);
  for (const message of ['Documento registrado.', 'Esta captura del archivo ya está registrada.']) {
    await importFile.click();
    await upload.getByLabel('Archivo PDF, DOCX o TXT').setInputFiles({
      name: 'texto de investigación.txt', mimeType: 'text/plain', buffer: raw,
    });
    await upload.getByLabel('Procedencia y base de acceso').fill('Solo uso interno');
    await upload.getByLabel('Autoría del contenido').selectOption('publication');
    await upload.getByLabel('Tipo de contenido').selectOption('abstract');
    await upload.getByLabel('Localizador general').fill('Lugar diferente');
    await upload.getByText('Ficha bibliográfica opcional').click();
    await upload.getByLabel('Título bibliográfico').fill('Segunda ficha BIB-001');
    await upload.getByRole('button', { name: 'Importar documento' }).click();
    await expect(page.getByText(message, { exact: true })).toBeVisible();
  }
  const captures = (await projectSnapshot(page, `/${id}`, 'bib')).documents;
  expect(captures).toHaveLength(3);
  expect(captures[2]).toMatchObject({ title: 'Segunda ficha BIB-001', rights: 'Solo uso interno',
    locator: 'Lugar diferente', level: 'abstract', original_sha256: captures[0].original_sha256 });
  expect(captures[2].source.id).not.toBe(captures[0].source.id);
});

test('API real, autenticación y nueve vistas navegables', async ({ page }) => {
  const errors: string[] = [];
  page.on('pageerror', error => errors.push(error.message));
  await page.goto(url);
  await page.getByLabel('Token local').fill('credencial-incorrecta');
  await page.getByRole('button', { name: 'Entrar al escritorio' }).click();
  await expect(page.getByRole('alert')).toContainText('Autenticación requerida');
  await page.getByLabel('Token local').fill(credentials.local);
  await page.getByRole('button', { name: 'Entrar al escritorio' }).click();
  await expect(page.getByRole('heading', { name: 'El futuro restringido', exact: true })).toBeVisible();
  await expect(page.getByRole('heading', { name: 'Frontera investigativa' })).toBeVisible();
  for (const name of ['Cuaderno', 'Biblioteca', 'Mapa conceptual', 'Laboratorio', 'Orquestador', 'Revisión epistemológica', 'Reflexividad', 'Historial']) {
    await nav(page, name).click();
    await expect(page.getByRole('heading', { level: 1, name, exact: true })).toBeVisible();
    await expect(nav(page, name)).toHaveAttribute('aria-current', 'page');
  }
  await nav(page, 'Reflexividad').click();
  const content = page.getByRole('main');
  await expect(content.getByText('NO-GO', { exact: true })).toBeVisible();
  await expect(content.getByText('0 de 6 repeticiones', { exact: false })).toBeVisible();
  await expect(content.locator('.experiment-slot')).toHaveText(['B', 'A', 'A', 'B', 'B', 'A']);
  expect(errors).toEqual([]);
});

test('proyecto, versiones, teclado y error recuperable en pantalla reducida', async ({ page }, testInfo) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await login(page);
  await page.getByLabel('Proyecto activo').selectOption(versionProject);
  await expect(page.getByRole('heading', { name: 'Versiones UX', exact: true })).toBeVisible();
  await expect(page.getByText('Sin frontera registrada')).toBeVisible();
  const source = page.getByRole('button', { name: 'Examinar pregunta' });
  await source.focus();
  await page.keyboard.press('Enter');
  const inspector = page.getByRole('complementary', { name: 'Inspector y contexto' });
  await expect(inspector.getByRole('heading', { name: 'Inspector de objetos' })).toBeFocused();
  await expect(inspector.getByText('Pregunta revisada de prueba', { exact: true })).toBeVisible();
  await inspector.getByLabel('Versión del objeto').selectOption('1');
  await expect(inspector.getByText('Pregunta inicial de prueba', { exact: true })).toBeVisible();
  await expect(inspector.getByText('Superado', { exact: true })).toBeVisible();
  await page.screenshot({ path: testInfo.outputPath('inspector-movil.png'), fullPage: true });
  await page.keyboard.press('Escape');
  await expect(source).toBeFocused();
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(390);
  const pattern = `**/api/projects/${versionProject}`;
  await page.route(pattern, route => route.fulfill({ status: 503, json: { error: 'Interrupción de prueba' } }));
  await page.getByRole('button', { name: 'Actualizar datos' }).click();
  await expect(page.getByRole('alert')).toContainText('Interrupción de prueba');
  await page.unroute(pattern);
  await page.getByRole('button', { name: 'Reintentar consulta' }).click();
  await expect(page.getByRole('heading', { name: 'Versiones UX', exact: true })).toBeVisible();
  await page.route(pattern, route => route.fulfill({ status: 404, json: { error: 'Proyecto inexistente.' } }));
  await page.getByRole('button', { name: 'Actualizar datos' }).click();
  await expect(page.getByRole('alert')).toContainText('Proyecto inexistente.');
  await expect(page.getByRole('heading', { name: 'Versiones UX', exact: true })).toHaveCount(0);
  await expect(source).toHaveCount(0);
});

test('el KnowledgeEvent tiene una decisión separada con confirmación explícita', async ({ page }) => {
  await login(page);
  await page.getByLabel('Proyecto activo').selectOption(versionProject);
  await expect(page.getByRole('heading', { name: 'Versiones UX', exact: true })).toBeVisible();
  await nav(page, 'Revisión epistemológica').click();
  await expect(page.getByRole('heading', { name: 'Decisión sobre KnowledgeEvent' })).toBeVisible();
  await expect(page.getByRole('button', { name: 'Registrar evaluación de la operación' })).toHaveCount(0);
  await page.getByLabel('Decisión', { exact: true }).selectOption('accept');
  await page.getByLabel('Justificación', { exact: true }).fill('Incorporación de prueba en la base temporal.');
  const confirm = page.getByRole('button', { name: 'Registrar decisión del KnowledgeEvent' });
  await expect(confirm).toBeDisabled();
  await page.getByLabel('Confirmo la incorporación mediante decisión humana.').check();
  const reviewed = page.waitForResponse(response => response.url().includes('/events/') && response.url().endsWith('/review') && response.ok());
  await confirm.click();
  expect((await (await reviewed).json()).state).toBe('incorporated');
  await expect(page.getByText('Decisión registrada en el proyecto.')).toBeVisible();
});

test('el rol investigador carece de bandeja y el visitante obtiene estado vacío', async ({ page }) => {
  const requested: string[] = [];
  page.on('request', item => requested.push(item.url()));
  await login(page, 'contributor');
  await nav(page, 'Revisión epistemológica').click();
  await expect(page.getByText('Permiso de revisión requerido')).toBeVisible();
  await expect(page.getByRole('button', { name: 'Registrar evaluación de la operación' })).toHaveCount(0);
  await nav(page, 'Reflexividad').click();
  await expect(page.getByText('La API reserva el estado de LRC', { exact: false })).toBeVisible();
  expect(requested.some(address => address.includes('/experiments/'))).toBe(false);
  await login(page, 'visitor');
  await expect(page.getByText('No hay proyectos accesibles')).toBeVisible();
});

test('memoria de OP01 conserva citas, discrepancias y borrador ante 409 en móvil', async ({ page }) => {
  const actor = 'memory';
  const project = await post(page, '', { title: 'Prueba de memoria aislada' }, actor);
  const base = '/' + project.id;
  const source = await post(page, base + '/objects', { kind: 'source', text: 'Libro ficticio inicial' }, actor);
  const before = await projectSnapshot(page, base, actor);
  await page.setViewportSize({ width: 390, height: 844 });
  await login(page, actor);
  await nav(page, 'Reflexividad').click();
  const panel = page.locator('.memory-review');
  await expect(panel.locator('blockquote')).toHaveText(
    'Una transferencia previsible podría reducir la incertidumbre material y facilitar compromisos a más largo plazo.');
  await panel.getByText('Hipótesis completa y procedencia').click();
  await expect(panel.getByText(/\/proposed_objects\/2\/text/)).toContainText('[0, 112)');
  await panel.getByText('Solicitud enviada · 3 registros').click();
  await expect(panel.getByText(/Cash transfer programmes vary/)).toBeVisible();
  await panel.getByText('Solicitud enviada · 3 registros').click();
  await panel.getByRole('button', { name: 'Crear ficha provisional' }).press('Enter');
  await panel.getByLabel('Mi interpretación').fill('Lectura provisional de prueba');
  const material = panel.getByRole('group', { name: 'Vía material' });
  const social = panel.getByRole('group', { name: 'Vía psicosocial' });
  await material.getByLabel('Origen').selectOption('request');
  await material.getByLabel('Registro y versión').selectOption({ index: 2 });
  await material.getByLabel('Función').selectOption('conceptual');
  await social.getByLabel('Origen').selectOption('missing');
  for (const [i, group] of [material, social].entries()) {
    await group.getByLabel('Fecha de identificación').fill('2026-12-06');
    await group.getByLabel('Qué aporta o qué falta').fill('Explicación ' + i);
    await group.getByLabel('Juicio actual').fill('Juicio inicial ' + i);
    await group.getByLabel('Objeción o límite').fill('Objeción ' + i);
    await group.getByLabel('Motivo del juicio').fill('Motivo ' + i);
    await group.getByLabel('Acción siguiente').fill('Acción ' + i);
  }
  await material.getByRole('button', { name: 'Añadir antecedente' }).click();
  const extra = material.getByRole('group', { name: 'Antecedente 2' });
  await extra.getByLabel('Origen').selectOption('later');
  await extra.getByLabel('Registro y versión').selectOption(source.id + '@1');
  await extra.getByLabel('Función').selectOption('dependency');
  await extra.getByLabel('Fecha de identificación').fill('2026-12-07');
  await extra.getByLabel('Qué aporta o qué falta').fill('Comparte la misma base');
  await expect(extra.getByText('Fuente externa por verificar')).toBeVisible();
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(390);
  const save = panel.getByRole('button', { name: 'Guardar ficha provisional' });
  await save.click();
  await expect(panel.getByRole('status')).toContainText('guardada · v1');
  const after = await projectSnapshot(page, base, actor);
  for (const key of ['objects', 'tasks', 'events', 'runs', 'cycles', 'decisions']) expect(after[key]).toEqual(before[key]);
  await post(page, base + '/objects', { kind: 'source', id: source.id, version: 1, text: 'Libro ficticio revisado' }, actor);
  await page.getByRole('button', { name: 'Cerrar sesión' }).click();
  await login(page, actor);
  await nav(page, 'Reflexividad').click();
  await panel.getByText(/^memory · v1/).click();
  await expect(panel.getByText(/Lectura provisional de prueba/)).toBeVisible();
  await expect(panel.getByText(/Cash transfer programmes vary/).last()).toBeVisible();
  await panel.getByRole('button', { name: /Libro ficticio inicial/ }).click();
  const inspector = page.getByRole('complementary', { name: 'Inspector y contexto' });
  await expect(inspector.getByLabel('Versión del objeto')).toHaveValue('1');
  await page.keyboard.press('Escape');
  await panel.getByRole('button', { name: 'Revisar mi ficha' }).click();
  await social.getByLabel('Juicio actual').fill('Mi borrador en conflicto');
  const path = base + '/memory/op01';
  const { reviews, anchor } = await projectSnapshot(page, path, actor);
  const first = reviews[0];
  await post(page, path, { ...first, sha256: anchor.sha256,
    psychosocial: { ...first.psychosocial, judgment: 'Otra edición de mi ficha' } }, actor);
  const conflict = page.waitForResponse(r => r.url().endsWith(path) && r.status() === 409);
  await save.click();
  await conflict;
  await expect(panel.getByText('Revisa tu ficha vigente · v2')).toBeVisible();
  await expect(social.getByLabel('Juicio actual')).toHaveValue('Mi borrador en conflicto');
  await expect(save).toBeDisabled();
  await panel.getByRole('button', { name: 'Conservar mi borrador sobre v2' }).click();
  await save.click();
  await expect(panel.getByRole('status')).toContainText('guardada · v3');
  await panel.getByText(/^memory · v3/).click();
  await expect(panel.getByText('Juicio anterior · Otra edición de mi ficha')).toBeVisible();
  await expect(panel.getByText(/Mi borrador en conflicto/)).toBeVisible();
});

test('OP01 separa relectura, contexto nuevo e interpretación y protege el primer juicio', async ({ page }) => {
  const actor = 'pair-one';
  const peer = 'pair-two';
  const base = '/' + (await post(page, '', { title: 'Ejercicio de práctica' }, actor)).id;
  const path = base + '/memory/op01';
  await post(page, base + '/members', { actor: peer, role: 'reviewer', reason: 'Práctica ficticia' }, actor);
  const packet = await projectSnapshot(page, path, actor);
  const sent = packet.request.records[2];
  const cut = sent.text.split('). ')[0] + ').';
  const source = await post(page, base + '/objects', { kind: 'source', text: 'Texto ficticio' }, actor);
  async function cite(text: string, text_origin = 'publication') {
    const doc = await post(page, base + '/documents/manual', {
      source, text, text_origin, level: 'full_text', locator: 'Capítulo de prueba', rights: 'Prueba',
    }, actor);
    const fragment = await post(page, base + '/documents/passage', {
      document: doc.id, version: 1, excerpt: text, locator: 'Línea 3', consulted: true, subjects: [],
    }, actor);
    return fragment.id + '@1';
  }
  const repeated = await cite(cut);
  const partial = await cite(cut + ' Anexo ficticio sobre el período.');
  const own = await cite('Mi lectura de la primera frase.', 'researcher_summary');
  const panel = page.locator('.memory-review');
  await login(page, actor);
  await nav(page, 'Reflexividad').click();
  await panel.getByText('Solicitud enviada · 3 registros').click();
  await panel.getByText('Instrucciones literales de OP01').click();
  await expect(panel.getByText(/Evita extrapolar causalidad/)).toBeVisible();
  await panel.getByText('Solicitud enviada · 3 registros').click();
  await panel.getByText('Preparar práctica con dos personas').click();
  await panel.getByLabel('Participante 1').selectOption(actor);
  await panel.getByLabel('Participante 2').selectOption(peer);
  await panel.getByRole('button', { name: 'Iniciar práctica en pareja' }).click();
  await expect(panel.getByText(/Práctica independiente/)).toBeVisible();
  const create = panel.getByRole('button', { name: 'Crear ficha provisional' });
  await create.click();
  await panel.getByLabel('Mi interpretación').fill('Juicio reservado a la primera identidad');
  const material = panel.getByRole('group', { name: 'Vía material' });
  const social = panel.getByRole('group', { name: 'Vía psicosocial' });
  const first = material.getByRole('group', { name: 'Antecedente 1' });
  await first.getByLabel('Origen').selectOption('later');
  await expect(first.locator('option[value="' + repeated + '"]')).toHaveCount(0);
  await expect(first.locator('option[value="' + own + '"]')).toHaveCount(0);
  await first.getByLabel('Registro y versión').selectOption(partial);
  await expect(first.locator('mark').first()).toContainText('Meta-analysis');
  await expect(first.getByText(/Pasaje enviado · v2/)).toBeVisible();
  await expect(first.getByLabel('Qué agrega el contexto adicional')).toHaveAttribute('required', '');
  await first.getByLabel('Qué agrega el contexto adicional').fill('Aporta un período ficticio');
  await first.getByLabel('Función').selectOption('conceptual');
  await material.getByRole('button', { name: 'Añadir antecedente' }).click();
  const other = material.getByRole('group', { name: 'Antecedente 2' });
  await other.getByLabel('Origen').selectOption('rereading');
  await other.getByLabel('Registro y versión').selectOption(repeated);
  await expect(other.getByText('Este texto ya estaba en el envío')).toBeVisible();
  await other.getByLabel('Función').selectOption('dependency');
  await social.getByLabel('Origen').selectOption('interpretation');
  await social.getByLabel('Registro y versión').selectOption(own);
  await social.getByLabel('Función').selectOption('empirical');
  await social.getByLabel('Pasaje que sustenta').selectOption('request:' + sent.id + '@2');
  for (const field of [first, other, social]) {
    await field.getByLabel('Fecha de identificación').fill('2026-12-11');
    await field.getByLabel('Qué aporta o qué falta').fill('Detalle de prueba');
  }
  for (const group of [material, social]) {
    for (const key of ['Juicio actual', 'Objeción o límite', 'Motivo del juicio', 'Acción siguiente']) {
      await group.getByLabel(key).fill('Prueba de campo ' + key);
    }
  }
  await panel.getByLabel('Tiempo de lectura').fill('120');
  await panel.getByRole('button', { name: 'Guardar ficha provisional' }).click();
  await expect(panel.getByRole('status')).toContainText('guardada · v1');
  await expect(panel.getByText('En espera de las lecturas iniciales.')).toBeVisible();
  await page.getByRole('button', { name: 'Cerrar sesión' }).click();
  await login(page, peer);
  await nav(page, 'Reflexividad').click();
  await expect(panel.getByText('Historial de lecturas (0)')).toBeVisible();
  await expect(panel).not.toContainText('Juicio reservado');
  await create.click();
  await first.getByLabel('Origen').selectOption('instructions');
  await expect(first.getByText(/Evita extrapolar causalidad/)).toBeVisible();
  const gap = { origin: 'missing', function: 'gap', identified: '2026-12-10', explanation: 'Falta contexto' };
  const reading = { judgment: 'Lectura independiente', objection: 'Objeción', next_action: 'Contrastar', reason: 'Ficticio' };
  const { pair } = await projectSnapshot(page, path, peer);
  await post(page, path, { version: 0, pair_id: pair.id, elapsed_seconds: 76, sha256: packet.anchor.sha256,
    interpretation: 'Segunda identidad', material: { ...reading, grounds: [{ ...gap, origin: 'instructions', function: 'conceptual' }] },
    psychosocial: { ...reading, grounds: [gap] } }, peer);
  await panel.getByRole('button', { name: 'Descartar borrador' }).click();
  await page.getByRole('button', { name: 'Actualizar datos' }).click();
  await expect(panel.getByText('Historial de lecturas (2)')).toBeVisible();
  await panel.getByText(/^pair-one · v1/).click();
  await expect(panel.getByText(/120 segundos declarados/)).toBeVisible();
  await expect(panel.getByText(/Aporta un período ficticio/)).toBeVisible();
  await expect(panel.getByText('Pasaje de respaldo')).toBeVisible();
  await expect(panel.getByText(/Juicio reservado/)).toBeVisible();
  await panel.getByText(/^pair-two · v1/).click();
  await expect(panel.getByText(/Evita extrapolar causalidad/).last()).toBeVisible();
  await panel.getByRole('button', { name: 'Revisar mi ficha' }).click();
  await material.getByLabel('Discusión entre revisores').check();
  await panel.getByRole('button', { name: 'Guardar ficha provisional' }).click();
  await panel.getByText(/^pair-two · v2/).click();
  await expect(panel.getByText('Motivos · Discusión entre revisores')).toBeVisible();
});

test('la observación conservada se muestra y se evalúa sin incorporar un KnowledgeEvent', async ({ page }, testInfo) => {
  test.skip(!observed, 'Indique UX001_OBSERVATION_DB para comprobar una copia de TCE-CAL-001.');
  await login(page);
  const inspector = page.getByRole('complementary', { name: 'Inspector y contexto' });
  await expect(inspector.getByText('TCE-CAL-001', { exact: true })).toBeVisible();
  await expect(inspector.getByText('USD 0,023019', { exact: true })).toBeVisible();
  await expect(inspector.getByText('Indirecta', { exact: true })).toBeVisible();
  await page.screenshot({ path: testInfo.outputPath('escritorio.png'), fullPage: true });
  const snapshot = async () => (await page.request.get(`${url}/api/projects/${project}`, {
    headers: { Authorization: `Bearer ${credentials.local}` },
  })).json();
  const before = await snapshot();
  await nav(page, 'Orquestador').click();
  await expect(page.getByText('gpt-6.2-sol', { exact: true })).toBeVisible();
  await expect(page.getByText('Sugerencia de la salida AV01', { exact: true }).first()).toBeVisible();
  await nav(page, 'Revisión epistemológica').click();
  await page.getByRole('button', { name: /Revisar ciclo/ }).first().click();
  const evaluation = page.locator('section.panel').filter({ has: page.getByRole('heading', { name: 'Evaluación de la operación' }) });
  await expect(evaluation).toBeVisible();
  const notes = (title: string) => evaluation.getByText(title, { exact: true }).locator('..').getByRole('listitem');
  await expect(notes('Limitaciones generales')).toHaveCount(3);
  await expect(notes('Limitaciones del resultado')).toHaveCount(1);
  await evaluation.getByText(/^Objetos propuestos/).click();
  await expect(notes('Limitaciones de este objeto')).toHaveCount(3);
  await expect(notes('Limitaciones de esta sugerencia')).toHaveCount(1);
  await expect(notes('Acciones sugeridas por la operación')).toHaveCount(4);
  await expect(page.getByRole('button', { name: 'Registrar decisión del KnowledgeEvent' })).toHaveCount(0);
  await page.getByRole('button', { name: 'Ir a la decisión' }).click();
  await page.getByLabel('Decisión', { exact: true }).selectOption('accept_result');
  await page.getByLabel('Adecuación', { exact: true }).selectOption('adequate');
  await page.getByLabel('Justificación', { exact: true }).fill('Decisión de prueba en una copia temporal.');
  const stored = page.waitForResponse(response => response.url().endsWith('/evaluate') && response.ok());
  await page.getByRole('button', { name: 'Registrar evaluación de la operación' }).click();
  await stored;
  await expect(page.getByText('Decisión registrada en el proyecto.')).toBeVisible();
  const after = await snapshot();
  expect(after.events).toEqual(before.events);
  expect(after.tasks).toEqual(before.tasks);
  expect(after.cycles.length).toBe(before.cycles.length + 1);
});
