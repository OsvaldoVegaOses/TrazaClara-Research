import { useId, useRef, useState } from 'react';
import type { FormEvent } from 'react';
import { ArrowUpRight, ShieldCheck } from 'lucide-react';
import { ApiError, api, projectPath } from './api';
import type { Assessment, KnowledgeEvent, ProjectData, ReviewItem } from './api';
import { Badge, Empty, ErrorNotice, Panel, RefButton, label, latest, refKey } from './ui';
import { AnalyticalOutput } from './views';
import type { Inspect } from './views';

type Submit = { path: string; body: object };
const key = (item: Pick<ReviewItem, 'kind' | 'id'>) => `${item.kind}:${item.id}`;
const blockingStates = new Set(['proposed', 'grounded', 'contrasted', 'in_review']);

function DecisionForm({ type, choices, unableToAccept = false, submit, formId, suggestions = [], blocked }: {
  type: 'operation' | 'event'; choices: string[]; unableToAccept?: boolean; submit: (body: object) => Promise<void>;
  formId?: string; suggestions?: string[]; blocked: boolean;
}) {
  const [decision, setDecision] = useState('');
  const [adequacy, setAdequacy] = useState('');
  const [reasons, setReasons] = useState('');
  const [confirm, setConfirm] = useState(false);
  const [working, setWorking] = useState(false);
  const [failure, setFailure] = useState('');
  const [actions, setActions] = useState(() => suggestions.map((text, id) => ({ id, text, selected: false })));
  const nextAction = useRef(actions.length);
  const submitting = useRef(false);
  const fields = useId();
  const isEvent = type === 'event';
  const chosen = actions.filter(action => action.selected);
  function changeAction(id: number, change: { text?: string; selected?: boolean }) {
    setActions(current => current.map(action => action.id === id ? { ...action, ...change } : action));
  }
  async function save(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (submitting.current || blocked || !reasons.trim() || !decision || (isEvent ? decision === 'accept' && !confirm : !adequacy)) return;
    if (chosen.length > 100 || chosen.some(action => !action.text.trim())) {
      setFailure('Selecciona hasta 100 acciones y completa el texto de cada acción elegida.');
      return;
    }
    submitting.current = true;
    setWorking(true);
    setFailure('');
    try {
      await submit(isEvent ? { action: decision, reason: reasons.trim() }
        : { decision, adequacy, reasons: reasons.trim(), follow_up: chosen.map(action => action.text.trim()) });
    } catch (error) {
      if (!(error instanceof ApiError && error.status === 409)) {
        setFailure(error instanceof Error ? error.message : 'No se pudo registrar la decisión.');
      }
    } finally {
      submitting.current = false;
      setWorking(false);
    }
  }
  return <form className="decision-form" id={formId ?? fields} onSubmit={save} tabIndex={-1}>
    <p>{isEvent ? 'La decisión se aplica a esta versión del KnowledgeEvent.' :
      'La evaluación se aplica al resultado de la operación. Los KnowledgeEvents tienen su propia revisión.'}</p>
    <div className="form-field"><label htmlFor={`${fields}-decision`}>Decisión</label><select id={`${fields}-decision`} value={decision} onChange={e => { setDecision(e.target.value); setConfirm(false); }} required>
      <option value="">Seleccionar decisión</option>{choices.map(value =>
        <option key={value} value={value} disabled={value === 'accept_result' && unableToAccept}>{label(value)}</option>)}</select></div>
    {!isEvent && <div className="form-field"><label htmlFor={`${fields}-adequacy`}>Adecuación</label><select id={`${fields}-adequacy`} value={adequacy} onChange={e => setAdequacy(e.target.value)} required>
      <option value="">Seleccionar adecuación</option>{['adequate', 'limited', 'insufficient'].map(value =>
        <option key={value} value={value}>{label(value)}</option>)}</select></div>}
    <div className="form-field"><label htmlFor={`${fields}-reasons`}>Justificación</label><textarea id={`${fields}-reasons`}
      value={reasons} onChange={e => setReasons(e.target.value)} rows={4} maxLength={50000} required /></div>
    {!isEvent && <fieldset className="follow-up" disabled={working || blocked}>
      <legend>Acciones de seguimiento</legend>
      <p>Elige qué acciones dejar como notas de revisión.</p>
      {actions.map((action, index) => <div className="follow-up-action" key={action.id}>
        <label className="check"><input type="checkbox" checked={action.selected}
          onChange={e => changeAction(action.id, { selected: e.target.checked })} />Elegir acción {index + 1}</label>
        <label>Texto de la acción {index + 1}<textarea rows={2} maxLength={50000} required={action.selected}
          value={action.text} onChange={e => changeAction(action.id, { text: e.target.value })} /></label>
        <button type="button" className="text-button" onClick={() =>
          setActions(current => current.filter(item => item.id !== action.id))}>Quitar acción {index + 1}</button>
      </div>)}
      <button type="button" className="button" onClick={() => {
        const id = nextAction.current++;
        setActions(current => [...current, { id, text: '', selected: true }]);
      }}>Añadir acción</button>
    </fieldset>}
    {isEvent && decision === 'accept' && <label className="check"><input type="checkbox" checked={confirm} onChange={e => setConfirm(e.target.checked)} required />
      Confirmo la incorporación mediante decisión humana.</label>}
    {failure && <ErrorNotice>{failure}</ErrorNotice>}
    <button className="button primary" type="submit" disabled={working || blocked || (isEvent && decision === 'accept' && !confirm)}>
      <ShieldCheck size={17} aria-hidden="true" />{working ? 'Guardando…' : isEvent ? 'Registrar decisión del KnowledgeEvent' : 'Registrar evaluación de la operación'}
    </button>
  </form>;
}

