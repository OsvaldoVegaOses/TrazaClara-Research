import { useEffect, useId, useRef, useState } from 'react';
import type { FormEvent, ReactNode } from 'react';
import { ApiError, api, projectPath } from './api';
import type { Document, DocumentInbox, DocumentLocation, ResearchObject } from './api';
import { clipped, ErrorNotice, refKey } from './ui';
import { useResource } from './useResource';

const field = (form: FormData, name: string) => String(form.get(name) ?? '').trim();

function TextOriginField() {
  return <label>Autoría del contenido<select name="text_origin" defaultValue="" required>
    <option value="" disabled>Seleccionar autoría</option>
    <option value="publication">Texto o resumen publicado</option>
    <option value="researcher_summary">Resumen elaborado por mí</option>
    <option value="unclassified">Autoría por comprobar</option>
  </select></label>;
}

function LibraryDialog<T>({ title, button, onDismiss, save, onSaved, children, ready = true }: {
  title: string;
  button: string;
  onDismiss: () => void;
  save: (form: FormData) => Promise<T>;
  onSaved: (record: T) => void;
  children: ReactNode;
  ready?: boolean;
}) {
  const titleId = useId();
  const dialog = useRef<HTMLDialogElement>(null);
  const submitting = useRef(false);
  const [waiting, setWaiting] = useState(false);
  const [failure, setFailure] = useState('');
  useEffect(() => { dialog.current?.showModal(); }, []);

  function dismiss() {
    if (submitting.current) return;
    dialog.current?.close();
    onDismiss();
  }

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (submitting.current || !ready) return;
    const form = new FormData(event.currentTarget);
    submitting.current = true;
    setWaiting(true);
    setFailure('');
    try {
      const record = await save(form);
      dialog.current?.close();
      onSaved(record);
    } catch (error) {
      setFailure(error instanceof Error ? error.message : 'No se pudo guardar el registro.');
    } finally {
      submitting.current = false;
      setWaiting(false);
    }
  }

  return <dialog className="form-dialog" ref={dialog} aria-labelledby={titleId}
    onKeyDown={event => { if (event.key === 'Escape') event.stopPropagation(); }}
    onCancel={event => { event.preventDefault(); dismiss(); }}>
    <form onSubmit={submit}>
      <h2 id={titleId}>{title}</h2>
      <fieldset className="library-fields" disabled={waiting}>{children}</fieldset>
      {failure && <ErrorNotice>{failure}</ErrorNotice>}
      <div className="form-dialog-actions">
        <button className="button" type="button" onClick={dismiss} disabled={waiting}>Cancelar</button>
        <button className="button primary" type="submit" disabled={waiting || !ready}>{waiting ? 'Guardando…' : button}</button>
      </div>
    </form>
  </dialog>;
}

