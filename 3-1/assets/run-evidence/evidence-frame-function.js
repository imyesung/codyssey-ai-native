const answer = msg.payload;
if (!answer || !Array.isArray(answer.frames) || typeof answer.evidence !== 'string') {
  msg.payload = { outcome: 'invalid_input' };
  return msg;
}
// Match explicit English references only; this is not a visual judgment.
const named = new Set();
for (const m of answer.evidence.matchAll(/\bframes?\s+(\d+)(?:\s*(?:,|and|to|through)\s*(\d+))?/gi)) {
  named.add(Number(m[1]));
  if (m[2]) named.add(Number(m[2]));
}
const extra = [...named].filter(n => !answer.frames.includes(n)).sort((a,b) => a-b);
msg.payload = { outcome: extra.length ? 'review_frame_reference' : 'no_explicit_mismatch', extra };
return msg;
