import { useId, useRef, useState } from 'react';
import { ChevronDown, Download, FileText, FolderOpen, Plus, Upload } from 'lucide-react';
import { api, documentPath } from './api';
import type { Document, DocumentLocation, ProjectData, ResearchObject } from './api';
import { DocumentForm, ImportDocumentForm, PassageForm } from './LibraryForms';
import { Badge, Empty, ErrorNotice, Panel, RefButton, chronological, clipped, label, latest, refKey, resolve } from './ui';
import { useResource } from './useResource';
import { RecordsView } from './views';
import type { Inspect } from './views';

function DocumentContent({ token, data, record, onInspect, onPassage }: {
  token: string; data: ProjectData; record: Document; onInspect: Inspect;
  onPassage?: (location?: DocumentLocation, excerpt?: string) => void;
}) {
  const captured = useRef<HTMLParagraphElement>(null);
  const [revision, setRevision] = useState(0);
  const [selection, setSelection] = useState('');
  const [downloading, setDownloading] = useState(false);
  const [downloadError, setDownloadError] = useState('');
  const path = documentPath(data.project.id, record.id, record.version);
  const content = useResource<Document>(token, path, revision);
  const matching = content.data?.id === record.id && content.data.version === record.version ? content.data : undefined;
  const locations = matching?.locations ?? [];
  const selected = locations.find(item => item.id === selection) ?? locations.find(item => item.text) ?? locations[0];
  const source = resolve(data, record.source)?.bibliography;
  const excerpt = record.origin === 'local_file' ? selected?.text : matching?.text;
  async function download() {
    setDownloading(true);
    setDownloadError('');
    try {
      const original = await api<Blob>(token, documentPath(data.project.id, record.id, record.version, 'original'), { binary: true });
      const url = URL.createObjectURL(original);
      const link = document.createElement('a');
      link.href = url;
      link.download = record.filename ?? 'documento';
      link.click();
      setTimeout(() => URL.revokeObjectURL(url), 1000);
    } catch (error) {
      setDownloadError(error instanceof Error ? error.message : 'No se pudo descargar el original.');
    } finally {
      setDownloading(false);
    }
  }
  return <div className="library-document">
    <dl className="facts">
      <div><dt>Localizador</dt><dd>{record.locator}</dd></div>
      <div><dt>Procedencia</dt><dd>{label(record.origin)}</dd></div>
      <div><dt>Autoría del contenido</dt><dd>{label(record.text_origin ?? 'unclassified')}{record.text_author && ` · ${record.text_author}`}</dd></div>
      {(record.rights || record.license) && <div><dt>Base de acceso</dt><dd>{record.rights ?? record.license}</dd></div>}
      {!!source?.authors?.length && <div><dt>Autoría de la ficha</dt><dd>{source.authors.join(', ')}</dd></div>}
      {source?.year && <div><dt>Año</dt><dd>{source.year}</dd></div>}
      {source?.doi && <div><dt>DOI</dt><dd>{source.doi}</dd></div>}
    </dl>
    <RefButton data={data} reference={record.source} onInspect={onInspect} />
    {record.original_sha256 && <details><summary>Archivo y huellas SHA-256</summary><dl className="facts">
      <div><dt>Archivo</dt><dd>{record.filename}</dd></div>
      <div><dt>Original</dt><dd><code>{record.original_sha256}</code></dd></div>
      <div><dt>Extracción y localizadores</dt><dd><code>{record.extracted_sha256}</code></dd></div>
    </dl></details>}
    {record.original_sha256 && <button type="button" className="button" onClick={download} disabled={downloading}>
      <Download size={16} aria-hidden="true" /> {downloading ? 'Descargando…' : 'Descargar original'}
    </button>}
    {downloadError && <ErrorNotice>{downloadError}</ErrorNotice>}
    {content.error && <ErrorNotice retry={() => setRevision(value => value + 1)}>{content.error}</ErrorNotice>}
    {content.loading && <p role="status">Cargando documento…</p>}
    {content.data && !matching && <ErrorNotice>La API devolvió otra versión del documento.</ErrorNotice>}
    {matching?.extraction_status === 'unavailable' && <p>El original se conservó. Este archivo carece de texto extraíble.</p>}
    {selected && <label className="document-location">Página o localizador<select value={selected.id}
      onChange={event => setSelection(event.target.value)}>
      {locations.map(item => <option key={item.id} value={item.id}>{item.label}</option>)}
    </select></label>}
    {selected && !selected.text && matching?.extraction_status !== 'unavailable' && <p>Este localizador carece de texto extraíble.</p>}
    {matching && excerpt && <>
      <details open><summary>{label(matching.level)} · v{matching.version}</summary>
        <p className="captured-text reading" ref={captured}>{excerpt}</p>
      </details>
      {onPassage && <button className="button" type="button" aria-haspopup="dialog" onClick={() => {
        const selection = window.getSelection();
        const excerpt = selection && captured.current?.contains(selection.anchorNode) && captured.current.contains(selection.focusNode)
          ? selection.toString() : undefined;
        onPassage(selected, excerpt);
      }}>
        <Plus size={16} aria-hidden="true" /> Registrar pasaje
      </button>}
    </>}
  </div>;
}

