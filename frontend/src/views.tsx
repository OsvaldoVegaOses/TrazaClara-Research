import { useState } from 'react';
import type { ReactNode } from 'react';
import { Activity, ArrowRight, BookOpen, CircleDot, Cpu, FlaskConical, GitBranch, ScanEye, ShieldCheck, Telescope } from 'lucide-react';
import type { Experiment, ProjectData, Ref, Run, Task } from './api';
import { ActivityList, Badge, Empty, ErrorNotice, FocusList, Panel, RefButton, calibrationRun, calibrationTask,
  chronological, currency, date, label, lastCycle, latest, number, refKey, resolve, runOrigin } from './ui';

export type Inspect = (ref: Ref) => void;
export type Resource<T> = { data?: T; error?: string; loading: boolean };

function ObjectReferences({ data, refs, onInspect }: { data: ProjectData; refs?: Ref[]; onInspect: Inspect }) {
  return !!refs?.length && <div className="reference-list">{refs.map(ref =>
    <RefButton key={refKey(ref)} data={data} reference={ref} onInspect={onInspect} />)}</div>;
}

export function Frontiers({ data, onInspect }: { data: ProjectData; onInspect: Inspect }) {
  const cycle = lastCycle(data);
  const frontiers = cycle?.frontier ?? [];
  const cases = chronological(latest(data.triangulations)).filter(item => item.state === 'proposed' || item.state === 'pending_review');
  if (!frontiers.length && !cases.length) return <Empty title="Sin frontera registrada">La frontera se construye desde los ciclos y casos del proyecto.</Empty>;
  return <ul className="frontier-list">
    {frontiers.map((item, index) => <li key={`${item.kind}:${item.object ? refKey(item.object) : index}`}>
      <span className="frontier-icon"><Telescope size={18} aria-hidden="true" /></span>
      <div><strong>{label(item.kind)}</strong><p>{item.reason}</p><small>Registro del ciclo v{cycle?.version}</small></div>
      {item.object && <button className="icon-button" onClick={() => onInspect(item.object!)} aria-label="Examinar objeto de la frontera"><ArrowRight size={17} /></button>}
    </li>)}
    {cases.slice(0, 4).map(item => <li key={item.id}>
      <span className="frontier-icon warm"><GitBranch size={18} aria-hidden="true" /></span>
      <div><strong>{item.purpose}</strong><small>OP16 · Triangulación v{item.version}</small></div>
      <Badge value={item.state} />
    </li>)}
  </ul>;
}

export function ExperimentCard({ experiment, role, expanded = false }: { experiment: Resource<Experiment>;
  role: ProjectData['role']; expanded?: boolean }) {
  if (role !== 'owner') return <Empty title="Acceso restringido">La API reserva el estado de LRC para la identidad propietaria.</Empty>;
  if (experiment.loading) return <p role="status" className="muted">Consultando experimento…</p>;
  if (experiment.error) return <ErrorNotice>{experiment.error}</ErrorNotice>;
  if (!experiment.data) return <Empty title="Sin experimento en este proyecto" />;
  const record = experiment.data;
  const completed = record.repetitions.filter(item => (item.state ?? item.status) === 'completed').length;
  const blocks = new Map<number, Experiment['repetitions']>();
  record.repetitions.forEach((slot, index) => {
    const block = slot.block ?? Math.floor(index / 2) + 1;
    blocks.set(block, [...(blocks.get(block) ?? []), slot]);
  });
  return <div className="experiment-box">
    <div className="experiment-summary"><div><strong>{record.experiment}</strong><small>Protocolo v{record.protocol_version}</small></div>
      <Badge value={record.readiness} /></div>
    <div className="experiment-blocks">{[...blocks].map(([block, slots]) => <div key={block}>
      <small>Bloque {block}</small><div className="experiment-slots">{slots.map((slot, i) => {
        const condition = slot.condition ?? slot.experiment?.condition;
        const state = slot.state ?? slot.status;
        return <span key={slot.id ?? slot.slot ?? i} title={label(state)} aria-label={`${condition ?? 'Condición'} · ${label(state)}`}
          className={`experiment-slot ${state === 'completed' ? 'slot-completed' : ''}`}>{condition ?? '—'}</span>;
      })}</div></div>)}</div>
    <p className="experiment-count">{completed} de {record.repetitions.length} repeticiones registradas como completadas</p>
    {expanded && <><p>Configuración de ejecución: {record.configuration_loaded ? 'Cargada' : 'Sin configuración'}. La consulta muestra el estado del registro protegido.</p>
      <dl className="facts"><div><dt>Reserva por repetición</dt><dd>{currency(record.policy.max_repetition_micros, record.policy.currency)}</dd></div>
        <div><dt>Tope agregado</dt><dd>{currency(record.policy.max_aggregate_micros, record.policy.currency)}</dd></div>
        <div><dt>Reintentos automáticos</dt><dd>{record.policy.automatic_retries}</dd></div></dl>
      <ul className="slot-detail">{record.repetitions.map((slot, i) => <li key={slot.slot ?? slot.id ?? i}>
        <strong>{slot.slot ?? slot.id ?? 'Repetición'} · {slot.condition ?? slot.experiment?.condition ?? '—'}</strong>
        <Badge value={slot.state ?? slot.status} />{slot.request_sha256 && <code>{slot.request_sha256}</code>}</li>)}</ul></>}
  </div>;
}