export function ImportDocumentForm({ token, project, sources, fromInbox, onDismiss, onSaved }: {
  token: string; project: string; sources: ResearchObject[]; fromInbox: boolean;
  onDismiss: () => void; onSaved: (record: Document) => void;
}) {
  const [selected, setSelected] = useState('');
  const [revision, setRevision] = useState(0);
  const inbox = useResource<DocumentInbox>(token, fromInbox ? projectPath(project, 'documents', 'inbox') : undefined, revision);
  const reload = () => setRevision(value => value + 1);
  const files = inbox.data?.files ?? [];

  async function save(form: FormData) {
    const source = sources.find(item => refKey(item) === selected);
    const metadata = {
      level: field(form, 'level'), locator: field(form, 'locator'), rights: field(form, 'rights'),
      text_origin: field(form, 'text_origin'),
      ...(source ? { source: { id: source.id, version: source.version } }
        : { title: field(form, 'title'), authors: field(form, 'authors'), year: field(form, 'year'), doi: field(form, 'doi') }),
    };
    if (fromInbox) {
      return api<Document>(token, projectPath(project, 'documents', 'import-inbox'), {
        body: { ...metadata, filename: String(form.get('filename') ?? '') },
      });
    }
    const file = form.get('file');
    if (!(file instanceof File) || !file.size) throw new Error('Elige un archivo PDF, DOCX o TXT.');
    const upload = new FormData();
    upload.set('file', file);
    upload.set('metadata', JSON.stringify(metadata));
    return api<Document>(token, projectPath(project, 'documents', 'import'), { body: upload });
  }

  return <LibraryDialog title={fromInbox ? 'Importar desde la carpeta de entrada' : 'Importar archivo'} button="Importar documento"
    save={save} onDismiss={onDismiss} onSaved={onSaved} ready={!fromInbox || (!inbox.loading && !!files.length)}>
    {fromInbox ? <>
      {inbox.loading && <p role="status">Consultando carpeta de entrada…</p>}
      {inbox.error && <ErrorNotice retry={reload}>{inbox.error}</ErrorNotice>}
      {inbox.data && <>
        <p>Deposita los archivos en <code>{inbox.data.directory}</code></p>
        <button className="button" type="button" onClick={reload} disabled={inbox.loading}>Actualizar lista</button>
        {files.length ? <label>Archivo de la carpeta<select name="filename" defaultValue="" required>
          <option value="">Seleccionar archivo</option>
          {files.map(file => <option key={file} value={file}>{file}</option>)}
        </select></label> : <p>No hay archivos PDF, DOCX o TXT en esta carpeta.</p>}
      </>}
    </> : <label>Archivo PDF, DOCX o TXT<input type="file" name="file" accept=".pdf,.docx,.txt" required /></label>}
    <label>Procedencia y base de acceso<input name="rights" required /></label>
    <label>Tipo de contenido<select name="level" defaultValue="full_text">
      <option value="full_text">Texto completo</option><option value="abstract">Resumen</option>
    </select></label>
    <TextOriginField />
    <label>Localizador general (opcional)<input name="locator" placeholder="URL, referencia o ubicación del original" /></label>
    {!!sources.length && <label>Fuente de origen<select value={selected} onChange={event => setSelected(event.target.value)}>
      <option value="">Crear una fuente</option>
      {sources.map(source => <option key={refKey(source)} value={refKey(source)}>
        {clipped(source.bibliography?.title ?? source.text, 120)} · v{source.version}
      </option>)}
    </select></label>}
    {!selected && <details className="library-catalog">
      <summary>Ficha bibliográfica opcional</summary>
      <label>Título bibliográfico<input name="title" /></label>
      <label>Autoría (una persona por línea)<textarea name="authors" rows={2} /></label>
      <label>Año<input name="year" inputMode="numeric" pattern="[0-9]{4}" /></label>
      <label>DOI<input name="doi" /></label>
    </details>}
  </LibraryDialog>;
}

export function DocumentForm({ token, project, sources, onDismiss, onSaved }: {
  token: string; project: string; sources: ResearchObject[];
  onDismiss: (sourceCreated: boolean) => void; onSaved: (record: Document) => void;
}) {
  const [selected, setSelected] = useState('');
  const [createdSource, setCreatedSource] = useState<ResearchObject>();
  const [sourceRequest, setSourceRequest] = useState<string>();
  async function save(form: FormData) {
    let source = createdSource ?? sources.find(item => refKey(item) === selected);
    const title = field(form, 'title');
    const details = {
      level: field(form, 'level'), locator: field(form, 'locator'), rights: field(form, 'rights'), text: field(form, 'text'),
      text_origin: field(form, 'text_origin'),
    };
    if (Object.values(details).some(value => !value) || (!source && !title)) {
      throw new Error('Completa la fuente, el tipo y la autoría del contenido, el localizador, la base de acceso y el texto.');
    }
    if (!source) {
      const request = sourceRequest ?? crypto.randomUUID();
      setSourceRequest(request);
      try {
        source = await api<ResearchObject>(token, projectPath(project, 'objects'), {
          body: { kind: 'source', text: title, capture_request: request },
        });
      } catch (error) {
        if (error instanceof ApiError && error.status === 400) setSourceRequest(undefined);
        throw error;
      }
      setCreatedSource(source);
    }
    return api<Document>(token, projectPath(project, 'documents', 'manual'), {
      body: { ...details, source: { id: source.id, version: source.version } },
    });
  }
  return <LibraryDialog title="Registrar documento" button="Guardar documento" save={save}
    onDismiss={() => onDismiss(!!sourceRequest)} onSaved={onSaved}>
    {createdSource && <p>Fuente registrada · {createdSource.text} (v{createdSource.version})</p>}
    {!createdSource && !!sources.length && <label>Fuente de origen<select value={selected} disabled={!!sourceRequest} onChange={event => setSelected(event.target.value)}>
      <option value="">Crear una fuente</option>
      {sources.map(source => <option key={refKey(source)} value={refKey(source)}>
        {clipped(source.bibliography?.title ?? source.text, 120)} · v{source.version}
      </option>)}
    </select></label>}
    {!createdSource && !selected && <label>Título de la fuente<input name="title" readOnly={!!sourceRequest} required /></label>}
    <label>Tipo de contenido<select name="level" defaultValue="" required>
      <option value="" disabled>Seleccionar tipo</option>
      <option value="abstract">Resumen</option><option value="full_text">Texto completo</option>
    </select></label>
    <TextOriginField />
    <label>Localizador del documento<input name="locator" placeholder="URL, DOI, capítulo o referencia de archivo" required /></label>
    <label>Procedencia y base de acceso<input name="rights" placeholder="Origen del texto y permiso de uso" required /></label>
    <label>Contenido del documento<textarea name="text" rows={5} placeholder="Pega el resumen o el texto completo" required /></label>
  </LibraryDialog>;
}

