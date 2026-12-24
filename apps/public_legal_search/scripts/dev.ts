import { spawnSync } from "node:child_process";
import { createRequire } from "node:module";

const args = process.argv.slice(2);
const hasHostname = args.some((arg) => arg === "--hostname" || arg.startsWith("--hostname=") || arg.startsWith("-H"));

const require = createRequire(import.meta.url);
const result = spawnSync(process.execPath, [
  require.resolve("next/dist/bin/next"), "dev", ...(hasHostname ? [] : ["--hostname", "0.0.0.0"]), ...args,
], {
  stdio: "inherit",
});
if (result.error) throw result.error;
process.exitCode = result.status ?? 1;
