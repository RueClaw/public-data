// Finds the Anatomy drawing kit (https://github.com/wheresryan22/anatomy, MIT).
// Set ANATOMY_DIR to a checkout; the default is the usual skill folder.
import { homedir } from 'node:os';
import { join } from 'node:path';
import { pathToFileURL } from 'node:url';
export const ANATOMY = process.env.ANATOMY_DIR || join(homedir(), '.claude/skills/anatomy');
const load = f => import(pathToFileURL(join(ANATOMY, 'kit', f)));
export const k = await load('iso-kit.mjs');
export const G = await load('lathe.mjs');
