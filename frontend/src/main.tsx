import { createRoot } from 'react-dom/client';
import { useEffect, useRef, useState } from 'react';
import type { FormEvent, MouseEvent } from 'react';
import { Activity, ArrowRight, BookOpen, ChevronDown, ChevronRight, CircleDot, Command, FlaskConical, GitBranch,
  History, LayoutDashboard, LibraryBig, LogOut, Plus, RefreshCw, ScanEye, ShieldCheck, Workflow } from 'lucide-react';
import { api, projectPath } from './api';
import type { Experiment, Project, ProjectData, Ref, ResearchObject } from './api';
import { ActivityList, Brand, Empty, ErrorNotice, Panel, chronological, date, label, latest, refKey } from './ui';
import { Dashboard, ExperimentCard, Laboratory, Orchestrator, RecordsView } from './views';
import { Inspector } from './Inspector';
import { Library } from './Library';
import { MemoryReview } from './MemoryReview';
import { NewProjectDialog } from './NewProjectDialog';
import { NotebookEntryDialog } from './NewQuestionDialog';
import { Review } from './Review';
import { useResource } from './useResource';
import '@fontsource-variable/inter';
import '@fontsource-variable/source-serif-4';
import './style.css';

const navigation = [
  { title: 'Investigación', items: [
    { id: 'escritorio', name: 'Escritorio', icon: LayoutDashboard },
    { id: 'cuaderno', name: 'Cuaderno', icon: BookOpen },
    { id: 'biblioteca', name: 'Biblioteca', icon: LibraryBig },
    { id: 'mapa', name: 'Mapa conceptual', icon: GitBranch },
    { id: 'laboratorio', name: 'Laboratorio', icon: FlaskConical },
  ] },
  { title: 'Gobernanza', items: [
    { id: 'orquestador', name: 'Orquestador', icon: Workflow },
    { id: 'revision', name: 'Revisión epistemológica', icon: ShieldCheck },
    { id: 'reflexividad', name: 'Reflexividad', icon: ScanEye },
    { id: 'historial', name: 'Historial', icon: History },
  ] },
];
const route = () => navigation.flatMap(group => group.items).some(item => item.id === window.location.hash.slice(1))
  ? window.location.hash.slice(1) : 'escritorio';

function Login({ open }: { open: (token: string, projects: Project[]) => void }) {
  const [value, setValue] = useState('');
  const [failure, setFailure] = useState('');
  const [waiting, setWaiting] = useState(false);
  async function connect(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (waiting || !value.trim()) return;
    setWaiting(true);
    setFailure('');
    try { open(value.trim(), await api<Project[]>(value.trim())); }
    catch (error) { setFailure(error instanceof Error ? error.message : 'No se pudo iniciar sesión.'); }
    finally { setWaiting(false); }
  }
  return <main className="login">
    <section className="login-brand"><Brand /><div><span className="eyebrow">Laboratorio de investigación social</span>
      <h1>TrazaClara<br />Research</h1><p>Preguntas, fuentes y decisiones en un mismo espacio de trabajo.</p></div></section>
    <section className="login-content"><form className="login-form" onSubmit={connect}>
      <span className="section-icon"><Command size={22} aria-hidden="true" /></span><h2>Abrir el escritorio</h2>
      <p>Conecta con una identidad configurada en el servidor local de TrazaClara.</p>
      <label>Token local<input type="password" autoComplete="off" value={value} onChange={e => setValue(e.target.value)} required /></label>
      {failure && <ErrorNotice>{failure}</ErrorNotice>}
      <button className="button primary" disabled={waiting} type="submit">{waiting ? 'Conectando…' : 'Entrar al escritorio'}<ArrowRight size={17} aria-hidden="true" /></button>
    </form></section>
  </main>;
}

