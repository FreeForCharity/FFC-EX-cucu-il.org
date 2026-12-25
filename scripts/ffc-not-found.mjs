#!/usr/bin/env node
// The live site's "page not found" page was the search layout with a "No Results
// Found" message. This rebuilds it from the exported search page. GitHub Pages
// serves out/404.html at any address, so a <base> tag makes every relative link
// start at the site root.
// Usage (after next build): node scripts/ffc-not-found.mjs out
import { existsSync, readFileSync, writeFileSync } from 'node:fs'
import { join, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'

const MESSAGE =
  '<article class="et_pb_post not_found"><div class="entry">' +
  '<h1 class="not-found-title">No Results Found</h1>' +
  '<p>The page you requested could not be found. Try refining your search, or use the ' +
  'navigation above to locate the post.</p></div></article></div>'

export function notFoundPage(searchHtml, basePath = '') {
  const base = `/${String(basePath).replace(/^\/+|\/+$/g, '')}/`.replace('//', '/')
  const start = searchHtml.indexOf('<div id="ffc-results"')
  const end = searchHtml.indexOf('<div id="sidebar">')
  if (start < 0 || end < start) throw new Error('ffc-not-found: the search page has changed')
  return (searchHtml.slice(0, start) + MESSAGE + searchHtml.slice(end))
    .replace('<script src="ffc-search.js" defer></script>', '')
    .replace(/<link rel="canonical"[^>]*>\s*/i, '')
    .replace(/<title>Search \|/, '<title>Page not found |')
    .replace(/content="Search \|/, 'content="Page not found |')
    .replace(/(["'(\s])\.\.\/(?=["'])/g, '$1./')
    .replace(/(["'(\s,])\.\.\//g, '$1')
    .replace(/<head\b[^>]*>/i, (tag) => `${tag}\n<base href="${base}" />`)
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const outDir = resolve(process.argv[2] || 'out')
  const search = readFileSync(join(outDir, 'search', 'index.html'), 'utf8')
  const page = notFoundPage(search, process.env.NEXT_PUBLIC_BASE_PATH || '')
  for (const file of [join(outDir, '404.html'), join(outDir, '404', 'index.html')]) {
    if (!existsSync(file)) continue
    writeFileSync(file, page)
    console.log(`[ffc-not-found] ${file} is in the site design`)
  }
}