export function CalibrationCard({ data, task, onInspect, expanded = false }: { data: ProjectData;
  task: Task; onInspect: Inspect; expanded?: boolean }) {
  const record = task.calibration_evidence!;
  const run = calibrationRun(data, task);
  const receipt = record.observation;
  const usage = receipt.provider_usage ?? record.metering.usage;
  const review = task.cycle ? latest(data.cycles).find(cycle => cycle.id === task.cycle) : undefined;
  const reviewAssessment = review?.history?.at(-1)?.assessment;
  const cost = record.metering.reference_cost_micros;
  const actual = record.metering.observed_charge_micros;
  const reconciled = record.metering.reconciled_cost_micros;
  return <div className="calibration">
    <div className="calibration-header"><span className="section-icon"><Cpu aria-hidden="true" size={19} /></span>
      <div><strong>TCE-CAL-001</strong><small>{run?.operation ?? record.analytical_output?.operation ?? 'Operación cognitiva'} · {label(task.state)}</small></div></div>
    <div className="badges"><Badge value={record.execution_origin} />{review && <Badge value={reviewAssessment?.decision ?? review.state} />}</div>
    <dl className="facts"><div><dt>Tokens totales</dt><dd>{usage?.total_tokens == null ? 'Sin registro' : number(usage.total_tokens)}</dd></div>
      <div><dt>Costo de referencia</dt><dd>{cost == null ? 'Sin registro' : currency(cost, record.metering.currency)}</dd></div>
      <div><dt>Acreditación de versión</dt><dd>{label(receipt.version_evidence)}</dd></div>
      <div><dt>Conciliación</dt><dd>{reconciled == null ? 'Pendiente' : currency(reconciled, record.metering.currency)}</dd></div></dl>
    {expanded && <>
      <dl className="facts"><div><dt>Modelo devuelto</dt><dd>{receipt.returned_model ?? 'Sin registro'}</dd></div>
        <div><dt>Versión devuelta</dt><dd>{receipt.returned_version ?? 'Sin identificador de versión'}</dd></div>
        <div><dt>Entrada / salida</dt><dd>{usage?.input_tokens ?? '—'} / {usage?.output_tokens ?? '—'}</dd></div>
        <div><dt>Latencia</dt><dd>{receipt.latency_ms == null ? 'Sin registro' : `${number(receipt.latency_ms / 1000)} s`}</dd></div>
        <div><dt>Cargo observado</dt><dd>{actual == null ? 'Pendiente' : currency(actual, record.metering.currency)}</dd></div>
        <div><dt>Estado HTTP</dt><dd>{receipt.http_status ?? 'Sin registro'}</dd></div></dl>
      <details><summary>Recibo e identificadores</summary><div className="details-body">
        <p>Ejecución <code>{record.reserved_run_id}</code></p><p>Tarea <code>{task.id}</code> · v{task.version}</p>
        {receipt.response_sha256 && <p>SHA-256 de la respuesta <code>{receipt.response_sha256}</code></p>}
        <p>{date(receipt.sent_at, true)}</p></div></details>
      {(run || record.analytical_output) && <AnalyticalOutput run={(run ?? record.analytical_output)!} data={data} onInspect={onInspect} />}
    </>}
  </div>;
}

