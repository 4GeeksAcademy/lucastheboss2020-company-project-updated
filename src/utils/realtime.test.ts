import { EventParser, reconnectDelay } from "./realtime";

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
