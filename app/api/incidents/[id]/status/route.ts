import type { NextRequest } from "next/server";
import { proxyManagerRequest } from "../../manager-proxy";

interface IncidentStatusRouteContext {
  params: Promise<{ id: string }>;
}

export async function PATCH(request: NextRequest, { params }: IncidentStatusRouteContext) {
  return proxyManagerRequest(
    request,
    `/api/incidents/${encodeURIComponent((await params).id)}/status`,
  );
}
