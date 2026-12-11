from types import SimpleNamespace

from openpilot.selfdrive.car.cruise import VCruiseCarrot


def _bare_carrot_cruise(oplc):
  helper = VCruiseCarrot.__new__(VCruiseCarrot)
  helper.CP = SimpleNamespace(openpilotLongitudinalControl=oplc)
  helper._available_debounced = False
  helper._available_debounce_frames = 0
  helper.cruise_state_available_last = False
  helper._cruise_speed_min = 5
  return helper


def test_oplc_cruise_availability_requires_50_stable_frames():
  helper = _bare_carrot_cruise(True)
  for _ in range(49):
    assert not helper._update_available_debounce(True)
  assert helper._update_available_debounce(True)
  for _ in range(50):
    assert not helper._update_available_debounce(False)
  for _ in range(49):
    assert not helper._update_available_debounce(True)
  assert helper._update_available_debounce(True)


def test_non_oplc_cruise_availability_keeps_raw_rising_edge():
  helper = _bare_carrot_cruise(False)
  assert helper._update_available_debounce(True)
  helper.cruise_state_available_last = True
  assert not helper._update_available_debounce(True)
  helper.cruise_state_available_last = False
  assert helper._update_available_debounce(True)


def test_cruise_speed_floor_is_5_for_oplc_and_30_for_stock_pcm():
  oplc = _bare_carrot_cruise(True)
  stock = _bare_carrot_cruise(False)
  assert oplc._cruise_speed_floor() == 5
  assert stock._cruise_speed_floor() == 30