export function Library({ token, data, refresh, onInspect }: {
  token: string; data: ProjectData; refresh: () => void; onInspect: Inspect;
}) {
  const documentPanel = useId();
  const [adding, setAdding] = useState<'manual' | 'upload' | 'inbox'>();
  const [opened, setOpened] = useState('');
  const [passage, setPassage] = useState<{ document: Document; location?: DocumentLocation; excerpt?: string }>();
  const [feedback, setFeedback] = useState('');
  const [registeredPassage, setRegisteredPassage] = useState<string>();
  const canContribute = data.role === 'owner' || data.role === 'researcher';
  const objects = chronological(latest(data.objects));
  const sources = objects.filter(item => item.kind === 'source' && !item.simulation && !item.simulation_in_foundation);
  const documents = chronological(latest(data.documents));
  const historical = data.documents.filter(item => item.origin === 'human_import' && !item.text_origin);
  function documentSaved(record: Document) {
    setAdding(undefined);
    setOpened(record.id);
    setFeedback(record.duplicate ? record.origin === 'human_import' ? 'Esta captura ya está registrada.'
      : 'Esta captura del archivo ya está registrada.' : 'Documento registrado.');
    refresh();
  }
  function passageSaved(record: ResearchObject) {
    setPassage(undefined);
    setRegisteredPassage(record.id);
    setFeedback('Pasaje registrado.');
    refresh();
  }
  function openForm(mode: 'manual' | 'upload' | 'inbox') {
    setFeedback('');
    setAdding(mode);
  }

  return <div className="workspace-flow">
    <div role="status" className="library-feedback">{feedback && <p className="success">{feedback}</p>}</div>
    <Panel title="Documentos" action={canContribute && <div className="library-actions">
      {data.document_repository && <><button type="button" className="button primary" aria-haspopup="dialog" onClick={() => openForm('upload')}>
        <Upload size={16} aria-hidden="true" /> Importar archivo
      </button>
      <button type="button" className="button" aria-haspopup="dialog" onClick={() => openForm('inbox')}>
        <FolderOpen size={16} aria-hidden="true" /> Carpeta de entrada
      </button></>}
      <button type="button" className="button" aria-haspopup="dialog" onClick={() => openForm('manual')}>
        <Plus size={16} aria-hidden="true" /> Registrar documento
      </button>
    </div>}>
      {canContribute && !data.document_repository && <p className="panel-content muted">
        La importación de archivos requiere iniciar el backend con BIB-001.
      </p>}
      {!documents.length ? <Empty title="Sin documentos registrados">{canContribute && data.document_repository
        ? 'Importa un archivo PDF, DOCX o TXT, o registra el texto que consultaste.' : undefined}</Empty>
        : <ul className="record-list">{documents.map(item => {
          const source = resolve(data, item.source);
          const title = item.title ?? source?.bibliography?.title ?? source?.text ?? item.locator;
          const location = item.locator !== title ? item.locator : '';
          const rights = item.origin === 'local_file' && item.rights ? ` · ${clipped(item.rights, 100)}` : '';
          const expanded = opened === item.id;
          const controls = `${documentPanel}-${item.id}`;
          return <li key={refKey(item)}>
            <button type="button" className="record-row" aria-expanded={expanded} aria-controls={controls}
              aria-label={`${expanded ? 'Cerrar' : 'Abrir'} documento: ${clipped(title, 150)}${location ? ` · ${clipped(location, 120)}` : ''}${rights}`}
              onClick={() => setOpened(expanded ? '' : item.id)}>
              <span className="record-icon"><FileText size={17} aria-hidden="true" /></span>
              <span className="record-copy"><strong>{clipped(title, 150)}</strong>
                <small>{label(item.level)} · v{item.version} · {item.format?.toUpperCase() ?? label(item.origin)}
                  {location && ` · ${clipped(location, 120)}`}{rights}</small></span>
              {item.origin === 'simulation' && <Badge value="simulation" />}
              <ChevronDown size={16} aria-hidden="true" />
            </button>
            <div id={controls} hidden={!expanded}>{expanded && <DocumentContent token={token} data={data} record={item}
              onInspect={onInspect} onPassage={canContribute && item.origin !== 'simulation'
                ? (location, excerpt) => { setFeedback(''); setPassage({ document: item, location, excerpt }); } : undefined} />}</div>
          </li>;
        })}</ul>}
    </Panel>
    {!!historical.length && <Panel title="Capturas manuales por revisar"><div className="panel-content">
      <p>Comprueba la autoría y, si corresponde, registra otra captura vinculada a la fuente verificada. Las citas anteriores conservan su versión.</p>
      <ul className="plain-list">{historical.map(item => <li key={refKey(item)}>
        <strong>{item.locator} · v{item.version}</strong> · {item.actor}
        <RefButton data={data} reference={item.source} onInspect={onInspect} />
        {data.objects.filter(row => row.documentary?.document === item.id && row.documentary?.version === item.version)
          .map(row => <RefButton key={refKey(row)} data={data} reference={row} onInspect={onInspect} />)}
      </li>)}</ul>
    </div></Panel>}
    <RecordsView key={registeredPassage} page="biblioteca" data={data} onInspect={onInspect} />
    {adding === 'manual' && canContribute && <DocumentForm token={token} project={data.project.id} sources={sources}
      onDismiss={sourceCreated => { setAdding(undefined); if (sourceCreated) refresh(); }} onSaved={documentSaved} />}
    {(adding === 'upload' || adding === 'inbox') && canContribute &&
      <ImportDocumentForm token={token} project={data.project.id} sources={sources} fromInbox={adding === 'inbox'}
        onDismiss={() => setAdding(undefined)} onSaved={documentSaved} />}
    {passage && canContribute && <PassageForm token={token} project={data.project.id} {...passage}
      questions={objects.filter(item => item.kind === 'question')} onDismiss={() => setPassage(undefined)} onSaved={passageSaved} />}
  </div>;
}