function ReformulationForm({ item, blocked, submit }: {
  item: KnowledgeEvent; blocked: boolean; submit: (body: object) => Promise<void>;
}) {
  const [draft, setDraft] = useState<{ argument: string; transformation: string; reason: string }>();
  const [failure, setFailure] = useState('');
  const submitting = useRef(false);
  const available = item.state === 'reformulation';
  if (!available && !draft) return null;
  const values = draft ?? { argument: item.argument ?? '', transformation: item.transformation ?? '', reason: '' };
  async function save(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (submitting.current || !available || blocked || Object.values(values).some(value => !value.trim())) return;
    submitting.current = true;
    setFailure('');
    try {
      await submit({ action: 'resubmit', argument: values.argument.trim(), transformation: values.transformation.trim(),
        reason: values.reason.trim(), version: item.version });
      setDraft(undefined);
    } catch (error) {
      if (!(error instanceof ApiError && error.status === 409)) {
        setFailure(error instanceof Error ? error.message : 'No se pudo reenviar la propuesta.');
      }
    } finally {
      submitting.current = false;
    }
  }
  return <form className="decision-form" onSubmit={save}>
    {!available && <p>Se conservó el borrador. La versión vigente ya salió de reformulación.</p>}
    <label>Argumento reformulado<textarea value={values.argument} required rows={4} maxLength={50000}
      readOnly={!available} onChange={event => setDraft({ ...values, argument: event.target.value })} /></label>
    <label>Transformación reformulada<textarea value={values.transformation} required rows={3} maxLength={50000}
      readOnly={!available} onChange={event => setDraft({ ...values, transformation: event.target.value })} /></label>
    <label>Motivo del reenvío<textarea value={values.reason} required rows={3} maxLength={50000}
      readOnly={!available} onChange={event => setDraft({ ...values, reason: event.target.value })} /></label>
    {failure && <ErrorNotice>{failure}</ErrorNotice>}
    {available && <button className="button primary" type="submit" disabled={blocked}>Reenviar propuesta</button>}
  </form>;
}

