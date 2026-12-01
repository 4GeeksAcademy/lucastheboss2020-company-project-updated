import { NextRequest } from "next/server";
import { GET as results } from "../../app/api/incidents/results/route";
import { GET as latestExport } from "../../app/api/incidents/results/export/route";
import { GET as exportById } from "../../app/api/incidents/results/[id]/export/route";
import { POST as analyze } from "../../app/api/incidents/analyze/route";

describe("Incident analysis authorization", () => {
  afterEach(() => jest.restoreAllMocks());
  test("anonymous callers cannot list, export, or invoke analysis", async () => {
    const request = new NextRequest("http://localhost/api/incidents/results");
    for (const response of [await results(request), await latestExport(request),
      await exportById(request, { params: Promise.resolve({ id: "foreign-id" }) }), await analyze(request)]) {
      expect(response.status).toBe(401);
    }
  });
  test.each([[200, 200], [401, 401], [403, 401], [500, 503]])(
    "token verification returning %i produces %i", async (backendStatus, expected) => {
      jest.spyOn(global, "fetch").mockResolvedValue(new Response("{}", { status: backendStatus }));
      const response = await results(new NextRequest("http://localhost/api/incidents/results", {
        headers: { Authorization: "Bearer synthetic-fixture-token" },
      }));
      expect(response.status).toBe(expected);
    });
});
