from vpn_setup import REMOTE_DONE_PATH, REMOTE_PROFILE_PATH, render_openvpn_cloud_init


def test_render_openvpn_cloud_init_contains_noninteractive_install() -> None:
    user_data = render_openvpn_cloud_init("client")

    assert user_data.startswith("#cloud-config")
    assert "AUTO_INSTALL=y" in user_data
    assert "Nyr/openvpn-install" in user_data
    assert REMOTE_PROFILE_PATH in user_data
    assert REMOTE_DONE_PATH in user_data


def test_render_openvpn_cloud_init_sanitizes_client_name() -> None:
    user_data = render_openvpn_cloud_init("bad name;rm")

    assert "CLIENT=badnamerm" in user_data
    assert "bad name;rm" not in user_data
