import type { ReactNode } from 'react';
import { ArrowUpRight, CircleAlert, CircleCheck, Clock3, Inbox, Layers3, LibraryBig, ScanEye, Workflow } from 'lucide-react';
import type { Activity, ProjectData, Ref, Row, Run, Task } from './api';

const labels: Record<string, string> = {
  question: 'Pregunta', line: 'Línea de investigación', reflection: 'Reflexión', source: 'Fuente', fragment: 'Pasaje',
  concept: 'Concepto', observation: 'Observación', hypothesis: 'Hipótesis', memo: 'Memo', claim: 'Afirmación',
  controversy: 'Controversia', task: 'Tarea', run: 'Ejecución', cycle: 'Ciclo adaptativo', event: 'KnowledgeEvent',
  link: 'Relación', owner: 'Propietario', reviewer: 'Revisor', researcher: 'Investigador',
  awaiting_human_review: 'Revisión humana pendiente', awaiting_review: 'Revisión pendiente',
  pending_review: 'Revisión pendiente', in_review: 'En revisión', reviewed: 'Revisado', completed: 'Completada',
  planned: 'Planificada', proposed: 'Propuesta', authorized: 'Autorizado', original: 'Registro original',
  exploratory: 'Exploratorio', incorporated: 'Incorporado', superseded: 'Superado', rejected: 'Rechazado',
  grounded: 'Fundamentado', contrasted: 'Contrastado', captured: 'Capturado', queued: 'En cola',
  reserved: 'Reservada', interrupted: 'Interrumpida', review_required: 'Requiere revisión',
  abstained: 'Abstención', stopped: 'Detenido', paused: 'Pausado', advance: 'Propuesta de avance',
  bibliography: 'Búsqueda documental', triangulation: 'Triangulación', analysis: 'Análisis',
  accept_result: 'Resultado aceptado', reject_result: 'Resultado rechazado', request_follow_up: 'Continuidad solicitada',
  review: 'Abrir revisión', accept: 'Incorporar conocimiento', reject: 'Rechazar propuesta', reformulate: 'Solicitar reformulación',
  reformulation: 'En reformulación', resubmit: 'Propuesta reenviada',
  external_verified: 'Fuente externa verificada', external_pending: 'Fuente externa por verificar', internal: 'Registro interno',
  full_text: 'Texto completo', abstract: 'Resumen', simulation: 'Simulación', deterministic: 'Procesamiento determinista',
  human_import: 'Captura manual', pubmed_central: 'PubMed Central', local_file: 'Archivo local',
  publication: 'Texto o resumen publicado', researcher_summary: 'Resumen del investigador', unclassified: 'Autoría por comprobar',
  transport_test: 'Prueba de transporte', external_provider: 'Inferencia externa', local_preflight: 'Verificación local',
  indirect: 'Indirecta', direct: 'Directa', indeterminate: 'Indeterminada', human: 'Procedencia humana',
  bibliographic_pilot: 'Revisión bibliográfica', valid_cognitive_output: 'Salida cognitiva válida',
  supports: 'Sustenta', contradicts: 'Contradice', derives_from: 'Deriva de', contextualizes: 'Contextualiza',
  operationalizes: 'Operacionaliza', refines: 'Refina', relates_to: 'Relaciona', valid: 'Vigente',
  per_repetition_authorization_required: 'Requiere autorización por repetición', adequate: 'Adecuado',
  limited: 'Limitado', insufficient: 'Insuficiente', contextual_specificity: 'Especificidad contextual',
  indeterminacy: 'Indeterminación', complementarity: 'Complementariedad', divergence: 'Divergencia',
};
const activityLabels: Record<string, string> = {
  'memory.paired': 'Práctica de lectura independiente preparada',
  'memory.reviewed': 'Lectura provisional de OP01 registrada',
  'project.created': 'Proyecto creado', 'evidence.updated': 'Evidencia actualizada',
  'evidence.linked': 'Relación registrada', 'evidence.relationship_proposed': 'Relación propuesta',
  'bibliography.pilot_loaded': 'Piloto bibliográfico registrado', 'bibliography.pilot_refined': 'Piloto bibliográfico ajustado',
  'triangulation.proposed': 'Triangulación propuesta', 'triangulation.completed': 'Contraste documentado',
  'adaptive_cycle.result_evaluated': 'Resultado evaluado', 'knowledge_event.reviewed': 'Revisión de conocimiento registrada',
  'knowledge_event.proposed': 'Avance epistemológico propuesto', 'source.registered': 'Fuente registrada',
  'source.fragmented': 'Pasaje registrado', 'object.recorded': 'Objeto registrado', 'document.passage_consulted': 'Pasaje consultado',
  'document.captured': 'Documento capturado', 'agent.completed': 'Operación completada',
  'epistemic_operation.proposed': 'Operación propuesta', 'cognitive.completed': 'Operación cognitiva completada',
};

