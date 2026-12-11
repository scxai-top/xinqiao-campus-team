import { mkdir, readFile, writeFile } from 'node:fs/promises'
import { spawnSync } from 'node:child_process'
import { resolve, join } from 'node:path'
import { createHash } from 'node:crypto'
import { zipSync, strToU8 } from '../dsh-plugin/node_modules/fflate/esm/index.mjs'
const manifest=JSON.parse(await readFile(resolve('dsh-plugin/package.json'),'utf8'))
const out=resolve(`artifacts/native-${manifest.version}`)
await mkdir(out,{recursive:true})
const result=spawnSync(process.platform==='win32'?'npm.cmd':'npm',['pack','--ignore-scripts','--json','--pack-destination',out],{cwd:resolve('dsh-plugin'),encoding:'utf8',shell:false})
if(result.status!==0)throw new Error(result.stderr)
const packed=JSON.parse(result.stdout)[0]
const bytes=await readFile(join(out,packed.filename))
await writeFile(join(out,'SHA256SUMS'),`${createHash('sha256').update(bytes).digest('hex')}  ${packed.filename}\n`)
const prefix=`xinqiao-dsh-campus-${manifest.version}`
const entries={
  [`${prefix}/${packed.filename}`]:new Uint8Array(bytes),
  [`${prefix}/SHA256SUMS`]:new Uint8Array(await readFile(join(out,'SHA256SUMS'))),
  [`${prefix}/README.md`]:new Uint8Array(await readFile('README.md')),
  [`${prefix}/NOTICE`]:new Uint8Array(await readFile('dsh-plugin/NOTICE')),
  [`${prefix}/install-macos.command`]:[new Uint8Array(await readFile('scripts/install-macos.command')),{os:3,attrs:(0o100755<<16)>>>0}],
  [`${prefix}/install-windows.ps1`]:new Uint8Array(await readFile('scripts/install-windows.ps1')),
}
await writeFile(join(out,prefix+'.zip'),zipSync(entries,{level:6}))
console.log(join(out,packed.filename))
