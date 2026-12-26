from functools import partial
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
import subprocess
import sys
import threading
import time
import webbrowser


# ---------------------------------------------------------------------------
# ការកំណត់លំនាំដើម (អាចកែឈ្មោះ និងពាក្យជូនពរនៅទីនេះ ឬចុចប៊ូតុង "កែលិខិត (E)" ក្នុងកម្មវិធី)
# Default Configuration (Edit here or customize live inside the app)
# ---------------------------------------------------------------------------
DEFAULT_CONFIG = {
    "recipient": "មនុស្សពិសេសក្នុងបេះដូង",
    "dob_label": "ថ្ងៃខួបកំណើតដ៏សែនពិសេស • Happy Birthday",
    "sender": "ពីមនុស្សដែលតែងតែស្រលាញ់អ្នក",
    "preset": "romantic",
    "presets": {
        "romantic": {
            "label": "ស្នេហា / មនុស្សពិសេស",
            "title": "រីករាយថ្ងៃខួបកំណើត",
            "body": (
                "សួស្តីមនុស្សពិសេសក្នុងបេះដូង...\n\n"
                "ក្នុងឱកាសថ្ងៃខួបកំណើតដ៏មានអត្ថន័យនេះ "
                "ខ្ញុំសូមជូនពរឱ្យអ្នកមានសុខភាពល្អបរិបូរណ៍ សម្រស់កាន់តែស្រស់ស្អាត "
                "និងមានស្នាមញញឹមដ៏កក់ក្តៅជារៀងរាល់ថ្ងៃ។\n\n"
                "អរគុណដែលតែងតែនៅក្បែរ ផ្តល់ក្តីស្រលាញ់ ភាពកក់ក្តៅ "
                "និងធ្វើឱ្យរាល់ថ្ងៃរបស់ខ្ញុំកាន់តែមានន័យ។ "
                "សូមឱ្យបំណងប្រាថ្នាទាំងអស់របស់អ្នកក្លាយជាការពិត "
                "ជួបតែសំណាងល្អ និងភាពជោគជ័យគ្រប់ជំហាន។\n\n"
                "មិនថាពេលណាក៏ដោយ ខ្ញុំនឹងនៅក្បែរចាំគាំទ្រ និងស្រលាញ់អ្នកជានិច្ច។"
            ),
        },
        "family": {
            "label": "គ្រួសារ / អ្នកមានគុណ",
            "title": "រីករាយថ្ងៃខួបកំណើត",
            "body": (
                "គោរពជូនពរក្នុងថ្ងៃខួបកំណើតដ៏ឧត្តុង្គឧត្តម...\n\n"
                "ក្នុងថ្ងៃដ៏ពិសេសនេះ ខ្ញុំសូមគោរពជូនពរឱ្យមានសុខភាពល្អរឹងមាំ "
                "អាយុយឺនយូរ ចិត្តស្ងប់សុខ និងពោរពេញដោយសុភមង្គលជារៀងរាល់ថ្ងៃ។\n\n"
                "អរគុណសម្រាប់ក្តីស្រលាញ់ ការលះបង់ និងការមើលថែដ៏ធំធេងកន្លងមក។ "
                "សូមឱ្យរាល់ការងារ និងបំណងប្រាថ្នាទាំងឡាយទទួលបានជោគជ័យ "
                "ព្រមទាំងសើចញញឹមជាមួយគ្រួសារជារៀងរហូត។"
            ),
        },
        "friend": {
            "label": "មិត្តភក្តិជិតស្និទ្ធ",
            "title": "រីករាយថ្ងៃខួបកំណើត",
            "body": (
                "រីករាយថ្ងៃកំណើតណាមិត្តសម្លាញ់!\n\n"
                "ជូនពរឱ្យថ្ងៃនេះ និងថ្ងៃខាងមុខពោរពេញទៅដោយភាពរីករាយ "
                "សុខភាពល្អ ជោគជ័យក្នុងការសិក្សា និងការងារ "
                "ព្រមទាំងសម្រេចបាននូវក្តីស្រមៃដែលអ្នកប៉ងប្រាថ្នា។\n\n"
                "អរគុណសម្រាប់មិត្តភាពដ៏ល្អ និងអនុស្សាវរីយ៍ល្អៗកន្លងមក។ "
                "សូមឱ្យសំណាងល្អ និងស្នាមញញឹមនៅជាមួយអ្នកជានិច្ច!"
            ),
        },
    },
}


HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="km">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Happy Birthday 3D — កាដូពិសេសសម្រាប់មនុស្សជាទីស្រលាញ់</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Moul&family=Noto+Sans+Khmer:wght@400;600;700&display=swap" rel="stylesheet">
<style>
  :root {
    --bg-top: #260b3d;
    --bg-mid: #120624;
    --bg-bot: #05020c;
    --accent: #ff4d8d;
    --accent-soft: #ffb3d1;
    --gold: #ffd166;
    --glass-bg: rgba(24, 9, 40, 0.54);
    --glass-border: rgba(255, 209, 102, 0.44);
    --text-main: #fff7fa;
    --text-muted: #e9c6d7;
    --font-display: 'Khmer OS Moul', 'Moul', 'Khmer OS Muol Light', 'Noto Serif Khmer', serif;
    --font-body: 'Noto Sans Khmer', 'Kantumruy', 'Khmer OS Siemreap', 'Khmer OS Battambang', 'Leelawadee UI', sans-serif;
  }

  * {
    box-sizing: border-box;
    margin: 0;
    padding: 0;
    -webkit-font-smoothing: antialiased;
  }

  html, body {
    width: 100%;
    height: 100%;
    overflow: hidden;
    background: radial-gradient(ellipse at 34% 24%, var(--bg-top) 0%, var(--bg-mid) 44%, var(--bg-bot) 100%);
    color: var(--text-main);
    font-family: var(--font-body);
    user-select: none;
    transition: background 0.7s ease;
  }

  #scene {
    position: fixed;
    inset: 0;
    width: 100%;
    height: 100%;
    display: block;
    cursor: grab;
  }
  #scene:active { cursor: grabbing; }

  /* Top HUD */
  .top-hud {
    position: fixed;
    top: 16px;
    left: 22px;
    right: 22px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    pointer-events: none;
    z-index: 12;
  }

  .hud-pill {
    display: inline-flex;
    align-items: center;
    gap: 10px;
    padding: 8px 16px;
    border-radius: 999px;
    background: rgba(14, 6, 26, 0.48);
    border: 1px solid rgba(255, 255, 255, 0.13);
    backdrop-filter: blur(14px);
    font-size: 12.5px;
    color: var(--accent-soft);
    box-shadow: 0 8px 24px rgba(0,0,0,0.28);
  }

  .hud-dot {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: var(--accent);
    box-shadow: 0 0 12px var(--accent);
    animation: pulseDot 1.6s infinite ease-in-out;
  }
  @keyframes pulseDot {
    0%, 100% { transform: scale(1); opacity: 0.8; }
    50% { transform: scale(1.5); opacity: 1; }
  }

  /* Intro Overlay */
  .intro-overlay {
    position: fixed;
    inset: 0;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: flex-end;
    padding-bottom: 92px;
    pointer-events: none;
    z-index: 15;
    transition: opacity 0.55s ease, visibility 0.55s ease, transform 0.55s ease;
  }
  .intro-overlay.hidden {
    opacity: 0;
    visibility: hidden;
    transform: translateY(22px);
    pointer-events: none;
  }

  .intro-badge {
    padding: 4px 14px;
    border-radius: 999px;
    background: rgba(255, 209, 102, 0.14);
    border: 1px solid rgba(255, 209, 102, 0.35);
    color: var(--gold);
    font-size: 11.5px;
    letter-spacing: 1px;
    margin-bottom: 8px;
  }

  .intro-recipient {
    font-family: var(--font-display);
    font-size: clamp(22px, 2.7vw, 31px);
    background: linear-gradient(120deg, #ffffff 10%, var(--gold) 50%, var(--accent-soft) 90%);
    -webkit-background-clip: text;
    background-clip: text;
    color: transparent;
    filter: drop-shadow(0 6px 22px rgba(255, 77, 141, 0.36));
    margin-bottom: 6px;
    text-align: center;
  }

  .intro-sub {
    font-size: 13.5px;
    color: var(--text-muted);
    margin-bottom: 18px;
  }

  .cta-btn {
    pointer-events: auto;
    position: relative;
    display: inline-flex;
    align-items: center;
    gap: 10px;
    padding: 14px 32px;
    border-radius: 999px;
    border: 1.5px solid rgba(255, 209, 102, 0.8);
    background: linear-gradient(135deg, rgba(255, 77, 141, 0.94), rgba(192, 38, 125, 0.94));
    color: #ffffff;
    font-family: var(--font-body);
    font-size: 15px;
    font-weight: 700;
    cursor: pointer;
    box-shadow: 0 14px 42px rgba(255, 77, 141, 0.48), inset 0 1px 0 rgba(255,255,255,0.4);
    transition: transform 0.22s ease, box-shadow 0.22s ease;
    overflow: hidden;
  }
  .cta-btn::after {
    content: "";
    position: absolute;
    top: -50%;
    left: -65%;
    width: 45%;
    height: 200%;
    background: linear-gradient(90deg, transparent, rgba(255,255,255,0.42), transparent);
    transform: rotate(22deg);
    animation: shimmerSweep 3s infinite;
  }
  @keyframes shimmerSweep {
    0% { left: -65%; }
    45%, 100% { left: 140%; }
  }
  .cta-btn:hover {
    transform: translateY(-2px) scale(1.04);
    box-shadow: 0 18px 50px rgba(255, 77, 141, 0.68);
  }

  /* Luxury Holographic Illuminated Card Stage */
  .letter-stage {
    position: fixed;
    top: 56px;
    bottom: 84px;
    right: 3.8vw;
    width: min(495px, 44vw);
    display: flex;
    align-items: center;
    justify-content: center;
    perspective: 1100px;
    pointer-events: none;
    z-index: 20;
    opacity: 0;
    transform: translateX(52px) scale(0.95);
    transition: opacity 0.65s cubic-bezier(0.22, 1, 0.36, 1), transform 0.65s cubic-bezier(0.22, 1, 0.36, 1);
  }
  .letter-stage.visible {
    opacity: 1;
    transform: translateX(0) scale(1);
    pointer-events: auto;
  }

  .card-shell {
    position: relative;
    width: 100%;
    max-height: 100%;
    border-radius: 30px;
    transform-style: preserve-3d;
    transition: transform 0.16s ease-out;
    display: flex;
  }

  .glass-card {
    position: relative;
    width: 100%;
    max-height: calc(100vh - 144px);
    overflow-y: auto;
    padding: 26px 34px 22px;
    border-radius: 28.5px;
    border: 1.5px solid rgba(255, 209, 102, 0.55);
    background:
      radial-gradient(circle at 85% 12%, rgba(255, 77, 141, 0.18), transparent 48%),
      radial-gradient(circle at 15% 88%, rgba(255, 209, 102, 0.10), transparent 48%),
      var(--glass-bg);
    backdrop-filter: blur(26px) saturate(145%);
    -webkit-backdrop-filter: blur(26px) saturate(145%);
    box-shadow:
      0 28px 76px rgba(0, 0, 0, 0.65),
      0 0 46px rgba(255, 77, 141, 0.22),
      inset 0 1px 0 rgba(255, 255, 255, 0.22);
    text-align: center;
    scrollbar-width: thin;
    scrollbar-color: rgba(255, 179, 209, 0.35) transparent;
  }

  /* Corner SVG Rose-Gold Filigree Ornaments */
  .corner-filigree {
    position: absolute;
    width: 34px;
    height: 34px;
    opacity: 0.65;
    pointer-events: none;
    color: var(--gold);
  }
  .corner-filigree.tl { top: 12px; left: 12px; }
  .corner-filigree.tr { top: 12px; right: 12px; transform: scaleX(-1); }
  .corner-filigree.bl { bottom: 12px; left: 12px; transform: scaleY(-1); }
  .corner-filigree.br { bottom: 12px; right: 12px; transform: scale(-1); }

  .card-emblem {
    width: 68px;
    height: 68px;
    margin: 0 auto 12px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    background: radial-gradient(circle, rgba(255, 77, 141, 0.32), rgba(255, 209, 102, 0.14));
    border: 1.5px solid rgba(255, 209, 102, 0.72);
    box-shadow: 0 0 26px rgba(255, 77, 141, 0.4);
    font-size: 28px;
    overflow: hidden;
  }
  .card-emblem.has-photo {
    width: 92px;
    height: 92px;
    padding: 0;
  }
  .card-emblem img {
    width: 100%;
    height: 100%;
    object-fit: cover;
  }

  .card-title {
    font-family: var(--font-display);
    font-size: clamp(20px, 2.15vw, 26px);
    line-height: 1.45;
    background: linear-gradient(120deg, #ffffff 0%, var(--gold) 48%, var(--accent-soft) 100%);
    -webkit-background-clip: text;
    background-clip: text;
    color: transparent;
    margin-bottom: 6px;
  }

  .card-recipient {
    display: inline-block;
    padding: 4px 16px;
    border-radius: 999px;
    background: rgba(255, 77, 141, 0.18);
    border: 1px solid rgba(255, 179, 209, 0.32);
    color: var(--gold);
    font-size: 13.5px;
    font-weight: 700;
    margin-bottom: 6px;
  }

  .card-dob {
    font-size: 12px;
    color: var(--text-muted);
    margin-bottom: 14px;
    opacity: 0.92;
  }

  .ornament-divider {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 10px;
    margin: 0 auto 15px;
    width: 82%;
    color: var(--accent-soft);
    font-size: 12px;
  }
  .ornament-divider::before,
  .ornament-divider::after {
    content: "";
    flex: 1;
    height: 1px;
    background: linear-gradient(90deg, transparent, rgba(255, 209, 102, 0.6), transparent);
  }

  .card-body {
    font-size: 14.5px;
    line-height: 1.92;
    color: var(--text-main);
    text-align: center;
    white-space: pre-wrap;
    overflow-wrap: break-word;
    margin-bottom: 16px;
    user-select: text;
  }
  .card-body .reveal-line {
    opacity: 0;
    transform: translateY(8px);
    animation: fadeUpLine 0.45s ease forwards;
  }
  @keyframes fadeUpLine {
    to { opacity: 1; transform: translateY(0); }
  }

  .card-footer {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 8px;
    padding-top: 12px;
    border-top: 1px solid rgba(255, 255, 255, 0.1);
  }

  .sig-name {
    font-size: 14px;
    font-weight: 700;
    color: var(--accent-soft);
  }

  .love-pulse-btn {
    display: inline-flex;
    align-items: center;
    gap: 7px;
    padding: 6px 15px;
    border-radius: 999px;
    border: 1px solid rgba(255, 179, 209, 0.36);
    background: rgba(255, 77, 141, 0.16);
    color: #fff6fa;
    font-family: var(--font-body);
    font-size: 12px;
    font-weight: 600;
    cursor: pointer;
    transition: transform 0.16s ease, background 0.16s ease;
  }
  .love-pulse-btn:hover {
    background: rgba(255, 77, 141, 0.38);
    transform: scale(1.05);
  }
  .love-pulse-btn:active {
    transform: scale(0.95);
  }

  /* Floating Glass Dock */
  .dock {
    position: fixed;
    bottom: 16px;
    left: 50%;
    transform: translateX(-50%);
    display: flex;
    align-items: center;
    gap: 5px;
    padding: 7px 10px;
    border-radius: 999px;
    background: rgba(11, 5, 22, 0.68);
    backdrop-filter: blur(20px);
    -webkit-backdrop-filter: blur(20px);
    border: 1px solid rgba(255, 255, 255, 0.15);
    box-shadow: 0 14px 38px rgba(0, 0, 0, 0.55);
    z-index: 30;
    max-width: calc(100vw - 24px);
    overflow-x: auto;
    scrollbar-width: none;
  }
  .dock::-webkit-scrollbar { display: none; }

  .dock-btn {
    display: inline-flex;
    align-items: center;
    gap: 5px;
    padding: 7px 12px;
    border-radius: 999px;
    border: 1px solid transparent;
    background: rgba(255, 255, 255, 0.06);
    color: #f8eef4;
    font-family: var(--font-body);
    font-size: 12px;
    font-weight: 600;
    white-space: nowrap;
    cursor: pointer;
    transition: background 0.18s ease, border-color 0.18s ease, transform 0.18s ease;
  }
  .dock-btn:hover {
    background: rgba(255, 77, 141, 0.30);
    border-color: rgba(255, 209, 102, 0.55);
    transform: translateY(-2px);
  }
  .dock-btn.active {
    background: rgba(255, 77, 141, 0.44);
    border-color: rgba(255, 209, 102, 0.78);
    color: #ffffff;
  }

  /* Toast & Music Popover */
  .toast {
    position: fixed;
    top: 66px;
    left: 50%;
    transform: translateX(-50%) translateY(-10px);
    padding: 9px 22px;
    border-radius: 999px;
    background: rgba(20, 9, 34, 0.88);
    border: 1px solid var(--gold);
    backdrop-filter: blur(14px);
    color: var(--gold);
    font-size: 13px;
    font-weight: 700;
    opacity: 0;
    pointer-events: none;
    z-index: 40;
    transition: opacity 0.3s ease, transform 0.3s ease;
  }
  .toast.show {
    opacity: 1;
    transform: translateX(-50%) translateY(0);
  }

  .music-popover {
    position: fixed;
    bottom: 74px;
    left: 50%;
    transform: translateX(-50%) translateY(12px);
    width: min(360px, calc(100vw - 32px));
    padding: 16px 18px;
    border-radius: 20px;
    background: rgba(20, 9, 36, 0.90);
    backdrop-filter: blur(22px);
    border: 1px solid var(--glass-border);
    box-shadow: 0 22px 54px rgba(0, 0, 0, 0.65);
    z-index: 35;
    opacity: 0;
    visibility: hidden;
    pointer-events: none;
    transition: opacity 0.22s ease, transform 0.22s ease, visibility 0.22s ease;
  }
  .music-popover.open {
    opacity: 1;
    visibility: visible;
    pointer-events: auto;
    transform: translateX(-50%) translateY(0);
  }
  .music-pop-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 10px;
    font-size: 13px;
    font-weight: 700;
    color: var(--gold);
  }
  .track-list {
    display: flex;
    flex-direction: column;
    gap: 6px;
    margin-bottom: 12px;
  }
  .track-btn {
    width: 100%;
    text-align: left;
    padding: 8px 12px;
    border-radius: 12px;
    border: 1px solid rgba(255, 255, 255, 0.1);
    background: rgba(255, 255, 255, 0.05);
    color: var(--text-main);
    font-family: var(--font-body);
    font-size: 12.5px;
    cursor: pointer;
    display: flex;
    align-items: center;
    justify-content: space-between;
    transition: background 0.16s ease, border-color 0.16s ease;
  }
  .track-btn:hover { background: rgba(255, 77, 141, 0.22); border-color: rgba(255, 179, 209, 0.4); }
  .track-btn.active { background: rgba(255, 77, 141, 0.36); border-color: var(--gold); font-weight: 700; }
  .vol-row { display: flex; align-items: center; gap: 10px; font-size: 12px; color: var(--text-muted); }
  .vol-row input[type="range"] { flex: 1; accent-color: var(--accent); cursor: pointer; }

  /* Personalize Modal */
  .modal-backdrop {
    position: fixed;
    inset: 0;
    background: rgba(5, 2, 12, 0.74);
    backdrop-filter: blur(8px);
    display: none;
    align-items: center;
    justify-content: center;
    padding: 20px;
    z-index: 50;
  }
  .modal-backdrop.open { display: flex; }
  .modal {
    width: min(560px, 100%);
    max-height: 90vh;
    overflow-y: auto;
    padding: 24px 26px;
    border-radius: 24px;
    background: rgba(24, 11, 42, 0.94);
    border: 1.5px solid var(--glass-border);
    box-shadow: 0 24px 70px rgba(0, 0, 0, 0.65);
  }
  .modal h2 { font-size: 17px; color: var(--gold); margin-bottom: 14px; }
  .preset-row { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 14px; }
  .preset-chip {
    padding: 6px 12px;
    border-radius: 999px;
    border: 1px solid rgba(255, 179, 209, 0.3);
    background: rgba(255, 255, 255, 0.06);
    color: #fff;
    font-family: var(--font-body);
    font-size: 12px;
    cursor: pointer;
  }
  .preset-chip.selected { background: var(--accent); border-color: var(--gold); font-weight: 700; }
  .field { margin-bottom: 12px; }
  .field label { display: block; font-size: 12px; color: var(--text-muted); margin-bottom: 4px; }
  .field input, .field textarea {
    width: 100%;
    padding: 10px 12px;
    border-radius: 12px;
    border: 1px solid rgba(255, 179, 209, 0.25);
    background: rgba(10, 5, 20, 0.72);
    color: #ffffff;
    font-family: var(--font-body);
    font-size: 13.5px;
    outline: none;
  }
  .field input:focus, .field textarea:focus { border-color: var(--gold); }
  .field textarea { min-height: 135px; resize: vertical; line-height: 1.7; }
  .photo-row { display: flex; align-items: center; gap: 10px; flex-wrap: wrap; }
  .modal-actions { display: flex; justify-content: flex-end; gap: 10px; margin-top: 16px; }
  .btn-secondary {
    padding: 9px 18px;
    border-radius: 999px;
    border: 1px solid rgba(255, 255, 255, 0.2);
    background: rgba(255, 255, 255, 0.08);
    color: #fff;
    font-family: var(--font-body);
    font-size: 13px;
    cursor: pointer;
  }
  .btn-primary {
    padding: 9px 22px;
    border-radius: 999px;
    border: 1px solid var(--gold);
    background: linear-gradient(135deg, var(--accent), #d93880);
    color: #fff;
    font-family: var(--font-body);
    font-size: 13px;
    font-weight: 700;
    cursor: pointer;
  }

  @media (max-width: 820px) {
    .top-hud .hud-pill:first-child { display: none; }
    .top-hud { justify-content: flex-end; }
    .letter-stage {
      left: 12px; right: 12px; width: auto; max-width: calc(100vw - 24px);
      top: auto; bottom: 76px;
    }
    .glass-card {
      max-height: 48vh;
      overflow-x: hidden;
      padding: 18px 20px 16px;
      background: rgba(20, 8, 36, 0.78);
    }
    .card-emblem { width: 52px; height: 52px; font-size: 22px; margin-bottom: 8px; }
    .card-emblem.has-photo { width: 68px; height: 68px; }
    .card-body { font-size: 13.5px; line-height: 1.82; }
  }
</style>
</head>
<body>
<canvas id="scene"></canvas>

<div class="top-hud">
  <div class="hud-pill">
    <span class="hud-dot"></span>
    <span id="hudHint">អូសម៉ៅបង្វិល 3D • Scroll: Zoom • ចុចលើផ្ទៃមេឃ: កាំជ្រួចបេះដូង</span>
  </div>
  <div class="hud-pill" id="themeBadge">Rose Lumière</div>
</div>

<div class="toast" id="toast"></div>

<div class="intro-overlay" id="introOverlay">
  <div class="intro-badge">✨ A SPECIAL BIRTHDAY SURPRISE ✨</div>
  <div class="intro-recipient" id="introRecipient"></div>
  <div class="intro-sub">មានកាដូ និងពាក្យជូនពរដ៏សែនពិសេសកំពុងរង់ចាំអ្នក</div>
  <button class="cta-btn" id="openSurpriseBtn">🎁 បើកកាដូ និងលិខិតជូនពរ (Enter)</button>
</div>

<div class="letter-stage" id="letterStage">
  <div class="card-shell" id="cardShell">
    <div class="glass-card" id="glassCard">
      <svg class="corner-filigree tl" viewBox="0 0 36 36" fill="none">
        <path d="M2 28 C2 10, 10 2, 28 2" stroke="currentColor" stroke-width="1.5"/>
        <path d="M6 22 C6 12, 12 6, 22 6" stroke="currentColor" stroke-width="1" opacity="0.6"/>
        <circle cx="28" cy="2" r="2" fill="currentColor"/>
      </svg>
      <svg class="corner-filigree tr" viewBox="0 0 36 36" fill="none">
        <path d="M2 28 C2 10, 10 2, 28 2" stroke="currentColor" stroke-width="1.5"/>
        <path d="M6 22 C6 12, 12 6, 22 6" stroke="currentColor" stroke-width="1" opacity="0.6"/>
        <circle cx="28" cy="2" r="2" fill="currentColor"/>
      </svg>
      <svg class="corner-filigree bl" viewBox="0 0 36 36" fill="none">
        <path d="M2 28 C2 10, 10 2, 28 2" stroke="currentColor" stroke-width="1.5"/>
        <path d="M6 22 C6 12, 12 6, 22 6" stroke="currentColor" stroke-width="1" opacity="0.6"/>
        <circle cx="28" cy="2" r="2" fill="currentColor"/>
      </svg>
      <svg class="corner-filigree br" viewBox="0 0 36 36" fill="none">
        <path d="M2 28 C2 10, 10 2, 28 2" stroke="currentColor" stroke-width="1.5"/>
        <path d="M6 22 C6 12, 12 6, 22 6" stroke="currentColor" stroke-width="1" opacity="0.6"/>
        <circle cx="28" cy="2" r="2" fill="currentColor"/>
      </svg>

      <div class="card-emblem" id="cardEmblem">🎂</div>
      <h1 class="card-title" id="cardTitle"></h1>
      <div class="card-recipient" id="cardRecipient"></div>
      <div class="card-dob" id="cardDob"></div>
      <div class="ornament-divider"><span>♥</span></div>
      <div class="card-body" id="cardBody"></div>

      <div class="card-footer">
        <div class="sig-name" id="cardSender"></div>
        <div style="display:flex; gap:8px; flex-wrap:wrap; justify-content:center;">
          <button type="button" class="love-pulse-btn" id="sendLoveBtn">
            <span>💗 ផ្ញើក្តីស្រលាញ់</span>
            <span id="loveCounter">1</span>
          </button>
          <button type="button" class="love-pulse-btn" id="shareLinkBtn">
            <span>🔗 ចម្លង Link ផ្ញើ</span>
          </button>
        </div>
      </div>
    </div>
  </div>
</div>

<div class="music-popover" id="musicPopover">
  <div class="music-pop-head">
    <span>🎶 ជ្រើសរើសបទភ្លេង</span>
    <button type="button" class="preset-chip" id="popMuteBtn">បើក / បិទ</button>
  </div>
  <div class="track-list">
    <button type="button" class="track-btn active" id="trkBirthday">
      <span>🎹 Happy Birthday (Piano &amp; Harp)</span>
      <span>♥</span>
    </button>
    <button type="button" class="track-btn" id="trkWaltz">
      <span>💖 Romantic Starlight Waltz</span>
      <span>✨</span>
    </button>
    <button type="button" class="track-btn" id="trkCustomBtn">
      <span id="trkCustomLabel">🎧 ដាក់ចម្រៀង MP3 ផ្ទាល់ខ្លួន...</span>
      <span>📁</span>
    </button>
    <input type="file" id="inAudioFile" accept="audio/*" style="display:none;">
  </div>
  <div class="vol-row">
    <span>🔊 កម្រិតសំឡេង</span>
    <input type="range" id="volSlider" min="0" max="100" value="85">
    <span id="volPct">85%</span>
  </div>
</div>

<div class="dock">
  <button class="dock-btn active" id="btnMain">🎁 បើកកាដូ</button>
  <button class="dock-btn" id="btnMorph">🎂 នំខេក 3D (V)</button>
  <button class="dock-btn" id="btnCandle">🕯️ ផ្លុំទៀន (B)</button>
  <button class="dock-btn" id="btnMic">🎤 ផ្លុំតាម Mic</button>
  <button class="dock-btn" id="btnFirework">🎆 កាំជ្រួច (Space)</button>
  <button class="dock-btn" id="btnEdit">✏️ កែលិខិត (E)</button>
  <button class="dock-btn" id="btnTheme">🎨 ពណ៌ (T)</button>
  <button class="dock-btn" id="btnTrack">🎶 បទភ្លេង (N)</button>
  <button class="dock-btn" id="btnMusic">🎵 ភ្លេង: ON (M)</button>
  <button class="dock-btn" id="btnExport">📤 រក្សា HTML (S)</button>
</div>

<div class="modal-backdrop" id="editModal">
  <div class="modal">
    <h2>✏️ កែឈ្មោះ រូបភាព និងលិខិតជូនពរថ្ងៃកំណើត</h2>
    <div class="preset-row" id="presetRow"></div>
    <div class="field">
      <label>ឈ្មោះមនុស្សជាទីស្រលាញ់ (Recipient)</label>
      <input type="text" id="inRecipient">
    </div>
    <div class="field">
      <label>ថ្ងៃខួបកំណើត / អាយុ (Birthday / Age)</label>
      <input type="text" id="inDob">
    </div>
    <div class="field">
      <label>ឈ្មោះអ្នកផ្ញើ (Sender)</label>
      <input type="text" id="inSender">
    </div>
    <div class="field">
      <label>រូបភាពមនុស្សពិសេស (Optional Photo)</label>
      <div class="photo-row">
        <input type="file" id="inPhoto" accept="image/*" style="width:auto; flex:1;">
        <button type="button" class="btn-secondary" id="clearPhotoBtn">ដករូបចេញ</button>
      </div>
    </div>
    <div class="field">
      <label>ខ្លឹមសារលិខិតជូនពរ (Birthday Message)</label>
      <textarea id="inBody"></textarea>
    </div>
    <div class="modal-actions">
      <button type="button" class="btn-secondary" id="cancelEditBtn">បោះបង់</button>
      <button type="button" class="btn-primary" id="saveEditBtn">រក្សាទុក &amp; បង្ហាញ ✨</button>
    </div>
  </div>
</div>

<script>
const INITIAL_DATA = /*__CFG_START__*/__INITIAL_CONFIG_JSON__/*__CFG_END__*/;
const IS_STANDALONE_EXPORT = __IS_STANDALONE_EXPORT__;
const IS_LOCAL_APP = __IS_LOCAL_APP__;

const THEMES = [
  {
    name: "Rose Lumière",
    bgTop: "#290b42", bgMid: "#120624", bgBot: "#05020c",
    accent: "#ff4d8d", accentSoft: "#ffb3d1", gold: "#ffd166",
    glassBg: "rgba(24, 9, 40, 0.54)", glassBorder: "rgba(255, 209, 102, 0.44)",
    textMain: "#fff7fa", textMuted: "#e9c6d7",
    hearts: ["#ff2e63", "#ff5c8a", "#ff8fab", "#ffd166", "#f472b6"],
    rose: ["#9d174d", "#e11d48", "#fb7185", "#fda4af", "#ffd166"],
    t1: [340, 74, 48], t2: [332, 82, 62], t3: [344, 88, 78],
    stand: "#ffd166", frost: "#fff5f9"
  },
  {
    name: "Sakura Dream",
    bgTop: "#3d0d27", bgMid: "#190612", bgBot: "#080206",
    accent: "#ff6b9d", accentSoft: "#ffc2d9", gold: "#ffe082",
    glassBg: "rgba(38, 10, 26, 0.56)", glassBorder: "rgba(255, 224, 130, 0.45)",
    textMain: "#fff8fb", textMuted: "#f2c6d8",
    hearts: ["#ff006e", "#ff4d8d", "#ff8fab", "#ffe082", "#fb7185"],
    rose: ["#881337", "#be123c", "#f43f5e", "#fda4af", "#ffe082"],
    t1: [335, 76, 44], t2: [340, 84, 60], t3: [348, 90, 76],
    stand: "#ffe082", frost: "#fff9fb"
  },
  {
    name: "Starlight Gold",
    bgTop: "#0f2752", bgMid: "#07122b", bgBot: "#030712",
    accent: "#f472b6", accentSoft: "#fbcfe8", gold: "#ffd166",
    glassBg: "rgba(11, 22, 48, 0.56)", glassBorder: "rgba(255, 209, 102, 0.45)",
    textMain: "#f8fafc", textMuted: "#cbd5e1",
    hearts: ["#ffd166", "#f472b6", "#fb7185", "#7dd3fc", "#fde68a"],
    rose: ["#be185d", "#ec4899", "#f472b6", "#fbcfe8", "#ffd166"],
    t1: [224, 72, 48], t2: [262, 76, 60], t3: [330, 86, 74],
    stand: "#ffd166", frost: "#f8fafc"
  }
];

const SHAPES = ["heart", "cake", "rose"];

const state = {
  recipient: INITIAL_DATA.recipient,
  dob_label: INITIAL_DATA.dob_label,
  sender: INITIAL_DATA.sender,
  preset: INITIAL_DATA.preset || "romantic",
  title: INITIAL_DATA.presets[INITIAL_DATA.preset || "romantic"].title,
  body: INITIAL_DATA.presets[INITIAL_DATA.preset || "romantic"].body,
  photoDataUrl: INITIAL_DATA.photoDataUrl || "",
  themeIdx: 0,
  stage: "intro",
  shapeMode: "heart",   // "heart" | "cake" | "rose"
  wHeart: 1,
  wCake: 0,
  wRose: 0,
  morphSpin: 0,
  layoutMix: 0,
  showLetter: false,
  candlesLit: true,
  musicEnabled: true,
  trackId: "birthday",
  volume: 0.85,
  loveCount: 1,
  yaw: 0.28,
  pitch: 0.22,
  camDist: 620,
  autoSpin: true
};

function encodeGiftHash() {
  const payload = {
    r: state.recipient, d: state.dob_label, s: state.sender,
    p: state.preset, b: state.body, th: state.themeIdx
  };
  const bytes = new TextEncoder().encode(JSON.stringify(payload));
  let bin = "";
  bytes.forEach((b) => { bin += String.fromCharCode(b); });
  return "#gift=" + btoa(bin).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
}

function tryLoadGiftHash() {
  if (!location.hash.startsWith("#gift=")) return false;
  try {
    let b64 = location.hash.slice(6).replace(/-/g, "+").replace(/_/g, "/");
    while (b64.length % 4) b64 += "=";
    const bin = atob(b64);
    const bytes = new Uint8Array(bin.length);
    for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
    const data = JSON.parse(new TextDecoder().decode(bytes));
    if (data.r) state.recipient = data.r;
    if (data.d) state.dob_label = data.d;
    if (data.s) state.sender = data.s;
    if (data.p && INITIAL_DATA.presets[data.p]) {
      state.preset = data.p;
      state.title = INITIAL_DATA.presets[data.p].title;
    }
    if (data.b) state.body = data.b;
    if (typeof data.th === "number") state.themeIdx = data.th % THEMES.length;
    return true;
  } catch (_) {
    return false;
  }
}

const loadedFromUrl = tryLoadGiftHash();
if (!IS_STANDALONE_EXPORT && !loadedFromUrl) {
  try {
    const saved = JSON.parse(localStorage.getItem("dob3d_custom") || "null");
    if (saved) {
      state.recipient = saved.recipient || state.recipient;
      state.dob_label = saved.dob_label || state.dob_label;
      state.sender = saved.sender || state.sender;
      state.preset = saved.preset || state.preset;
      state.body = saved.body || state.body;
      state.photoDataUrl = saved.photoDataUrl || "";
    }
  } catch (_) {}
}

// ---------------------------------------------------------------------------
// Studio Web Audio Engine + Audio-Reactive Analyser + Mic Candle Blow
// ---------------------------------------------------------------------------
class StudioAudioEngine {
  constructor() {
    this.ctx = null;
    this.masterGain = null;
    this.analyser = null;
    this.freqData = null;
    this.dryBus = null;
    this.wetBus = null;
    this.reverbInput = null;
    this.nextNoteTime = 0;
    this.step = 0;
    this.timer = null;

    this.customAudio = new Audio();
    this.customAudio.loop = true;
    this.customUrl = "";
    this.customName = "";

    this.micStream = null;
    this.micAnalyser = null;
    this.micData = null;
    this.micActive = false;

    this.notes = {
      F2: 87.31, G2: 98.00, A2: 110.00, Bb2: 116.54,
      C3: 130.81, D3: 146.83, E3: 164.81, F3: 174.61, G3: 196.00, A3: 220.00, Bb3: 233.08, B3: 246.94,
      C4: 261.63, D4: 293.66, Eb4: 311.13, E4: 329.63, F4: 349.23, G4: 392.00, A4: 440.00, Bb4: 466.16, B4: 493.88,
      C5: 523.25, D5: 587.33, E5: 659.25, F5: 698.46, G5: 783.99, C6: 1046.50
    };

    this.birthdayTrack = {
      beatSec: 0.64,
      events: [
        { mel: "C4", d: 0.72, vel: 0.75 }, { mel: "C4", d: 0.28, vel: 0.80 },
        { mel: "D4", d: 1.00, vel: 0.92, arp: ["F3", "C4", "A4"], pad: ["F3", "A3", "C4", "E4"] },
        { mel: "C4", d: 1.00, vel: 0.86 },
        { mel: "F4", d: 1.00, vel: 0.95, arp: ["A3", "F4"] },
        { mel: "E4", d: 2.00, vel: 0.90, arp: ["C3", "G3", "Bb3", "D4"], pad: ["C3", "G3", "Bb3", "E4"] },
        { mel: "C4", d: 0.72, vel: 0.75 }, { mel: "C4", d: 0.28, vel: 0.80 },
        { mel: "D4", d: 1.00, vel: 0.92, arp: ["C3", "G3", "Bb3", "E4"], pad: ["C3", "G3", "Bb3", "E4"] },
        { mel: "C4", d: 1.00, vel: 0.86 },
        { mel: "G4", d: 1.00, vel: 0.96, arp: ["Bb3", "E4"] },
        { mel: "F4", d: 2.00, vel: 0.94, arp: ["F3", "C4", "G4", "A4"], pad: ["F3", "A3", "C4", "G4"] },
        { mel: "C4", d: 0.72, vel: 0.78 }, { mel: "C4", d: 0.28, vel: 0.84 },
        { mel: "C5", d: 1.00, vel: 1.00, arp: ["F3", "C4", "Eb4", "A4"], pad: ["F3", "C4", "Eb4", "A4"] },
        { mel: "A4", d: 1.00, vel: 0.92 },
        { mel: "F4", d: 1.00, vel: 0.88, arp: ["Bb2", "F3", "A3", "D4"], pad: ["Bb2", "F3", "A3", "D4"] },
        { mel: "E4", d: 1.00, vel: 0.86 },
        { mel: "D4", d: 1.65, vel: 0.84, arp: ["A3", "D4"] },
        { mel: "Bb4", d: 0.72, vel: 0.82 }, { mel: "Bb4", d: 0.28, vel: 0.86 },
        { mel: "A4", d: 1.00, vel: 0.95, arp: ["C3", "A3", "C4"], pad: ["C3", "F3", "A3", "C4"] },
        { mel: "F4", d: 1.00, vel: 0.88 },
        { mel: "G4", d: 1.00, vel: 0.90, arp: ["C3", "G3", "Bb3", "E4"], pad: ["C3", "G3", "Bb3", "E4"] },
        { mel: "F4", d: 2.60, vel: 0.96, arp: ["F3", "C4", "G4", "A4", "C5", "F5"], pad: ["F3", "C4", "A4"] },
        { mel: null, d: 1.10 }
      ]
    };

    this.waltzTrack = {
      beatSec: 0.58,
      events: [
        { mel: "E5", d: 1.50, vel: 0.95, arp: ["A2", "E3", "B3", "C4"], pad: ["A2", "E3", "B3", "C4"] },
        { mel: "D5", d: 0.50, vel: 0.84 },
        { mel: "C5", d: 1.00, vel: 0.88, arp: ["E3", "C4"] },
        { mel: "B4", d: 1.00, vel: 0.88, arp: ["F2", "C3", "G3", "A3"], pad: ["F2", "C3", "G3", "A3"] },
        { mel: "C5", d: 1.00, vel: 0.90 },
        { mel: "A4", d: 1.00, vel: 0.82, arp: ["C3", "G3"] },
        { mel: "D5", d: 1.50, vel: 0.94, arp: ["D3", "A3", "E4", "F4"], pad: ["D3", "A3", "E4", "F4"] },
        { mel: "C5", d: 0.50, vel: 0.84 },
        { mel: "B4", d: 1.00, vel: 0.86, arp: ["A3", "E4"] },
        { mel: "G4", d: 2.00, vel: 0.84, arp: ["G2", "D3", "F3", "B3"], pad: ["G2", "D3", "F3", "B3"] },
        { mel: "B4", d: 1.00, vel: 0.86 },
        { mel: "E5", d: 1.00, vel: 0.95, arp: ["C3", "G3", "D4", "E4"], pad: ["C3", "G3", "D4", "E4"] },
        { mel: "G5", d: 1.00, vel: 1.00 },
        { mel: "E5", d: 1.00, vel: 0.90, arp: ["G3", "D4"] },
        { mel: "D5", d: 1.00, vel: 0.90, arp: ["F2", "C3", "G3", "A3"], pad: ["F2", "C3", "G3", "A3"] },
        { mel: "C5", d: 1.00, vel: 0.88 },
        { mel: "A4", d: 1.00, vel: 0.82 },
        { mel: "C5", d: 1.00, vel: 0.88, arp: ["D3", "A3", "C4"], pad: ["D3", "A3", "C4"] },
        { mel: "B4", d: 1.00, vel: 0.86, arp: ["G2", "D3", "B3"], pad: ["G2", "D3", "F3", "B3"] },
        { mel: "G4", d: 1.00, vel: 0.82 },
        { mel: "C5", d: 2.80, vel: 0.96, arp: ["C3", "G3", "D4", "E4", "G4", "C5"], pad: ["C3", "G3", "E4"] },
        { mel: null, d: 0.90 }
      ]
    };
  }

  _buildReverbImpulse(ctx, seconds = 2.3) {
    const rate = ctx.sampleRate;
    const len = Math.floor(rate * seconds);
    const buf = ctx.createBuffer(2, len, rate);
    for (let ch = 0; ch < 2; ch++) {
      const data = buf.getChannelData(ch);
      let lp = 0;
      for (let i = 0; i < len; i++) {
        const decay = Math.pow(1 - i / len, 2.7);
        const white = (Math.random() * 2 - 1) * decay;
        lp = lp * 0.72 + white * 0.28;
        data[i] = lp;
      }
    }
    return buf;
  }

  unlock() {
    if (!this.ctx) {
      const AC = window.AudioContext || window.webkitAudioContext;
      if (!AC) return;
      this.ctx = new AC();

      this.masterGain = this.ctx.createGain();
      this.masterGain.gain.value = state.musicEnabled ? state.volume : 0;

      this.analyser = this.ctx.createAnalyser();
      this.analyser.fftSize = 64;
      this.freqData = new Uint8Array(this.analyser.frequencyBinCount);

      const comp = this.ctx.createDynamicsCompressor();
      comp.threshold.value = -16;
      comp.ratio.value = 4;

      const warmFilter = this.ctx.createBiquadFilter();
      warmFilter.type = "lowpass";
      warmFilter.frequency.value = 4500;
      warmFilter.Q.value = 0.6;

      this.dryBus = this.ctx.createGain();
      this.dryBus.gain.value = 0.76;

      const convolver = this.ctx.createConvolver();
      convolver.buffer = this._buildReverbImpulse(this.ctx, 2.3);

      this.wetBus = this.ctx.createGain();
      this.wetBus.gain.value = 0.42;

      this.dryBus.connect(warmFilter);
      convolver.connect(this.wetBus);
      this.wetBus.connect(warmFilter);
      this.reverbInput = convolver;

      warmFilter.connect(comp);
      comp.connect(this.masterGain);
      this.masterGain.connect(this.analyser);
      this.analyser.connect(this.ctx.destination);
    }
    if (this.ctx.state === "suspended") this.ctx.resume().catch(() => {});
    if (state.trackId === "custom" && this.customUrl) this._syncCustomPlayback();
    else if (!this.timer) {
      this.nextNoteTime = this.ctx.currentTime + 0.08;
      this.timer = setInterval(() => this._schedule(), 100);
    }
  }

  getEnergy() {
    if (!this.analyser || !this.freqData || !state.musicEnabled) return 0;
    this.analyser.getByteFrequencyData(this.freqData);
    let sum = 0;
    for (let i = 0; i < 10; i++) sum += this.freqData[i];
    return sum / (10 * 255);
  }

  async toggleMicBlow(onBlow) {
    if (this.micActive) {
      this.stopMic();
      return false;
    }
    this.unlock();
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      this.micStream = stream;
      const src = this.ctx.createMediaStreamSource(stream);
      this.micAnalyser = this.ctx.createAnalyser();
      this.micAnalyser.fftSize = 256;
      this.micData = new Uint8Array(this.micAnalyser.frequencyBinCount);
      src.connect(this.micAnalyser);
      this.micActive = true;
      const check = () => {
        if (!this.micActive || !this.micAnalyser) return;
        this.micAnalyser.getByteFrequencyData(this.micData);
        let lowSum = 0;
        for (let i = 0; i < 14; i++) lowSum += this.micData[i];
        const avg = lowSum / (14 * 255);
        if (avg > 0.42 && state.candlesLit) {
          this.stopMic();
          onBlow();
          return;
        }
        requestAnimationFrame(check);
      };
      requestAnimationFrame(check);
      return true;
    } catch (_) {
      return null;
    }
  }

  stopMic() {
    this.micActive = false;
    if (this.micStream) {
      this.micStream.getTracks().forEach(t => t.stop());
      this.micStream = null;
    }
  }

  setVolume(vol) {
    state.volume = vol;
    this.customAudio.volume = state.musicEnabled ? vol : 0;
    if (this.masterGain && this.ctx) {
      this.masterGain.gain.setTargetAtTime(state.musicEnabled ? vol : 0, this.ctx.currentTime, 0.04);
    }
  }

  setTrack(id) {
    state.trackId = id;
    this.step = 0;
    if (this.ctx) this.nextNoteTime = this.ctx.currentTime + 0.08;
    this._syncCustomPlayback();
  }

  loadCustomFile(file) {
    if (this.customUrl) URL.revokeObjectURL(this.customUrl);
    this.customUrl = URL.createObjectURL(file);
    this.customName = file.name;
    this.customAudio.src = this.customUrl;
    state.trackId = "custom";
    state.musicEnabled = true;
    this._syncCustomPlayback();
  }

  _syncCustomPlayback() {
    this.setVolume(state.volume);
    if (state.trackId === "custom" && this.customUrl && state.musicEnabled) {
      this.customAudio.play().catch(() => {});
    } else {
      this.customAudio.pause();
    }
  }

  _connectBoth(node) {
    node.connect(this.dryBus);
    if (this.reverbInput) node.connect(this.reverbInput);
  }

  _playPianoNote(freq, start, dur, vel = 0.9) {
    if (!this.ctx || !freq) return;
    const totalDur = Math.max(0.45, dur * 1.35 + 0.45);
    const peak = 0.13 * vel;
    [-3.5, 3.5].forEach((cents) => {
      const osc = this.ctx.createOscillator();
      const g = this.ctx.createGain();
      osc.type = "sine";
      osc.frequency.setValueAtTime(freq, start);
      osc.detune.setValueAtTime(cents, start);
      g.gain.setValueAtTime(0.0001, start);
      g.gain.linearRampToValueAtTime(peak * 0.55, start + 0.016);
      g.gain.exponentialRampToValueAtTime(peak * 0.18, start + Math.min(0.35, totalDur * 0.45));
      g.gain.exponentialRampToValueAtTime(0.0001, start + totalDur);
      osc.connect(g);
      this._connectBoth(g);
      osc.start(start);
      osc.stop(start + totalDur + 0.05);
    });
    const harm = this.ctx.createOscillator();
    const hg = this.ctx.createGain();
    harm.type = "triangle";
    harm.frequency.setValueAtTime(freq * 2, start);
    hg.gain.setValueAtTime(0.0001, start);
    hg.gain.linearRampToValueAtTime(peak * 0.24, start + 0.01);
    hg.gain.exponentialRampToValueAtTime(0.0001, start + 0.34);
    harm.connect(hg);
    this._connectBoth(hg);
    harm.start(start);
    harm.stop(start + 0.38);

    const shim = this.ctx.createOscillator();
    const sg = this.ctx.createGain();
    shim.type = "sine";
    shim.frequency.setValueAtTime(freq * 3, start);
    sg.gain.setValueAtTime(0.0001, start);
    sg.gain.linearRampToValueAtTime(peak * 0.07, start + 0.008);
    sg.gain.exponentialRampToValueAtTime(0.0001, start + 0.18);
    shim.connect(sg);
    this._connectBoth(sg);
    shim.start(start);
    shim.stop(start + 0.22);
  }

  _playHarpChord(noteNames, start) {
    if (!this.ctx || !noteNames) return;
    noteNames.forEach((n, idx) => {
      const f = this.notes[n];
      if (!f) return;
      const t = start + idx * 0.068;
      const osc = this.ctx.createOscillator();
      const g = this.ctx.createGain();
      osc.type = "sine";
      osc.frequency.setValueAtTime(f, t);
      g.gain.setValueAtTime(0.0001, t);
      g.gain.linearRampToValueAtTime(0.048, t + 0.014);
      g.gain.exponentialRampToValueAtTime(0.0001, t + 1.35);
      osc.connect(g);
      this._connectBoth(g);
      osc.start(t);
      osc.stop(t + 1.4);
    });
  }

  _playPadChord(noteNames, start, dur) {
    if (!this.ctx || !noteNames) return;
    const total = Math.max(1.2, dur);
    noteNames.forEach((n) => {
      const f = this.notes[n];
      if (!f) return;
      const osc = this.ctx.createOscillator();
      const filt = this.ctx.createBiquadFilter();
      const g = this.ctx.createGain();
      osc.type = "sawtooth";
      osc.frequency.setValueAtTime(f, start);
      filt.type = "lowpass";
      filt.frequency.setValueAtTime(720, start);
      g.gain.setValueAtTime(0.0001, start);
      g.gain.linearRampToValueAtTime(0.014, start + 0.35);
      g.gain.setValueAtTime(0.014, start + total * 0.65);
      g.gain.exponentialRampToValueAtTime(0.0001, start + total + 0.45);
      osc.connect(filt);
      filt.connect(g);
      this._connectBoth(g);
      osc.start(start);
      osc.stop(start + total + 0.5);
    });
  }

  _schedule() {
    if (!this.ctx || !state.musicEnabled || state.trackId === "custom") {
      if (this.ctx) this.nextNoteTime = this.ctx.currentTime + 0.1;
      return;
    }
    const track = state.trackId === "waltz" ? this.waltzTrack : this.birthdayTrack;
    while (this.nextNoteTime < this.ctx.currentTime + 0.45) {
      const ev = track.events[this.step];
      this.step = (this.step + 1) % track.events.length;
      const dur = ev.d * track.beatSec;
      if (ev.mel && this.notes[ev.mel]) this._playPianoNote(this.notes[ev.mel], this.nextNoteTime, dur, ev.vel || 0.9);
      if (ev.arp) this._playHarpChord(ev.arp, this.nextNoteTime);
      if (ev.pad) this._playPadChord(ev.pad, this.nextNoteTime, track.beatSec * 2.8);
      this.nextNoteTime += dur;
    }
  }

  playSparkleChord() {
    this.unlock();
    if (!this.ctx || !state.musicEnabled) return;
    const now = this.ctx.currentTime;
    ["F4", "A4", "C5", "E5", "G5", "C6"].forEach((n, idx) => {
      this._playPianoNote(this.notes[n], now + idx * 0.055, 0.75, 0.68);
    });
  }

  playBlowBreeze() {
    this.unlock();
    if (!this.ctx || !state.musicEnabled) return;
    const len = Math.floor(this.ctx.sampleRate * 0.55);
    const buf = this.ctx.createBuffer(1, len, this.ctx.sampleRate);
    const data = buf.getChannelData(0);
    for (let i = 0; i < len; i++) data[i] = (Math.random() * 2 - 1) * Math.sin((i / len) * Math.PI);
    const src = this.ctx.createBufferSource();
    src.buffer = buf;
    const filt = this.ctx.createBiquadFilter();
    filt.type = "bandpass";
    filt.frequency.setValueAtTime(950, this.ctx.currentTime);
    filt.frequency.exponentialRampToValueAtTime(280, this.ctx.currentTime + 0.5);
    const g = this.ctx.createGain();
    g.gain.value = 0.16;
    src.connect(filt);
    filt.connect(g);
    this._connectBoth(g);
    src.start();
    setTimeout(() => this.playSparkleChord(), 220);
  }
}

const audio = new StudioAudioEngine();

// ---------------------------------------------------------------------------
// Canvas 3D Sculptures (Heart <-> Illuminated Cake <-> Blooming Rose)
// ---------------------------------------------------------------------------
const canvas = document.getElementById("scene");
const ctx = canvas.getContext("2d");
let W = innerWidth, H = innerHeight, DPR = Math.min(window.devicePixelRatio || 1, 2);

function resizeCanvas() {
  W = innerWidth;
  H = innerHeight;
  DPR = Math.min(window.devicePixelRatio || 1, 2);
  canvas.width = W * DPR;
  canvas.height = H * DPR;
  ctx.setTransform(DPR, 0, 0, DPR, 0, 0);
}
resizeCanvas();
window.addEventListener("resize", resizeCanvas);

const spriteCache = new Map();
function getGlowSprite(hex) {
  let spr = spriteCache.get(hex);
  if (spr) return spr;
  spr = document.createElement("canvas");
  spr.width = 40;
  spr.height = 40;
  const sctx = spr.getContext("2d");
  const grad = sctx.createRadialGradient(20, 20, 1, 20, 20, 20);
  grad.addColorStop(0, "#fff8fc");
  grad.addColorStop(0.24, hex);
  grad.addColorStop(0.50, hex + "50");
  grad.addColorStop(1, "rgba(0,0,0,0)");
  sctx.fillStyle = grad;
  sctx.fillRect(0, 0, 40, 40);
  spriteCache.set(hex, spr);
  return spr;
}

function seededRng(seed) {
  let s = seed % 2147483647;
  if (s <= 0) s += 2147483646;
  return () => ((s = (s * 16807) % 2147483647) - 1) / 2147483646;
}
const rng = seededRng(2026);
const TAU = Math.PI * 2;

const UNIT_HEART = [];
for (let i = 0; i < 28; i++) {
  const t = (i / 28) * TAU;
  const hx = 16 * Math.pow(Math.sin(t), 3);
  const hy = -(13 * Math.cos(t) - 5 * Math.cos(2 * t) - 2 * Math.cos(3 * t) - Math.cos(4 * t));
  UNIT_HEART.push([hx / 16, hy / 16]);
}

const morphParticles = [];
const ringParticles = [];
const candles3D = [];
const giftBoxes3D = [];
const bgStars = [];
const fallingPetals = [];
const rockets = [];
const sparks = [];
const smoke3D = [];
const cursorTrail = [];

(function buildSceneGeometry() {
  const TOTAL = 420;

  // 1. 3D Sculpted Heart Points
  const heartPts = [];
  for (let i = 0; i < 110; i++) {
    const t = (i / 110) * TAU;
    const hx = 16 * Math.pow(Math.sin(t), 3);
    const hy = 13 * Math.cos(t) - 5 * Math.cos(2 * t) - 2 * Math.cos(3 * t) - Math.cos(4 * t);
    heartPts.push({ x: hx * 8.6, y: hy * 8.6 + 22, z: (rng() - 0.5) * 10, rim: 1.0 });
  }
  for (let i = 110; i < TOTAL; i++) {
    const t = rng() * TAU;
    const s = (rng() * 2 - 1) * 0.96;
    const shrink = Math.sqrt(Math.max(0.08, 1 - s * s * 0.78));
    const inner = 0.62 + 0.38 * Math.pow(rng(), 0.45);
    const hx = 16 * Math.pow(Math.sin(t), 3) * shrink * inner;
    const hy = (13 * Math.cos(t) - 5 * Math.cos(2 * t) - 2 * Math.cos(3 * t) - Math.cos(4 * t)) * shrink * inner;
    const hz = s * 7.2 * (0.35 + 0.65 * Math.abs(Math.sin(t)));
    heartPts.push({ x: hx * 8.6, y: hy * 8.6 + 22, z: hz * 7.5, rim: (1 - Math.abs(s)) * 0.6 + 0.35 });
  }

  // 2. 3D Illuminated Cake Points (Stand + Frosting Pearls + Candy Sprinkles)
  const cakePts = [];
  for (let i = 0; i < 40; i++) {
    const a = (i / 40) * TAU;
    cakePts.push({ x: 148 * Math.cos(a), y: -134, z: 148 * Math.sin(a), part: "stand", size: 4.2 });
  }
  function addCakeDecor(r, yBot, yTop, rows, perRow, partName) {
    for (let row = 0; row < rows; row++) {
      const u = row / Math.max(1, rows - 1);
      const y = yBot + u * (yTop - yBot);
      const off = (row % 2) * (Math.PI / perRow);
      for (let i = 0; i < perRow; i++) {
        const a = (i / perRow) * TAU + off;
        cakePts.push({ x: r * Math.cos(a), y, z: r * Math.sin(a), part: partName, size: 3.9 });
      }
    }
  }
  addCakeDecor(124, -122, -58, 4, 34, "sprinkle");
  for (let i = 0; i < 40; i++) {
    const a = (i / 40) * TAU;
    cakePts.push({ x: 125 * Math.cos(a), y: -50 + Math.sin(i * 4) * 5, z: 125 * Math.sin(a), part: "frost", size: 4.6 });
  }
  addCakeDecor(88, -44, 14, 4, 24, "sprinkle");
  for (let i = 0; i < 30; i++) {
    const a = (i / 30) * TAU;
    cakePts.push({ x: 89 * Math.cos(a), y: 21 + Math.sin(i * 3) * 4, z: 89 * Math.sin(a), part: "frost", size: 4.3 });
  }
  addCakeDecor(56, 28, 70, 3, 18, "sprinkle");
  for (let i = 0; i < 24; i++) {
    const a = (i / 24) * TAU;
    cakePts.push({ x: 57 * Math.cos(a), y: 74 + Math.sin(i * 3) * 2.5, z: 57 * Math.sin(a), part: "frost", size: 3.8 });
  }
  while (cakePts.length < TOTAL) {
    const a = rng() * TAU;
    const rad = rng() * 48;
    cakePts.push({ x: rad * Math.cos(a), y: 76, z: rad * Math.sin(a), part: "stand", size: 3.4 });
  }

  // 3. 3D Blooming Rose Points (Nylander Petal Spiral + Stem & Leaves)
  const rosePts = [];
  for (let i = 0; i < 360; i++) {
    const u = i / 360;
    const theta = u * 18 * Math.PI;
    const rP = 0.14 + 0.86 * Math.pow(u, 0.52);
    const phi = (Math.PI / 2) * Math.exp(-theta / (8 * Math.PI));
    const petal = 1 - 0.5 * Math.pow(1.25 * Math.pow(1 - ((3.6 * theta) % TAU) / Math.PI, 2) - 0.25, 2);
    const rad = 188 * petal * (rP * Math.sin(phi) + 0.12 * Math.cos(phi));
    const ry = 175 * (rP * Math.cos(phi) - 0.18) + 28;
    rosePts.push({
      x: rad * Math.sin(theta),
      y: ry,
      z: rad * Math.cos(theta),
      roseShade: Math.min(4, Math.floor(u * 5)),
      isLeaf: false
    });
  }
  // Curved stem & 2 glowing leaves (60 pts)
  for (let i = 0; i < 36; i++) {
    const u = i / 35;
    rosePts.push({ x: Math.sin(u * 2.2) * 10, y: 12 - u * 165, z: Math.cos(u * 2.2) * 6, roseShade: 4, isLeaf: true });
  }
  for (let leaf = 0; leaf < 2; leaf++) {
    const dir = leaf === 0 ? 1 : -1;
    const yBase = leaf === 0 ? -55 : -92;
    for (let j = 0; j < 12; j++) {
      const t = (j / 11) * Math.PI;
      const dist = 12 + (j / 11) * 68;
      rosePts.push({
        x: dir * dist,
        y: yBase + Math.sin(t) * 14,
        z: Math.sin(t) * 18 * dir,
        roseShade: 4, isLeaf: true
      });
    }
  }

  heartPts.sort((a, b) => a.y - b.y);
  cakePts.sort((a, b) => a.y - b.y);

  for (let i = 0; i < TOTAL; i++) {
    const h = heartPts[i], c = cakePts[i], r = rosePts[i];
    morphParticles.push({
      hx: h.x, hy: h.y, hz: h.z, hRim: h.rim,
      cx: c.x, cy: c.y, cz: c.z, cPart: c.part, cSize: c.size,
      rx: r.x, ry: r.y, rz: r.z, roseShade: r.roseShade, isLeaf: r.isLeaf,
      colorIdx: Math.floor(rng() * 5),
      phase: rng() * TAU,
      swirlDir: i % 2 === 0 ? 1 : -1
    });
  }

  // 4. 72 Orbiting Stardust Ring / Spiral Garland / Fireflies
  for (let i = 0; i < 72; i++) {
    const u = i / 72;
    const ang = u * TAU;
    const rRing = 182 + (rng() - 0.5) * 18;
    const rx = rRing * Math.cos(ang), rz = rRing * Math.sin(ang);
    const tilt = 0.42;
    const cAng = u * 3.4 * TAU;
    const cy = -126 + u * 206;
    const cr = 146 * (1 - 0.56 * u) + 8;
    const gAng = u * 2 * TAU + 1.2;
    const gRad = 128 + Math.sin(u * 6 * TAU) * 28;
    ringParticles.push({
      hx: rx, hy: 12 + rz * Math.sin(tilt) + (rng() - 0.5) * 6, hz: rz * Math.cos(tilt),
      cx: cr * Math.cos(cAng), cy, cz: cr * Math.sin(cAng),
      rx: gRad * Math.cos(gAng), ry: -70 + u * 220, rz: gRad * Math.sin(gAng),
      u, phase: rng() * TAU
    });
  }

  // 5. 5 Candy-Striped 3D Candles
  const cCols = ["#ff4d8d", "#ffd166", "#38bdf8", "#f472b6", "#a78bfa"];
  for (let i = 0; i < 5; i++) {
    const a = (i / 5) * TAU + 0.2;
    candles3D.push({ x: 30 * Math.cos(a), z: 30 * Math.sin(a), y0: 76, y1: 120, color: cCols[i], phase: i * 1.3 });
  }

  // 6. 4 3D Gift Boxes with Bow Loops
  giftBoxes3D.push(
    { cx: -158, cy: -120, cz: 128, w: 38, h: 30, d: 38, yaw: 0.42, body: "#db2777", top: "#f472b6", side: "#9d174d", ribbon: "#ffd166" },
    { cx: 164, cy: -118, cz: 114, w: 42, h: 34, d: 40, yaw: -0.35, body: "#7c3aed", top: "#a78bfa", side: "#5b21b6", ribbon: "#fbcfe8" },
    { cx: 136, cy: -121, cz: -148, w: 35, h: 27, d: 35, yaw: 0.68, body: "#e11d48", top: "#fb7185", side: "#9f1239", ribbon: "#fde047" },
    { cx: -160, cy: -121, cz: -126, w: 33, h: 27, d: 33, yaw: -0.28, body: "#0284c7", top: "#38bdf8", side: "#075985", ribbon: "#ffd166" }
  );

  // 7. Stars & Tumbling 3D Rose Petals
  for (let i = 0; i < 105; i++) {
    bgStars.push({ nx: rng(), ny: rng() * 0.88, size: 0.8 + rng() * 1.7, speed: 1 + rng() * 3, phase: rng() * TAU });
  }
  for (let i = 0; i < 24; i++) {
    fallingPetals.push({
      x: rng() * 1300, y: rng() * 820,
      vy: 22 + rng() * 26, vx: -12 + rng() * 24,
      rot: rng() * TAU, rotSpeed: (rng() - 0.5) * 2.4,
      flipPhase: rng() * TAU, size: 5.5 + rng() * 5.5,
      tint: rng() < 0.7 ? 0 : 1
    });
  }
})();

// ---------------------------------------------------------------------------
// Fireworks & Interactions
// ---------------------------------------------------------------------------
function launchFirework(tx = W * (0.14 + Math.random() * 0.72), ty = H * (0.11 + Math.random() * 0.34)) {
  const sx = tx + (Math.random() - 0.5) * 90;
  const sy = H - 15;
  const time = 0.45 + Math.random() * 0.25;
  const hues = [335, 350, 42, 200, 295];
  rockets.push({
    x: sx, y: sy, vx: (tx - sx) / time, vy: (ty - sy) / time, life: time,
    hue: hues[Math.floor(Math.random() * hues.length)] + (Math.random() - 0.5) * 14
  });
}

function launchSalvo(n = 5) {
  for (let i = 0; i < n; i++) {
    const tx = W * (0.12 + 0.76 * (i / Math.max(1, n - 1))) + (Math.random() - 0.5) * 40;
    const ty = H * (0.10 + Math.random() * 0.26);
    setTimeout(() => launchFirework(tx, ty), i * 85);
  }
}

function explodeFirework(x, y, hue) {
  const style = Math.random() < 0.65 ? "heart" : "ring";
  if (style === "heart") {
    const spScale = 125 + Math.random() * 50;
    for (const [hx, hy] of UNIT_HEART) {
      sparks.push({
        x, y, vx: hx * spScale, vy: hy * spScale - 18,
        life: 1.0 + Math.random() * 0.35, maxLife: 1.35,
        hue: (hue + (Math.random() - 0.5) * 18 + 360) % 360,
        size: 3.4 + Math.random() * 1.8
      });
    }
  } else {
    for (let i = 0; i < 34; i++) {
      const a = (i / 34) * TAU;
      const sp = 110 + Math.random() * 95;
      sparks.push({
        x, y, vx: Math.cos(a) * sp, vy: Math.sin(a) * sp,
        life: 0.9 + Math.random() * 0.35, maxLife: 1.25,
        hue: (hue + (Math.random() - 0.5) * 24 + 360) % 360,
        size: 3.0 + Math.random() * 1.8
      });
    }
  }
}

// ---------------------------------------------------------------------------
// UI Wiring, 3D Tilt Card & Interactions
// ---------------------------------------------------------------------------
const elIntro = document.getElementById("introOverlay");
const elIntroRecip = document.getElementById("introRecipient");
const elStage = document.getElementById("letterStage");
const elCardShell = document.getElementById("cardShell");
const elEmblem = document.getElementById("cardEmblem");
const elTitle = document.getElementById("cardTitle");
const elRecip = document.getElementById("cardRecipient");
const elDob = document.getElementById("cardDob");
const elBody = document.getElementById("cardBody");
const elSender = document.getElementById("cardSender");
const elToast = document.getElementById("toast");
const elThemeBadge = document.getElementById("themeBadge");
const elMusicPop = document.getElementById("musicPopover");

let toastTimer = null;
function showToast(msg, ms = 3000) {
  elToast.textContent = msg;
  elToast.classList.add("show");
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => elToast.classList.remove("show"), ms);
}

