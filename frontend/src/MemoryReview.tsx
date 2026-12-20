import { useRef, useState } from 'react';
import type { FormEvent } from 'react';
import { api, ApiError, projectPath } from './api';
import type { ProjectData, Ref, Row } from './api';
import { Badge, ErrorNotice, Panel, RefButton, clipped, date, label, refKey, resolve } from './ui';
import { useResource } from './useResource';

const paths = ['material', 'psychosocial'] as const;
const titles = { material: 'Vía material', psychosocial: 'Vía psicosocial' };
const origins = {
  request: 'Solicitud enviada', prior: 'Memoria previa al envío', same_publication: 'Otra sección de la misma publicación',
  later: 'Literatura revisada después', interpretation: 'Interpretación propia posterior',
  rereading: 'Relectura de material enviado', instructions: 'Instrucciones de la solicitud', missing: 'Vacío sin referencia',
};
const functions = {
  conceptual: 'Fundamento conceptual', empirical: 'Observación empírica', counterevidence: 'Contraevidencia',
  dependency: 'Dependencia documental', gap: 'Vacío',
};
const fields = {
  judgment: 'Juicio actual', objection: 'Objeción o límite', reason: 'Motivo del juicio, cambio o estabilidad',
  next_action: 'Acción siguiente',
};
const revisionReasons = { new_evidence: 'Nueva evidencia', rereading: 'Relectura', discussion: 'Discusión entre revisores' };
type Reason = keyof typeof revisionReasons;
type Match = { sent: Ref; start: number; end: number };
type Comparison = { kind: 'contained' | 'partial'; matches: Match[] };
type SourceInfo = { text_origin?: string; locator?: string; overlap?: Comparison; publication?: boolean };
type Candidate = Ref & SourceInfo & { origins: (keyof typeof origins)[] };
type Support = { origin: 'project' | 'request'; ref: Ref; locator?: string; overlap?: Comparison; added_context?: string };
type Ground = SourceInfo & {
  added_context?: string; support?: Support;
  origin: keyof typeof origins | ''; function: keyof typeof functions | ''; ref: Ref | null;
  identified: string; explanation: string;
};
type Pathway = Record<keyof typeof fields, string> & { grounds: Ground[]; previous_judgment?: string; revision_reasons?: Reason[] };
type Draft = Record<typeof paths[number], Pathway> & { interpretation: string; version: number; elapsed_seconds?: number };
type Reading = Draft & Row;
type RecordInput = Ref & { text: string; locator?: string; doi?: string; role?: string; publication_version?: string };
type Packet = {
  eligible?: string[]; pair?: { id: string; participant: boolean; pending: boolean };
  actor: string; reviews: Reading[]; instructions: string; candidates: Candidate[];
  anchor: { run_id: string; file: string; pointer: string; start: number; end: number; sha256: string;
    text: string; sent_at: string; request_sha256: string };
  hypothesis: { text: string; refs: Ref[]; limitations: string[] };
  request: { objective: string; records: RecordInput[] };
};
type Context = { data: ProjectData; packet: Packet; onInspect: (ref: Ref) => void };

const blankGround = (): Ground => ({ origin: '', function: '', ref: null, identified: '', explanation: '' });
const blankPath = (): Pathway => ({ judgment: '', objection: '', reason: '', next_action: '', grounds: [blankGround()] });
const options = (values: Record<string, string>) => Object.entries(values).map(([key, title]) =>
  <option value={key} key={key}>{title}</option>);

