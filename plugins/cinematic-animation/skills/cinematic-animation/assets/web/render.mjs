import fs from 'node:fs/promises';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {bundle} from '@remotion/bundler';
import {selectComposition,renderFrames} from '@remotion/renderer';

const [config, dest]=process.argv.slice(2);
if(!config||!dest) throw new Error('Usage: node render.mjs shot.json output-dir');
const props=JSON.parse(await fs.readFile(config,'utf8'));
const here=path.dirname(fileURLToPath(import.meta.url));
const serveUrl=await bundle({entryPoint:path.join(here,'src/index.jsx')});
const browserExecutable=process.env.CHROMIUM || undefined;
const chromiumOptions={gl:'swiftshader'};
const args={serveUrl,inputProps:props,browserExecutable,chromiumOptions};
const composition=await selectComposition({...args,id:'CinematicShot'});
const result=await renderFrames({...args,composition,outputDir:path.resolve(dest),imageFormat:'png',imageSequencePattern:'frame-[frame].[ext]',concurrency:1});
await result.cleanup?.();
