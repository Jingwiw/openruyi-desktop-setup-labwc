# SPDX-FileCopyrightText: (C) 2026 Institute of Software, Chinese Academy of Sciences (ISCAS)
# SPDX-FileCopyrightText: (C) 2026 openRuyi Project Contributors
# SPDX-FileContributor: jingyupu <pujingyu@iscas.ac.cn>
#
# SPDX-License-Identifier: MulanPSL-2.0

Name:           openruyi-desktop-setup-labwc
Version:        20261231
Release:        %autorelease
Summary:        Preset labwc configuration for openRuyi desktop user
License:        MIT
BuildArch:      noarch
VCS:            git:https://github.com/openRuyi-Project/openruyi-desktop-setup-labwc
# Personal OBS validation only. Supply git archive with the prefix below.
Source0:        %{name}-%{version}.tar.gz

BuildRequires:  python3 >= 3.11
BuildRequires:  noctalia >= 5.7.0
BuildRequires:  openruyi-logo
BuildRequires:  systemd-rpm-macros

Requires:       labwc >= 0.20
Requires:       systemd
Requires:       noctalia >= 5.7.0
Requires:       foot
Requires:       libnotify
Requires:       openruyi-logo
Requires:       coreutils
Suggests:       wl-clipboard

%description
System-wide labwc defaults for openRuyi, with Noctalia providing the
panel, launcher, notifications and desktop wallpaper.

%prep
%autosetup

%build

%install
install -Dpm 0644 openruyi.png %{buildroot}%{_datadir}/%{name}/labwc/openruyi.png
install -Dpm 0644 noctalia/10-openruyi.toml %{buildroot}%{_sysconfdir}/xdg/noctalia/10-openruyi.toml
install -d %{buildroot}%{_sysconfdir}/xdg/labwc
install -pm 0644 rc.xml menu.xml %{buildroot}%{_sysconfdir}/xdg/labwc/
install -pm 0755 autostart shutdown %{buildroot}%{_sysconfdir}/xdg/labwc/
install -Dpm 0644 systemd/waybar.service.d/50-openruyi-labwc.conf \
    %{buildroot}%{_userunitdir}/waybar.service.d/50-openruyi-labwc.conf

install -Dpm 0644 systemd/labwc-session.target.d/50-openruyi.conf \
    %{buildroot}%{_userunitdir}/labwc-session.target.d/50-openruyi.conf
install -Dpm 0755 session/openruyi-labwc-session %{buildroot}%{_libexecdir}/openruyi-labwc-session
install -Dpm 0644 session/openruyi-labwc.desktop %{buildroot}%{_datadir}/wayland-sessions/openruyi-labwc.desktop

%check
python3 -B tests/check.py
test -x %{buildroot}/usr/libexec/openruyi-labwc-session
test -s %{_datadir}/icons/hicolor/64x64/apps/openRuyi.png
export HOME="$PWD/test-home"
mkdir -p "$HOME"
noctalia config validate "$PWD/noctalia"
sh -n autostart
sh -n shutdown
grep -Fq 'noctalia msg panel-open launcher' menu.xml
grep -Fq 'path = "%{_datadir}/%{name}/labwc/openruyi.png"' noctalia/10-openruyi.toml
test -s %{buildroot}%{_datadir}/%{name}/labwc/openruyi.png

%files
%dir %{_userunitdir}/labwc-session.target.d
%{_userunitdir}/labwc-session.target.d/50-openruyi.conf
%{_libexecdir}/openruyi-labwc-session
%{_datadir}/wayland-sessions/openruyi-labwc.desktop
%{_datadir}/%{name}/
%config(noreplace) %{_sysconfdir}/xdg/noctalia/10-openruyi.toml
%dir %{_sysconfdir}/xdg/labwc
%config(noreplace) %{_sysconfdir}/xdg/labwc/rc.xml
%config %{_sysconfdir}/xdg/labwc/menu.xml
%config %{_sysconfdir}/xdg/labwc/autostart
%config %{_sysconfdir}/xdg/labwc/shutdown
%dir %{_userunitdir}/waybar.service.d
%{_userunitdir}/waybar.service.d/50-openruyi-labwc.conf

%changelog
%autochangelog
