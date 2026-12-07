import { chatWithTwin, chatWithTwinV2, readChatInput, recoverTwinReply, twinErrorResponse, type TwinChatInput } from '@/lib/twin';

export const runtime = 'nodejs';
export const dynamic = 'force-dynamic';
export const maxDuration = 40;

const FASTAPI_TIMEOUT_MS = 15_000;

function parseFastApiUrl(raw: string | undefined): string | undefined {
  const trimmed = raw?.trim();
  if (!trimmed) return undefined;
  try {
    const parsed = new URL(trimmed);
    if (!['http:', 'https:'].includes(parsed.protocol) || parsed.username || parsed.password || parsed.search || parsed.hash) {
      return undefined;
    }
    return parsed.href.replace(/\/+$/, '');
  } catch {
    return undefined;
  }
}

async function tryFastApiBackend(
  baseUrl: string,
  input: TwinChatInput,
  requestSignal: AbortSignal,
): Promise<{ ok: true; data: unknown } | { ok: false; guardrail?: { code: string; error: string } }> {
  const controller = new AbortController();
  const onAbort = () => controller.abort();
  requestSignal.addEventListener('abort', onAbort, { once: true });
  const timer = setTimeout(() => controller.abort(), FASTAPI_TIMEOUT_MS);

  try {
    const response = await fetch(`${baseUrl}/chat`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(input),
      signal: controller.signal,
    });

    if (response.status === 403) {
      const payload = await response.json().catch(() => null);
      const detail = payload && typeof payload === 'object' && 'detail' in payload ? payload.detail : payload;
      const errorText = detail && typeof detail === 'object' && 'error' in detail && typeof detail.error === 'string'
        ? detail.error
        : 'Please ask about Yousef’s public portfolio, career, projects, or skills.';
      return { ok: false, guardrail: { code: 'guardrail', error: errorText } };
    }

    if (!response.ok) return { ok: false };
    const data = await response.json().catch(() => null);
    if (!data || typeof data !== 'object' || !('response' in data) || typeof data.response !== 'string' || !data.response.trim()) {
      return { ok: false };
    }
    return { ok: true, data };
  } catch {
    return { ok: false };
  } finally {
    clearTimeout(timer);
    requestSignal.removeEventListener('abort', onAbort);
  }
}

export async function POST(request: Request) {
  let input: TwinChatInput | undefined;
  try {
    input = await readChatInput(request);

    const fastApiUrl = parseFastApiUrl(process.env.FASTAPI_BACKEND_URL);
    if (fastApiUrl) {
      const proxied = await tryFastApiBackend(fastApiUrl, input, request.signal);
      if (proxied.ok) {
        return Response.json(proxied.data, { headers: { 'Cache-Control': 'no-store' } });
      }
      if (proxied.guardrail) {
        return Response.json(proxied.guardrail, { status: 403, headers: { 'Cache-Control': 'no-store' } });
      }
      if (request.signal.aborted) {
        throw new Error('Request cancelled');
      }
    }

    if (process.env.GEMINI_API_KEY?.trim()) {
      const v2Reply = await chatWithTwinV2(input, request.signal);
      return Response.json(v2Reply, { headers: { 'Cache-Control': 'no-store' } });
    }

    const reply = await chatWithTwin(input, request.signal);
    return Response.json(reply, { headers: { 'Cache-Control': 'no-store' } });
  } catch (error) {
    const recovered = input && !request.signal.aborted ? recoverTwinReply(input, error) : undefined;
    if (recovered) return Response.json(recovered, { headers: { 'Cache-Control': 'no-store' } });
    return twinErrorResponse(error);
  }
}
