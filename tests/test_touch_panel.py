# SPDX-License-Identifier: BSD-2-Clause-Patent
"""Validate the generated native panel against password-entry requirements."""
import plistlib
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


@unittest.skipUnless(sys.platform == 'darwin', 'requires installed macOS panel templates')
class TouchPanelTest(unittest.TestCase):
    def test_each_page_fits_and_can_switch_hand(self):
        generator = Path(__file__).resolve().parents[1] / 'userland/osk/build_panel.py'
        with tempfile.TemporaryDirectory() as directory:
            bundle = Path(directory) / 'Touch.ascconfig'
            subprocess.run([sys.executable, generator, bundle], check=True)
            data = bundle / 'Contents/Resources/PanelDefinitions.plist'
            panels = plistlib.loads(data.read_bytes())['Panels']
            for panel in panels.values():
                keys = panel['PanelObjects']
                self.assertEqual(len({k['Rect'] for k in keys}), len(keys))
                actions = [key['Actions'][0] for key in keys]
                self.assertEqual({a['ActionParam']['Position'] for a in actions
                                  if a['ActionType'] == 'ActionMovePanel'}, {'BottomLeft', 'BottomRight'})
                self.assertIn('Return', {key['DisplayText'] for key in keys})
                for action in actions:
                    if action['ActionType'] == 'ActionOpenPanel':
                        target = action['ActionParam']['PanelID']
                        self.assertTrue(target in panels or target == 'ACSH.systemPanel.dynamic.bestKB')
