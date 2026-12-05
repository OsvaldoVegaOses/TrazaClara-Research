import { useId, useState } from 'react';
import type { FormEvent } from 'react';
import { ArrowUpRight, ShieldCheck } from 'lucide-react';
import { api, projectPath } from './api';
import type { Assessment, KnowledgeEvent, ProjectData, ReviewItem } from './api';
import { Badge, Empty, ErrorNotice, Panel, RefButton, label, latest, refKey } from './ui';
import { AnalyticalOutput } from './views';
import type { Inspect } from './views';

type Submit = { path: string; body: object };

function DecisionForm({ type, choices, unableToAccept = false, submit }: { type: 'operation' | 'event'; choices: string[];
  unableToAccept?: boolean; submit: (body: object) => Promise<void> }) {
  const [decision, setDecision] = useState('');
  const [adequacy, setAdequacy] = useState('');
  const [reasons, setReasons] = useState('');
  const [confirm, setConfirm] = useState(false);
  const [working, setWorking] = useState(false);
  const [failure, setFailure] = useState('');
  const fields = useId();
  const isEvent = type === 'event';
  async function save(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (working || !reasons.trim() || !decision || (isEvent ? decision === 'accept' && !confirm : !adequacy)) return;
    setWorking(true);
    setFailure('');
    try {
      await submit(isEvent ? { action: decision, reason: reasons.trim() }
        : { decision, adequacy, reasons: reasons.trim(), follow_up: [] });
    } catch (error) {
      setFailure(error instanceof Error ? error.message : 'No se pudo registrar la decisión.');
    } finally {
      setWorking(false);
    }
  }
  return <form className="decision-form" id={isEvent ? 'decision-evento' : 'decision-operacion'} onSubmit={save} tabIndex={-1}>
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
    {isEvent && decision === 'accept' && <label className="check"><input type="checkbox" checked={confirm} onChange={e => setConfirm(e.target.checked)} required />
      Confirmo la incorporación mediante decisión humana.</label>}
    {failure && <ErrorNotice>{failure}</ErrorNotice>}
    <button className="button primary" type="submit" disabled={working || (isEvent && decision === 'accept' && !confirm)}>
      <ShieldCheck size={17} aria-hidden="true" />{working ? 'Guardando…' : isEvent ? 'Registrar decisión del KnowledgeEvent' : 'Registrar evaluación de la operación'}
    </button>
  </form>;
}

function EventReview({ item, data, onInspect, send }: { item: KnowledgeEvent; data: ProjectData; onInspect: Inspect;
  send: (request: Submit) => Promise<void> }) {
  const actions = item.state === 'proposed' ? ['review', 'reject', 'reformulate', ...(item.mode === 'formal' ? [] : ['accept'])]
    : item.state === 'in_review' ? ['accept', 'reject', 'reformulate']
    : item.state === 'grounded' || item.state === 'contrasted' ? ['review'] : [];
  return <Panel title="Decisión sobre KnowledgeEvent"><div className="panel-content">
    <div className="badges"><Badge value={item.state} />{item.origin && <Badge value={item.origin} />}
      {item.simulation_in_foundation && item.origin !== 'simulation' && <Badge value="simulation">Incluye insumos simulados</Badge>}</div>
    <h3 className="reading">{item.title}</h3><p>{item.argument}</p>
    {item.transformation && <p className="reading">{item.transformation}</p>}
    {!!item.refs?.length && <div className="reference-list">{item.refs.map(ref => <RefButton key={refKey(ref)} data={data} reference={ref} onInspect={onInspect} />)}</div>}
    {actions.length ? <DecisionForm key={refKey(item)} type="event" choices={actions}
      submit={body => send({ path: projectPath(data.project.id, 'events', item.id, 'review'), body: { ...body, version: item.version } })} />
      : <p className="muted">Esta versión carece de una transición disponible en este espacio.</p>}
  </div></Panel>;
}