function AnalysisNotes({ title, items }: { title: string; items?: string[] }) {
  return !!items?.length && <details open><summary>{title}</summary>
    <ul className="details-body">{items.map((text, i) => <li key={i}>{text}</li>)}</ul></details>;
}

export function AnalyticalOutput({ run, data, onInspect }: { run: Run; data: ProjectData; onInspect: Inspect }) {
  const outcome = run.outcome;
  return <div className="analytical-output">
    <h3>Resultado de la operación</h3>
    <Badge value={runOrigin(run)} />
    {outcome?.state && <Badge value={outcome.state} />}
    {outcome?.justification && <p className="reading">{outcome.justification}</p>}
    {outcome?.consequences && <p>{outcome.consequences}</p>}
    <AnalysisNotes title="Limitaciones del resultado" items={outcome?.limitations} />
    {!!run.proposed_objects?.length && <details><summary>Objetos propuestos ({run.proposed_objects.length})</summary>
      <div className="details-body">{run.proposed_objects.map((item, index) => <section key={index}>
        <h4>{label(item.kind)}</h4><p className="reading">{item.text}</p>
        <AnalysisNotes title="Limitaciones de este objeto" items={item.limitations} />
        <ObjectReferences data={data} refs={item.refs} onInspect={onInspect} />
      </section>)}</div></details>}
    {!!run.proposed_knowledge_events?.length && <div className="proposals">{run.proposed_knowledge_events.map((item, index) => <section key={index}>
      <span className="eyebrow">Sugerencia de la salida {item.types?.join(' · ')}</span>
      <h4>{item.title}</h4><p className="reading">{item.argument ?? item.transformation}</p>
      {item.transformation && item.argument && <p>{item.transformation}</p>}
      <AnalysisNotes title="Limitaciones de esta sugerencia" items={item.limitations} />
      <ObjectReferences data={data} refs={item.refs} onInspect={onInspect} />
    </section>)}</div>}
    <AnalysisNotes title="Limitaciones generales" items={run.limitations} />
    <AnalysisNotes title="Acciones sugeridas por la operación" items={run.recommended_next_actions} />
    {[['Alternativas', run.alternatives], ['Incertidumbres', run.uncertainties]].map(([heading, items]) =>
      Array.isArray(items) && items.length > 0 && <details key={String(heading)}><summary>{heading}</summary>
        <ul className="details-body">{items.map((text, i) => <li key={i}>{text}</li>)}</ul></details>)}
    <ObjectReferences data={data} refs={run.source_refs ?? outcome?.refs} onInspect={onInspect} />
  </div>;
}

