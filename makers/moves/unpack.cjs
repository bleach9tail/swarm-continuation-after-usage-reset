// The clips come squeezed (EXT_meshopt_compression). This writes them out plain, so clips.py can read them.
//   npm i meshoptimizer   (in any folder, then point NODE_PATH at its node_modules)
//   node makers/moves/unpack.cjs <mesh2motion-app folder> <output folder>
const fs = require('fs'), path = require('path'), { MeshoptDecoder } = require('meshoptimizer/decoder');
(async () => { await MeshoptDecoder.ready; const [, , src, out] = process.argv, dir = path.join(src, 'static/assets/human/animations'); fs.mkdirSync(out, { recursive: true });
  for (const f of fs.readdirSync(dir).filter(f => f.endsWith('.glb'))) { const b = fs.readFileSync(path.join(dir, f)), n = b.readUInt32LE(12), j = JSON.parse(b.subarray(20, 20 + n)), bin = b.subarray(28 + n), parts = []; let at = 0;
    for (const v of j.bufferViews) { const e = v.extensions?.EXT_meshopt_compression; let d; if (e) { d = new Uint8Array(e.count * e.byteStride); MeshoptDecoder.decodeGltfBuffer(d, e.count, e.byteStride, bin.subarray(e.byteOffset || 0, (e.byteOffset || 0) + e.byteLength), e.mode, e.filter); } else d = bin.subarray(v.byteOffset || 0, (v.byteOffset || 0) + v.byteLength); parts.push(Buffer.from(d)); v.byteOffset = at; v.stride = e?.byteStride || v.byteStride || 0; at += d.length; }
    fs.writeFileSync(path.join(out, f.replace('.glb', '.json')), JSON.stringify(j)); fs.writeFileSync(path.join(out, f.replace('.glb', '.bin')), Buffer.concat(parts)); } })();
