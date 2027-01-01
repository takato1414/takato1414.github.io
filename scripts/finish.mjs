import { renameSync, rmdirSync } from 'node:fs';
// Astro treats the nested 404 as a regular page. Retain the existing English error URL.
renameSync('dist/en/404/index.html','dist/en/404.html');
rmdirSync('dist/en/404');
