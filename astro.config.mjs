import { defineConfig } from 'astro/config';

export default defineConfig({
  site:'https://www.takatohorii.jp/',
  output:'static',
  publicDir:'./generated/static',
  outDir:'./dist',
  trailingSlash:'always',
  build:{inlineStylesheets:'never',concurrency:4},
  devToolbar:{enabled:false}
});
