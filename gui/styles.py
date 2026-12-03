"""Dark futuristic stylesheet and color palette for ASTHA."""

from dataclasses import dataclass


@dataclass(frozen=True)
class ThemeColors:
    """Central color tokens for ASTHA's dark futuristic theme."""

    bg_root: str = "#050811"
    bg_deep: str = "#080E1F"
    bg_panel: str = "rgba(12, 20, 42, 0.78)"
    bg_card: str = "rgba(16, 28, 58, 0.72)"
    bg_input: str = "rgba(10, 18, 38, 0.90)"

    accent_cyan: str = "#00D4FF"
    accent_blue: str = "#007BFF"
    accent_soft: str = "#38BDF8"
    accent_error: str = "#FF4D6D"
    accent_warn: str = "#F59E0B"
    accent_ok: str = "#10B981"

    text_primary: str = "#EAF4FF"
    text_secondary: str = "#93B0D4"
    text_muted: str = "#5B7499"

    border_subtle: str = "rgba(0, 212, 255, 0.18)"
    border_active: str = "rgba(0, 212, 255, 0.55)"


COLORS = ThemeColors()


def build_stylesheet() -> str:
    """Return the global Qt stylesheet for ASTHA."""
    return f"""
    QWidget {{
        color: {COLORS.text_primary};
        font-family: "Segoe UI Variable", "Segoe UI", sans-serif;
        font-size: 13px;
        background: transparent;
    }}

    #RootContainer {{
        background: qlineargradient(
            x1: 0, y1: 0, x2: 1, y2: 1,
            stop: 0.0 {COLORS.bg_root},
            stop: 0.55 {COLORS.bg_deep},
            stop: 1.0 #04070F
        );
        border: 1px solid {COLORS.border_subtle};
        border-radius: 14px;
    }}

    #TitleBar {{
        background: rgba(8, 14, 31, 0.85);
        border-bottom: 1px solid {COLORS.border_subtle};
        border-top-left-radius: 14px;
        border-top-right-radius: 14px;
    }}

    #BrandTitle {{
        font-size: 16px;
        font-weight: 700;
        letter-spacing: 3px;
        color: {COLORS.accent_cyan};
    }}

    #BrandSubtitle {{
        font-size: 11px;
        color: {COLORS.text_secondary};
        letter-spacing: 0.8px;
    }}

    #StatusPill {{
        background: rgba(0, 212, 255, 0.10);
        border: 1px solid rgba(0, 212, 255, 0.32);
        border-radius: 11px;
        padding: 3px 10px;
        font-size: 11px;
        font-weight: 600;
        color: {COLORS.accent_cyan};
        letter-spacing: 0.8px;
    }}

    #GlassPanel {{
        background: {COLORS.bg_panel};
        border: 1px solid {COLORS.border_subtle};
        border-radius: 14px;
    }}

    #SectionTitle {{
        font-size: 15px;
        font-weight: 600;
        color: {COLORS.text_primary};
        letter-spacing: 0.5px;
    }}

    #MutedLabel {{
        color: {COLORS.text_secondary};
        font-size: 12px;
    }}

    QPushButton.NavButton {{
        background: rgba(16, 28, 58, 0.55);
        border: 1px solid {COLORS.border_subtle};
        border-radius: 9px;
        padding: 6px 14px;
        color: {COLORS.text_secondary};
        font-weight: 600;
    }}

    QPushButton.NavButton:hover {{
        border: 1px solid {COLORS.border_active};
        color: {COLORS.text_primary};
        background: rgba(0, 123, 255, 0.16);
    }}

    QPushButton.NavButton[active="true"] {{
        background: rgba(0, 212, 255, 0.18);
        border: 1px solid {COLORS.accent_cyan};
        color: {COLORS.accent_cyan};
    }}

    QPushButton.WindowControl {{
        background: transparent;
        border: none;
        border-radius: 7px;
        color: {COLORS.text_secondary};
        font-size: 13px;
        font-weight: 600;
        min-width: 30px;
        min-height: 28px;
    }}

    QPushButton.WindowControl:hover {{
        background: rgba(0, 212, 255, 0.16);
        color: {COLORS.text_primary};
    }}

    QPushButton#CloseButton:hover {{
        background: rgba(255, 77, 109, 0.85);
        color: #FFFFFF;
    }}

    QPushButton#MicButton {{
        background: rgba(0, 212, 255, 0.12);
        border: 1px solid rgba(0, 212, 255, 0.42);
        border-radius: 20px;
        padding: 8px 16px;
        color: {COLORS.accent_cyan};
        font-weight: 600;
    }}

    QPushButton#MicButton:hover {{
        background: rgba(0, 212, 255, 0.22);
        border-color: {COLORS.accent_cyan};
    }}

    QPushButton#MicButton[listening="true"] {{
        background: rgba(0, 212, 255, 0.28);
        border: 1px solid {COLORS.accent_cyan};
        color: #FFFFFF;
    }}

    QPushButton#SendButton {{
        background: qlineargradient(
            x1: 0, y1: 0, x2: 1, y2: 0,
            stop: 0 #007BFF,
            stop: 1 #00D4FF
        );
        border: none;
        border-radius: 20px;
        padding: 8px 18px;
        color: #040812;
        font-weight: 700;
    }}

    QPushButton#SendButton:hover {{
        background: qlineargradient(
            x1: 0, y1: 0, x2: 1, y2: 0,
            stop: 0 #2693FF,
            stop: 1 #3BE0FF
        );
    }}

    QLineEdit#MessageInput {{
        background: {COLORS.bg_input};
        border: 1px solid {COLORS.border_subtle};
        border-radius: 20px;
        padding: 9px 16px;
        color: {COLORS.text_primary};
        selection-background-color: {COLORS.accent_blue};
    }}

    QLineEdit#MessageInput:focus {{
        border: 1px solid {COLORS.accent_cyan};
    }}

    QScrollArea {{
        border: none;
        background: transparent;
    }}

    QScrollBar:vertical {{
        background: rgba(8, 14, 31, 0.4);
        width: 7px;
        margin: 4px 0;
        border-radius: 3px;
    }}

    QScrollBar::handle:vertical {{
        background: rgba(0, 212, 255, 0.32);
        min-height: 28px;
        border-radius: 3px;
    }}

    QScrollBar::handle:vertical:hover {{
        background: rgba(0, 212, 255, 0.58);
    }}

    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
        height: 0px;
    }}
    """