function Archive({ packet }: { packet: Packet }) {
  const { anchor, hypothesis, request } = packet;
  return <>
    <p>¿Qué parte de la hipótesis sobre la previsibilidad de los pagos sigue siendo defendible al recuperar antecedentes omitidos?</p>
    <blockquote>{anchor.text}</blockquote>
    <p className="source-note">Ejemplo archivado de TCE-CAL-001 · Inferencia externa del 5 de diciembre de 2026.
      La lectura se guarda en el proyecto activo y queda separada de la evaluación de la operación.</p>
    <details><summary>Hipótesis completa y procedencia</summary>
      <div className="reading">
        <p>{hypothesis.text}</p>
        {hypothesis.limitations.map(text => <p key={text}>{text}</p>)}
        <p>La referencia corresponde a la hipótesis completa. El respaldo de cada frase requiere revisión.</p>
        {hypothesis.refs.map(ref => <code key={refKey(ref)}>{ref.id} · v{ref.version}</code>)}
        <small>Ejecución {anchor.run_id} · {anchor.file} · {anchor.pointer} · [{anchor.start}, {anchor.end}) en puntos de código Unicode</small>
        <small>SHA-256 de la salida · {anchor.sha256}</small>
      </div>
    </details>
    <details><summary>Solicitud enviada · {request.records.length} registros</summary>
      <details><summary>Instrucciones literales de OP01</summary>
        <p className="literal">{packet.instructions}</p>
        <small>Para citarlas elige «Instrucciones de la solicitud» como origen.</small>
      </details>
      <p><strong>Objetivo</strong> · {request.objective}</p>
      <small>SHA-256 de la solicitud · {anchor.request_sha256}</small>
      {request.records.map(row => <div key={refKey(row)} className="reading">
        <strong>{row.role ?? 'Pregunta'} · v{row.version}</strong>
        <p>{row.text}</p>
        {row.doi && <small>{row.doi} · {row.publication_version} · {row.locator}</small>}
        <small>{row.id}</small>
      </div>)}
      <p className="source-note">Estos pasajes documentan el envío histórico. Para reutilizarlos hay que verificar sus fuentes.</p>
    </details>
  </>;
}

function ComparisonView({ text, comparison, packet }: { text: string; comparison: Comparison; packet: Packet }) {
  const chars = Array.from(text);
  let end = 0;
  const parts = [...comparison.matches].sort((a, b) => a.start - b.start).map(match => {
    const start = Math.max(end, match.start);
    if (match.end <= start) return null;
    const prefix = chars.slice(end, start).join('');
    end = match.end;
    return <span key={start}>{prefix}<mark>{chars.slice(start, end).join('')}</mark></span>;
  });
  return <div className="comparison">
    <strong>{comparison.kind === 'contained' ? 'Este texto ya estaba en el envío' : 'Coincidencia parcial con el envío'}</strong>
    <p>Pasaje seleccionado · El resaltado indica el texto compartido.</p>
    <p className="literal">{parts}{chars.slice(end).join('')}</p>
    {packet.request.records.filter(row => comparison.matches.some(m => refKey(m.sent) === refKey(row))).map(row =>
      <div key={refKey(row)}><strong>Pasaje enviado · v{row.version}</strong>
        <p className="literal">{row.text}</p><small>{row.doi} · {row.locator}</small></div>)}
  </div>;
}

function Citation({ citation, data, packet, onInspect }: Context & { citation: Ground | Support }) {
  const ref = citation.ref;
  if (citation.origin === 'instructions') return <div className="source-note">
    <p className="literal">{packet.instructions}</p><small>/instructions · SHA-256 {packet.anchor.request_sha256}</small>
  </div>;
  if (!ref) return null;
  if (citation.origin === 'request') {
    const record = packet.request.records.find(row => refKey(row) === refKey(ref));
    return record && <div className="source-note"><p>{record.text}</p>
      <small>Solicitud archivada · v{record.version} · {record.id} {record.locator}</small></div>;
  }
  const row = resolve(data, ref);
  const status = data.documentary_status?.find(item => refKey(item) === refKey(ref));
  const info = packet.candidates.find(item => refKey(item) === refKey(ref));
  const comparison = citation.overlap ?? info?.overlap;
  return <div>
    <RefButton reference={ref} data={data} onInspect={onInspect} />
    {(citation.locator || info?.locator) && <p className="source-note">Localizador · {citation.locator || info?.locator}</p>}
    {info?.text_origin && <Badge value={info.text_origin} />}
    <Badge value={ref.provenance ?? status?.provenance ?? row?.provenance} />
    {comparison && row && <ComparisonView packet={packet} comparison={comparison} text={row.text} />}
    {(ref.simulation || row?.simulation_in_foundation || row?.proposed_origin === 'simulation') && <Badge value="simulation" />}
  </div>;
}

