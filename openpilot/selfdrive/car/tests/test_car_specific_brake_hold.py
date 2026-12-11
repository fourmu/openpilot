from unittest.mock import patch

from openpilot.cereal import car, log
from opendbc.car import structs
from openpilot.selfdrive.car.car_specific import CarSpecificEvents


EventName = log.OnroadEvent.EventName


def _tesla_events(controls_enabled: bool):
  cp = car.CarParams.new_message()
  cp.brand = "tesla"
  cp.openpilotLongitudinalControl = True
  cp.minEnableSpeed = 0.0
  cp.minSteerSpeed = 0.0

  cs = car.CarState.new_message()
  cs.brakeHoldActive = True
  cs.cruiseState.available = True
  cs.gearShifter = structs.CarState.GearShifter.drive

  cc = car.CarControl.new_message()
  cc.enabled = controls_enabled

  with patch("openpilot.selfdrive.car.car_specific.Params"):
    events = CarSpecificEvents(cp)
    return events.update(cs, car.CarState.new_message(), cc)


def test_tesla_auto_hold_does_not_block_initial_set_resume():
  events = _tesla_events(controls_enabled=False)
  assert EventName.brakeHold not in events.events


def test_tesla_auto_hold_warning_remains_when_controls_are_engaged():
  events = _tesla_events(controls_enabled=True)
  assert EventName.brakeHold in events.events
