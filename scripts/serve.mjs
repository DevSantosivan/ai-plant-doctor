import { createServer } from 'node:http';
import { createServer as createSecureServer } from 'node:https';
import { readFile } from 'node:fs/promises';
import { resolve, sep, extname } from 'node:path';

const root = resolve('dist/plant-doctor/browser');
const types = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.webmanifest': 'application/manifest+json', '.svg': 'image/svg+xml', '.png': 'image/png', '.bin': 'application/octet-stream', '.woff2': 'font/woff2' };
async function serve(req, res) {
  try {
    const url = new URL(req.url, 'http://localhost');
    const path = resolve(root, '.' + decodeURIComponent(url.pathname === '/' ? '/index.html' : url.pathname));
    if (!path.startsWith(root + sep)) throw new Error('Invalid path');
    const bytes = await readFile(path);
    res.writeHead(200, { 'Content-Type': types[extname(path)] ?? 'application/octet-stream', 'Cache-Control': 'no-cache', 'X-Content-Type-Options': 'nosniff' }).end(bytes);
  } catch {
    res.writeHead(404).end('File not found');
  }
}
const tls = process.env.PLANT_TLS_KEY && process.env.PLANT_TLS_CERT;
const server = tls ? createSecureServer({ key: await readFile(process.env.PLANT_TLS_KEY), cert: await readFile(process.env.PLANT_TLS_CERT) }, serve) : createServer(serve);
const host = process.env.PLANT_HOST ?? '127.0.0.1';
const port = Number(process.env.PLANT_PORT ?? 4200);
server.listen(port, host, () => console.log(`AI Plant Doctor · ${tls ? 'https' : 'http'}://${host}:${port}`));