export function Dashboard({ data, experiment, onInspect, navigate, questionAction }: {
  data: ProjectData; experiment: Resource<Experiment>; onInspect: Inspect; navigate: (page: string) => void;
  questionAction?: ReactNode;
}) {
  const charter = latest(data.charters).at(-1);
  const question = (charter?.questions ?? []).map(ref => resolve(data, ref)).find(Boolean)
    ?? latest(data.objects).find(item => item.kind === 'question');
  const runCount = latest(data.runs).filter(row => runOrigin(row) === 'external_provider').length;
  const incorporated = latest(data.events).filter(row => row.state === 'incorporated').length;
  const canReview = data.role === 'owner' || data.role === 'reviewer';
  const cycle = lastCycle(data);
  const summary = cycle?.history?.at(-1);
  const cal = calibrationTask(data);
  return <div className="workspace-flow">
    <div className="page-title dashboard-title"><div><span className="eyebrow">Proyecto de investigación</span>
      <h1>{data.project.title}</h1>{data.project.subtitle && <p>{data.project.subtitle}</p>}</div>
      <div className="title-actions">{charter?.policy?.level && <Badge>{charter.policy.level}{charter.policy.level === 'AU1' ? ' · Supervisada' : ''}</Badge>}</div></div>
    <section className="question-card"><div className="question-head"><span><BookOpen size={17} aria-hidden="true" /> Pregunta de investigación</span>
      {question && <span className="version-tag">v{question.version}</span>}</div>
      <h2>{question?.text ?? 'Aún no hay una pregunta registrada'}</h2>
      {(questionAction || question) && <div className="question-actions">
        {questionAction}
        {question && <button className="question-link" onClick={() => onInspect(question)}>Examinar pregunta <ArrowRight size={16} aria-hidden="true" /></button>}
      </div>}
    </section>
    <section className="stats" aria-label="Indicadores del proyecto">
      <div className="stat"><span className="stat-icon"><Cpu size={18} aria-hidden="true" /></span><div><small>Inferencias externas</small><strong>{runCount}</strong></div></div>
      <div className="stat"><span className="stat-icon amber"><ScanEye size={18} aria-hidden="true" /></span><div><small>Bandeja de revisión</small>
        <strong>{canReview ? data.review_queue.length : '—'}</strong>{!canReview && <small>Acceso restringido</small>}</div></div>
      <div className="stat"><span className="stat-icon"><ShieldCheck size={18} aria-hidden="true" /></span><div><small>KnowledgeEvents incorporados</small><strong>{incorporated}</strong></div></div>
    </section>
    <Panel title="Frontera investigativa" action={<button className="text-button" onClick={() => navigate('orquestador')}>Ver ciclos <ArrowRight size={15} /></button>}>
      <Frontiers data={data} onInspect={onInspect} />
    </Panel>
    <div className="dashboard-bottom">
      <Panel title="Actividad reciente" action={<button className="text-button" onClick={() => navigate('historial')}>Historial <ArrowRight size={15} /></button>}>
        <ActivityList data={data} items={chronological(data.activity).slice(0, 4)} onInspect={onInspect} />
      </Panel>
      <Panel title="Estado del proyecto"><div className="state-block"><Activity aria-hidden="true" size={16} /><div><h3>Operativo</h3>
        {summary?.outcome ? <Badge value={summary.outcome.state} /> : cal ? <Badge value={cal.state} /> : <p>Sin ejecución observada</p>}</div></div>
        <div className="state-block"><CircleDot aria-hidden="true" size={16} /><div><h3>Epistemológico</h3>
          {cycle ? <Badge value={summary?.assessment?.decision ?? cycle.state} /> : <p>Sin ciclo registrado</p>}</div></div>
        {experiment.data && <div className="state-block"><FlaskConical aria-hidden="true" size={16} /><div><h3>{experiment.data.experiment}</h3>
          <Badge value={experiment.data.readiness} /></div></div>}
      </Panel>
    </div>
  </div>;
}

export function RecordsView({ page, data, onInspect, action }: {
  page: string; data: ProjectData; onInspect: Inspect; action?: ReactNode;
}) {
  const [query, setQuery] = useState('');
  const search = query.toLocaleLowerCase('es').trim();
  const filter = page === 'cuaderno' ? ['reflection', 'memo', 'observation', 'question'] : page === 'biblioteca'
    ? ['source', 'fragment'] : ['question', 'concept', 'hypothesis', 'claim', 'line', 'controversy'];
  const rows = chronological(latest(data.objects)).filter(item => filter.includes(item.kind)
    && `${item.text} ${label(item.kind)} ${item.bibliography?.title ?? ''}`.toLocaleLowerCase('es').includes(search));
  return <Panel title={page === 'biblioteca' ? 'Fuentes y pasajes' : page === 'cuaderno' ? 'Notas y preguntas' : 'Objetos y relaciones'} action={action}>
    <label className="filter-field">Filtrar objetos<input type="search" value={query} onChange={e => setQuery(e.target.value)} placeholder="Buscar por texto o tipo" /></label>
    {search && !rows.length ? <Empty title="Sin coincidencias">Prueba con otro término de búsqueda.</Empty>
      : <FocusList rows={rows} onInspect={onInspect} />}
  </Panel>;
}

