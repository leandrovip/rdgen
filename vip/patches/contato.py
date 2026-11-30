#!/usr/bin/env python3
"""Bloco de contato (WhatsApp) na tela inicial do RustDesk.

Executar na raiz do codigo do RustDesk. Entrada por variaveis de ambiente:
  VIP_CONTACT_TEXT   texto clicavel
  VIP_CONTACT_SUB    linha secundaria (pode ser vazia)
  VIP_CONTACT_URL    URL aberta no clique
  VIP_CONTACT_SVG    caminho do SVG do icone
  VIP_CONTACT_COLOR  cor do texto, hex RRGGBB
Falha (exit 1) se qualquer ancora nao for encontrada.
"""
import os
import re
import shutil
import sys


def fail(msg):
    print(f"ERRO contato.py: {msg}", file=sys.stderr)
    sys.exit(1)


def env(name, required=True):
    v = os.environ.get(name, '')
    if required and not v:
        fail(f"variavel {name} ausente")
    return v


def dart_str(s):
    bs = chr(92)
    s = s.replace(bs, bs + bs).replace("'", bs + "'").replace('$', bs + '$')
    return "'" + s.replace(chr(10), ' ') + "'"


def read(path):
    if not os.path.isfile(path):
        fail(f"arquivo nao encontrado: {path}")
    with open(path, encoding='utf-8', newline='') as f:
        return f.read()


def write(path, data):
    with open(path, 'w', encoding='utf-8', newline='') as f:
        f.write(data)


text = env('VIP_CONTACT_TEXT')
sub = env('VIP_CONTACT_SUB', False)
url = env('VIP_CONTACT_URL')
svg = env('VIP_CONTACT_SVG')
color = env('VIP_CONTACT_COLOR').lstrip('#')
if not re.fullmatch(r'[0-9A-Fa-f]{6}', color):
    fail(f"VIP_CONTACT_COLOR invalida: '{color}'")
if not os.path.isfile(svg):
    fail(f"SVG nao encontrado: {svg}")

# 1. SVG + pubspec
pubspec = read('flutter/pubspec.yaml')
if not re.search(r'^\s*-\s*assets/\s*$', pubspec, re.M):
    fail("pubspec.yaml nao declara a pasta assets/ inteira (acrescentar a entrada manualmente)")
shutil.copyfile(svg, 'flutter/assets/whatsapp.svg')

# 2. common.dart: loadPowered
common_path = 'flutter/lib/common.dart'
common = read(common_path)
for imp in ('package:flutter_svg/flutter_svg.dart', 'package:url_launcher/url_launcher.dart'):
    if imp not in common:
        fail(f"import ausente em common.dart: {imp}")
pat = re.compile(r'Widget loadPowered\(BuildContext context\) \{.*?\n\}\n', re.S)
m = pat.search(common)
if not m or 'hide-powered-by-me' not in m.group(0) or 'powered_by_me' not in m.group(0):
    fail("funcao loadPowered nao encontrada com o formato esperado em common.dart")

sub_widget = ''
if sub:
    sub_widget = f"""
      SizedBox(height: 2),
      Opacity(
        opacity: 0.7,
        child: Text({dart_str(sub)}, style: TextStyle(fontSize: 11)),
      ),"""

new_fn = f"""Widget loadPowered(BuildContext context) {{
  // VIP: bloco de contato; ignora hide-powered-by-me
  return Column(
    mainAxisSize: MainAxisSize.min,
    crossAxisAlignment: CrossAxisAlignment.center,
    children: [
      MouseRegion(
        cursor: SystemMouseCursors.click,
        child: GestureDetector(
          onTap: () {{
            launchUrl(Uri.parse({dart_str(url)}),
                mode: LaunchMode.externalApplication);
          }},
          child: Row(
            mainAxisSize: MainAxisSize.min,
            children: [
              SvgPicture.asset('assets/whatsapp.svg', width: 18, height: 18),
              SizedBox(width: 8),
              Text(
                {dart_str(text)},
                style: TextStyle(
                  fontSize: 13,
                  color: Color(0xFF{color.upper()}),
                  decoration: TextDecoration.underline,
                ),
              ),
            ],
          ),
        ),
      ),{sub_widget}
    ],
  );
}}
"""
common = common[:m.start()] + new_fn + common[m.end():]
write(common_path, common)

# 3. desktop_home_page.dart: mover o bloco
home_path = 'flutter/lib/desktop/pages/desktop_home_page.dart'
home = read(home_path)
block = re.compile(
    r'[ \t]*if \(bind\.isCustomClient\(\)\)\s*Align\(\s*alignment: Alignment\.center,\s*'
    r'child: loadPowered\(context\),\s*\),[ \t]*\r?\n')
bm = block.search(home)
if not bm:
    fail("bloco 'if (bind.isCustomClient()) Align(... loadPowered ...)' nao encontrado em desktop_home_page.dart")
home = home[:bm.start()] + home[bm.end():]
anchor = re.compile(r'([ \t]*)if \(!isOutgoingOnly\) buildPasswordBoard\(context\),[ \t]*\r?\n')
am = anchor.search(home)
if not am:
    fail("ancora 'if (!isOutgoingOnly) buildPasswordBoard(context),' nao encontrada em desktop_home_page.dart")
ind = am.group(1)
ins = (f"{ind}if (bind.isCustomClient())\n"
       f"{ind}  Padding(\n"
       f"{ind}    padding: EdgeInsets.only(top: 14),\n"
       f"{ind}    child: Align(\n"
       f"{ind}      alignment: Alignment.center,\n"
       f"{ind}      child: loadPowered(context),\n"
       f"{ind}    ),\n"
       f"{ind}  ),\n")
home = home[:am.end()] + ins + home[am.end():]
write(home_path, home)
print("contato.py: bloco de contato aplicado")
