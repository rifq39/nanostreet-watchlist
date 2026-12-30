import { HttpError } from '@/infrastructure/http/client';
import { watchlistApi } from './watchlistApi';

const fetchMock = jest.fn();

function respond(status: number, body?: unknown) {
  fetchMock.mockResolvedValue(new Response(body === undefined ? null : JSON.stringify(body), { status }));
}

beforeEach(() => {
  fetchMock.mockReset();
  globalThis.fetch = fetchMock;
});

test('create sends the name as JSON and returns the watchlist', async () => {
  respond(201, { id: 1, name: 'Tech' });

  await expect(watchlistApi.create('Tech')).resolves.toEqual({ id: 1, name: 'Tech' });
  const [url, init] = fetchMock.mock.calls[0];
  expect(url).toMatch(/\/watchlists$/);
  expect(init).toMatchObject({ method: 'POST', body: '{"name":"Tech"}' });
});

test('remove accepts an empty 204 response', async () => {
  respond(204);
  await expect(watchlistApi.remove(1)).resolves.toBeUndefined();
});

test('search and removeItem encode special characters', async () => {
  respond(200, { results: [] });
  await watchlistApi.search('S&P 500');
  expect(fetchMock.mock.calls[0][0]).toMatch(/\/search\?q=S%26P%20500$/);

  respond(204);
  await watchlistApi.removeItem(1, 'stock:^GSPC');
  expect(fetchMock.mock.calls[1][0]).toMatch(/\/items\/stock%3A%5EGSPC$/);
});

test('backend errors keep their status and message', async () => {
  respond(409, { detail: 'Asset is already on this watchlist' });
  await expect(watchlistApi.addItem(1, 'stock:AAPL')).rejects.toMatchObject({
    status: 409,
    message: 'Asset is already on this watchlist',
  });

  respond(422, { detail: [{ msg: 'String should have at most 80 characters' }] });
  await expect(watchlistApi.create('x')).rejects.toThrow('at most 80 characters');
});

test('an unreachable backend gives a readable error', async () => {
  fetchMock.mockRejectedValue(new TypeError('Network request failed'));

  const error = await watchlistApi.list().catch((e) => e);
  expect(error).toBeInstanceOf(HttpError);
  expect(error).toMatchObject({ status: null, message: 'Could not reach the server' });
});