function EventReview({ item, data, onInspect, send, blocked, anchor }: {
  item: KnowledgeEvent; data: ProjectData; onInspect: Inspect; send: (request: Submit) => Promise<void>;
  blocked: boolean; anchor?: string;
}) {
  const actions = item.state === 'proposed' ? ['review', 'reject', 'reformulate', ...(item.mode === 'formal' ? [] : ['accept'])]
    : item.state === 'in_review' ? ['accept', 'reject', 'reformulate']
    : item.state === 'grounded' || item.state === 'contrasted' ? ['review'] : [];
  const decision = data.decisions.find(row => row.id === item.decision);
  const decisionPath = projectPath(data.project.id, 'events', item.id, 'review');
  return <Panel title="Decisión sobre KnowledgeEvent"><div className="panel-content">
    <div className="badges"><Badge value={item.state} />{item.origin && <Badge value={item.origin} />}
      {item.simulation_in_foundation && item.origin !== 'simulation' && <Badge value="simulation">Incluye insumos simulados</Badge>}</div>
    <h3 className="reading" tabIndex={anchor ? -1 : undefined} id={anchor}>{item.title} · v{item.version}</h3><p>{item.argument}</p>
    {item.transformation && <p className="reading">{item.transformation}</p>}
    {decision && <div className="recorded"><strong>{label(decision.action)} · {decision.actor}</strong><p>{decision.reason}</p></div>}
    {!!item.refs?.length && <div className="reference-list">{item.refs.map(ref => <RefButton key={refKey(ref)} data={data} reference={ref} onInspect={onInspect} />)}</div>}
    {item.state !== 'reformulation' && !!actions.length && <DecisionForm key={refKey(item)} type="event" choices={actions} blocked={blocked}
      submit={body => send({ path: decisionPath, body: { ...body, version: item.version } })} />}
    <ReformulationForm item={item} blocked={blocked} submit={body => send({ path: decisionPath, body })} />
  </div></Panel>;
}

function RecordedAssessment({ assessment }: { assessment: Assessment }) {
  return <div className="recorded">
    <h3>Resultado evaluado</h3><div className="badges"><Badge value={assessment.decision} /><Badge value={assessment.adequacy} /></div>
    <p>{assessment.reasons}</p><p>Revisión de <strong>{assessment.reviewer}</strong></p>
    {!!assessment.follow_up?.length && <><h4>Acciones registradas</h4>
      <ol className="plain-list">{assessment.follow_up.map((text, index) => <li key={index}>{text}</li>)}</ol></>}
  </div>;
}

function CloseCycle({ blocked, submit }: { blocked: boolean; submit: (body: object) => Promise<void> }) {
  const submitting = useRef(false);
  const [working, setWorking] = useState(false);
  const [reason, setReason] = useState('');
  const [failure, setFailure] = useState('');
  async function save(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (submitting.current || blocked || !reason.trim()) return;
    submitting.current = true;
    setWorking(true);
    setFailure('');
    try { await submit({ action: 'stop', reason: reason.trim() }); }
    catch (error) {
      if (!(error instanceof ApiError && error.status === 409)) {
        setFailure(error instanceof Error ? error.message : 'No se pudo cerrar el ciclo.');
      }
    } finally {
      submitting.current = false;
      setWorking(false);
    }
  }
  return <form className="decision-form" onSubmit={save}>
    <label>Motivo del cierre<textarea required rows={3} maxLength={50000} value={reason}
      onChange={e => setReason(e.target.value)} /></label>
    {failure && <ErrorNotice>{failure}</ErrorNotice>}
    <button className="button primary" type="submit" disabled={blocked || working}>{working ? 'Cerrando…' : 'Cerrar ciclo'}</button>
  </form>;
}

