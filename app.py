from flask import Flask, request, jsonify, Response
import subprocess
import sys
import tempfile
import json
import os

app = Flask(__name__)

HTML_PAGE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Veridex AI Content Detection Engine</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=DM+Mono:wght@400;500&family=DM+Sans:wght@300;400;500&display=swap" rel="stylesheet">
<style>
  :root {
    --bg: #0a0b0f;
    --surface: #111318;
    --surface2: #181b22;
    --border: rgba(255,255,255,0.07);
    --border2: rgba(255,255,255,0.13);
    --text: #f0f1f5;
    --muted: #7a7f8e;
    --accent: #6ee7b7;
    --accent-dim: rgba(110,231,183,0.12);
    --red: #f87171;
    --red-dim: rgba(248,113,113,0.12);
    --amber: #fbbf24;
    --amber-dim: rgba(251,191,36,0.12);
    --blue: #60a5fa;
    --blue-dim: rgba(96,165,250,0.10);
    --mono: 'DM Mono', monospace;
    --sans: 'DM Sans', sans-serif;
    --display: 'Syne', sans-serif;
  }

  *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }
  html { scroll-behavior: smooth; }

  body {
    background: var(--bg);
    color: var(--text);
    font-family: var(--sans);
    font-size: 15px;
    line-height: 1.65;
    min-height: 100vh;
  }

  body::before {
    content: '';
    position: fixed;
    inset: 0;
    background-image: url("data:image/svg+xml,%3Csvg viewBox='0 0 256 256' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.9' numOctaves='4' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)' opacity='0.04'/%3E%3C/svg%3E");
    pointer-events: none;
    z-index: 0;
  }

  .wrapper {
    position: relative;
    z-index: 1;
    max-width: 1060px;
    margin: 0 auto;
    padding: 0 24px 80px;
  }

  /* ── HEADER ── */
  header {
    padding: 52px 0 56px;
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    gap: 24px;
    border-bottom: 1px solid var(--border);
    margin-bottom: 52px;
  }

  .logo {
    font-family: var(--display);
    font-size: 22px;
    font-weight: 800;
    letter-spacing: -0.03em;
    color: var(--text);
    display: flex;
    align-items: center;
    gap: 10px;
  }

  .logo-dot {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: var(--accent);
    display: inline-block;
    box-shadow: 0 0 12px var(--accent);
    animation: pulse 2.5s ease-in-out infinite;
  }

  @keyframes pulse {
    0%, 100% { opacity: 1; transform: scale(1); }
    50% { opacity: 0.5; transform: scale(0.75); }
  }

  .tagline {
    font-size: 13px;
    color: var(--muted);
    font-family: var(--mono);
    letter-spacing: 0.06em;
    text-transform: uppercase;
    margin-top: 6px;
  }

  /* ── INPUT AREA ── */
  .input-section {
    display: grid;
    grid-template-columns: 1fr 280px;
    gap: 20px;
    margin-bottom: 40px;
  }

  .textarea-wrap { position: relative; }

  /* ── THEMED SCROLLBAR ── */
  textarea {
    width: 100%;
    min-height: 240px;
    background: var(--surface);
    border: 1px solid var(--border2);
    border-radius: 16px;
    color: var(--text);
    font-family: var(--sans);
    font-size: 15px;
    line-height: 1.7;
    padding: 20px 22px;
    resize: vertical;
    outline: none;
    transition: border-color 0.2s;
    letter-spacing: 0.01em;

    /* Firefox */
    scrollbar-width: thin;
    scrollbar-color: rgba(110,231,183,0.35) rgba(255,255,255,0.04);
  }

  /* Chrome / Edge / Safari */
  textarea::-webkit-scrollbar {
    width: 6px;
  }
  textarea::-webkit-scrollbar-track {
    background: rgba(255,255,255,0.04);
    border-radius: 99px;
    margin: 16px 0;
  }
  textarea::-webkit-scrollbar-thumb {
    background: rgba(110,231,183,0.35);
    border-radius: 99px;
    transition: background 0.2s;
  }
  textarea::-webkit-scrollbar-thumb:hover {
    background: rgba(110,231,183,0.65);
  }

  textarea::placeholder { color: var(--muted); }
  textarea:focus { border-color: rgba(110,231,183,0.4); }

  .char-counter {
    position: absolute;
    bottom: 12px;
    right: 16px;
    font-family: var(--mono);
    font-size: 11px;
    color: var(--muted);
  }

  .side-panel {
    display: flex;
    flex-direction: column;
    gap: 14px;
  }

  .info-box {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 18px 20px;
    flex: 1;
  }

  .info-box h3 {
    font-family: var(--display);
    font-size: 13px;
    font-weight: 700;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: var(--muted);
    margin-bottom: 10px;
  }

  .feature-list {
    list-style: none;
    display: flex;
    flex-direction: column;
    gap: 8px;
  }

  .feature-list li {
    font-size: 13px;
    color: var(--muted);
    display: flex;
    align-items: center;
    gap: 8px;
  }

  .feature-list li::before {
    content: '';
    width: 5px;
    height: 5px;
    border-radius: 50%;
    background: var(--accent);
    flex-shrink: 0;
    opacity: 0.6;
  }

  .btn-analyze {
    background: var(--accent);
    color: #0a0b0f;
    border: none;
    border-radius: 12px;
    padding: 16px 24px;
    font-family: var(--display);
    font-size: 15px;
    font-weight: 700;
    cursor: pointer;
    width: 100%;
    letter-spacing: -0.01em;
    transition: opacity 0.2s, transform 0.15s;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 8px;
  }

  .btn-analyze:hover { opacity: 0.9; transform: translateY(-1px); }
  .btn-analyze:active { transform: translateY(0); }
  .btn-analyze:disabled { opacity: 0.4; cursor: not-allowed; transform: none; }

  .btn-clear {
    background: transparent;
    color: var(--muted);
    border: 1px solid var(--border2);
    border-radius: 12px;
    padding: 12px 24px;
    font-family: var(--sans);
    font-size: 14px;
    cursor: pointer;
    width: 100%;
    transition: color 0.2s, border-color 0.2s;
  }

  .btn-clear:hover { color: var(--text); border-color: rgba(255,255,255,0.25); }

  /* ── LOADING ── */
  .loading-screen {
    display: none;
    text-align: center;
    padding: 60px 0;
  }

  .scan-animation {
    width: 240px;
    height: 3px;
    background: var(--surface2);
    border-radius: 99px;
    margin: 0 auto 24px;
    overflow: hidden;
  }

  .scan-bar {
    height: 100%;
    width: 40%;
    background: var(--accent);
    border-radius: 99px;
    animation: scan 1.4s ease-in-out infinite;
  }

  @keyframes scan {
    0%   { transform: translateX(-100%); }
    100% { transform: translateX(350%); }
  }

  .loading-label {
    font-family: var(--mono);
    font-size: 12px;
    color: var(--muted);
    letter-spacing: 0.1em;
    text-transform: uppercase;
  }

  /* ── RESULTS ── */
  #results { display: none; }

  /* ── VERDICT BANNER ── */
  .verdict-banner {
    border-radius: 20px;
    padding: 36px 40px;
    margin-bottom: 24px;
    display: grid;
    grid-template-columns: 1fr auto;
    align-items: center;
    gap: 32px;
    position: relative;
    overflow: hidden;
    border: 1px solid var(--border2);
  }

  .verdict-banner.verdict-safe    { background: rgba(16,185,129,0.08);  border-color: rgba(110,231,183,0.20); }
  .verdict-banner.verdict-caution { background: rgba(251,191,36,0.07);  border-color: rgba(251,191,36,0.20); }
  .verdict-banner.verdict-warning { background: rgba(251,146,60,0.08);  border-color: rgba(251,146,60,0.20); }
  .verdict-banner.verdict-danger  { background: rgba(248,113,113,0.08); border-color: rgba(248,113,113,0.20); }

  .verdict-label {
    font-family: var(--mono);
    font-size: 11px;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: var(--muted);
    margin-bottom: 8px;
  }

  .verdict-title {
    font-family: var(--display);
    font-size: 34px;
    font-weight: 800;
    letter-spacing: -0.03em;
    line-height: 1.1;
    margin-bottom: 14px;
  }

  .verdict-safe    .verdict-title { color: #6ee7b7; }
  .verdict-caution .verdict-title { color: #fbbf24; }
  .verdict-warning .verdict-title { color: #fb923c; }
  .verdict-danger  .verdict-title { color: #f87171; }

  .verdict-disclaimer {
    font-size: 12px;
    color: var(--muted);
    max-width: 480px;
    line-height: 1.5;
  }

  /* ── PROBABILITY RING ── */
  .prob-ring-wrap {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 10px;
    flex-shrink: 0;
  }

  /*
   * The ring sits inside a slightly raised tile so it
   * doesn't vanish against the banner background.
   */
  .ring-tile {
    width: 148px;
    height: 148px;
    border-radius: 50%;
    background: rgba(0,0,0,0.30);
    border: 1px solid rgba(255,255,255,0.10);
    display: flex;
    align-items: center;
    justify-content: center;
    position: relative;
    box-shadow: 0 0 0 6px rgba(0,0,0,0.15);
  }

  .prob-ring {
    width: 128px;
    height: 128px;
    transform: rotate(-90deg);
    position: relative;
    z-index: 1;
  }

  .prob-ring circle {
    fill: none;
    stroke-linecap: round;
  }

  /* Track — visibly lighter than background */
  .ring-bg {
    stroke-width: 11;
    stroke: rgba(255,255,255,0.12);
  }

  /* Fill — color set dynamically by JS */
  .ring-fill {
    stroke-width: 11;
    stroke-dasharray: 0 360;
    transition: stroke-dasharray 1.1s cubic-bezier(0.4,0,0.2,1),
                stroke 0.4s ease;
    filter: drop-shadow(0 0 6px currentColor);
  }

  /* Color classes applied to the <svg> element */
  .ring-safe    .ring-fill { stroke: #6ee7b7; }
  .ring-caution .ring-fill { stroke: #fbbf24; }
  .ring-warning .ring-fill { stroke: #fb923c; }
  .ring-danger  .ring-fill { stroke: #f87171; }

  /* Glow on the tile matches color */
  .ring-tile.ring-safe    { box-shadow: 0 0 0 6px rgba(0,0,0,0.15), 0 0 28px rgba(110,231,183,0.18); }
  .ring-tile.ring-caution { box-shadow: 0 0 0 6px rgba(0,0,0,0.15), 0 0 28px rgba(251,191,36,0.18); }
  .ring-tile.ring-warning { box-shadow: 0 0 0 6px rgba(0,0,0,0.15), 0 0 28px rgba(251,146,60,0.18); }
  .ring-tile.ring-danger  { box-shadow: 0 0 0 6px rgba(0,0,0,0.15), 0 0 28px rgba(248,113,113,0.22); }

  /* Percentage label floats in center of the ring */
  .prob-center-label {
    position: absolute;
    inset: 0;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    z-index: 2;
    pointer-events: none;
  }

  .prob-pct {
    font-family: var(--display);
    font-size: 26px;
    font-weight: 800;
    letter-spacing: -0.04em;
    line-height: 1;
    color: var(--text);
  }

  .prob-sub {
    font-family: var(--mono);
    font-size: 9px;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: var(--muted);
    margin-top: 3px;
  }

  /* ── METRIC CARDS ── */
  .metrics-row {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 14px;
    margin-bottom: 24px;
  }

  .metric-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 20px 20px 16px;
  }

  .metric-card .mk-label {
    font-family: var(--mono);
    font-size: 11px;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: var(--muted);
    margin-bottom: 8px;
  }

  .metric-card .mk-value {
    font-family: var(--display);
    font-size: 28px;
    font-weight: 700;
    letter-spacing: -0.03em;
    color: var(--text);
  }

  /* ── SECTION LABELS ── */
  .section-label {
    font-family: var(--mono);
    font-size: 11px;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: var(--muted);
    margin-bottom: 14px;
    display: flex;
    align-items: center;
    gap: 10px;
  }

  .section-label::after {
    content: '';
    flex: 1;
    height: 1px;
    background: var(--border);
  }

  /* ── HIGHLIGHTED TEXT ── */
  .highlight-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 16px;
    padding: 28px 30px;
    margin-bottom: 24px;
    font-size: 16px;
    line-height: 2.2;
    color: var(--text);
  }

  .hs {
    border-radius: 5px;
    padding: 3px 6px;
    margin: 2px 1px;
    display: inline;
    cursor: default;
    transition: filter 0.2s;
  }

  .hs:hover { filter: brightness(1.2); }

  .hs.high-ai    { background: rgba(248,113,113,0.18); border-bottom: 2px solid #f87171; }
  .hs.medium-ai  { background: rgba(251,146,60,0.15);  border-bottom: 2px solid #fb923c; }
  .hs.possible-ai{ background: rgba(251,191,36,0.13);  border-bottom: 2px solid #fbbf24; }
  .hs.low-ai     { background: rgba(110,231,183,0.10); border-bottom: 2px solid #6ee7b7; }

  .score-badge {
    display: inline-block;
    margin-left: 4px;
    font-family: var(--mono);
    font-size: 10px;
    font-weight: 500;
    background: rgba(255,255,255,0.08);
    padding: 1px 5px;
    border-radius: 4px;
    vertical-align: middle;
  }

  /* ── LEGEND ── */
  .legend {
    display: flex;
    gap: 20px;
    flex-wrap: wrap;
    margin-bottom: 32px;
    padding: 14px 18px;
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 12px;
    align-items: center;
  }

  .legend-item {
    display: flex;
    align-items: center;
    gap: 7px;
    font-size: 12px;
    color: var(--muted);
  }

  .legend-dot { width: 10px; height: 10px; border-radius: 3px; flex-shrink: 0; }
  .ld-high    { background: #f87171; }
  .ld-medium  { background: #fb923c; }
  .ld-possible{ background: #fbbf24; }
  .ld-low     { background: #6ee7b7; }

  /* ── TWO-COL ── */
  .two-col {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 20px;
    margin-bottom: 24px;
  }

  /* ── TABLE CARD ── */
  .table-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 16px;
    overflow: hidden;
    margin-bottom: 24px;
  }

  .table-card table { width: 100%; border-collapse: collapse; font-size: 13.5px; }

  .table-card th {
    background: var(--surface2);
    color: var(--muted);
    font-family: var(--mono);
    font-size: 11px;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    padding: 12px 16px;
    text-align: left;
    font-weight: 500;
    border-bottom: 1px solid var(--border);
  }

  .table-card td {
    padding: 11px 16px;
    border-bottom: 1px solid var(--border);
    vertical-align: top;
    color: var(--text);
    line-height: 1.5;
  }

  .table-card tr:last-child td { border-bottom: none; }
  .table-card tr:hover td { background: rgba(255,255,255,0.02); }

  /* ── PILLS & SCORES ── */
  .pill {
    display: inline-block;
    padding: 3px 9px;
    border-radius: 6px;
    font-size: 11px;
    font-family: var(--mono);
    font-weight: 500;
    white-space: nowrap;
  }

  .pill.high-ai    { background: rgba(248,113,113,0.12); color: #f87171; }
  .pill.medium-ai  { background: rgba(251,146,60,0.15);  color: #fb923c; }
  .pill.possible-ai{ background: rgba(251,191,36,0.12);  color: #fbbf24; }
  .pill.low-ai     { background: rgba(110,231,183,0.12); color: #6ee7b7; }

  .sc { font-family: var(--mono); font-weight: 500; }
  .sc.high-ai    { color: #f87171; }
  .sc.medium-ai  { color: #fb923c; }
  .sc.possible-ai{ color: #fbbf24; }
  .sc.low-ai     { color: #6ee7b7; }

  /* ── INFO CARD ── */
  .info-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 16px;
    padding: 24px 26px;
  }

  /* ── FLAG LIST ── */
  .flag-list {
    list-style: none;
    display: flex;
    flex-direction: column;
    gap: 10px;
    margin-top: 4px;
  }

  .flag-list li {
    font-size: 13.5px;
    color: var(--text);
    display: flex;
    gap: 10px;
    align-items: flex-start;
    line-height: 1.5;
  }

  .flag-icon {
    width: 18px;
    height: 18px;
    border-radius: 50%;
    background: var(--red-dim);
    color: var(--red);
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 10px;
    flex-shrink: 0;
    margin-top: 2px;
    font-weight: 700;
  }

  .flag-icon.ok { background: var(--accent-dim); color: var(--accent); }

  /* ── FEATURE TABLE ── */
  .feat-table { width: 100%; border-collapse: collapse; font-size: 13px; margin-top: 4px; }
  .feat-table tr { border-bottom: 1px solid var(--border); }
  .feat-table tr:last-child { border-bottom: none; }
  .feat-table td { padding: 9px 0; color: var(--text); line-height: 1.4; }
  .feat-table td:first-child  { color: var(--muted); font-size: 12.5px; width: 60%; }
  .feat-table td:last-child   { font-family: var(--mono); font-size: 12px; text-align: right; }

  /* ── ATTRIBUTION ── */
  .attr-row { padding: 10px 0; border-bottom: 1px solid var(--border); }
  .attr-row:last-child { border-bottom: none; }

  .attr-model {
    font-size: 13px;
    color: var(--text);
    margin-bottom: 4px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
  }

  .attr-bar-wrap { margin-top: 6px; display: flex; align-items: center; gap: 10px; }
  .attr-bar-bg   { flex: 1; height: 4px; background: var(--surface2); border-radius: 99px; overflow: hidden; }
  .attr-bar-fill { height: 100%; background: var(--blue); border-radius: 99px; transition: width 0.8s ease; }
  .attr-pct      { font-family: var(--mono); font-size: 11px; color: var(--muted); min-width: 34px; text-align: right; }
  .attr-evidence { font-size: 11.5px; color: var(--muted); margin-top: 2px; }

  /* ── ERROR BANNER ── */
  .error-banner {
    background: var(--red-dim);
    border: 1px solid rgba(248,113,113,0.25);
    border-radius: 14px;
    padding: 18px 22px;
    color: var(--red);
    font-size: 14px;
    margin-bottom: 24px;
    display: none;
  }

  /* ── ANIMATIONS ── */
  .fade-in { animation: fadeIn 0.5s ease forwards; }

  @keyframes fadeIn {
    from { opacity: 0; transform: translateY(12px); }
    to   { opacity: 1; transform: translateY(0); }
  }

  /* ── RESPONSIVE ── */
  @media (max-width: 860px) {
    .input-section  { grid-template-columns: 1fr; }
    .metrics-row    { grid-template-columns: 1fr 1fr; }
    .two-col        { grid-template-columns: 1fr; }
    .verdict-banner { grid-template-columns: 1fr; }
    .prob-ring-wrap { flex-direction: row; align-items: center; }
  }

  @media (max-width: 560px) {
    .metrics-row  { grid-template-columns: 1fr 1fr; }
    .verdict-title { font-size: 26px; }
    header        { flex-direction: column; gap: 8px; }
  }
</style>
</head>
<body>
<div class="wrapper">

  <header>
    <div>
      <div class="logo"><span class="logo-dot"></span>Veridex</div>
      <div class="tagline">AI Content Detection Engine</div>
    </div>
  </header>

  <!-- INPUT -->
  <div class="input-section">
    <div class="textarea-wrap">
      <textarea id="inputText"
        placeholder="Paste student assignment text here. Minimum 20 words recommended for accurate analysis."
        oninput="updateCounter()"></textarea>
      <span class="char-counter" id="charCount">0 words</span>
    </div>
    <div class="side-panel">
      <div class="info-box">
        <h3>What we detect</h3>
        <ul class="feature-list">
          <li>Sentence-level AI probability</li>
          <li>Burstiness &amp; perplexity signals</li>
          <li>Passive voice &amp; contraction rates</li>
          <li>Vocabulary richness patterns</li>
          <li>Model family attribution</li>
          <li>Chatbot linguistic markers</li>
        </ul>
      </div>
      <button class="btn-analyze" id="analyzeBtn" onclick="analyzeText()">
        <svg width="16" height="16" viewBox="0 0 16 16" fill="none">
          <circle cx="8" cy="8" r="6.5" stroke="currentColor" stroke-width="1.5"/>
          <path d="M5 8l2 2 4-4" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>
        </svg>
        Analyze Text
      </button>
      <button class="btn-clear" onclick="clearAll()">Clear</button>
    </div>
  </div>

  <!-- LOADING -->
  <div class="loading-screen" id="loadingScreen">
    <div class="scan-animation"><div class="scan-bar"></div></div>
    <div class="loading-label" id="loadingLabel">Initializing scan…</div>
  </div>

  <!-- ERROR -->
  <div class="error-banner" id="errorBanner"></div>

  <!-- RESULTS -->
  <div id="results">

    <!-- Verdict Banner -->
    <div class="verdict-banner fade-in" id="verdictBanner">
      <div>
        <div class="verdict-label">Detection Result</div>
        <div class="verdict-title" id="verdictTitle">—</div>
        <div class="verdict-disclaimer">
          This result is an AI-based estimate. It supports teacher review and should not be used as sole proof of misconduct. Multiple signals are aggregated to produce this score.
        </div>
      </div>

      <!-- Ring in a raised tile -->
      <div class="prob-ring-wrap">
        <div class="ring-tile" id="ringTile">
          <svg class="prob-ring" id="probRingSvg" viewBox="0 0 128 128">
            <circle class="ring-bg"   cx="64" cy="64" r="54"/>
            <circle class="ring-fill" id="ringFill" cx="64" cy="64" r="54"/>
          </svg>
          <div class="prob-center-label">
            <span class="prob-pct" id="probPct">—</span>
            <span class="prob-sub">AI score</span>
          </div>
        </div>
      </div>
    </div>

    <!-- Metrics -->
    <div class="metrics-row fade-in">
      <div class="metric-card">
        <div class="mk-label">AI Probability</div>
        <div class="mk-value" id="mkProb">—</div>
      </div>
      <div class="metric-card">
        <div class="mk-label">Confidence</div>
        <div class="mk-value" id="mkConf">—</div>
      </div>
      <div class="metric-card">
        <div class="mk-label">Word Count</div>
        <div class="mk-value" id="mkWords">—</div>
      </div>
      <div class="metric-card">
        <div class="mk-label">Sentences</div>
        <div class="mk-value" id="mkSents">—</div>
      </div>
    </div>

    <!-- Legend -->
    <div class="legend fade-in">
      <div class="legend-item"><span class="legend-dot ld-high"></span> High AI (≥70%)</div>
      <div class="legend-item"><span class="legend-dot ld-medium"></span> Medium AI (50–69%)</div>
      <div class="legend-item"><span class="legend-dot ld-possible"></span> Possible AI (35–49%)</div>
      <div class="legend-item"><span class="legend-dot ld-low"></span> Low AI / Human-like (&lt;35%)</div>
    </div>

    <!-- Highlighted Text -->
    <div class="section-label">Annotated text</div>
    <div class="highlight-card fade-in" id="highlightBox"></div>

    <!-- Sentence Table -->
    <div class="section-label" style="margin-top:32px">Sentence-level breakdown</div>
    <div class="table-card fade-in">
      <table>
        <thead>
          <tr>
            <th style="width:38px">#</th>
            <th style="width:80px">Score</th>
            <th style="width:110px">Level</th>
            <th>Sentence</th>
            <th style="width:180px">Flags</th>
          </tr>
        </thead>
        <tbody id="sentenceBody"></tbody>
      </table>
    </div>

    <!-- Flags + Features -->
    <div class="two-col fade-in">
      <div class="info-card">
        <div class="section-label">Warning flags</div>
        <ul class="flag-list" id="flagList"></ul>
      </div>
      <div class="info-card">
        <div class="section-label">Feature breakdown</div>
        <table class="feat-table" id="featTable"></table>
      </div>
    </div>

    <!-- Model Attribution -->
    <div class="section-label">Model attribution signals</div>
    <div class="info-card fade-in">
      <div id="attrList"></div>
    </div>

  </div><!-- /#results -->
</div><!-- /.wrapper -->

<script>
  /* ── helpers ── */
  function esc(s) {
    return String(s)
      .replace(/&/g,'&amp;').replace(/</g,'&lt;')
      .replace(/>/g,'&gt;').replace(/"/g,'&quot;');
  }

  function updateCounter() {
    const t = document.getElementById('inputText').value.trim();
    const w = t ? t.split(/\s+/).length : 0;
    document.getElementById('charCount').textContent = w + ' word' + (w !== 1 ? 's' : '');
  }

  function clearAll() {
    document.getElementById('inputText').value = '';
    document.getElementById('charCount').textContent = '0 words';
    document.getElementById('results').style.display = 'none';
    document.getElementById('errorBanner').style.display = 'none';
  }

  function getClass(s) {
    return s >= 0.70 ? 'high-ai' : s >= 0.50 ? 'medium-ai' : s >= 0.35 ? 'possible-ai' : 'low-ai';
  }
  function getLabel(s) {
    return s >= 0.70 ? 'High AI' : s >= 0.50 ? 'Medium AI' : s >= 0.35 ? 'Possible AI' : 'Low AI';
  }

  /* verdict class → ring color class (same 4-tier system) */
  function getVerdictClass(p) {
    return p >= 0.70 ? 'verdict-danger' : p >= 0.50 ? 'verdict-warning' : p >= 0.35 ? 'verdict-caution' : 'verdict-safe';
  }
  function getRingClass(p) {
    return p >= 0.70 ? 'ring-danger' : p >= 0.50 ? 'ring-warning' : p >= 0.35 ? 'ring-caution' : 'ring-safe';
  }

  function splitSentences(text) {
    const abbrevs = /\b(Mr|Mrs|Ms|Dr|Prof|Sr|Jr|vs|etc|Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\./gi;
    const ph = text.replace(abbrevs, m => m.replace('.', '\x00'));
    return ph.split(/(?<=[.!?])\s+(?=[A-Z"'])/)
             .map(p => p.replace(/\x00/g, '.').trim())
             .filter(Boolean);
  }

  /* ── loading steps ── */
  const STEPS = [
    'Tokenizing input…',
    'Computing perplexity…',
    'Extracting stylometric features…',
    'Running sentence classifier…',
    'Aggregating signals…',
    'Generating report…',
  ];

  /* ── analyze ── */
  async function analyzeText() {
    const text = document.getElementById('inputText').value.trim();
    if (!text) return;

    const words = text.split(/\s+/).length;
    if (words < 20)    { showError('Please enter at least 20 words for a meaningful analysis.'); return; }
    if (words > 15000) { showError('Text exceeds 15,000 word limit. Please shorten your input.'); return; }

    document.getElementById('results').style.display = 'none';
    document.getElementById('errorBanner').style.display = 'none';

    const loading = document.getElementById('loadingScreen');
    loading.style.display = 'block';
    document.getElementById('analyzeBtn').disabled = true;

    let idx = 0;
    const labelEl = document.getElementById('loadingLabel');
    const timer = setInterval(() => {
      if (idx < STEPS.length) labelEl.textContent = STEPS[idx++];
    }, 420);

    let data;
    try {
      const resp = await fetch('/api/scan', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text })
      });
      if (!resp.ok) {
        let msg = await resp.text();
        try { const j = JSON.parse(msg); msg = j.error || msg; } catch (_) {}
        throw new Error(msg);
      }
      data = await resp.json();
    } catch (e) {
      clearInterval(timer);
      loading.style.display = 'none';
      document.getElementById('analyzeBtn').disabled = false;
      showError('Scan failed: ' + e.message);
      return;
    }

    clearInterval(timer);
    loading.style.display = 'none';
    document.getElementById('analyzeBtn').disabled = false;
    renderResults(data, text);
  }

  function showError(msg) {
    const el = document.getElementById('errorBanner');
    el.textContent = msg;
    el.style.display = 'block';
  }

  /* ── render ── */
  function renderResults(data, text) {
    const p        = data.ai_probability || 0;
    const sentences = splitSentences(text);
    const scores   = data.sentence_scores || [];
    const features = data.features || {};
    const pct      = Math.round(p * 100);

    /* — verdict banner — */
    const vClass = getVerdictClass(p);
    const banner = document.getElementById('verdictBanner');
    banner.className = 'verdict-banner fade-in ' + vClass;
    document.getElementById('verdictTitle').textContent = data.verdict || '—';

    /* — ring — */
    const rClass   = getRingClass(p);
    const tile     = document.getElementById('ringTile');
    const svg      = document.getElementById('probRingSvg');

    // strip old color classes
    ['ring-safe','ring-caution','ring-warning','ring-danger'].forEach(c => {
      tile.classList.remove(c);
      svg.classList.remove(c);
    });
    tile.classList.add(rClass);
    svg.classList.add(rClass);

    // animate stroke-dasharray
    const r             = 54;
    const circumference = 2 * Math.PI * r;   // ≈ 339.3
    const ring          = document.getElementById('ringFill');
    ring.style.strokeDasharray = `0 ${circumference}`;
    requestAnimationFrame(() => {
      requestAnimationFrame(() => {
        ring.style.strokeDasharray = `${(p * circumference).toFixed(1)} ${circumference}`;
      });
    });

    document.getElementById('probPct').textContent = pct + '%';

    /* — metric cards — */
    document.getElementById('mkProb').textContent  = pct + '%';
    const conf = (data.confidence || '—');
    document.getElementById('mkConf').textContent  = conf.charAt(0).toUpperCase() + conf.slice(1);
    document.getElementById('mkWords').textContent = (features.word_count || '—').toLocaleString();
    document.getElementById('mkSents').textContent = features.sentence_count || sentences.length;

    /* — highlighted text — */
    let hlHtml = '';
    sentences.forEach((s, i) => {
      const sc   = (scores[i] || {}).ai_probability || 0;
      const cls  = getClass(sc);
      const pctS = Math.round(sc * 100);
      hlHtml += `<span class="hs ${cls}" title="AI score: ${pctS}%">${esc(s)}<span class="score-badge">${pctS}%</span></span> `;
    });
    document.getElementById('highlightBox').innerHTML = hlHtml;

    /* — sentence table — */
    let tHtml = '';
    sentences.forEach((s, i) => {
      const sc  = (scores[i] || {}).ai_probability || 0;
      const fl  = (scores[i] || {}).flags || [];
      const cls = getClass(sc);
      tHtml += `<tr>
        <td style="color:var(--muted);font-family:var(--mono);font-size:12px">${i+1}</td>
        <td><span class="sc ${cls}">${(sc*100).toFixed(1)}%</span></td>
        <td><span class="pill ${cls}">${getLabel(sc)}</span></td>
        <td style="max-width:380px">${esc(s)}</td>
        <td style="font-size:12px;color:var(--muted)">${fl.length ? fl.map(f=>esc(f)).join(', ') : 'None'}</td>
      </tr>`;
    });
    document.getElementById('sentenceBody').innerHTML = tHtml;

    /* — flags — */
    const flags = data.flags || [];
    let flHtml = flags.length
      ? flags.map(f => `<li><span class="flag-icon">!</span><span>${esc(f)}</span></li>`).join('')
      : `<li><span class="flag-icon ok">✓</span><span style="color:var(--muted)">No major warning flags detected.</span></li>`;
    document.getElementById('flagList').innerHTML = flHtml;

    /* — features — */
    const featNames = [
      ['burstiness',              'Burstiness'],
      ['sentence_length_variance','Sentence Length Variance'],
      ['vocabulary_richness',     'Vocabulary Richness'],
      ['zipf_deviation',          'Zipf Deviation'],
      ['passive_voice_ratio',     'Passive Voice Ratio'],
      ['contraction_rate',        'Contraction Rate'],
      ['first_person_ratio',      'First-Person Ratio'],
      ['chatbot_marker_score',    'Chatbot Marker Score'],
    ];
    let ftHtml = '';
    featNames.forEach(([k, label]) => {
      if (k in features) {
        const v = typeof features[k] === 'number' ? features[k].toFixed(4) : features[k];
        ftHtml += `<tr><td>${esc(label)}</td><td>${esc(v)}</td></tr>`;
      }
    });
    document.getElementById('featTable').innerHTML = ftHtml;

    /* — attribution — */
    const attrs = (data.model_attribution || []).slice(0, 5);
    let aHtml = attrs.map(item => {
      const conf = Math.round((item.confidence || 0) * 100);
      const ev   = (item.evidence || []).join(', ') || 'No direct marker detected';
      return `<div class="attr-row">
        <div class="attr-model">
          <span>${esc(item.model)}</span>
          <span class="attr-pct">${conf}%</span>
        </div>
        <div class="attr-bar-wrap">
          <div class="attr-bar-bg"><div class="attr-bar-fill" style="width:${conf}%"></div></div>
        </div>
        <div class="attr-evidence">${esc(ev)}</div>
      </div>`;
    }).join('');
    document.getElementById('attrList').innerHTML =
      aHtml || '<span style="color:var(--muted);font-size:13px">No attribution data available.</span>';

    /* — show & scroll — */
    const resultsEl = document.getElementById('results');
    resultsEl.style.display = 'block';
    resultsEl.scrollIntoView({ behavior: 'smooth', block: 'start' });
  }
</script>
</body>
</html>
"""

# ── Flask routes ──────────────────────────────────────────────────────────────

@app.route("/")
def index():
    return Response(HTML_PAGE, mimetype="text/html")


@app.route("/api/scan", methods=["POST"])
def api_scan():
    try:
        payload    = request.get_json(force=True, silent=True) or {}
        text       = (payload.get("text") or "").strip()

        if not text:
            return jsonify({"error": "No text was provided."}), 400

        word_count = len(text.split())
        if word_count < 20:
            return jsonify({"error": "Please enter at least 20 words for a meaningful analysis."}), 400

        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".txt", delete=False, encoding="utf-8"
        ) as f:
            f.write(text)
            file_path = f.name

        try:
            result = subprocess.run(
                [sys.executable, "-m", "veridex", file_path, "--sentences", "--format", "json"],
                capture_output=True,
                text=True,
                timeout=60,
                check=True,
            )
            data = json.loads(result.stdout)
            return jsonify(data)

        except subprocess.TimeoutExpired:
            return jsonify({"error": "veridex timed out. Try a shorter text."}), 504

        except subprocess.CalledProcessError as e:
            return jsonify({
                "error":   "veridex failed to analyze the text.",
                "details": e.stderr or e.stdout,
            }), 500

        finally:
            try:
                os.remove(file_path)      # always clean up the temp file
            except OSError:
                pass

    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=7860, debug=False)