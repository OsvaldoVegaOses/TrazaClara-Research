export type Ref = { id: string; version: number; kind?: string; provenance?: string; simulation?: boolean };
export type Row = Ref & { date: string; actor?: string; project?: string; state?: string };
export type Project = Row & { title: string; subtitle: string };
export type Role = 'owner' | 'researcher' | 'reviewer';
export type ResearchObject = Row & {
  kind: string; text: string; refs: Ref[]; mode?: string; verification?: string;
  knowledge_event?: string; limitations?: string[]; proposed_origin?: string;
  simulation_in_foundation?: boolean;
  bibliography?: { doi?: string; url?: string; title?: string; mode?: string; authors?: string[]; year?: number };
  documentary?: { document: string; version: number; locator: string; location?: string;
    paraphrase?: string; level: string; consulted_by?: string; origin?: string; text_origin?: string;
    text_author?: string; literal_match?: boolean; source_verified?: boolean };
  classification?: { level?: string; natures?: string[]; provenance?: {
    dependencies?: Ref[]; method?: string; context?: string; limitations?: string[];
  } };
};
export type ObjectStatus = Ref & { status: string; contested: boolean; event?: string; incorporation_decision?: string };
export type DocumentaryStatus = Ref & { provenance: string; text_origin: string; source: Ref | null; source_verified: boolean };
export type Link = Row & { kind: string; left: Ref; right: Ref; evidence?: { justification?: string; functions?: string[] } };
export type Assessment = { decision: string; adequacy: string; reasons: string; reviewer: string; follow_up?: string[] };
export type Outcome = {
  state?: string; justification?: string; consequences?: string; limitations?: string[]; refs?: Ref[];
};
export type Proposal = { title?: string; kind?: string; text?: string; argument?: string; transformation?: string;
  types?: string[]; refs?: Ref[]; limitations?: string[]; counterevidence?: Ref[] };
export type KnowledgeEvent = Row & Proposal & { title: string; origin?: string; target?: Ref; decision?: string; after?: Ref;
  mode?: string; simulation_in_foundation?: boolean; consequences?: string };
export type ReviewItem = {
  kind: 'cycle' | 'run' | 'event' | 'link'; id: string; version: number; priority: number; state: string;
  rationale: string; targets?: Ref[]; proposals?: KnowledgeEvent[]; outcome?: CycleOutcome | Outcome;
};
export type Usage = { input_tokens?: number; output_tokens?: number; total_tokens?: number;
  output_tokens_details?: { reasoning_tokens?: number } };
export type Run = Row & {
  operation?: string; operation_version?: number; agent_id?: string; model?: string; mode?: string;
  execution_origin?: string; execution_scope?: string; provider?: string; run_id?: string;
  outcome?: Outcome; proposed_knowledge_events?: Proposal[]; proposed_objects?: Proposal[];
  alternatives?: string[]; limitations?: string[]; uncertainties?: string[]; source_refs?: Ref[];
  recommended_next_actions?: string[];
  usage?: Usage; assessment?: Assessment; cycle?: string; events: string[];
  task_id?: string;
};
export type Calibration = {
  reserved_run_id: string; execution_origin: string; classification: string; provider_delivery_established: boolean;
  observation: { http_status?: number; latency_ms?: number; sent_at?: string; returned_model?: string;
    returned_version?: string | null; version_evidence?: string; provider_usage?: Usage; response_sha256?: string;
    deployment_before?: { settings?: { model_version?: string; version?: string } } };
  metering: { reference_cost_micros?: number | null; observed_charge_micros?: number | null;
    reconciled_cost_micros?: number | null; currency?: string; usage?: Usage };
  analytical_output?: Run;
};
export type Task = Row & { attempts?: number; cycle?: string; agent?: string; calibration_evidence?: Calibration;
  reservation?: { run_id?: string; execution_origin?: string } };
export type CycleOutcome = { state: string; run?: string; events?: string[]; result?: Outcome; execution_origin?: string };
export type Candidate = { operation: string; reason?: string; objective?: string; subject?: Ref; state?: string };
export type Cycle = Row & {
  purpose?: string; reason?: string; trigger?: Ref;
  frontier?: { kind: string; reason: string; object?: Ref }[];
  selected_analysis?: Candidate | null;
  history?: { outcome?: CycleOutcome; assessment?: Assessment }[];
  decision?: { action: string; actor: string; reason: string };
  plan?: { version: number; reason?: string; candidates?: Candidate[]; dependencies?: Record<string, string[]> } | null;
};
export type DocumentLocation = { id: string; label: string; text: string };
export type DocumentInbox = { directory: string; files: string[] };
export type Document = Row & { title?: string; level: string; locator: string; source: Ref; origin: string; doi?: string;
  text?: string; url?: string; publication_version?: string; rights?: string; license?: string;
  text_origin?: string; text_author?: string;
  filename?: string; format?: string; original_sha256?: string; extracted_sha256?: string;
  extraction_status?: 'extracted' | 'unavailable'; locations?: DocumentLocation[]; duplicate?: boolean };
