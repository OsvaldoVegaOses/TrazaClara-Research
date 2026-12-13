import { useEffect, useRef, useState } from 'react';
import type { FormEvent } from 'react';
import { api, creationBody } from './api';
import type { Project } from './api';
import { ErrorNotice } from './ui';

export function NewProjectDialog({ token, onCreated, onDismiss }: {
  token: string;
  onCreated: (project: Project, projects?: Project[]) => void;
  onDismiss: () => void;
}) {
  const dialog = useRef<HTMLDialogElement>(null);
  const name = useRef<HTMLInputElement>(null);
  const submitting = useRef(false);
  const drafts = useRef(new Map<string, string>());
  const [title, setTitle] = useState('');
  const [subtitle, setSubtitle] = useState('');
  const [waiting, setWaiting] = useState(false);
  const [failure, setFailure] = useState('');
  const [created, setCreated] = useState<Project>();

  useEffect(() => {
    dialog.current?.showModal();
    name.current?.focus();
  }, []);

  function dismiss() {
    if (submitting.current) return;
    dialog.current?.close();
    if (created) onCreated(created);
    else onDismiss();
  }

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (submitting.current) return;
    if (!title.trim()) {
      setFailure('Escribe un nombre para el proyecto.');
      name.current?.focus();
      return;
    }
    submitting.current = true;
    setWaiting(true);
    setFailure('');
    try {
      const project = created ?? await api<Project>(token, '', {
        body: creationBody(drafts.current, { title: title.trim(), subtitle: subtitle.trim() }),
      });
      setCreated(project);
      const projects = await api<Project[]>(token);
      dialog.current?.close();
      onCreated(project, projects);
    } catch (error) {
      setFailure(error instanceof Error ? error.message : 'No se pudo completar la solicitud.');
    } finally {
      submitting.current = false;
      setWaiting(false);
    }
  }

  return <dialog className="form-dialog" ref={dialog} aria-labelledby="new-project-title"
    onCancel={event => { event.preventDefault(); dismiss(); }}>
    <form onSubmit={submit}>
      <h2 id="new-project-title">Nuevo proyecto</h2>
      <label>Nombre del proyecto<input ref={name} value={title} required readOnly={waiting || !!created}
        onChange={event => setTitle(event.target.value)} /></label>
      <label>Descripción (opcional)<textarea rows={3} value={subtitle} readOnly={waiting || !!created}
        onChange={event => setSubtitle(event.target.value)} /></label>
      {created && failure && <p>El proyecto se guardó. Puedes abrirlo o volver a cargar el selector.</p>}
      {failure && <ErrorNotice>{failure}</ErrorNotice>}
      <div className="form-dialog-actions">
        <button type="button" className="button" onClick={dismiss} disabled={waiting}>
          {created ? 'Abrir proyecto' : 'Cancelar'}
        </button>
        <button type="submit" className="button primary" disabled={waiting}>
          {waiting ? (created ? 'Cargando proyectos…' : 'Creando proyecto…') : created ? 'Reintentar consulta' : 'Crear proyecto'}
        </button>
      </div>
    </form>
  </dialog>;
}
