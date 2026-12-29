#!/usr/bin/env bash
# Baut omc19.js (Verschlüsselungs-Bibliotheken) aus den npm-Paketen. Aufruf: bash omc19.sh
set -euo pipefail
npm i --no-save @noble/post-quantum@0.8.1 @noble/hashes@2.5.1 @noble/ciphers@2.5.0 hash-wasm@4.13.0 esbuild@0.28.0
cat > omc19-ein.js <<'J'
import {ml_kem768} from "@noble/post-quantum/ml-kem.js";
import {xchacha20poly1305} from "@noble/ciphers/chacha.js";
import {sha256} from "@noble/hashes/sha2.js";
import {argon2id} from "hash-wasm";
window.OMC={ml_kem768,xchacha20poly1305,sha256,argon2id};
J
npx esbuild omc19-ein.js --bundle --minify --format=iife --target=es2022 --charset=utf8 --legal-comments=eof --outfile=omc19-roh.js
{ printf '/* @noble/post-quantum 0.8.1, @noble/ciphers 2.5.0, @noble/hashes 2.5.1 (MIT, Paul Miller), hash-wasm 4.13.0 (MIT, Dani Biró) */\n'; cat omc19-roh.js; printf '\n'; } > omc19.js
sha256sum omc19.js