function applyTheme(idx) {
  state.themeIdx = idx % THEMES.length;
  const t = THEMES[state.themeIdx];
  const r = document.documentElement.style;
  r.setProperty("--bg-top", t.bgTop);
  r.setProperty("--bg-mid", t.bgMid);
  r.setProperty("--bg-bot", t.bgBot);
  r.setProperty("--accent", t.accent);
  r.setProperty("--accent-soft", t.accentSoft);
  r.setProperty("--gold", t.gold);
  r.setProperty("--glass-bg", t.glassBg);
  r.setProperty("--glass-border", t.glassBorder);
  r.setProperty("--text-main", t.textMain);
  r.setProperty("--text-muted", t.textMuted);
  elThemeBadge.textContent = t.name;
}

function renderLetterContent(animateLines = true) {
  elIntroRecip.textContent = `ជូនចំពោះ៖ ${state.recipient}`;
  elTitle.textContent = state.title;
  elRecip.textContent = `ជូនចំពោះ៖ ${state.recipient}`;
  elDob.textContent = state.dob_label;
  elSender.textContent = `— ${state.sender} —`;

  if (state.photoDataUrl) {
    elEmblem.classList.add("has-photo");
    elEmblem.innerHTML = `<img src="${state.photoDataUrl}" alt="Photo">`;
  } else {
    elEmblem.classList.remove("has-photo");
    elEmblem.textContent = state.shapeMode === "cake" ? "🎂" : (state.shapeMode === "rose" ? "🌹" : "💖");
  }

  elBody.innerHTML = "";
  state.body.split("\n").forEach((line, idx) => {
    const div = document.createElement("div");
    if (line.trim() === "") div.style.height = "10px";
    else {
      div.textContent = line;
      if (animateLines) {
        div.className = "reveal-line";
        div.style.animationDelay = `${0.06 + idx * 0.065}s`;
      }
    }
    elBody.appendChild(div);
  });
}

