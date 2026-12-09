# Panduan Kontribusi Starkiller

Terima kasih sudah mau berkontribusi di Starkiller!

## Syarat
- Node.js 22+
- pnpm 11.1.2
- Termux (kalau di Android) / Terminal

## Cara Jalanin Project
  pnpm install
  pnpm dev

## Cara Berkontribusi
1. Fork repo ini.
2. Buat branch baru:
   - Fitur: git checkout -b feat/nama-fitur
   - Perbaikan bug: git checkout -b fix/nama-bug
   - Dokumentasi: git checkout -b docs/apa-yang-diubah
3. Commit dengan pesan jelas:
   git commit -m "feat: menambahkan dark mode"
4. Push: git push origin feat/nama-fitur
5. Buat Pull Request ke branch main.

## Sebelum Bikin PR, Wajib Cek
- pnpm install jalan tanpa error
- pnpm dev jalan
- pnpm lint lolos
- pnpm format:check lolos
- pnpm test:unit:run lolos
- pnpm test:e2e lolos
- pnpm build lolos

## Pengujian
  pnpm install
  pnpm lint
  pnpm format:check
  pnpm test:unit:run
  pnpm test:e2e
  pnpm build
