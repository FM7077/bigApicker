import { cpSync, existsSync, mkdirSync, rmSync } from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const frontendDir = path.resolve(__dirname, "..");
const exportDir = path.join(frontendDir, "out");
const targetDir = process.env.BIGAPICKER_STATIC_OUTPUT
  ? path.resolve(frontendDir, process.env.BIGAPICKER_STATIC_OUTPUT)
  : path.resolve(frontendDir, "..", "backend", "static");

if (!existsSync(exportDir)) {
  throw new Error(`Next export output not found: ${exportDir}`);
}

rmSync(targetDir, { recursive: true, force: true });
mkdirSync(targetDir, { recursive: true });
cpSync(exportDir, targetDir, { recursive: true });

console.log(`Static frontend synced to ${targetDir}`);