function updateDockLabels() {
  document.getElementById("btnMain").textContent =
    state.stage === "intro" ? "🎁 បើកកាដូ" : (state.showLetter ? "💌 លាក់លិខិត (L)" : "💌 បង្ហាញលិខិត (L)");
  const nextShape = SHAPES[(SHAPES.indexOf(state.shapeMode) + 1) % SHAPES.length];
  const shapeText = { heart: "❤️ បេះដូង 3D", cake: "🎂 នំខេក 3D", rose: "🌹 ផ្កាកុលាប 3D" };
  document.getElementById("btnMorph").textContent = `${shapeText[nextShape]} (V)`;
  document.getElementById("btnCandle").textContent = state.candlesLit ? "🕯️ ផ្លុំទៀន (B)" : "🔥 ដុតទៀន (B)";
  document.getElementById("btnMic").classList.toggle("active", audio.micActive);
  document.getElementById("btnMusic").textContent = `🎵 ភ្លេង: ${state.musicEnabled ? "ON" : "OFF"} (M)`;
}

function openCelebration() {
  audio.playSparkleChord();
  state.stage = "celebrate";
  state.shapeMode = "cake";
  state.showLetter = true;
  elIntro.classList.add("hidden");
  elStage.classList.add("visible");
  renderLetterContent(true);
  updateDockLabels();
  launchSalvo(6);
}