function Session({ token, initialProjects, onExit }: { token: string; initialProjects: Project[]; onExit: () => void }) {
  const [projects, setProjects] = useState(initialProjects);
  const [project, setProject] = useState(initialProjects[0]?.id ?? '');
  const [creating, setCreating] = useState(false);
  const [entry, setEntry] = useState<{ kind: 'question' | 'memo'; question?: ResearchObject }>();
  const [entryFeedback, setEntryFeedback] = useState<{ key: string; message: string }>();
  const activeProject = useRef(project);
  const [page, setPage] = useState(route);
  const [revision, setRevision] = useState(0);
  const [selection, setSelection] = useState<Ref>();
  const [reviewFocus, setReviewFocus] = useState('');
  const opener = useRef<HTMLElement | null>(null);
  const projectOpener = useRef<HTMLButtonElement>(null);
  const main = useRef<HTMLElement>(null);
  useEffect(() => {
    const change = () => {
      setPage(route());
      setEntryFeedback(undefined);
    };
    window.addEventListener('hashchange', change);
    return () => window.removeEventListener('hashchange', change);
  }, []);
  const resource = useResource<ProjectData>(token, project ? projectPath(project) : undefined, revision);
  const data = resource.data;
  const experimental = useResource<Experiment>(token, project && data?.role === 'owner'
    ? projectPath(project, 'experiments', 'LRC-001-A') : undefined, revision);
  const experiment = { ...experimental, error: experimental.status === 404 ? undefined : experimental.error };
  const group = navigation.find(group => group.items.some(item => item.id === page))!;
  const active = group.items.find(item => item.id === page)!;
  const refresh = () => setRevision(item => item + 1);
  function inspect(ref: Ref) {
    if (!selection) opener.current = document.activeElement instanceof HTMLElement ? document.activeElement : null;
    setSelection(ref);
  }
  function close() {
    setSelection(undefined);
    requestAnimationFrame(() => (opener.current?.isConnected ? opener.current : main.current)?.focus());
  }
  function navigate(id: string) {
    if (id !== page) {
      window.location.hash = id;
      setPage(id);
      window.scrollTo({ top: 0 });
    }
  }
  function selectProject(id: string) {
    activeProject.current = id;
    setProject(id);
    setEntry(undefined);
    setEntryFeedback(undefined);
    setSelection(undefined);
    setReviewFocus('');
  }
  function openProjectDialog(event: MouseEvent<HTMLButtonElement>) {
    projectOpener.current = event.currentTarget;
    setCreating(true);
  }
  function projectCreated(created: Project, updated?: Project[]) {
    setProjects(previous => {
      const accessible = updated ?? previous;
      return accessible.some(item => item.id === created.id) ? accessible : [...accessible, created];
    });
    selectProject(created.id);
    setCreating(false);
    navigate('escritorio');
    requestAnimationFrame(() => main.current?.focus());
  }
  function entrySaved(projectId: string, record: ResearchObject) {
    if (activeProject.current !== projectId) return;
    setEntry(undefined);
    if (record.version > 1) inspect(record);
    setEntryFeedback({ key: refKey(record), message: record.kind === 'memo' ? 'Memo registrado.' :
      record.version > 1 ? 'Nueva versión de la pregunta registrada.' : 'Pregunta registrada.' });
    refresh();
    if (record.version === 1) requestAnimationFrame(() => main.current?.focus());
  }
  const canAddQuestion = data?.role === 'owner' || data?.role === 'researcher';
  const questionAction = canAddQuestion && <button className="button" type="button" aria-haspopup="dialog"
    onClick={() => setEntry({ kind: 'question' })}><Plus size={16} aria-hidden="true" /> Nueva pregunta</button>;
  return <div className="shell">
    <a className="skip-link" href="#main-content" onClick={e => { e.preventDefault(); main.current?.focus(); }}>Saltar al contenido</a>
    <aside className="sidebar"><Brand />
      <div className="project-picker"><label htmlFor="project-picker">Proyecto activo</label><div className="picker-frame">
        <span className="project-dot" aria-hidden="true" /><select id="project-picker" value={project}
          onChange={e => selectProject(e.target.value)}>
          {!projects.length && <option value="">Sin proyectos</option>}
          {projects.map(item => <option key={item.id} value={item.id}>{item.title}</option>)}
        </select><ChevronDown aria-hidden="true" size={15} /></div>
        <button className="new-project-button" type="button" aria-haspopup="dialog" onClick={openProjectDialog}>
          <Plus size={16} aria-hidden="true" /> Crear proyecto
        </button>
      </div>
      <nav aria-label="Navegación principal">{navigation.map(section => <div className="nav-group" key={section.title}>
        <p>{section.title}</p><ul>{section.items.map(({ id, name, icon: Icon }) => <li key={id}>
          <a href={`#${id}`} className={id === page ? 'nav-active' : ''} aria-current={id === page ? 'page' : undefined}
            onClick={e => { e.preventDefault(); navigate(id); }}><Icon aria-hidden="true" size={18} /><span>{name}</span></a>
        </li>)}</ul></div>)}</nav>
      <div className="sidebar-footer"><span className="local-indicator" aria-hidden="true" /> Entorno local</div>
    </aside>
    <header className="topbar"><div className="breadcrumb"><span>{group.title}</span><ChevronRight size={14} aria-hidden="true" /><strong>{active.name}</strong></div>
      <div className="session-controls">{data && <span className="role"><CircleDot size={14} aria-hidden="true" />{label(data.role)}</span>}
        <button className="icon-button" onClick={refresh} aria-label="Actualizar datos" title="Actualizar datos" disabled={!project || resource.loading}><RefreshCw size={17} /></button>
        <button className="icon-button" onClick={onExit} aria-label="Cerrar sesión" title="Cerrar sesión"><LogOut size={19} /></button></div>
    </header>
    <main id="main-content" className="workspace" tabIndex={-1} ref={main}>
      <div className="question-feedback" role="status">
        {entryFeedback && (page === 'escritorio' || page === 'cuaderno') &&
          <p className="success" key={entryFeedback.key}>{entryFeedback.message}</p>}
      </div>
      {resource.error && <ErrorNotice retry={refresh}>{resource.error}</ErrorNotice>}
      {!project ? <div className="empty-projects">
          <Empty title="No hay proyectos accesibles">Crea un proyecto para comenzar a investigar.</Empty>
          <button className="button primary" type="button" aria-haspopup="dialog" onClick={openProjectDialog}>
            <Plus size={16} aria-hidden="true" /> Crear proyecto
          </button>
        </div>
        : !data ? !resource.error && <p className="loading" role="status">Cargando proyecto…</p>
        : <div className="workspace-flow" key={`${project}:${page}`}>
          {page !== 'escritorio' && <div className="page-title"><div><span className="eyebrow">{data.project.title}</span><h1>{active.name}</h1></div></div>}
          {page === 'escritorio' && <Dashboard data={data} experiment={experiment} onInspect={inspect} navigate={navigate}
            questionAction={questionAction} />}
          {page === 'cuaderno' && <RecordsView data={data} page={page} onInspect={inspect}
            action={canAddQuestion && <div className="library-actions">{questionAction}
              <button className="button" type="button" aria-haspopup="dialog" onClick={() => setEntry({ kind: 'memo' })}>
                <Plus size={16} aria-hidden="true" /> Nuevo memo
              </button></div>} />}
          {page === 'biblioteca' && <Library token={token} data={data} refresh={refresh} onInspect={inspect} />}
          {page === 'mapa' && <RecordsView data={data} page={page} onInspect={inspect} />}
          {page === 'laboratorio' && <Laboratory data={data} onInspect={inspect} />}
          {page === 'orquestador' && <Orchestrator data={data} onInspect={inspect} />}
          {page === 'revision' && <Review data={data} token={token} focus={reviewFocus} select={setReviewFocus} refresh={refresh}
            refreshing={resource.loading || !!resource.error} onInspect={inspect} />}
          {page === 'reflexividad' && <>
            {data.role !== 'researcher' && <MemoryReview data={data} token={token} revision={revision} refresh={refresh} onInspect={inspect} />}
            <Panel title="Estado del experimento"><div className="panel-content"><ExperimentCard experiment={experiment} role={data.role} expanded /></div></Panel>
          </>}
          {page === 'historial' && <><Panel title="Actividad del proyecto"><ActivityList data={data} items={chronological(data.activity)} onInspect={inspect} /></Panel>
            <Panel title="Decisiones registradas">{data.decisions.length ? <ol className="activity-list">{chronological(data.decisions).map(item =>
              <li key={item.id}><span className="activity-icon"><Activity aria-hidden="true" size={16} /></span><div>
                <strong>{label(item.action)}</strong><p>{item.reason}</p><small>{date(item.date, true)}{item.actor && ` · ${item.actor}`}</small></div></li>)}</ol>
              : <Empty title="Sin decisiones registradas" />}</Panel></>}
        </div>}
    </main>
    {data && <Inspector key={project} data={data} token={token} selection={selection} onInspect={inspect} close={close}
      revision={revision} experiment={experiment} navigate={navigate} refresh={refresh}
      editQuestion={question => setEntry({ kind: 'question', question })} />}
    {creating && <NewProjectDialog token={token} onCreated={projectCreated} onDismiss={() => {
      setCreating(false);
      projectOpener.current?.focus();
    }} />}
    {entry && data && canAddQuestion && <NotebookEntryDialog key={project} token={token} project={data.project} {...entry}
      questions={latest(data.objects).filter(item => item.kind === 'question')}
      onSaved={record => entrySaved(project, record)} onDismiss={() => setEntry(undefined)} />}
  </div>;
}

function App() {
  const [session, setSession] = useState<{ token: string; projects: Project[] }>();
  return session ? <Session token={session.token} initialProjects={session.projects} onExit={() => setSession(undefined)} />
    : <Login open={(token, projects) => setSession({ token, projects })} />;
}

createRoot(document.getElementById('root')!).render(<App />);
