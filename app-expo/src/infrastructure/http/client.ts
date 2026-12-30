const BASE_URL = (process.env.EXPO_PUBLIC_API_URL || 'http://localhost:8000').replace(/\/+$/, '');
// Longer than the backend's 10s upstream timeout, so partial data can still arrive.
const TIMEOUT_MS = 30_000;

export class HttpError extends Error {
  constructor(
    message: string,
    /** HTTP status, or null when the backend could not be reached. */
    readonly status: number | null,
  ) {
    super(message);
    this.name = 'HttpError';
  }
}

type RequestOptions = {
  method?: 'GET' | 'POST' | 'PUT' | 'DELETE';
  query?: Record<string, string | number | null | undefined>;
  body?: unknown;
};

function buildUrl(path: string, query: RequestOptions['query'] = {}): string {
  const params = Object.entries(query)
    .filter(([, value]) => value != null)
    .map(([key, value]) => `${encodeURIComponent(key)}=${encodeURIComponent(String(value))}`)
    .join('&');
  return `${BASE_URL}${path}${params ? `?${params}` : ''}`;
}

async function errorMessage(response: Response): Promise<string> {
  const fallback = `Request failed (HTTP ${response.status})`;
  try {
    const { detail } = await response.json();
    if (typeof detail === 'string') return detail;
    // FastAPI validation errors come as a list.
    if (Array.isArray(detail) && typeof detail[0]?.msg === 'string') return detail[0].msg;
  } catch {
    // The body was not JSON.
  }
  return fallback;
}

export async function request<T>(path: string, options: RequestOptions = {}): Promise<T> {
  const { method = 'GET', query, body } = options;
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), TIMEOUT_MS);

  try {
    const response = await fetch(buildUrl(path, query), {
      method,
      headers: {
        Accept: 'application/json',
        ...(body === undefined ? {} : { 'Content-Type': 'application/json' }),
      },
      body: body === undefined ? undefined : JSON.stringify(body),
      signal: controller.signal,
    });

    if (!response.ok) throw new HttpError(await errorMessage(response), response.status);
    if (response.status === 204) return undefined as T;
    return (await response.json()) as T;
  } catch (error) {
    if (error instanceof HttpError) throw error;
    if (controller.signal.aborted) throw new HttpError('The server took too long to respond', null);
    if (error instanceof SyntaxError) throw new HttpError('The server sent an unreadable response', null);
    throw new HttpError('Could not reach the server', null);
  } finally {
    clearTimeout(timer);
  }
}