function toggleLetter() {
  audio.unlock();
  if (state.stage === "intro") { openCelebration(); return; }
  state.showLetter = !state.showLetter;
  elStage.classList.toggle("visible", state.showLetter);
  updateDockLabels();
}

function cycleShapeMode() {
  audio.unlock();
  const next = SHAPES[(SHAPES.indexOf(state.shapeMode) + 1) % SHAPES.length];
  state.shapeMode = next;
  state.morphSpin = 1.0;
  if (!state.photoDataUrl) {
    elEmblem.textContent = next === "cake" ? "🎂" : (next === "rose" ? "🌹" : "💖");
  }
  updateDockLabels();
  const names = { heart: "បេះដូង 3D ❤️", cake: "នំខួបកំណើត 3D 🎂", rose: "ផ្កាកុលាប 3D 🌹" };
  showToast(names[next], 1900);
}

function blowCandlesAction() {
  audio.unlock();
  if (state.stage === "intro") openCelebration();
  if (state.shapeMode !== "cake") {
    state.shapeMode = "cake";
    state.candlesLit = true;
    updateDockLabels();
    showToast("បើកនំខេក 3D ដើម្បីផ្លុំទៀន ✨", 2000);
    return;
  }
  if (state.candlesLit) {
    state.candlesLit = false;
    for (const c of candles3D) {
      for (let i = 0; i < 6; i++) {
        smoke3D.push({
          x: c.x + (Math.random() - 0.5) * 6, y: c.y1 + 8, z: c.z + (Math.random() - 0.5) * 6,
          vx: (Math.random() - 0.5) * 20, vy: 30 + Math.random() * 28, vz: (Math.random() - 0.5) * 20,
          life: 0.9 + Math.random() * 0.5, maxLife: 1.4, r: 4 + Math.random() * 4
        });
      }
    }
    audio.playBlowBreeze();
    launchSalvo(7);
    showToast("សូមឱ្យបំណងប្រាថ្នាទាំងអស់របស់អ្នកក្លាយជាការពិត! 🎉", 4200);
  } else {
    state.candlesLit = true;
  }
  updateDockLabels();
}

