import { spawnSync } from "node:child_process";
import { createRequire } from "node:module";

const args = process.argv.slice(2);
if (args.some((arg) => arg === "--hostname" || arg.startsWith("--hostname=") || arg.startsWith("-H"))) {
  throw new Error("The development server binds to 127.0.0.1. Use --port to choose a different port.");
}

const require = createRequire(import.meta.url);
const result = spawnSync(process.execPath, [
  require.resolve("next/dist/bin/next"), "dev", "--hostname", "127.0.0.1", ...args,
], {
  stdio: "inherit",
});
if (result.error) throw result.error;
process.exitCode = result.status ?? 1;
