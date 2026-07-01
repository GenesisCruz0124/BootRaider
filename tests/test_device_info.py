from bootraider.core.device_info import PwnMethod, lookup


def test_a11_uses_checkm8():
    info = lookup("0x8015")
    assert info is not None
    assert info.chip == "A11"
    assert info.pwn_method == PwnMethod.CHECKM8


def test_a12_uses_usbliter8():
    info = lookup(0x8020)
    assert info is not None
    assert info.chip == "A12"
    assert info.pwn_method == PwnMethod.USBLITER8


def test_a13_uses_usbliter8():
    info = lookup("0x8030")
    assert info.chip == "A13"
    assert info.pwn_method == PwnMethod.USBLITER8


def test_unknown_cpid_returns_none():
    assert lookup("0xdead") is None
