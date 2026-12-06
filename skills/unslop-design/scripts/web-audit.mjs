#!/usr/bin/env node
/**
 * web-audit.mjs — render a web page and audit its rendered UI.
 *
 * Rewritten for the unslop-perfected skill (original: marcosnovo/unslop-design,
 * MIT). Original `scripts/web-audit.mjs` was not present in the local skill
 * copy, so this file is a clean rewrite from the SKILL.md contract, not a copy.
 *
 * What it checks (per viewport, default 390 / 768 / 1280 px):
 *   - horizontal scroll (#57)
 *   - census of every size / color / radius / shadow / spacing value in use
 *   - computed text contrast, WCAG AA (4.5:1, 3:1 for large text) (#5)
 *   - small SVG / icon contrast, 3:1 (WCAG 1.4.11) (#5)
 *   - focus states: visible :focus-visible ring, or none (#53)
 *   - emoji in UI text (#33)
 *   - colored glows, gradient text, gradient fills (#32, #55, #30)
 *   - grayscale screenshot (CSS-filter render, see below)
 *   - whether type follows the reader's text size: the root font size is
 *     doubled and text that does not grow is reported (#2)
 *   - line length over 75 characters per line (#27)
 *   - justified or centered long text (#28)
 *   - big empty placeholder boxes (#35, #48)
 *   - touch targets under 24 px, and under the 44 pt checklist floor (#41)
 *   - color-scheme, transition: all, prefers-reduced-motion (#62, #63)
 *
 * CLI contract:
 *   node scripts/web-audit.mjs <url> [options]
 *     <url>            http(s) URL, file:// URL, or a local path to an .html file
 *     --widths 390,768,1280
 *                      Comma-separated viewport widths (default: 390,768,1280)
 *     --device iphone,iphone-se,pixel
 *                      Emulate a real phone (size, density, touch, safe areas).
 *                      Replaces --widths. May be repeated or comma-separated.
 *     --out <dir>      Write report.json and screenshots into <dir>
 *     --json           Print the machine-readable report as JSON
 *     --no-screenshot  Skip screenshots
 *     --timeout <ms>   Navigation timeout (default: 60000)
 *     --list-devices   Print the built-in device table and exit
 *     --help           Show this help
 *     --version        Print the version
 *
 * Output: a human-readable summary by default; --json prints the full report.
 * --out writes report.json plus one color and one grayscale screenshot per
 * viewport/device. Exit code 0 when the audit completes (findings do not
 * change it); 1 on a fatal error (page did not load, no browser); 2 on a
 * usage error. An audit whose viewports errored or whose page returned a
 * non-2xx HTTP status still exits 0, but the report carries `valid: false`
 * and `invalidReasons` — check that before trusting a score, and
 * unslop-score.py refuses to score such a report.
 *
 * Findings use the same rule ids as scripts/slop-scan.py --list-rules, so
 * scripts/unslop-score.py can combine a scan and an audit into one score:
 *   { "rule": "contrast-text", "fix": [5], "severity": "fail"|"warn",
 *     "where": "390px", "detail": "...", "count": 3 }
 *
 * Dependencies: node >= 18 and the `playwright` npm package plus a Chromium
 * build. Install with `npm install playwright && npx playwright install
 * chromium`. If `playwright` cannot be imported, this script also tries:
 *   1. require() with NODE_PATH (for globally or oddly installed packages),
 *   2. the directory in $PLAYWRIGHT_PACKAGE_PATH,
 * and otherwise exits with a clear message. If the default browser launch
 * fails (no matching Chromium in the Playwright cache), it retries with the
 * newest Chromium found under ~/.cache/ms-playwright, and honors
 * $PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH.
 *
 * Notes and honest limits:
 *   - The "grayscale screenshot" is a second screenshot taken with a
 *     `filter: grayscale(1)` style injected into the page, not a
 *     post-processed image. It shows whether hierarchy survives without
 *     color; it is not a pixel-identical grayscale conversion.
 *   - Device safe-area insets are documented constants for the named phone,
 *     not values Chromium emulates; the audit reports them, it does not
 *     render with them applied.
 *   - The "which font really rendered" line reports the computed font stack
 *     and whether a matching face is available (document.fonts), not a
 *     glyph-level font identification, and not proof a webfont loaded
 *     (system fonts report as available too).
 *   - Cross-origin stylesheets cannot be read from JS; the
 *     prefers-reduced-motion check reports how many stylesheets it could
 *     not inspect.
 *   - An audit is INVALID when any viewport errors or the page returns a
 *     non-2xx HTTP status: the report carries `valid: false` and
 *     `invalidReasons`, and unslop-score.py refuses to score it. A failed
 *     grayscale screenshot (strict CSP) is non-fatal: the gray pass is
 *     skipped and noted in the viewport's `screenshots` instead.
 *   - `transition-all` is only flagged when the `all` transition has a
 *     duration over zero; the CSS initial value alone does not count.
 */

import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { createRequire } from 'node:module';
import os from 'node:os';

const VERSION = '1.0.0';
const DEFAULT_WIDTHS = [390, 768, 1280];
const EMOJI_RE = /\p{Extended_Pictographic}/u;

/** Built-in device table. Safe-area insets are documented device constants. */
const DEVICES = {
  iphone: {
    name: 'iPhone 15',
    width: 393, height: 852, deviceScaleFactor: 3,
    isMobile: true, hasTouch: true,
    userAgent: 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1',
    safeArea: { top: 59, right: 0, bottom: 34, left: 0 },
    safeAreaNote: 'Dynamic Island; values are the device constants, not emulated by Chromium.',
  },
  'iphone-se': {
    name: 'iPhone SE (3rd gen)',
    width: 375, height: 667, deviceScaleFactor: 2,
    isMobile: true, hasTouch: true,
    userAgent: 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1',
    safeArea: { top: 20, right: 0, bottom: 0, left: 0 },
    safeAreaNote: 'Home-button device; no notch. Values are the device constants, not emulated by Chromium.',
  },
  pixel: {
    name: 'Pixel 7',
    width: 412, height: 915, deviceScaleFactor: 2.625,
    isMobile: true, hasTouch: true,
    userAgent: 'Mozilla/5.0 (Linux; Android 14; Pixel 7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36',
    safeArea: { top: 24, right: 0, bottom: 0, left: 0 },
    safeAreaNote: 'Top inset is the status bar height; values are the device constants, not emulated by Chromium.',
  },
};

const HELP = `web-audit.mjs ${VERSION} — render a page and audit its rendered UI.

Usage:
  node scripts/web-audit.mjs <url> [options]

  <url>            http(s) URL, file:// URL, or a local path to an .html file
  --widths 390,768,1280
                   Comma-separated viewport widths (default: 390,768,1280)
  --device iphone,iphone-se,pixel
                   Emulate a real phone (size, density, touch, safe areas).
                   Replaces --widths. Repeatable / comma-separated.
  --out <dir>      Write report.json and screenshots into <dir>
  --json           Print the machine-readable report as JSON
  --no-screenshot  Skip screenshots
  --timeout <ms>   Navigation timeout (default: 60000)
  --list-devices   Print the built-in device table and exit
  --help           Show this help
  --version        Print the version

Checks: horizontal scroll, value census (sizes/colors/radii/shadows/spacing),
text and icon contrast, focus states, emoji, glows, gradient text/fills,
grayscale screenshot, type growth with doubled root size, line length,
justified/centered long text, empty placeholder boxes, touch targets,
color-scheme, transition: all, prefers-reduced-motion.
Exit code: 0 audit done (findings do not change it; check "valid" in the
report — an audit with errored viewports or a non-2xx HTTP status is
INVALID and must not be scored), 1 fatal error, 2 usage error.
`;

