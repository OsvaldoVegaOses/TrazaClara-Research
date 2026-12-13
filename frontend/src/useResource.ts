import { useEffect, useState } from 'react';
import { ApiError, api } from './api';

type ResourceState<T> = { path: string; revision: number; loading: boolean; data?: T; error?: string; status?: number };

export function useResource<T>(token: string, path?: string, revision = 0): Omit<ResourceState<T>, 'path' | 'revision'> {
  const [state, setState] = useState<ResourceState<T>>();
  useEffect(() => {
    if (path === undefined) return;
    const abort = new AbortController();
    setState(previous => ({ path, revision, loading: true, data: previous?.path === path ? previous.data : undefined }));
    api<T>(token, path, { signal: abort.signal }).then(data => {
      if (!abort.signal.aborted) setState({ path, revision, loading: false, data });
    }).catch(error => {
      const status = error instanceof ApiError ? error.status : undefined;
      if (!abort.signal.aborted) setState(previous => ({ path, revision, loading: false,
        data: (status === undefined || status === 0 || status >= 500) && previous?.path === path ? previous.data : undefined,
        error: error instanceof Error ? error.message : 'No se pudo cargar el registro.',
        status }));
    });
    return () => abort.abort();
  }, [token, path, revision]);
  return state && path === state.path
    ? { ...state, loading: state.revision !== revision || state.loading } : { loading: path !== undefined };
}