function GroundEditor({ context, ground, index, change, remove }: {
  context: Context; ground: Ground; index: number; change: (value: Ground) => void; remove?: () => void;
}) {
  const { data, packet } = context;
  const { origin } = ground;
  const records = packet.request.records;
  const candidates = new Map(packet.candidates.map(item => [refKey(item), item]));
  const choices: RecordInput[] = origin === 'request' ? records :
    data.objects.filter(item => origin && candidates.get(refKey(item))?.origins.includes(origin));
  const selected = origin !== 'request' && ground.ref ? candidates.get(refKey(ground.ref)) : undefined;
  const support = ground.support;
  const mainPassage = origin === 'request' ? records.some(row => row.doi && ground.ref && refKey(row) === refKey(ground.ref)) :
    selected?.publication;
  const supportChoices = [
    ...records.filter(row => row.doi).map(row => ({ origin: 'request' as const, row })),
    ...data.objects.filter(row => candidates.get(refKey(row))?.publication).map(row => ({ origin: 'project' as const, row })),
  ];
  const supportKey = (support: Support) => support.origin + ':' + refKey(support.ref);
  return <fieldset className="follow-up"><legend>Antecedente {index + 1}</legend>
    <label>Origen<select required value={origin} onChange={e => {
      const value = e.target.value as Ground['origin'];
      change({ ...blankGround(), identified: ground.identified, explanation: ground.explanation,
        origin: value, function: value === 'missing' ? 'gap' : '' });
    }}><option value="">Selecciona el origen</option>{options(origins)}</select></label>
    {origin === 'instructions' && <Citation {...context} citation={ground} />}
    {origin && origin !== 'missing' && origin !== 'instructions' && <>
      <label>Registro y versión<select required value={ground.ref ? refKey(ground.ref) : ''} onChange={e => {
        const row = choices.find(item => refKey(item) === e.target.value);
        change({ ...blankGround(), identified: ground.identified, explanation: ground.explanation, origin,
          function: ground.function, ref: row ? { id: row.id, version: row.version } : null });
      }}>
        <option value="">{choices.length ? 'Selecciona un registro' : 'Sin registros disponibles'}</option>
        {choices.map(row => <option key={refKey(row)} value={refKey(row)}>
          {row.role ?? label(row.kind ?? 'question')} · v{row.version} · {clipped(row.text, 75)}
        </option>)}
      </select></label>
      {origin === 'same_publication' && <p className="source-note">El DOI del pasaje debe coincidir con una de las publicaciones enviadas.</p>}
      {ground.ref && !choices.some(row => refKey(row) === refKey(ground.ref!)) &&
        <p role="alert">La clasificación anterior requiere revisión. Selecciona el origen y el registro correspondientes.</p>}
      <Citation {...context} citation={ground} />
      {selected?.overlap?.kind === 'partial' && <label>Qué agrega el contexto adicional
        <textarea required value={ground.added_context ?? ''} onChange={e => change({ ...ground, added_context: e.target.value })} />
      </label>}
    </>}
    <label>Función<select required disabled={origin === 'missing'} value={ground.function}
      onChange={e => change({ ...ground, support: undefined, function: e.target.value as Ground['function'] })}>
      <option value="">Selecciona la función</option>{options(functions)}</select></label>
    {ground.function === 'empirical' && !mainPassage && <>
      <label>Pasaje que sustenta la observación<select required value={ground.support ? supportKey(ground.support) : ''}
        onChange={e => {
          const choice = supportChoices.find(item => supportKey({ origin: item.origin, ref: item.row }) === e.target.value);
          change({ ...ground, support: choice && { origin: choice.origin, ref: { id: choice.row.id, version: choice.row.version } } });
        }}>
        <option value="">Enlaza un pasaje de publicación</option>
        {supportChoices.map(({ origin, row }) => {
          const key = supportKey({ origin, ref: row });
          return <option key={key} value={key}>{origin === 'request' ? 'Enviado' : 'Proyecto'} · v{row.version} · {clipped(row.text, 75)}</option>;
        })}
      </select></label>
      {support && <Citation {...context} citation={support} />}
      {support?.origin === 'project' && candidates.get(refKey(support.ref))?.overlap?.kind === 'partial' &&
        <label>Qué agrega el contexto del pasaje de respaldo<textarea required value={support.added_context ?? ''}
          onChange={e => change({ ...ground, support: { ...support, added_context: e.target.value } })} /></label>}
      <p className="source-note">La cita identifica el pasaje. La verificación de la fuente y el juicio de respaldo siguen pendientes de revisión.</p>
    </>}
    <label>Fecha de identificación<input required type="date" value={ground.identified}
      onChange={e => change({ ...ground, identified: e.target.value })} /></label>
    <label>Qué aporta o qué falta<textarea required value={ground.explanation}
      onChange={e => change({ ...ground, explanation: e.target.value })} /></label>
    {remove && <button type="button" className="text-button" onClick={remove}>Quitar antecedente {index + 1}</button>}
  </fieldset>;
}

