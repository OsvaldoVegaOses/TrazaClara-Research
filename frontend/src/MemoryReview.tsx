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
  later: 'Literatura revisada después', missing: 'Vacío sin referencia',
};
const functions = {
  conceptual: 'Fundamento conceptual', empirical: 'Observación empírica', counterevidence: 'Contraevidencia',
  dependency: 'Dependencia documental', gap: 'Vacío',
};
const fields = {
  judgment: 'Juicio actual', objection: 'Objeción o límite', reason: 'Motivo del juicio, cambio o estabilidad',
  next_action: 'Acción siguiente',
};
type Ground = {
  origin: keyof typeof origins | ''; function: keyof typeof functions | ''; ref: Ref | null;
  identified: string; explanation: string;
};
type Pathway = Record<keyof typeof fields, string> & { grounds: Ground[]; previous_judgment?: string };
type Draft = Record<typeof paths[number], Pathway> & { interpretation: string; version: number };
type Reading = Draft & Row;
type RecordInput = Ref & { text: string; locator?: string; doi?: string; role?: string; publication_version?: string };
type Packet = {
  actor: string; reviews: Reading[];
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
      <p>{request.objective}</p>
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

function Citation({ ground, data, packet, onInspect }: Context & { ground: Ground }) {
  const ref = ground.ref;
  if (!ref) return null;
  if (ground.origin === 'request') {
    const record = packet.request.records.find(row => refKey(row) === refKey(ref));
    return record && <div className="source-note"><p>{record.text}</p>
      <small>Solicitud archivada · v{record.version} · {record.id} {record.locator}</small></div>;
  }
  const row = resolve(data, ref);
  const status = data.documentary_status?.find(item => refKey(item) === refKey(ref));
  return <div>
    <RefButton reference={ref} data={data} onInspect={onInspect} />
    <Badge value={ref.provenance ?? status?.provenance ?? row?.provenance} />
    {(ref.simulation || row?.simulation_in_foundation || row?.proposed_origin === 'simulation') && <Badge value="simulation" />}
  </div>;
}

function GroundEditor({ context, ground, index, change, remove }: {
  context: Context; ground: Ground; index: number; change: (value: Ground) => void; remove?: () => void;
}) {
  const { data, packet } = context;
  const { origin } = ground;
  const records = packet.request.records;
  const choices: RecordInput[] = origin === 'request' ? records : data.objects.filter(item => {
    if (records.some(row => refKey(row) === refKey(item))) return false;
    if (origin === 'prior') return Date.parse(item.date) < Date.parse(packet.anchor.sent_at);
    if (origin === 'same_publication' && item.documentary) {
      const info = item.documentary;
      const document = data.documents.find(doc => doc.id === info.document && doc.version === info.version);
      const doi = document && (document.doi ?? resolve(data, document.source)?.bibliography?.doi);
      const status = data.documentary_status?.find(row => refKey(row) === refKey(item));
      return status?.text_origin === 'publication' && doi && records.some(row => row.doi?.toLowerCase() === doi.toLowerCase())
        && !records.some(row => row.text === item.text);
    }
    return origin === 'later' && ['source', 'fragment'].includes(item.kind);
  });
  return <fieldset className="follow-up"><legend>Antecedente {index + 1}</legend>
    <label>Origen<select required value={origin} onChange={e => {
      const value = e.target.value as Ground['origin'];
      change({ ...ground, origin: value, ref: null, function: value === 'missing' ? 'gap' : '' });
    }}><option value="">Selecciona el origen</option>{options(origins)}</select></label>
    {origin && origin !== 'missing' && <>
      <label>Registro y versión<select required value={ground.ref ? refKey(ground.ref) : ''} onChange={e => {
        const row = choices.find(item => refKey(item) === e.target.value);
        change({ ...ground, ref: row ? { id: row.id, version: row.version } : null });
      }}>
        <option value="">{choices.length ? 'Selecciona un registro' : 'Sin registros disponibles'}</option>
        {choices.map(row => <option key={refKey(row)} value={refKey(row)}>
          {row.role ?? label(row.kind ?? 'question')} · v{row.version} · {clipped(row.text, 75)}
        </option>)}
      </select></label>
      {origin === 'same_publication' && <p className="source-note">El DOI del pasaje debe coincidir con una de las publicaciones enviadas.</p>}
      <Citation {...context} ground={ground} />
    </>}
    <label>Función<select required disabled={origin === 'missing'} value={ground.function}
      onChange={e => change({ ...ground, function: e.target.value as Ground['function'] })}>
      <option value="">Selecciona la función</option>{options(functions)}</select></label>
    <label>Fecha de identificación<input required type="date" value={ground.identified}
      onChange={e => change({ ...ground, identified: e.target.value })} /></label>
    <label>Qué aporta o qué falta<textarea required value={ground.explanation}
      onChange={e => change({ ...ground, explanation: e.target.value })} /></label>
    {remove && <button type="button" className="text-button" onClick={remove}>Quitar antecedente {index + 1}</button>}
  </fieldset>;
}

function ReadingDetail({ item, context }: { item: Reading; context: Context }) {
  return <div className="reading">
    <p><strong>Interpretación</strong> · {item.interpretation}</p>
    {paths.map(path => <section key={path} className="reading">
      <h3>{titles[path]}</h3>
      {item[path].grounds.map((ground, index) => <div key={index} className="reading">
        <strong>{ground.origin && origins[ground.origin]} · {ground.function && functions[ground.function]} · {ground.identified}</strong>
        <Citation {...context} ground={ground} /><p>{ground.explanation}</p>
      </div>)}
      {item[path].previous_judgment && <p>Juicio anterior · {item[path].previous_judgment}</p>}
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
  const stale = draft && draft.version !== (mine?.version ?? 0);
  const blocked = resource.loading || !!resource.error || saving;
  async function save(event: FormEvent) {
    event.preventDefault();
    if (!draft || !packet || blocked || stale || lock.current) return;
    lock.current = true;
    setSaving(true);
    setError('');
    try {
      const item = await api<Reading>(token, path, { body: { ...draft, sha256: packet.anchor.sha256 } });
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
      {resource.error && <ErrorNotice retry={refresh}>{resource.error}</ErrorNotice>}
      {success && <p role="status" className="success">{success}</p>}
      {!draft ? <button type="button" className="button" disabled={blocked} onClick={() => {
        setSuccess('');
        setDraft(mine ? { version: mine.version, interpretation: mine.interpretation,
          material: mine.material, psychosocial: mine.psychosocial } :
          { version: 0, interpretation: '', material: blankPath(), psychosocial: blankPath() });
      }}>{mine ? 'Revisar mi ficha' : 'Crear ficha provisional'}</button> :
        <form className="decision-form" onSubmit={save}>
          <h3>Lectura de {packet.actor} · {data.project.title}</h3>
          <p>Registra tu interpretación y justifica cada vía. Puedes señalar vacíos. Las funciones son juicios provisionales del revisor.</p>
          <label>Mi interpretación<textarea required disabled={saving} value={draft.interpretation}
            onChange={e => setDraft({ ...draft, interpretation: e.target.value })} /></label>
          {paths.map(key => {
            const part = draft[key];
            const change = (values: Partial<Pathway>) => setDraft({ ...draft, [key]: { ...part, ...values } });
            return <fieldset key={key} className="follow-up" disabled={saving}><legend>{titles[key]}</legend>
              {mine && <p>Juicio vigente · {mine[key].judgment}</p>}
              {part.grounds.map((ground, index) => <GroundEditor key={index} context={context} ground={ground} index={index}
                change={value => change({ grounds: part.grounds.map((row, i) => i === index ? value : row) })}
                remove={part.grounds.length > 1 ? () => change({ grounds: part.grounds.filter((_, i) => i !== index) }) : undefined} />)}
              <button type="button" className="button" onClick={() => change({ grounds: [...part.grounds, blankGround()] })}>Añadir antecedente</button>
              {(Object.keys(fields) as (keyof typeof fields)[]).map(field =>
                <label key={field}>{fields[field]}<textarea required value={part[field]}
                  onChange={e => change({ [field]: e.target.value })} /></label>)}
            </fieldset>;
          })}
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
