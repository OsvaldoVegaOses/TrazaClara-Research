import { test, expect } from '@playwright/test';
import type { Page } from '@playwright/test';
import { spawn, spawnSync } from 'node:child_process';
import type { ChildProcess } from 'node:child_process';
import { randomBytes } from 'node:crypto';
import { copyFile, mkdtemp, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const frontend = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const root = resolve(frontend, '..');
const observed = process.env.UX001_OBSERVATION_DB;
const project = 'piloto-futuro-restringido';
const credentials = Object.fromEntries(['local', 'contributor', 'visitor'].map(name => [name, randomBytes(32).toString('hex')]));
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
    { ...process.env, TRAZACLARA_TOKEN: '', TRAZACLARA_USERS: JSON.stringify(credentials), TRAZACLARA_DB: db });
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
  await expect(page.getByText('Propuesta analítica AV01', { exact: true }).first()).toBeVisible();
  await nav(page, 'Revisión epistemológica').click();
  await page.getByRole('button', { name: /Evaluar resultado del ciclo/ }).first().click();
  await expect(page.getByRole('heading', { name: 'Evaluación de la operación' })).toBeVisible();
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
