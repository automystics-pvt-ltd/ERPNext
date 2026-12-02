#!/usr/bin/env node
import { createServer } from "node:http";
import { readFile, stat } from "node:fs/promises";
import { extname, join, normalize } from "node:path";
import { fileURLToPath } from "node:url";

const here = fileURLToPath(new URL(".", import.meta.url));
const PUBLIC = join(here, "public");
const FIXTURES = join(here, "fixtures");
const ASSETS = process.env.ERPNEXT_ASSETS_ROOT || join(process.env.HOME || "/home/ubuntu", "erpnext-bench/sites");
const PORT = Number(process.env.PORT || 8000);
const HOST = "0.0.0.0";

const TYPES = {
  ".html": "text/html; charset=utf-8",
  ".js": "text/javascript; charset=utf-8",
  ".css": "text/css; charset=utf-8",
  ".json": "application/json; charset=utf-8",
  ".svg": "image/svg+xml",
  ".woff2": "font/woff2",
};

function send(res, status, body, type = "text/plain; charset=utf-8") {
  res.writeHead(status, {
    "content-type": type,
    "cache-control": "no-store",
    "access-control-allow-origin": "*",
  });
  res.end(body);
}

async function sendFile(res, file) {
  const body = await readFile(file);
  send(res, 200, body, TYPES[extname(file)] || "application/octet-stream");
}

async function readFixture(name) {
  return JSON.parse(await readFile(join(FIXTURES, name), "utf8"));
}

const server = createServer(async (req, res) => {
  try {
    const url = new URL(req.url || "/", `http://${req.headers.host || "localhost"}`);
    if (url.pathname === "/health") return send(res, 200, "ok\n");

    if (url.pathname === "/" || url.pathname === "/index.html") {
      return sendFile(res, join(PUBLIC, "index.html"));
    }

    if (url.pathname === "/app.js" || url.pathname === "/app.css") {
      return sendFile(res, join(PUBLIC, url.pathname.slice(1)));
    }

    if (url.pathname === "/fixtures/modules.json") {
      return sendFile(res, join(FIXTURES, "modules.json"));
    }

    if (url.pathname.startsWith("/api/v2/method/erpnext.projects.doctype.project.project_overview")) {
      return send(res, 200, JSON.stringify({ data: await readFixture("overview.json") }), TYPES[".json"]);
    }

    if (url.pathname.startsWith("/api/v2/method/erpnext.projects.doctype.project.costing.accounts")) {
      return send(res, 200, JSON.stringify({ data: await readFixture("accounts.json") }), TYPES[".json"]);
    }

    if (url.pathname.startsWith("/api/v2/method/erpnext.projects.doctype.project.costing")) {
      return send(res, 200, JSON.stringify({ data: await readFixture("costing.json") }), TYPES[".json"]);
    }

    if (url.pathname.startsWith("/assets/")) {
      const relative = normalize(url.pathname.slice("/assets/".length)).replace(/^(\.\.(\/|\\|$))+/, "");
      const file = join(ASSETS, "assets", relative);
      const info = await stat(file);
      if (!info.isFile()) return send(res, 404, "not found\n");
      return sendFile(res, file);
    }

    return send(res, 404, "not found\n");
  } catch (error) {
    send(res, 500, `${error.message}\n`);
  }
});

server.listen(PORT, HOST, () => {
  console.log(`Automystics ERPNext workspace at http://127.0.0.1:${PORT}`);
});
