/* Works out a file's SHA-256 in the background, a few megabytes at a time. The browser's own
   crypto.subtle is quicker but needs the whole file in memory at once, which is too much for a small
   phone and a 200 MB app, so it only does the smaller files. Nothing is sent anywhere. */
const K = new Int32Array(64), START = new Int32Array(8);
{
  // The constants are the fractions of the square and cube roots of the first primes.
  const fraction = x => (x - Math.floor(x)) * 4294967296 | 0;
  for (let n = 2, i = 0; i < 64; n++) {
    let prime = true;
    for (let d = 2; d * d <= n; d++) if (n % d === 0) { prime = false; break; }
    if (!prime) continue;
    if (i < 8) START[i] = fraction(n ** (1 / 2));
    K[i++] = fraction(Math.cbrt(n));
  }
}

const words = new Int32Array(64);
function blocks(state, bytes, end) {
  const w = words, k = K;
  let [h0, h1, h2, h3, h4, h5, h6, h7] = state;
  for (let at = 0; at < end; at += 64) {
    for (let i = 0, p = at; i < 16; i++, p += 4) w[i] = bytes[p] << 24 | bytes[p + 1] << 16 | bytes[p + 2] << 8 | bytes[p + 3];
    for (let i = 16; i < 64; i++) {
      const x = w[i - 15], y = w[i - 2];
      w[i] = w[i - 16] + w[i - 7] + ((x >>> 7 | x << 25) ^ (x >>> 18 | x << 14) ^ x >>> 3)
        + ((y >>> 17 | y << 15) ^ (y >>> 19 | y << 13) ^ y >>> 10) | 0;
    }
    let a = h0, b = h1, c = h2, d = h3, e = h4, f = h5, g = h6, h = h7;
    for (let i = 0; i < 64; i++) {
      const t1 = h + ((e >>> 6 | e << 26) ^ (e >>> 11 | e << 21) ^ (e >>> 25 | e << 7)) + (e & f ^ ~e & g) + k[i] + w[i] | 0;
      const t2 = ((a >>> 2 | a << 30) ^ (a >>> 13 | a << 19) ^ (a >>> 22 | a << 10)) + (a & b ^ a & c ^ b & c) | 0;
      h = g; g = f; f = e; e = d + t1 | 0; d = c; c = b; b = a; a = t1 + t2 | 0;
    }
    h0 = h0 + a | 0; h1 = h1 + b | 0; h2 = h2 + c | 0; h3 = h3 + d | 0;
    h4 = h4 + e | 0; h5 = h5 + f | 0; h6 = h6 + g | 0; h7 = h7 + h | 0;
  }
  state.set([h0, h1, h2, h3, h4, h5, h6, h7]);
}

const SMALL = 80e6;
const hex = bytes => [...bytes].map(b => b.toString(16).padStart(2, '0')).join('');

async function sha256(file, progress) {
  if (file.size <= SMALL && globalThis.crypto?.subtle) {
    try { return hex(new Uint8Array(await crypto.subtle.digest('SHA-256', await file.arrayBuffer()))); } catch {} // Too big for this device after all.
  }
  const PIECE = 2 * 1024 * 1024; // a multiple of 64
  const state = Int32Array.from(START);
  const whole = file.size - file.size % 64;
  for (let at = 0; at < whole; at += PIECE) {
    const end = Math.min(at + PIECE, whole);
    blocks(state, new Uint8Array(await file.slice(at, end).arrayBuffer()), end - at);
    progress(end / file.size);
  }
  // The end of the file, a single 1 bit, and the length in bits.
  const rest = new Uint8Array(await file.slice(whole).arrayBuffer());
  const last = new Uint8Array(rest.length < 56 ? 64 : 128);
  last.set(rest);
  last[rest.length] = 128;
  const view = new DataView(last.buffer);
  view.setUint32(last.length - 8, Math.floor(file.size / 536870912));
  view.setUint32(last.length - 4, file.size * 8 % 4294967296);
  blocks(state, last, last.length);
  return [...state].map(n => (n >>> 0).toString(16).padStart(8, '0')).join('');
}

onmessage = async ({ data: file }) => {
  try {
    postMessage({ sha256: await sha256(file, done => postMessage({ done })) });
  } catch {
    postMessage({ failed: true });
  }
};
