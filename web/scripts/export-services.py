#!/usr/bin/env python3
import html
import re
from pathlib import Path

source = Path("/home/y-asakura/labu/chatgpt.site/public_html/contact/index.html").read_text(encoding="utf-8")
options = re.findall(
    r'<option\b[^>]*value="([^"]*)"[^>]*data-business="([^"]*)"[^>]*>([^<]*)</option>',
    source,
)

def php(value: str) -> str:
    return "'" + value.replace("\\", "\\\\").replace("'", "\\'") + "'"

lines = [
    "<?php",
    "",
    "declare(strict_types=1);",
    "",
    "/**",
    " * お問い合わせフォームの選択肢。chatgpt.site の受付フォームから複製。",
    " */",
    "return [",
    "    'businesses' => [",
    "        'general' => 'まだ決まっていない',",
    "        'consulting' => 'コンサルティング',",
    "        'marketing' => 'マーケティング',",
    "        'creative' => 'クリエイティブ',",
    "        'ai-transformation' => 'AI導入・業務改革（DX・システム導入／開発）',",
    "    ],",
    "    'inquiry_types' => [",
    "        'consultation' => 'ご相談・サービスについて',",
    "        'estimate' => 'お見積もりについて',",
    "        'partnership' => '協業・お取引について',",
    "        'other' => 'その他',",
    "    ],",
    "    'services' => [",
]
for value, business, label in options:
    label = html.unescape(label)
    lines.append(f"        {php(value)} => ['business' => {php(business)}, 'label' => {php(label)}],")
lines.append("    ],")
lines.append("];")
lines.append("")
target = Path("/home/y-asakura/labu/php/config/services.php")
target.parent.mkdir(parents=True, exist_ok=True)
target.write_text("\n".join(lines), encoding="utf-8")
print(f"wrote {len(options)} services")