// ---------------------------------------------------------------------------
// Small utilities (pure, no Playwright)
// ---------------------------------------------------------------------------

function fail(message, code = 1) {
  console.error(`web-audit: error: ${message}`);
  process.exit(code);
}

/** Parse an rgb()/rgba() string or #hex into {r, g, b, a}. Null if unparsable. */
function parseColor(value) {
  if (!value || typeof value !== 'string') return null;
  const v = value.trim().toLowerCase();
  if (v === 'transparent') return { r: 0, g: 0, b: 0, a: 0 };
  let m = v.match(/^#([0-9a-f]{3}|[0-9a-f]{6}|[0-9a-f]{8})$/);
  if (m) {
    let h = m[1];
    if (h.length === 3) h = [...h].map((c) => c + c).join('');
    const a = h.length === 8 ? parseInt(h.slice(6, 8), 16) / 255 : 1;
    return {
      r: parseInt(h.slice(0, 2), 16),
      g: parseInt(h.slice(2, 4), 16),
      b: parseInt(h.slice(4, 6), 16),
      a,
    };
  }
  m = v.match(/^rgba?\(\s*([\d.]+)[,\s]+([\d.]+)[,\s]+([\d.]+)(?:[,\s/]+([\d.]+))?\s*\)$/);
  if (m) {
    return {
      r: Number(m[1]), g: Number(m[2]), b: Number(m[3]),
      a: m[4] === undefined ? 1 : Number(m[4]),
    };
  }
  return null;
}

/** Composite a possibly translucent color over an opaque background. */
function compositeOver(fg, bg) {
  if (fg.a >= 1) return { r: fg.r, g: fg.g, b: fg.b };
  return {
    r: fg.r * fg.a + bg.r * (1 - fg.a),
    g: fg.g * fg.a + bg.g * (1 - fg.a),
    b: fg.b * fg.a + bg.b * (1 - fg.a),
  };
}

function relativeLuminance({ r, g, b }) {
  const f = (c) => {
    const s = c / 255;
    return s <= 0.04045 ? s / 12.92 : Math.pow((s + 0.055) / 1.055, 2.4);
  };
  return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b);
}

/** WCAG contrast ratio between two parsed colors (fg may be translucent). */
function contrastRatio(fg, bg) {
  const fgOpaque = compositeOver(fg, bg);
  const l1 = relativeLuminance(fgOpaque);
  const l2 = relativeLuminance(bg);
  const hi = Math.max(l1, l2);
  const lo = Math.min(l1, l2);
  return (hi + 0.05) / (lo + 0.05);
}

function toHex({ r, g, b }) {
  const h = (n) => Math.round(n).toString(16).padStart(2, '0');
  return `#${h(r)}${h(g)}${h(b)}`;
}

/** Saturation of an rgb color, 0..1. Used to tell a colored glow from a gray shadow. */
function saturation({ r, g, b }) {
  const max = Math.max(r, g, b) / 255;
  const min = Math.min(r, g, b) / 255;
  if (max === min) return 0;
  const l = (max + min) / 2;
  return l > 0.5 ? (max - min) / (2 - max - min) : (max - min) / (max + min);
}

/** Split a comma-separated CSS list, ignoring commas inside parentheses. */
function splitTopLevel(value) {
  const out = [];
  let depth = 0;
  let cur = '';
  for (const ch of value) {
    if (ch === '(') depth++;
    if (ch === ')') depth--;
    if (ch === ',' && depth === 0) { out.push(cur.trim()); cur = ''; }
    else cur += ch;
  }
  if (cur.trim()) out.push(cur.trim());
  return out;
}

function parsePx(value) {
  if (!value) return null;
  const m = String(value).trim().match(/^(-?[\d.]+)px$/);
  return m ? Number(m[1]) : null;
}

/** A short, stable selector for a finding: tag#id, tag.class, or tag:nth-of-type. */
function describeElement(el) {
  if (!el || el.nodeType !== 1) return '?';
  const tag = el.tagName.toLowerCase();
  if (el.id) return `${tag}#${el.id}`;
  const cls = (el.className && typeof el.className === 'string')
    ? el.className.trim().split(/\s+/)[0] : '';
  if (cls) return `${tag}.${cls}`;
  const parent = el.parentElement;
  if (parent) {
    const siblings = [...parent.children].filter((c) => c.tagName === el.tagName);
    if (siblings.length > 1) return `${tag}:nth-of-type(${siblings.indexOf(el) + 1})`;
  }
  return tag;
}

// ---------------------------------------------------------------------------
// Playwright loading and browser launch (with fallbacks)
// ---------------------------------------------------------------------------

async function loadPlaywright() {
  try {
    return await import('playwright');
  } catch { /* fall through */ }
  try {
    const require = createRequire(import.meta.url);
    return require('playwright');
  } catch { /* fall through */ }
  const pkgPath = process.env.PLAYWRIGHT_PACKAGE_PATH;
  if (pkgPath) {
    try {
      const require = createRequire(path.join(pkgPath, 'package.json'));
      return require('playwright');
    } catch { /* fall through */ }
    try {
      return await import(pathToFileURL(path.join(pkgPath, 'index.mjs')).href);
    } catch { /* fall through */ }
  }
  console.error(
    'web-audit: error: the `playwright` npm package is not installed or cannot be resolved.\n' +
    '  Install it with:  npm install playwright && npx playwright install chromium\n' +
    '  Or point this script at an existing install:\n' +
    '    PLAYWRIGHT_PACKAGE_PATH=/path/to/node_modules/playwright node scripts/web-audit.mjs <url>\n' +
    '    NODE_PATH=/path/to/node_modules node scripts/web-audit.mjs <url>',
  );
  process.exit(1);
}

/** Find Chromium executables in the Playwright browser cache, newest first. */
function findCachedChromium() {
  const cache = path.join(os.homedir(), '.cache', 'ms-playwright');
  const candidates = [];
  if (!fs.existsSync(cache)) return candidates;
  for (const dir of fs.readdirSync(cache)) {
    const rev = Number(dir.split('-').pop());
    if (!Number.isFinite(rev)) continue;
    for (const rel of [
      'chrome-linux64/chrome',
      'chrome-linux/chrome',
      'chrome-headless-shell-linux64/chrome-headless-shell',
    ]) {
      const exe = path.join(cache, dir, rel);
      if (fs.existsSync(exe)) candidates.push({ rev, exe });
    }
  }
  candidates.sort((a, b) => b.rev - a.rev);
  return candidates.map((c) => c.exe);
}

async function launchBrowser(chromium) {
  const envExe = process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH;
  const attempts = [];
  if (envExe) attempts.push({ executablePath: envExe });
  attempts.push({});
  try {
    return await chromium.launch({ headless: true, ...attempts[0] });
  } catch (firstError) {
    for (const exe of findCachedChromium()) {
      try {
        return await chromium.launch({ headless: true, executablePath: exe });
      } catch { /* try the next cached build */ }
    }
    throw firstError;
  }
}

// ---------------------------------------------------------------------------
// In-page collection. This function is serialized into the page by
// Playwright, so it must be self-contained: no references to module scope.
// ---------------------------------------------------------------------------