export type Activity = Row & { kind: string; subject?: string; event?: string; operation?: string; cycle?: string; case?: string };
export type Decision = Row & { action: string; reason: string; event?: string; evaluated?: number };
export type Operation = Row & { definition: string; objective: string; origin?: string; inputs?: Ref[] };
export type Triangulation = Row & { purpose: string; criteria?: string; subject: Ref; modalities?: string[];
  inputs?: { ref: Ref }[]; results?: { type: string; description: string }[] };
export type CatalogItem = Ref & { name: string; description: string; state: string };
export type Charter = Row & { questions: Ref[]; purpose: string; policy?: { level?: string; autonomy?: string } };
export type ProjectData = {
  project: Project; role: Role; catalog: CatalogItem[]; objects: ResearchObject[]; object_status: ObjectStatus[];
  documentary_status?: DocumentaryStatus[];
  document_repository?: boolean;
  links: Link[]; events: KnowledgeEvent[]; tasks: Task[]; runs: Run[]; cycles: Cycle[]; charters: Charter[];
  documents: Document[]; activity: Activity[]; decisions: Decision[]; review_queue: ReviewItem[];
  operations: Operation[]; triangulations: Triangulation[]; memberships: Row[]; configurations: Row[];
};
export type Lineage = {
  current: ResearchObject; objects: ResearchObject[]; links: Link[]; events: KnowledgeEvent[];
  object_status: ObjectStatus[]; decisions: Decision[];
};
export type Experiment = {
  experiment: string; protocol_version: string; readiness: string; configuration_loaded: boolean;
  execution_origin: string; policy: { currency: string; max_repetition_micros: number;
    max_aggregate_micros: number; automatic_retries: number };
  repetitions: { slot?: string; id?: string; block?: number; order?: number; condition?: string;
    state?: string; status?: string; experiment?: { condition?: string; slot?: string }; request_sha256?: string }[];
};

export class ApiError extends Error {
  constructor(public status: number, message: string) { super(message); }
}

export function projectPath(project: string, ...parts: string[]) {
  return '/' + [project, ...parts].map(encodeURIComponent).join('/');
}

export function documentPath(project: string, document: string, version: number, ...parts: string[]) {
  return projectPath(project, 'documents', document, ...parts) + `?version=${version}`;
}

export function creationBody(drafts: Map<string, string>, body: object) {
  const fingerprint = JSON.stringify(body);
  const requestId = drafts.get(fingerprint) ?? crypto.randomUUID();
  drafts.set(fingerprint, requestId);
  return { ...body, request_id: requestId };
}

export async function api<T>(token: string, path = '', options: { body?: object; signal?: AbortSignal; binary?: boolean } = {}): Promise<T> {
  const { body, signal, binary } = options;
  const multipart = body instanceof FormData;
  let response: Response;
  try {
    response = await fetch('/api/projects' + path, {
      method: body ? 'POST' : 'GET', signal, credentials: 'same-origin', redirect: 'error',
      headers: { Authorization: `Bearer ${token}`, Accept: binary ? 'application/octet-stream' : 'application/json',
        ...(body && !multipart ? { 'Content-Type': 'application/json' } : {}) },
      body: multipart ? body : body ? JSON.stringify(body) : undefined,
    });
  } catch (error) {
    if (signal?.aborted) throw error;
    throw new ApiError(0, 'No se pudo conectar con TrazaClara. Comprueba que el servidor local está en ejecución.');
  }
  if (binary && response.ok) return await response.blob() as T;
  const data = await response.json().catch(() => null);
  if (!response.ok || data === null) {
    const fallback = response.status >= 500 || response.ok
      ? 'El servidor local no devolvió una respuesta válida. Comprueba su conexión.'
      : 'La solicitud no pudo completarse.';
    throw new ApiError(response.status, typeof data?.error === 'string' ? data.error : fallback);
  }
  return data as T;
}