export function Laboratory({ data, onInspect }: { data: ProjectData; onInspect: Inspect }) {
  const cases = chronological(latest(data.triangulations));
  const operations = chronological(latest(data.operations));
  return <div className="workspace-flow">
    <Panel title="Triangulaciones">{cases.length ? cases.map(item => <details className="view-detail" key={item.id}>
      <summary>{item.purpose} <Badge value={item.state} /></summary><div className="details-body"><p>{item.criteria}</p>
        <p>{item.modalities?.join(' · ')} · v{item.version}</p>
        <ObjectReferences data={data} refs={item.inputs?.map(input => input.ref)} onInspect={onInspect} />
        {item.results?.map((result, index) => <p key={index}><strong>{label(result.type)}.</strong> {result.description}</p>)}</div>
    </details>) : <Empty title="Sin triangulaciones registradas" />}</Panel>
    <Panel title="Operaciones versionadas">{operations.length ? operations.map(item => <details className="view-detail" key={item.id}>
      <summary>{item.definition} · {item.objective} <Badge value={item.state} /></summary><div className="details-body">
        <p>Versión {item.version} · {date(item.date)}</p>{item.origin && <Badge value={item.origin} />}
        <ObjectReferences data={data} refs={item.inputs} onInspect={onInspect} /></div>
    </details>) : <Empty title="Sin operaciones registradas" />}</Panel>
    <Panel title="Procesamiento determinista"><div className="panel-content"><Badge value="deterministic" />
      <p>{data.memberships.length ? `${latest(data.memberships).length} registros de pertenencia.` : 'Sin registros de pertenencia.'}
        {' '}{data.configurations.length ? `${latest(data.configurations).length} configuraciones registradas.` : 'Sin configuraciones registradas.'}</p></div></Panel>
  </div>;
}

export function Orchestrator({ data, onInspect }: { data: ProjectData; onInspect: Inspect }) {
  const cal = calibrationTask(data);
  const cycles = chronological(latest(data.cycles));
  const runs = chronological(latest(data.runs));
  const tasks = chronological(latest(data.tasks));
  return <div className="workspace-flow">
    <Panel title="Planes y ciclos">{cycles.length ? cycles.map(item => <details className="view-detail" key={item.id} open={item === cycles[0] || undefined}>
      <summary>{item.purpose ?? 'Ciclo adaptativo'} <Badge value={item.state} /></summary><div className="details-body">
        <p>Versión {item.version}{item.plan && ` · Plan v${item.plan.version}`}</p><p>{item.plan?.reason ?? item.reason}</p>
        {item.trigger && <RefButton data={data} reference={item.trigger} onInspect={onInspect} />}
        {!!item.plan?.candidates?.length && <ul className="plain-list">{item.plan.candidates.map(candidate => <li key={candidate.operation}>
          <strong>{candidate.operation}</strong> {candidate.objective ?? candidate.reason}
          {!!item.plan?.dependencies?.[candidate.operation]?.length && <small>Depende de {item.plan.dependencies[candidate.operation].join(', ')}</small>}
        </li>)}</ul>}</div></details>) : <Empty title="Sin ciclos registrados" />}</Panel>
    <Panel title="Calibración cognitiva">{cal ? <CalibrationCard data={data} task={cal} onInspect={onInspect} expanded /> :
      <Empty title="Sin inferencia de calibración registrada">La vista usa el recibo conservado en el proyecto.</Empty>}</Panel>
    <Panel title="Tareas registradas">{tasks.length ? <ul className="record-list">{tasks.map(task =>
      <li className="record-row" key={task.id}><span className="record-copy"><strong>{label(task.agent)}</strong>
        <small>Tarea · v{task.version}</small></span><Badge value={task.state} /></li>)}</ul> : <Empty title="Sin tareas registradas" />}</Panel>
    <Panel title="Ejecuciones registradas">{runs.length ? runs.map(run => <details className="view-detail" key={run.id}>
      <summary>{run.operation ?? run.agent_id ?? 'Ejecución'} <Badge value={runOrigin(run)} /></summary><div className="details-body">
        <p>{date(run.date, true)}{run.model ? ` · ${run.model}` : ''}</p><AnalyticalOutput run={run} data={data} onInspect={onInspect} /></div>
    </details>) : <Empty title="Sin ejecuciones registradas" />}</Panel>
  </div>;
}
