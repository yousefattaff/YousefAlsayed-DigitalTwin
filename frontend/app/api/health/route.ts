import { getTwinHealth, twinErrorResponse } from '@/lib/twin';

export const runtime = 'nodejs';
export const dynamic = 'force-dynamic';
export const maxDuration = 40;

export async function GET() {
  try {
    return Response.json({
      ...getTwinHealth(),
      ...(process.env.FASTAPI_BACKEND_URL?.trim() ? { fastapi_configured: true } : {}),
      ...(process.env.GEMINI_API_KEY?.trim() ? { v2_gemini_enabled: true } : {}),
      timestamp: new Date().toISOString(),
    }, { headers: { 'Cache-Control': 'no-store' } });
  } catch (error) {
    return twinErrorResponse(error);
  }
}
