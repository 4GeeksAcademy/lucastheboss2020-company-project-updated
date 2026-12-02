import type { NextRequest } from "next/server";
import { proxyManagerRequest } from "../manager-proxy";

interface IncidentRouteContext {
  params: Promise<{ id: string }>;
}

export async function GET(request: NextRequest, { params }: IncidentRouteContext) {
  return proxyManagerRequest(request, `/api/incidents/${encodeURIComponent((await params).id)}`);
}