// 3D Card Hover Perspective Tilt
elStage.addEventListener("mousemove", (e) => {
  const rect = elCardShell.getBoundingClientRect();
  const nx = ((e.clientX - rect.left) / rect.width - 0.5) * 2;
  const ny = ((e.clientY - rect.top) / rect.height - 0.5) * 2;
  elCardShell.style.transform = `rotateY(${nx * 5.5}deg) rotateX(${-ny * 5.5}deg)`;
});
elStage.addEventListener("mouseleave", () => {
  elCardShell.style.transform = "rotateY(0deg) rotateX(0deg)";
});

// Send Love Hearts Button inside Card
document.getElementById("sendLoveBtn").onclick = () => {
  audio.playSparkleChord();
  state.loveCount += 1;
  document.getElementById("loveCounter").textContent = state.loveCount;
  const rect = document.getElementById("sendLoveBtn").getBoundingClientRect();
  explodeFirework(rect.left + rect.width * 0.5, rect.top, 340);
  launchFirework(W * 0.28, H * 0.24);
};

// Music Popover & Mic Blow
function syncMusicPopoverUI() {
  document.getElementById("trkBirthday").classList.toggle("active", state.trackId === "birthday");
  document.getElementById("trkWaltz").classList.toggle("active", state.trackId === "waltz");
  document.getElementById("trkCustomBtn").classList.toggle("active", state.trackId === "custom");
  if (audio.customName) document.getElementById("trkCustomLabel").textContent = "🎧 " + audio.customName;
}
function toggleMusicMute() {
  state.musicEnabled = !state.musicEnabled;
  if (state.musicEnabled) audio.unlock();
  audio.setVolume(state.volume);
  audio._syncCustomPlayback();
  updateDockLabels();
}

document.getElementById("btnMic").onclick = async () => {
  const res = await audio.toggleMicBlow(() => blowCandlesAction());
  updateDockLabels();
  if (res === true) showToast("🎤 សូមផ្លុំចូលម៉ៃក្រូដើម្បីផ្លុំទៀន 3D!", 3800);
  else if (res === null) showToast("មិនអាចបើកម៉ៃក្រូបានទេ (ប្រើប៊ូតុង 🕯️ ជំនួស)", 2800);
};

// Personalize Modal
const elModal = document.getElementById("editModal");
const elPresetRow = document.getElementById("presetRow");
let modalPreset = state.preset;
let modalPhoto = state.photoDataUrl;

function openEditModal() {
  audio.unlock();
  modalPreset = state.preset;
  modalPhoto = state.photoDataUrl;
  document.getElementById("inRecipient").value = state.recipient;
  document.getElementById("inDob").value = state.dob_label;
  document.getElementById("inSender").value = state.sender;
  document.getElementById("inBody").value = state.body;
  document.getElementById("inPhoto").value = "";
  elPresetRow.innerHTML = "";
  Object.entries(INITIAL_DATA.presets).forEach(([key, p]) => {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "preset-chip" + (key === modalPreset ? " selected" : "");
    btn.textContent = p.label;
    btn.onclick = () => {
      modalPreset = key;
      document.getElementById("inBody").value = p.body;
      elPresetRow.querySelectorAll(".preset-chip").forEach(el => el.classList.remove("selected"));
      btn.classList.add("selected");
    };
    elPresetRow.appendChild(btn);
  });
  elModal.classList.add("open");
}

document.getElementById("inPhoto").addEventListener("change", (e) => {
  const file = e.target.files[0];
  if (!file) return;
  const reader = new FileReader();
  reader.onload = () => { modalPhoto = reader.result; };
  reader.readAsDataURL(file);
});
document.getElementById("clearPhotoBtn").onclick = () => { modalPhoto = ""; document.getElementById("inPhoto").value = ""; showToast("បានដករូបភាពចេញ", 1600); };
document.getElementById("cancelEditBtn").onclick = () => elModal.classList.remove("open");
document.getElementById("saveEditBtn").onclick = () => {
  state.preset = modalPreset;
  state.title = INITIAL_DATA.presets[modalPreset].title;
  state.recipient = document.getElementById("inRecipient").value.trim() || INITIAL_DATA.recipient;
  state.dob_label = document.getElementById("inDob").value.trim() || INITIAL_DATA.dob_label;
  state.sender = document.getElementById("inSender").value.trim() || INITIAL_DATA.sender;
  state.body = document.getElementById("inBody").value.trim() || INITIAL_DATA.presets[modalPreset].body;
  state.photoDataUrl = modalPhoto;
  try {
    localStorage.setItem("dob3d_custom", JSON.stringify({
      recipient: state.recipient, dob_label: state.dob_label, sender: state.sender,
      preset: state.preset, body: state.body, photoDataUrl: state.photoDataUrl
    }));
  } catch (_) {}
  elModal.classList.remove("open");
  if (state.stage === "intro") openCelebration();
  else {
    state.showLetter = true;
    elStage.classList.add("visible");
    renderLetterContent(true);
    updateDockLabels();
    launchSalvo(5);
  }
};

function copyShareLink() {
  const shareUrl = location.origin + location.pathname + encodeGiftHash();
  try { history.replaceState(null, "", encodeGiftHash()); } catch (_) {}
  if (navigator.clipboard && navigator.clipboard.writeText) {
    navigator.clipboard.writeText(shareUrl)
      .then(() => showToast("🔗 បានចម្លង Link! អាចផ្ញើតាម Telegram / Messenger បាន", 3600))
      .catch(() => prompt("ចម្លង Link ខាងក្រោម៖", shareUrl));
  } else {
    prompt("ចម្លង Link ខាងក្រោម៖", shareUrl);
  }
}

document.getElementById("shareLinkBtn").onclick = copyShareLink;