export function SourceVerification({ token, project, source, onDismiss, onSaved }: {
  token: string; project: string; source: ResearchObject;
  onDismiss: () => void; onSaved: (record: ResearchObject) => void;
}) {
  return <LibraryDialog title="Verificar fuente" button="Registrar verificación" onDismiss={onDismiss} onSaved={onSaved}
    save={form => api<ResearchObject>(token, projectPath(project, 'objects'), {
      body: { kind: 'source', id: source.id, version: source.version, text: source.text, verification: field(form, 'verification') },
    })}>
    <p>{source.text} · v{source.version}. La verificación se registra en una nueva versión.</p>
    <label>Cómo verificaste la fuente<textarea name="verification" rows={3} maxLength={50000} required /></label>
  </LibraryDialog>;
}

export function PassageForm({ token, project, document, location, excerpt, questions, onDismiss, onSaved }: {
  token: string; project: string; document: Document; location?: DocumentLocation; excerpt?: string; questions: ResearchObject[];
  onDismiss: () => void; onSaved: (record: ResearchObject) => void;
}) {
  async function save(form: FormData) {
    const question = questions.find(item => refKey(item) === field(form, 'question'));
    return api<ResearchObject>(token, projectPath(project, 'documents', 'passage'), { body: {
      document: document.id, version: document.version,
      ...(location ? { location: location.id } : { locator: field(form, 'locator') }),
      excerpt: field(form, 'excerpt'), paraphrase: field(form, 'paraphrase'),
      subjects: question ? [{ id: question.id, version: question.version }] : [],
      consulted: form.has('consulted'),
    } });
  }
  return <LibraryDialog title="Registrar pasaje consultado" button="Guardar pasaje" save={save} onDismiss={onDismiss} onSaved={onSaved}>
    {location ? <p>{location.label} · v{document.version}</p>
      : <label>Localizador del pasaje<input name="locator" placeholder="Página, párrafo o sección" required /></label>}
    <label>Pasaje literal<textarea name="excerpt" defaultValue={excerpt} rows={4} required /></label>
    <label>Paráfrasis (opcional)<textarea name="paraphrase" rows={2} /></label>
    {!!questions.length && <label>Pregunta relacionada (opcional)<select name="question">
      <option value="">Sin pregunta vinculada</option>
      {questions.map(question => <option key={refKey(question)} value={refKey(question)}>
        {clipped(question.text, 110)} · v{question.version}
      </option>)}
    </select></label>}
    <label className="library-check"><input name="consulted" type="checkbox" required />
      Confirmo que consulté la versión v{document.version} del documento.
    </label>
  </LibraryDialog>;
}

export function PassageFollowUp({ token, project, passage, operation, onDismiss, onSaved }: {
  token: string; project: string; passage: ResearchObject; operation: boolean;
  onDismiss: () => void; onSaved: () => void;
}) {
  function save(form: FormData) {
    const ref = { id: passage.id, version: passage.version };
    return operation
      ? api(token, projectPath(project, 'operations'), { body: {
        operation: 'OP08', inputs: [ref], objective: field(form, 'objective'), technique: field(form, 'technique'),
      } })
      : api(token, projectPath(project, 'documents', 'interpretation'), { body: { passage: ref, text: field(form, 'text') } });
  }
  return <LibraryDialog title={operation ? 'Proponer interpretación OP08' : 'Registrar interpretación'}
    button={operation ? 'Guardar propuesta' : 'Guardar interpretación'} save={save} onDismiss={onDismiss} onSaved={onSaved}>
    <p>{passage.documentary?.locator} · Pasaje v{passage.version}</p>
    {operation ? <>
      <label>Objetivo de la operación<textarea name="objective" rows={3} required /></label>
      <label>Técnica de interpretación<input name="technique" required /></label>
    </> : <label>Interpretación<textarea name="text" rows={5} required /></label>}
  </LibraryDialog>;
}
