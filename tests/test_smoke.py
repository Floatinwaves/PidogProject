def test_import_pidog():
    from pidog import Pidog  # noqa: F401


def test_import_robot_hat_classes():
    import robot_hat
    assert robot_hat.I2C and robot_hat.Pin and robot_hat.Servo


def test_create_pidog_and_stop():
    from pidog import Pidog
    dog = Pidog()
    try:
        assert dog is not None
    finally:
        dog.close()


def test_action_writes_to_simulated_servo_bus():
    import pidog_sim
    from pidog import Pidog

    dog = Pidog()
    try:
        pidog_sim.BUS_LOG.clear()
        dog.do_action("stand", speed=95)
        dog.wait_all_done()
        assert pidog_sim.BUS_LOG, "Aktion 'stand' hat nichts auf den simulierten I2C-Bus geschrieben"
    finally:
        dog.close()
