from io import BytesIO

import pytest

from pyrogram import raw, types
from pyrogram.raw.core import TLObject


@pytest.mark.parametrize("slots", [None, [], [1, 2]])
def test_boost_status_optional_slots(slots):
    status = raw.types.premium.BoostsStatus(
        level=1, current_level_boosts=1, boosts=1, boost_url="url",
        my_boost=slots is not None, my_boost_slots=slots,
    )
    decoded = TLObject.read(BytesIO(status.write()))
    assert decoded.my_boost_slots == slots
    assert types.BoostsStatus._parse(decoded).my_boost_slots == (slots or None)


@pytest.mark.parametrize("solution, entities", [(None, None), ("answer", [])])
def test_poll_solution_round_trip(solution, entities):
    poll = raw.types.Poll(
        id=1, question=raw.types.TextWithEntities(text="?", entities=[]), answers=[], hash=0
    )
    media = raw.types.InputMediaPoll(poll=poll, solution=solution, solution_entities=entities)
    wire = media.write()
    assert bool(wire[4] & 2) == (solution is not None)
    restored = TLObject.read(BytesIO(wire))
    assert restored.solution_entities == entities
    assert restored.write() == wire


def test_replacing_an_absent_vector():
    request = raw.functions.auth.InitFirebasePnvLogin(api_id=1, api_hash="hash")
    restored = TLObject.read(BytesIO(request.write()))
    assert restored.except_ids is None
    restored.except_ids = [42]
    assert TLObject.read(BytesIO(restored.write())).except_ids == [42]
    restored.except_ids = []
    assert restored.write()[4] & 1