function exportStandaloneHtml() {
  const cfg = {
    recipient: state.recipient, dob_label: state.dob_label, sender: state.sender,
    preset: state.preset, photoDataUrl: state.photoDataUrl,
    presets: {
      ...INITIAL_DATA.presets,
      [state.preset]: { label: INITIAL_DATA.presets[state.preset].label, title: state.title, body: state.body }
    }
  };
  if (IS_LOCAL_APP) {
    fetch("/api/export", {
      method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(cfg)
    })
    .then(r => r.blob())
    .then(blob => {
      const a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = "happy_birthday_3d.html";
      a.click();
      URL.revokeObjectURL(a.href);
      showToast("បានរក្សាទុក happy_birthday_3d.html រួចរាល់! 🎉", 3600);
    })
    .catch(() => showToast("មិនអាចទាញយក HTML បានទេ", 2500));
  } else {
    fetch(location.pathname || "/")
    .then(r => r.text())
    .then(raw => {
      const out = raw
        .replace(/\/\*__CFG_START__\*\/[\s\S]*?\/\*__CFG_END__\*\//, JSON.stringify(cfg))
        .replace("const IS_STANDALONE_EXPORT = false;", "const IS_STANDALONE_EXPORT = true;")
        .replace("const IS_LOCAL_APP = true;", "const IS_LOCAL_APP = false;");
      const a = document.createElement("a");
      a.href = URL.createObjectURL(new Blob([out], { type: "text/html;charset=utf-8" }));
      a.download = "happy_birthday_3d.html";
      a.click();
      URL.revokeObjectURL(a.href);
      showToast("បានរក្សាទុក happy_birthday_3d.html រួចរាល់! 🎉", 3600);
    })
    .catch(() => showToast("មិនអាចទាញយក HTML បានទេ", 2500));
  }
}

document.getElementById("openSurpriseBtn").onclick = openCelebration;
document.getElementById("btnMain").onclick = toggleLetter;
document.getElementById("btnMorph").onclick = cycleShapeMode;
document.getElementById("btnCandle").onclick = blowCandlesAction;
document.getElementById("btnFirework").onclick = () => { audio.playSparkleChord(); launchSalvo(5); };
document.getElementById("btnEdit").onclick = openEditModal;
document.getElementById("btnTheme").onclick = () => { audio.unlock(); applyTheme(state.themeIdx + 1); };
document.getElementById("btnTrack").onclick = (e) => { e.stopPropagation(); audio.unlock(); syncMusicPopoverUI(); elMusicPop.classList.toggle("open"); };
document.getElementById("btnMusic").onclick = toggleMusicMute;
document.getElementById("popMuteBtn").onclick = toggleMusicMute;
document.getElementById("trkBirthday").onclick = () => { audio.unlock(); state.musicEnabled = true; audio.setTrack("birthday"); syncMusicPopoverUI(); updateDockLabels(); showToast("🎹 Happy Birthday (Piano & Harp)", 2000); };
document.getElementById("trkWaltz").onclick = () => { audio.unlock(); state.musicEnabled = true; audio.setTrack("waltz"); syncMusicPopoverUI(); updateDockLabels(); showToast("💖 Romantic Starlight Waltz", 2000); };
document.getElementById("trkCustomBtn").onclick = () => document.getElementById("inAudioFile").click();
document.getElementById("inAudioFile").addEventListener("change", (e) => {
  const f = e.target.files[0];
  if (!f) return;
  audio.unlock();
  audio.loadCustomFile(f);
  syncMusicPopoverUI();
  updateDockLabels();
  showToast(`🎧 កំពុងចាក់បទ៖ ${f.name}`, 2800);
});
document.getElementById("volSlider").addEventListener("input", (e) => {
  document.getElementById("volPct").textContent = `${e.target.value}%`;
  audio.setVolume(Number(e.target.value) / 100);
});
document.addEventListener("click", (e) => {
  if (elMusicPop.classList.contains("open") && !elMusicPop.contains(e.target) && e.target.id !== "btnTrack") {
    elMusicPop.classList.remove("open");
  }
});
document.getElementById("btnExport").onclick = exportStandaloneHtml;

let dragStart = null, dragMoved = false;
canvas.addEventListener("mousedown", (e) => { audio.unlock(); dragStart = [e.clientX, e.clientY]; dragMoved = false; });
window.addEventListener("mousemove", (e) => {
  if (dragStart) {
    const dx = e.clientX - dragStart[0], dy = e.clientY - dragStart[1];
    if (Math.abs(dx) > 3 || Math.abs(dy) > 3) dragMoved = true;
    state.yaw += dx * 0.008;
    state.pitch = Math.max(-0.4, Math.min(0.8, state.pitch + dy * 0.006));
    dragStart = [e.clientX, e.clientY];
  } else if (cursorTrail.length < 45) {
    cursorTrail.push({
      x: e.clientX + (Math.random() - 0.5) * 8, y: e.clientY + (Math.random() - 0.5) * 8,
      vx: (Math.random() - 0.5) * 24, vy: -10 - Math.random() * 22,
      life: 0.45, maxLife: 0.45, hue: Math.random() < 0.7 ? 335 : 42, r: 3 + Math.random() * 3
    });
  }
});
window.addEventListener("mouseup", (e) => {
  if (dragStart && !dragMoved && e.target === canvas) launchFirework(e.clientX, e.clientY);
  dragStart = null;
});
canvas.addEventListener("wheel", (e) => {
  e.preventDefault();
  state.camDist = Math.max(380, Math.min(920, state.camDist + (e.deltaY > 0 ? 35 : -35)));
}, { passive: false });

// Touch drag & tap support for phones/tablets
let touchStart = null, touchMoved = false;
canvas.addEventListener("touchstart", (e) => {
  audio.unlock();
  if (e.touches.length === 1) {
    touchStart = [e.touches[0].clientX, e.touches[0].clientY];
    touchMoved = false;
  }
}, { passive: true });
canvas.addEventListener("touchmove", (e) => {
  if (touchStart && e.touches.length === 1) {
    const dx = e.touches[0].clientX - touchStart[0];
    const dy = e.touches[0].clientY - touchStart[1];
    if (Math.abs(dx) > 4 || Math.abs(dy) > 4) touchMoved = true;
    state.yaw += dx * 0.009;
    state.pitch = Math.max(-0.4, Math.min(0.8, state.pitch + dy * 0.007));
    touchStart = [e.touches[0].clientX, e.touches[0].clientY];
  }
}, { passive: true });
canvas.addEventListener("touchend", (e) => {
  if (touchStart && !touchMoved && e.changedTouches.length === 1) {
    launchFirework(e.changedTouches[0].clientX, e.changedTouches[0].clientY);
  }
  touchStart = null;
}, { passive: true });

window.addEventListener("keydown", (e) => {
  if (elModal.classList.contains("open")) { if (e.key === "Escape") elModal.classList.remove("open"); return; }
  const k = e.key.toLowerCase();
  if (e.key === "Enter" && state.stage === "intro") openCelebration();
  else if (e.code === "Space") { e.preventDefault(); audio.playSparkleChord(); launchSalvo(5); }
  else if (k === "v") cycleShapeMode();
  else if (k === "l") toggleLetter();
  else if (k === "b") blowCandlesAction();
  else if (k === "e") openEditModal();
  else if (k === "t") applyTheme(state.themeIdx + 1);
  else if (k === "n") { audio.unlock(); syncMusicPopoverUI(); elMusicPop.classList.toggle("open"); }
  else if (k === "m") toggleMusicMute();
  else if (k === "s") exportStandaloneHtml();
});

// ---------------------------------------------------------------------------
// Main Render Loop (3D Sculptures, Directional Shading, Rose Petals & Glow)
// ---------------------------------------------------------------------------
let lastT = performance.now(), startT = lastT;
let nextAutoFw = 1.8;

function smoothstep(t) {
  const c = Math.max(0, Math.min(1, t));
  return c * c * (3 - 2 * c);
}

function drawPolygon(pts, fill, stroke, lineW = 1.3) {
  ctx.beginPath();
  ctx.moveTo(pts[0], pts[1]);
  for (let i = 2; i < pts.length; i += 2) ctx.lineTo(pts[i], pts[i + 1]);
  ctx.closePath();
  ctx.fillStyle = fill;
  ctx.fill();
  if (stroke) {
    ctx.strokeStyle = stroke;
    ctx.lineWidth = lineW;
    ctx.stroke();
  }
}

function animate(now) {
  requestAnimationFrame(animate);
  const dt = Math.min(0.05, (now - lastT) / 1000);
  lastT = now;
  const elapsed = (now - startT) / 1000;
  const theme = THEMES[state.themeIdx];
  const musicPulse = audio.getEnergy();

  if (state.autoSpin && !dragStart) state.yaw += dt * 0.44;
  state.morphSpin = Math.max(0, state.morphSpin - dt * 1.1);

  const tH = state.shapeMode === "heart" ? 1 : 0;
  const tC = state.shapeMode === "cake" ? 1 : 0;
  const tR = state.shapeMode === "rose" ? 1 : 0;
  const spd = Math.min(1, dt * 3.5);
  state.wHeart += (tH - state.wHeart) * spd;
  state.wCake += (tC - state.wCake) * spd;
  state.wRose += (tR - state.wRose) * spd;
  const wSum = state.wHeart + state.wCake + state.wRose || 1;
  const wh = state.wHeart / wSum, wc = state.wCake / wSum, wr = state.wRose / wSum;

  const targetMix = state.stage === "celebrate" && state.showLetter ? 1 : 0;
  state.layoutMix += (targetMix - state.layoutMix) * Math.min(1, dt * 4.2);

  nextAutoFw -= dt;
  if (nextAutoFw <= 0) {
    launchFirework();
    nextAutoFw = 1.6 + Math.random() * 1.8;
  }

  ctx.clearRect(0, 0, W, H);

  // Audio-reactive ambient cosmic nebula
  const mix = smoothstep(state.layoutMix);
  const isMobile = W < 820;
  const cxScreen = isMobile ? W * 0.5 : W * (0.5 - 0.22 * mix);
  const cyScreen = isMobile ? H * (0.44 - 0.20 * mix) : H * 0.48;
  const scaleFit = Math.max(W < 600 ? 0.52 : 0.68, Math.min(1.15, Math.min(W / 1080, H / 740)));
  const nebR = Math.min(W, H) * (0.45 + 0.08 * musicPulse);
  const neb = ctx.createRadialGradient(cxScreen, cyScreen, 20, cxScreen, cyScreen, nebR);
  neb.addColorStop(0, theme.accent + "30");
  neb.addColorStop(0.55, theme.gold + "12");
  neb.addColorStop(1, "rgba(0,0,0,0)");
  ctx.fillStyle = neb;
  ctx.fillRect(0, 0, W, H);

  // Floor spotlight glow beneath 3D centerpiece
  const floorY = cyScreen + 135 * scaleFit;
  const floorR = 165 * scaleFit;
  const floorGrad = ctx.createRadialGradient(cxScreen, floorY, 6, cxScreen, floorY, floorR);
  floorGrad.addColorStop(0, theme.gold + "30");
  floorGrad.addColorStop(0.55, theme.accent + "14");
  floorGrad.addColorStop(1, "rgba(0,0,0,0)");
  ctx.save();
  ctx.translate(cxScreen, floorY);
  ctx.scale(1.5, 0.45);
  ctx.translate(-cxScreen, -floorY);
  ctx.fillStyle = floorGrad;
  ctx.beginPath();
  ctx.arc(cxScreen, floorY, floorR, 0, TAU);
  ctx.fill();
  ctx.restore();

  // Twinkling stars
  for (const s of bgStars) {
    const tw = 0.35 + 0.65 * Math.sin(elapsed * s.speed + s.phase);
    ctx.fillStyle = `rgba(255, 244, 250, ${tw.toFixed(2)})`;
    ctx.beginPath();
    ctx.arc(s.nx * W, s.ny * H, s.size * (0.7 + 0.35 * tw + 0.3 * musicPulse), 0, TAU);
    ctx.fill();
  }

  // Tumbling 3D Rose Petals
  for (const pt of fallingPetals) {
    pt.y += pt.vy * dt;
    pt.x += (pt.vx + Math.sin(elapsed * 1.4 + pt.flipPhase) * 14) * dt;
    pt.rot += pt.rotSpeed * dt;
    if (pt.y > H + 30) { pt.y = -25; pt.x = Math.random() * W; }
    if (pt.x < -30) pt.x = W + 30;
    else if (pt.x > W + 30) pt.x = -30;
    const flip = Math.cos(elapsed * 2.2 + pt.flipPhase);
    ctx.save();
    ctx.translate(pt.x, pt.y);
    ctx.rotate(pt.rot);
    ctx.scale(1, Math.max(0.28, Math.abs(flip)));
    ctx.fillStyle = pt.tint === 0 ? theme.accent + "72" : theme.accentSoft + "66";
    ctx.beginPath();
    ctx.moveTo(0, -pt.size);
    ctx.bezierCurveTo(pt.size * 0.9, -pt.size * 0.4, pt.size * 0.8, pt.size * 0.8, 0, pt.size);
    ctx.bezierCurveTo(-pt.size * 0.8, pt.size * 0.8, -pt.size * 0.9, -pt.size * 0.4, 0, -pt.size);
    ctx.fill();
    ctx.restore();
  }

  // Fireworks & Cursor Sparkles
  ctx.save();
  ctx.globalCompositeOperation = "lighter";
  for (let i = rockets.length - 1; i >= 0; i--) {
    const r = rockets[i];
    r.x += r.vx * dt; r.y += r.vy * dt; r.life -= dt;
    ctx.fillStyle = `hsl(${r.hue}, 95%, 75%)`;
    ctx.beginPath(); ctx.arc(r.x, r.y, 3, 0, TAU); ctx.fill();
    if (r.life <= 0) { explodeFirework(r.x, r.y, r.hue); rockets.splice(i, 1); }
  }
  const drag = Math.pow(0.97, dt * 60);
  for (let i = sparks.length - 1; i >= 0; i--) {
    const sp = sparks[i];
    sp.vx *= drag; sp.vy = sp.vy * drag + 140 * dt;
    sp.x += sp.vx * dt; sp.y += sp.vy * dt; sp.life -= dt;
    if (sp.life <= 0) { sparks.splice(i, 1); continue; }
    const a = Math.max(0, sp.life / sp.maxLife);
    ctx.fillStyle = `hsla(${sp.hue}, 95%, 70%, ${a.toFixed(2)})`;
    ctx.beginPath(); ctx.arc(sp.x, sp.y, sp.size * (0.4 + 0.6 * a), 0, TAU); ctx.fill();
  }
  for (let i = cursorTrail.length - 1; i >= 0; i--) {
    const ct = cursorTrail[i];
    ct.x += ct.vx * dt; ct.y += ct.vy * dt; ct.life -= dt;
    if (ct.life <= 0) { cursorTrail.splice(i, 1); continue; }
    const a = ct.life / ct.maxLife;
    ctx.fillStyle = `hsla(${ct.hue}, 95%, 75%, ${(a * 0.85).toFixed(2)})`;
    ctx.beginPath(); ctx.arc(ct.x, ct.y, ct.r * a, 0, TAU); ctx.fill();
  }
  ctx.restore();

  // 3D Camera Projection
  const fov = 560 * scaleFit * (1 - 0.06 * mix);
  const cosY = Math.cos(state.yaw), sinY = Math.sin(state.yaw);
  const cosP = Math.cos(state.pitch), sinP = Math.sin(state.pitch);

  function project(x, y, z) {
    const rx = x * cosY - z * sinY;
    const rz = x * sinY + z * cosY;
    const ry = y * cosP - rz * sinP;
    const rz2 = y * sinP + rz * cosP;
    const depth = rz2 + state.camDist;
    if (depth < 45) return null;
    const sc = fov / depth;
    return [cxScreen + rx * sc, cyScreen - ry * sc, depth, sc];
  }

  // Heartbeat wave + Audio reactivity
  const bp = (elapsed * 1.15) % 1;
  const beat = Math.exp(-Math.pow((bp - 0.12) / 0.055, 2)) + 0.65 * Math.exp(-Math.pow((bp - 0.28) / 0.06, 2));
  const heartScale = 1 + 0.13 * beat + 0.08 * musicPulse;
  const swirl = Math.sin(state.morphSpin * Math.PI) * 2.4;

  const queue = [];
  const sprinkleCols = [theme.gold, theme.accentSoft, "#38bdf8", "#fde047"];

  for (let i = 0; i < morphParticles.length; i++) {
    const p = morphParticles[i];
    const hx = p.hx * heartScale, hy = p.hy * heartScale, hz = p.hz * heartScale;
    let px = hx * wh + p.cx * wc + p.rx * wr;
    let py = hy * wh + p.cy * wc + p.ry * wr;
    let pz = hz * wh + p.cz * wc + p.rz * wr;

    if (swirl > 0.02) {
      const a = swirl * p.swirlDir;
      const ca = Math.cos(a), sa = Math.sin(a);
      const nx = px * ca - pz * sa;
      pz = px * sa + pz * ca;
      px = nx;
    }

    const pr = project(px, py, pz);
    if (!pr) continue;
    const [sx, sy, depth, sc] = pr;

    let col, rad;
    if (wc >= wh && wc >= wr) {
      if (p.cPart === "stand") col = theme.stand;
      else if (p.cPart === "frost") col = theme.frost;
      else col = sprinkleCols[i % sprinkleCols.length];
      rad = p.cSize * sc;
    } else if (wr >= wh && wr >= wc) {
      col = p.isLeaf ? "#34d399" : theme.rose[p.roseShade];
      rad = (p.isLeaf ? 3.6 : 4.2) * sc;
    } else {
      col = theme.hearts[p.colorIdx];
      rad = (3.4 + 1.5 * p.hRim) * sc * (1 + 0.12 * beat);
    }
    queue.push({ depth, type: 0, sx, sy, rad, col });
  }

  for (const rp of ringParticles) {
    const px = rp.hx * wh + rp.cx * wc + rp.rx * wr;
    const py = rp.hy * wh + rp.cy * wc + rp.ry * wr;
    const pz = rp.hz * wh + rp.cz * wc + rp.rz * wr;
    const pr = project(px, py, pz);
    if (!pr) continue;
    const [sx, sy, depth, sc] = pr;
    const pulse = 0.6 + 0.4 * Math.sin(elapsed * 4.5 - rp.u * 10 + rp.phase);
    const col = Math.floor(rp.u * 72) % 2 === 0 ? theme.gold : theme.accentSoft;
    queue.push({ depth: depth - 1, type: 0, sx, sy, rad: (3.0 + 1.6 * pulse + 1.5 * musicPulse) * sc, col });
  }

  // Shaded 3D Cake Tiers + Icing Drips + Gift Boxes + Candles + Rotating Crown
  if (wc > 0.6) {
    const pop = Math.min(1, (wc - 0.6) / 0.4);
    const tiers = [
      { r: 122 * pop, y0: -124, y1: -52, hsl: theme.t1 },
      { r: 86 * pop,  y0: -46,  y1: 20,  hsl: theme.t2 },
      { r: 54 * pop,  y0: 26,   y1: 75,  hsl: theme.t3 }
    ];
    for (const t of tiers) {
      const steps = 28;
      const topPts = [], ringTop = [], ringBot = [], topDs = [];
      let ok = true;
      for (let i = 0; i < steps; i++) {
        const a = (i / steps) * TAU;
        const pt = project(t.r * Math.cos(a), t.y1, t.r * Math.sin(a));
        const pb = project(t.r * Math.cos(a), t.y0, t.r * Math.sin(a));
        if (!pt || !pb) { ok = false; break; }
        topPts.push(pt[0], pt[1]);
        topDs.push(pt[2]);
        ringTop.push({ p: pt, a });
        ringBot.push(pb);
      }
      if (ok) {
        for (let i = 0; i < steps; i++) {
          const j = (i + 1) % steps;
          const midA = ringTop[i].a + state.yaw;
          const light = 0.5 + 0.5 * Math.cos(midA + 0.6); // directional specular shading
          const [h, s, l] = t.hsl;
          const litL = Math.round(l - 14 + light * 24);
          const qd = (ringBot[i][2] + ringBot[j][2] + ringTop[i].p[2] + ringTop[j].p[2]) * 0.25 + 4;
          queue.push({
            depth: qd, type: 1,
            pts: [ringBot[i][0], ringBot[i][1], ringBot[j][0], ringBot[j][1], ringTop[j].p[0], ringTop[j].p[1], ringTop[i].p[0], ringTop[i].p[1]],
            fill: `hsla(${h}, ${s}%, ${litL}%, 0.88)`, stroke: null
          });
        }
        const avgTopD = topDs.reduce((a, b) => a + b, 0) / steps + 2;
        queue.push({ depth: avgTopD, type: 1, pts: topPts, fill: theme.frost + "ee", stroke: theme.gold + "88" });
      }
    }

    // 4 Shaded Gift Boxes with Crossed Ribbons & Top Bow Loops
    for (const b of giftBoxes3D) {
      const hw = b.w * 0.5 * pop, hh = b.h * 0.5 * pop, hd = b.d * 0.5 * pop;
      const cb = Math.cos(b.yaw), sb = Math.sin(b.yaw);
      const lv = [[-hw,-hh,-hd],[hw,-hh,-hd],[hw,hh,-hd],[-hw,hh,-hd],[-hw,-hh,hd],[hw,-hh,hd],[hw,hh,hd],[-hw,hh,hd]];
      const pv = [], ds = [];
      let ok = true;
      for (const [lx, ly, lz] of lv) {
        const p = project(b.cx + lx*cb - lz*sb, b.cy + ly, b.cz + lx*sb + lz*cb);
        if (!p) { ok = false; break; }
        pv.push([p[0], p[1]]); ds.push(p[2]);
      }
      if (ok) {
        const faces = [
          [[0,1,2,3], b.side], [[4,5,6,7], b.body],
          [[0,4,7,3], b.side], [[1,5,6,2], b.body], [[3,2,6,7], b.top]
        ];
        for (const [idxs, col] of faces) {
          const avgD = (ds[idxs[0]] + ds[idxs[1]] + ds[idxs[2]] + ds[idxs[3]]) * 0.25;
          const pts = []; idxs.forEach(idx => pts.push(pv[idx][0], pv[idx][1]));
          queue.push({ depth: avgD, type: 1, pts, fill: col, stroke: b.ribbon });
        }
        const topD = (ds[3] + ds[2] + ds[6] + ds[7]) * 0.25 - 0.4;
        const p3 = pv[3], p2 = pv[2], p6 = pv[6], p7 = pv[7];
        queue.push({ depth: topD, type: 2, x0: (p3[0]+p2[0])*0.5, y0: (p3[1]+p2[1])*0.5, x1: (p7[0]+p6[0])*0.5, y1: (p7[1]+p6[1])*0.5, col: b.ribbon, w: 2.8 });
        queue.push({ depth: topD, type: 2, x0: (p3[0]+p7[0])*0.5, y0: (p3[1]+p7[1])*0.5, x1: (p2[0]+p6[0])*0.5, y1: (p2[1]+p6[1])*0.5, col: b.ribbon, w: 2.8 });
        const bowP = project(b.cx, b.cy + hh + 6 * pop, b.cz);
        if (bowP) queue.push({ depth: topD - 0.5, type: 0, sx: bowP[0], sy: bowP[1], rad: 4.5 * bowP[3], col: b.ribbon });
      }
    }

    // 5 Candles with Volumetric Flame Glow
    for (const c of candles3D) {
      const y1 = c.y0 + (c.y1 - c.y0) * pop;
      const p0 = project(c.x, c.y0, c.z), p1 = project(c.x, y1, c.z);
      if (p0 && p1) {
        queue.push({ depth: (p0[2]+p1[2])*0.5 - 1, type: 2, x0: p0[0], y0: p0[1], x1: p1[0], y1: p1[1], col: c.color, w: Math.max(4.5, 6.5 * p1[3]) });
        if (state.candlesLit && pop > 0.7) {
          const sway = Math.sin(elapsed * 9.5 + c.phase) * 2.4;
          const pf = project(c.x + sway, y1 + 11, c.z);
          if (pf) {
            queue.push({ depth: pf[2] - 2, type: 0, sx: pf[0], sy: pf[1], rad: 13 * pf[3], col: "#ff9f1c" });
            queue.push({ depth: pf[2] - 2.3, type: 0, sx: pf[0], sy: pf[1] + 1, rad: 6 * pf[3], col: "#fffbeb" });
          }
        }
      }
    }

    // Floating 3D Heart Crown
    const topY = 156 + Math.sin(elapsed * 2.6) * 4;
    const spin = elapsed * 1.5;
    const cs = Math.cos(spin), ss = Math.sin(spin);
    const scH = (22 + 3.2 * beat) * pop;
    const hPts = [], hDs = [];
    let hOk = true;
    for (const [hx, hy] of UNIT_HEART) {
      const p = project(hx * scH * cs, topY - hy * scH, hx * scH * ss);
      if (!p) { hOk = false; break; }
      hPts.push(p[0], p[1]); hDs.push(p[2]);
    }
    if (hOk) {
      const avgD = hDs.reduce((a, b) => a + b, 0) / hDs.length - 2;
      queue.push({ depth: avgD, type: 1, pts: hPts, fill: theme.accent, stroke: theme.gold });
    }
  }

  for (let i = smoke3D.length - 1; i >= 0; i--) {
    const sm = smoke3D[i];
    sm.x += sm.vx * dt; sm.y += sm.vy * dt; sm.z += sm.vz * dt;
    sm.r += 7 * dt; sm.life -= dt;
    if (sm.life <= 0) { smoke3D.splice(i, 1); continue; }
    const p = project(sm.x, sm.y, sm.z);
    if (p) queue.push({ depth: p[2] - 2, type: 3, sx: p[0], sy: p[1], r: sm.r * p[3], a: (sm.life / sm.maxLife) * 0.55 });
  }

  queue.sort((a, b) => b.depth - a.depth);
  for (const item of queue) {
    if (item.type === 0) {
      const spr = getGlowSprite(item.col);
      const sz = item.rad * 3.0;
      ctx.globalAlpha = 0.72;
      ctx.drawImage(spr, item.sx - sz * 0.5, item.sy - sz * 0.5, sz, sz);
      ctx.globalAlpha = 1.0;
      ctx.fillStyle = item.col;
      ctx.beginPath();
      ctx.arc(item.sx, item.sy, Math.max(1.4, item.rad * 0.58), 0, TAU);
      ctx.fill();
    } else if (item.type === 1) {
      drawPolygon(item.pts, item.fill, item.stroke, 1.3);
    } else if (item.type === 2) {
      ctx.strokeStyle = item.col; ctx.lineWidth = item.w; ctx.lineCap = "round";
      ctx.beginPath(); ctx.moveTo(item.x0, item.y0); ctx.lineTo(item.x1, item.y1); ctx.stroke();
    } else if (item.type === 3) {
      ctx.fillStyle = `rgba(226, 232, 240, ${item.a.toFixed(2)})`;
      ctx.beginPath(); ctx.arc(item.sx, item.sy, item.r, 0, TAU); ctx.fill();
    }
  }
}

if (IS_LOCAL_APP && !IS_STANDALONE_EXPORT) {
  setInterval(() => fetch("/api/ping").catch(() => {}), 2000);
  window.addEventListener("pagehide", () => { if (navigator.sendBeacon) navigator.sendBeacon("/api/bye"); });
}
if (IS_STANDALONE_EXPORT) {
  document.getElementById("btnExport").style.display = "none";
}

applyTheme(state.themeIdx);
renderLetterContent(false);
updateDockLabels();
const qParams = new URLSearchParams(location.search);
if (qParams.get("open") === "1") {
  openCelebration();
  state.wHeart = 0; state.wCake = 1; state.wRose = 0;
  state.layoutMix = 1;
}
if (qParams.get("shape") === "rose") {
  state.shapeMode = "rose";
  state.wHeart = 0; state.wCake = 0; state.wRose = 1;
}
requestAnimationFrame(animate);
</script>
</body>
</html>
"""


def build_html(config: dict, standalone: bool = False, local_app: bool = True) -> str:
    cfg_json = json.dumps(config, ensure_ascii=False)
    return (
        HTML_TEMPLATE
        .replace("__INITIAL_CONFIG_JSON__", cfg_json)
        .replace("__IS_STANDALONE_EXPORT__", "true" if standalone else "false")
        .replace("__IS_LOCAL_APP__", "true" if local_app else "false")
    )


def export_vercel_site(output_dir: str | None = None) -> str:
    """Build static index.html for Vercel hosting from DEFAULT_CONFIG."""
    target_dir = output_dir or os.path.dirname(os.path.abspath(__file__))
    out_path = os.path.join(target_dir, "index.html")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(build_html(DEFAULT_CONFIG, standalone=False, local_app=False))
    return out_path


class AppState:
    def __init__(self) -> None:
        self.lock = threading.Lock()
        self.client_seen = False
        self.last_ping = time.monotonic()
        self.bye_at: float | None = None
        self.shutdown_event = threading.Event()


class BirthdayRequestHandler(BaseHTTPRequestHandler):
    def __init__(self, app_state: AppState, *args, **kwargs) -> None:
        self.app_state = app_state
        super().__init__(*args, **kwargs)

    def log_message(self, format: str, *args) -> None:
        return

    def do_GET(self) -> None:
        if self.path == "/" or self.path.startswith("/?"):
            with self.app_state.lock:
                self.app_state.client_seen = True
                self.app_state.last_ping = time.monotonic()
                self.app_state.bye_at = None
            body = build_html(DEFAULT_CONFIG, standalone=False).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)
            return

        if self.path == "/api/ping":
            with self.app_state.lock:
                self.app_state.client_seen = True
                self.app_state.last_ping = time.monotonic()
                self.app_state.bye_at = None
            self.send_response(204)
            self.end_headers()
            return

        self.send_response(404)
        self.end_headers()

    def do_POST(self) -> None:
        if self.path == "/api/bye":
            with self.app_state.lock:
                self.app_state.bye_at = time.monotonic()
            self.send_response(204)
            self.end_headers()
            return

        if self.path == "/api/export":
            length = int(self.headers.get("Content-Length", "0"))
            raw = self.rfile.read(length)
            try:
                cfg = json.loads(raw.decode("utf-8"))
            except Exception:
                cfg = DEFAULT_CONFIG
            html_bytes = build_html(cfg, standalone=True, local_app=False).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(html_bytes)))
            self.end_headers()
            self.wfile.write(html_bytes)
            return

        self.send_response(404)
        self.end_headers()


def open_app_window(url: str) -> None:
    """Open URL as a clean standalone desktop app window (Chrome/Edge --app mode)."""
    candidates = [
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    ]
    for exe in candidates:
        if os.path.exists(exe):
            try:
                subprocess.Popen(
                    [exe, f"--app={url}", "--window-size=1240,800"],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )
                return
            except OSError:
                pass
    webbrowser.open(url)


def main() -> None:
    if "--build" in sys.argv:
        out_path = export_vercel_site()
        print(f"Built static Vercel page: {out_path}")
        return

    app_state = AppState()
    handler = partial(BirthdayRequestHandler, app_state)
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    port = server.server_address[1]
    url = f"http://127.0.0.1:{port}/"

    serve_thread = threading.Thread(target=server.serve_forever, daemon=True)
    serve_thread.start()

    print(f"Happy Birthday 3D App running at: {url}")
    print("Close the app window or press Ctrl+C to stop.")

    if "--no-browser" not in sys.argv:
        open_app_window(url)

    def watchdog() -> None:
        while not app_state.shutdown_event.is_set():
            time.sleep(0.5)
            now = time.monotonic()
            with app_state.lock:
                if app_state.bye_at is not None and (now - app_state.bye_at) > 2.5:
                    app_state.shutdown_event.set()
                elif app_state.client_seen and (now - app_state.last_ping) > 12.0:
                    app_state.shutdown_event.set()

    if "--no-browser" not in sys.argv:
        threading.Thread(target=watchdog, daemon=True).start()

    try:
        while not app_state.shutdown_event.is_set():
            time.sleep(0.25)
    except KeyboardInterrupt:
        pass
    finally:
        server.shutdown()
        server.server_close()


if __name__ == "__main__":
    main()