export const label = (value?: string | null) => value ? labels[value] ?? value.replaceAll('_', ' ') : 'Sin registro';
export const activityLabel = (item: Activity) => activityLabels[item.kind] ?? item.kind.replace(/[._]/g, ' ');
export const number = (value: number) => new Intl.NumberFormat('es-CL').format(value);
export const currency = (micros: number, code = 'USD') => `${code} ${new Intl.NumberFormat('es-CL', {
  minimumFractionDigits: 2, maximumFractionDigits: 6,
}).format(micros / 1_000_000)}`;
export function date(value?: string, time = false) {
  const parsed = new Date(value ?? '');
  return Number.isNaN(parsed.valueOf()) ? 'Sin fecha' : new Intl.DateTimeFormat('es-CL', {
    day: '2-digit', month: 'short', year: 'numeric', ...(time ? { hour: '2-digit', minute: '2-digit' } : {}),
  }).format(parsed);
}
export const refKey = (ref: Ref) => `${ref.id}@${ref.version}`;
export function latest<T extends Ref>(rows: readonly T[]) {
  const values = new Map<string, T>();
  for (const row of rows) if ((values.get(row.id)?.version ?? 0) <= row.version) values.set(row.id, row);
  return [...values.values()];
}
export const chronological = <T extends Row>(rows: readonly T[]) => [...rows].sort((a, b) => b.date.localeCompare(a.date));
export const resolve = (data: ProjectData, ref: Ref) => data.objects.find(row => refKey(row) === refKey(ref));
export const clipped = (text: string, length = 125) => text.length <= length ? text : text.slice(0, length).trimEnd() + '…';
export const lastCycle = (data: ProjectData) => chronological(latest(data.cycles))[0];
export const calibrationTask = (data: ProjectData) => chronological(latest(data.tasks)).find(task =>
  task.calibration_evidence?.execution_origin === 'external_provider' && task.calibration_evidence.provider_delivery_established,
);
export const calibrationRun = (data: ProjectData, task: Task) => latest(data.runs).find(run =>
  run.run_id === task.calibration_evidence?.reserved_run_id || run.task_id === task.id,
);
export function runOrigin(run: Run) {
  if (run.execution_origin) return run.execution_origin;
  if (run.mode === 'simulation') return 'simulation';
  return undefined;
}

export function Brand() {
  return <div className="brand">
    <span className="brand-mark"><Layers3 aria-hidden="true" size={20} strokeWidth={1.8} /></span>
    <span><strong>TrazaClara</strong><small>Research</small></span>
  </div>;
}

export function Badge({ value, children }: { value?: string | null; children?: ReactNode }) {
  const tone = ['NO-GO', 'interrupted', 'rejected', 'stopped'].includes(value ?? '') ? 'blocked'
    : ['proposed', 'awaiting_review', 'awaiting_human_review', 'pending_review', 'review_required', 'in_review', 'transport_test'].includes(value ?? '') ? 'pending'
    : ['incorporated', 'authorized', 'external_provider', 'completed', 'reviewed'].includes(value ?? '') ? 'positive'
    : value === 'simulation' ? 'simulation' : 'neutral';
  return <span className={`badge badge-${tone}`}><span className="badge-dot" aria-hidden="true" />{children ?? label(value)}</span>;
}

