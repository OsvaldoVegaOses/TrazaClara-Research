import { useEffect, useRef, useState } from 'react';
import { ArrowRight, PanelRight, ScanEye, X } from 'lucide-react';
import { documentPath, projectPath } from './api';
import type { Document, Lineage, ProjectData, Ref, ResearchObject } from './api';
import { Badge, Empty, ErrorNotice, ProvenanceLegend, RefButton, calibrationTask, date, label, latest, refKey, resolve } from './ui';
import { CalibrationCard, ExperimentCard } from './views';
import type { Experiment } from './api';
import type { Inspect, Resource } from './views';
import { useResource } from './useResource';
import { PassageFollowUp, SourceVerification } from './LibraryForms';

function safeLink(value?: string) {
  try {
    if (!value) return undefined;
    const url = new URL(value);
    if (!['https:', 'http:'].includes(url.protocol) || url.username || url.password) return undefined;
    return url.href;
  } catch { return undefined; }
}

export function Inspector({ data, token, selection, onInspect, close, revision, experiment, navigate, refresh, editQuestion }: {
  data: ProjectData; token: string; selection?: Ref; onInspect: Inspect; close: () => void;
  revision: number; experiment: Resource<Experiment>; navigate: (page: string) => void; refresh: () => void;
  editQuestion: (question: ResearchObject) => void;
}) {
  const heading = useRef<HTMLHeadingElement>(null);
  const [followUp, setFollowUp] = useState<'interpretation' | 'operation'>();
  const [verifying, setVerifying] = useState(false);
  const [saved, setSaved] = useState('');
  useEffect(() => {
    setFollowUp(undefined);
    setVerifying(false);
    setSaved('');
    if (selection) heading.current?.focus();
  }, [selection]);
  const lineage = useResource<Lineage>(token, selection ? projectPath(data.project.id, 'objects', selection.id, 'lineage') : undefined, revision);
  const row = selection ? resolve(data, selection) ?? lineage.data?.objects.find(item => refKey(item) === refKey(selection)) : undefined;
  const status = row ? data.object_status.find(item => refKey(item) === refKey(row)) : undefined;
  const version = row?.documentary;
  const document = useResource<Document>(token, version ? documentPath(data.project.id, version.document, version.version) : undefined, revision);
  const matching = document.data && document.data.id === version?.document && document.data.version === version?.version
    ? document.data : undefined;
  const consultedText = version?.location
    ? matching?.locations?.find(item => item.id === version.location)?.text : matching?.text;
  const operations = row?.documentary ? latest(data.operations).filter(item =>
    item.inputs?.some(input => refKey(input) === refKey(row))) : [];
  const canContribute = data.role === 'owner' || data.role === 'researcher';
  const cal = calibrationTask(data);
  const cycles = latest(data.cycles);
  const currentCase = data.review_queue.find(item => item.kind === 'cycle' && !cycles.find(cycle => cycle.id === item.id)?.history?.at(-1)?.assessment);
  const versions = row ? data.objects.filter(item => item.id === row.id).sort((a, b) => b.version - a.version) : [];
  const interpretation = row?.kind === 'memo' && row.classification?.level === 'analytical_interpretation';
  const documentaryStatus = row && data.documentary_status?.find(item => refKey(item) === refKey(row));
  const textOrigin = documentaryStatus?.text_origin ?? version?.text_origin ?? matching?.text_origin;
  const provenance = documentaryStatus?.provenance ?? row?.provenance;
  const sourceVersion = documentaryStatus?.source?.version;
  const sourceVerified = documentaryStatus?.source_verified ?? version?.source_verified;
  const links = row ? latest(data.links.filter(item => [item.left, item.right].some(ref => refKey(ref) === refKey(row)))) : [];
  const originalUrl = safeLink(matching?.url ?? row?.bibliography?.url);
  const knowledge = status?.event ? latest(data.events).find(item => item.id === status.event) : undefined;
  const decision = status?.incorporation_decision ? data.decisions.find(item => item.id === status.incorporation_decision) : undefined;
  return <aside className="inspector" aria-label="Inspector y contexto" onKeyDown={event => {
    if (selection && event.key === 'Escape') { event.stopPropagation(); close(); }
  }}>
    <div className="inspector-title"><div><PanelRight aria-hidden="true" size={19} />
      <h2 ref={heading} tabIndex={-1}>{selection ? 'Inspector de objetos' : 'Contexto del proyecto'}</h2></div>
      {selection && <button className="icon-button" aria-label="Cerrar inspector" onClick={close}><X size={19} /></button>}</div>
    {!selection ? <div className="inspector-flow">
      {cal && <section className="context-card"><h3>Primera inferencia</h3><CalibrationCard data={data} task={cal} onInspect={onInspect} />
        <button className="text-button context-link" onClick={() => navigate('orquestador')}>Ver resultado y recibo <ArrowRight size={15} /></button></section>}
      {currentCase && <section className="context-card next-review"><ScanEye aria-hidden="true" size={19} /><div>
        <h3>Decisión pendiente</h3><p>{currentCase.rationale}</p><button className="text-button" onClick={() => navigate('revision')}>Abrir bandeja <ArrowRight size={15} /></button></div></section>}
      {experiment.data && <section className="context-card"><h3>Reflexividad</h3><ExperimentCard role={data.role} experiment={experiment} />
        <button className="text-button context-link" onClick={() => navigate('reflexividad')}>Examinar experimento <ArrowRight size={15} /></button></section>}
      <ProvenanceLegend />
    </div> : <div className="inspector-flow">
      {!row ? lineage.loading ? <p role="status">Cargando versión…</p> : <Empty title="Versión no disponible">
        Referencia {selection.id} · v{selection.version}</Empty> : <>
        <section className="context-card inspected-object"><div className="badges"><Badge value={status?.status ?? row.state} />
          {status?.contested && <Badge value="proposed">Controvertido</Badge>}</div>
          <span className="eyebrow">{interpretation ? 'Interpretación del investigador' : label(row.kind)} · v{row.version}</span>
          <p className="reading object-text">{row.text}</p><small>{date(row.date)}{row.actor ? ` · ${row.actor}` : ''}</small>
          {versions.length > 1 && <label>Versión del objeto<select value={row.version} onChange={e => onInspect({ id: row.id, version: Number(e.target.value) })}>
            {versions.map(item => <option key={item.version} value={item.version}>Versión {item.version}{item === versions[0] ? ' · más reciente' : ''}</option>)}</select></label>}
          {canContribute && row.kind === 'question' && (versions[0]?.version === row.version && !row.knowledge_event
            ? <button className="button" type="button" aria-haspopup="dialog" onClick={() => editQuestion(row)}>Revisar pregunta</button>
            : versions[0] && versions[0].version > row.version && <button className="button" type="button"
              onClick={() => onInspect(versions[0])}>Abrir la pregunta vigente</button>)}
          <details><summary>Identificador</summary><p className="details-body"><code>{row.id}</code></p></details>
        </section>
        <section className="context-card"><h3>{row.kind === 'fragment' || row.kind === 'source' ? 'Procedencia documental' : 'Procedencia'}</h3>
          {provenance && <Badge value={provenance} />}
          {(row.proposed_origin === 'simulation' || row.simulation_in_foundation) && <Badge value="simulation" />}
          {row.verification && <p>{row.verification}</p>}
          {canContribute && row.kind === 'source' && row.provenance === 'external_pending'
            && !row.simulation_in_foundation && versions[0]?.version === row.version &&
            <button className="button" type="button" aria-haspopup="dialog" onClick={() => setVerifying(true)}>Verificar fuente</button>}
          {verifying && row.kind === 'source' && <SourceVerification token={token} project={data.project.id} source={row}
            onDismiss={() => setVerifying(false)} onSaved={record => { setVerifying(false); refresh(); onInspect(record); }} />}
          {row.bibliography?.doi && <p>DOI <code>{row.bibliography.doi}</code></p>}
          {version && <dl className="facts document-facts"><div><dt>Localizador</dt><dd>{version.locator}</dd></div>
            <div><dt>Nivel de acceso</dt><dd>{label(version.level)} · v{version.version}</dd></div>
            <div><dt>Autoría del contenido</dt><dd>{label(textOrigin ?? 'unclassified')}{version.text_author && ` · ${version.text_author}`}</dd></div>
            {version.literal_match && <div><dt>Cotejo</dt><dd>Coincide con el texto de la captura</dd></div>}
            {sourceVerified !== undefined && <div><dt>Fuente citada</dt><dd>
              {sourceVerified ? 'Verificada' : 'Pendiente de verificación'}{sourceVersion && ` · v${sourceVersion}`}</dd></div>}
            {version.consulted_by && <div><dt>Consulta registrada</dt><dd>{version.consulted_by}</dd></div>}</dl>}
          {version && documentaryStatus && provenance !== row.provenance &&
            <p className="muted">Procedencia inscrita en esta versión histórica: {label(row.provenance)}</p>}
          {version?.paraphrase && <div className="separate"><h4>Paráfrasis registrada</h4><p>{version.paraphrase}</p></div>}
          {document.error && <ErrorNotice>{document.error}</ErrorNotice>}
          {!!document.data && !matching && <ErrorNotice>La API devolvió otro documento o versión. Se conserva el localizador del pasaje.</ErrorNotice>}
          {matching && <dl className="facts">
            <div><dt>Documento</dt><dd>{matching.title ?? matching.locator} · v{matching.version}</dd></div>
            {(matching.rights || matching.license) && <div><dt>Condiciones de uso</dt><dd>{matching.rights ?? matching.license}</dd></div>}
          </dl>}
          {originalUrl && <a className="text-button" href={originalUrl} target="_blank" rel="noreferrer">Abrir publicación <ArrowRight aria-hidden="true" size={15} /></a>}
          {matching && consultedText && <details><summary>Texto capturado · v{matching.version}</summary>
            <p className="details-body captured-text">{consultedText}</p></details>}
          {version && canContribute && <div className="library-actions separate">
            <button className="button" type="button" aria-haspopup="dialog" onClick={() => setFollowUp('interpretation')}>Registrar interpretación</button>
            <button className="button" type="button" aria-haspopup="dialog" onClick={() => setFollowUp('operation')}>Proponer OP08</button>
          </div>}
          {saved && <p className="success" role="status">{saved}</p>}
          {!!operations.length && <div className="separate"><h4>Operaciones que citan este pasaje</h4><ul className="plain-list">
            {operations.map(item => <li key={refKey(item)}>{item.definition} · {item.objective} · v{item.version} <Badge value={item.state} /></li>)}
          </ul></div>}
          {followUp && version && canContribute && <PassageFollowUp token={token} project={data.project.id} passage={row}
            operation={followUp === 'operation'} onDismiss={() => setFollowUp(undefined)} onSaved={() => {
              setSaved(followUp === 'operation' ? 'Operación propuesta.' : 'Interpretación registrada en el Cuaderno.');
              setFollowUp(undefined);
              refresh();
            }} />}
          {knowledge && <div className="separate"><h4>KnowledgeEvent relacionado</h4><p>{knowledge.title} · v{knowledge.version}</p>
            <Badge value={knowledge.state} />{decision && <p>{decision.reason}</p>}</div>}
        </section>
        <section className="context-card"><h3>Referencias y relaciones</h3>
          {lineage.loading && <p className="muted" role="status">Consultando linaje…</p>}
          {lineage.error && <ErrorNotice>{lineage.error}</ErrorNotice>}
          {!row.refs.length && !links.length && <p className="muted">Sin referencias registradas para esta versión.</p>}
          {row.refs.map((ref, index) => <RefButton key={`${refKey(ref)}:${index}`} data={data} reference={ref} onInspect={onInspect} />)}
          {links.map(link => <div key={refKey(link)} className="separate"><small>{label(link.kind)} · v{link.version} · {label(link.state)}</small>
            {link.evidence?.justification && <p>{link.evidence.justification}</p>}
            <RefButton data={data} reference={refKey(link.left) === refKey(row) ? link.right : link.left} onInspect={onInspect} /></div>)}
        </section>
        {!!row.limitations?.length && <section className="context-card"><h3>Limitaciones</h3><ul className="plain-list">{row.limitations.map((item, i) => <li key={i}>{item}</li>)}</ul></section>}
      </>}
    </div>}
  </aside>;
}
