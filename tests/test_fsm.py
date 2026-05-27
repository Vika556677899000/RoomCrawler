from src.ai.fsm import FSM, State


class Owner:
    def __init__(self):
        self.calls: list[str] = []
        self.flag = False


class Recording(State):
    def enter(self, owner):
        owner.calls.append(f"enter:{self.name}")

    def update(self, owner, dt):
        owner.calls.append(f"update:{self.name}")

    def exit(self, owner):
        owner.calls.append(f"exit:{self.name}")


def test_initial_state_set():
    o = Owner()
    fsm = FSM(o)
    fsm.add_state(Recording("idle"))
    fsm.set_initial("idle")
    assert fsm.current == "idle"
    assert "enter:idle" in o.calls


def test_transition_fires_when_condition_true():
    o = Owner()
    fsm = FSM(o)
    fsm.add_state(Recording("idle"))
    fsm.add_state(Recording("chase"))
    fsm.add_transition("idle", "chase", lambda owner: owner.flag)
    fsm.set_initial("idle")

    fsm.update(0.1)
    assert fsm.current == "idle"

    o.flag = True
    fsm.update(0.1)
    assert fsm.current == "chase"


def test_enter_exit_called_on_transition():
    o = Owner()
    fsm = FSM(o)
    fsm.add_state(Recording("idle"))
    fsm.add_state(Recording("chase"))
    fsm.add_transition("idle", "chase", lambda owner: True)
    fsm.set_initial("idle")
    o.calls.clear()
    fsm.update(0.1)
    assert "exit:idle" in o.calls
    assert "enter:chase" in o.calls