export function Panel({ title, action, children, className = '' }: { title?: string; action?: ReactNode; children: ReactNode; className?: string }) {
  return <section className={`panel ${className}`}>
    {title && <div className="panel-heading"><h2>{title}</h2>{action}</div>}
    {children}
  </section>;
}

export function Empty({ title, children }: { title: string; children?: ReactNode }) {
  return <div className="empty"><Inbox aria-hidden="true" size={22} /><strong>{title}</strong>{children && <p>{children}</p>}</div>;
}

export function ErrorNotice({ children, retry }: { children: ReactNode; retry?: () => void }) {
  return <div className="inline-error" role="alert"><CircleAlert aria-hidden="true" size={18} /><div>{children}
    {retry && <button className="text-button" onClick={retry}>Reintentar consulta</button>}</div></div>;
}

export function RefButton({ data, reference, onInspect }: { data: ProjectData; reference: Ref; onInspect: (ref: Ref) => void }) {
  const record = resolve(data, reference);
  return <button type="button" className="ref-button" onClick={() => onInspect(reference)}>
    <span>{clipped(record?.text ?? label(reference.kind) + ' · ' + reference.id, 90)}</span>
    <small>v{reference.version}</small><ArrowUpRight aria-hidden="true" size={14} />
  </button>;
}

export function FocusList({ rows, onInspect }: { rows: ProjectData['objects']; onInspect: (ref: Ref) => void }) {
  if (!rows.length) return <Empty title="Sin objetos en esta vista">Los registros del proyecto aparecerán aquí cuando estén disponibles.</Empty>;
  return <ul className="record-list">{rows.map(row => <li key={refKey(row)}>
    <button className="record-row" onClick={() => onInspect(row)}>
      <span className="record-icon"><LibraryBig aria-hidden="true" size={17} /></span>
      <span className="record-copy"><strong>{clipped(row.bibliography?.title ?? row.text, 180)}</strong>
        <small>{label(row.kind)} · v{row.version} · {date(row.date)}</small></span>
      <ArrowUpRight size={16} aria-hidden="true" />
    </button>
  </li>)}</ul>;
}

export function ActivityList({ data, items, onInspect }: { data: ProjectData; items: Activity[]; onInspect: (ref: Ref) => void }) {
  if (!items.length) return <Empty title="Sin actividad registrada" />;
  return <ol className="activity-list">{items.map(item => {
    const subjectId = item.subject;
    const original = item as Activity & { timestamp?: string; object_version?: number };
    const source = item.case ? latest(data.triangulations).find(row => row.id === item.case) : undefined;
    return <li key={refKey(item)}><span className="activity-icon"><Clock3 aria-hidden="true" size={16} /></span>
      <div><strong>{activityLabel(item)}</strong>
        {source && <p>{source.purpose}</p>}
        {subjectId && original.object_version && <RefButton data={data} reference={{ id: subjectId, version: original.object_version }} onInspect={onInspect} />}
        <small>{date(original.timestamp ?? item.date, true)}{item.actor ? ` · ${item.actor}` : ''}</small>
      </div></li>;
  })}</ol>;
}

export function ProvenanceLegend() {
  return <div className="legend"><h3>Cómo leer la procedencia</h3><ul>
    <li><Workflow aria-hidden="true" size={16} />Procesamiento determinista</li>
    <li><Badge value="simulation" /></li><li><Badge value="transport_test" /></li><li><Badge value="external_provider" /></li>
    <li><ScanEye aria-hidden="true" size={16} />Propuesta analítica</li>
    <li><CircleCheck aria-hidden="true" size={16} />Conocimiento incorporado por decisión humana</li>
  </ul></div>;
}
