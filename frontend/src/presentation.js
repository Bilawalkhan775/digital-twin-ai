// Presentation only: never interpret model HTML as executable markup.
export function formatAnswer(content) {
  if (typeof content !== "string") return "";
  // Older model responses used HTML breaks inside GFM tables. Replace those
  // with plain-text separators without enabling raw HTML rendering.
  let fence = null;
  return content.split("\n").map((line) => {
    const marker = line.match(/^\s{0,3}(\x60{3,}|~{3,})/);
    if (marker) {
      if (!fence) fence = marker[1];
      else if (marker[1][0] === fence[0] && marker[1].length >= fence.length) fence = null;
      return line;
    }
    return !fence && line.trimStart().startsWith("|")
      ? line.replace(/[ \t]*\\?<br\s*\/?>[ \t]*/gi, "; ")
      : line;
  }).join("\n");
}

export function displaySources(sources) {
  if (!Array.isArray(sources)) return [];
  return sources.slice(0, 20).map((source, index) => ({
    number: index + 1,
    section: typeof source?.section === "string" && source.section.trim()
      ? source.section.trim() : "Section unavailable",
    file: typeof source?.source === "string" && source.source.trim()
      ? source.source.trim() : "File unavailable",
  }));
}