/* global document, window, getComputedStyle, Range */
function collectInPage(options) {
  const MAX_ELEMENTS = options.maxElements || 5000;
  const MAX_TEXT_SAMPLE = options.maxTextSample || 60;
  const EMOJI_RE = /\p{Extended_Pictographic}/u;

  function describe(el) {
    if (!el || el.nodeType !== 1) return '?';
    const tag = el.tagName.toLowerCase();
    if (el.id) return tag + '#' + el.id;
    const cls = (el.className && typeof el.className === 'string')
      ? el.className.trim().split(/\s+/)[0] : '';
    if (cls) return tag + '.' + cls;
    const parent = el.parentElement;
    if (parent) {
      const sibs = Array.prototype.filter.call(
        parent.children, (c) => c.tagName === el.tagName);
      if (sibs.length > 1) return tag + ':nth-of-type(' + (sibs.indexOf(el) + 1) + ')';
    }
    return tag;
  }

  function isVisible(el) {
    const rect = el.getClientRects();
    if (!rect.length) return false;
    const cs = getComputedStyle(el);
    return cs.display !== 'none' && cs.visibility !== 'hidden' && cs.opacity !== '0';
  }

  /** Effective opaque background: climb ancestors until a non-transparent one. */
  function effectiveBackground(el) {
    let node = el;
    while (node && node.nodeType === 1) {
      const bg = getComputedStyle(node).backgroundColor;
      const m = bg && bg.match(/rgba?\(([^)]+)\)/);
      if (m) {
        const parts = m[1].split(',').map((s) => parseFloat(s));
        const alpha = parts.length > 3 ? parts[3] : 1;
        if (alpha > 0.95) return bg;
      }
      node = node.parentElement;
    }
    return 'rgb(255, 255, 255)';
  }

  const all = Array.prototype.slice.call(document.querySelectorAll('body *'), 0, MAX_ELEMENTS);
  const visible = all.filter(isVisible);

  const census = {
    fontSizes: {}, fontWeights: {}, fontFamilies: {},
    colorsFg: {}, colorsBg: {}, borderRadii: {},
    boxShadows: {}, textShadows: {},
    spacing: {}, lineHeights: {},
  };
  const bump = (map, key) => { if (key == null || key === '') return; map[key] = (map[key] || 0) + 1; };

  const textElements = [];   // {id, selector, text, color, background, fontSize, fontWeight}
  const iconElements = [];   // {selector, color, fill, background, width, height}
  const gradientText = [];
  const gradientFill = [];
  const transitionAll = [];
  const emojiSamples = [];
  const longBlocks = [];     // {selector, charsPerLine, lines, text}
  const alignmentFlags = []; // {selector, align, chars, lines}
  const placeholders = [];
  const focusables = [];     // {selector, tag}
  let emojiCount = 0;

  // Emoji in the page's visible text.
  const bodyText = (document.body.innerText || '');
  const emojiMatches = bodyText.match(new RegExp(EMOJI_RE, 'gu')) || [];
  emojiCount = emojiMatches.length;
  const seenEmoji = new Set();
  for (const e of emojiMatches) {
    if (seenEmoji.size >= 10 || seenEmoji.has(e)) continue;
    seenEmoji.add(e);
    const idx = bodyText.indexOf(e);
    emojiSamples.push({
      emoji: e,
      context: bodyText.slice(Math.max(0, idx - 24), idx + 25).replace(/\s+/g, ' '),
    });
  }

  visible.forEach((el, index) => {
    const cs = getComputedStyle(el);
    const tag = el.tagName.toLowerCase();

    bump(census.fontSizes, cs.fontSize);
    bump(census.fontWeights, cs.fontWeight);
    const firstFamily = (cs.fontFamily || '').split(',')[0].trim().replace(/["']/g, '');
    bump(census.fontFamilies, firstFamily);
    bump(census.colorsFg, cs.color);
    bump(census.colorsBg, cs.backgroundColor);
    bump(census.borderRadii, cs.borderTopLeftRadius);
    bump(census.borderRadii, cs.borderTopRightRadius);
    if (cs.boxShadow && cs.boxShadow !== 'none') bump(census.boxShadows, cs.boxShadow);
    if (cs.textShadow && cs.textShadow !== 'none') bump(census.textShadows, cs.textShadow);
    bump(census.spacing, 'margin-top:' + cs.marginTop);
    bump(census.spacing, 'margin-bottom:' + cs.marginBottom);
    bump(census.spacing, 'padding-top:' + cs.paddingTop);
    bump(census.spacing, 'padding-bottom:' + cs.paddingBottom);
    if (cs.gap && cs.gap !== 'normal') bump(census.spacing, 'gap:' + cs.gap);
    bump(census.lineHeights, cs.lineHeight);

    const bgImage = cs.backgroundImage || '';
    if (bgImage.includes('gradient(')) {
      if (cs.backgroundClip === 'text' || cs.webkitBackgroundClip === 'text') {
        gradientText.push({ selector: describe(el), backgroundImage: bgImage.slice(0, 120) });
      } else {
        gradientFill.push({ selector: describe(el), backgroundImage: bgImage.slice(0, 120) });
      }
    }
    // `transition-property: all` is the CSS initial value, so on a page with
    // no transitions at all every element matches. Only count an element
    // when its `all` transition actually animates: pair each property with
    // its duration (the durations list repeats to match, per CSS) and
    // require a duration over zero.
    const tProps = (cs.transitionProperty || '').split(',').map((s) => s.trim());
    const tDurs = (cs.transitionDuration || '').split(',').map((s) => parseFloat(s) || 0);
    const hasRealAllTransition = tProps.some(
      (p, i) => p === 'all' && (tDurs[i % tDurs.length] || 0) > 0);
    if (hasRealAllTransition) {
      transitionAll.push(describe(el));
    }

    // Direct text: this element's own text nodes (not descendants').
    let ownText = '';
    for (const node of el.childNodes) {
      if (node.nodeType === 3) ownText += node.textContent;
    }
    ownText = ownText.trim();
    if (ownText) {
      const id = 'wa-' + index;
      el.setAttribute('data-wa-id', id);
      textElements.push({
        id,
        selector: describe(el),
        text: ownText.slice(0, 120),
        color: cs.color,
        background: effectiveBackground(el),
        fontSize: cs.fontSize,
        fontWeight: cs.fontWeight,
        fontFamily: cs.fontFamily,
      });
    }

    // Small SVG icons: color/fill against their effective background.
    if (tag === 'svg') {
      const rect = el.getBoundingClientRect();
      if (rect.width > 0 && rect.width <= 64 && rect.height > 0 && rect.height <= 64) {
        iconElements.push({
          selector: describe(el),
          color: cs.color,
          fill: cs.fill,
          background: effectiveBackground(el),
          width: Math.round(rect.width),
          height: Math.round(rect.height),
        });
      }
    }

    // Line length and alignment, for real text blocks.
    if (['p', 'li', 'blockquote', 'td', 'th', 'figcaption', 'div'].includes(tag)) {
      const text = (el.textContent || '').trim();
      if (text.length >= 40) {
        try {
          const range = document.createRange();
          range.selectNodeContents(el);
          const lines = range.getClientRects().length;
          if (lines > 0) {
            const perLine = text.length / lines;
            if (perLine > 75) {
              longBlocks.push({
                selector: describe(el), charsPerLine: Math.round(perLine),
                lines, text: text.slice(0, 80),
              });
            }
            const align = cs.textAlign;
            if (align === 'justify' && text.length > 80) {
              alignmentFlags.push({ selector: describe(el), align, chars: text.length, lines });
            }
            if (align === 'center' && lines > 3) {
              alignmentFlags.push({ selector: describe(el), align, chars: text.length, lines });
            }
          }
        } catch (e) { /* Range can fail on odd content; skip the block. */ }
      }
    }

    // Big empty boxes: large area, no text, no image/svg, has a fill or border.
    if (tag !== 'html' && tag !== 'body') {
      const rect = el.getBoundingClientRect();
      const area = rect.width * rect.height;
      if (area >= 20000) {
        const hasText = (el.innerText || '').trim().length > 0;
        const hasMedia = !!el.querySelector('img, svg, canvas, video, iframe');
        const hasBgImage = bgImage && bgImage !== 'none';
        const hasFill = (cs.backgroundColor && cs.backgroundColor !== 'rgba(0, 0, 0, 0)'
          && cs.backgroundColor !== 'transparent');
        const hasBorder = parseFloat(cs.borderTopWidth) > 0 || parseFloat(cs.borderLeftWidth) > 0;
        if (!hasText && !hasMedia && !hasBgImage && (hasFill || hasBorder)) {
          placeholders.push({
            selector: describe(el),
            width: Math.round(rect.width), height: Math.round(rect.height),
          });
        }
      }
    }

    // Focusable elements (checked from Node by actually focusing them).
    if (el.matches('a[href], button, input, select, textarea, summary, [tabindex]')) {
      const tabIndex = el.tabIndex;
      if (tabIndex >= 0 && !el.disabled) focusables.push({ selector: describe(el), tag });
    }
  });

  // Stylesheet-level checks. Cross-origin sheets throw on access; count them.
  let hasFocusVisibleRule = false;
  let hasReducedMotionRule = false;
  let inaccessibleSheets = 0;
  for (const sheet of document.styleSheets) {
    let rules = null;
    try {
      rules = sheet.cssRules;
    } catch (e) {
      inaccessibleSheets++;
      continue;
    }
    if (!rules) continue;
    for (const rule of rules) {
      const text = rule.cssText || '';
      if (text.includes(':focus-visible')) hasFocusVisibleRule = true;
      if (text.includes('prefers-reduced-motion')) hasReducedMotionRule = true;
      if (rule.cssRules) {
        for (const inner of rule.cssRules) {
          const t = inner.cssText || '';
          if (t.includes(':focus-visible')) hasFocusVisibleRule = true;
          if (t.includes('prefers-reduced-motion')) hasReducedMotionRule = true;
        }
      }
    }
  }

  // color-scheme: computed on :root, plus any declaration found above.
  const rootCs = getComputedStyle(document.documentElement);
  const colorScheme = rootCs.colorScheme || null;

  // Loaded font faces, and the computed stack of the sampled text.
  const fonts = { status: (document.fonts && document.fonts.status) || 'unknown', faces: [] };
  try {
    for (const face of document.fonts) {
      fonts.faces.push({
        family: face.family, weight: face.weight, style: face.style, status: face.status,
      });
    }
  } catch (e) { /* document.fonts may be unavailable; faces stays empty. */ }

  // Viewport meta tag: without it, a phone lays the page out at ~980px and
  // shrinks it, so the overflow check below cannot see real overflow.
  const viewportMeta = document.querySelector('meta[name="viewport"]');
  const hasViewportMeta = !!viewportMeta;
  const viewportMetaContent = viewportMeta
    ? (viewportMeta.getAttribute('content') || '') : '';

  const textSample = textElements.slice(0, MAX_TEXT_SAMPLE);
  return {
    hasViewportMeta,
    viewportMetaContent,
    overflow: {
      horizontal: document.documentElement.scrollWidth > window.innerWidth,
      scrollWidth: document.documentElement.scrollWidth,
      innerWidth: window.innerWidth,
      overflowPx: Math.max(0, document.documentElement.scrollWidth - window.innerWidth),
    },
    census,
    textElements: textSample,
    textElementCount: textElements.length,
    iconElements,
    gradientText,
    gradientFill,
    transitionAll: transitionAll.slice(0, 20),
    transitionAllCount: transitionAll.length,
    emoji: { count: emojiCount, samples: emojiSamples },
    longBlocks,
    alignmentFlags,
    placeholders: placeholders.slice(0, 20),
    placeholderCount: placeholders.length,
    focusables: focusables.slice(0, 60),
    focusableCount: focusables.length,
    hasFocusVisibleRule,
    hasReducedMotionRule,
    inaccessibleSheets,
    colorScheme,
    fonts,
  };
}

/** Second-pass probe: after the root font size is doubled, re-read the sample. */
function readTextSizes() {
  const out = {};
  for (const el of document.querySelectorAll('[data-wa-id]')) {
    out[el.getAttribute('data-wa-id')] = getComputedStyle(el).fontSize;
  }
  return out;
}

// ---------------------------------------------------------------------------
// Node-side analysis
// ---------------------------------------------------------------------------

/** WCAG large-text test: >= 24px, or >= 18.66px bold. */
function isLargeText(fontSizePx, fontWeight) {
  const size = parsePx(fontSizePx);
  if (size === null) return false;
  if (size >= 24) return true;
  const weight = Number(fontWeight) || 400;
  return size >= 18.66 && weight >= 700;
}

function topEntries(map, limit = 12) {
  return Object.entries(map)
    .sort((a, b) => b[1] - a[1])
    .slice(0, limit)
    .map(([value, count]) => ({ value, count }));
}

/** Trim a census map to its most common values (keeps reports small). */
function censusSummary(census) {
  const colors = (map) => {
    const merged = {};
    for (const [raw, count] of Object.entries(map)) {
      const parsed = parseColor(raw);
      const key = parsed ? toHex(compositeOver(parsed, { r: 255, g: 255, b: 255 })) : raw;
      merged[key] = (merged[key] || 0) + count;
    }
    return Object.entries(merged)
      .sort((a, b) => b[1] - a[1])
      .slice(0, 20)
      .map(([value, count]) => ({ value, count }));
  };
  return {
    fontSizes: topEntries(census.fontSizes, 16),
    fontWeights: topEntries(census.fontWeights, 8),
    fontFamilies: topEntries(census.fontFamilies, 8),
    colorsFg: colors(census.colorsFg),
    colorsBg: colors(census.colorsBg),
    borderRadii: topEntries(census.borderRadii, 12),
    boxShadows: topEntries(census.boxShadows, 10),
    textShadows: topEntries(census.textShadows, 10),
    spacing: topEntries(census.spacing, 20),
    lineHeights: topEntries(census.lineHeights, 10),
  };
}

/**
 * Analyze collected text elements for contrast. Returns
 * { checked, failures: [{selector, text, color, background, ratio, required, fontSize}] }.
 */
function analyzeContrast(textElements) {
  const seen = new Set();
  const failures = [];
  let checked = 0;
  for (const el of textElements) {
    const fg = parseColor(el.color);
    const bg = parseColor(el.background);
    if (!fg || !bg) continue;
    // Fully transparent text (e.g. gradient text with background-clip: text)
    // is not rendered in its computed color; the gradient-text rule covers it.
    if (fg.a === 0) continue;
    const key = `${el.color}|${el.background}|${el.fontSize}|${el.fontWeight}`;
    if (seen.has(key)) continue;
    seen.add(key);
    checked++;
    const ratio = contrastRatio(fg, bg);
    const large = isLargeText(el.fontSize, el.fontWeight);
    const required = large ? 3 : 4.5;
    if (ratio < required) {
      failures.push({
        selector: el.selector,
        text: el.text,
        color: el.color,
        background: el.background,
        ratio: Math.round(ratio * 100) / 100,
        required,
        fontSize: el.fontSize,
        large,
      });
    }
  }
  failures.sort((a, b) => a.ratio - b.ratio);
  return { checked, failures: failures.slice(0, 50), failureCount: failures.length };
}

/** Analyze small SVG icons for 3:1 contrast (WCAG 1.4.11). */
function analyzeIcons(iconElements) {
  const failures = [];
  let checked = 0;
  for (const icon of iconElements) {
    const colorValue = icon.fill && icon.fill !== 'none' ? icon.fill : icon.color;
    const fg = parseColor(colorValue);
    const bg = parseColor(icon.background);
    if (!fg || !bg) continue;
    // Fully transparent fill/color is not rendered in its computed color;
    // the gradient rule covers it (same skip as analyzeContrast).
    if (fg.a === 0) continue;
    checked++;
    const ratio = contrastRatio(fg, bg);
    if (ratio < 3) {
      failures.push({
        selector: icon.selector,
        color: colorValue,
        background: icon.background,
        ratio: Math.round(ratio * 100) / 100,
        required: 3,
        width: icon.width,
        height: icon.height,
      });
    }
  }
  failures.sort((a, b) => a.ratio - b.ratio);
  return { checked, failures: failures.slice(0, 20), failureCount: failures.length };
}

/**
 * A shadow is a "glow" when its color is chromatic (saturated) or it is a
 * large, soft, colored blur. Gray elevation shadows are not glows.
 */
function findGlows(shadowMap) {
  const glows = [];
  for (const [value, count] of Object.entries(shadowMap)) {
    for (const shadow of splitTopLevel(value)) {
      const colorMatch = shadow.match(/(rgba?\([^)]+\)|#[0-9a-f]{3,8})/i);
      if (!colorMatch) continue;
      const color = parseColor(colorMatch[0]);
      if (!color) continue;
      const lengths = shadow.replace(/rgba?\([^)]+\)/gi, '').replace(/#[0-9a-f]{3,8}/gi, '')
        .trim().split(/\s+/).map(parsePx).filter((n) => n !== null);
      const blur = lengths[2] !== undefined ? lengths[2] : lengths[1] || 0;
      const sat = saturation(color);
      if (sat > 0.3 || (blur >= 24 && sat > 0.1)) {
        glows.push({ shadow: value.slice(0, 140), blur, saturation: Math.round(sat * 100) / 100, count });
        break;
      }
    }
  }
  return glows.slice(0, 20);
}

/** Focus check, done entirely in the page: focus each focusable element and
 * read whether it shows a visible ring. Scripted focus() does not match
 * :focus-visible the way keyboard focus does, so a :focus-visible rule is
 * reported separately and the caller decides the verdict (see auditViewport).
 */
async function checkFocus(page) {
  return page.evaluate(() => {
    const describe = (el) => {
      const tag = el.tagName.toLowerCase();
      if (el.id) return tag + '#' + el.id;
      const cls = (el.className && typeof el.className === 'string')
        ? el.className.trim().split(/\s+/)[0] : '';
      if (cls) return tag + '.' + cls;
      const parent = el.parentElement;
      if (parent) {
        const sibs = Array.prototype.filter.call(
          parent.children, (c) => c.tagName === el.tagName);
        if (sibs.length > 1) return tag + ':nth-of-type(' + (sibs.indexOf(el) + 1) + ')';
      }
      return tag;
    };
    const out = [];
    const els = Array.prototype.filter.call(
      document.querySelectorAll('a[href], button, input, select, textarea, summary, [tabindex]'),
      (el) => el.tabIndex >= 0 && !el.disabled);
    for (const el of els.slice(0, 60)) {
      el.focus({ preventScroll: true });
      const cs = getComputedStyle(el);
      const outlineVisible = cs.outlineStyle !== 'none' && parseFloat(cs.outlineWidth) > 0;
      const shadowVisible = !!(cs.boxShadow && cs.boxShadow !== 'none');
      out.push({
        selector: describe(el), tag: el.tagName.toLowerCase(),
        hasVisibleRing: outlineVisible || shadowVisible,
      });
    }
    return out;
  });
}

/** Touch targets: interactive elements smaller than 24px (fail) or 44pt (warn). */
async function checkTargets(page, isMobileViewport) {
  if (!isMobileViewport) return { checked: 0, tooSmall: [], tooSmallCount: 0, skipped: 'desktop viewport' };
  const targets = await page.evaluate(() => {
    const out = [];
    const describe = (el) => {
      const tag = el.tagName.toLowerCase();
      if (el.id) return tag + '#' + el.id;
      const cls = (el.className && typeof el.className === 'string')
        ? el.className.trim().split(/\s+/)[0] : '';
      return cls ? tag + '.' + cls : tag;
    };
    for (const el of document.querySelectorAll('a[href], button, input, select, textarea, summary, [role="button"]')) {
      const rect = el.getBoundingClientRect();
      if (rect.width === 0 && rect.height === 0) continue;
      const cs = getComputedStyle(el);
      if (cs.display === 'none' || cs.visibility === 'hidden') continue;
      out.push({
        selector: describe(el), tag: el.tagName.toLowerCase(),
        width: Math.round(rect.width), height: Math.round(rect.height),
      });
    }
    return out;
  });
  const tooSmall = targets.filter((t) => t.width < 24 || t.height < 24)
    .map((t) => ({ ...t, required: 24, level: 'fail' }));
  // "Smallish" is only the elements that pass the 24px minimum but are still
  // under the 44pt checklist floor (both dimensions >= 24 first).
  const smallish = targets.filter((t) =>
    t.width >= 24 && t.height >= 24 && (t.width < 44 || t.height < 44))
    .map((t) => ({ ...t, required: 44, level: 'warn' }));
  const combined = [...tooSmall, ...smallish].slice(0, 10);
  return {
    checked: targets.length,
    tooSmall: combined,
    tooSmallCount: tooSmall.length + smallish.length,
  };
}

/**
 * Audit one viewport. Returns the viewport section of the report, including
 * its findings (rule ids match slop-scan.py --list-rules).
 */
async function auditViewport(browser, target, options) {
  const label = target.device ? target.device.name : `${target.width}px`;
  const where = target.device ? `${target.device.name} (${target.width}px)` : `${target.width}px`;
  const context = await browser.newContext({
    viewport: { width: target.width, height: target.height },
    deviceScaleFactor: target.deviceScaleFactor || 1,
    isMobile: !!target.isMobile,
    hasTouch: !!target.hasTouch,
    userAgent: target.userAgent,
  });
  const page = await context.newPage();
  const findings = [];
  const screenshots = {};

  let httpStatus = null;
  try {
    // page.goto resolves on HTTP error statuses (a 404 is not a network
    // error), so record the status: a non-2xx page is an error page, and
    // the audit of it is invalid (see the report's `valid` flag).
    const response = await page.goto(target.url, { waitUntil: 'load', timeout: options.timeout });
    httpStatus = response ? response.status() : null;
    await page.waitForTimeout(600);

    const data = await page.evaluate(collectInPage, { maxElements: 5000, maxTextSample: 60 });

    // --- viewport meta tag (#57): without it a phone lays out at ~980px ---
    if ((target.width <= 768 || !!target.device) && !data.hasViewportMeta) {
      findings.push({
        rule: 'no-viewport-meta', fix: [57], severity: 'fail', where,
        detail: 'No <meta name="viewport"> tag: a phone lays this page out at ~980px and shrinks it, so the overflow check cannot see real overflow',
        count: 1,
      });
    }

    // --- overflow (#57) ---
    if (data.overflow.horizontal) {
      findings.push({
        rule: 'overflow-x', fix: [57], severity: 'fail', where,
        detail: `Horizontal overflow: scrollWidth ${data.overflow.scrollWidth}px > innerWidth ${data.overflow.innerWidth}px (${data.overflow.overflowPx}px)`,
        count: 1,
      });
    }

    // --- contrast (#5) ---
    const contrast = analyzeContrast(data.textElements);
    if (contrast.failureCount > 0) {
      const worst = contrast.failures[0];
      findings.push({
        rule: 'contrast-text', fix: [5], severity: 'fail', where,
        detail: `${contrast.failureCount} text element(s) below WCAG AA (worst ${worst.ratio}:1, needs ${worst.required}:1, "${worst.text.slice(0, 60)}")`,
        count: contrast.failureCount,
        examples: contrast.failures.slice(0, 5),
      });
    }

    // --- icon contrast, 3:1 (#5) ---
    const icons = analyzeIcons(data.iconElements);
    if (icons.failureCount > 0) {
      findings.push({
        rule: 'contrast-icon', fix: [5], severity: 'fail', where,
        detail: `${icons.failureCount} small SVG icon(s) below 3:1 (worst ${icons.failures[0].ratio}:1)`,
        count: icons.failureCount,
        examples: icons.failures.slice(0, 5),
      });
    }

    // --- focus (#53) ---
    // Scripted focus() does not match :focus-visible the way keyboard focus
    // does, so the probe alone cannot convict a page that defines a
    // :focus-visible rule: if the rule exists, keyboard users still get a
    // ring and the probe result is informational only.
    const focusProbe = await checkFocus(page);
    const withoutRing = focusProbe.filter((r) => !r.hasVisibleRing);
    const focus = {
      checked: focusProbe.length,
      withoutRing: withoutRing.slice(0, 20),
      withoutRingCount: withoutRing.length,
    };
    if (!data.hasFocusVisibleRule && data.focusableCount > 0) {
      findings.push({
        rule: 'no-focus', fix: [53], severity: 'warn', where,
        detail: 'No :focus-visible rule found in readable stylesheets; keyboard users may not see where they are',
        count: 1,
      });
    }
    if (!data.hasFocusVisibleRule && focus.withoutRingCount > 0) {
      findings.push({
        rule: 'no-focus', fix: [53], severity: 'fail', where,
        detail: `${focus.withoutRingCount} focusable element(s) show no visible focus ring (no outline, no shadow) and no :focus-visible rule exists`,
        count: focus.withoutRingCount,
        examples: focus.withoutRing.slice(0, 5),
      });
    }

    // --- emoji (#33) ---
    if (data.emoji.count > 0) {
      findings.push({
        rule: 'emoji', fix: [33, 45], severity: 'warn', where,
        detail: `${data.emoji.count} emoji in visible text (use the icon set, or nothing)`,
        count: data.emoji.count,
        examples: data.emoji.samples.slice(0, 5),
      });
    }

    // --- glows (#32), gradient text (#55), gradient fills (#30) ---
    const glows = [
      ...findGlows(data.census.boxShadows),
      ...findGlows(data.census.textShadows),
    ];
    if (glows.length > 0) {
      findings.push({
        rule: 'glow', fix: [32], severity: 'warn', where,
        detail: `${glows.length} colored glow shadow(s); a shadow means height, not style`,
        count: glows.length,
        examples: glows.slice(0, 5),
      });
    }
    if (data.gradientText.length > 0) {
      findings.push({
        rule: 'gradient-text', fix: [55], severity: 'fail', where,
        detail: `${data.gradientText.length} element(s) with gradient text`,
        count: data.gradientText.length,
        examples: data.gradientText.slice(0, 5),
      });
    }
    if (data.gradientFill.length > 0) {
      findings.push({
        rule: 'gradient', fix: [30, 34], severity: 'warn', where,
        detail: `${data.gradientFill.length} gradient fill(s); allowed once as the signature, never as decoration`,
        count: data.gradientFill.length,
        examples: data.gradientFill.slice(0, 5),
      });
    }

    // --- line length (#27), alignment (#28) ---
    if (data.longBlocks.length > 0) {
      const worst = data.longBlocks.reduce((a, b) => (a.charsPerLine > b.charsPerLine ? a : b));
      findings.push({
        rule: 'line-length', fix: [27], severity: 'warn', where,
        detail: `${data.longBlocks.length} text block(s) over 75 characters per line (worst ${worst.charsPerLine} chars/line, ${worst.selector})`,
        count: data.longBlocks.length,
        examples: data.longBlocks.slice(0, 5),
      });
    }
    for (const flag of data.alignmentFlags.slice(0, 5)) {
      findings.push({
        rule: flag.align === 'justify' ? 'justified-text' : 'centered-long-text',
        fix: [28], severity: 'warn', where,
        detail: `${flag.align === 'justify' ? 'Justified' : 'Centered'} long text (${flag.chars} chars, ${flag.lines} lines, ${flag.selector}); align left`,
        count: 1,
      });
    }

    // --- placeholder boxes (#35, #48) ---
    if (data.placeholderCount > 0) {
      findings.push({
        rule: 'placeholder-box', fix: [35, 48], severity: 'warn', where,
        detail: `${data.placeholderCount} big empty box(es) with no text or media (placeholder or dead layout)`,
        count: data.placeholderCount,
        examples: data.placeholders.slice(0, 5),
      });
    }

    // --- touch targets (#41) ---
    const targets = await checkTargets(page, target.width <= 768 || !!target.device);
    if (targets.tooSmallCount > 0) {
      const fails = targets.tooSmall.filter((t) => t.level === 'fail').length;
      findings.push({
        rule: 'small-target', fix: [41], severity: fails > 0 ? 'fail' : 'warn', where,
        detail: `${targets.tooSmallCount} interactive element(s) under the 44pt target floor (${fails} under the 24px WCAG minimum)`,
        count: targets.tooSmallCount,
        examples: targets.tooSmall.slice(0, 5),
      });
    }

    // --- color-scheme (#62), transition: all (#63), reduced motion (#63) ---
    if (!data.colorScheme || data.colorScheme === 'normal') {
      findings.push({
        rule: 'no-color-scheme', fix: [62], severity: 'warn', where,
        detail: 'No color-scheme set; native controls and scrollbars do not follow dark mode',
        count: 1,
      });
    }
    if (data.transitionAllCount > 0) {
      findings.push({
        rule: 'transition-all', fix: [63], severity: 'warn', where,
        detail: `${data.transitionAllCount} element(s) with transition: all (animate transform and opacity, named)`,
        count: data.transitionAllCount,
        examples: data.transitionAll.slice(0, 5),
      });
    }
    if (!data.hasReducedMotionRule) {
      findings.push({
        rule: 'no-reduced-motion', fix: [63], severity: 'warn', where,
        detail: `No prefers-reduced-motion alternative found${data.inaccessibleSheets > 0 ? ` (${data.inaccessibleSheets} cross-origin stylesheet(s) could not be inspected)` : ''}`,
        count: 1,
      });
    }

    // --- type growth: double the root size, re-read the sample (#2) ---
    const beforeSizes = {};
    for (const el of data.textElements) beforeSizes[el.id] = el.fontSize;
    await page.evaluate(() => {
      document.documentElement.style.setProperty('font-size', '32px', 'important');
    });
    await page.waitForTimeout(150);
    const afterSizes = await page.evaluate(readTextSizes);
    await page.evaluate(() => {
      document.documentElement.style.removeProperty('font-size');
    });
    const notGrowing = [];
    for (const [id, before] of Object.entries(beforeSizes)) {
      const after = afterSizes[id];
      if (after && parsePx(after) === parsePx(before)) {
        const el = data.textElements.find((t) => t.id === id);
        if (el) notGrowing.push({ selector: el.selector, fontSize: before, text: el.text.slice(0, 60) });
      }
    }
    if (notGrowing.length > 0) {
      findings.push({
        rule: 'type-not-growing', fix: [2], severity: 'warn', where,
        detail: `${notGrowing.length} of ${Object.keys(beforeSizes).length} sampled text elements did not grow when the root size doubled (px type ignores the reader's text size)`,
        count: notGrowing.length,
        examples: notGrowing.slice(0, 5),
      });
    }

    // --- screenshots ---
    // A screenshot failure is non-fatal: the gray pass injects an inline
    // style, which a strict CSP (style-src 'self') blocks, and that must
    // not lose the whole viewport. Record what was skipped and why.
    if (options.out && !options.noScreenshot) {
      const base = path.join(options.out, label.replace(/[^a-zA-Z0-9]+/g, '-').toLowerCase());
      try {
        const colorPath = `${base}.png`;
        await page.screenshot({ path: colorPath, type: 'png' });
        screenshots.color = colorPath;
      } catch (e) {
        screenshots.colorError = String(e).split('\n')[0];
      }
      try {
        // Grayscale render: a second screenshot with a CSS grayscale filter
        // injected into the page (see header notes).
        await page.addStyleTag({ content: '* { filter: grayscale(1) !important; }' });
        await page.waitForTimeout(100);
        const grayPath = `${base}-gray.png`;
        await page.screenshot({ path: grayPath, type: 'png' });
        screenshots.gray = grayPath;
      } catch (e) {
        screenshots.graySkipped = true;
        screenshots.graySkipReason = String(e).split('\n')[0];
      }
    }

    // --- fonts actually rendered: computed stack of the sampled text,
    // plus whether a matching face is loaded (document.fonts). ---
    const sampledStacks = [];
    const seenFamilies = new Set();
    for (const el of data.textElements.slice(0, 10)) {
      const first = (el.fontFamily || '').split(',')[0].trim().replace(/["']/g, '');
      if (!first || seenFamilies.has(first)) continue;
      seenFamilies.add(first);
      const loaded = await page.evaluate((family) => {
        try {
          // document.fonts.check reports whether a matching face is
          // available (webfont or system font), not that a webfont loaded.
          return document.fonts.check(`16px "${family}"`);
        } catch {
          return null;
        }
      }, first);
      sampledStacks.push({ family: first, faceAvailable: loaded });
    }

    return {
      label,
      width: target.width,
      height: target.height,
      deviceScaleFactor: target.deviceScaleFactor || 1,
      device: target.device ? target.device.name : null,
      safeArea: target.device ? target.device.safeArea : null,
      safeAreaNote: target.device ? target.device.safeAreaNote : null,
      httpStatus,
      // null means no HTTP response (e.g. a file:// URL): not applicable.
      httpOk: httpStatus === null || (httpStatus >= 200 && httpStatus < 300),
      overflow: data.overflow,
      hasViewportMeta: data.hasViewportMeta,
      viewportMetaContent: data.viewportMetaContent,
      census: censusSummary(data.census),
      contrast: { checked: contrast.checked, failures: contrast.failures, failureCount: contrast.failureCount },
      icons: { checked: icons.checked, failures: icons.failures, failureCount: icons.failureCount },
      focus: {
        focusable: data.focusableCount,
        checked: focus.checked,
        withoutVisibleFocus: focus.withoutRing,
        withoutVisibleFocusCount: focus.withoutRingCount,
        hasFocusVisibleRule: data.hasFocusVisibleRule,
        note: data.hasFocusVisibleRule
          ? 'A :focus-visible rule exists; the probe cannot verify keyboard focus, so a missing ring on scripted focus is not counted as a failure.'
          : null,
      },
      emoji: data.emoji,
      glows,
      gradients: { text: data.gradientText, fill: data.gradientFill },
      textGrowth: {
        tested: Object.keys(beforeSizes).length,
        notGrowing,
        notGrowingCount: notGrowing.length,
      },
      lineLength: data.longBlocks,
      alignment: data.alignmentFlags,
      placeholders: data.placeholders,
      placeholderCount: data.placeholderCount,
      targets,
      colorScheme: data.colorScheme,
      transitionAll: { count: data.transitionAllCount, examples: data.transitionAll.slice(0, 5) },
      hasReducedMotionRule: data.hasReducedMotionRule,
      inaccessibleSheets: data.inaccessibleSheets,
      fonts: {
        status: data.fonts.status,
        faces: data.fonts.faces.slice(0, 20),
        sampledStacks,
      },
      screenshots,
      findings,
    };
  } finally {
    await context.close();
  }
}

// ---------------------------------------------------------------------------
// CLI
// ---------------------------------------------------------------------------

function parseArgs(argv) {
  const args = { widths: null, devices: [], out: null, json: false, noScreenshot: false, timeout: 60000 };
  let url = null;
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (a === '--help' || a === '-h') { console.log(HELP); process.exit(0); }
    if (a === '--version') { console.log(VERSION); process.exit(0); }
    if (a === '--list-devices') {
      for (const [key, d] of Object.entries(DEVICES)) {
        console.log(`${key}: ${d.name} — ${d.width}x${d.height} @${d.deviceScaleFactor}x, mobile=${d.isMobile}, touch=${d.hasTouch}`);
        console.log(`  safe area: top ${d.safeArea.top}, right ${d.safeArea.right}, bottom ${d.safeArea.bottom}, left ${d.safeArea.left} (${d.safeAreaNote})`);
      }
      process.exit(0);
    }
    if (a === '--json') { args.json = true; continue; }
    if (a === '--no-screenshot') { args.noScreenshot = true; continue; }
    if (a === '--widths') {
      const v = argv[++i];
      if (!v) fail('--widths needs a value like 390,768,1280', 2);
      args.widths = v.split(',').map((s) => Number(s.trim())).filter((n) => Number.isFinite(n) && n > 0);
      if (!args.widths.length) fail('--widths needs at least one positive width', 2);
      continue;
    }
    if (a === '--device') {
      const v = argv[++i];
      if (!v) fail('--device needs a name: iphone, iphone-se, or pixel', 2);
      for (const name of v.split(',')) {
        const key = name.trim();
        if (!DEVICES[key]) fail(`unknown device "${key}" (use --list-devices)`, 2);
        args.devices.push(key);
      }
      continue;
    }
    if (a === '--out') {
      const v = argv[++i];
      if (!v) fail('--out needs a directory', 2);
      args.out = v;
      continue;
    }
    if (a === '--timeout') {
      const v = Number(argv[++i]);
      if (!Number.isFinite(v) || v <= 0) fail('--timeout needs a positive number of ms', 2);
      args.timeout = v;
      continue;
    }
    if (a.startsWith('-')) fail(`unknown option "${a}" (see --help)`, 2);
    if (url) fail(`unexpected extra argument "${a}"`, 2);
    url = a;
  }
  if (!url) {
    console.error(HELP);
    fail('a URL or local .html path is required', 2);
  }
  return { url, ...args };
}

/** Accept http(s)://, file://, or a local path (file or directory with index.html). */
function resolveUrl(input) {
  if (/^https?:\/\//i.test(input) || input.startsWith('file://')) return input;
  const abs = path.resolve(input);
  if (!fs.existsSync(abs)) fail(`no such file or URL: ${input}`, 1);
  const target = fs.statSync(abs).isDirectory() ? path.join(abs, 'index.html') : abs;
  if (!fs.existsSync(target)) fail(`no index.html in directory: ${input}`, 1);
  return pathToFileURL(target).href;
}

function buildTargets(args, url) {
  if (args.devices.length > 0) {
    return args.devices.map((key) => {
      const d = DEVICES[key];
      return {
        url, width: d.width, height: d.height,
        deviceScaleFactor: d.deviceScaleFactor,
        isMobile: d.isMobile, hasTouch: d.hasTouch, userAgent: d.userAgent,
        device: { name: d.name, safeArea: d.safeArea, safeAreaNote: d.safeAreaNote },
      };
    });
  }
  const widths = args.widths || DEFAULT_WIDTHS;
  const heights = { 390: 844, 768: 1024, 1280: 900 };
  return widths.map((w) => ({
    url, width: w, height: heights[w] || 900,
    deviceScaleFactor: 1, isMobile: false, hasTouch: false, userAgent: undefined,
    device: null,
  }));
}

function printHuman(report) {
  console.log(`web-audit ${VERSION} — ${report.url}`);
  console.log(`audited ${report.viewports.length} viewport(s) at ${report.auditedAt}`);
  const fails = report.findings.filter((f) => f.severity === 'fail').length;
  const warns = report.findings.filter((f) => f.severity === 'warn').length;
  console.log(`findings: ${fails} fail, ${warns} warn`);
  if (report.valid === false) {
    console.log('WARNING: this audit is INVALID — do not trust its score:');
    for (const reason of report.invalidReasons || []) console.log(`  - ${reason}`);
  }
  console.log('');
  for (const vp of report.viewports) {
    const head = vp.device ? `${vp.device} (${vp.width}px @${vp.deviceScaleFactor}x)` : `${vp.width}px`;
    console.log(`== ${head} ==`);
    // An errored viewport has no collected data; report the error and move on.
    if (vp.error) {
      console.log(`  ERROR: ${vp.error}`);
      console.log('');
      continue;
    }
    console.log(`  HTTP status: ${vp.httpStatus === null || vp.httpStatus === undefined ? 'n/a (not an http(s) URL)' : vp.httpStatus}`);
    if (vp.httpOk === false) {
      console.log(`  WARNING: HTTP status ${vp.httpStatus} — this viewport audited an error page`);
    }
    console.log(`  overflow: ${vp.overflow.horizontal
      ? `YES — scrollWidth ${vp.overflow.scrollWidth}px > innerWidth ${vp.overflow.innerWidth}px`
      : 'no'}`);
    console.log(`  contrast: ${vp.contrast.failureCount} failure(s) of ${vp.contrast.checked} text elements checked`);
    console.log(`  icons: ${vp.icons.failureCount} failure(s) of ${vp.icons.checked} small SVGs checked`);
    console.log(`  focus: ${vp.focus.withoutVisibleFocusCount} of ${vp.focus.focusable} focusable elements without a visible ring on scripted focus; :focus-visible rule: ${vp.focus.hasFocusVisibleRule ? 'yes' : 'no'}`);
    console.log(`  emoji: ${vp.emoji.count} in visible text`);
    console.log(`  glows: ${vp.glows.length}; gradient text: ${vp.gradients.text.length}; gradient fills: ${vp.gradients.fill.length}`);
    console.log(`  type growth: ${vp.textGrowth.notGrowingCount} of ${vp.textGrowth.tested} sampled elements did not grow with doubled root size`);
    console.log(`  line length: ${vp.lineLength.length} block(s) over 75 chars/line; alignment flags: ${vp.alignment.length}`);
    console.log(`  empty placeholder boxes: ${vp.placeholderCount}`);
    console.log(`  touch targets: ${vp.targets.tooSmallCount} under the 44pt floor of ${vp.targets.checked} checked`);
    console.log(`  color-scheme: ${vp.colorScheme || 'not set'}; transition: all: ${vp.transitionAll.count}; reduced-motion rule: ${vp.hasReducedMotionRule ? 'yes' : 'no'}`);
    if (vp.device) console.log(`  safe area (device constants, not emulated): top ${vp.safeArea.top}, bottom ${vp.safeArea.bottom}`);
    if (vp.fonts.sampledStacks.length) {
      console.log(`  fonts rendered: ${vp.fonts.sampledStacks.map((f) => `${f.family} (matching face available: ${f.faceAvailable})`).join(', ')}`);
    }
    if (vp.screenshots.color) {
      const gray = vp.screenshots.gray
        ? `+ ${vp.screenshots.gray}`
        : `(gray pass skipped${vp.screenshots.graySkipReason ? `: ${vp.screenshots.graySkipReason.slice(0, 160)}` : ''})`;
      console.log(`  screenshots: ${vp.screenshots.color} ${gray}`);
    } else if (vp.screenshots.graySkipped) {
      console.log(`  screenshots: gray pass skipped (${(vp.screenshots.graySkipReason || 'unknown reason').slice(0, 160)})`);
    } else if (vp.screenshots.colorError) {
      console.log(`  screenshots: color screenshot failed (${vp.screenshots.colorError.slice(0, 160)})`);
    }
    console.log(`  census — font sizes: ${vp.census.fontSizes.map((e) => `${e.value} (${e.count})`).join(', ') || '—'}`);
    console.log(`           colors (fg): ${vp.census.colorsFg.slice(0, 6).map((e) => `${e.value} (${e.count})`).join(', ') || '—'}`);
    console.log(`           radii: ${vp.census.borderRadii.map((e) => `${e.value} (${e.count})`).join(', ') || '—'}`);
    console.log('');
  }
  if (report.findings.length) {
    console.log('findings:');
    for (const f of report.findings) {
      console.log(`  [${f.severity}] ${f.rule} (fix #${f.fix.join(', #')}) — ${f.where}: ${f.detail}`);
    }
  } else {
    console.log('findings: none.');
  }
}

async function main() {
  const args = parseArgs(process.argv.slice(2));
  const url = resolveUrl(args.url);
  const targets = buildTargets(args, url);
  if (args.out) fs.mkdirSync(args.out, { recursive: true });

  const { chromium } = await loadPlaywright();
  let browser;
  try {
    browser = await launchBrowser(chromium);
  } catch (e) {
    console.error(
      'web-audit: error: could not launch Chromium.\n' +
      `  ${String(e).split('\n')[0]}\n` +
      '  Install a browser with: npx playwright install chromium\n' +
      '  Or set PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH to a Chromium executable.',
    );
    process.exit(1);
  }

  const report = {
    tool: 'web-audit.mjs',
    version: VERSION,
    url,
    auditedAt: new Date().toISOString(),
    // valid is false when any viewport errored or returned a non-2xx HTTP
    // status: the score of such an audit is meaningless and
    // unslop-score.py refuses to score it. Check this before trusting a
    // score; a vacuous 100 from errored viewports is not a pass.
    valid: true,
    invalidReasons: [],
    viewports: [],
    findings: [],
  };

  try {
    for (const target of targets) {
      const where = target.device ? target.device.name : `${target.width}px`;
      try {
        const vp = await auditViewport(browser, target, args);
        report.viewports.push(vp);
        report.findings.push(...vp.findings);
        if (vp.httpOk === false) {
          report.valid = false;
          report.invalidReasons.push(`viewport ${where} returned HTTP ${vp.httpStatus}`);
        }
      } catch (e) {
        const reason = `viewport ${where} failed: ${String(e).split('\n')[0]}`;
        console.error(`web-audit: warning: ${reason}`);
        report.valid = false;
        report.invalidReasons.push(reason);
        report.viewports.push({
          label: target.device ? target.device.name : `${target.width}px`,
          width: target.width, error: String(e).split('\n')[0],
          httpStatus: null, httpOk: false, findings: [],
        });
      }
    }
  } finally {
    await browser.close();
  }

  if (args.out) {
    fs.writeFileSync(path.join(args.out, 'report.json'), JSON.stringify(report, null, 2) + '\n');
  }
  if (args.json) {
    console.log(JSON.stringify(report, null, 2));
  } else {
    printHuman(report);
    if (args.out) console.log(`\nreport written to ${path.join(args.out, 'report.json')}`);
  }
}

main().catch((e) => {
  console.error(`web-audit: error: ${e && e.stack ? e.stack : e}`);
  process.exit(1);
});