export function Review({ data, token, focus, select, refresh, onInspect }: { data: ProjectData; token: string;
  focus: string; select: (key: string) => void; refresh: () => void; onInspect: Inspect }) {
  const [success, setSuccess] = useState('');
  if (data.role !== 'owner' && data.role !== 'reviewer') return <Panel><Empty title="Permiso de revisión requerido">
    La bandeja está disponible para identidades propietarias y revisoras.</Empty></Panel>;
  const key = (item: Pick<ReviewItem, 'kind' | 'id'>) => `${item.kind}:${item.id}`;
  const active = data.review_queue.find(item => key(item) === focus) ?? data.review_queue[0];
  const cycle = active?.kind === 'cycle' ? latest(data.cycles).find(item => item.id === active.id) : undefined;
  const cycleHistory = cycle?.history?.at(-1);
  const runs = latest(data.runs);
  const run = active?.kind === 'run' ? runs.find(item => item.id === active.id)
    : cycleHistory?.outcome?.run ? runs.find(item => [item.id, item.run_id].includes(cycleHistory.outcome!.run!)) : undefined;
  const recorded: Assessment | undefined = cycleHistory?.assessment ?? run?.assessment;
  const canEvaluate = !recorded && (run || cycleHistory?.outcome);
  const itemEvent = active?.kind === 'event' ? latest(data.events).find(item => item.id === active.id) : undefined;
  const actualLink = active?.kind === 'link' ? latest(data.links).find(item => item.id === active.id) : undefined;
  const eventTitle = (item: ReviewItem) => latest(data.events).find(event => event.id === item.id)?.title;
  const title = (item: ReviewItem) => item.kind === 'cycle' ? 'Evaluar resultado del ciclo' : item.kind === 'run'
    ? 'Evaluar ejecución independiente' : item.kind === 'event' ? eventTitle(item) ?? 'Examinar propuesta' : 'Examinar relación';
  async function send(request: Submit) {
    setSuccess('');
    await api(token, request.path, { body: request.body });
    setSuccess('Decisión registrada en el proyecto.');
    refresh();
  }
  return <div className="workspace-flow">
    {success && <p className="success" role="status">{success}</p>}
    <Panel title="Bandeja de revisión">{!data.review_queue.length ? <Empty title="Sin revisiones en bandeja" /> :
      <ul className="record-list">{data.review_queue.map(item => <li key={key(item)}>
        <button className={`record-row ${active === item ? 'record-current' : ''}`} onClick={() => select(key(item))}
          aria-current={active === item ? 'true' : undefined}>
          <span className="record-copy"><strong>{title(item)}</strong><small>{label(item.kind)} · v{item.version}</small></span>
          <Badge value={item.state} /><ArrowUpRight aria-hidden="true" size={17} />
        </button></li>)}</ul>}</Panel>
    {active && (active.kind === 'run' || active.kind === 'cycle') && <Panel title="Evaluación de la operación" action={canEvaluate &&
      <button className="text-button" onClick={() => document.getElementById('decision-operacion')?.focus()}>Ir a la decisión <ArrowUpRight size={15} aria-hidden="true" /></button>}><div className="panel-content">
      <p>{active.rationale}</p>
      {run && <AnalyticalOutput run={run} data={data} onInspect={onInspect} />}
      {!!active.targets?.length && <div className="reference-list">{active.targets.map(ref =>
        <RefButton key={refKey(ref)} data={data} reference={ref} onInspect={onInspect} />)}</div>}
      {recorded ? <div className="recorded"><Badge value={recorded.decision} /><p>{recorded.reasons}</p><small>{recorded.reviewer}</small></div>
        : canEvaluate && <DecisionForm key={`${key(active)}@${active.version}`} type="operation"
          choices={['accept_result', 'reject_result', 'request_follow_up']} unableToAccept={cycleHistory?.outcome != null &&
            (cycleHistory.outcome.state !== 'completed' || cycleHistory.outcome.execution_origin === 'transport_test')}
          submit={body => send({ path: active.kind === 'cycle' ? projectPath(data.project.id, 'cycles', active.id, 'evaluate')
            : projectPath(data.project.id, 'runs', active.id, 'review'), body: { ...body, version: active.version } })} />}
    </div></Panel>}
    {itemEvent && <EventReview item={itemEvent} data={data} onInspect={onInspect} send={send} />}
    {actualLink && <Panel title="Relación epistemológica"><div className="panel-content"><Badge value={actualLink.state} />
      <p>{actualLink.evidence?.justification ?? active?.rationale}</p><div className="reference-list">
        <RefButton data={data} reference={actualLink.left} onInspect={onInspect} />
        <RefButton data={data} reference={actualLink.right} onInspect={onInspect} /></div></div></Panel>}
  </div>;
}
