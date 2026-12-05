import { useEffect, useState } from 'react';
import { ApiError, api } from './api';

type ResourceState<T> = { path: string; loading: boolean; data?: T; error?: string; status?: number };

export function useResource<T>(token: string, path?: string, revision = 0): Omit<ResourceState<T>, 'path'> {
  const [state, setState] = useState<ResourceState<T>>();
  useEffect(() => {
    if (path === undefined) return;
    const abort = new AbortController();
    setState(previous => ({ path, loading: true, data: previous?.path === path ? previous.data : undefined }));
    api<T>(token, path, { signal: abort.signal }).then(data => {
      if (!abort.signal.aborted) setState({ path, loading: false, data });
    }).catch(error => {
      if (!abort.signal.aborted) setState({ path, loading: false,
        error: error instanceof Error ? error.message : 'No se pudo cargar el registro.',
        status: error instanceof ApiError ? error.status : undefined });
    });
    return () => abort.abort();
  }, [token, path, revision]);
  return state && path === state.path ? state : { loading: path !== undefined };
}
