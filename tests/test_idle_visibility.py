"""An idle overlay must stay optically absent even if its window is remapped."""

from unittest.mock import Mock

from brainrot.engine.loop import Overlay
from brainrot.engine.window import _BaseWindow


def test_fully_transparent_endpoint_is_not_rounded_away(monkeypatch):
    opacity = Mock()
    monkeypatch.setattr("brainrot.engine.window.rl.SetWindowOpacity", opacity)
    window = _BaseWindow()
    window._opacity = 0.002
    window.set_opacity(0.0)
    opacity.assert_called_once_with(0.0)
    assert window._opacity == 0.0


def test_fully_opaque_endpoint_is_exact_too(monkeypatch):
    opacity = Mock()
    monkeypatch.setattr("brainrot.engine.window.rl.SetWindowOpacity", opacity)
    window = _BaseWindow()
    window._opacity = 0.998
    window.set_opacity(1.0)
    opacity.assert_called_once_with(1.0)


def test_stable_zero_does_not_write_opacity_repeatedly(monkeypatch):
    opacity = Mock()
    monkeypatch.setattr("brainrot.engine.window.rl.SetWindowOpacity", opacity)
    window = _BaseWindow()
    window._opacity = 0.0
    window.set_opacity(0.0)
    opacity.assert_not_called()


def test_small_intermediate_fade_steps_still_coalesce(monkeypatch):
    opacity = Mock()
    monkeypatch.setattr("brainrot.engine.window.rl.SetWindowOpacity", opacity)
    window = _BaseWindow()
    window._opacity = 0.5
    window.set_opacity(0.502)
    opacity.assert_not_called()


def idle_overlay(shown):
    overlay = Overlay.__new__(Overlay)
    overlay.window = Mock()
    overlay._window_shown = shown
    overlay.takeover = Mock(active=False)
    overlay.mover = Mock()
    overlay._end_scene = Mock()
    return overlay


def test_fade_finishes_at_zero_before_unmapping():
    overlay = idle_overlay(True)
    overlay._go_idle()
    assert overlay.window.mock_calls[0].args == (0.0,)
    assert [call[0] for call in overlay.window.mock_calls] == [
        "set_opacity", "set_visible", "detach_host", "pump"]
    overlay.window.set_visible.assert_called_once_with(False)
    assert not overlay._window_shown


def test_already_idle_overlay_still_clears_residual_opacity():
    overlay = idle_overlay(False)
    overlay._go_idle()
    overlay.window.set_opacity.assert_called_once_with(0.0)
    overlay.window.set_visible.assert_not_called()
    overlay.window.pump.assert_called_once()
