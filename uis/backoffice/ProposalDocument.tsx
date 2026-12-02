import type { ReactNode } from "react";
import styles from "./ProposalDocument.module.css";

// Render a small document-oriented Markdown subset as React text. Never execute
// model-provided HTML, scripts, image URLs or link protocols.
function inline(text: string): ReactNode {
  return text.split(/(\*\*[^*]+\*\*)/g).map((part, i) =>
    part.startsWith("**") && part.endsWith("**")
      ? <strong key={i}>{part.slice(2, -2)}</strong> : part,
  );
}

export default function ProposalDocument({ content }: { content: string }) {
  const lines = content.replace(/\r/g, "").split("\n");
  const nodes: ReactNode[] = [];
  for (let i = 0; i < lines.length; i++) {
    const text = lines[i].trim();
    if (!text || /^---+$/.test(text)) continue;
    const heading = /^(#{1,6})\s+(.+)$/.exec(text);
    if (heading) {
      const Tag = heading[1].length <= 2 ? "h3" : "h4";
      nodes.push(<Tag key={i}>{inline(heading[2])}</Tag>);
    } else if (text.includes("|") && /^\s*\|?\s*:?-{3}/.test(lines[i + 1] || "")) {
      const cells = (line: string) => line.trim().replace(/^\||\|$/g, "").split("|").map(v => v.trim());
      const header = cells(text), rows: string[][] = [];
      const key = i;
      i += 2;
      while (i < lines.length && lines[i].includes("|")) rows.push(cells(lines[i++]));
      i--;
      nodes.push(<div className={styles.table} key={key}><table><thead><tr>{header.map((cell, j) => <th key={j}>{inline(cell)}</th>)}</tr></thead><tbody>{rows.map((row, j) => <tr key={j}>{row.map((cell, k) => <td key={k}>{inline(cell)}</td>)}</tr>)}</tbody></table></div>);
    } else if (/^[-*]\s+/.test(text)) {
      const items: string[] = [], key = i;
      while (i < lines.length && /^\s*[-*]\s+/.test(lines[i])) items.push(lines[i++].replace(/^\s*[-*]\s+/, ""));
      i--;
      nodes.push(<ul key={key}>{items.map((item, j) => <li key={j}>{inline(item)}</li>)}</ul>);
    } else {
      nodes.push(<p key={i}>{inline(text)}</p>);
    }
  }
  return <div className={styles.document}>{nodes}</div>;
}
