// Tek dosyalık, internetsiz açılan pedal_simulasyonu.html üretir:  npm run derle
//   1. Leonardo'daki C++ çekirdeğini WebAssembly'ye derler (clang + Rust ile gelen wasm-ld)
//   2. Sayfanın JavaScript parçalarını birleştirir
//   3. Hepsini sayfa.html kalıbının içine gömer
import { execFileSync } from 'node:child_process';
import { globSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { build } from 'esbuild';

const BURASI = import.meta.dirname;
const oku = (yol) => readFileSync(join(BURASI, yol), 'utf8');

// clang, wasm-ld'yi bu klasörde arar
function baglayiciKlasoru() {
  const kok = execFileSync('rustc', ['--print', 'sysroot'], { encoding: 'utf8' }).trim();
  const [yol] = globSync(join(kok, 'lib/rustlib/*/bin/gcc-ld/wasm-ld'));
  if (!yol) throw new Error('wasm-ld bulunamadı; Rust (rustup) kurulu olmalı.');
  return dirname(yol);
}

export function cekirdegiDerle() {
  mkdirSync(join(BURASI, 'yapi'), { recursive: true });
  execFileSync('clang++', [
    '--target=wasm32', '-std=c++17', '-O2', '-Wall', '-Wextra',
    '-ffreestanding', '-nostdlib', '-fno-exceptions', '-fno-rtti',
    `-B${baglayiciKlasoru()}`, '-Wl,--no-entry',
    join(BURASI, 'kopru/kopru.cpp'), ...globSync(join(BURASI, '../src/cekirdek/*.cpp')),
    '-o', join(BURASI, 'yapi/cekirdek.wasm'),
  ], { stdio: 'inherit' });
}

async function sayfayiDerle() {
  const { outputFiles } = await build({
    entryPoints: [join(BURASI, 'kaynak/ana.js')],
    bundle: true, minify: true, format: 'esm', write: false, charset: 'utf8',
    loader: { '.wasm': 'binary' }, legalComments: 'inline',
  });
  const kod = outputFiles[0].text.replaceAll('</script', '<\\/script');
  // Değiştirme işlevle yapılır; metin içindeki $ işaretleri bozulmasın
  const html = oku('kaynak/sayfa.html')
    .replace('/*STIL*/', () => oku('kaynak/stil.css'))
    .replace('/*KOD*/', () => kod);
  writeFileSync(join(BURASI, 'pedal_simulasyonu.html'), html);
  console.log(`pedal_simulasyonu.html ${(html.length / 1e6).toFixed(1)} MB`);
}

cekirdegiDerle();
if (!process.argv.includes('--yalniz-cekirdek')) await sayfayiDerle();