function ReadingDetail({ item, context }: { item: Reading; context: Context }) {
  return <div className="reading">
    {item.elapsed_seconds && <p>Primera lectura independiente · {item.elapsed_seconds} segundos declarados</p>}
    <p><strong>Interpretación</strong> · {item.interpretation}</p>
    {paths.map(path => <section key={path} className="reading">
      <h3>{titles[path]}</h3>
      {item[path].grounds.map((ground, index) => <div key={index} className="reading">
        <strong>{ground.origin && origins[ground.origin]} · {ground.function && functions[ground.function]} · {ground.identified}</strong>
        <Citation {...context} citation={ground} />
        {ground.added_context && <p><strong>Contexto adicional</strong> · {ground.added_context}</p>}
        {ground.support && <><strong>Pasaje de respaldo</strong><Citation {...context} citation={ground.support} /></>}
        {ground.support?.added_context && <p>Contexto del respaldo · {ground.support.added_context}</p>}
        <p>{ground.explanation}</p>
      </div>)}
      {item[path].previous_judgment && <p>Juicio anterior · {item[path].previous_judgment}</p>}
      {!!item[path].revision_reasons?.length && <p>Motivos · {item[path].revision_reasons.map(value => revisionReasons[value]).join(' · ')}</p>}
      {(Object.keys(fields) as (keyof typeof fields)[]).map(key =>
        <p key={key}><strong>{fields[key]}</strong> · {item[path][key]}</p>)}
    </section>)}
  </div>;
}

