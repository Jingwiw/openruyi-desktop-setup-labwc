"""Run with Python >= 3.11. Mock services, never the host's session."""
import configparser
from pathlib import Path
import subprocess
import tempfile
import tomllib
import xml.etree.ElementTree as ET

root = Path(__file__).resolve().parents[1]
wrapper = root / 'session/openruyi-labwc-session'
for path in [root / 'autostart', root / 'shutdown', wrapper]:
    subprocess.run(['sh', '-n', path], check=True)
for name in ['rc.xml', 'menu.xml']:
    ET.parse(root / name)
cfg = tomllib.loads((root / 'noctalia/10-openruyi.toml').read_text())
assert cfg['shell']['polkit_agent'] and cfg['shell']['clipboard_enabled']
assert cfg['lockscreen']['enabled'] and cfg['lockscreen']['grace_period_seconds'] == 0
assert not cfg['idle']['behavior']['lock']['enabled']
assert cfg['idle']['behavior']['screen-off']['enabled']
assert cfg['widget']['launcher']['custom_image'].endswith('/apps/openRuyi.png')
unit = configparser.ConfigParser()
unit.read(root / 'systemd/labwc-session.target.d/50-openruyi.conf')
assert unit['Unit']['Wants'] == 'noctalia.service'
print('Configuration parsing: OK')


def stub(directory, name, code):
    path = directory / name
    path.write_text('#!/bin/sh\n' + code + '\n')
    path.chmod(0o755)


def session(mode, script='autostart'):
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp)
        stub(path, 'noctalia', 'echo unmanaged')
        stub(path, 'systemctl', """echo "$*"
case "$*" in
    *is-active*labwc-session.target) [ "$MODE" = stale ] ;;
    *is-active*noctalia.service) [ "$MODE" != shell-failed ] ;;
    *start*) [ "$MODE" != start-failed ] ;;
    *) exit 0 ;;
esac""")
        result = subprocess.run(['sh', str(root / script)], capture_output=True, text=True,
                                env={'PATH': tmp + ':/bin:/usr/bin', 'MODE': mode})
        assert 'unmanaged' not in result.stdout
        assert (result.returncode != 0) == (mode in ('start-failed', 'shell-failed'))
        assert ('stop graphical-session.target' in result.stdout) == (mode == 'stale')
        if script == 'autostart':
            assert result.stdout.count('start labwc-session.target') == 1
        print(script, mode, 'OK')


for case in ('fresh', 'stale', 'start-failed', 'shell-failed'):
    session(case)
for case in ('stale', 'fresh'):
    session(case, 'shutdown')


def render(name, expected='-:-', vm='kvm', drivers=('virtio_gpu',), bits='0' * 128, **settings):
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp)
        for i, driver in enumerate(drivers):
            device = path / f'card{i}/device/virtio9'
            device.mkdir(parents=True)
            (device / 'driver').symlink_to('/test/' + driver)
            if bits is not None:
                (device / 'features').write_text(bits + '\n')
        (path / 'card0-Virtual-1').mkdir()
        stub(path, 'systemd-detect-virt', 'echo "$VM"')
        stub(path, 'labwc', 'echo "${WLR_RENDERER--}:${WLR_NO_HARDWARE_CURSORS--} $*"')
        code = wrapper.read_text().replace('/sys/class/drm', '"$DRM"').replace('/usr/bin/labwc', 'labwc')
        value = subprocess.check_output(['sh', '-c', code, 'probe', '-d'], text=True,
                                       env=dict(PATH=tmp + ':/bin:/usr/bin', DRM=tmp, VM=vm, **settings))
        assert value.strip() == expected + ' -d', (name, value)
        print(name, expected, 'OK')


virgl = '1' + '0' * 127
render('native', vm='none', drivers=('amdgpu',))
render('bare-virtio', vm='none')
render('passthrough', drivers=('amdgpu',))
render('mixed', drivers=('virtio_gpu', 'amdgpu'))
render('no-card', drivers=())
render('nested', WAYLAND_DISPLAY='wayland-1')
render('nested-X', DISPLAY=':1')
render('explicit-drm', WLR_DRM_DEVICES='/dev/dri/card1')
render('headless', WLR_BACKENDS='headless')
render('explicit-renderer', 'gles2:-', WLR_RENDERER='gles2')
render('explicit-cursor', '-:0', bits=virgl, WLR_NO_HARDWARE_CURSORS='0')
render('orthogonal', 'pixman:1', WLR_NO_HARDWARE_CURSORS='1')
render('no-feature', bits=None)
render('bad-feature', bits='1X' * 64)
render('short-feature', bits='1')
render('virtio', 'pixman:-')
render('virgl', '-:1', bits=virgl)
render('tcg', 'pixman:-', vm='qemu')
