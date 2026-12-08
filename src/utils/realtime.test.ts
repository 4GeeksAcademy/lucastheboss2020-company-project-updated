import { EventParser, reconnectDelay, watchRfpEvents } from "./realtime";

test("SSE parser preserves split frames, comments, CRLF and multiline JSON data", () => {
  const parser = new EventParser();
  expect(parser.push(": heart")).toEqual([]);
  expect(parser.push("beat\r\n\r\nid: 42\r\nevent: rfp_ticket_cre")).toEqual([]);
  expect(parser.push('ated\r\ndata: {"ticket_id":\r\ndata: "a"}\r\n\r')).toEqual([]);
  expect(parser.push("\n")).toEqual([{ event: "rfp_ticket_created", id: "42", data: '{"ticket_id":\n"a"}' }]);
});

test("SSE parser emits multiple frames and bounds malformed input", () => {
  const parser = new EventParser();
  expect(parser.push("data: one\n\ndata: two\n\n").map(e => e.data)).toEqual(["one", "two"]);
  expect(() => parser.push("x".repeat(65537))).toThrow();
});

test("reconnect delays increase and remain bounded", () => {
  jest.spyOn(Math, "random").mockReturnValue(0);
  expect([0, 1, 2, 3, 9].map(reconnectDelay)).toEqual([1000, 2000, 4000, 8000, 30000]);
  jest.restoreAllMocks();
});

test("a dropped fetch stream reconnects with the last acknowledged event cursor", async () => {
  jest.useFakeTimers();
  const controller = new AbortController();
  const encoder = new TextEncoder();
  const received: string[] = [], states: string[] = [];
  const response = (wire: string) => new Response(new ReadableStream({
    start(stream) { stream.enqueue(encoder.encode(wire)); stream.close(); },
  }), { headers: { "content-type": "text/event-stream" } });
  const fetcher = jest.spyOn(global, "fetch")
    .mockResolvedValueOnce(response('event: stream_ready\ndata: {"cursor":4}\n\nid: 5\nevent: rfp_ticket_created\ndata: {"ticket_id":"first"}\n\n'))
    .mockResolvedValueOnce(response('event: stream_ready\ndata: {"cursor":5}\n\nid: 6\nevent: rfp_ticket_created\ndata: {"ticket_id":"missed"}\n\n'));
  const work = watchRfpEvents(controller.signal, async event => {
    if (event.event === "rfp_ticket_created") {
      received.push(JSON.parse(event.data).ticket_id);
      if (received.length === 2) controller.abort();
    }
  }, value => states.push(value));
  await jest.advanceTimersByTimeAsync(2000);
  await work;
  expect(received).toEqual(["first", "missed"]);
  expect(fetcher.mock.calls[1][0]).toBe("/api/backend/rfp/events?after=5");
  expect(states).toContain("Connection interrupted — retrying…");
  fetcher.mockRestore(); jest.useRealTimers();
});