export function Review({ data, token, focus, select, refresh, refreshing, onInspect }: { data: ProjectData; token: string;
  focus: string; select: (key: string) => void; refresh: () => void; refreshing: boolean; onInspect: Inspect }) {
  const [success, setSuccess] = useState('');
  const [conflict, setConflict] = useState('');
  const [sending, setSending] = useState(false);
  const submitting = useRef(false);
  const anchor = useId();
  if (data.role !== 'owner' && data.role !== 'reviewer') return <Panel><Empty title="Permiso de revisión requerido">
    La bandeja está disponible para identidades propietarias y revisoras.</Empty></Panel>;
  const cycles = latest(data.cycles);
  const runs = latest(data.runs);
  const events = latest(data.events);
  const queue = data.review_queue;
  const queued = new Set(queue.map(key));
  const groupedEvents = new Set(cycles.flatMap(cycle => cycle.history?.flatMap(entry => entry.outcome?.events ?? []) ?? []));
  const archived: ReviewItem[] = [
    ...cycles.filter(cycle => cycle.history?.some(item => item.assessment) ||
      (cycle.state === 'stopped' && cycle.history?.some(item => item.outcome))).map(cycle => ({
        kind: 'cycle' as const, id: cycle.id, version: cycle.version, priority: 1,
        rationale: cycle.reason ?? '', state: cycle.state ?? '',
      })),
    ...runs.filter(run => !run.cycle && run.assessment).map(run => ({
      kind: 'run' as const, id: run.id, version: run.version, priority: 2,
      rationale: run.outcome?.justification ?? '', state: 'reviewed',
    })),
    ...events.filter(event => !groupedEvents.has(event.id)
      && data.events.some(version => version.id === event.id && version.state === 'reformulation')).map(event => ({
        kind: 'event' as const, id: event.id, version: event.version, priority: 2,
        rationale: event.argument ?? '', state: event.state ?? '',
      })),
  ].filter(item => !queued.has(key(item)));
  const active = [...queue, ...archived].find(item => key(item) === focus) ?? queue[0] ?? archived[0];
  const cycle = active?.kind === 'cycle' ? cycles.find(item => item.id === active.id) : undefined;
  const cycleHistory = cycle?.history?.at(-1);
  const run = active?.kind === 'run' ? runs.find(item => item.id === active.id)
    : cycleHistory?.outcome?.run ? runs.find(item => [item.id, item.run_id].includes(cycleHistory.outcome!.run!)) : undefined;
  const recorded: Assessment | undefined = cycleHistory?.assessment ?? run?.assessment;
  const canEvaluate = !recorded && (cycle ? cycle.state === 'awaiting_human_review' && !!cycleHistory?.outcome : !!run);
  const itemEvent = active?.kind === 'event' ? events.find(item => item.id === active.id) : undefined;
  const actualLink = active?.kind === 'link' ? latest(data.links).find(item => item.id === active.id) : undefined;
  const proposals = cycle ? events.filter(item => cycleHistory?.outcome?.events?.includes(item.id) ||
    active?.proposals?.some(proposal => proposal.id === item.id)) : [];
  const pending = proposals.filter(item => item.state && blockingStates.has(item.state));
  const reformulating = proposals.filter(item => item.state === 'reformulation');
  const blocked = sending || refreshing || !!conflict;
  const title = (item: ReviewItem) => item.kind === 'cycle' ? item.state === 'stopped' ? 'Ciclo cerrado' : 'Revisar ciclo'
    : item.kind === 'run' ? item.state === 'reviewed' ? 'Ejecución independiente evaluada' : 'Evaluar ejecución independiente'
    : item.kind === 'event' ? events.find(event => event.id === item.id)?.title ?? 'Examinar propuesta' : 'Examinar relación';
  async function send(request: Submit) {
    if (submitting.current || blocked) return;
    submitting.current = true;
    setSending(true);
    setSuccess('');
    if (active) select(key(active));
    try {
      await api(token, request.path, { body: request.body });
      setSuccess('Decisión registrada en el proyecto.');
      refresh();
    } catch (error) {
      if (error instanceof ApiError && error.status === 409) {
        setConflict(error.message);
        refresh();
      }
      throw error;
    } finally {
      submitting.current = false;
      setSending(false);
    }
  }
  const list = (items: ReviewItem[]) => <ul className="record-list">{items.map(item => <li key={key(item)}>
    <button className={`record-row ${active === item ? 'record-current' : ''}`} onClick={() => select(key(item))}
      aria-current={active === item ? 'true' : undefined}>
      <span className="record-copy"><strong>{title(item)}</strong><small>{label(item.kind)} · v{item.version}</small></span>
      <Badge value={item.state} /><ArrowUpRight aria-hidden="true" size={17} />
    </button></li>)}</ul>;
  return <div className="workspace-flow">
    {success && <p className="success" role="status">{success}</p>}
    {conflict && <ErrorNotice>{conflict} Revisa los datos actualizados antes de volver a decidir.
      <button type="button" className="button" disabled={refreshing} onClick={() => setConflict('')}>Ya revisé la versión actual</button>
    </ErrorNotice>}
    <Panel title="Bandeja de revisión">{queue.length ? list(queue) : <Empty title="Sin revisiones en bandeja" />}</Panel>
    {!!archived.length && <Panel title="Evaluaciones y cierres anteriores">{list(archived)}</Panel>}
    {active && (active.kind === 'run' || active.kind === 'cycle') && <Panel title="Evaluación de la operación" action={canEvaluate &&
      <button className="text-button" onClick={() => document.getElementById(`${anchor}-operation`)?.focus()}>Ir a la decisión <ArrowUpRight size={15} aria-hidden="true" /></button>}><div className="panel-content">
      <p>{active.rationale}</p>
      {run && <AnalyticalOutput run={run} data={data} onInspect={onInspect} />}
      {!!active.targets?.length && <div className="reference-list">{active.targets.map(ref =>
        <RefButton key={refKey(ref)} data={data} reference={ref} onInspect={onInspect} />)}</div>}
      {recorded ? <RecordedAssessment assessment={recorded} />
        : canEvaluate && <DecisionForm key={key(active)} type="operation" formId={`${anchor}-operation`} blocked={blocked}
          suggestions={run?.recommended_next_actions}
          choices={['accept_result', 'reject_result', 'request_follow_up']} unableToAccept={cycleHistory?.outcome != null &&
            (cycleHistory.outcome.state !== 'completed' || cycleHistory.outcome.execution_origin === 'transport_test')}
          submit={body => send({ path: active.kind === 'cycle' ? projectPath(data.project.id, 'cycles', active.id, 'evaluate')
            : projectPath(data.project.id, 'runs', active.id, 'review'), body: { ...body, version: active.version } })} />}
    </div></Panel>}
    {cycle && <Panel title={cycle.state === 'stopped' ? 'Ciclo cerrado' : 'Cierre del ciclo'}><div className="panel-content">
      <Badge value={cycle.state} />
      {cycle.state === 'stopped' && cycle.decision && <p>{cycle.decision.reason} · {cycle.decision.actor}</p>}
      {cycle.state === 'awaiting_human_review' && !!reformulating.length && <p>
        Las propuestas en reformulación seguirán abiertas en la bandeja de revisión después del cierre.
      </p>}
      {cycle.state === 'awaiting_human_review' && (pending.length ? <>
        <p>Resuelve las propuestas pendientes antes de cerrar el ciclo.</p>
        <ul className="plain-list">{pending.map(item => <li key={item.id}><button className="text-button" type="button"
          onClick={() => document.getElementById(`${anchor}-event-${item.id}`)?.focus()}>Revisar {item.title} · v{item.version}</button></li>)}</ul>
      </> : recorded ? <CloseCycle key={cycle.id} blocked={blocked}
        submit={body => send({ path: projectPath(data.project.id, 'cycles', cycle.id, 'decide'),
          body: { ...body, version: cycle.version } })} /> : <p>Evalúa el resultado antes de cerrar el ciclo.</p>)}
    </div></Panel>}
    {proposals.map(item => <EventReview key={item.id} item={item} data={data} onInspect={onInspect} send={send} blocked={blocked}
      anchor={`${anchor}-event-${item.id}`} />)}
    {itemEvent && <EventReview key={itemEvent.id} item={itemEvent} data={data} onInspect={onInspect} send={send} blocked={blocked} />}
    {cycle?.history?.slice(0, -1).map((entry, index) => entry.assessment && <Panel key={index} title={`Evaluación de la operación ${index + 1}`}>
      <div className="panel-content"><RecordedAssessment assessment={entry.assessment} /></div>
    </Panel>)}
    {actualLink && <Panel title="Relación epistemológica"><div className="panel-content"><Badge value={actualLink.state} />
      <p>{actualLink.evidence?.justification ?? active?.rationale}</p><div className="reference-list">
        <RefButton data={data} reference={actualLink.left} onInspect={onInspect} />
        <RefButton data={data} reference={actualLink.right} onInspect={onInspect} /></div></div></Panel>}
  </div>;
}
