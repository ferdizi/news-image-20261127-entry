// THE FRIDAY WORLD - entrypoint: place the finished front page in the output folder.
import { cpSync, mkdirSync } from "node:fs";
import { dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const target = process.env.MAKEFUN_OUTPUT_DIR ?? resolve(here, "output");
mkdirSync(target, { recursive: true });
cpSync(resolve(here, "entry.png"), resolve(target, "entry.png"));