export function MemoryReview({ data, token, revision, refresh, onInspect }: {
  data: ProjectData; token: string; revision: number; refresh: () => void; onInspect: (ref: Ref) => void;
}) {
  const path = projectPath(data.project.id, 'memory', 'op01');
  const resource = useResource<Packet>(token, path, revision);
  const packet = resource.data;
  const [draft, setDraft] = useState<Draft>();
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');
  const lock = useRef(false);
  if (!packet) return resource.error ? <ErrorNotice retry={refresh}>{resource.error}</ErrorNotice> :
    <p role="status">Comprobando el archivo de OP01…</p>;
  const context = { data, packet, onInspect };
  const history = [...packet.reviews].reverse();
  const mine = history.find(row => row.actor === packet.actor);
  const independent = packet.pair?.pending;
  const waiting = independent && (!packet.pair?.participant || !!mine);
  const stale = draft && draft.version !== (mine?.version ?? 0);
  const blocked = resource.loading || !!resource.error || saving;
  async function prepare(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (blocked || lock.current) return;
    const readers = new FormData(event.currentTarget).getAll('reader');
    lock.current = true;
    setSaving(true);
    setError('');
    try {
      await api(token, path + '/pair', { body: { readers } });
      refresh();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'No se pudo preparar la práctica.');
      if (err instanceof ApiError && err.status === 409) refresh();
    } finally {
      lock.current = false;
      setSaving(false);
    }
  }
  async function save(event: FormEvent) {
    event.preventDefault();
    if (!draft || !packet || blocked || stale || lock.current) return;
    lock.current = true;
    setSaving(true);
    setError('');
    try {
      const item = await api<Reading>(token, path, { body: { ...draft, sha256: packet.anchor.sha256, pair_id: packet.pair?.id } });
      setSuccess(`Ficha provisional guardada · v${item.version} · ${item.actor}`);
      setDraft(undefined);
      refresh();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'No se pudo guardar la ficha.');
      if (err instanceof ApiError && [403, 404, 409].includes(err.status)) refresh();
    } finally {
      lock.current = false;
      setSaving(false);
    }
  }
  return <Panel title="Prueba de memoria · OP01" className="memory-review">
    <div className="panel-content">
      <Archive packet={packet} />
      {!draft && packet.eligible && packet.eligible.length >= 2 && <details>
        <summary>Preparar práctica con dos personas</summary>
        <form className="decision-form" onSubmit={prepare}>
          <p>Esta opción fija los registros disponibles para las dos primeras lecturas. Cada participante guarda una cita y su tiempo.
            Las fichas se comparten con quienes tienen permiso de revisión cuando ambas personas terminan.</p>
          <p>La pareja queda fija en este proyecto. Para continuar con historial compartido desde el inicio, crea la ficha directamente.</p>
          {[1, 2].map(index => <label key={index}>Participante {index}
            <select name="reader" required defaultValue=""><option value="">Selecciona una persona</option>
              {packet.eligible!.map(reader => <option key={reader} value={reader}>{reader}</option>)}</select></label>)}
          <button type="submit" className="button" disabled={blocked}>Iniciar práctica en pareja</button>
        </form>
      </details>}
      {packet.pair && <p className="source-note">{independent
        ? 'Práctica independiente. El historial se compartirá al recibir las dos primeras lecturas. Actualiza los datos para consultar el avance.'
        : 'Práctica completada. Las dos primeras lecturas se conservan en el historial compartido.'}</p>}
      {resource.error && <ErrorNotice retry={refresh}>{resource.error}</ErrorNotice>}
      {!draft && error && <ErrorNotice>{error}</ErrorNotice>}
      {success && <p role="status" className="success">{success}</p>}
      {waiting ? <p>En espera de las lecturas iniciales.</p> : !draft ? <button type="button" className="button" disabled={blocked} onClick={() => {
        setSuccess('');
        setError('');
        setDraft(mine ? { version: mine.version, interpretation: mine.interpretation,
          material: { ...mine.material, revision_reasons: [] }, psychosocial: { ...mine.psychosocial, revision_reasons: [] } } :
          { version: 0, interpretation: '', material: blankPath(), psychosocial: blankPath() });
      }}>{mine ? 'Revisar mi ficha' : 'Crear ficha provisional'}</button> :
        <form className="decision-form" onSubmit={save}>
          <h3>Lectura de {packet.actor} · {data.project.title}</h3>
          <p>Registra tu interpretación y justifica cada vía. Puedes señalar vacíos. Las funciones son juicios provisionales del revisor.</p>
          <label>Mi interpretación<textarea required disabled={saving} value={draft.interpretation}
            onChange={e => setDraft({ ...draft, interpretation: e.target.value })} /></label>
          {paths.map(key => {
            const part = draft[key];
            const reasons = part.revision_reasons ?? [];
            const change = (values: Partial<Pathway>) => setDraft({ ...draft, [key]: { ...part, ...values } });
            return <fieldset key={key} className="follow-up" disabled={saving}><legend>{titles[key]}</legend>
              {mine && <p>Juicio vigente · {mine[key].judgment}</p>}
              {mine && <fieldset className="follow-up"><legend>Qué motivó esta revisión</legend>
                {(Object.keys(revisionReasons) as Reason[]).map(reason =>
                  <label className="check" key={reason}><input type="checkbox" checked={reasons.includes(reason)}
                    onChange={e => change({ revision_reasons: e.target.checked ? [...reasons, reason] : reasons.filter(r => r !== reason) })} />
                    {revisionReasons[reason]}</label>)}
              </fieldset>}
              {part.grounds.map((ground, index) => <GroundEditor key={index} context={context} ground={ground} index={index}
                change={value => change({ grounds: part.grounds.map((row, i) => i === index ? value : row) })}
                remove={part.grounds.length > 1 ? () => change({ grounds: part.grounds.filter((_, i) => i !== index) }) : undefined} />)}
              <button type="button" className="button" onClick={() => change({ grounds: [...part.grounds, blankGround()] })}>Añadir antecedente</button>
              {(Object.keys(fields) as (keyof typeof fields)[]).map(field =>
                <label key={field}>{fields[field]}<textarea required value={part[field]}
                  onChange={e => change({ [field]: e.target.value })} /></label>)}
            </fieldset>;
          })}
          {independent && <label>Tiempo de lectura en segundos<input required type="number" min="1" step="1"
            disabled={saving} value={draft.elapsed_seconds ?? ''} onChange={e => setDraft({ ...draft,
              elapsed_seconds: e.target.value ? Number(e.target.value) : undefined })} /></label>}
          {error && <ErrorNotice>{error}</ErrorNotice>}
          {stale && mine && <section className="reading">
            <h3>Revisa tu ficha vigente · v{mine.version}</h3>
            <ReadingDetail item={mine} context={context} />
            <button type="button" className="button" disabled={blocked} onClick={() => {
              setDraft({ ...draft, version: mine.version });
              setError('');
            }}>Conservar mi borrador sobre v{mine.version}</button>
          </section>}
          <button className="button primary" disabled={blocked || stale}>Guardar ficha provisional</button>
          <button type="button" className="text-button" disabled={saving}
            onClick={() => { setDraft(undefined); setError(''); }}>Descartar borrador</button>
        </form>}
      <h3>Historial de lecturas ({history.length})</h3>
      {history.map(item => <details key={refKey(item)}>
        <summary>{item.actor} · v{item.version} · {date(item.date, true)}</summary>
        <ReadingDetail item={item} context={context} />
      </details>)}
    </div>
  </Panel>;
}
