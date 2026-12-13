import { useEffect, useId, useRef, useState } from 'react';
import type { FormEvent } from 'react';
import { ApiError, api, creationBody, projectPath } from './api';
import type { Lineage, Project, ResearchObject } from './api';
import { ErrorNotice, refKey } from './ui';

export function NotebookEntryDialog({ token, project, kind, question, questions, onSaved, onDismiss }: {
  token: string; project: Project; kind: 'question' | 'memo'; question?: ResearchObject; questions: ResearchObject[];
  onSaved: (record: ResearchObject) => void; onDismiss: () => void;
}) {
  const fields = useId();
  const dialog = useRef<HTMLDialogElement>(null);
  const field = useRef<HTMLTextAreaElement>(null);
  const submitting = useRef(false);
  const drafts = useRef(new Map<string, string>());
  const [base, setBase] = useState(question);
  const [text, setText] = useState(question?.text ?? '');
  const [reference, setReference] = useState('');
  const [waiting, setWaiting] = useState(false);
  const [failure, setFailure] = useState('');
  const [conflict, setConflict] = useState(false);
  const [current, setCurrent] = useState<ResearchObject>();
  const title = kind === 'memo' ? 'Nuevo memo' : question ? 'Revisar pregunta' : 'Nueva pregunta';

  useEffect(() => {
    dialog.current?.showModal();
    field.current?.focus();
  }, []);

  function dismiss() {
    if (submitting.current) return;
    dialog.current?.close();
    onDismiss();
  }

  async function readCurrent() {
    if (!base || submitting.current) return;
    submitting.current = true;
    setWaiting(true);
    try {
      const { current } = await api<Lineage>(token, projectPath(project.id, 'objects', base.id, 'lineage'));
      if (current.id !== base.id || current.kind !== 'question') throw new Error('La API devolvió otra pregunta.');
      setCurrent(current);
    } catch (error) {
      setFailure(error instanceof Error ? error.message : 'No se pudo consultar la versión vigente.');
    } finally {
      submitting.current = false;
      setWaiting(false);
    }
  }

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (submitting.current || conflict) return;
    const content = text.trim();
    if (!content) {
      setFailure(kind === 'memo' ? 'Escribe el contenido del memo.' : 'Escribe una pregunta de investigación.');
      field.current?.focus();
      return;
    }
    submitting.current = true;
    setWaiting(true);
    setFailure('');
    try {
      const related = questions.find(item => refKey(item) === reference);
      const body = { kind, text: content, ...(related ? { refs: [{ id: related.id, version: related.version }] } : {}) };
      const saved = await api<ResearchObject>(token, projectPath(project.id, 'objects'), {
        body: base ? { ...body, id: base.id, version: base.version } : creationBody(drafts.current, body),
      });
      dialog.current?.close();
      onSaved(saved);
    } catch (error) {
      if (base && error instanceof ApiError && error.status === 409) {
        setConflict(true);
        setCurrent(undefined);
      }
      setFailure(error instanceof Error ? error.message : 'No se pudo guardar la entrada.');
    } finally {
      submitting.current = false;
      setWaiting(false);
    }
  }

  return <dialog className="form-dialog" ref={dialog} aria-labelledby={`${fields}-title`} aria-describedby={`${fields}-project`}
    onKeyDown={event => { if (event.key === 'Escape') event.stopPropagation(); }}
    onCancel={event => { event.preventDefault(); dismiss(); }}>
    <form onSubmit={submit}>
      <h2 id={`${fields}-title`}>{title}</h2>
      <p id={`${fields}-project`}>{project.title}{base && ` · Editando v${base.version}`}</p>
      <label>{kind === 'memo' ? 'Contenido del memo' : 'Pregunta de investigación'}
        <textarea ref={field} rows={4} value={text} required maxLength={50000} readOnly={waiting}
          onChange={event => setText(event.target.value)} /></label>
      {kind === 'memo' && !!questions.length && <label>Pregunta relacionada (opcional)
        <select value={reference} onChange={event => setReference(event.target.value)} disabled={waiting}>
          <option value="">Sin pregunta vinculada</option>
          {questions.map(item => <option key={refKey(item)} value={refKey(item)}>
            {item.text.slice(0, 110)} · v{item.version}
          </option>)}
        </select></label>}
      {failure && <ErrorNotice>{failure}</ErrorNotice>}
      {conflict && <div className="recorded">
        <p>Tu borrador se conserva. Consulta la versión vigente antes de decidir cómo continuar.</p>
        {current ? <>
          <p><strong>Pregunta vigente · v{current.version}</strong></p><p className="reading">{current.text}</p>
          <button className="button" type="button" onClick={() => {
            setBase(current);
            setConflict(false);
            setFailure('');
            field.current?.focus();
          }}>Usar v{current.version} como base y conservar el borrador</button>
        </> : <button className="button" type="button" disabled={waiting} onClick={readCurrent}>Consultar versión vigente</button>}
      </div>}
      <div className="form-dialog-actions">
        <button type="button" className="button" onClick={dismiss} disabled={waiting}>Cancelar</button>
        <button type="submit" className="button primary" disabled={waiting || conflict}>
          {waiting ? (kind === 'question' ? 'Guardando pregunta…' : 'Guardando memo…') : kind === 'question' ? 'Guardar pregunta' : 'Guardar memo'}
        </button>
      </div>
    </form>
  </dialog>;
}
