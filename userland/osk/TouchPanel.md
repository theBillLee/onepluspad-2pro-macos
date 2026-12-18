<!-- SPDX-License-Identifier: BSD-2-Clause-Patent -->
# Erhai Touch login keyboard

On a Mac with the command-line developer tools, run
`python3 userland/osk/build_panel.py ErhaiTouch.ascconfig` with a new output path.
Transfer the bundle to the tablet and import it in Accessibility Keyboard’s
Panel Editor. Select **Erhai · abc** from Custom Panels. In System Settings →
Lock Screen → Accessibility Options, enable Accessibility Keyboard to apply
the current keyboard settings to login. Keep a physical keyboard available
while testing warm lock and first login separately.

The 516 × 256 point panel uses the same compact rows in portrait and landscape.
Tap ↙ or ↘ to dock it near either thumb. The three labeled pages select
lowercase, uppercase and symbols. Their key labels assume a US input source.
The keyboard button opens the native keyboard for other layouts.
The account field, password validation and error feedback belong to loginwindow.
