const p = msg.payload;
const frames = p && p.frames;
const evidence = p && p.evidence;

if (!Array.isArray(frames) || frames.length !== 2 ||
    frames.some(n => !Number.isSafeInteger(n) || n < 1) ||
    new Set(frames).size !== 2 ||
    typeof evidence !== "string" || !evidence.trim()) {
    msg.payload = { status: "invalid_input", extra: [] };
    return msg;
}

const selected = new Set(frames);
const extra = new Set();
const ordinals = [
    "first", "second", "third", "fourth", "fifth",
    "sixth", "seventh", "eighth", "ninth", "tenth"
];
const ord = "(?:" + ordinals.join("|") + "|[1-9][0-9]*(?:st|nd|rd|th))";
const noun = "(?:frame|picture)s?";

function add(n) {
    if (Number.isSafeInteger(n) && n > 0 && !selected.has(n)) extra.add(n);
}

function addOrdinal(token) {
    const i = ordinals.indexOf(token.toLowerCase());
    add(i >= 0 ? i + 1 : Number(token.slice(0, -2)));
}

// frame 3, picture #3
for (const m of evidence.matchAll(
    /\b(?:frame|picture)\s+#?\s*([1-9][0-9]*)(?![\w-]|\.\d)/gi
)) add(Number(m[1]));

// the third picture, 3rd frame. "third stone" does not match.
const single = new RegExp("(?:^|[^\\w-])(" + ord + ")\\s+" + noun + "\\b", "gi");
for (const m of evidence.matchAll(single)) addOrdinal(m[1]);

// between the second and the third picture: both ordinals share "picture".
const pair = new RegExp(
    "\\bbetween\\s+(?:the\\s+)?(" + ord + ")\\s+and\\s+(?:the\\s+)?(" +
    ord + ")\\s+" + noun + "\\b", "gi"
);
for (const m of evidence.matchAll(pair)) {
    addOrdinal(m[1]);
    addOrdinal(m[2]);
}

msg.payload = {
    status: extra.size ? "review_frame_reference" : "no_explicit_mismatch",
    extra: [...extra].sort((a, b) => a - b)
};
return msg;
