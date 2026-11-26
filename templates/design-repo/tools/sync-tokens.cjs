#!/usr/bin/env node
// Setelah Style Dictionary jalan: salin build/css/tokens.css ke prototypes/shared/tokens.css
// dan bangkitkan ulang docs/tokens.html. Dipanggil oleh `npm run tokens`.
const fs = require('fs');
const path = require('path');
const { execFileSync } = require('child_process');
const root = path.resolve(__dirname, '..');
fs.copyFileSync(path.join(root, 'build/css/tokens.css'), path.join(root, 'prototypes/shared/tokens.css'));
execFileSync('python3', [path.join(__dirname, 'gen-token-docs.py')], { stdio: 'inherit' });
console.log('ok: prototypes/shared/tokens.css dan docs/tokens.html diperbarui');
