import responses

from bootraider.core import ipsw_api


@responses.activate
def test_get_device_firmwares_parses_response():
    responses.add(
        responses.GET,
        f"{ipsw_api.BASE_URL}/device/iPhone11,8",
        json={
            "firmwares": [
                {"version": "14.8", "buildid": "18H17", "signed": True, "url": "https://example.com/a.ipsw"},
                {"version": "13.0", "buildid": "17A577", "signed": False, "url": "https://example.com/b.ipsw"},
            ]
        },
        status=200,
    )

    builds = ipsw_api.get_device_firmwares("iPhone11,8")
    assert len(builds) == 2
    assert builds[0].signed is True
    assert builds[1].signed is False


@responses.activate
def test_get_latest_signed_returns_first_signed_build():
    responses.add(
        responses.GET,
        f"{ipsw_api.BASE_URL}/device/iPhone11,8",
        json={
            "firmwares": [
                {"version": "13.0", "buildid": "17A577", "signed": False, "url": "https://example.com/b.ipsw"},
                {"version": "14.8", "buildid": "18H17", "signed": True, "url": "https://example.com/a.ipsw"},
            ]
        },
        status=200,
    )

    build = ipsw_api.get_latest_signed("iPhone11,8")
    assert build is not None
    assert build.buildid == "18H17"


@responses.activate
def test_get_latest_signed_returns_none_when_nothing_signed():
    responses.add(
        responses.GET,
        f"{ipsw_api.BASE_URL}/device/iPhone11,8",
        json={"firmwares": [{"version": "13.0", "buildid": "17A577", "signed": False, "url": "https://example.com/b.ipsw"}]},
        status=200,
    )

    assert ipsw_api.get_latest_signed("iPhone11,8") is None
