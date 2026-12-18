#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause-Patent
"""Build an optional Panel Editor configuration on the target macOS release."""
import argparse
from pathlib import Path
import plistlib
import re
import subprocess

RESOURCES = Path('/System/Library/PrivateFrameworks/AssistiveControlSupport.framework/Resources')
ROWS = ('1234567890', 'qwertyuiop', 'asdfghjkl', 'zxcvbnm')
SYMBOLS = ('!@#$%^&*()', '-_=+[]{}', ';:\'",.<>', '/?\\|`~')
BASE = "1234567890-=[];',./\\`"
SHIFTED = '!@#$%^&*()_+{}:"<>?|~'
NAMES = dict(zip("-=[];',./\\`", ('Minus', 'Equal', 'LeftBracket', 'RightBracket',
                 'Semicolon', 'Quote', 'Comma', 'Period', 'Slash', 'Backslash', 'Grave')))


def write_panel(output):
    sdk = subprocess.check_output(['xcrun', '--show-sdk-path'], text=True).strip()
    header = Path(sdk) / 'System/Library/Frameworks/Carbon.framework/Frameworks/HIToolbox.framework/Headers/Events.h'
    codes = dict(re.findall(r'kVK_(\w+)\s*=\s*(0x\w+)', header.read_text()))
    panels = {}
    for mode in ('abc', 'ABC', '#+='):
        buttons = []

        def button(label, x, y, columns, action, param):
            ident = f'{mode}.{x}.{y}'
            buttons.append(dict(ID='Button.' + ident, PanelObjectType='Button', DisplayText=label,
                                Rect='{{%d, %d}, {%d, 48}}' % (52*x, 52*y, 52*columns-4),
                                FontSize=18, Actions=[dict(ID='Action.' + ident,
                                ActionType=action, ActionParam=param)]))

        def key(label, x, y, columns, name, shifted=False):
            event = dict(ID=f'Event.{mode}.{x}.{y}', ActionRecordedOffset=0.0, ActionType='ActionPressKeyCode', ActionParam=dict(
                UsesMacKeyCode=True, MacKeyCode=int(codes[name], 16), Modifiers=768 if shifted else 256))
            button(label, x, y, columns, 'ActionPerformKeyMacro', dict(Events=[event]))

        for y, row in enumerate(SYMBOLS if mode == '#+=' else ROWS):
            for x, char in enumerate(row):
                base = BASE[SHIFTED.index(char)] if char in SHIFTED else char
                uppercase = mode == 'ABC' and char.isalpha()
                key(char.upper() if uppercase else char, x, y, 1,
                    'ANSI_' + NAMES.get(base, base.upper()), uppercase or char in SHIFTED)
        key('⌫', 9, 2, 1, 'Delete')
        key('Return', 7, 3, 3, 'Return')
        for x, target in enumerate(('abc', 'ABC', '#+=')):
            button(target, x, 4, 1, 'ActionOpenPanel', dict(PanelID='Panel.' + target))
        key('Space', 3, 4, 3, 'Space')
        button('⌨', 6, 4, 2, 'ActionOpenPanel', dict(PanelID='ACSH.systemPanel.dynamic.bestKB'))
        for x, side in enumerate(('Left', 'Right'), 8):
            button('↙' if x == 8 else '↘', x, 4, 1, 'ActionMovePanel', dict(Position='Bottom' + side))
        pid = 'Panel.' + mode
        panels[pid] = dict(ID=pid, Name='Erhai · ' + mode, ScreenPosition='MatchPreviousPanel',
                           ShowPanelLocationString='CustomPanelList', PanelObjects=buttons)
    info = plistlib.loads((RESOURCES / 'NewDocTemplate.ascconfig/Contents/Info.plist').read_bytes())
    info.update(ASCConfigurationDisplayName='Erhai Touch', ASCConfigurationIdentifier='org.erhai.touchpanel',
                CFBundleIdentifier='org.erhai.touchpanel', CFBundleName='Erhai Touch')
    resources = output / 'Contents/Resources'
    resources.mkdir(parents=True)
    for path, value in [(resources.parent / 'Info.plist', info), (resources / 'AssetIndex.plist', {}),
                        (resources / 'PanelDefinitions.plist', dict(Panels=panels))]:
        path.write_bytes(plistlib.dumps(value))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    write_panel(parser.parse_args().output)
